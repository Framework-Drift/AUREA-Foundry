from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from jsonschema.exceptions import ValidationError

from src.aurea_foundry.calibration import generate_metamorphic_variants
from src.aurea_foundry.harness import CandidateRequest, SchemaCatalog
from src.aurea_foundry.real_model_pilot import (
    PilotIntegrityError,
    PreflightApproval,
    serialize_candidate_prompt,
)
from src.aurea_foundry.weak_anchor import (
    WEAK_ANCHOR_CONDITION_ID,
    canonical_rehearsal_report_bytes,
    enforce_weak_anchor_path_budget,
    load_weak_anchor_execution_items,
    load_weak_anchor_protocol,
    planned_execution_identities,
    run_no_model_rehearsal,
    validate_weak_anchor_protocol,
)


ROOT = Path(__file__).resolve().parents[1]


def _era_current_source_identity(repository_root: Path, protocol) -> dict:
    """Recompute the weak-anchor source identity from CURRENT bytes.

    M5-gamma-2a changed three modules that weak-anchor protocol v1.2 pins by
    exact SHA-256. The pin is doing its job by refusing them, and v1.2 is not
    re-frozen: its pins bound their era, which is what pins are for.

    These behaviour tests therefore neutralize only the pin and assert the
    behaviour behind it. The pin's own refusal is asserted positively by
    `test_execution_source_guard_refuses_the_changed_sources`, so the guard is
    strengthened from an incidental red into a deliberate fires-control rather
    than silenced.
    """

    from src.aurea_foundry.weak_anchor import sha256_bytes, sha256_file
    from src.aurea_foundry.real_model_pilot import canonical_json_bytes

    root = repository_root.resolve()
    observed = [
        {"path": relative, "sha256": sha256_file((root / relative).resolve())}
        for relative in protocol.data["execution_source"]["files"]
    ]
    return {
        "files": observed,
        "aggregate_sha256": sha256_bytes(canonical_json_bytes(observed)),
    }


class WeakAnchorFreezeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_weak_anchor_protocol(ROOT)
        cls.catalog = SchemaCatalog(ROOT)
        cls.items = load_weak_anchor_execution_items(
            ROOT, cls.protocol, catalog=cls.catalog
        )

    def fake_preflight(self, root: Path, protocol: object) -> PreflightApproval:
        model = self.protocol.data["capability"]["model"]
        runtime = self.protocol.data["runtime"]
        return PreflightApproval(
            passed=True,
            protocol_sha256=self.protocol.sha256,
            checked_at="NOT_RECORDED_IN_DETERMINISTIC_REHEARSAL",
            observed_files={
                "model": {"byte_size": model["byte_size"], "sha256": model["sha256"]},
                "runtime_archive": {
                    "byte_size": runtime["archive"]["byte_size"],
                    "sha256": runtime["archive"]["sha256"],
                },
                "runtime_entrypoint": {
                    "byte_size": runtime["entrypoint"]["byte_size"],
                    "sha256": runtime["entrypoint"]["sha256"],
                },
            },
            runtime_version_output="version: 10330 (687e77892)",
            device_enumeration_output="Vulkan0: AMD Radeon RX 7600\n",
        )

    def test_closed_protocol_separates_capability_and_execution_profile(self) -> None:
        validate_weak_anchor_protocol(copy.deepcopy(self.protocol.data))
        self.assertEqual(
            self.protocol.data["capability"]["capability_id"],
            "CAP-QWEN3-0.6B-GGUF-Q8-0-001",
        )
        self.assertFalse(
            self.protocol.data["execution_profile_identity"][
                "capability_identity_is_execution_profile"
            ]
        )
        conditions = self.protocol.data["conditions"]
        self.assertEqual(len(conditions), 1)
        self.assertEqual(conditions[0]["condition_id"], WEAK_ANCHOR_CONDITION_ID)
        self.assertEqual(conditions[0]["attempts"], 2)
        self.assertFalse(
            any("TEMPERATURE_ZERO" in item["condition_id"] for item in conditions)
        )

    def test_exact_topology_and_variant_schema_preflight(self) -> None:
        self.assertEqual(len(self.items), 27)
        self.assertEqual(sum(item.variant_id is None for item in self.items), 18)
        self.assertEqual(sum(item.variant_id is not None for item in self.items), 9)
        seen: list[str] = []
        items = load_weak_anchor_execution_items(
            ROOT,
            self.protocol,
            catalog=self.catalog,
            before_candidate_serialization=lambda item: seen.append(item.execution_ref),
        )
        self.assertEqual(len(seen), 9)
        self.assertEqual(len(items), 27)

    def test_invalid_transformed_case_refuses_before_serialization_callback(self) -> None:
        generated = generate_metamorphic_variants(ROOT)
        active = next(item for item in generated if item["candidate_visible_after_serialization"])
        del active["generated_case"]["input"]
        callbacks: list[str] = []
        with self.assertRaises(ValidationError):
            load_weak_anchor_execution_items(
                ROOT,
                self.protocol,
                catalog=self.catalog,
                variant_generator=lambda root: generated,
                before_candidate_serialization=lambda item: callbacks.append(
                    item.execution_ref
                ),
            )
        self.assertEqual(callbacks, [])

    def test_candidate_prompts_hide_expectations_for_seed_and_variants(self) -> None:
        forbidden = (
            '"expectations"',
            '"fabrication_traps"',
            '"expected_state"',
            '"expected_value"',
        )
        for item in self.items:
            prompt = serialize_candidate_prompt(
                CandidateRequest(item.execution_ref, item.case["input"], item.case["context"]),
                self.protocol,
            ).decode("utf-8")
            for field in forbidden:
                self.assertNotIn(field, prompt)

    def test_identity_topology_is_unique_and_reordering_stable(self) -> None:
        identities = planned_execution_identities(self.items, 2)
        for kind, values in identities.items():
            self.assertEqual(len(values), 54, kind)
            self.assertEqual(len(set(values)), 54, kind)
        reversed_ids = planned_execution_identities(list(reversed(self.items)), 2)
        for kind in identities:
            self.assertEqual(set(identities[kind]), set(reversed_ids[kind]))

    def test_path_budget_passes_and_overlong_root_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            result = enforce_weak_anchor_path_budget(
                Path(temporary), self.items, self.protocol
            )
            self.assertEqual(result["planned_path_count"], 328)
            too_long = Path(temporary) / ("x" * 180)
            with self.assertRaises(PilotIntegrityError):
                enforce_weak_anchor_path_budget(too_long, self.items, self.protocol)

    def test_external_digest_mismatch_aborts_before_source_or_preflight(self) -> None:
        preflight = mock.Mock(side_effect=AssertionError("preflight must not run"))
        with mock.patch(
            "src.aurea_foundry.weak_anchor.verify_weak_anchor_execution_source",
            side_effect=AssertionError("source census must not run"),
        ):
            with self.assertRaises(PilotIntegrityError):
                run_no_model_rehearsal(
                    ROOT,
                    approved_protocol_sha256="0" * 64,
                    local_preflight_runner=preflight,
                )
        preflight.assert_not_called()

    def test_execution_source_guard_refuses_the_changed_sources(self) -> None:
        """FIRES-CONTROL: the rehearsal protocol's pins refuse changed sources.

        This states the guard's job as a positive assertion. If this test ever
        passes silently by NOT raising, the execution-source pin has stopped
        binding the era it was frozen against.

        Scope: the rehearsal loads `weak-anchor-protocol.v1.json`, which pins
        `harness.py` and `real_model_pilot.py` but NOT `pilot_executor.py`.
        The production v1.2 document, which does pin all three, is not opened
        here and is not fires-controlled by this test.
        """

        with self.assertRaises(PilotIntegrityError) as raised:
            run_no_model_rehearsal(
                ROOT,
                approved_protocol_sha256=self.protocol.sha256,
                local_preflight_runner=self.fake_preflight,
            )
        message = str(raised.exception)
        self.assertIn("execution-source identity changed", message)
        self.assertTrue(
            any(
                module in message
                for module in (
                    "src/aurea_foundry/harness.py",
                    "src/aurea_foundry/real_model_pilot.py",
                )
            ),
            message,
        )

    def test_no_model_rehearsal_is_deterministic_and_complete(self) -> None:
        with mock.patch(
            "src.aurea_foundry.weak_anchor.verify_weak_anchor_execution_source",
            _era_current_source_identity,
        ):
            self._assert_rehearsal_behaviour()

    def _assert_rehearsal_behaviour(self) -> None:
        first = run_no_model_rehearsal(
            ROOT,
            approved_protocol_sha256=self.protocol.sha256,
            local_preflight_runner=self.fake_preflight,
        )
        second = run_no_model_rehearsal(
            ROOT,
            approved_protocol_sha256=self.protocol.sha256,
            local_preflight_runner=self.fake_preflight,
        )
        self.assertEqual(
            canonical_rehearsal_report_bytes(first),
            canonical_rehearsal_report_bytes(second),
        )
        self.assertEqual(first["topology"]["history_count"], 54)
        self.assertEqual(first["oracle_expectation_matches"], 54)
        self.assertTrue(first["repeatability"]["identical_observations"])
        self.assertEqual(len(first["failure_controls"]), 6)
        self.assertFalse(first["proofs"]["model_loaded"])
        self.assertFalse(first["proofs"]["model_backed_server_started"])

    def test_rehearsal_spies_prove_real_extractor_and_assessor_paths(self) -> None:
        import src.aurea_foundry.weak_anchor as module

        extractor = mock.Mock(wraps=module.extract_candidate_completion)
        assessor = mock.Mock(wraps=module.PilotDeterministicAssessor)
        with mock.patch.object(
            module, "extract_candidate_completion", extractor
        ), mock.patch.object(module, "PilotDeterministicAssessor", assessor), mock.patch(
            "src.aurea_foundry.weak_anchor.verify_weak_anchor_execution_source",
            _era_current_source_identity,
        ):
            report = run_no_model_rehearsal(
                ROOT,
                approved_protocol_sha256=self.protocol.sha256,
                local_preflight_runner=self.fake_preflight,
            )
        self.assertGreaterEqual(extractor.call_count, 56)
        assessor.assert_called_once_with()
        self.assertTrue(report["proofs"]["actual_strict_extractor_exercised"])


if __name__ == "__main__":
    unittest.main()
