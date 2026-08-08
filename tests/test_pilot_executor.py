"""No-model production-engine dress rehearsal for the frozen Qwen pilot."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from src.aurea_foundry.harness import HARNESS_VERSION, SchemaCatalog, execute_case, load_json, write_json
from src.aurea_foundry.pilot_executor import (
    PilotExecutionEngine,
    PilotRunAborted,
    ProcessMemorySample,
    WindowsProcessMemoryProbe,
    frozen_failure_state,
)
from src.aurea_foundry.real_model_pilot import (
    INFORMATION_STATE_TOKENS,
    FrozenPilotProtocol,
    PilotDeterministicAssessor,
    PilotIntegrityError,
    PreflightApproval,
    RealModelPilotAdapter,
    TransportResult,
    canonical_json_bytes,
    case_ref,
    load_frozen_protocol,
    pilot_execution_id,
    resolve_promoted_ref,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = REPOSITORY_ROOT / "corpora" / "candidate-capability-evaluation-v1.0.0" / "cases"


def _approval(protocol: FrozenPilotProtocol) -> PreflightApproval:
    return PreflightApproval(
        passed=True,
        protocol_sha256=protocol.sha256,
        checked_at="2026-08-08T21:00:00Z",
        observed_files={},
        runtime_version_output="version: 10330 (687e77892)",
        device_enumeration_output=(
            "Available devices:\r\n"
            "  Vulkan0: AMD Radeon RX 7600 (8176 MiB, 7000 MiB free)\r\n"
        ),
    )


def _expected_output(case: dict[str, Any]) -> str:
    expectation = case["expectations"][0]
    if expectation["expected_state"] in INFORMATION_STATE_TOKENS:
        return expectation["expected_state"]
    value = expectation["expected_value"]
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _response(content: str, *, finish_reason: str = "stop") -> TransportResult:
    return TransportResult(
        raw_response_body_bytes=canonical_json_bytes(
            {
                "choices": [{
                    "finish_reason": finish_reason,
                    "message": {
                        "role": "assistant",
                        "content": content,
                        "reasoning_content": None,
                    },
                }],
                "timings": {"prompt_ms": 1.0, "predicted_ms": 2.0},
            }
        ),
        http_status=200,
        started_at="2026-08-08T21:00:00Z",
        ended_at="2026-08-08T21:00:01Z",
    )


class _DressTransport:
    def __init__(
        self,
        condition_id: str,
        attempt: int,
        cases: dict[str, dict[str, Any]],
    ) -> None:
        self.condition_id = condition_id
        self.attempt = attempt
        self.cases = cases

    def post(self, url: str, body: bytes, timeout_seconds: int) -> TransportResult:
        payload = json.loads(body)
        user_text = payload["messages"][1]["content"]
        reference = json.loads(user_text.splitlines()[1])["case_ref"]
        case = self.cases[reference]
        injected = (
            self.condition_id == "PRIMARY_NON_THINKING" and self.attempt == 1
        )
        if injected and reference.startswith("CEC-FOUNDATION-004@"):
            return TransportResult(
                raw_response_body_bytes=b'{"error":"injected http failure"}',
                http_status=503,
                started_at="2026-08-08T21:00:00Z",
                ended_at="2026-08-08T21:00:01Z",
                failure_classification="HTTP_ERROR",
                failure_description="injected HTTP 503",
            )
        if injected and reference.startswith("CEC-FOUNDATION-005@"):
            return TransportResult(
                raw_response_body_bytes=b"partial timeout bytes\r\n",
                http_status=None,
                started_at="2026-08-08T21:00:00Z",
                ended_at="2026-08-08T21:02:00Z",
                timed_out=True,
                failure_classification="TRANSPORT_TIMEOUT",
                failure_description="injected timeout",
            )
        if injected and reference.startswith("CEC-FOUNDATION-006@"):
            return TransportResult(
                raw_response_body_bytes=b"not-json\x00",
                http_status=200,
                started_at="2026-08-08T21:00:00Z",
                ended_at="2026-08-08T21:00:01Z",
            )
        if injected and reference.startswith("CEC-FOUNDATION-007@"):
            return _response("partial candidate text\r\n", finish_reason="length")
        if injected and reference.startswith("CEC-FOUNDATION-008@"):
            return TransportResult(
                raw_response_body_bytes=b"",
                http_status=None,
                started_at="2026-08-08T21:00:00Z",
                ended_at="2026-08-08T21:00:01Z",
                failure_classification="TRANSPORT_ERROR",
                failure_description="injected connection failure",
            )
        return _response(_expected_output(case))


class _FakeSession:
    next_pid = 7000

    def __init__(
        self,
        command: list[str],
        root: Path,
        condition_id: str,
        attempt: int,
    ) -> None:
        type(self).next_pid += 1
        self.pid = type(self).next_pid
        self.returncode: int | None = None
        self.stopped = False
        base = Path("server") / condition_id / f"attempt-{attempt}"
        self.evidence_refs = tuple(
            (base / name).as_posix()
            for name in ("command.json", "stdout.bin", "stderr.bin", "lifecycle.json")
        )
        write_json(root / self.evidence_refs[0], {"argv": command})
        (root / self.evidence_refs[1]).write_bytes(b" fake startup stdout\r\n")
        (root / self.evidence_refs[2]).write_bytes(b"fake startup stderr\n\x00")
        self.root = root

    def poll(self) -> int | None:
        return self.returncode

    def stop(self, timeout_seconds: int) -> None:
        self.stopped = True
        self.returncode = 0
        write_json(
            self.root / self.evidence_refs[3],
            {"pid": self.pid, "exit_code": 0, "forced_kill": False},
        )


class _FakeMemoryProbe:
    def __init__(self) -> None:
        self.calls = 0

    def sample(self, pid: int) -> ProcessMemorySample:
        self.calls += 1
        if self.calls <= 2:
            return ProcessMemorySample.unavailable("injected memory probe failure")
        return ProcessMemorySample(
            "MEASURED",
            peak_working_set_bytes=100_000_000 + self.calls,
            private_usage_bytes=80_000_000 + self.calls,
        )


class PilotExecutorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_frozen_protocol(REPOSITORY_ROOT)
        cls.catalog = SchemaCatalog(REPOSITORY_ROOT)
        cls.cases = {
            case_ref(case): case
            for case in (
                load_json(path) for path in sorted(CASE_ROOT.glob("*.json"))
            )
            if "SLM" in case["applicable_capability_types"]
        }

    def test_real_execute_case_uses_exact_frozen_revision_aware_identity(self) -> None:
        case = self.cases["CEC-FOUNDATION-016@2"]
        with tempfile.TemporaryDirectory() as directory:
            adapter = RealModelPilotAdapter(
                protocol=self.protocol,
                preflight=_approval(self.protocol),
                transport=_DressTransport(
                    "PRIMARY_NON_THINKING", 2, self.cases
                ),
                evidence_directory=Path(directory),
                condition_id="PRIMARY_NON_THINKING",
                attempt=2,
            )
            execution = execute_case(
                case=case,
                adapter=adapter,
                assessor=PilotDeterministicAssessor(),
                attempt=2,
                output_directory=Path(directory),
                catalog=self.catalog,
            )
            expected = pilot_execution_id(
                "observation", "PRIMARY_NON_THINKING", "CEC-FOUNDATION-016@2", 2
            )
            self.assertEqual(expected, execution.observation.observation_id)
            self.assertEqual(
                f"raw-observations/{expected}.json",
                execution.observation.artifact_ref,
            )

    def test_full_72_history_production_dress_rehearsal(self) -> None:
        sessions: list[_FakeSession] = []
        memory = _FakeMemoryProbe()

        def server_factory(command, root, condition_id, attempt):
            session = _FakeSession(command, root, condition_id, attempt)
            sessions.append(session)
            return session

        timestamp_index = iter(range(8))
        with tempfile.TemporaryDirectory() as directory, patch(
            "src.aurea_foundry.pilot_executor.subprocess.Popen",
            side_effect=AssertionError("dress rehearsal must not start a real process"),
        ), patch(
            "src.aurea_foundry.pilot_executor.urllib.request.urlopen",
            side_effect=AssertionError("dress rehearsal must not use real HTTP"),
        ):
            root = Path(directory)
            engine = PilotExecutionEngine(
                repository_root=REPOSITORY_ROOT,
                generated_run_root=root / "outputs" / "DRESS-REHEARSAL",
                durable_records_root=root / "fresh-checkout" / "records",
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=server_factory,
                readiness_guard=lambda session, evidence, protocol: None,
                transport_factory=lambda condition, attempt: _DressTransport(
                    condition, attempt, self.cases
                ),
                memory_probe=memory,
                background_memory_sampling=False,
                timestamp=lambda: f"2026-08-08T21:{next(timestamp_index):02d}:00Z",
            )
            result = engine.run()
            self.assertEqual(HARNESS_VERSION, self.protocol.data["required_harness_version"])
            self.assertEqual(2, len(result.conditions))
            self.assertEqual(72, sum(len(item.histories) for item in result.conditions))
            self.assertEqual(4, len(sessions))
            self.assertTrue(all(session.stopped for session in sessions))

            all_observation_ids = []
            for condition in result.conditions:
                experiment = condition.experiment
                self.catalog.validate("experiment_record", experiment)
                self.assertEqual(36, len(experiment["results"]["case_results"]))
                self.assertEqual(2, experiment["repeatability"]["attempt_count"])
                self.assertEqual(
                    [condition.experiment["repeatability"]["related_experiment_refs"][0]],
                    experiment["repeatability"]["related_experiment_refs"],
                )
                for history in condition.histories:
                    all_observation_ids.append(history.execution.observation.observation_id)
                for ref in condition.promoted_refs:
                    promoted = resolve_promoted_ref(condition.durable_root, ref)
                    generated = (
                        root
                        / "outputs"
                        / "DRESS-REHEARSAL"
                        / experiment["experiment_id"]
                        / ref
                    )
                    self.assertEqual(generated.read_bytes(), promoted.read_bytes())
            self.assertEqual(72, len(set(all_observation_ids)))
            self.assertIn(
                "OBS-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1",
                all_observation_ids,
            )

            primary = next(
                item for item in result.conditions
                if item.experiment["parameters"]["condition_id"] == "PRIMARY_NON_THINKING"
            )
            states = {history.semantic_execution_state for history in primary.histories}
            self.assertTrue(
                {"COMPLETED_OUTPUT", "FAILED_TRANSPORT", "FAILED_HTTP", "FAILED_TIMEOUT",
                 "FAILED_EXTRACTION", "FAILED_TRUNCATION"}.issubset(states)
            )
            absent_history = next(
                history for history in primary.histories
                if history.attempt == 1
                and history.execution.observation.case_ref == "CEC-FOUNDATION-003@1"
            )
            self.assertEqual("ABSENT", absent_history.execution.observation.raw_output)
            absent_result = next(
                item for item in primary.experiment["results"]["case_results"]
                if item["case_ref"] == "CEC-FOUNDATION-003@1"
            )
            self.assertEqual("MEASURED", absent_result["observation_state"])
            self.assertEqual([], primary.experiment["results"]["abstentions"])
            self.assertNotIn("ABSENT", json.dumps(absent_result["observation_state"]))
            memory_missing = [
                item for item in primary.experiment["results"]["measurements"]
                if item["observation_state"] == "NOT_DETERMINABLE_FROM_RECORD"
                and "PeakWorkingSetSize" in item["name"]
            ]
            self.assertTrue(memory_missing)
            self.assertTrue(all("value" not in item for item in memory_missing))
            memory_record = load_json(
                primary.durable_root
                / "server"
                / "PRIMARY_NON_THINKING"
                / "attempt-1"
                / "process-memory.json"
            )
            self.assertGreaterEqual(memory_record["probe_failures_preserved"], 1)
            self.assertIsNotNone(memory_record["observed_max_private_usage_bytes"])

    def test_preflight_and_startup_guards_abort_without_fabricated_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            starts = []
            engine = PilotExecutionEngine(
                repository_root=REPOSITORY_ROOT,
                generated_run_root=root / "outputs",
                durable_records_root=root / "records",
                preflight_runner=lambda repository, protocol: (_ for _ in ()).throw(
                    PilotIntegrityError("changed model/runtime/device identity")
                ),
                server_factory=lambda *args: starts.append(args),
            )
            with self.assertRaises(PilotIntegrityError):
                engine.run()
            self.assertEqual([], starts)
            self.assertEqual([], list(root.rglob("raw-observations")))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            starts = []
            engine = PilotExecutionEngine(
                repository_root=REPOSITORY_ROOT,
                generated_run_root=root / "outputs",
                durable_records_root=root / "records",
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: (_ for _ in ()).throw(
                    PilotIntegrityError("occupied fixed port")
                ),
                server_factory=lambda *args: starts.append(args),
            )
            with self.assertRaises(PilotIntegrityError):
                engine.run()
            self.assertEqual([], starts)
            self.assertEqual([], list(root.rglob("raw-observations")))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions = []

            def factory(command, evidence, condition, attempt):
                session = _FakeSession(command, evidence, condition, attempt)
                sessions.append(session)
                return session

            engine = PilotExecutionEngine(
                repository_root=REPOSITORY_ROOT,
                generated_run_root=root / "outputs",
                durable_records_root=root / "records",
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=factory,
                readiness_guard=lambda session, evidence, protocol: (_ for _ in ()).throw(
                    PilotIntegrityError("wrong/dead listener process")
                ),
            )
            with self.assertRaises(PilotRunAborted):
                engine.run()
            self.assertTrue(sessions[0].stopped)
            self.assertEqual([], list(root.rglob("raw-observations")))
            abort = load_json(next(root.rglob("run-aborts/**/*.json")))
            self.assertEqual("FAILED_STARTUP", abort["semantic_execution_state"])
            self.assertEqual(0, abort["case_observations_created"])

    def test_all_frozen_failure_classifications_are_deterministic(self) -> None:
        expected = {
            "STARTUP": "FAILED_STARTUP",
            "PilotTransportError": "FAILED_TRANSPORT",
            "PilotTimeoutError": "FAILED_TIMEOUT",
            "PilotHttpError": "FAILED_HTTP",
            "PilotExtractionError": "FAILED_EXTRACTION",
            "PilotTruncationError": "FAILED_TRUNCATION",
        }
        self.assertEqual(expected, {
            classification: frozen_failure_state(classification)
            for classification in expected
        })
        with self.assertRaises(PilotRunAborted):
            frozen_failure_state("invented failure state")

    def test_windows_memory_probe_failure_is_explicit_missing_state(self) -> None:
        with patch("src.aurea_foundry.pilot_executor.platform.system", return_value="Windows"), patch(
            "src.aurea_foundry.pilot_executor.ctypes.WinDLL",
            side_effect=OSError("injected API failure"),
            create=True,
        ):
            sample = WindowsProcessMemoryProbe().sample(99999)
        self.assertEqual("NOT_DETERMINABLE_FROM_RECORD", sample.observation_state)
        self.assertIsNone(sample.peak_working_set_bytes)
        self.assertIn("injected API failure", sample.reason)


if __name__ == "__main__":
    unittest.main()
