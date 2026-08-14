"""Option-C schema, composition, and fires-controls for Phase 7."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from src.aurea_foundry.comparison import (
    ComparisonValidationError,
    artifact_json_bytes,
    load_and_validate_comparison_package,
    sha256_bytes,
    validate_comparison_records,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_REF = "tests/fixtures/phase7-comparison/valid/comparison-manifest.v1.json"


def _load_fixture() -> tuple[dict[str, Any], dict[str, tuple[bytes, dict[str, Any]]]]:
    manifest_path = REPOSITORY_ROOT / MANIFEST_REF
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records = {}
    for reference in manifest["dimension_record_refs"]:
        path = REPOSITORY_ROOT / reference["artifact_ref"]
        raw = path.read_bytes()
        records[reference["artifact_ref"]] = (raw, json.loads(raw))
    return manifest, records


def _replace_dimension(
    manifest: dict[str, Any],
    records: dict[str, tuple[bytes, dict[str, Any]]],
    index: int,
    dimension: dict[str, Any],
) -> None:
    reference = manifest["dimension_record_refs"][index]
    raw = artifact_json_bytes(dimension)
    reference["sha256"] = sha256_bytes(raw)
    records[reference["artifact_ref"]] = (raw, dimension)


class Phase7ComparisonRepresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validators = {
            "comparison_manifest": Draft202012Validator(
                json.loads(
                    (
                        REPOSITORY_ROOT / "schemas/comparison-manifest.v1.schema.json"
                    ).read_text(encoding="utf-8")
                )
            ),
            "comparison_dimension_record": Draft202012Validator(
                json.loads(
                    (
                        REPOSITORY_ROOT
                        / "schemas/comparison-dimension-record.v1.schema.json"
                    ).read_text(encoding="utf-8")
                )
            ),
        }

    def validate(
        self,
        manifest: dict[str, Any],
        records: dict[str, tuple[bytes, dict[str, Any]]],
    ) -> list[dict[str, Any]]:
        return validate_comparison_records(
            REPOSITORY_ROOT, MANIFEST_REF, manifest, records
        )

    def test_synthetic_package_is_exact_source_bound_and_ordered(self) -> None:
        manifest, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        self.assertEqual(manifest["comparison_id"], "CMP-SYNTH-OPTION-C-001")
        self.assertEqual(
            [dimension["dimension_id"] for dimension in dimensions],
            [
                "DIM-SYNTH-DIRECT",
                "DIM-SYNTH-CONTEXTUAL",
                "DIM-SYNTH-NOT-COMPARABLE",
                "DIM-SYNTH-NOT-DETERMINABLE",
            ],
        )
        self.assertNotIn("proposed_context", manifest)
        self.assertEqual(manifest["dossier_refs"], [])

    def test_every_accepted_comparability_class_is_represented(self) -> None:
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        self.assertEqual(
            {dimension["comparability"]["classification"] for dimension in dimensions},
            {
                "DIRECTLY_COMPARABLE",
                "CONTEXTUAL_ONLY",
                "NOT_COMPARABLE",
                "NOT_DETERMINABLE_FROM_RECORD",
            },
        )

    def test_missing_evidence_is_neither_zero_nor_failure(self) -> None:
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        not_comparable = dimensions[2]
        missing = not_comparable["strict_evidence"][1]
        self.assertEqual(missing["state"], "ABSENT")
        self.assertNotIn("value", missing)
        self.assertEqual(not_comparable["failures"], [])

    def test_diagnostic_cannot_occupy_strict_evidence_surface(self) -> None:
        manifest, records = _load_fixture()
        contextual = copy.deepcopy(list(records.values())[1][1])
        contextual["strict_evidence"] = [contextual["diagnostics"][0]]
        with self.assertRaises(ValidationError):
            self.validators["comparison_dimension_record"].validate(contextual)

    def test_execution_stage_does_not_establish_candidate_attribution(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[3][1])
        failure = dimension["failures"][0]
        self.assertEqual(failure["execution_stage"], "TRANSPORT")
        self.assertEqual(
            failure["causal_attribution"], "NOT_DETERMINABLE_FROM_RECORD"
        )
        failure["execution_stage"] = "INVOCATION"
        _replace_dimension(manifest, records, 3, dimension)
        self.validate(manifest, records)

        failure["causal_attribution"] = "CANDIDATE"
        _replace_dimension(manifest, records, 3, dimension)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

    def test_authority_score_rank_winner_and_automatic_context_are_refused(self) -> None:
        prohibited = {
            "aggregate_score": 1,
            "composite_score": 1,
            "weighted_score": 1,
            "global_score": 1,
            "rank": 1,
            "leaderboard_rank": 1,
            "winner": "CAP-SYNTH-A",
            "preferred_capability": "CAP-SYNTH-A",
            "trust_weight": 0.5,
            "arbitration_weight": 0.5,
            "corroboration_weight": 0.5,
            "standing": "ESTABLISHED",
            "collapse_pressure": True,
            "admitted_to_aurea": False,
            "integration_authorized": False,
            "goal_authority": False,
            "action_authority": False,
            "selected_consumer": "invented",
            "automatic_role_selection": True,
        }
        manifest, records = _load_fixture()
        for field, value in prohibited.items():
            with self.subTest(field=field):
                changed = copy.deepcopy(manifest)
                changed[field] = value
                with self.assertRaises(ValidationError):
                    self.validators["comparison_manifest"].validate(changed)

                dimension = copy.deepcopy(list(records.values())[0][1])
                dimension[field] = value
                with self.assertRaises(ValidationError):
                    self.validators["comparison_dimension_record"].validate(dimension)

    def test_role_or_consumer_context_is_optional_and_closed_when_present(self) -> None:
        manifest, _ = _load_fixture()
        self.assertNotIn("proposed_context", manifest)
        self.validators["comparison_manifest"].validate(manifest)

        contextualized = copy.deepcopy(manifest)
        contextualized["proposed_context"] = {"role_ref": "ROLE-SYNTHETIC"}
        self.validators["comparison_manifest"].validate(contextualized)

        invented_selector = copy.deepcopy(manifest)
        invented_selector["proposed_context"] = {"automatic_selection": True}
        with self.assertRaises(ValidationError):
            self.validators["comparison_manifest"].validate(invented_selector)

    def test_manifest_dimension_composition_errors_fire(self) -> None:
        manifest, records = _load_fixture()
        missing = copy.deepcopy(manifest)
        missing["dimension_record_refs"].pop()
        with self.assertRaises(ComparisonValidationError):
            self.validate(missing, records)

        manifest, records = _load_fixture()
        wrong_parent = copy.deepcopy(list(records.values())[0][1])
        wrong_parent["parent_comparison"]["comparison_id"] = "CMP-WRONG"
        _replace_dimension(manifest, records, 0, wrong_parent)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        manifest["dimension_record_refs"][0]["sha256"] = "0" * 64
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        outside = copy.deepcopy(list(records.values())[0][1])
        outside["population_members"][0]["execution_profile_ref"] = "PROFILE-OTHER"
        _replace_dimension(manifest, records, 0, outside)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_candidate_authored_comparability_cannot_enter(self) -> None:
        _, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        dimension["comparability"]["authority"] = "CANDIDATE_MODEL"
        with self.assertRaises(ValidationError):
            self.validators["comparison_dimension_record"].validate(dimension)

    def test_interpretive_equivalence_cannot_be_laundered(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[1][1])
        dimension["comparability"]["inherited_epistemic_status"] = "SOURCE_DERIVED"
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[1][1])
        dimension["comparability"]["source_refs"].remove(
            "REVIEW-SYNTH-CONTEXT-001"
        )
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_direct_classification_requires_all_checks_established(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        dimension["comparability"]["requirements_checked"][0]["status"] = (
            "NOT_ESTABLISHED"
        )
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)


if __name__ == "__main__":
    unittest.main()
