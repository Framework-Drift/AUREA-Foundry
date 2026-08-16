from __future__ import annotations

import itertools
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.aurea_foundry.harness import SchemaCatalog, write_json
from src.aurea_foundry.pilot_executor import (
    PilotRunFailed,
    ProcessMemorySample,
    enforce_pre_execution_path_budget,
)
from src.aurea_foundry.real_model_pilot import (
    ExecutionSourceIdentity,
    FrozenPilotProtocol,
    INFORMATION_STATE_TOKENS,
    PilotIntegrityError,
    PilotProtocolError,
    PreflightApproval,
    TransportResult,
    canonical_json_bytes,
    resolve_promoted_ref,
    promote_evidence,
)
from src.aurea_foundry.weak_anchor_executor import (
    WEAK_ANCHOR_EXPERIMENT_ID,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH,
    WeakAnchorProductionEngine,
    load_weak_anchor_production_protocol,
    verify_weak_anchor_production_corpus,
)


ROOT = Path(__file__).resolve().parents[1]


def _expected(case: dict) -> str:
    expectation = case["expectations"][0]
    if expectation["expected_state"] in INFORMATION_STATE_TOKENS:
        return expectation["expected_state"]
    value = expectation["expected_value"]
    return value if isinstance(value, str) else json.dumps(value, separators=(",", ":"))


def _envelope(content: str, finish_reason: str = "stop", reasoning: str | None = None) -> bytes:
    return canonical_json_bytes(
        {
            "choices": [
                {
                    "finish_reason": finish_reason,
                    "message": {
                        "content": content,
                        "reasoning_content": reasoning,
                    },
                }
            ]
        }
    )


class _Transport:
    def __init__(self, cases: dict[str, dict], mode: str = "oracle") -> None:
        self.cases = cases
        self.mode = mode
        self.calls = 0

    def post(self, url: str, body: bytes, timeout_seconds: int) -> TransportResult:
        self.calls += 1
        request = json.loads(body)
        reference = json.loads(request["messages"][1]["content"].splitlines()[1])[
            "case_ref"
        ]
        kwargs = {
            "http_status": 200,
            "started_at": "2026-08-09T12:00:00Z",
            "ended_at": "2026-08-09T12:00:01Z",
        }
        if self.mode == "timeout" and self.calls == 1:
            return TransportResult(
                b"partial",
                None,
                kwargs["started_at"],
                kwargs["ended_at"],
                timed_out=True,
            )
        if self.mode == "transport" and self.calls == 1:
            return TransportResult(
                b"", None, kwargs["started_at"], kwargs["ended_at"]
            )
        if self.mode == "http" and self.calls == 1:
            return TransportResult(
                b'{"error":"forced"}',
                503,
                **{key: value for key, value in kwargs.items() if key != "http_status"},
            )
        if self.mode == "extraction" and self.calls == 1:
            return TransportResult(b'{"choices":[]}', **kwargs)
        if self.mode == "truncation" and self.calls == 1:
            return TransportResult(_envelope("partial", "length"), **kwargs)
        if self.mode == "reasoning" and self.calls == 1:
            return TransportResult(_envelope("answer", reasoning="not empty"), **kwargs)
        return TransportResult(_envelope(_expected(self.cases[reference])), **kwargs)


class _Session:
    next_pid = 8100

    def __init__(self, command: list[str], root: Path, condition: str, attempt: int) -> None:
        type(self).next_pid += 1
        self.pid = type(self).next_pid
        self.returncode = None
        self.root = root
        base = Path("server") / condition / f"attempt-{attempt}"
        self.evidence_refs = tuple(
            (base / name).as_posix()
            for name in ("command.json", "stdout.bin", "stderr.bin", "lifecycle.json")
        )
        write_json(root / self.evidence_refs[0], {"argv": command})
        (root / self.evidence_refs[1]).write_bytes(b"fake stdout")
        (root / self.evidence_refs[2]).write_bytes(b"fake stderr")

    def poll(self):
        return self.returncode

    def stop(self, timeout_seconds: int) -> None:
        self.returncode = 0
        write_json(self.root / self.evidence_refs[3], {"exit_code": 0})


class _Memory:
    def sample(self, pid: int) -> ProcessMemorySample:
        return ProcessMemorySample.unavailable("forced no-model memory witness")


class WeakAnchorProductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_weak_anchor_production_protocol(ROOT)
        cls.catalog = SchemaCatalog(ROOT)
        cases, cls.corpus = verify_weak_anchor_production_corpus(
            ROOT, cls.protocol, cls.catalog
        )
        cls.cases = dict(zip(cls.corpus.case_refs, cases, strict=True))

    def _approval(self, protocol) -> PreflightApproval:
        return PreflightApproval(
            True,
            protocol.sha256,
            "2026-08-09T12:00:00Z",
            {},
            "version: 10330 (687e77892)",
            "Vulkan0: AMD Radeon RX 7600\n",
        )

    def _source(self, protocol) -> ExecutionSourceIdentity:
        return ExecutionSourceIdentity(
            protocol.sha256,
            protocol.data["execution_source"]["aggregate_sha256"],
            (),
            "NO_MODEL_DRESS_REHEARSAL",
            True,
            True,
            True,
            "2026-08-09T12:00:00Z",
        )

    def _engine(self, root: Path, *, mode: str = "oracle", **overrides):
        transports: list[_Transport] = []

        def transport(condition: str, attempt: int):
            value = _Transport(self.cases, mode)
            transports.append(value)
            return value

        timestamps = itertools.count()
        values = dict(
            repository_root=ROOT,
            generated_runs_root=root / "outputs",
            durable_records_root=root / "records",
            run_id="WEAK-PROD-R1",
            experiment_revision=1,
            approved_protocol_sha256=self.protocol.sha256,
            preflight_runner=lambda repository, protocol: self._approval(protocol),
            source_identity_verifier=lambda repository, protocol: self._source(protocol),
            port_guard=lambda host, port: None,
            server_factory=_Session,
            readiness_guard=lambda session, evidence, protocol: None,
            transport_factory=transport,
            memory_probe=_Memory(),
            background_memory_sampling=False,
            timestamp=lambda: f"2026-08-09T12:{next(timestamps):02d}:00Z",
        )
        values.update(overrides)
        return WeakAnchorProductionEngine(**values), transports

    def test_actual_production_executor_completes_54_history_oracle_rehearsal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine, transports = self._engine(root)
            try:
                result = engine.run()
            except PilotRunFailed as error:
                observations = [
                    json.loads(path.read_text(encoding="utf-8"))
                    for path in root.rglob("raw-observations/*.json")
                ]
                self.fail(
                    json.dumps(
                        {
                            "failures": error.result.conditions[0].experiment[
                                "results"
                            ]["failures"],
                            "observations": observations,
                        },
                        indent=2,
                    )
                )
            self.assertEqual(1, len(result.conditions))
            condition = result.conditions[0]
            self.assertEqual(WEAK_ANCHOR_EXPERIMENT_ID, condition.experiment["experiment_id"])
            self.assertEqual("COMPLETED", condition.experiment["status"])
            self.assertEqual(54, len(condition.histories))
            self.assertEqual(54, len(condition.experiment["results"]["case_results"]))
            self.assertTrue(condition.experiment["repeatability"]["identical_observations"])
            self.assertEqual([], condition.experiment["repeatability"]["related_experiment_refs"])
            self.assertFalse(
                any("linked condition" in item.lower() for item in condition.experiment["limitations"])
            )
            self.assertTrue(
                any("one-condition experiment" in item for item in condition.experiment["limitations"])
            )
            self.assertEqual(2, len(transports))
            observation_ids = [
                item.execution.observation.observation_id for item in condition.histories
            ]
            self.assertEqual(54, len(set(observation_ids)))
            self.assertTrue(any("WX" in item for item in observation_ids))
            self.catalog.validate("experiment_record", condition.experiment)
            for reference in condition.promoted_refs:
                promoted = resolve_promoted_ref(condition.durable_root, reference)
                generated = (
                    root / "outputs" / "WEAK-PROD-R1" / WEAK_ANCHOR_EXPERIMENT_ID / reference
                )
                self.assertEqual(generated.read_bytes(), promoted.read_bytes())
            self.assertEqual(904, engine.path_budget_report.planned_path_count)
            self.assertLessEqual(engine.path_budget_report.longest_path_characters, 259)
            unavailable = [
                item
                for item in condition.experiment["results"]["measurements"]
                if item["observation_state"] == "NOT_DETERMINABLE_FROM_RECORD"
            ]
            self.assertTrue(unavailable)

    def test_v1_history_is_immutable_and_v11_binds_production_bytes(self) -> None:
        historical = (
            ROOT
            / "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
            "weak-anchor-protocol.v1.json"
        )
        self.assertEqual(
            "4bf5e37d20464675b84314923407e6c40e58d78ddb4c157068061c09b5fb8dac",
            hashlib.sha256(historical.read_bytes()).hexdigest(),
        )
        source_files = self.protocol.data["execution_source"]["files"]
        for required in (
            "src/aurea_foundry/weak_anchor_executor.py",
            "src/run_weak_anchor_pilot.py",
            "src/aurea_foundry/pilot_executor.py",
            "src/aurea_foundry/harness.py",
            "schemas/experiment-record.v1.schema.json",
        ):
            self.assertIn(required, source_files)
        self.assertEqual(
            "1.1.0",
            self.protocol.data["supersession"]["historical_protocol_version"],
        )
        self.assertFalse(self.protocol.data["supersession"]["treatment_changed"])
        v11 = (
            ROOT
            / "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
            "weak-anchor-production-protocol.v1.1.json"
        )
        self.assertEqual(
            "43c5649de7b6e657f6faee9e0e47f71b4ab7d9d5f1dc891b1e54812040fe8915",
            hashlib.sha256(v11.read_bytes()).hexdigest(),
        )

    def test_production_protocol_regenerates_byte_identically_apart_from_era_pins(self) -> None:
        """Byte-exact regeneration, with only the era-bound source pins restored.

        M5-gamma-2a changed three modules this protocol pins by exact SHA-256,
        and v1.2 is deliberately NOT re-frozen: its pins bound their era. So the
        generator must still reproduce the committed document BYTE FOR BYTE once
        those four values are substituted back. Keeping the comparison at the
        byte level preserves coverage of the generator's serialization - key
        order, indent, separators, and encoding - which a parsed comparison
        would silently lose.
        """

        from src.freeze_weak_anchor_production_protocol_v1_2 import build_protocol

        committed_bytes = (ROOT / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH).read_bytes()
        committed = json.loads(committed_bytes.decode("utf-8"))
        regenerated = build_protocol(ROOT)

        era_pinned = [
            "src/aurea_foundry/harness.py",
            "src/aurea_foundry/pilot_executor.py",
            "src/aurea_foundry/real_model_pilot.py",
        ]
        moved = {
            path: regenerated["execution_source"]["files"][path]
            for path in era_pinned
            if regenerated["execution_source"]["files"][path]
            != committed["execution_source"]["files"][path]
        }
        self.assertEqual(set(era_pinned), set(moved), "unexpected source-pin drift")
        self.assertNotEqual(
            committed["execution_source"]["aggregate_sha256"],
            regenerated["execution_source"]["aggregate_sha256"],
        )

        for path in era_pinned:
            regenerated["execution_source"]["files"][path] = committed[
                "execution_source"
            ]["files"][path]
        regenerated["execution_source"]["aggregate_sha256"] = committed[
            "execution_source"
        ]["aggregate_sha256"]

        restored = (
            json.dumps(regenerated, indent=2, ensure_ascii=False).encode("utf-8")
            + b"\n"
        )
        self.assertEqual(committed_bytes, restored)

    def test_committed_production_protocol_retains_its_frozen_identity(self) -> None:
        """The committed v1.2 document itself is unchanged historical evidence."""

        path = ROOT / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH
        digest = path.with_suffix(".sha256").read_text(encoding="ascii").strip().split()[0]
        self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())
    def test_production_cli_requires_external_digest_without_default(self) -> None:
        source = (ROOT / "src/run_weak_anchor_pilot.py").read_text(encoding="utf-8")
        self.assertIn('"--approved-protocol-sha256"', source)
        self.assertIn("required=True", source)
        self.assertNotIn("default=", source)

    def test_architecture_production_bindings_are_closed_and_fire(self) -> None:
        from src.aurea_foundry.weak_anchor_executor import (
            validate_weak_anchor_production_protocol,
        )

        architecture = self.protocol.data["architecture"]
        self.assertEqual(
            "src/run_weak_anchor_pilot.py", architecture["production_entrypoint"]
        )
        self.assertEqual(
            {
                "module": "src/aurea_foundry/weak_anchor_executor.py",
                "class": "WeakAnchorProductionEngine",
            },
            architecture["executor"],
        )
        mutations = (
            ("production_entrypoint", "DEFERRED_UNTIL_REVIEW"),
            ("executor", "FUTURE_WEAK_ANCHOR_EXECUTOR"),
        )
        for field, value in mutations:
            altered = json.loads(json.dumps(self.protocol.data))
            altered["architecture"][field] = value
            with self.subTest(field=field), self.assertRaises(PilotProtocolError):
                validate_weak_anchor_production_protocol(altered)

    def test_candidate_failure_paths_fire_through_actual_adapter(self) -> None:
        expected = {
            "timeout": "FAILED_TIMEOUT",
            "transport": "FAILED_TRANSPORT",
            "http": "FAILED_HTTP",
            "extraction": "FAILED_EXTRACTION",
            "truncation": "FAILED_TRUNCATION",
            "reasoning": "FAILED_EXTRACTION",
        }
        for mode, state in expected.items():
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                engine, _ = self._engine(Path(directory), mode=mode)
                result = engine.run()
                states = {
                    history.semantic_execution_state
                    for history in result.conditions[0].histories
                }
                self.assertIn(state, states)

    def test_external_digest_and_path_budget_precede_all_action(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            forbidden = Mock(side_effect=AssertionError("must not run"))
            wrong = ("0" if self.protocol.sha256[0] != "0" else "1") + self.protocol.sha256[1:]
            engine = WeakAnchorProductionEngine(
                repository_root=ROOT,
                generated_runs_root=root / "outputs",
                durable_records_root=root / "records",
                run_id="WRONG",
                experiment_revision=1,
                approved_protocol_sha256=wrong,
                preflight_runner=forbidden,
                source_identity_verifier=forbidden,
                corpus_verifier=forbidden,
                server_factory=forbidden,
            )
            with self.assertRaises(PilotIntegrityError):
                engine.run()
            forbidden.assert_not_called()
            self.assertFalse((root / "outputs").exists())
            self.assertFalse((root / "records").exists())

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / ("x" * 180)
            server = Mock(side_effect=AssertionError("server must not start"))
            engine, _ = self._engine(root, server_factory=server)
            with self.assertRaisesRegex(PilotIntegrityError, "path exceeds"):
                engine.run()
            server.assert_not_called()
            self.assertFalse((root / "outputs").exists())
            self.assertFalse((root / "records").exists())

    def test_wrong_payload_and_invalid_transform_cannot_reach_server(self) -> None:
        for label, override in (
            (
                "payload",
                {"preflight_runner": Mock(side_effect=PilotIntegrityError("wrong model hash"))},
            ),
            (
                "transform",
                {
                    "corpus_verifier": Mock(
                        side_effect=PilotIntegrityError("invalid transformed case")
                    )
                },
            ),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                server = Mock(side_effect=AssertionError("server must not start"))
                engine, _ = self._engine(Path(directory), server_factory=server, **override)
                with self.assertRaises(PilotIntegrityError):
                    engine.run()
                server.assert_not_called()

    def test_procedure_failures_are_durable_without_placeholder_histories(self) -> None:
        failures = {
            "startup": {"port_guard": Mock(side_effect=OSError("occupied"))},
            "readiness": {
                "readiness_guard": Mock(side_effect=PilotIntegrityError("wrong owner"))
            },
            "finalization": {
                "finalization_guard": Mock(side_effect=RuntimeError("finalize failed"))
            },
        }
        for label, override in failures.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                engine, _ = self._engine(Path(directory), **override)
                with self.assertRaises(PilotRunFailed) as raised:
                    engine.run()
                experiment = raised.exception.result.conditions[0].experiment
                self.assertEqual("FAILED", experiment["status"])
                self.assertNotIn("repeatability", experiment)
                self.assertFalse(
                    any(
                        "linked condition" in item.lower()
                        for item in experiment["limitations"]
                    )
                )
                self.assertTrue(
                    any(
                        "one-condition experiment" in item
                        for item in experiment["limitations"]
                    )
                )
                if label != "finalization":
                    self.assertEqual([], experiment["results"]["case_results"])

    def test_server_death_shutdown_and_promotion_paths_fire(self) -> None:
        class DeadSession(_Session):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.returncode = 9

        class ShutdownSession(_Session):
            def stop(self, timeout_seconds: int) -> None:
                raise RuntimeError("forced shutdown failure")

        promotion_calls = 0

        def fail_first_promotion(source: Path, destination: Path, refs: list[str]):
            nonlocal promotion_calls
            promotion_calls += 1
            if promotion_calls == 1:
                raise RuntimeError("forced promotion failure")
            return promote_evidence(source, destination, refs)

        controls = (
            ("death", {"server_factory": DeadSession}, "FAILED_SERVER_TERMINATION"),
            ("shutdown", {"server_factory": ShutdownSession}, "FAILED_SHUTDOWN"),
            ("promotion", {"promoter": fail_first_promotion}, "FAILED_PROMOTION"),
        )
        for label, overrides, expected in controls:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                engine, _ = self._engine(Path(directory), **overrides)
                with self.assertRaises(PilotRunFailed) as raised:
                    engine.run()
                failures = raised.exception.result.conditions[0].experiment["results"][
                    "failures"
                ]
                self.assertTrue(
                    any(item["classification"] == expected for item in failures)
                )

    def test_create_only_roots_and_identity_reordering_controls_fire(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            occupied = root / "outputs" / "WEAK-PROD-R1"
            occupied.mkdir(parents=True)
            engine, _ = self._engine(root)
            with self.assertRaises(PilotIntegrityError):
                engine.run()
        altered = json.loads(
            (ROOT / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH).read_text(encoding="utf-8")
        )
        altered["corpus"]["case_refs"] = list(reversed(altered["corpus"]["case_refs"]))
        from src.aurea_foundry.weak_anchor_executor import validate_weak_anchor_production_protocol

        # Closed topology remains 27, while execution corpus verification catches order.
        validate_weak_anchor_production_protocol(altered)
        frozen = FrozenPilotProtocol(altered, self.protocol.sha256)
        with self.assertRaisesRegex(PilotIntegrityError, "order changed"):
            verify_weak_anchor_production_corpus(ROOT, frozen, self.catalog)


if __name__ == "__main__":
    unittest.main()
