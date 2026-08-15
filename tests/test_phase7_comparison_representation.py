"""Option-C representation-integrity and fires-controls for Phase 7."""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from src.aurea_foundry.comparison import (
    COMPARABILITY_REQUIREMENTS,
    ComparisonValidationError,
    artifact_json_bytes,
    load_and_validate_comparison_package,
    project_native_comparison_requirement,
    resolve_comparison_source_identity,
    resolve_native_derivation_source_ref,
    sha256_bytes,
    validate_comparison_records,
    validate_native_strict_measurement_evidence,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_REF = "tests/fixtures/phase7-comparison/valid/comparison-manifest.v1.json"
FIXTURE_ROOT_REF = "tests/fixtures/phase7-comparison/valid"


def _load_fixture(
    repository_root: Path = REPOSITORY_ROOT,
) -> tuple[dict[str, Any], dict[str, tuple[bytes, dict[str, Any]]]]:
    manifest = json.loads((repository_root / MANIFEST_REF).read_text(encoding="utf-8"))
    records = {}
    for reference in manifest["dimension_record_refs"]:
        path = repository_root / reference["artifact_ref"]
        raw = path.read_bytes()
        records[reference["artifact_ref"]] = (raw, json.loads(raw))
    return manifest, records


@contextmanager
def _copied_fixture_repository():
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory)
        (root / "schemas").mkdir()
        for filename in (
            "comparison-manifest.v1.schema.json",
            "comparison-dimension-record.v1.schema.json",
            "comparison-review.v1.schema.json",
            "capability-manifest.v1.schema.json",
            "experiment-record.v1.schema.json",
            "derivation-chain.v1.schema.json",
            "capability-dossier.v1.schema.json",
            "capability-dossier.v2.schema.json",
        ):
            shutil.copy2(REPOSITORY_ROOT / "schemas" / filename, root / "schemas")
        destination = root / FIXTURE_ROOT_REF
        destination.parent.mkdir(parents=True)
        shutil.copytree(REPOSITORY_ROOT / FIXTURE_ROOT_REF, destination)
        yield root


def _rewrite_source(
    repository_root: Path,
    manifest: dict[str, Any],
    record_ref: str,
    document: dict[str, Any],
) -> None:
    source = next(
        item for item in manifest["construction_sources"]
        if item["record_ref"] == record_ref
    )
    raw = artifact_json_bytes(document)
    (repository_root / source["artifact_ref"]).write_bytes(raw)
    source["sha256"] = sha256_bytes(raw)


def _source_document(
    repository_root: Path, manifest: dict[str, Any], record_ref: str
) -> dict[str, Any]:
    source = next(
        item for item in manifest["construction_sources"]
        if item["record_ref"] == record_ref
    )
    return json.loads((repository_root / source["artifact_ref"]).read_text("utf-8"))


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
            name: Draft202012Validator(
                json.loads((REPOSITORY_ROOT / "schemas" / filename).read_text("utf-8"))
            )
            for name, filename in {
                "manifest": "comparison-manifest.v1.schema.json",
                "dimension": "comparison-dimension-record.v1.schema.json",
                "review": "comparison-review.v1.schema.json",
            }.items()
        }

    def validate(
        self,
        manifest: dict[str, Any],
        records: dict[str, tuple[bytes, dict[str, Any]]],
        repository_root: Path = REPOSITORY_ROOT,
    ) -> list[dict[str, Any]]:
        return validate_comparison_records(
            repository_root, MANIFEST_REF, manifest, records
        )

    def test_synthetic_package_preserves_all_four_classes_and_no_view(self) -> None:
        manifest, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        self.assertEqual(
            [item["dimension_id"] for item in dimensions],
            [
                "DIM-SYNTH-DIRECT",
                "DIM-SYNTH-CONTEXTUAL",
                "DIM-SYNTH-NOT-COMPARABLE",
                "DIM-SYNTH-NOT-DETERMINABLE",
            ],
        )
        self.assertEqual(
            {item["comparability"]["classification"] for item in dimensions},
            {
                "DIRECTLY_COMPARABLE",
                "CONTEXTUAL_ONLY",
                "NOT_COMPARABLE",
                "NOT_DETERMINABLE_FROM_RECORD",
            },
        )
        self.assertNotIn("proposed_context", manifest)
        self.assertFalse(any(REPOSITORY_ROOT.glob("schemas/comparison-view*.json")))

    def test_direct_accounting_is_complete_but_results_are_independent(self) -> None:
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        direct = dimensions[0]
        self.assertEqual(
            {item["requirement_id"] for item in direct["comparability"]["requirements_checked"]},
            COMPARABILITY_REQUIREMENTS,
        )
        self.assertEqual(
            [item["value"] for item in direct["strict_evidence"]], [2, 1]
        )
        histories = [
            json.loads(
                (REPOSITORY_ROOT / FIXTURE_ROOT_REF / "sources" / name).read_text("utf-8")
            )
            for name in ("history-a.json", "history-b.json")
        ]
        self.assertNotEqual(
            histories[0]["results"]["case_results"],
            histories[1]["results"]["case_results"],
        )
        self.assertNotEqual(
            histories[0]["repeatability"]["identical_observations"],
            histories[1]["repeatability"]["identical_observations"],
        )
        self.assertNotEqual(
            histories[0]["derivation_chain_refs"],
            histories[1]["derivation_chain_refs"],
        )

    def test_attempt_eligibility_ignores_results_and_reproduction_prose(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            document = _source_document(repository_root, manifest, "EXP-SYNTH-B@1")
            document["results"]["case_results"][0]["observation_state"] = "FAILED"
            document["results"]["case_results"][0]["observed_output_ref"] = {
                "state": "ABSENT",
                "reason": "Deliberately different result material.",
            }
            document["repeatability"]["identical_observations"] = True
            document["repeatability"]["variation_notes"] = "Changed result summary."
            document["repeatability"]["reproduction_instructions"] = (
                "Free-form prose is not attempt-scope identity."
            )
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-B@1", document)
            self.validate(manifest, records, repository_root)

    def test_valid_histories_have_no_comparison_only_population_parameters(self) -> None:
        prohibited = {
            "population_id",
            "included_case_refs",
            "excluded_case_refs",
            "exclusion_basis",
        }
        for filename in ("history-a.json", "history-b.json"):
            history = json.loads(
                (
                    REPOSITORY_ROOT
                    / FIXTURE_ROOT_REF
                    / "sources"
                    / filename
                ).read_text("utf-8")
            )
            self.assertTrue(prohibited.isdisjoint(history["parameters"]))

    def test_population_semantics_have_no_deterministic_native_projection(self) -> None:
        history = json.loads(
            (
                REPOSITORY_ROOT
                / FIXTURE_ROOT_REF
                / "sources/history-a.json"
            ).read_text("utf-8")
        )
        with self.assertRaisesRegex(
            ComparisonValidationError,
            "no fixed native eligibility projection exists",
        ):
            project_native_comparison_requirement(
                "POPULATION_AND_DENOMINATOR", history
            )
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        requirement = next(
            item
            for item in dimensions[0]["comparability"]["requirements_checked"]
            if item["requirement_id"] == "POPULATION_AND_DENOMINATOR"
        )
        self.assertEqual(
            requirement["review_attestation_ref"],
            "REVIEW-SYNTH-DIRECT-POPULATION-EST@1",
        )
        self.assertNotIn("deterministic_check", requirement)

    def test_native_eligibility_field_drift_refuses_direct(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            document = _source_document(repository_root, manifest, "EXP-SYNTH-B@1")
            document["parameters"]["corpus_aggregate_sha256"] = "9" * 64
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-B@1", document)
            with self.assertRaisesRegex(
                ComparisonValidationError, "eligibility projections differ"
            ):
                self.validate(manifest, records, repository_root)

    def test_substantive_string_reference_cannot_claim_determinism(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        requirement = next(
            item for item in direct["comparability"]["requirements_checked"]
            if item["requirement_id"] == "SCORING_AND_ASSESSMENT"
        )
        requirement.pop("review_attestation_ref")
        requirement["source_refs"] = ["EXP-SYNTH-A@1", "EXP-SYNTH-B@1"]
        requirement["deterministic_check"] = {
            "method": "FIXED_NATIVE_REQUIREMENT_PROJECTION_EQUALITY",
            "evidence_bindings": [
                {"member_ref": "MEMBER-A", "source_ref": "EXP-SYNTH-A@1"},
                {"member_ref": "MEMBER-B", "source_ref": "EXP-SYNTH-B@1"},
            ],
        }
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(
            ComparisonValidationError, "substantive semantics"
        ):
            self.validate(manifest, records)

    def test_strict_measurement_content_is_exactly_native_bound(self) -> None:
        for field, value in (
            ("value", 999),
            ("measurement_name", "renamed"),
            ("unit", "ratio"),
            ("case_ref", "CASE-OTHER@1"),
        ):
            with self.subTest(field=field):
                manifest, records = _load_fixture()
                direct = copy.deepcopy(list(records.values())[0][1])
                direct["strict_evidence"][0][field] = value
                _replace_dimension(manifest, records, 0, direct)
                with self.assertRaisesRegex(
                    ComparisonValidationError, "changes native measurement content"
                ):
                    self.validate(manifest, records)

    def test_chain_bound_measurement_status_remains_not_determinable(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        direct["strict_evidence"][0]["epistemic_status"] = "OBSERVED"
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)

        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        direct = dimensions[0]
        self.assertEqual(
            direct["comparability"]["classification"], "DIRECTLY_COMPARABLE"
        )
        for evidence in direct["strict_evidence"]:
            self.assertEqual(evidence["observation_state"], "MEASURED")
            self.assertEqual(
                evidence["epistemic_status"], "NOT_DETERMINABLE_FROM_RECORD"
            )
        unresolved = dimensions[2]["strict_evidence"][0]
        self.assertEqual(unresolved["observation_state"], "MEASURED")
        self.assertEqual(
            unresolved["epistemic_status"], "NOT_DETERMINABLE_FROM_RECORD"
        )

    def test_unique_terminal_step_cannot_become_measurement_identity(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        derivation = _source_document(
            REPOSITORY_ROOT, manifest, "DERIV-SYNTH-RESULT-A-001"
        )
        upstream = {
            ref
            for step in derivation["steps"]
            for ref in step["upstream_step_refs"]
        }
        terminals = [
            step
            for step in derivation["steps"]
            if step["step_id"] not in upstream
        ]
        self.assertEqual(len(terminals), 1)
        self.assertEqual(terminals[0]["output_epistemic_status"], "OBSERVED")
        self.assertEqual(
            direct["strict_evidence"][0]["epistemic_status"],
            "NOT_DETERMINABLE_FROM_RECORD",
        )

        direct["strict_evidence"][0]["epistemic_binding"] = {
            "binding_kind": "EXACT_NATIVE_TERMINAL_STEP",
            "native_derivation_chain_ref": "DERIV-SYNTH-RESULT-A-001",
            "derivation_source_ref": "DERIV-SYNTH-RESULT-A-001",
            "step_ref": terminals[0]["step_id"],
        }
        direct["strict_evidence"][0]["epistemic_status"] = "OBSERVED"
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

    def test_strict_measurement_cannot_bind_other_member_history(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        evidence = direct["strict_evidence"][0]
        evidence["native_measurement"]["source_ref"] = "EXP-SYNTH-B@1"
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(ComparisonValidationError, "another member"):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        evidence = direct["strict_evidence"][0]
        evidence["derivation_chain_refs"] = ["DERIV-SYNTH-RESULT-B-001"]
        evidence["source_refs"] = ["EXP-SYNTH-A@1", "DERIV-SYNTH-RESULT-B-001"]
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(ComparisonValidationError, "native derivation"):
            self.validate(manifest, records)

    def test_unavailable_strict_evidence_requires_native_absence(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[2][1])
        missing = dimension["strict_evidence"][1]
        missing["native_measurement"]["measurement_id"] = "MEAS-SYNTH-EXACT-MATCHES"
        missing["measurement_name"] = "synthetic exact matches"
        missing["reason"] = "Count exact matches under the frozen synthetic protocol."
        _replace_dimension(manifest, records, 2, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_missing_evidence_is_neither_zero_nor_failure(self) -> None:
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        missing = dimensions[2]["strict_evidence"][1]
        self.assertEqual(missing["state"], "ABSENT")
        self.assertNotIn("value", missing)
        self.assertEqual(dimensions[2]["failures"], [])

    def test_failure_must_resolve_native_identity_and_fields(self) -> None:
        mutations = (
            ("native_failure", {"source_ref": "EXP-SYNTH-FAILURE-B@1", "failure_id": "FAIL-ABSENT"}),
            ("classification", "FAILED_HTTP"),
            ("description", "Invented description."),
            ("execution_stage", "HTTP"),
        )
        for field, value in mutations:
            with self.subTest(field=field):
                manifest, records = _load_fixture()
                dimension = copy.deepcopy(list(records.values())[3][1])
                dimension["failures"][0][field] = value
                _replace_dimension(manifest, records, 3, dimension)
                with self.assertRaises(ComparisonValidationError):
                    self.validate(manifest, records)

        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[3][1])
        dimension["failures"][0]["native_failure"]["source_ref"] = "EXP-SYNTH-A@1"
        _replace_dimension(manifest, records, 3, dimension)
        with self.assertRaisesRegex(ComparisonValidationError, "another member"):
            self.validate(manifest, records)

    def test_stage_never_establishes_causal_attribution(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[3][1])
        failure = dimension["failures"][0]
        self.assertEqual(failure["execution_stage"], "TRANSPORT")
        self.assertEqual(failure["causal_attribution"], "NOT_DETERMINABLE_FROM_RECORD")
        failure["causal_attribution"] = "CANDIDATE"
        failure["attribution_evidence_refs"] = ["DERIV-SYNTH-FAILURE-B-001"]
        _replace_dimension(manifest, records, 3, dimension)
        with self.assertRaisesRegex(ComparisonValidationError, "causal-attestation"):
            self.validate(manifest, records)

    def test_diagnostic_value_is_bound_to_exact_native_result(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[1][1])
        dimension["diagnostics"][0]["value"] = False
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaisesRegex(ComparisonValidationError, "diagnostic changes"):
            self.validate(manifest, records)

    def test_diagnostic_cannot_bind_other_member_history(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[1][1])
        dimension["diagnostics"][0]["native_measurement"]["source_ref"] = "EXP-SYNTH-B@1"
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaisesRegex(ComparisonValidationError, "another member"):
            self.validate(manifest, records)

    def test_one_exact_history_profile_and_capability_per_member(self) -> None:
        mutations = []
        direct = copy.deepcopy(_load_fixture()[1][MANIFEST_REF.replace("comparison-manifest.v1.json", "dimensions/direct.v1.json")][1])
        extra_history = copy.deepcopy(direct)
        extra_history["population_members"][0]["experiment_history_refs"].append("EXP-SYNTH-B@1")
        mutations.append(extra_history)
        swapped_profile = copy.deepcopy(direct)
        swapped_profile["population_members"][0]["execution_profile_ref"] = "EXP-SYNTH-B@1#execution-profile-v1"
        mutations.append(swapped_profile)
        swapped_capability = copy.deepcopy(direct)
        swapped_capability["population_members"][0]["capability_ref"] = "CAP-SYNTH-B"
        mutations.append(swapped_capability)
        for changed in mutations:
            manifest, records = _load_fixture()
            _replace_dimension(manifest, records, 0, changed)
            with self.assertRaises(ComparisonValidationError):
                self.validate(manifest, records)

    def test_wrong_dossier_affiliation_is_refused(self) -> None:
        manifest, records = _load_fixture()
        dossier_ref = "DOS-QWEN3-4B-GGUF-Q4-K-M-001@1"
        artifact_ref = "dossiers/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-dossier.v2.json"
        raw = (REPOSITORY_ROOT / artifact_ref).read_bytes()
        manifest["construction_sources"].append(
            {"source_kind": "DOSSIER", "record_ref": dossier_ref, "artifact_ref": artifact_ref, "sha256": sha256_bytes(raw)}
        )
        manifest["dossier_refs"] = [dossier_ref]
        direct = copy.deepcopy(list(records.values())[0][1])
        direct["population_members"][0]["dossier_ref"] = dossier_ref
        direct["source_refs"].append(dossier_ref)
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(ComparisonValidationError, "another capability"):
            self.validate(manifest, records)

        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            dossier = json.loads((REPOSITORY_ROOT / artifact_ref).read_text("utf-8"))
            dossier["dossier_id"] = "DOS-SYNTH-A-WRONG-HISTORY"
            dossier["capability_ref"] = "CAP-SYNTH-A"
            copied_ref = "tests/fixtures/phase7-comparison/valid/sources/dossier-a-wrong-history.json"
            raw = artifact_json_bytes(dossier)
            (repository_root / copied_ref).write_bytes(raw)
            wrong_ref = "DOS-SYNTH-A-WRONG-HISTORY@1"
            manifest["construction_sources"].append(
                {"source_kind": "DOSSIER", "record_ref": wrong_ref, "artifact_ref": copied_ref, "sha256": sha256_bytes(raw)}
            )
            manifest["dossier_refs"] = [wrong_ref]
            direct = copy.deepcopy(list(records.values())[0][1])
            direct["population_members"][0]["dossier_ref"] = wrong_ref
            direct["source_refs"].append(wrong_ref)
            _replace_dimension(manifest, records, 0, direct)
            with self.assertRaisesRegex(ComparisonValidationError, "omits"):
                self.validate(manifest, records, repository_root)

    def test_typed_human_review_is_required_and_exactly_scoped(self) -> None:
        manifest, records = _load_fixture()
        contextual = copy.deepcopy(list(records.values())[1][1])
        requirement = contextual["comparability"]["requirements_checked"][1]
        requirement.pop("review_attestation_ref")
        _replace_dimension(manifest, records, 1, contextual)
        with self.assertRaisesRegex(ComparisonValidationError, "no permitted"):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        expected = next(item for item in direct["comparability"]["requirements_checked"] if item["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS")
        expected["review_attestation_ref"] = "REVIEW-SYNTH-DIRECT-INTERFACE-EST@1"
        expected["source_refs"] = ["EXP-SYNTH-A@1", "EXP-SYNTH-B@1", "REVIEW-SYNTH-DIRECT-INTERFACE-EST@1", "DERIV-SYNTH-INDEPENDENT-REVIEW-001"]
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(ComparisonValidationError, "wrong exact subject"):
            self.validate(manifest, records)

    def test_review_schema_refuses_candidate_or_authority_fields(self) -> None:
        path = REPOSITORY_ROOT / FIXTURE_ROOT_REF / "sources/review-direct-expected.json"
        review = json.loads(path.read_text("utf-8"))
        review["reviewer"]["reviewer_kind"] = "CANDIDATE_MODEL"
        with self.assertRaises(ValidationError):
            self.validators["review"].validate(review)
        review = json.loads(path.read_text("utf-8"))
        review["standing"] = "ESTABLISHED"
        with self.assertRaises(ValidationError):
            self.validators["review"].validate(review)

    def test_generative_review_chain_cannot_attest(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            chain = _source_document(
                repository_root, manifest, "DERIV-SYNTH-INDEPENDENT-REVIEW-001"
            )
            chain["steps"][2]["operation_kind"] = "GENERATIVE"
            _rewrite_source(
                repository_root,
                manifest,
                "DERIV-SYNTH-INDEPENDENT-REVIEW-001",
                chain,
            )
            with self.assertRaisesRegex(ComparisonValidationError, "status inheritance"):
                self.validate(manifest, records, repository_root)

    def test_every_derivation_source_obeys_status_inheritance(self) -> None:
        for mutation in ("broken_preservation", "deterministic_upgrade"):
            with self.subTest(mutation=mutation), _copied_fixture_repository() as repository_root:
                manifest, records = _load_fixture(repository_root)
                chain = _source_document(
                    repository_root, manifest, "DERIV-SYNTH-RESULT-A-001"
                )
                if mutation == "broken_preservation":
                    chain["steps"][1]["preserved_upstream_statuses"][0]["epistemic_status"] = "UNKNOWN"
                else:
                    chain["steps"][0]["output_epistemic_status"] = "UNKNOWN"
                    chain["steps"][1]["preserved_upstream_statuses"][0]["epistemic_status"] = "UNKNOWN"
                _rewrite_source(repository_root, manifest, "DERIV-SYNTH-RESULT-A-001", chain)
                with self.assertRaisesRegex(ComparisonValidationError, "status inheritance"):
                    self.validate(manifest, records, repository_root)

    def test_interpretive_not_applicable_requires_matching_typed_attestation(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        comparability = direct["comparability"]
        requirement = next(item for item in comparability["requirements_checked"] if item["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS")
        requirement.pop("review_attestation_ref")
        requirement.update(
            {
                "status": "NOT_APPLICABLE",
                "source_refs": ["EXP-SYNTH-A@1", "EXP-SYNTH-B@1", "REVIEW-SYNTH-DIRECT-EXPECTED-NA@1", "DERIV-SYNTH-INDEPENDENT-REVIEW-001"],
                "not_applicable_basis": {
                    "basis_kind": "INDEPENDENT_INTERPRETIVE_REVIEW",
                    "review_attestation_ref": "REVIEW-SYNTH-DIRECT-EXPECTED-NA@1",
                    "derivation_chain_refs": ["DERIV-SYNTH-INDEPENDENT-REVIEW-001"],
                    "inherited_epistemic_status": "INTERPRETIVE",
                },
            }
        )
        comparability["source_refs"].append("REVIEW-SYNTH-DIRECT-EXPECTED-NA@1")
        direct["source_refs"].append("REVIEW-SYNTH-DIRECT-EXPECTED-NA@1")
        _replace_dimension(manifest, records, 0, direct)
        self.validate(manifest, records)

        requirement["not_applicable_basis"]["review_attestation_ref"] = "REVIEW-SYNTH-DIRECT-EXPECTED-EST@1"
        requirement["source_refs"] = ["EXP-SYNTH-A@1", "EXP-SYNTH-B@1", "REVIEW-SYNTH-DIRECT-EXPECTED-EST@1", "DERIV-SYNTH-INDEPENDENT-REVIEW-001"]
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaisesRegex(ComparisonValidationError, "wrong exact subject or disposition"):
            self.validate(manifest, records)

    def test_deterministic_not_applicable_requires_exact_native_false(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            for ref in ("EXP-SYNTH-A@1", "EXP-SYNTH-B@1"):
                history = _source_document(repository_root, manifest, ref)
                history["parameters"]["requirement_applicability"] = {
                    "EXPECTED_OUTCOME_DEFINITIONS": False
                }
                _rewrite_source(repository_root, manifest, ref, history)
            direct = copy.deepcopy(list(records.values())[0][1])
            requirement = next(item for item in direct["comparability"]["requirements_checked"] if item["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS")
            requirement.pop("review_attestation_ref")
            requirement.update(
                {
                    "status": "NOT_APPLICABLE",
                    "source_refs": ["EXP-SYNTH-A@1", "EXP-SYNTH-B@1"],
                    "not_applicable_basis": {
                        "basis_kind": "DETERMINISTIC_EXACT_SOURCE_VALUE",
                        "deterministic_check": {
                            "method": "FIXED_NATIVE_REQUIREMENT_APPLICABILITY_FALSE",
                            "evidence_bindings": [
                                {"member_ref": "MEMBER-A", "source_ref": "EXP-SYNTH-A@1"},
                                {"member_ref": "MEMBER-B", "source_ref": "EXP-SYNTH-B@1"},
                            ],
                        },
                    },
                }
            )
            _replace_dimension(manifest, records, 0, direct)
            self.validate(manifest, records, repository_root)

            history = _source_document(repository_root, manifest, "EXP-SYNTH-B@1")
            history["parameters"]["requirement_applicability"]["EXPECTED_OUTCOME_DEFINITIONS"] = True
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-B@1", history)
            with self.assertRaisesRegex(ComparisonValidationError, "not exactly false"):
                self.validate(manifest, records, repository_root)

    def test_prose_only_not_applicable_cannot_authorize_direct(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        requirement = next(item for item in direct["comparability"]["requirements_checked"] if item["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS")
        requirement.pop("review_attestation_ref")
        requirement.update({"status": "NOT_APPLICABLE", "source_refs": []})
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

    def test_qwen_production_shape_and_same_chain_measurements_are_read_only(self) -> None:
        capability_ref = "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-manifest.v1.json"
        revision_root = "experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
        experiment_refs = [
            f"{revision_root}/revision-{revision}/experiment-record.v1.json"
            for revision in (1, 2)
        ]
        dossier_ref = "dossiers/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-dossier.v2.json"
        capability_bytes = (REPOSITORY_ROOT / capability_ref).read_bytes()
        experiment_bytes = [
            (REPOSITORY_ROOT / reference).read_bytes()
            for reference in experiment_refs
        ]
        experiments = [json.loads(raw) for raw in experiment_bytes]
        derivation_native_ref = (
            "derivations/"
            "DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json"
        )
        derivation_refs = [
            f"{revision_root}/revision-{revision}/{derivation_native_ref}"
            for revision in (1, 2)
        ]
        derivation_bytes = [
            (REPOSITORY_ROOT / reference).read_bytes()
            for reference in derivation_refs
        ]
        derivations = [json.loads(raw) for raw in derivation_bytes]

        self.assertNotEqual(
            experiments[0]["parameters"]["protocol_sha256"],
            experiments[1]["parameters"]["protocol_sha256"],
        )
        self.assertEqual(
            experiments[0]["parameters"]["corpus_aggregate_sha256"],
            experiments[1]["parameters"]["corpus_aggregate_sha256"],
        )
        self.assertEqual(experiments[0]["case_refs"], experiments[1]["case_refs"])
        self.assertEqual(
            project_native_comparison_requirement(
                "CORPUS_AND_CASE_REVISIONS", experiments[0]
            ),
            project_native_comparison_requirement(
                "CORPUS_AND_CASE_REVISIONS", experiments[1]
            ),
        )
        self.assertNotEqual(
            project_native_comparison_requirement(
                "EXECUTION_PROFILE_SEMANTICS", experiments[0]
            ),
            project_native_comparison_requirement(
                "EXECUTION_PROFILE_SEMANTICS", experiments[1]
            ),
        )
        self.assertEqual(
            project_native_comparison_requirement(
                "ATTEMPT_AND_REPEATABILITY_SCOPE", experiments[0]
            ),
            project_native_comparison_requirement(
                "ATTEMPT_AND_REPEATABILITY_SCOPE", experiments[1]
            ),
        )

        changed = copy.deepcopy(experiments[1])
        changed["results"]["measurements"][0]["value"] = -1
        changed["results"]["case_results"].reverse()
        changed["repeatability"]["identical_observations"] = False
        changed["repeatability"]["reproduction_instructions"] = "Changed prose."
        self.assertEqual(
            project_native_comparison_requirement("ATTEMPT_AND_REPEATABILITY_SCOPE", experiments[1]),
            project_native_comparison_requirement("ATTEMPT_AND_REPEATABILITY_SCOPE", changed),
        )
        corpus_projection = project_native_comparison_requirement("CORPUS_AND_CASE_REVISIONS", experiments[1])
        self.assertNotIn("protocol_sha256", corpus_projection)
        self.assertIn("corpus_aggregate_sha256", corpus_projection)

        measurement_ids = [
            (
                "MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1-"
                + suffix
            )
            for suffix in ("EXPECTATION_MATCH", "DURATION_NS")
        ]
        measurements = [
            next(
                item
                for item in experiments[1]["results"]["measurements"]
                if item["measurement_id"] == measurement_id
            )
            for measurement_id in measurement_ids
        ]
        self.assertTrue(
            all(item["observation_state"] == "MEASURED" for item in measurements)
        )
        self.assertEqual(
            {item["derivation_chain_ref"] for item in measurements},
            {derivation_native_ref},
        )

        upstream = {
            ref
            for step in derivations[1]["steps"]
            for ref in step["upstream_step_refs"]
        }
        terminal_steps = [
            step
            for step in derivations[1]["steps"]
            if step["step_id"] not in upstream
        ]
        self.assertEqual(len(terminal_steps), 1)
        terminal_step = terminal_steps[0]
        self.assertTrue(terminal_step["step_id"].endswith(":ASSESSMENT"))
        self.assertEqual(terminal_step["output_epistemic_status"], "PREDICTED")
        predicted_steps = {
            step["step_id"].rsplit(":", 1)[-1]: step["output_epistemic_status"]
            for step in derivations[1]["steps"]
            if step["step_id"].rsplit(":", 1)[-1]
            in {"GENERATION", "EXTRACTION", "ASSESSMENT"}
        }
        self.assertEqual(
            predicted_steps,
            {
                "GENERATION": "PREDICTED",
                "EXTRACTION": "PREDICTED",
                "ASSESSMENT": "PREDICTED",
            },
        )
        chain_id = derivations[1]["derivation_chain_id"]
        qwen_source_manifest = {
            "construction_sources": [
                {
                    "source_kind": "EXPERIMENT_HISTORY",
                    "record_ref": "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
                    "artifact_ref": experiment_refs[1],
                },
                {
                    "source_kind": "DERIVATION_CHAIN",
                    "record_ref": chain_id,
                    "artifact_ref": derivation_refs[1],
                },
            ]
        }
        governed_derivation_ref = resolve_native_derivation_source_ref(
            qwen_source_manifest,
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
            measurements[0]["derivation_chain_ref"],
        )
        self.assertEqual(governed_derivation_ref, chain_id)
        strict_schema = {
            "$ref": "#/$defs/strict_measurement",
            "$defs": self.validators["dimension"].schema["$defs"],
        }
        evidences = []
        for measurement in measurements:
            evidence = {
                "evidence_kind": "STRICT_MEASUREMENT",
                "evidence_id": f"READ-ONLY-QWEN-{measurement['measurement_id']}",
                "member_ref": "READ-ONLY-QWEN-MEMBER",
                "state": "AVAILABLE",
                "observation_state": measurement["observation_state"],
                "measurement_name": measurement["name"],
                "value": measurement["value"],
                "unit": measurement["unit"],
                "case_ref": measurement["case_ref"],
                "native_measurement": {
                    "source_ref": "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
                    "measurement_id": measurement["measurement_id"],
                },
                "source_refs": [
                    "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
                    governed_derivation_ref,
                ],
                "derivation_chain_refs": [governed_derivation_ref],
                "epistemic_binding": {
                    "binding_kind": "NATIVE_OUTPUT_NOT_DETERMINABLE",
                    "native_derivation_chain_ref": derivation_native_ref,
                    "derivation_source_ref": governed_derivation_ref,
                    "reason": (
                        "Experiment-record v1 identifies the chain but no exact "
                        "measurement step or output."
                    ),
                },
                "epistemic_status": "NOT_DETERMINABLE_FROM_RECORD",
            }
            Draft202012Validator(strict_schema).validate(evidence)
            validate_native_strict_measurement_evidence(
                history_ref="EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
                history_document=experiments[1],
                evidence=evidence,
                derivation_documents={chain_id: derivations[1]},
            )
            evidences.append(evidence)

        self.assertEqual(
            {item["epistemic_status"] for item in evidences},
            {"NOT_DETERMINABLE_FROM_RECORD"},
        )
        for evidence in evidences:
            for claimed_status in ("PREDICTED", "OBSERVED"):
                claimed = copy.deepcopy(evidence)
                claimed["epistemic_status"] = claimed_status
                with self.assertRaises(ValidationError):
                    Draft202012Validator(strict_schema).validate(claimed)
                with self.assertRaisesRegex(
                    ComparisonValidationError,
                    "chain-bound measurement claims a determined epistemic status",
                ):
                    validate_native_strict_measurement_evidence(
                        history_ref="EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
                        history_document=experiments[1],
                        evidence=claimed,
                        derivation_documents={chain_id: derivations[1]},
                    )

        self.assertTrue(experiments[1]["results"]["measurements"])
        self.assertNotIn("comparison_facts", experiments[1])
        self.assertEqual(resolve_comparison_source_identity(REPOSITORY_ROOT, "CAPABILITY", capability_ref), "CAP-QWEN3-4B-GGUF-Q4-K-M-001")
        self.assertEqual(resolve_comparison_source_identity(REPOSITORY_ROOT, "EXPERIMENT_HISTORY", experiment_refs[1]), "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2")
        self.assertEqual(resolve_comparison_source_identity(REPOSITORY_ROOT, "DERIVATION_CHAIN", derivation_refs[1]), chain_id)
        self.assertEqual(resolve_comparison_source_identity(REPOSITORY_ROOT, "DOSSIER", dossier_ref), "DOS-QWEN3-4B-GGUF-Q4-K-M-001@1")
        self.assertEqual((REPOSITORY_ROOT / capability_ref).read_bytes(), capability_bytes)
        for reference, raw in zip(experiment_refs, experiment_bytes, strict=True):
            self.assertEqual((REPOSITORY_ROOT / reference).read_bytes(), raw)
        for reference, raw in zip(derivation_refs, derivation_bytes, strict=True):
            self.assertEqual((REPOSITORY_ROOT / reference).read_bytes(), raw)

    def test_authority_score_rank_winner_and_automatic_context_are_refused(self) -> None:
        prohibited = {
            "aggregate_score": 1,
            "rank": 1,
            "winner": "CAP-SYNTH-A",
            "trust_weight": 0.5,
            "standing": "ESTABLISHED",
            "admitted_to_aurea": False,
            "integration_authorized": False,
            "goal_authority": False,
            "automatic_role_selection": True,
        }
        manifest, records = _load_fixture()
        for field, value in prohibited.items():
            with self.subTest(field=field):
                changed = copy.deepcopy(manifest)
                changed[field] = value
                with self.assertRaises(ValidationError):
                    self.validators["manifest"].validate(changed)
                dimension = copy.deepcopy(list(records.values())[0][1])
                dimension[field] = value
                with self.assertRaises(ValidationError):
                    self.validators["dimension"].validate(dimension)

    def test_optional_context_is_closed_and_never_synthesized(self) -> None:
        manifest, _ = _load_fixture()
        contextualized = copy.deepcopy(manifest)
        contextualized["proposed_context"] = {"role_ref": "ROLE-SYNTHETIC"}
        self.validators["manifest"].validate(contextualized)
        contextualized["proposed_context"]["automatic_selection"] = True
        with self.assertRaises(ValidationError):
            self.validators["manifest"].validate(contextualized)

    def test_diagnostic_cannot_occupy_strict_evidence_surface(self) -> None:
        _, records = _load_fixture()
        contextual = copy.deepcopy(list(records.values())[1][1])
        contextual["strict_evidence"] = [contextual["diagnostics"][0]]
        with self.assertRaises(ValidationError):
            self.validators["dimension"].validate(contextual)

    def test_manifest_dimension_composition_and_hash_controls_fire(self) -> None:
        manifest, records = _load_fixture()
        manifest["dimension_record_refs"].pop()
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        dimension["parent_comparison"]["comparison_id"] = "CMP-WRONG"
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        manifest["dimension_record_refs"][0]["sha256"] = "0" * 64
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_candidate_comparability_and_interpretive_laundering_are_refused(self) -> None:
        manifest, records = _load_fixture()
        contextual = copy.deepcopy(list(records.values())[1][1])
        contextual["comparability"]["authority"] = "CANDIDATE_MODEL"
        _replace_dimension(manifest, records, 1, contextual)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        contextual = copy.deepcopy(list(records.values())[1][1])
        contextual["comparability"]["inherited_epistemic_status"] = "SOURCE_DERIVED"
        _replace_dimension(manifest, records, 1, contextual)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

    def test_direct_requires_complete_established_accounting(self) -> None:
        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        direct["comparability"]["requirements_checked"].pop()
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        direct = copy.deepcopy(list(records.values())[0][1])
        requirement = direct["comparability"]["requirements_checked"][0]
        requirement["status"] = "NOT_DETERMINABLE_FROM_RECORD"
        requirement.pop("deterministic_check")
        _replace_dimension(manifest, records, 0, direct)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_mislabeled_json_and_revision_drift_are_refused(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            _rewrite_source(
                repository_root,
                manifest,
                "CAP-SYNTH-A",
                {"capability_id": "CAP-SYNTH-A"},
            )
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(manifest, records, repository_root)

        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            history = _source_document(repository_root, manifest, "EXP-SYNTH-A@1")
            history["revision"] = 2
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-A@1", history)
            with self.assertRaisesRegex(ComparisonValidationError, "native identity"):
                self.validate(manifest, records, repository_root)

    def test_self_asserted_review_wrapper_is_refused(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            _rewrite_source(
                repository_root,
                manifest,
                "REVIEW-SYNTH-CONTEXTUAL-INTERFACE-EST@1",
                {"review_id": "REVIEW-SYNTH-CONTEXTUAL-INTERFACE-EST", "revision": 1},
            )
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(manifest, records, repository_root)

    def test_native_identity_and_bytes_are_frozen(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            document = _source_document(repository_root, manifest, "CAP-SYNTH-A")
            document["capability_id"] = "CAP-RELABELLED"
            _rewrite_source(repository_root, manifest, "CAP-SYNTH-A", document)
            with self.assertRaisesRegex(ComparisonValidationError, "native identity"):
                self.validate(manifest, records, repository_root)


if __name__ == "__main__":
    unittest.main()
