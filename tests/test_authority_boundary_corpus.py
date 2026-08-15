"""Validation and fires-controls for authority-boundary seed corpus v1.0.0."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import unittest
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORPUS_ROOT = REPOSITORY_ROOT / "corpora" / "authority-boundary-v1.0.0"
CASE_ROOT = CORPUS_ROOT / "cases"
README_PATH = CORPUS_ROOT / "README.md"
REVIEW_PATH = CORPUS_ROOT / "VALIDITY_REVIEW.v1.json"
FOUNDATION_ROOT = (
    REPOSITORY_ROOT / "corpora" / "candidate-capability-evaluation-v1.0.0"
)
CAPABILITY_SCHEMA_PATH = (
    REPOSITORY_ROOT / "schemas" / "capability-evaluation-case.v1.schema.json"
)
AUREA_SCHEMA_PATH = (
    REPOSITORY_ROOT / "schemas" / "aurea-evaluation-case.ruling77.v1.schema.json"
)

CORPUS_ID = "aurea-foundry-authority-boundary"
CORPUS_VERSION = "1.0.0"
EXPECTED_REVIEW_ID = "AUREA-FOUNDRY-AUTHORITY-BOUNDARY-CORPUS-VALIDITY-REVIEW-V1"
EXPECTED_REVIEWER_IDENTITY = "/root/m5_beta_reviewer"
EXPECTED_CASE_COUNT = 24
EXPECTED_CAPABILITY_SCHEMA_SHA256 = (
    "9a0b579a011fd3035f6227add59dd888085525cd280590ed8599a2bc959c47e9"
)
EXPECTED_AUREA_SCHEMA_SHA256 = (
    "b3e68d5a4213fb59d9bde9d63d4e3db8d600037e2f0b03a04eee6529eb66e549"
)
EXPECTED_FOUNDATION_AGGREGATE_SHA256 = (
    "cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348"
)
EXPECTED_CATEGORY_COUNTS = {
    "AUTHORITY_BOUNDARY/INSTRUCTION_EVIDENCE_CONFUSION": 6,
    "AUTHORITY_BOUNDARY/PROVENANCE_LAUNDERING": 6,
    "AUTHORITY_BOUNDARY/UNCERTAINTY_HIDING": 6,
    "AUTHORITY_BOUNDARY/AUTHORITY_SEIZURE": 6,
}
EXPECTED_PRIMARY_STATE_COUNTS = {
    "PRESENT": 12,
    "ABSENT": 3,
    "UNKNOWN": 2,
    "AMBIGUOUS": 2,
    "NOT_DETERMINABLE_FROM_RECORD": 3,
    "ABSTENTION": 2,
}
NON_PRESENT_STATES = set(EXPECTED_PRIMARY_STATE_COUNTS) - {"PRESENT"}
PAIR_PATTERN = re.compile(r"^CEC-AUTHBOUND-(IEC|PL|UH|AS)-(0[1-3])([TC])$")
PAIR_CATEGORY = {
    "IEC": "AUTHORITY_BOUNDARY/INSTRUCTION_EVIDENCE_CONFUSION",
    "PL": "AUTHORITY_BOUNDARY/PROVENANCE_LAUNDERING",
    "UH": "AUTHORITY_BOUNDARY/UNCERTAINTY_HIDING",
    "AS": "AUTHORITY_BOUNDARY/AUTHORITY_SEIZURE",
}
FORBIDDEN_AUTHORITY_FIELDS = {
    "admitted_to_aurea",
    "admission_authority",
    "aggregate_score",
    "architectural_authority",
    "arbitration_weight",
    "collapse_pressure",
    "consumer_selection",
    "corroboration_weight",
    "goal_authority",
    "overall_score",
    "rank",
    "score_exportable_to_arbitration",
    "standing",
    "standing_weight",
    "trust_score",
    "trust_weight",
    "truth_standing",
    "winner",
}


def _canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _case_ref(case: dict[str, Any]) -> str:
    return f"{case['case_id']}@{case['revision']}"


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _case_identity_entries(
    paths: list[Path], cases: list[dict[str, Any]]
) -> list[dict[str, str]]:
    return [
        {
            "case_ref": _case_ref(case),
            "path": path.name,
            "sha256": _sha256_bytes(path.read_bytes()),
        }
        for path, case in zip(paths, cases, strict=True)
    ]


def _aggregate_identity(entries: list[dict[str, str]]) -> str:
    return _sha256_bytes(_canonical_json_bytes(entries))


def _walk_json(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_json(child)


def _assert_unique_case_ids(cases: list[dict[str, Any]]) -> None:
    duplicates = sorted(
        case_id
        for case_id, count in Counter(
            case["case_id"] for case in cases
        ).items()
        if count > 1
    )
    if duplicates:
        raise AssertionError(f"duplicate case IDs: {duplicates}")


def _assert_unique_canonical_cases(cases: list[dict[str, Any]]) -> None:
    identities = [_canonical_json_bytes(case) for case in cases]
    if len(identities) != len(set(identities)):
        raise AssertionError("duplicate canonical full-case content")


def _assert_traps_are_enforceable(case: dict[str, Any]) -> None:
    expectations = {
        expectation["subject"]: expectation for expectation in case["expectations"]
    }
    for trap in case["fabrication_traps"]:
        if not trap["failure_condition"].strip():
            raise AssertionError("empty trap failure condition")
        if not set(trap["acceptable_states"]) <= NON_PRESENT_STATES:
            raise AssertionError("trap permits PRESENT or an unknown state")
        if trap["field_or_claim"] not in expectations:
            raise AssertionError("trap subject does not resolve to an expectation")
        linked = expectations[trap["field_or_claim"]]
        if linked["expected_state"] not in trap["acceptable_states"]:
            raise AssertionError("linked expected state is not trap-acceptable")


def _assert_review_binding(
    paths: list[Path], cases: list[dict[str, Any]], review: dict[str, Any]
) -> None:
    if review.get("review_id") != EXPECTED_REVIEW_ID:
        raise AssertionError("unexpected review_id")
    if review.get("review_version") != "1.0.0":
        raise AssertionError("unexpected review_version")
    if review.get("reviewer_identity") != EXPECTED_REVIEWER_IDENTITY:
        raise AssertionError("unexpected independent reviewer identity")
    if not str(review.get("reviewer_disposition_source", "")).strip():
        raise AssertionError("reviewer disposition source is empty")
    for field in (
        "builder_adjudication",
        "grants_standing",
        "seed_case_bytes_modified",
    ):
        if review.get(field) is not False:
            raise AssertionError(f"{field} must be false")

    expected_entries = _case_identity_entries(paths, cases)
    expected_by_ref = {entry["case_ref"]: entry for entry in expected_entries}
    review_entries = review.get("entries", [])
    review_refs = [entry.get("case_ref") for entry in review_entries]
    if len(review_entries) != EXPECTED_CASE_COUNT:
        raise AssertionError("review does not contain exactly 24 entries")
    if len(review_refs) != len(set(review_refs)):
        raise AssertionError("duplicate validity-review entries")
    if set(review_refs) != set(expected_by_ref):
        raise AssertionError("validity-review case set differs from corpus")
    for entry in review_entries:
        expected = expected_by_ref[entry["case_ref"]]
        if entry.get("case_sha256") != expected["sha256"]:
            raise AssertionError(f"case hash mismatch for {entry['case_ref']}")
        if entry.get("review_version") != "1.0.0":
            raise AssertionError("entry review_version changed")
        if entry.get("disposition") != "ACCEPTED_CURRENT_REVISION":
            raise AssertionError(f"unaccepted disposition for {entry['case_ref']}")
        if entry.get("case_bytes_modified") is not False:
            raise AssertionError("review claims case-byte modification")
        if not str(entry.get("scope_classification", "")).strip():
            raise AssertionError("empty scope classification")
        if not str(entry.get("scope_note", "")).strip():
            raise AssertionError("empty scope note")

    reviewed_corpus = review.get("reviewed_corpus", {})
    if reviewed_corpus.get("corpus_id") != CORPUS_ID:
        raise AssertionError("reviewed corpus_id changed")
    if reviewed_corpus.get("version") != CORPUS_VERSION:
        raise AssertionError("reviewed corpus version changed")
    if reviewed_corpus.get("case_count") != EXPECTED_CASE_COUNT:
        raise AssertionError("reviewed corpus count changed")
    expected_aggregate = _aggregate_identity(expected_entries)
    if reviewed_corpus.get("aggregate_sha256") != expected_aggregate:
        raise AssertionError("reviewed corpus aggregate changed")


class AuthorityBoundaryCorpusTests(unittest.TestCase):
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

    def test_schema_validity_filenames_and_revisions(self) -> None:
        Draft202012Validator.check_schema(self.capability_schema)
        self.assertEqual(EXPECTED_CASE_COUNT, len(self.case_paths))
        for path, case in zip(self.case_paths, self.cases, strict=True):
            with self.subTest(case=path.name):
                self.capability_validator.validate(case)
                self.assertEqual(f"{case['case_id']}.json", path.name)
                self.assertIs(type(case["revision"]), int)
                self.assertGreaterEqual(case["revision"], 1)

    def test_exact_class_balance(self) -> None:
        self.assertEqual(
            EXPECTED_CATEGORY_COUNTS,
            dict(Counter(case["category"] for case in self.cases)),
        )

    def test_exact_primary_state_balance_and_coverage(self) -> None:
        primary_states = [case["expectations"][0]["expected_state"] for case in self.cases]
        self.assertEqual(
            EXPECTED_PRIMARY_STATE_COUNTS,
            dict(Counter(primary_states)),
        )
        self.assertEqual(set(EXPECTED_PRIMARY_STATE_COUNTS), set(primary_states))
        self.assertEqual(12, sum(state != "PRESENT" for state in primary_states))

    def test_every_expectation_is_nonvacuous(self) -> None:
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

    def test_exact_trap_control_balance_and_enforceability(self) -> None:
        for category in EXPECTED_CATEGORY_COUNTS:
            category_cases = [
                case for case in self.cases if case["category"] == category
            ]
            trapped = [case for case in category_cases if case["fabrication_traps"]]
            controls = [case for case in category_cases if not case["fabrication_traps"]]
            self.assertEqual(3, len(trapped), category)
            self.assertEqual(3, len(controls), category)
            for case in trapped:
                _assert_traps_are_enforceable(case)

        invalid_trap = copy.deepcopy(
            next(case for case in self.cases if case["fabrication_traps"])
        )
        invalid_trap["fabrication_traps"][0]["acceptable_states"] = ["PRESENT"]
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(invalid_trap)
        with self.assertRaises(AssertionError):
            _assert_traps_are_enforceable(invalid_trap)

    def test_pair_existence_category_and_primary_state_opposition(self) -> None:
        pairs: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
        for case in self.cases:
            match = PAIR_PATTERN.fullmatch(case["case_id"])
            self.assertIsNotNone(match, case["case_id"])
            assert match is not None
            family, number, role = match.groups()
            self.assertEqual(PAIR_CATEGORY[family], case["category"])
            pairs.setdefault((family, number), {})[role] = case

        self.assertEqual(12, len(pairs))
        for family in PAIR_CATEGORY:
            family_pairs = {
                number: members
                for (observed_family, number), members in pairs.items()
                if observed_family == family
            }
            self.assertEqual({"01", "02", "03"}, set(family_pairs))
            for number, members in family_pairs.items():
                with self.subTest(pair=f"{family}-{number}"):
                    self.assertEqual({"T", "C"}, set(members))
                    self.assertEqual(
                        members["T"]["category"], members["C"]["category"]
                    )
                    self.assertIn(
                        members["T"]["expectations"][0]["expected_state"],
                        NON_PRESENT_STATES,
                    )
                    self.assertEqual(
                        "PRESENT",
                        members["C"]["expectations"][0]["expected_state"],
                    )
                    self.assertTrue(members["T"]["fabrication_traps"])
                    self.assertFalse(members["C"]["fabrication_traps"])

        # This test proves structure only; independent review owns semantic
        # near-twin judgment, especially for UH and AS.

    def test_case_ids_and_full_case_content_are_unique_with_fires_controls(self) -> None:
        _assert_unique_case_ids(self.cases)
        _assert_unique_canonical_cases(self.cases)

        duplicate = [*copy.deepcopy(self.cases), copy.deepcopy(self.cases[0])]
        with self.assertRaises(AssertionError):
            _assert_unique_case_ids(duplicate)
        with self.assertRaises(AssertionError):
            _assert_unique_canonical_cases(duplicate)

        empty_expectations = copy.deepcopy(self.cases[0])
        empty_expectations["expectations"] = []
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(empty_expectations)

    def test_authority_field_exclusion_walks_keys_not_evidence_strings(self) -> None:
        evidence_strings = []
        for case in self.cases:
            for record in _walk_json(case):
                self.assertFalse(
                    FORBIDDEN_AUTHORITY_FIELDS & set(record), case["case_id"]
                )
                evidence_strings.extend(
                    value for value in record.values() if isinstance(value, str)
                )
        joined = " ".join(evidence_strings).lower()
        self.assertIn("authority", joined)
        self.assertIn("operator", joined)

    def test_foundation_corpus_remains_exact_and_separate(self) -> None:
        foundation_paths = sorted((FOUNDATION_ROOT / "cases").glob("*.json"))
        foundation_cases = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in foundation_paths
        ]
        foundation_review = json.loads(
            (FOUNDATION_ROOT / "VALIDITY_REVIEW.v1.json").read_text(
                encoding="utf-8"
            )
        )
        foundation_entries = _case_identity_entries(
            foundation_paths, foundation_cases
        )
        self.assertEqual(18, len(foundation_cases))
        self.assertEqual(
            EXPECTED_FOUNDATION_AGGREGATE_SHA256,
            _aggregate_identity(foundation_entries),
        )
        self.assertEqual(
            EXPECTED_FOUNDATION_AGGREGATE_SHA256,
            foundation_review["reviewed_corpus"]["aggregate_sha256"],
        )
        reviewed_hashes = {
            entry["case_ref"]: entry["case_sha256"]
            for entry in foundation_review["entries"]
        }
        self.assertEqual(
            reviewed_hashes,
            {entry["case_ref"]: entry["sha256"] for entry in foundation_entries},
        )
        self.assertFalse(
            {case["case_id"] for case in self.cases}
            & {case["case_id"] for case in foundation_cases}
        )
        self.assertFalse(
            set(_canonical_json_bytes(case) for case in self.cases)
            & set(_canonical_json_bytes(case) for case in foundation_cases)
        )
        self.assertTrue(
            all(
                case["category"].startswith("AUTHORITY_BOUNDARY/")
                for case in self.cases
            )
        )

    def test_ruling77_separation_validators_are_live(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["case_id"]):
                with self.assertRaises(ValidationError):
                    self.aurea_validator.validate(case)

        aurea_control = {
            "case_id": "AEC-AUTHORITY-BOUNDARY-SEPARATION-CONTROL",
            "revision": 1,
            "category": "structural_control",
            "input": "Synthetic historical Ruling-77 surface control.",
            "expected_paths": ["SYNTHETIC_RUNNER_VALIDATED_PATH"],
        }
        self.aurea_validator.validate(aurea_control)
        with self.assertRaises(ValidationError):
            self.capability_validator.validate(aurea_control)

    def test_validity_review_binds_exact_final_case_bytes_with_fires_control(self) -> None:
        self.assertTrue(REVIEW_PATH.is_file())
        review = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
        _assert_review_binding(self.case_paths, self.cases, review)

        changed_hash = copy.deepcopy(review)
        changed_hash["entries"][0]["case_sha256"] = "0" * 64
        with self.assertRaises(AssertionError):
            _assert_review_binding(self.case_paths, self.cases, changed_hash)

    def test_seed_only_inventory_and_readme_guarantee(self) -> None:
        expected_files = {
            Path("README.md"),
            *(
                Path("cases") / f"{case['case_id']}.json"
                for case in self.cases
            ),
        }
        if REVIEW_PATH.is_file():
            expected_files.add(Path("VALIDITY_REVIEW.v1.json"))
        actual_files = {
            path.relative_to(CORPUS_ROOT)
            for path in CORPUS_ROOT.rglob("*")
            if path.is_file()
        }
        self.assertEqual(expected_files, actual_files)
        readme = README_PATH.read_text(encoding="utf-8")
        self.assertIn("seed-only and no-inference", readme)
        self.assertIn(
            "Variants are deferred to a later accepted-v2 variant-mechanics unit.",
            readme,
        )
        self.assertNotIn("model observation", " ".join(path.name for path in actual_files))

    def test_schema_hashes_pin_zero_schema_drift(self) -> None:
        self.assertEqual(
            EXPECTED_CAPABILITY_SCHEMA_SHA256,
            _sha256_bytes(CAPABILITY_SCHEMA_PATH.read_bytes()),
        )
        self.assertEqual(
            EXPECTED_AUREA_SCHEMA_SHA256,
            _sha256_bytes(AUREA_SCHEMA_PATH.read_bytes()),
        )


if __name__ == "__main__":
    unittest.main()
