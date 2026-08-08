"""Production Phase 5 executor for the frozen Qwen pilot.

The executor has injectable process, transport, preflight, readiness, and
memory boundaries so its complete artifact topology can be rehearsed without
loading the acquired model. The default boundaries are the production path.
"""

from __future__ import annotations

import ctypes
import importlib.metadata
import json
import platform
import subprocess
import threading
import time
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

from .harness import (
    HARNESS_VERSION,
    CaseExecution,
    SchemaCatalog,
    execute_case,
    load_json,
    utc_now,
    write_json,
)
from .real_model_pilot import (
    FrozenPilotProtocol,
    LoopbackHttpTransport,
    PilotDeterministicAssessor,
    PilotExtractionError,
    PilotHttpError,
    PilotIntegrityError,
    PilotInvocationEvidence,
    PilotTimeoutError,
    PilotTransportError,
    PilotTruncationError,
    PreflightApproval,
    RealModelPilotAdapter,
    build_server_command,
    condition_attempt_signature,
    condition_by_id,
    load_frozen_protocol,
    pilot_execution_id,
    promote_evidence,
    resolve_promoted_ref,
    run_local_integrity_preflight,
    select_slm_cases,
    verify_started_server_ownership,
)


class PilotRunAborted(RuntimeError):
    """The run failed closed before a complete promotable procedure existed."""


FROZEN_FAILURE_STATES = {
    "STARTUP": "FAILED_STARTUP",
    "PilotTransportError": "FAILED_TRANSPORT",
    "PilotTimeoutError": "FAILED_TIMEOUT",
    "PilotHttpError": "FAILED_HTTP",
    "PilotExtractionError": "FAILED_EXTRACTION",
    "PilotTruncationError": "FAILED_TRUNCATION",
}


def frozen_failure_state(classification: str) -> str:
    try:
        return FROZEN_FAILURE_STATES[classification]
    except KeyError as error:
        raise PilotRunAborted(
            f"unfrozen execution failure classification: {classification!r}"
        ) from error


@dataclass(frozen=True)
class ProcessMemorySample:
    observation_state: str
    peak_working_set_bytes: int | None = None
    private_usage_bytes: int | None = None
    reason: str | None = None

    @classmethod
    def unavailable(cls, reason: str) -> "ProcessMemorySample":
        return cls("NOT_DETERMINABLE_FROM_RECORD", reason=reason)


class ProcessMemoryProbe(Protocol):
    def sample(self, pid: int) -> ProcessMemorySample:
        """Measure only reviewed process-attributable Windows memory fields."""


class WindowsProcessMemoryProbe:
    """Dependency-free GetProcessMemoryInfo probe for the server process."""

    PROCESS_QUERY_INFORMATION = 0x0400
    PROCESS_VM_READ = 0x0010

    class _Counters(ctypes.Structure):
        _fields_ = [
            ("cb", ctypes.c_ulong),
            ("PageFaultCount", ctypes.c_ulong),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
            ("PrivateUsage", ctypes.c_size_t),
        ]

    def sample(self, pid: int) -> ProcessMemorySample:
        if platform.system() != "Windows":
            return ProcessMemorySample.unavailable(
                "GetProcessMemoryInfo is only available on Windows."
            )
        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            psapi = ctypes.WinDLL("psapi", use_last_error=True)
            kernel32.OpenProcess.restype = ctypes.c_void_p
            handle = kernel32.OpenProcess(
                self.PROCESS_QUERY_INFORMATION | self.PROCESS_VM_READ,
                False,
                pid,
            )
            if not handle:
                raise OSError(ctypes.get_last_error(), "OpenProcess failed")
            try:
                counters = self._Counters()
                counters.cb = ctypes.sizeof(counters)
                ok = psapi.GetProcessMemoryInfo(
                    ctypes.c_void_p(handle),
                    ctypes.byref(counters),
                    counters.cb,
                )
                if not ok:
                    raise OSError(
                        ctypes.get_last_error(), "GetProcessMemoryInfo failed"
                    )
                return ProcessMemorySample(
                    "MEASURED",
                    peak_working_set_bytes=int(counters.PeakWorkingSetSize),
                    private_usage_bytes=int(counters.PrivateUsage),
                )
            finally:
                kernel32.CloseHandle(ctypes.c_void_p(handle))
        except Exception as error:
            return ProcessMemorySample.unavailable(
                f"GetProcessMemoryInfo probe failed: {type(error).__name__}: {error}"
            )


class ProcessMemoryRecorder:
    """Collect periodic samples and observed maxima without inventing failures."""

    def __init__(
        self,
        probe: ProcessMemoryProbe,
        pid: int,
        interval_ms: int,
        *,
        background: bool = True,
    ) -> None:
        self.probe = probe
        self.pid = pid
        self.interval_seconds = interval_ms / 1000
        self.background = background
        self.samples: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self.sample_now()
        if self.background:
            self._thread = threading.Thread(
                target=self._poll,
                name=f"foundry-memory-{self.pid}",
                daemon=True,
            )
            self._thread.start()

    def _poll(self) -> None:
        while not self._stop.wait(self.interval_seconds):
            self.sample_now()

    def sample_now(self) -> ProcessMemorySample:
        sample = self.probe.sample(self.pid)
        item = {"monotonic_ns": time.perf_counter_ns(), **asdict(sample)}
        with self._lock:
            self.samples.append(item)
        return sample

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=max(1.0, self.interval_seconds * 2))
        self.sample_now()

    def as_record(self) -> dict[str, Any]:
        with self._lock:
            samples = list(self.samples)
        measured = [item for item in samples if item["observation_state"] == "MEASURED"]
        return {
            "pid": self.pid,
            "sampling_interval_ms": int(self.interval_seconds * 1000),
            "samples": samples,
            "observed_max_peak_working_set_bytes": (
                max(item["peak_working_set_bytes"] for item in measured)
                if measured else None
            ),
            "observed_max_private_usage_bytes": (
                max(item["private_usage_bytes"] for item in measured)
                if measured else None
            ),
            "probe_failures_preserved": sum(
                item["observation_state"] != "MEASURED" for item in samples
            ),
        }


class ServerSession(Protocol):
    pid: int
    evidence_refs: tuple[str, ...]

    def poll(self) -> int | None:
        """Return the process exit status or None while running."""

    def stop(self, timeout_seconds: int) -> None:
        """Stop the temporary server and finish exact process evidence."""


class TemporaryLlamaServer:
    """One real temporary process with stdout/stderr redirected byte-for-byte."""

    def __init__(
        self,
        command: list[str],
        evidence_root: Path,
        condition_id: str,
        attempt: int,
    ) -> None:
        base = Path("server") / condition_id / f"attempt-{attempt}"
        self._root = evidence_root
        self._stdout_ref = (base / "stdout.bin").as_posix()
        self._stderr_ref = (base / "stderr.bin").as_posix()
        self._command_ref = (base / "command.json").as_posix()
        self._lifecycle_ref = (base / "lifecycle.json").as_posix()
        write_json(evidence_root / self._command_ref, {"argv": command})
        (evidence_root / self._stdout_ref).parent.mkdir(parents=True, exist_ok=True)
        self._stdout = (evidence_root / self._stdout_ref).open("wb")
        self._stderr = (evidence_root / self._stderr_ref).open("wb")
        self.started_at = utc_now()
        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=self._stdout,
                stderr=self._stderr,
                shell=False,
            )
        except Exception:
            self._stdout.close()
            self._stderr.close()
            raise
        self.pid = self.process.pid
        self.evidence_refs = (
            self._command_ref,
            self._stdout_ref,
            self._stderr_ref,
            self._lifecycle_ref,
        )

    def poll(self) -> int | None:
        return self.process.poll()

    def stop(self, timeout_seconds: int) -> None:
        forced = False
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=timeout_seconds)
            except subprocess.TimeoutExpired:
                forced = True
                self.process.kill()
                self.process.wait(timeout=timeout_seconds)
        self._stdout.close()
        self._stderr.close()
        write_json(
            self._root / self._lifecycle_ref,
            {
                "started_at": self.started_at,
                "stopped_at": utc_now(),
                "pid": self.pid,
                "exit_code": self.process.returncode,
                "forced_kill": forced,
            },
        )


def _default_server_factory(
    command: list[str], root: Path, condition_id: str, attempt: int
) -> ServerSession:
    return TemporaryLlamaServer(command, root, condition_id, attempt)


def _default_health_probe(
    protocol: FrozenPilotProtocol, evidence_root: Path, health_ref: Path
) -> bool:
    architecture = protocol.data["architecture"]
    url = f"http://{architecture['host']}:{architecture['port']}/health"
    try:
        with urllib.request.urlopen(url, timeout=1) as response:
            body = response.read()
            (evidence_root / health_ref).parent.mkdir(parents=True, exist_ok=True)
            (evidence_root / health_ref).write_bytes(body)
            if response.status != 200:
                return False
            payload = json.loads(body.decode("utf-8", errors="strict"))
            return payload.get("status") == "ok"
    except Exception:
        return False


def _default_readiness_guard(
    session: ServerSession,
    evidence_root: Path,
    protocol: FrozenPilotProtocol,
) -> None:
    timeout = protocol.data["timeouts"]["server_startup_seconds"]
    deadline = time.monotonic() + timeout
    health_ref = Path(session.evidence_refs[0]).parent / "health-response-body.bin"
    while time.monotonic() < deadline:
        if session.poll() is not None:
            raise PilotIntegrityError("temporary server exited before readiness")
        if _default_health_probe(protocol, evidence_root, health_ref):
            architecture = protocol.data["architecture"]
            verify_started_server_ownership(
                session,
                host=architecture["host"],
                port=architecture["port"],
                health_probe=lambda: True,
            )
            return
        time.sleep(0.1)
    raise PilotIntegrityError("temporary server readiness timed out")


@dataclass(frozen=True)
class PilotCaseHistory:
    condition_id: str
    attempt: int
    semantic_execution_state: str
    execution: CaseExecution
    derivation_ref: str
    assessment_ref: str
    evidence_refs: tuple[str, ...]
    memory_sample: ProcessMemorySample
    http_status: int | None
    timed_out: bool


@dataclass(frozen=True)
class ConditionRunResult:
    experiment: dict[str, Any]
    histories: tuple[PilotCaseHistory, ...]
    durable_root: Path
    promoted_refs: tuple[str, ...]


@dataclass(frozen=True)
class PilotRunResult:
    protocol_sha256: str
    preflight: PreflightApproval
    conditions: tuple[ConditionRunResult, ...]


def semantic_execution_state(execution: CaseExecution) -> str:
    if execution.observation.state == "OUTPUT":
        return "COMPLETED_OUTPUT"
    return frozen_failure_state(execution.observation.failure_classification or "")


def _measurement(
    *,
    measurement_id: str,
    name: str,
    case_reference: str,
    chain_ref: str,
    method: str,
    value: int | bool | None = None,
    unit: str = "boolean",
    unavailable_reason: str | None = None,
) -> dict[str, Any]:
    if unavailable_reason is None:
        return {
            "measurement_id": measurement_id,
            "name": name,
            "observation_state": "MEASURED",
            "value": value,
            "unit": unit,
            "method": method,
            "case_ref": case_reference,
            "derivation_chain_ref": chain_ref,
        }
    return {
        "measurement_id": measurement_id,
        "name": name,
        "observation_state": "NOT_DETERMINABLE_FROM_RECORD",
        "unit": {
            "state": "NOT_DETERMINABLE_FROM_RECORD",
            "reason": unavailable_reason,
        },
        "method": method,
        "case_ref": case_reference,
        "derivation_chain_ref": chain_ref,
    }


def build_condition_experiment_record(
    *,
    protocol: FrozenPilotProtocol,
    record_plan: dict[str, Any],
    histories: list[PilotCaseHistory],
    started_at: str,
    completed_at: str,
    server_command: list[str],
    attempt_startup_duration_ns: list[int],
    total_procedure_duration_ns: int,
) -> dict[str, Any]:
    """Map observed histories into one condition-local schema-valid record."""

    condition_id = record_plan["condition_id"]
    condition = condition_by_id(protocol, condition_id)
    expected_histories = record_plan["expected_case_result_count"]
    if len(histories) != expected_histories:
        raise PilotRunAborted(
            f"{condition_id} has {len(histories)} histories, expected {expected_histories}"
        )
    if len(attempt_startup_duration_ns) != 2:
        raise PilotRunAborted("exactly two startup durations are required")
    procedure_ref = "PILOT-PROCEDURE@1"
    measurements: list[dict[str, Any]] = [
        {
            "measurement_id": pilot_execution_id(
                "measurement", condition_id, procedure_ref, attempt, "SERVER_STARTUP_NS"
            ),
            "name": "temporary server startup/load duration",
            "observation_state": "MEASURED",
            "value": duration,
            "unit": "ns",
            "method": "time.perf_counter_ns from process start return through owned health readiness",
        }
        for attempt, duration in enumerate(attempt_startup_duration_ns, start=1)
    ]
    measurements.append(
        {
            "measurement_id": pilot_execution_id(
                "measurement", condition_id, procedure_ref, 2, "TOTAL_PROCEDURE_NS"
            ),
            "name": "condition procedure duration",
            "observation_state": "MEASURED",
            "value": total_procedure_duration_ns,
            "unit": "ns",
            "method": "time.perf_counter_ns across both condition attempts including server lifecycle",
        }
    )
    case_results: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    derivation_refs: list[str] = []
    signatures: dict[int, list[dict[str, Any]]] = {1: [], 2: []}

    for history in histories:
        observation = history.execution.observation
        reference = observation.case_ref
        derivation_refs.append(history.derivation_ref)
        measurement_refs: list[str] = []
        duration_id = pilot_execution_id(
            "measurement", condition_id, reference, history.attempt, "DURATION_NS"
        )
        measurements.append(
            _measurement(
                measurement_id=duration_id,
                name="candidate invocation duration",
                value=history.execution.duration_ns,
                unit="ns",
                method="Python time.perf_counter_ns around adapter.invoke",
                case_reference=reference,
                chain_ref=history.derivation_ref,
            )
        )
        measurement_refs.append(duration_id)

        if history.semantic_execution_state == "COMPLETED_OUTPUT":
            match_id = pilot_execution_id(
                "measurement", condition_id, reference, history.attempt, "EXPECTATION_MATCH"
            )
            measurements.append(
                _measurement(
                    measurement_id=match_id,
                    name="deterministic expectation match",
                    value=bool(history.execution.assessment.expectation_matched),
                    method=history.execution.assessment.method,
                    case_reference=reference,
                    chain_ref=history.derivation_ref,
                )
            )
            measurement_refs.append(match_id)
            signatures[history.attempt].append(
                {
                    "case_ref": reference,
                    "semantic_execution_state": "COMPLETED_OUTPUT",
                    "extracted_text": observation.raw_output,
                }
            )
            record_state = "MEASURED"
        else:
            completed_id = pilot_execution_id(
                "measurement", condition_id, reference, history.attempt, "COMPLETED"
            )
            measurements.append(
                _measurement(
                    measurement_id=completed_id,
                    name="candidate invocation completed",
                    value=False,
                    method="trusted execution-state mapping from adapter failure",
                    case_reference=reference,
                    chain_ref=history.derivation_ref,
                )
            )
            measurement_refs.append(completed_id)
            signatures[history.attempt].append(
                {
                    "case_ref": reference,
                    "semantic_execution_state": history.semantic_execution_state,
                    "failure_classification": observation.failure_classification,
                    "timed_out": history.timed_out,
                    "http_status": history.http_status,
                }
            )
            failure_id = pilot_execution_id(
                "failure", condition_id, reference, history.attempt
            )
            failures.append(
                {
                    "failure_id": failure_id,
                    "classification": history.semantic_execution_state,
                    "description": observation.failure_description,
                    "case_ref": reference,
                    "derivation_chain_refs": [history.derivation_ref],
                }
            )
            record_state = "FAILED"

        sample = history.memory_sample
        for suffix, name, value in (
            ("PEAK_WORKING_SET_BYTES", "server PeakWorkingSetSize", sample.peak_working_set_bytes),
            ("PRIVATE_USAGE_BYTES", "server PrivateUsage", sample.private_usage_bytes),
        ):
            memory_id = pilot_execution_id(
                "measurement", condition_id, reference, history.attempt, suffix
            )
            measurements.append(
                _measurement(
                    measurement_id=memory_id,
                    name=name,
                    value=value,
                    unit="bytes",
                    method="Windows GetProcessMemoryInfo for the temporary server PID",
                    unavailable_reason=(
                        sample.reason if sample.observation_state != "MEASURED" else None
                    ),
                    case_reference=reference,
                    chain_ref=history.derivation_ref,
                )
            )
            measurement_refs.append(memory_id)
        vram_id = pilot_execution_id(
            "measurement", condition_id, reference, history.attempt, "PEAK_VRAM_BYTES"
        )
        measurements.append(
            _measurement(
                measurement_id=vram_id,
                name="peak process-attributable Vulkan VRAM",
                method="No reviewed process-attributable Vulkan VRAM surface exists",
                unavailable_reason=(
                    "Peak process-attributable Vulkan VRAM is not determinable from "
                    "the reviewed protocol surfaces."
                ),
                case_reference=reference,
                chain_ref=history.derivation_ref,
            )
        )
        measurement_refs.append(vram_id)
        case_results.append(
            {
                "case_ref": reference,
                "observation_state": record_state,
                "observed_output_ref": observation.artifact_ref,
                "measurement_refs": measurement_refs,
                "derivation_chain_refs": [history.derivation_ref],
                "notes": (
                    "Candidate text is retained as a measured assertion; its words do "
                    "not establish Foundry epistemic state."
                ),
            }
        )

    ordered_refs = protocol.data["corpus"]["case_refs"]
    first_signature = condition_attempt_signature(signatures[1], ordered_refs)
    second_signature = condition_attempt_signature(signatures[2], ordered_refs)
    return {
        "schema_version": "1.0.0",
        "experiment_id": record_plan["experiment_id"],
        "revision": 1,
        "evaluation_question": (
            "How does the accepted Qwen candidate behave on the frozen 18-case "
            f"corpus under condition {condition_id}?"
        ),
        "status": "COMPLETED",
        "capability_refs": [protocol.data["capability"]["capability_id"]],
        "artifact_refs": [
            protocol.data["capability"]["manifest_ref"],
            protocol.data["runtime"]["provenance_ref"],
        ],
        "case_refs": ordered_refs,
        "runtime": {
            "runtime_id": protocol.data["runtime"]["runtime_id"],
            "name": "llama.cpp llama-server",
            "version": protocol.data["runtime"]["version"],
            "arguments": server_command,
            "executable_hash_ref": protocol.data["runtime"]["entrypoint"]["sha256"],
        },
        "hardware": {
            "cpu": "AMD Ryzen 5 7600",
            "gpu": "AMD Radeon RX 7600",
            "vram_gb": 8,
            "ram_gb": 16,
        },
        "environment": {
            "operating_system": platform.platform(),
            "architecture": platform.machine(),
            "software_versions": {
                "python": platform.python_version(),
                "jsonschema": importlib.metadata.version("jsonschema"),
                "aurea_foundry_harness": HARNESS_VERSION,
                "pilot_implementation": protocol.data["implementation_version"],
            },
        },
        "parameters": {
            "condition_id": condition_id,
            "attempt_count": 2,
            "case_count_per_attempt": 18,
            "seed": condition["seed"],
            "sampling": condition["sampling"],
            "protocol_sha256": protocol.sha256,
            "no_post_result_tuning": True,
        },
        "started_at": started_at,
        "completed_at": completed_at,
        "results": {
            "measurements": measurements,
            "case_results": case_results,
            "failures": failures,
            "abstentions": [],
        },
        "derivation_chain_refs": sorted(derivation_refs),
        "repeatability": {
            "attempt_count": 2,
            "random_seeds": [condition["seed"], condition["seed"]],
            "reproduction_instructions": (
                ".\\.venv\\Scripts\\python.exe src\\run_qwen_pilot.py "
                "--execute-frozen-pilot --run-id <deliberate-run-id>"
            ),
            "identical_observations": first_signature == second_signature,
            "variation_notes": (
                "Compared only within this condition using the frozen ordered "
                "semantic-state/text-or-stable-failure signature."
            ),
            "related_experiment_refs": [record_plan["related_experiment_ref"]],
        },
        "limitations": [
            "Candidate output is measured experiment history and grants no standing.",
            "Expectation matching is deterministic and is not a learned judge.",
            "Peak process-attributable Vulkan VRAM remains NOT_DETERMINABLE_FROM_RECORD.",
            "The linked condition is reported separately and is not aggregated.",
        ],
    }


class PilotExecutionEngine:
    """Complete frozen two-condition/two-attempt production orchestration path."""

    def __init__(
        self,
        *,
        repository_root: Path,
        generated_run_root: Path,
        durable_records_root: Path,
        preflight_runner: Callable[[Path, FrozenPilotProtocol], PreflightApproval] = run_local_integrity_preflight,
        port_guard: Callable[[str, int], None] | None = None,
        server_factory: Callable[[list[str], Path, str, int], ServerSession] = _default_server_factory,
        readiness_guard: Callable[[ServerSession, Path, FrozenPilotProtocol], None] = _default_readiness_guard,
        transport_factory: Callable[[str, int], Any] | None = None,
        memory_probe: ProcessMemoryProbe | None = None,
        background_memory_sampling: bool = True,
        timestamp: Callable[[], str] = utc_now,
    ) -> None:
        from .real_model_pilot import assert_fixed_port_available

        self.repository_root = repository_root.resolve()
        self.generated_run_root = generated_run_root.resolve()
        self.durable_records_root = durable_records_root.resolve()
        self.preflight_runner = preflight_runner
        self.port_guard = port_guard or assert_fixed_port_available
        self.server_factory = server_factory
        self.readiness_guard = readiness_guard
        self.transport_factory = transport_factory or (
            lambda condition_id, attempt: LoopbackHttpTransport()
        )
        self.memory_probe = memory_probe or WindowsProcessMemoryProbe()
        self.background_memory_sampling = background_memory_sampling
        self.timestamp = timestamp

    def run(self) -> PilotRunResult:
        protocol = load_frozen_protocol(self.repository_root)
        if protocol.data["required_harness_version"] != HARNESS_VERSION:
            raise PilotIntegrityError("loaded harness differs from frozen protocol")
        catalog = SchemaCatalog(self.repository_root)
        cases = select_slm_cases(
            self.repository_root / protocol.data["corpus"]["root"], catalog
        )
        preflight = self.preflight_runner(self.repository_root, protocol)
        if not preflight.passed or preflight.protocol_sha256 != protocol.sha256:
            raise PilotIntegrityError("preflight did not approve the frozen protocol")
        command = build_server_command(self.repository_root, protocol)
        results = []
        for record_plan in protocol.data["experiment_records"]:
            results.append(
                self._run_condition(protocol, catalog, cases, preflight, command, record_plan)
            )
        return PilotRunResult(protocol.sha256, preflight, tuple(results))

    def _run_condition(
        self,
        protocol: FrozenPilotProtocol,
        catalog: SchemaCatalog,
        cases: list[dict[str, Any]],
        preflight: PreflightApproval,
        command: list[str],
        record_plan: dict[str, Any],
    ) -> ConditionRunResult:
        condition_id = record_plan["condition_id"]
        generated_root = self.generated_run_root / record_plan["experiment_id"]
        durable_root = self.durable_records_root / record_plan["experiment_id"]
        write_json(
            generated_root / "preflight" / "preflight.json",
            asdict(preflight),
        )
        started_at = self.timestamp()
        condition_started_ns = time.perf_counter_ns()
        startup_durations: list[int] = []
        histories: list[PilotCaseHistory] = []
        for attempt in (1, 2):
            architecture = protocol.data["architecture"]
            self.port_guard(architecture["host"], architecture["port"])
            try:
                startup_started_ns = time.perf_counter_ns()
                session = self.server_factory(command, generated_root, condition_id, attempt)
            except Exception as error:
                self._write_attempt_abort(
                    generated_root, condition_id, attempt, error, "FAILED_STARTUP", 0
                )
                raise PilotRunAborted(
                    f"FAILED_STARTUP before any case invocation: {type(error).__name__}: {error}"
                ) from error
            memory_recorder: ProcessMemoryRecorder | None = None
            try:
                self.readiness_guard(session, generated_root, protocol)
                startup_duration = time.perf_counter_ns() - startup_started_ns
                startup_durations.append(startup_duration)
                ready_ref = Path(session.evidence_refs[0]).parent / "ready.json"
                write_json(
                    generated_root / ready_ref,
                    {
                        "condition_id": condition_id,
                        "attempt": attempt,
                        "pid": session.pid,
                        "ready_at": self.timestamp(),
                        "startup_duration_ns": startup_duration,
                        "ownership_verified": True,
                    },
                )
                memory_recorder = ProcessMemoryRecorder(
                    self.memory_probe,
                    session.pid,
                    protocol.data["resource_measurement"]["sampling_interval_ms"],
                    background=self.background_memory_sampling,
                )
                memory_recorder.start()
                transport = self.transport_factory(condition_id, attempt)
                for case in cases:
                    if session.poll() is not None:
                        raise PilotRunAborted(
                            "temporary server exited during the ordered case pass"
                        )
                    adapter = RealModelPilotAdapter(
                        protocol=protocol,
                        preflight=preflight,
                        transport=transport,
                        evidence_directory=generated_root,
                        condition_id=condition_id,
                        attempt=attempt,
                    )
                    execution = execute_case(
                        case=case,
                        adapter=adapter,
                        assessor=PilotDeterministicAssessor(),
                        attempt=attempt,
                        output_directory=generated_root,
                        catalog=catalog,
                    )
                    state = semantic_execution_state(execution)
                    derivation_ref = (
                        Path("derivations")
                        / f"{execution.derivation_chain['derivation_chain_id']}.json"
                    ).as_posix()
                    assessment_ref = (
                        Path("assessments")
                        / f"{execution.observation.observation_id}.json"
                    ).as_posix()
                    write_json(generated_root / derivation_ref, execution.derivation_chain)
                    write_json(
                        generated_root / assessment_ref,
                        {
                            "observation_id": execution.observation.observation_id,
                            "expectation_matched": execution.assessment.expectation_matched,
                            "method": execution.assessment.method,
                            "parsed_output": execution.assessment.parsed_output,
                        },
                    )
                    if adapter.last_outcome is not None:
                        evidence = adapter.last_outcome.evidence
                    elif adapter.last_failure is not None and adapter.last_failure.evidence is not None:
                        evidence = adapter.last_failure.evidence
                    else:
                        raise PilotRunAborted("case execution lacks invocation evidence")
                    transport_metadata = load_json(
                        generated_root / evidence.transport_metadata_ref
                    )
                    histories.append(
                        PilotCaseHistory(
                            condition_id,
                            attempt,
                            state,
                            execution,
                            derivation_ref,
                            assessment_ref,
                            tuple(asdict(evidence).values()),
                            memory_recorder.sample_now(),
                            transport_metadata["http_status"],
                            transport_metadata["timed_out"],
                        )
                    )
            except Exception as error:
                invoked_count = sum(
                    history.attempt == attempt for history in histories
                )
                self._write_attempt_abort(
                    generated_root,
                    condition_id,
                    attempt,
                    error,
                    "FAILED_STARTUP" if invoked_count == 0 else "FAILED_TRANSPORT",
                    invoked_count,
                )
                raise PilotRunAborted(
                    f"condition attempt aborted before all cases: {type(error).__name__}: {error}"
                ) from error
            finally:
                if memory_recorder is not None:
                    memory_recorder.stop()
                    memory_ref = (
                        Path(session.evidence_refs[0]).parent / "process-memory.json"
                    )
                    write_json(
                        generated_root / memory_ref,
                        memory_recorder.as_record(),
                    )
                session.stop(protocol.data["timeouts"]["server_shutdown_seconds"])

        experiment = build_condition_experiment_record(
            protocol=protocol,
            record_plan=record_plan,
            histories=histories,
            started_at=started_at,
            completed_at=self.timestamp(),
            server_command=command,
            attempt_startup_duration_ns=startup_durations,
            total_procedure_duration_ns=(
                time.perf_counter_ns() - condition_started_ns
            ),
        )
        catalog.validate("experiment_record", experiment)
        write_json(generated_root / "experiment-record.v1.json", experiment)
        refs = sorted(
            path.relative_to(generated_root).as_posix()
            for path in generated_root.rglob("*")
            if path.is_file()
        )
        promote_evidence(generated_root, durable_root, refs)
        for ref in refs:
            resolve_promoted_ref(durable_root, ref)
        promoted_experiment = json.loads(
            (durable_root / "experiment-record.v1.json").read_text(encoding="utf-8")
        )
        catalog.validate("experiment_record", promoted_experiment)
        for result in promoted_experiment["results"]["case_results"]:
            resolve_promoted_ref(durable_root, result["observed_output_ref"])
            for ref in result["derivation_chain_refs"]:
                resolve_promoted_ref(durable_root, ref)
        return ConditionRunResult(
            promoted_experiment,
            tuple(histories),
            durable_root,
            tuple(refs),
        )

    @staticmethod
    def _write_attempt_abort(
        generated_root: Path,
        condition_id: str,
        attempt: int,
        error: Exception,
        semantic_state: str,
        invoked_case_count: int,
    ) -> None:
        """Preserve an aborted attempt without fabricating uninvoked histories."""

        reference = "PILOT-PROCEDURE@1"
        abort_ref = (
            Path("run-aborts") / condition_id / f"attempt-{attempt}.json"
        )
        write_json(
            generated_root / abort_ref,
            {
                "failure_id": pilot_execution_id(
                    "failure", condition_id, reference, attempt
                ),
                "semantic_execution_state": semantic_state,
                "classification": type(error).__name__,
                "description": str(error) or repr(error),
                "case_observations_created": invoked_case_count,
            },
        )
