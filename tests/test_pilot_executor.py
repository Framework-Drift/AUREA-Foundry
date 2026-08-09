"""No-model production-engine dress rehearsal for the frozen Qwen pilot."""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from src.aurea_foundry.harness import HARNESS_VERSION, SchemaCatalog, execute_case, load_json, write_json
from src.aurea_foundry.pilot_executor import (
    PilotExecutionEngine,
    PilotRunAborted,
    PilotRunFailed,
    ProcessMemorySample,
    WindowsProcessMemoryProbe,
    enforce_pre_execution_path_budget,
    frozen_failure_state,
    planned_execution_paths,
    validate_approved_protocol_sha256,
    validate_run_id,
)
from src.aurea_foundry.real_model_pilot import (
    INFORMATION_STATE_TOKENS,
    FrozenPilotProtocol,
    ExecutionSourceIdentity,
    PilotDeterministicAssessor,
    PilotIntegrityError,
    PilotProtocolError,
    PreflightApproval,
    RealModelPilotAdapter,
    TransportResult,
    canonical_json_bytes,
    case_ref,
    load_frozen_protocol,
    pilot_execution_id,
    promote_evidence,
    resolve_promoted_ref,
    verify_execution_source_identity,
    verify_frozen_corpus,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = REPOSITORY_ROOT / "corpora" / "candidate-capability-evaluation-v1.0.0" / "cases"
REVISION_ONE_RECORD_ROOT = (
    REPOSITORY_ROOT / "experiments" / "qwen3-4b-pilot-v1" / "records"
)


def _tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _geometry_matched_outputs_root(temporary_root: Path) -> Path:
    reviewed = (
        REPOSITORY_ROOT / "experiments" / "qwen3-4b-pilot-v1" / "outputs"
    ).resolve()
    pad_length = len(str(reviewed)) - len(str(temporary_root.resolve())) - 2 - len(
        "outputs"
    )
    if pad_length < 1:
        raise AssertionError("temporary root is too deep for revision-1 geometry witness")
    matched = temporary_root.resolve() / ("p" * pad_length) / "outputs"
    if len(str(matched)) != len(str(reviewed)):
        raise AssertionError("failed to reproduce revision-1 outputs-root geometry")
    return matched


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
        self.condition_id = condition_id
        self.attempt = attempt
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
        source = cls.protocol.data["execution_source"]
        cls.historical_source_identity = ExecutionSourceIdentity(
            protocol_sha256=cls.protocol.sha256,
            aggregate_sha256=source["aggregate_sha256"],
            files=tuple(
                {"path": path, "sha256": digest}
                for path, digest in sorted(source["files"].items())
            ),
            git_head="FROZEN_HISTORICAL_TEST_IDENTITY",
            all_files_tracked=True,
            worktree_matches_head_for_bound_files=True,
            index_matches_head_for_bound_files=True,
            checked_at="2026-08-08T21:00:00Z",
        )

    def _engine(self, **arguments: Any) -> PilotExecutionEngine:
        arguments.setdefault(
            "source_identity_verifier",
            lambda repository, protocol: self.historical_source_identity,
        )
        return PilotExecutionEngine(**arguments)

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
        source_identity = self.historical_source_identity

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
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "fresh-checkout" / "records",
                run_id="SAFE-RUN",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                source_identity_verifier=lambda repository, protocol: source_identity,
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
            self.assertIsNotNone(engine.path_budget_report)
            self.assertEqual(1088, engine.path_budget_report.planned_path_count)
            self.assertLessEqual(
                engine.path_budget_report.longest_path_characters,
                engine.path_budget_report.maximum_absolute_path_characters,
            )
            self.assertIn(
                "TEMPERATURE_ZERO_REPEATABILITY",
                engine.path_budget_report.longest_path,
            )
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
                        / "SAFE-RUN"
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
            for condition in result.conditions:
                hardware = condition.experiment["hardware"]
                self.assertEqual("AMD Radeon RX 7600", hardware["gpu"])
                for field in ("cpu", "vram_gb", "ram_gb"):
                    self.assertEqual(
                        "NOT_DETERMINABLE_FROM_RECORD", hardware[field]["state"]
                    )
                self.assertEqual(
                    self.protocol.data["execution_source"]["aggregate_sha256"],
                    condition.experiment["parameters"]
                    ["execution_source_aggregate_sha256"],
                )

    def test_external_protocol_anchor_precedes_every_experiment_action(self) -> None:
        self.assertEqual(
            self.protocol.sha256,
            validate_approved_protocol_sha256(self.protocol.sha256),
        )
        for invalid in (
            self.protocol.sha256[:-1],
            self.protocol.sha256 + "0",
            self.protocol.sha256.upper(),
            "g" * 64,
        ):
            with self.subTest(invalid=invalid), self.assertRaises(PilotIntegrityError):
                validate_approved_protocol_sha256(invalid)

        wrong = (
            ("0" if self.protocol.sha256[0] != "0" else "1")
            + self.protocol.sha256[1:]
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calls: list[str] = []

            def forbidden(label):
                def invoke(*args, **kwargs):
                    calls.append(label)
                    raise AssertionError(f"{label} must not run on protocol mismatch")

                return invoke

            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="WRONG-APPROVAL",
                experiment_revision=1,
                approved_protocol_sha256=wrong,
                corpus_verifier=forbidden("corpus"),
                source_identity_verifier=forbidden("source"),
                preflight_runner=forbidden("model-runtime-preflight"),
                server_factory=forbidden("server"),
            )
            with self.assertRaisesRegex(PilotIntegrityError, "independently approved"):
                engine.run()
            self.assertEqual([], calls)
            self.assertFalse(engine.generated_run_root.exists())
            self.assertFalse((root / "records").exists())
            self.assertEqual([], list(root.rglob("raw-observations")))
            self.assertEqual([], list(root.rglob("case-results")))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository = root / "rewritten-repository"
            protocol_directory = (
                repository / "experiments" / "qwen3-4b-pilot-v1" / "protocol"
            )
            protocol_directory.mkdir(parents=True)
            altered = copy.deepcopy(self.protocol.data)
            altered["conditions"][0]["sampling"]["top_p"] = 0.81
            altered_path = protocol_directory / "pilot-protocol.v1.5.json"
            write_json(altered_path, altered)
            altered_digest = hashlib.sha256(altered_path.read_bytes()).hexdigest()
            (protocol_directory / "pilot-protocol.v1.5.sha256").write_text(
                f"{altered_digest}  pilot-protocol.v1.5.json\n",
                encoding="ascii",
                newline="\n",
            )
            self.assertNotEqual(self.protocol.sha256, altered_digest)

            calls: list[str] = []

            def forbidden(label):
                def invoke(*args, **kwargs):
                    calls.append(label)
                    raise AssertionError(f"{label} must not run on protocol mismatch")

                return invoke

            engine = self._engine(
                repository_root=repository,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="SELF-CONSISTENT-UNAPPROVED",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                corpus_verifier=forbidden("corpus"),
                source_identity_verifier=forbidden("source"),
                preflight_runner=forbidden("model-runtime-preflight"),
                server_factory=forbidden("server"),
            )
            with self.assertRaisesRegex(PilotIntegrityError, "independently approved"):
                engine.run()
            self.assertEqual([], calls)
            self.assertFalse(engine.generated_run_root.exists())
            self.assertFalse((root / "records").exists())
            self.assertEqual([], list(root.rglob("raw-observations")))

    @unittest.skipUnless(sys.platform == "win32", "reviewed path boundary is Windows")
    def test_revision_one_geometry_reproduces_effective_windows_path_boundary(self) -> None:
        with tempfile.TemporaryDirectory(dir=REPOSITORY_ROOT.parent) as directory:
            root = Path(directory)
            outputs = _geometry_matched_outputs_root(root)
            paths = planned_execution_paths(
                protocol=self.protocol,
                generated_runs_root=outputs,
                durable_records_root=root / "records",
                run_id="QWEN3-4B-PILOT-20260808-R1",
                experiment_revision=1,
            )
            generated_candidates = [
                item for item in paths
                if item.destination == "generated"
                and item.surface == "candidate_message"
                and "CEC-FOUNDATION-001-R1-A1.json" in item.path.name
            ]
            primary = next(
                item.path for item in generated_candidates
                if "PRIMARY_NON_THINKING" in str(item.path)
            )
            tempzero = next(
                item.path for item in generated_candidates
                if "TEMPERATURE_ZERO_REPEATABILITY" in str(item.path)
            )
            self.assertEqual(245, len(str(primary)))
            self.assertEqual(266, len(str(tempzero)))
            primary.parent.mkdir(parents=True, exist_ok=True)
            primary.write_bytes(b"revision-1 causal witness\n")
            self.assertTrue(primary.is_file())
            with self.assertRaises(FileNotFoundError):
                tempzero.parent.mkdir(parents=True, exist_ok=True)
                tempzero.write_bytes(b"must fail on reviewed environment\n")

            probe_root = root / "boundary-probe"
            probe_root.mkdir()
            for absolute_length, succeeds in ((259, True), (260, False)):
                path = probe_root / (
                    "x" * (absolute_length - len(str(probe_root)) - 1)
                )
                if succeeds:
                    path.write_bytes(b"x")
                    self.assertTrue(path.is_file())
                else:
                    with self.assertRaises(FileNotFoundError):
                        path.write_bytes(b"x")

    def test_path_budget_rejects_revision_one_before_experiment_actions(self) -> None:
        primary = (
            REVISION_ONE_RECORD_ROOT
            / "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
            / "revision-1"
        )
        tempzero = (
            REVISION_ONE_RECORD_ROOT
            / "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001"
            / "revision-1"
        )
        before = (_tree_digest(primary), _tree_digest(tempzero))
        with tempfile.TemporaryDirectory(dir=REPOSITORY_ROOT.parent) as directory:
            root = Path(directory)
            outputs = _geometry_matched_outputs_root(root)
            calls: list[str] = []

            def forbidden(label):
                def invoke(*args, **kwargs):
                    calls.append(label)
                    raise AssertionError(f"{label} must not run after path rejection")
                return invoke

            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=outputs,
                durable_records_root=root / "records",
                run_id="QWEN3-4B-PILOT-20260808-R1",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                corpus_verifier=forbidden("corpus"),
                source_identity_verifier=forbidden("source"),
                preflight_runner=forbidden("model-runtime-preflight"),
                port_guard=forbidden("port"),
                server_factory=forbidden("server"),
                transport_factory=forbidden("transport"),
            )
            with self.assertRaisesRegex(
                PilotIntegrityError,
                r"266 > 259.*candidate_message.*maximum_safe_run_id_characters=19",
            ):
                engine.run()
            self.assertEqual([], calls)
            self.assertFalse(engine.generated_run_root.exists())
            self.assertFalse((root / "records").exists())
        self.assertEqual(before, (_tree_digest(primary), _tree_digest(tempzero)))

    def test_path_budget_tracks_output_root_depth_and_longer_condition(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run_id = "SAFE"
            shallow_outputs = root / "outputs"
            report = enforce_pre_execution_path_budget(
                protocol=self.protocol,
                generated_runs_root=shallow_outputs,
                durable_records_root=root / "records",
                run_id=run_id,
                experiment_revision=2,
            )
            planned = planned_execution_paths(
                protocol=self.protocol,
                generated_runs_root=shallow_outputs,
                durable_records_root=root / "records",
                run_id=run_id,
                experiment_revision=2,
            )
            generated_longest = max(
                len(str(item.path))
                for item in planned if item.destination == "generated"
            )
            pad_to_boundary = 259 - generated_longest - 1
            self.assertGreater(pad_to_boundary, 0)
            boundary_outputs = root / ("d" * pad_to_boundary) / "outputs"
            boundary = enforce_pre_execution_path_budget(
                protocol=self.protocol,
                generated_runs_root=boundary_outputs,
                durable_records_root=root / "records",
                run_id=run_id,
                experiment_revision=2,
            )
            self.assertEqual(259, boundary.longest_path_characters)
            self.assertEqual("candidate_message", boundary.longest_surface)
            self.assertIn("TEMPERATURE_ZERO_REPEATABILITY", boundary.longest_path)
            too_deep = root / ("d" * (pad_to_boundary + 1)) / "outputs"
            with self.assertRaisesRegex(PilotIntegrityError, r"260 > 259"):
                enforce_pre_execution_path_budget(
                    protocol=self.protocol,
                    generated_runs_root=too_deep,
                    durable_records_root=root / "records",
                    run_id=run_id,
                    experiment_revision=2,
                )
            self.assertGreater(
                report.maximum_safe_run_id_characters,
                boundary.maximum_safe_run_id_characters,
            )

    def test_production_cli_requires_explicit_approved_protocol_digest(self) -> None:
        command = [
            sys.executable,
            str(REPOSITORY_ROOT / "src" / "run_qwen_pilot.py"),
            "--execute-frozen-pilot",
            "--run-id",
            "CLI-OMISSION-WITNESS",
            "--experiment-revision",
            "1",
        ]
        completed = subprocess.run(command, check=False, capture_output=True, text=True)
        self.assertEqual(2, completed.returncode)
        self.assertIn("--approved-protocol-sha256", completed.stderr)
        self.assertFalse(
            (REPOSITORY_ROOT / "experiments" / "qwen3-4b-pilot-v1" / "outputs"
             / "CLI-OMISSION-WITNESS").exists()
        )
        invalid = subprocess.run(
            [*command, "--approved-protocol-sha256", "A" * 64],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(2, invalid.returncode)
        self.assertIn("exactly 64 lowercase hexadecimal", invalid.stderr)
        self.assertNotIn("Traceback", invalid.stderr)

    def test_preflight_and_startup_guards_abort_without_fabricated_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            starts = []
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="PREFLIGHT-FAILURE",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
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
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="OCCUPIED-PORT",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: (_ for _ in ()).throw(
                    PilotIntegrityError("occupied fixed port")
                ),
                server_factory=lambda *args: starts.append(args),
            )
            with self.assertRaises(PilotRunFailed) as raised:
                engine.run()
            self.assertEqual([], starts)
            self.assertEqual([], list(root.rglob("raw-observations")))
            failed = raised.exception.result.conditions[0].experiment
            self.assertEqual("FAILED", failed["status"])
            self.assertEqual([], failed["results"]["case_results"])
            self.assertEqual(
                "FAILED_STARTUP", failed["results"]["failures"][0]["classification"]
            )
            self.assertNotIn("repeatability", failed)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions = []

            def factory(command, evidence, condition, attempt):
                session = _FakeSession(command, evidence, condition, attempt)
                sessions.append(session)
                return session

            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="READINESS-FAILURE",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=factory,
                readiness_guard=lambda session, evidence, protocol: (_ for _ in ()).throw(
                    PilotIntegrityError("wrong/dead listener process")
                ),
            )
            with self.assertRaises(PilotRunFailed) as raised:
                engine.run()
            self.assertTrue(sessions[0].stopped)
            self.assertEqual([], list(root.rglob("raw-observations")))
            abort = load_json(next(root.rglob("run-aborts/**/*.json")))
            self.assertEqual("FAILED_READINESS", abort["semantic_execution_state"])
            self.assertEqual(0, abort["case_histories_preserved"])
            failed = raised.exception.result.conditions[0].experiment
            self.catalog.validate("experiment_record", failed)
            self.assertEqual("FAILED", failed["status"])
            self.assertNotIn("repeatability", failed)

    def test_frozen_corpus_mutations_cannot_reach_server_startup(self) -> None:
        mutations = ("altered", "added", "removed", "reordered", "content")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                copied_root = (
                    root / "repository" / self.protocol.data["corpus"]["root"]
                )
                copied_root.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(CASE_ROOT, copied_root)
                data = copy.deepcopy(self.protocol.data)
                first = copied_root / data["corpus"]["case_artifacts"][0]["path"]
                if mutation == "altered":
                    case = load_json(first)
                    case["case_id"] = "CEC-FOUNDATION-ALTERED"
                    write_json(first, case)
                elif mutation == "added":
                    shutil.copyfile(first, copied_root / "CEC-FOUNDATION-ADDED.json")
                elif mutation == "removed":
                    first.unlink()
                elif mutation == "reordered":
                    data["corpus"]["case_artifacts"].reverse()
                    data["corpus"]["case_refs"].reverse()
                else:
                    case = load_json(first)
                    case["input"]["payload"]["task"] += " silently mutated"
                    write_json(first, case)
                mutated_protocol = FrozenPilotProtocol(data, self.protocol.sha256)
                starts: list[Any] = []
                engine = self._engine(
                    repository_root=REPOSITORY_ROOT,
                    generated_runs_root=root / "outputs",
                    durable_records_root=root / "records",
                    run_id=f"CORPUS-{mutation.upper()}",
                    experiment_revision=1,
                    approved_protocol_sha256=self.protocol.sha256,
                    corpus_verifier=lambda repository, protocol, catalog: verify_frozen_corpus(
                        root / "repository", mutated_protocol, catalog
                    ),
                    preflight_runner=lambda repository, protocol: _approval(protocol),
                    server_factory=lambda *args: starts.append(args),
                )
                with self.assertRaises(PilotIntegrityError):
                    engine.run()
                self.assertEqual([], starts)
                self.assertFalse(engine.generated_run_root.exists())

    def test_bound_source_mutations_cannot_reach_server_startup(self) -> None:
        representatives = (
            "src/aurea_foundry/pilot_executor.py",
            "src/aurea_foundry/harness.py",
            "src/aurea_foundry/real_model_pilot.py",
            "schemas/experiment-record.v1.schema.json",
        )
        for relative in representatives:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source_root = root / "source"
                for bound_path in self.protocol.data["execution_source"]["files"]:
                    destination = source_root / bound_path
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(REPOSITORY_ROOT / bound_path, destination)
                with (source_root / relative).open("ab") as stream:
                    stream.write(b"\nmutated source witness\n")
                starts: list[Any] = []
                engine = self._engine(
                    repository_root=REPOSITORY_ROOT,
                    generated_runs_root=root / "outputs",
                    durable_records_root=root / "records",
                    run_id="SOURCE-MUTATION",
                    experiment_revision=1,
                    approved_protocol_sha256=self.protocol.sha256,
                    source_identity_verifier=lambda repository, protocol: verify_execution_source_identity(
                        source_root, protocol
                    ),
                    preflight_runner=lambda repository, protocol: _approval(protocol),
                    server_factory=lambda *args: starts.append(args),
                )
                with self.assertRaises(PilotIntegrityError):
                    engine.run()
                self.assertEqual([], starts)
                self.assertFalse(engine.generated_run_root.exists())

    def test_run_and_promotion_roots_are_create_only_and_revisioned(self) -> None:
        for unsafe in ("../escape", "..", "a/b", "a\\b", "", " space"):
            with self.subTest(unsafe=unsafe), self.assertRaises(PilotIntegrityError):
                validate_run_id(unsafe)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            existing_generated = root / "outputs" / "REUSED"
            existing_generated.mkdir(parents=True)
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="REUSED",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
            )
            with self.assertRaises(PilotIntegrityError):
                engine.run()

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plan = self.protocol.data["experiment_records"][0]
            collision = root / "records" / plan["experiment_id"] / "revision-1"
            collision.mkdir(parents=True)
            sentinel = collision / "existing.txt"
            sentinel.write_bytes(b"existing history\r\n")
            starts: list[Any] = []
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="DURABLE-COLLISION",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                server_factory=lambda *args: starts.append(args),
            )
            with self.assertRaises(PilotIntegrityError):
                engine.run()
            self.assertEqual(b"existing history\r\n", sentinel.read_bytes())
            self.assertEqual([], starts)

            source = root / "promotion-source"
            write_json(source / "evidence.json", {"new": True})
            with self.assertRaises(PilotProtocolError):
                promote_evidence(source, collision, ["evidence.json"])
            self.assertEqual(b"existing history\r\n", sentinel.read_bytes())
            revision_two = collision.parent / "revision-2"
            promote_evidence(source, revision_two, ["evidence.json"])
            self.assertTrue((revision_two / "evidence.json").is_file())

    def test_internal_failure_after_three_histories_is_durable_and_exact(self) -> None:
        class ExplodingTransport:
            def __init__(self) -> None:
                self.delegate = _DressTransport(
                    "PRIMARY_NON_THINKING", 1, self_outer.cases
                )
                self.calls = 0

            def post(self, url, body, timeout_seconds):
                self.calls += 1
                if self.calls == 4:
                    raise ValueError("injected executor failure after three histories")
                return self.delegate.post(url, body, timeout_seconds)

        self_outer = self
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions: list[_FakeSession] = []
            transport = ExplodingTransport()
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="FAILED-AFTER-THREE",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=lambda command, evidence, condition, attempt: (
                    sessions.append(_FakeSession(command, evidence, condition, attempt))
                    or sessions[-1]
                ),
                readiness_guard=lambda session, evidence, protocol: None,
                transport_factory=lambda condition, attempt: transport,
                memory_probe=_FakeMemoryProbe(),
                background_memory_sampling=False,
            )
            with self.assertRaises(PilotRunFailed) as raised:
                engine.run()
            result = raised.exception.result.conditions[0]
            failed = result.experiment
            self.catalog.validate("experiment_record", failed)
            self.assertEqual("FAILED", failed["status"])
            self.assertEqual(3, len(result.histories))
            self.assertEqual(3, len(failed["results"]["case_results"]))
            self.assertEqual(3, len(failed["derivation_chain_refs"]))
            self.assertNotIn("repeatability", failed)
            procedure = next(
                item for item in failed["results"]["failures"]
                if item["classification"] == "FAILED_EXECUTOR"
            )
            self.assertEqual("CEC-FOUNDATION-004@1", procedure["case_ref"])
            self.assertTrue(procedure["evidence_refs"])
            for ref in procedure["evidence_refs"]:
                resolve_promoted_ref(result.durable_root, ref)
            total_duration = next(
                item for item in failed["results"]["measurements"]
                if item["name"] == "condition procedure duration"
            )
            self.assertIn("completion or failure", total_duration["method"])
            self.assertNotIn("both condition attempts", total_duration["method"])

    def test_unexpected_server_termination_is_not_mislabeled_as_transport(self) -> None:
        class DiesAfterThree(_FakeSession):
            def __init__(self, *args):
                super().__init__(*args)
                self.poll_calls = 0

            def poll(self):
                self.poll_calls += 1
                if self.poll_calls == 4:
                    self.returncode = 17
                return self.returncode

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="SERVER-TERMINATION",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=lambda *args: DiesAfterThree(*args),
                readiness_guard=lambda session, evidence, protocol: None,
                transport_factory=lambda condition, attempt: _DressTransport(
                    condition, attempt, self.cases
                ),
                memory_probe=_FakeMemoryProbe(),
                background_memory_sampling=False,
            )
            with self.assertRaises(PilotRunFailed) as raised:
                engine.run()
            condition = raised.exception.result.conditions[0]
            self.assertEqual(3, len(condition.histories))
            classifications = {
                item["classification"]
                for item in condition.experiment["results"]["failures"]
            }
            self.assertIn("FAILED_SERVER_TERMINATION", classifications)
            self.assertNotIn("FAILED_TRANSPORT", classifications)

    def test_completed_linked_condition_survives_second_condition_failure(self) -> None:
        sessions: list[_FakeSession] = []

        def factory(command, evidence, condition, attempt):
            session = _FakeSession(command, evidence, condition, attempt)
            sessions.append(session)
            return session

        def readiness(session, evidence, protocol):
            if session.condition_id == "TEMPERATURE_ZERO_REPEATABILITY":
                raise PilotIntegrityError("injected second-condition readiness failure")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine = self._engine(
                repository_root=REPOSITORY_ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="LINKED-FAILURE",
                experiment_revision=1,
                approved_protocol_sha256=self.protocol.sha256,
                preflight_runner=lambda repository, protocol: _approval(protocol),
                port_guard=lambda host, port: None,
                server_factory=factory,
                readiness_guard=readiness,
                transport_factory=lambda condition, attempt: _DressTransport(
                    condition, attempt, self.cases
                ),
                memory_probe=_FakeMemoryProbe(),
                background_memory_sampling=False,
            )
            with self.assertRaises(PilotRunFailed) as raised:
                engine.run()
            conditions = raised.exception.result.conditions
            self.assertEqual(2, len(conditions))
            self.assertEqual("COMPLETED", conditions[0].experiment["status"])
            self.assertEqual("FAILED", conditions[1].experiment["status"])
            self.assertEqual(36, len(conditions[0].histories))
            self.assertEqual(0, len(conditions[1].histories))
            completed_bytes = (
                conditions[0].durable_root / "experiment-record.v1.json"
            ).read_bytes()
            self.assertEqual(
                completed_bytes,
                (conditions[0].durable_root / "experiment-record.v1.json").read_bytes(),
            )
            self.assertNotIn("repeatability", conditions[1].experiment)

    def test_finalization_and_promotion_failures_become_durable_failed_records(self) -> None:
        for phase in ("finalization", "promotion"):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                sessions: list[_FakeSession] = []
                promotion_calls = 0

                def factory(command, evidence, condition, attempt):
                    session = _FakeSession(command, evidence, condition, attempt)
                    sessions.append(session)
                    return session

                def fail_once(generated, durable, refs):
                    nonlocal promotion_calls
                    promotion_calls += 1
                    if promotion_calls == 1:
                        raise OSError("injected promotion finalization failure")
                    return promote_evidence(generated, durable, refs)

                engine = self._engine(
                    repository_root=REPOSITORY_ROOT,
                    generated_runs_root=root / "outputs",
                    durable_records_root=root / "records",
                    run_id=f"{phase.upper()}-FAILURE",
                    experiment_revision=1,
                    approved_protocol_sha256=self.protocol.sha256,
                    preflight_runner=lambda repository, protocol: _approval(protocol),
                    port_guard=lambda host, port: None,
                    server_factory=factory,
                    readiness_guard=lambda session, evidence, protocol: None,
                    transport_factory=lambda condition, attempt: _DressTransport(
                        condition, attempt, self.cases
                    ),
                    memory_probe=_FakeMemoryProbe(),
                    background_memory_sampling=False,
                    finalization_guard=(
                        (lambda condition: (_ for _ in ()).throw(
                            ValueError("injected finalization failure")
                        )) if phase == "finalization" else None
                    ),
                    promoter=fail_once if phase == "promotion" else promote_evidence,
                )
                with self.assertRaises(PilotRunFailed) as raised:
                    engine.run()
                failed = raised.exception.result.conditions[0].experiment
                self.catalog.validate("experiment_record", failed)
                self.assertEqual("FAILED", failed["status"])
                expected = (
                    "FAILED_FINALIZATION" if phase == "finalization"
                    else "FAILED_PROMOTION"
                )
                self.assertTrue(any(
                    item["classification"] == expected
                    for item in failed["results"]["failures"]
                ))
                self.assertNotIn("repeatability", failed)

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
