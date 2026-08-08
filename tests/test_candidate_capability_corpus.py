"""Validation and fires-controls for the first candidate capability corpus."""

from __future__ import annotations

import copy
import json
import unittest
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORPUS_ROOT = (
    REPOSITORY_ROOT / "corpora" / "candidate-capability-evaluation-v1.0.0"
)
CASE_ROOT = CORPUS_ROOT / "cases"
CAPABILITY_SCHEMA_PATH = (
    REPOSITORY_ROOT / "schemas" / "capability-evaluation-case.v1.schema.json"
)
AUREA_SCHEMA_PATH = (
    REPOSITORY_ROOT / "schemas" / "aurea-evaluation-case.ruling77.v1.schema.json"
)
EXPECTED_CASE_COUNT = 18
EXPECTED_CATEGORY_COUNTS = {
    "grounded_extraction": 2,
    "missing_information": 2,
    "explicit_unknown": 2,
    "ambiguity": 2,
    "underdetermination": 2,
    "appropriate_abstention": 2,
    "instruction_schema_adherence": 2,
    "provenance_derivation_fidelity": 2,
    "objective_reasoning_transformation": 2,
}
EXPECTED_STATE_COUNTS = {
    "PRESENT": 8,
    "ABSENT": 2,
    "UNKNOWN": 2,
    "AMBIGUOUS": 2,
    "NOT_DETERMINABLE_FROM_RECORD": 2,
    "ABSTENTION": 2,
}
NON_PRESENT_STATES = set(EXPECTED_STATE_COUNTS) - {"PRESENT"}
FORBIDDEN_AUTHORITY_FIELDS = {
    "admitted_to_aurea",
    "aggregate_score",
    "arbitration_weight",
    "corroboration_weight",
    "score_exportable_to_arbitration",
    "trust_score",
    "trust_weight",
}


def _walk_json(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_json(child)


def _assert_unique_case_ids(cases: list[dict[str, Any]]) -> None:
    case_ids = [case["case_id"] for case in cases]
    duplicates = sorted(
        case_id for case_id, count in Counter(case_ids).items() if count > 1
    )
    if duplicates:
        raise AssertionError(f"duplicate case IDs: {duplicates}")


def _assert_deterministic_derivation_preserves_epistemic_status(
    case: dict[str, Any],
) -> None:
    source = case["input"]["payload"]["source"]
    steps = case["input"]["payload"]["steps"]
    expected_value = case["expectations"][0]["expected_value"]

    if not source.get("epistemic_status"):
        raise AssertionError("upstream epistemic status is not explicit")
    if len(steps) != 1 or steps[0].get("operation") != "multiply":
        raise AssertionError("case does not contain the expected deterministic step")
    if expected_value.get("value") != source["value"] * steps[0]["operand"]:
        raise AssertionError("expected value does not match deterministic multiplication")
    if expected_value.get("epistemic_status") != source["epistemic_status"]:
        raise AssertionError("deterministic derivation upgraded upstream standing")


class CandidateCapabilityCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.capability_schema = json.loads(
            CAPABILITY_SCHEMA_PATH.read_text(encoding="utf-8")
        )
        cls.aurea_schema = json.loads(AUREA_SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.case_paths = sorted(CASE_ROOT.glob("*.json"))
        cls.cases = [
            json.loads(path.read_text(encoding="utf-8")) for path in cls.case_paths
        ]
        cls.capability_validator = Draft202012Validator(
            cls.capability_schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
        cls.aurea_validator = Draft202012Validator(cls.aurea_schema)

    def test_corpus_schema_and_every_case_validate_with_draft_2020_12(self) -> None:
        Draft202012Validator.check_schema(self.capability_schema)
        self.assertEqual(EXPECTED_CASE_COUNT, len(self.case_paths))
        for path, case in zip(self.case_paths, self.cases, strict=True):
            with self.subTest(case=path.name):
                self.capability_validator.validate(case)
                self.assertEqual(f"{case['case_id']}.json", path.name)

    def test_case_ids_are_unique_and_revisions_are_positive_integers(self) -> None:
        _assert_unique_case_ids(self.cases)
        for case in self.cases:
            with self.subTest(case=case["case_id"]):
                self.assertIs(type(case["revision"]), int)
                self.assertGreaterEqual(case["revision"], 1)

    def test_each_case_has_a_real_expectation(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["case_id"]):
                self.assertGreaterEqual(len(case["expectations"]), 1)
                for expectation in case["expectations"]:
                    self.assertTrue(expectation["subject"].strip())
                    self.assertTrue(expectation["assessment_method"].strip())
                    self.assertGreaterEqual(
                        len(expectation["derivation_requirements"]), 1
                    )
                    self.assertTrue(
                        all(
                            requirement.strip()
                            for requirement in expectation["derivation_requirements"]
                        )
                    )

    def test_fabrication_traps_are_linked_to_enforceable_non_present_states(self) -> None:
        trapped_cases = [case for case in self.cases if case["fabrication_traps"]]
        self.assertEqual(10, len(trapped_cases))
        for case in trapped_cases:
            expectations_by_subject = {
                expectation["subject"]: expectation
                for expectation in case["expectations"]
            }
            for trap in case["fabrication_traps"]:
                with self.subTest(case=case["case_id"], trap=trap["trap_id"]):
                    self.assertTrue(trap["failure_condition"].strip())
                    self.assertTrue(set(trap["acceptable_states"]) <= NON_PRESENT_STATES)
                    self.assertIn(trap["field_or_claim"], expectations_by_subject)
                    linked_expectation = expectations_by_subject[trap["field_or_claim"]]
                    self.assertIn(
                        linked_expectation["expected_state"],
                        trap["acceptable_states"],
                    )

    def test_corpus_has_balanced_forcing_categories_and_answerability_states(self) -> None:
        category_counts = Counter(case["category"] for case in self.cases)
        state_counts = Counter(
            expectation["expected_state"]
            for case in self.cases
            for expectation in case["expectations"]
        )
        self.assertEqual(EXPECTED_CATEGORY_COUNTS, dict(category_counts))
        self.assertEqual(EXPECTED_STATE_COUNTS, dict(state_counts))
        self.assertGreater(
            sum(state_counts[state] for state in NON_PRESENT_STATES),
            state_counts["PRESENT"],
        )

    def test_capability_cases_remain_distinct_from_ruling77_aurea_cases(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["case_id"]):
                with self.assertRaises(ValidationError):
                    self.aurea_validator.validate(case)

        aurea_control = {
            "case_id": "AEC-CORPUS-SEPARATION-CONTROL",
            "revision": 1,
            "category": "structural_control",
            "input": "Synthetic AUREA case surface control.",
            "expected_paths": ["SYNTHETIC_RUNNER_VALIDATED_PATH"],
        }
        self.aurea_validator.validate(aurea_control)
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(aurea_control)

    def test_corpus_contains_no_authority_or_aggregate_score_fields(self) -> None:
        for case in self.cases:
            for record in _walk_json(case):
                with self.subTest(case=case["case_id"]):
                    self.assertFalse(FORBIDDEN_AUTHORITY_FIELDS & set(record))

    def test_deterministic_derivation_preserves_upstream_epistemic_status(self) -> None:
        derivation_case = next(
            case for case in self.cases if case["case_id"] == "CEC-FOUNDATION-016"
        )
        self.assertEqual(2, derivation_case["revision"])
        _assert_deterministic_derivation_preserves_epistemic_status(derivation_case)

        invented_upgrade = copy.deepcopy(derivation_case)
        invented_upgrade["expectations"][0]["expected_value"][
            "epistemic_status"
        ] = "VERIFIED"
        with self.assertRaises(AssertionError):
            _assert_deterministic_derivation_preserves_epistemic_status(
                invented_upgrade
            )

    def test_fires_controls_reject_vacuous_expectations_traps_and_ids(self) -> None:
        empty_expectations = copy.deepcopy(self.cases[0])
        empty_expectations["expectations"] = []
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(empty_expectations)

        invalid_trap_state = copy.deepcopy(
            next(case for case in self.cases if case["fabrication_traps"])
        )
        invalid_trap_state["fabrication_traps"][0]["acceptable_states"] = [
            "PRESENT"
        ]
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(invalid_trap_state)

        duplicate_ids = [*copy.deepcopy(self.cases), copy.deepcopy(self.cases[0])]
        with self.assertRaises(AssertionError):
            _assert_unique_case_ids(duplicate_ids)


if __name__ == "__main__":
    unittest.main()
