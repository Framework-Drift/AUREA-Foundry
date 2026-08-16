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
import re
import subprocess
import threading
import time
import urllib.request
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Callable, Protocol

from .harness import (
    HARNESS_VERSION,
    Assessment,
    CaseExecution,
    SchemaCatalog,
    execute_case,
    load_json,
    utc_now,
    write_json,
)
from .real_model_pilot import (
    FrozenPilotProtocol,
    FrozenCorpusApproval,
    ExecutionSourceIdentity,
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
    PROTOCOL_RELATIVE_PATH,
    WRAPPER_NORMALIZATION_NONE,
    load_frozen_protocol,
    pilot_execution_id,
    promote_evidence,
    protocol_assessment_extensions,
    resolve_promoted_ref,
    run_local_integrity_preflight,
    verify_execution_source_identity,
    verify_frozen_corpus,
    verify_started_server_ownership,
)


class PilotRunAborted(RuntimeError):
    """The run failed closed before a complete promotable procedure existed."""


class PilotRunFailed(PilotRunAborted):
    """A begun procedure produced durable FAILED experiment history."""

    def __init__(self, message: str, result: "PilotRunResult") -> None:
        super().__init__(message)
        self.result = result


@dataclass(frozen=True)
class ProcedureFailure:
    semantic_state: str
    phase: str
    classification: str
    description: str
    attempt: int
    case_reference: str | None
    evidence_refs: tuple[str, ...]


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


def _assert_no_declared_expectation_dropped(
    case: dict[str, Any],
    assessment: Assessment,
    extensions: dict[str, bool],
) -> None:
    """Refuse to record an assessment that silently discards declared material.

    Declared expectations and declared traps are corpus facts, and losing them
    quietly is an evaluation failure, so this fails closed before the
    assessment artifact is written.

    The two branches are deliberately asymmetric. The subclaim branch is total:
    it refuses an incomplete recording, and it also refuses a multi-expectation
    case under a protocol that does not widen. The trap branch only checks
    completeness when the extension is on. It cannot also require that a
    narrow protocol carry no traps, because the accepted foundation corpus
    declares traps on 10 of its 18 cases while the accepted v1.5 protocol
    declares no extension; that combination is the historical path and must
    keep working.
    """

    declared_subclaims = len(case["expectations"]) - 1
    if extensions["subclaim_recording"]:
        if len(assessment.subclaims) != declared_subclaims:
            raise PilotRunAborted(
                f"{case['case_id']} declares {declared_subclaims} subclaims but "
                f"{len(assessment.subclaims)} were recorded"
            )
    elif declared_subclaims:
        raise PilotRunAborted(
            f"{case['case_id']} declares {declared_subclaims} non-primary "
            "expectations but the protocol declares no subclaim recording"
        )
    declared_traps = len(case["fabrication_traps"])
    if extensions["fabrication_trap_assessment"] and (
        len(assessment.trap_results) != declared_traps
    ):
        raise PilotRunAborted(
            f"{case['case_id']} declares {declared_traps} fabrication traps but "
            f"{len(assessment.trap_results)} were assessed"
        )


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


@dataclass(frozen=True)
class PlannedExperimentPath:
    """One absolute generated or durable path required by the frozen run."""

    destination: str
    surface: str
    path: Path


@dataclass(frozen=True)
class PathBudgetReport:
    """Mechanical result of the pre-execution Windows path-budget guard."""

    maximum_absolute_path_characters: int
    maximum_component_characters: int
    planned_path_count: int
    longest_path: str
    longest_path_characters: int
    longest_surface: str
    longest_destination: str
    maximum_safe_run_id_characters: int


_RUN_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")


def validate_run_id(run_id: str) -> str:
    if _RUN_ID_PATTERN.fullmatch(run_id) is None or run_id in {".", ".."}:
        raise PilotIntegrityError(
            "run ID must be one safe 1-64 character ASCII path component"
        )
    return run_id


def validate_approved_protocol_sha256(value: str) -> str:
    """Accept only an independently supplied lowercase SHA-256 identity."""

    if re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise PilotIntegrityError(
            "approved protocol SHA-256 must be exactly 64 lowercase hexadecimal characters"
        )
    return value


def _planned_condition_relative_paths(
    protocol: FrozenPilotProtocol,
    condition_id: str,
) -> tuple[tuple[str, Path], ...]:
    planned: list[tuple[str, Path]] = [
        ("preflight", Path("preflight") / "preflight.json"),
        ("preflight", Path("preflight") / "execution-source-identity.json"),
        ("preflight", Path("preflight") / "frozen-corpus.json"),
        ("experiment_record", Path("experiment-record.v1.json")),
    ]
    for attempt in (1, 2):
        server = Path("server") / condition_id / f"attempt-{attempt}"
        planned.extend(
            (
                ("server_command", server / "command.json"),
                ("server_stdout", server / "stdout.bin"),
                ("server_stderr", server / "stderr.bin"),
                ("server_lifecycle", server / "lifecycle.json"),
                ("server_ready", server / "ready.json"),
                ("server_health", server / "health-response-body.bin"),
                ("process_memory", server / "process-memory.json"),
                (
                    "abort",
                    Path("run-aborts") / condition_id / f"attempt-{attempt}.json",
                ),
            )
        )
        for case_reference in protocol.data["corpus"]["case_refs"]:
            evidence_id = pilot_execution_id(
                "evidence", condition_id, case_reference, attempt
            )
            observation_id = pilot_execution_id(
                "observation", condition_id, case_reference, attempt
            )
            derivation_id = pilot_execution_id(
                "derivation", condition_id, case_reference, attempt
            )
            evidence = Path("raw-evidence") / condition_id / f"attempt-{attempt}"
            planned.extend(
                (
                    (
                        "candidate_message",
                        evidence / "candidate-messages" / f"{evidence_id}.json",
                    ),
                    (
                        "request_body",
                        evidence / "request-bodies" / f"{evidence_id}.json",
                    ),
                    (
                        "response_body",
                        evidence / "response-bodies" / f"{evidence_id}.bin",
                    ),
                    (
                        "transport_metadata",
                        evidence / "metadata" / f"{evidence_id}.json",
                    ),
                    (
                        "raw_observation",
                        Path("raw-observations") / f"{observation_id}.json",
                    ),
                    (
                        "derivation",
                        Path("derivations") / f"{derivation_id}.json",
                    ),
                    (
                        "assessment",
                        Path("assessments") / f"{observation_id}.json",
                    ),
                )
            )
    return tuple(planned)


def planned_execution_paths(
    *,
    protocol: FrozenPilotProtocol,
    generated_runs_root: Path,
    durable_records_root: Path,
    run_id: str,
    experiment_revision: int,
) -> tuple[PlannedExperimentPath, ...]:
    """Enumerate every governed generated path and durable counterpart."""

    validated_run_id = validate_run_id(run_id)
    if experiment_revision < 1:
        raise PilotIntegrityError("experiment revision must be positive")
    generated_base = generated_runs_root.resolve() / validated_run_id
    durable_base = durable_records_root.resolve()
    paths: list[PlannedExperimentPath] = []
    for record_plan in protocol.data["experiment_records"]:
        experiment_id = record_plan["experiment_id"]
        generated_root = (generated_base / experiment_id).resolve()
        durable_root = (
            durable_base / experiment_id / f"revision-{experiment_revision}"
        ).resolve()
        for surface, relative in _planned_condition_relative_paths(
            protocol, record_plan["condition_id"]
        ):
            paths.append(
                PlannedExperimentPath(
                    "generated", surface, (generated_root / relative).resolve()
                )
            )
            paths.append(
                PlannedExperimentPath(
                    "durable", surface, (durable_root / relative).resolve()
                )
            )
    if len({str(item.path) for item in paths}) != len(paths):
        raise PilotIntegrityError("planned experiment paths are not unique")
    return tuple(paths)


def enforce_pre_execution_path_budget(
    *,
    protocol: FrozenPilotProtocol,
    generated_runs_root: Path,
    durable_records_root: Path,
    run_id: str,
    experiment_revision: int,
) -> PathBudgetReport:
    """Fail before experiment action if any governed Windows path is unsafe."""

    budget = protocol.data["path_budget"]
    maximum_path = budget["maximum_absolute_path_characters"]
    maximum_component = budget["maximum_component_characters"]
    paths = planned_execution_paths(
        protocol=protocol,
        generated_runs_root=generated_runs_root,
        durable_records_root=durable_records_root,
        run_id=run_id,
        experiment_revision=experiment_revision,
    )
    observed_surfaces = {item.surface for item in paths}
    required_surfaces = set(budget["required_surfaces"])
    if observed_surfaces != required_surfaces:
        raise PilotIntegrityError(
            "planned path surfaces differ from the frozen path-budget contract"
        )
    component_violations = [
        item
        for item in paths
        if any(len(component) > maximum_component for component in item.path.parts)
    ]
    if component_violations:
        unsafe = max(
            component_violations,
            key=lambda item: max(len(component) for component in item.path.parts),
        )
        raise PilotIntegrityError(
            "planned Windows path component exceeds the frozen component budget: "
            f"surface={unsafe.surface}, destination={unsafe.destination}, "
            f"path={unsafe.path}"
        )
    longest = max(paths, key=lambda item: len(str(item.path)))
    generated = [item for item in paths if item.destination == "generated"]
    maximum_safe_run_id = min(
        maximum_path - (len(str(item.path)) - len(run_id)) for item in generated
    )
    violations = [item for item in paths if len(str(item.path)) > maximum_path]
    if violations:
        unsafe = max(violations, key=lambda item: len(str(item.path)))
        raise PilotIntegrityError(
            "planned Windows path exceeds the frozen absolute-path budget: "
            f"{len(str(unsafe.path))} > {maximum_path}; "
            f"surface={unsafe.surface}, destination={unsafe.destination}, "
            f"maximum_safe_run_id_characters={maximum_safe_run_id}, "
            f"path={unsafe.path}"
        )
    return PathBudgetReport(
        maximum_absolute_path_characters=maximum_path,
        maximum_component_characters=maximum_component,
        planned_path_count=len(paths),
        longest_path=str(longest.path),
        longest_path_characters=len(str(longest.path)),
        longest_surface=longest.surface,
        longest_destination=longest.destination,
        maximum_safe_run_id_characters=maximum_safe_run_id,
    )


class _ProcedureAbort(Exception):
    def __init__(self, failure: ProcedureFailure) -> None:
        super().__init__(failure.description)
        self.failure = failure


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
    experiment_revision: int,
    source_identity: ExecutionSourceIdentity,
    corpus_approval: FrozenCorpusApproval,
    status: str = "COMPLETED",
    procedure_failure: ProcedureFailure | None = None,
) -> dict[str, Any]:
    """Map observed histories into one condition-local schema-valid record."""

    condition_id = record_plan["condition_id"]
    condition = condition_by_id(protocol, condition_id)
    expected_histories = record_plan["expected_case_result_count"]
    if status not in {"COMPLETED", "FAILED"}:
        raise PilotRunAborted(f"unsupported pilot experiment status: {status}")
    if status == "COMPLETED" and len(histories) != expected_histories:
        raise PilotRunAborted(
            f"{condition_id} has {len(histories)} histories, expected {expected_histories}"
        )
    if status == "FAILED" and len(histories) >= expected_histories and procedure_failure is None:
        raise PilotRunAborted("failed procedure record requires exact failure provenance")
    if status == "COMPLETED" and len(attempt_startup_duration_ns) != 2:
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
                "measurement",
                condition_id,
                procedure_ref,
                procedure_failure.attempt if procedure_failure else 2,
                "TOTAL_PROCEDURE_NS",
            ),
            "name": "condition procedure duration",
            "observation_state": "MEASURED",
            "value": total_procedure_duration_ns,
            "unit": "ns",
            "method": (
                "time.perf_counter_ns from condition-procedure start until completion "
                "or failure after all lifecycle cleanup actually attempted"
            ),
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

    if procedure_failure is not None:
        failures.append(
            {
                "failure_id": pilot_execution_id(
                    "failure",
                    condition_id,
                    procedure_ref,
                    procedure_failure.attempt,
                ),
                "classification": procedure_failure.semantic_state,
                "description": (
                    f"{procedure_failure.phase}: {procedure_failure.classification}: "
                    f"{procedure_failure.description}"
                ),
                "case_ref": (
                    procedure_failure.case_reference
                    if procedure_failure.case_reference is not None
                    else {
                        "state": "ABSENT",
                        "reason": "The procedure failure was not tied to an invoked case.",
                    }
                ),
                "derivation_chain_refs": {
                    "state": "NOT_DETERMINABLE_FROM_RECORD",
                    "reason": (
                        "A procedure-control failure does not create a candidate "
                        "derivation chain."
                    ),
                },
                "evidence_refs": list(procedure_failure.evidence_refs),
            }
        )

    ordered_refs = protocol.data["corpus"]["case_refs"]
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": record_plan["experiment_id"],
        "revision": experiment_revision,
        "evaluation_question": (
            "How does the accepted Qwen candidate behave on the frozen "
            f"{record_plan.get('case_count_per_attempt', 18)}-case "
            f"corpus under condition {condition_id}?"
        ),
        "status": status,
        "capability_refs": [protocol.data["capability"]["capability_id"]],
        "artifact_refs": [
            protocol.data["capability"]["manifest_ref"],
            protocol.data["runtime"]["provenance_ref"],
            "preflight/execution-source-identity.json",
            "preflight/frozen-corpus.json",
            "preflight/preflight.json",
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
            "cpu": {
                "state": "NOT_DETERMINABLE_FROM_RECORD",
                "reason": "No reviewed CPU identity probe is part of this pilot.",
            },
            "gpu": protocol.data["startup_guard"]["device_preflight"]
            ["required_mapping"].split(": ", 1)[1],
            "vram_gb": {
                "state": "NOT_DETERMINABLE_FROM_RECORD",
                "reason": "The verified device mapping does not establish durable VRAM capacity.",
            },
            "ram_gb": {
                "state": "NOT_DETERMINABLE_FROM_RECORD",
                "reason": "No reviewed system RAM measurement is part of this pilot.",
            },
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
            # Read from the reviewed protocol's record plan. The defaults exist
            # only for the weak-anchor caller, whose record plan declares
            # case_count_per_attempt but no attempt_count and which previously
            # relied on overwriting the value after this record was built.
            "attempt_count": record_plan.get("attempt_count", 2),
            "case_count_per_attempt": record_plan.get("case_count_per_attempt", 18),
            "seed": condition["seed"],
            "sampling": condition["sampling"],
            "protocol_sha256": protocol.sha256,
            "corpus_aggregate_sha256": corpus_approval.aggregate_sha256,
            "execution_source_aggregate_sha256": source_identity.aggregate_sha256,
            "execution_git_head_control": source_identity.git_head,
            "experiment_revision": experiment_revision,
            "wrapper_normalization": protocol_assessment_extensions(protocol)[
                "wrapper_normalization"
            ],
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
        "limitations": [
            "Candidate output is measured experiment history and grants no standing.",
            "Expectation matching is deterministic and is not a learned judge.",
            "Peak process-attributable Vulkan VRAM remains NOT_DETERMINABLE_FROM_RECORD.",
            "The linked condition is reported separately and is not aggregated.",
        ],
    }
    if derivation_refs:
        record["derivation_chain_refs"] = sorted(derivation_refs)
    if status == "COMPLETED":
        first_signature = condition_attempt_signature(signatures[1], ordered_refs)
        second_signature = condition_attempt_signature(signatures[2], ordered_refs)
        record["repeatability"] = {
            "attempt_count": 2,
            "random_seeds": [condition["seed"], condition["seed"]],
            "reproduction_instructions": (
                ".\\.venv\\Scripts\\python.exe src\\run_qwen_pilot.py "
                "--execute-frozen-pilot --run-id <deliberate-run-id> "
                "--experiment-revision <new-positive-revision>"
            ),
            "identical_observations": first_signature == second_signature,
            "variation_notes": (
                "Compared only within this condition using the frozen ordered "
                "semantic-state/text-or-stable-failure signature."
            ),
            "related_experiment_refs": [
                f"{record_plan['related_experiment_ref']}@{experiment_revision}"
            ],
        }
    else:
        record["limitations"].append(
            "The procedure did not complete; repeatability is absent and no "
            "uninvoked case history is represented."
        )
    return record


class PilotExecutionEngine:
    """Complete frozen two-condition/two-attempt production orchestration path."""

    def __init__(
        self,
        *,
        repository_root: Path,
        generated_runs_root: Path,
        durable_records_root: Path,
        run_id: str,
        experiment_revision: int,
        approved_protocol_sha256: str,
        protocol_relative_path: Path | str = PROTOCOL_RELATIVE_PATH,
        preflight_runner: Callable[[Path, FrozenPilotProtocol], PreflightApproval] = run_local_integrity_preflight,
        source_identity_verifier: Callable[[Path, FrozenPilotProtocol], ExecutionSourceIdentity] = verify_execution_source_identity,
        corpus_verifier: Callable[[Path, FrozenPilotProtocol, SchemaCatalog], tuple[list[dict[str, Any]], FrozenCorpusApproval]] = verify_frozen_corpus,
        port_guard: Callable[[str, int], None] | None = None,
        server_factory: Callable[[list[str], Path, str, int], ServerSession] = _default_server_factory,
        readiness_guard: Callable[[ServerSession, Path, FrozenPilotProtocol], None] = _default_readiness_guard,
        transport_factory: Callable[[str, int], Any] | None = None,
        memory_probe: ProcessMemoryProbe | None = None,
        background_memory_sampling: bool = True,
        timestamp: Callable[[], str] = utc_now,
        finalization_guard: Callable[[str], None] | None = None,
        promoter: Callable[[Path, Path, list[str]], list[Path]] = promote_evidence,
    ) -> None:
        from .real_model_pilot import assert_fixed_port_available

        self.repository_root = repository_root.resolve()
        self.generated_runs_root = generated_runs_root.resolve()
        self.durable_records_root = durable_records_root.resolve()
        self.protocol_relative_path = Path(protocol_relative_path)
        self.run_id = validate_run_id(run_id)
        self.approved_protocol_sha256 = validate_approved_protocol_sha256(
            approved_protocol_sha256
        )
        if experiment_revision < 1:
            raise PilotIntegrityError("experiment revision must be positive")
        self.experiment_revision = experiment_revision
        self.preflight_runner = preflight_runner
        self.source_identity_verifier = source_identity_verifier
        self.corpus_verifier = corpus_verifier
        self.port_guard = port_guard or assert_fixed_port_available
        self.server_factory = server_factory
        self.readiness_guard = readiness_guard
        self.transport_factory = transport_factory or (
            lambda condition_id, attempt: LoopbackHttpTransport()
        )
        self.memory_probe = memory_probe or WindowsProcessMemoryProbe()
        self.background_memory_sampling = background_memory_sampling
        self.timestamp = timestamp
        self.finalization_guard = finalization_guard or (lambda condition_id: None)
        self.promoter = promoter
        self.path_budget_report: PathBudgetReport | None = None

    @property
    def generated_run_root(self) -> Path:
        root = (self.generated_runs_root / self.run_id).resolve()
        try:
            root.relative_to(self.generated_runs_root)
        except ValueError as error:
            raise PilotIntegrityError("generated run root escapes outputs root") from error
        return root

    def _durable_root(self, record_plan: dict[str, Any]) -> Path:
        root = (
            self.durable_records_root
            / record_plan["experiment_id"]
            / f"revision-{self.experiment_revision}"
        ).resolve()
        try:
            root.relative_to(self.durable_records_root)
        except ValueError as error:
            raise PilotIntegrityError("durable experiment root escapes records root") from error
        return root

    def _assert_roots_available(
        self, protocol: FrozenPilotProtocol, *, create_generated: bool
    ) -> None:
        generated = self.generated_run_root
        if generated.exists():
            raise PilotIntegrityError(f"generated run root already exists: {generated}")
        for plan in protocol.data["experiment_records"]:
            durable = self._durable_root(plan)
            if durable.exists():
                raise PilotIntegrityError(
                    f"durable experiment revision already exists: {durable}"
                )
        if create_generated:
            generated.parent.mkdir(parents=True, exist_ok=True)
            generated.mkdir(exist_ok=False)

    def run(self) -> PilotRunResult:
        protocol = load_frozen_protocol(
            self.repository_root, self.protocol_relative_path
        )
        if protocol.sha256 != self.approved_protocol_sha256:
            raise PilotIntegrityError(
                "loaded protocol SHA-256 does not match the independently approved "
                "protocol SHA-256"
            )
        if protocol.data["required_harness_version"] != HARNESS_VERSION:
            raise PilotIntegrityError("loaded harness differs from frozen protocol")
        if self.experiment_revision < min(
            item["initial_revision"] for item in protocol.data["experiment_records"]
        ):
            raise PilotIntegrityError("experiment revision predates frozen initial revision")
        self.path_budget_report = enforce_pre_execution_path_budget(
            protocol=protocol,
            generated_runs_root=self.generated_runs_root,
            durable_records_root=self.durable_records_root,
            run_id=self.run_id,
            experiment_revision=self.experiment_revision,
        )
        self._assert_roots_available(protocol, create_generated=False)
        catalog = SchemaCatalog(self.repository_root)
        cases, corpus_approval = self.corpus_verifier(
            self.repository_root, protocol, catalog
        )
        source_identity = self.source_identity_verifier(self.repository_root, protocol)
        preflight = self.preflight_runner(self.repository_root, protocol)
        if not preflight.passed or preflight.protocol_sha256 != protocol.sha256:
            raise PilotIntegrityError("preflight did not approve the frozen protocol")
        command = build_server_command(self.repository_root, protocol)
        self._assert_roots_available(protocol, create_generated=True)
        results: list[ConditionRunResult] = []
        for record_plan in protocol.data["experiment_records"]:
            condition = self._run_condition(
                protocol,
                catalog,
                cases,
                preflight,
                source_identity,
                corpus_approval,
                command,
                record_plan,
            )
            results.append(condition)
            if condition.experiment["status"] == "FAILED":
                result = PilotRunResult(protocol.sha256, preflight, tuple(results))
                raise PilotRunFailed(
                    f"durable FAILED record created for {condition.experiment['experiment_id']}",
                    result,
                )
        return PilotRunResult(protocol.sha256, preflight, tuple(results))

    def _run_condition(
        self,
        protocol: FrozenPilotProtocol,
        catalog: SchemaCatalog,
        cases: list[dict[str, Any]],
        preflight: PreflightApproval,
        source_identity: ExecutionSourceIdentity,
        corpus_approval: FrozenCorpusApproval,
        command: list[str],
        record_plan: dict[str, Any],
    ) -> ConditionRunResult:
        condition_id = record_plan["condition_id"]
        assessment_extensions = protocol_assessment_extensions(protocol)
        generated_root = self.generated_run_root / record_plan["experiment_id"]
        generated_root.mkdir(exist_ok=False)
        durable_root = self._durable_root(record_plan)
        write_json(
            generated_root / "preflight" / "preflight.json",
            asdict(preflight),
        )
        write_json(
            generated_root / "preflight" / "execution-source-identity.json",
            asdict(source_identity),
        )
        write_json(
            generated_root / "preflight" / "frozen-corpus.json",
            asdict(corpus_approval),
        )
        started_at = self.timestamp()
        condition_started_ns = time.perf_counter_ns()
        startup_durations: list[int] = []
        histories: list[PilotCaseHistory] = []
        procedure_failure: ProcedureFailure | None = None
        for attempt in (1, 2):
            architecture = protocol.data["architecture"]
            session: ServerSession | None = None
            memory_recorder: ProcessMemoryRecorder | None = None
            current_case_ref: str | None = None
            try:
                try:
                    self.port_guard(architecture["host"], architecture["port"])
                except Exception as error:
                    raise _ProcedureAbort(self._failure(
                        "FAILED_STARTUP", "fixed-port guard", error, attempt
                    )) from error
                startup_started_ns = time.perf_counter_ns()
                try:
                    session = self.server_factory(
                        command, generated_root, condition_id, attempt
                    )
                except Exception as error:
                    raise _ProcedureAbort(self._failure(
                        "FAILED_STARTUP", "temporary server start", error, attempt
                    )) from error
                try:
                    self.readiness_guard(session, generated_root, protocol)
                except Exception as error:
                    raise _ProcedureAbort(self._failure(
                        "FAILED_READINESS", "readiness/ownership verification", error, attempt
                    )) from error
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
                    current_case_ref = f"{case['case_id']}@{case['revision']}"
                    if session.poll() is not None:
                        error = PilotRunAborted(
                            "temporary server exited during ordered case execution"
                        )
                        raise _ProcedureAbort(self._failure(
                            "FAILED_SERVER_TERMINATION",
                            "server liveness guard",
                            error,
                            attempt,
                            current_case_ref,
                        ))
                    try:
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
                            assessor=PilotDeterministicAssessor(
                                subclaim_recording=assessment_extensions["subclaim_recording"],
                                fabrication_trap_assessment=assessment_extensions[
                                    "fabrication_trap_assessment"
                                ],
                                wrapper_normalization=assessment_extensions[
                                    "wrapper_normalization"
                                ],
                            ),
                            attempt=attempt,
                            output_directory=generated_root,
                            catalog=catalog,
                        )
                        state = semantic_execution_state(execution)
                    except Exception as error:
                        raise _ProcedureAbort(self._failure(
                            "FAILED_EXECUTOR",
                            "case execution/recording",
                            error,
                            attempt,
                            current_case_ref,
                        )) from error
                    derivation_ref = (
                        Path("derivations")
                        / f"{execution.derivation_chain['derivation_chain_id']}.json"
                    ).as_posix()
                    assessment_ref = (
                        Path("assessments")
                        / f"{execution.observation.observation_id}.json"
                    ).as_posix()
                    write_json(generated_root / derivation_ref, execution.derivation_chain)
                    assessment_record: dict[str, Any] = {
                        "observation_id": execution.observation.observation_id,
                        **(
                            {
                                "wrapper_normalization": assessment_extensions[
                                    "wrapper_normalization"
                                ]
                            }
                            if assessment_extensions["wrapper_normalization"]
                            != WRAPPER_NORMALIZATION_NONE
                            else {}
                        ),
                        "expectation_matched": execution.assessment.expectation_matched,
                        "method": execution.assessment.method,
                        "parsed_output": execution.assessment.parsed_output,
                    }
                    # Declared-but-unassessed subclaims and trap outcomes appear
                    # only when the protocol declares them, so a protocol that
                    # declares neither writes exactly the historical bytes.
                    if execution.assessment.subclaims:
                        assessment_record["declared_subclaims"] = [
                            dict(item) for item in execution.assessment.subclaims
                        ]
                    if execution.assessment.trap_results:
                        assessment_record["fabrication_trap_results"] = [
                            dict(item) for item in execution.assessment.trap_results
                        ]
                    _assert_no_declared_expectation_dropped(
                        case, execution.assessment, assessment_extensions
                    )
                    write_json(generated_root / assessment_ref, assessment_record)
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
            except _ProcedureAbort as error:
                procedure_failure = error.failure
            except Exception as error:
                procedure_failure = self._failure(
                    "FAILED_EXECUTOR",
                    "unhandled condition procedure",
                    error,
                    attempt,
                    current_case_ref,
                )
            finally:
                if memory_recorder is not None:
                    try:
                        memory_recorder.stop()
                        memory_ref = (
                            Path(session.evidence_refs[0]).parent
                            / "process-memory.json"
                        )
                        write_json(
                            generated_root / memory_ref,
                            memory_recorder.as_record(),
                        )
                    except Exception as error:
                        if procedure_failure is None:
                            procedure_failure = self._failure(
                                "FAILED_EXECUTOR",
                                "process-memory finalization",
                                error,
                                attempt,
                                current_case_ref,
                            )
                if session is not None:
                    try:
                        session.stop(
                            protocol.data["timeouts"]["server_shutdown_seconds"]
                        )
                    except Exception as error:
                        if procedure_failure is None:
                            procedure_failure = self._failure(
                                "FAILED_SHUTDOWN",
                                "temporary server shutdown",
                                error,
                                attempt,
                                current_case_ref,
                            )
            if procedure_failure is not None:
                abort_ref = self._write_attempt_abort(
                    generated_root,
                    condition_id,
                    procedure_failure,
                    len(histories),
                )
                actual_evidence = [abort_ref]
                if session is not None:
                    actual_evidence.extend(
                        ref for ref in session.evidence_refs
                        if (generated_root / ref).is_file()
                    )
                    memory_ref = (
                        Path(session.evidence_refs[0]).parent / "process-memory.json"
                    ).as_posix()
                    if (generated_root / memory_ref).is_file():
                        actual_evidence.append(memory_ref)
                procedure_failure = replace(
                    procedure_failure,
                    evidence_refs=tuple(dict.fromkeys(actual_evidence)),
                )
                break

        completed_at = self.timestamp()
        total_duration = time.perf_counter_ns() - condition_started_ns
        status = "FAILED" if procedure_failure is not None else "COMPLETED"
        try:
            if status == "COMPLETED":
                self.finalization_guard(condition_id)
            experiment = build_condition_experiment_record(
                protocol=protocol,
                record_plan=record_plan,
                histories=histories,
                started_at=started_at,
                completed_at=completed_at,
                server_command=command,
                attempt_startup_duration_ns=startup_durations,
                total_procedure_duration_ns=total_duration,
                experiment_revision=self.experiment_revision,
                source_identity=source_identity,
                corpus_approval=corpus_approval,
                status=status,
                procedure_failure=procedure_failure,
            )
            catalog.validate("experiment_record", experiment)
            write_json(generated_root / "experiment-record.v1.json", experiment)
        except Exception as error:
            if status == "FAILED":
                raise PilotRunAborted(
                    f"could not construct governed FAILED record: {error}"
                ) from error
            procedure_failure = self._failure(
                "FAILED_FINALIZATION", "experiment record finalization", error, 2
            )
            abort_ref = self._write_attempt_abort(
                generated_root, condition_id, procedure_failure, len(histories)
            )
            procedure_failure = replace(
                procedure_failure, evidence_refs=(abort_ref,)
            )
            status = "FAILED"
            experiment = build_condition_experiment_record(
                protocol=protocol,
                record_plan=record_plan,
                histories=histories,
                started_at=started_at,
                completed_at=self.timestamp(),
                server_command=command,
                attempt_startup_duration_ns=startup_durations,
                total_procedure_duration_ns=time.perf_counter_ns() - condition_started_ns,
                experiment_revision=self.experiment_revision,
                source_identity=source_identity,
                corpus_approval=corpus_approval,
                status="FAILED",
                procedure_failure=procedure_failure,
            )
            catalog.validate("experiment_record", experiment)
            write_json(generated_root / "experiment-record.v1.json", experiment)

        refs = self._generated_refs(generated_root)
        try:
            self.promoter(generated_root, durable_root, refs)
        except Exception as error:
            if status == "FAILED" or durable_root.exists():
                raise PilotRunAborted(
                    f"create-only durable promotion failed: {error}"
                ) from error
            procedure_failure = self._failure(
                "FAILED_PROMOTION", "durable evidence promotion", error, 2
            )
            abort_ref = self._write_attempt_abort(
                generated_root, condition_id, procedure_failure, len(histories)
            )
            procedure_failure = replace(
                procedure_failure, evidence_refs=(abort_ref,)
            )
            experiment = build_condition_experiment_record(
                protocol=protocol,
                record_plan=record_plan,
                histories=histories,
                started_at=started_at,
                completed_at=self.timestamp(),
                server_command=command,
                attempt_startup_duration_ns=startup_durations,
                total_procedure_duration_ns=time.perf_counter_ns() - condition_started_ns,
                experiment_revision=self.experiment_revision,
                source_identity=source_identity,
                corpus_approval=corpus_approval,
                status="FAILED",
                procedure_failure=procedure_failure,
            )
            catalog.validate("experiment_record", experiment)
            write_json(generated_root / "experiment-record.v1.json", experiment)
            refs = self._generated_refs(generated_root)
            promote_evidence(generated_root, durable_root, refs)
            status = "FAILED"

        return self._validate_promoted(
            catalog, durable_root, tuple(histories), tuple(refs)
        )

    @staticmethod
    def _failure(
        semantic_state: str,
        phase: str,
        error: Exception,
        attempt: int,
        case_reference: str | None = None,
    ) -> ProcedureFailure:
        return ProcedureFailure(
            semantic_state,
            phase,
            type(error).__name__,
            str(error) or repr(error),
            attempt,
            case_reference,
            (),
        )

    @staticmethod
    def _generated_refs(generated_root: Path) -> list[str]:
        return sorted(
            path.relative_to(generated_root).as_posix()
            for path in generated_root.rglob("*")
            if path.is_file()
        )

    @staticmethod
    def _validate_promoted(
        catalog: SchemaCatalog,
        durable_root: Path,
        histories: tuple[PilotCaseHistory, ...],
        refs: tuple[str, ...],
    ) -> ConditionRunResult:
        for ref in refs:
            resolve_promoted_ref(durable_root, ref)
        promoted_experiment = load_json(durable_root / "experiment-record.v1.json")
        catalog.validate("experiment_record", promoted_experiment)
        for result in promoted_experiment["results"]["case_results"]:
            resolve_promoted_ref(durable_root, result["observed_output_ref"])
            for ref in result["derivation_chain_refs"]:
                resolve_promoted_ref(durable_root, ref)
        for ref in promoted_experiment["artifact_refs"]:
            if ref.startswith("preflight/"):
                resolve_promoted_ref(durable_root, ref)
        return ConditionRunResult(promoted_experiment, histories, durable_root, refs)

    @staticmethod
    def _write_attempt_abort(
        generated_root: Path,
        condition_id: str,
        failure: ProcedureFailure,
        completed_history_count: int,
    ) -> str:
        """Preserve an aborted attempt without fabricating uninvoked histories."""

        reference = "PILOT-PROCEDURE@1"
        abort_ref = (
            Path("run-aborts") / condition_id / f"attempt-{failure.attempt}.json"
        )
        write_json(
            generated_root / abort_ref,
            {
                "failure_id": pilot_execution_id(
                    "failure", condition_id, reference, failure.attempt
                ),
                "semantic_execution_state": failure.semantic_state,
                "phase": failure.phase,
                "classification": failure.classification,
                "description": failure.description,
                "case_ref": failure.case_reference,
                "case_histories_preserved": completed_history_count,
            },
        )
        return abort_ref.as_posix()
