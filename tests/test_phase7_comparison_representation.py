"""Option-C schema, composition, and fires-controls for Phase 7."""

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
    resolve_comparison_source_identity,
    sha256_bytes,
    validate_comparison_records,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_REF = "tests/fixtures/phase7-comparison/valid/comparison-manifest.v1.json"
FIXTURE_ROOT_REF = "tests/fixtures/phase7-comparison/valid"


def _load_fixture(
    repository_root: Path = REPOSITORY_ROOT,
) -> tuple[dict[str, Any], dict[str, tuple[bytes, dict[str, Any]]]]:
    manifest_path = repository_root / MANIFEST_REF
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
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
        repository_root: Path = REPOSITORY_ROOT,
    ) -> list[dict[str, Any]]:
        return validate_comparison_records(
            repository_root, MANIFEST_REF, manifest, records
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
            "DERIV-SYNTH-INDEPENDENT-REVIEW-001"
        )
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[1][1])
        dimension["comparability"].update(
            {
                "basis_kind": "DETERMINISTIC_REQUIREMENT_CHECK",
                "authority": "FOUNDRY_DETERMINISTIC_VALIDATOR",
                "inherited_epistemic_status": "SOURCE_DERIVED",
            }
        )
        _replace_dimension(manifest, records, 1, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_independent_interpretive_establishment_path_remains_valid(self) -> None:
        _, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, MANIFEST_REF
        )
        contextual = dimensions[1]
        reviewed = next(
            requirement
            for requirement in contextual["comparability"]["requirements_checked"]
            if requirement["requirement_id"] == "CANDIDATE_VISIBLE_INTERFACE"
        )
        self.assertEqual(reviewed["status"], "ESTABLISHED")
        self.assertNotIn("deterministic_check", reviewed)
        self.assertEqual(
            contextual["comparability"]["basis_kind"],
            "INDEPENDENT_INTERPRETIVE_REVIEW",
        )

    def test_direct_requirement_accounting_is_complete_and_explicit(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        requirements = dimension["comparability"]["requirements_checked"]
        schema_requirements = set(
            self.validators["comparison_dimension_record"].schema["$defs"][
                "requirement_check"
            ]["properties"]["requirement_id"]["enum"]
        )
        self.assertEqual(schema_requirements, COMPARABILITY_REQUIREMENTS)
        self.assertEqual(
            {requirement["requirement_id"] for requirement in requirements},
            COMPARABILITY_REQUIREMENTS,
        )

        requirements.pop(0)
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)

    def test_prose_only_not_applicable_cannot_authorize_direct(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        requirement = next(
            requirement
            for requirement in dimension["comparability"]["requirements_checked"]
            if requirement["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS"
        )
        requirement.update(
            {
                "status": "NOT_APPLICABLE",
                "reason": "Prose alone cannot establish non-applicability.",
                "source_refs": [],
            }
        )
        requirement.pop("deterministic_check")
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)

    def test_deterministic_not_applicable_uses_exact_native_false_evidence(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            history_refs = []
            profile_refs = []
            for suffix in ("A", "B"):
                original_ref = f"EXP-SYNTH-{suffix}@1"
                source = next(
                    item
                    for item in manifest["construction_sources"]
                    if item["record_ref"] == original_ref
                )
                document = json.loads(
                    (repository_root / source["artifact_ref"]).read_text(
                        encoding="utf-8"
                    )
                )
                document["experiment_id"] = f"EXP-SYNTH-NA-{suffix}"
                document["evaluation_question"] = (
                    "What is the latency of the synthetic fixture?"
                )
                document["parameters"]["requirement_applicability"] = {
                    "EXPECTED_OUTCOME_DEFINITIONS": False
                }
                record_ref = f"EXP-SYNTH-NA-{suffix}@1"
                artifact_ref = (
                    "tests/fixtures/phase7-comparison/valid/sources/"
                    f"history-na-{suffix.lower()}.json"
                )
                raw = artifact_json_bytes(document)
                (repository_root / artifact_ref).write_bytes(raw)
                manifest["construction_sources"].append(
                    {
                        "source_kind": "EXPERIMENT_HISTORY",
                        "record_ref": record_ref,
                        "artifact_ref": artifact_ref,
                        "sha256": sha256_bytes(raw),
                    }
                )
                history_refs.append(record_ref)
                profile_refs.append(f"{record_ref}#execution-profile-v1")
            manifest["experiment_history_refs"].extend(history_refs)
            manifest["execution_profile_refs"].extend(profile_refs)

            dimension = copy.deepcopy(list(records.values())[0][1])
            dimension["dimension_type"] = "LATENCY"
            dimension["dimension_question"] = (
                "Do the synthetic latency observations use the same native controls?"
            )
            for index, member in enumerate(dimension["population_members"]):
                old_history = member["experiment_history_refs"][0]
                old_profile = member["execution_profile_ref"]
                member["experiment_history_refs"] = [history_refs[index]]
                member["execution_profile_ref"] = profile_refs[index]
                dimension["source_refs"] = [
                    history_refs[index] if ref == old_history else ref
                    for ref in dimension["source_refs"]
                ]
                dimension["source_refs"] = [
                    profile_refs[index] if ref == old_profile else ref
                    for ref in dimension["source_refs"]
                ]
                for evidence in dimension["strict_evidence"]:
                    if evidence["member_ref"] == member["member_id"]:
                        evidence["source_refs"] = [history_refs[index]]
            comparability = dimension["comparability"]
            comparability["source_refs"] = history_refs
            for requirement in comparability["requirements_checked"]:
                requirement["source_refs"] = history_refs
                check = requirement.get("deterministic_check")
                if check is not None:
                    for index, binding in enumerate(check["evidence_bindings"]):
                        binding["source_ref"] = history_refs[index]
            non_applicable = next(
                requirement
                for requirement in comparability["requirements_checked"]
                if requirement["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS"
            )
            non_applicable.update(
                {
                    "status": "NOT_APPLICABLE",
                    "reason": (
                        "The frozen latency protocol explicitly records that expected "
                        "outcome definitions do not apply."
                    ),
                    "not_applicable_basis": {
                        "basis_kind": "DETERMINISTIC_EXACT_SOURCE_VALUE",
                        "deterministic_check": {
                            "method": "EXACT_BOUND_NATIVE_BOOLEAN_FALSE",
                            "evidence_bindings": [
                                {
                                    "member_ref": "MEMBER-A",
                                    "source_ref": history_refs[0],
                                    "json_pointers": [
                                        "/parameters/requirement_applicability/EXPECTED_OUTCOME_DEFINITIONS"
                                    ],
                                },
                                {
                                    "member_ref": "MEMBER-B",
                                    "source_ref": history_refs[1],
                                    "json_pointers": [
                                        "/parameters/requirement_applicability/EXPECTED_OUTCOME_DEFINITIONS"
                                    ],
                                },
                            ],
                        },
                    },
                }
            )
            non_applicable.pop("deterministic_check")
            _replace_dimension(manifest, records, 0, dimension)
            self.validate(manifest, records, repository_root)

            non_applicable["not_applicable_basis"]["deterministic_check"][
                "evidence_bindings"
            ][0]["json_pointers"] = ["/parameters/expected_outcome_contract_ref"]
            _replace_dimension(manifest, records, 0, dimension)
            with self.assertRaisesRegex(
                ComparisonValidationError, "fixed native experiment applicability field"
            ):
                self.validate(manifest, records, repository_root)

    def test_interpretive_not_applicable_requires_review_lineage(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        review_ref = "DERIV-SYNTH-INDEPENDENT-REVIEW-001"
        comparability = dimension["comparability"]
        comparability.update(
            {
                "basis_kind": "INDEPENDENT_INTERPRETIVE_REVIEW",
                "authority": "INDEPENDENT_REVIEWER",
                "source_refs": [
                    "EXP-SYNTH-A@1",
                    "EXP-SYNTH-B@1",
                    review_ref,
                ],
                "derivation_chain_refs": [review_ref],
                "inherited_epistemic_status": "INTERPRETIVE",
            }
        )
        dimension["source_refs"].append(review_ref)
        requirement = next(
            requirement
            for requirement in comparability["requirements_checked"]
            if requirement["requirement_id"] == "EXPECTED_OUTCOME_DEFINITIONS"
        )
        requirement.update(
            {
                "status": "NOT_APPLICABLE",
                "reason": "Independent review found this requirement inapplicable.",
                "source_refs": [
                    "EXP-SYNTH-A@1",
                    "EXP-SYNTH-B@1",
                    review_ref,
                ],
                "not_applicable_basis": {
                    "basis_kind": "INDEPENDENT_INTERPRETIVE_REVIEW",
                    "derivation_chain_refs": [review_ref],
                    "inherited_epistemic_status": "INTERPRETIVE",
                },
            }
        )
        requirement.pop("deterministic_check")
        _replace_dimension(manifest, records, 0, dimension)
        self.validate(manifest, records)

        del requirement["not_applicable_basis"]["derivation_chain_refs"]
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)

    def test_unknown_applicability_cannot_authorize_direct(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        requirement = dimension["comparability"]["requirements_checked"][0]
        requirement["status"] = "NOT_DETERMINABLE_FROM_RECORD"
        requirement["reason"] = "Applicability is unknown in the bound record."
        requirement.pop("deterministic_check")
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises(ComparisonValidationError):
            self.validate(manifest, records)

    def test_accepted_native_qwen_identities_resolve_without_mutation(self) -> None:
        capability_ref = (
            "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/"
            "capability-manifest.v1.json"
        )
        experiment_ref = (
            "experiments/qwen3-4b-pilot-v1/records/"
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/"
            "experiment-record.v1.json"
        )
        dossier_ref = (
            "dossiers/CAP-QWEN3-4B-GGUF-Q4-K-M-001/"
            "capability-dossier.v2.json"
        )
        capability_bytes = (REPOSITORY_ROOT / capability_ref).read_bytes()
        experiment_bytes = (REPOSITORY_ROOT / experiment_ref).read_bytes()
        self.assertEqual(
            resolve_comparison_source_identity(
                REPOSITORY_ROOT, "CAPABILITY", capability_ref
            ),
            "CAP-QWEN3-4B-GGUF-Q4-K-M-001",
        )
        self.assertEqual(
            resolve_comparison_source_identity(
                REPOSITORY_ROOT, "EXPERIMENT_HISTORY", experiment_ref
            ),
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
        )
        self.assertEqual(
            resolve_comparison_source_identity(
                REPOSITORY_ROOT, "DOSSIER", dossier_ref
            ),
            "DOS-QWEN3-4B-GGUF-Q4-K-M-001@1",
        )
        self.assertEqual(
            resolve_comparison_source_identity(
                REPOSITORY_ROOT,
                "DERIVATION_CHAIN",
                "tests/fixtures/phase7-comparison/valid/sources/"
                "diagnostic-derivation.json",
            ),
            "DERIV-SYNTH-DIAGNOSTIC-001",
        )
        self.assertEqual(
            (REPOSITORY_ROOT / capability_ref).read_bytes(), capability_bytes
        )
        self.assertEqual(
            (REPOSITORY_ROOT / experiment_ref).read_bytes(), experiment_bytes
        )
        self.assertNotIn("comparison_facts", json.loads(experiment_bytes))

    def test_mislabeled_random_json_cannot_pass_as_capability(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            _rewrite_source(
                repository_root,
                manifest,
                "CAP-SYNTH-A",
                {"capability_id": "CAP-SYNTH-A", "record_ref": "CAP-SYNTH-A"},
            )
            with self.assertRaisesRegex(
                ComparisonValidationError, "governed schema"
            ):
                self.validate(manifest, records, repository_root)

    def test_native_identity_change_with_rehash_is_refused(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            source = next(
                item
                for item in manifest["construction_sources"]
                if item["record_ref"] == "CAP-SYNTH-A"
            )
            document = json.loads(
                (repository_root / source["artifact_ref"]).read_text(encoding="utf-8")
            )
            document["capability_id"] = "CAP-SYNTH-RELABELLED"
            _rewrite_source(repository_root, manifest, "CAP-SYNTH-A", document)
            with self.assertRaisesRegex(
                ComparisonValidationError, "native identity mismatch"
            ):
                self.validate(manifest, records, repository_root)

    def test_experiment_revision_change_with_old_canonical_ref_is_refused(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            source = next(
                item
                for item in manifest["construction_sources"]
                if item["record_ref"] == "EXP-SYNTH-A@1"
            )
            document = json.loads(
                (repository_root / source["artifact_ref"]).read_text(encoding="utf-8")
            )
            document["revision"] = 2
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-A@1", document)
            with self.assertRaisesRegex(
                ComparisonValidationError, "native identity mismatch"
            ):
                self.validate(manifest, records, repository_root)

    def test_native_subtree_drift_refuses_direct_comparison(self) -> None:
        mutations = (
            ("case_refs", lambda document: document["case_refs"].pop()),
            (
                "measurement unit",
                lambda document: document["parameters"]["measurement_contract"].update(
                    {"unit": "ratio"}
                ),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(label=label), _copied_fixture_repository() as repository_root:
                manifest, records = _load_fixture(repository_root)
                source = next(
                    item
                    for item in manifest["construction_sources"]
                    if item["record_ref"] == "EXP-SYNTH-B@1"
                )
                document = json.loads(
                    (repository_root / source["artifact_ref"]).read_text(
                        encoding="utf-8"
                    )
                )
                mutate(document)
                _rewrite_source(repository_root, manifest, "EXP-SYNTH-B@1", document)
                with self.assertRaisesRegex(
                    ComparisonValidationError, "native evidence values differ"
                ):
                    self.validate(manifest, records, repository_root)

    def test_deterministic_claim_requires_resolving_native_field(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            source = next(
                item
                for item in manifest["construction_sources"]
                if item["record_ref"] == "EXP-SYNTH-B@1"
            )
            document = json.loads(
                (repository_root / source["artifact_ref"]).read_text(encoding="utf-8")
            )
            del document["parameters"]["assessment_contract_ref"]
            _rewrite_source(repository_root, manifest, "EXP-SYNTH-B@1", document)
            with self.assertRaisesRegex(
                ComparisonValidationError, "pointer does not resolve"
            ):
                self.validate(manifest, records, repository_root)

    def test_unrelated_equal_native_field_cannot_establish_requirement(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        requirement = next(
            requirement
            for requirement in dimension["comparability"]["requirements_checked"]
            if requirement["requirement_id"] == "SCORING_AND_ASSESSMENT"
        )
        for binding in requirement["deterministic_check"]["evidence_bindings"]:
            binding["json_pointers"] = ["/schema_version"]
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaisesRegex(
            ComparisonValidationError, "fixed native fields"
        ):
            self.validate(manifest, records)

    def test_fixture_histories_need_no_comparison_only_fact_wrapper(self) -> None:
        manifest, _ = _load_fixture()
        for record_ref in ("EXP-SYNTH-A@1", "EXP-SYNTH-B@1"):
            source = next(
                item
                for item in manifest["construction_sources"]
                if item["record_ref"] == record_ref
            )
            document = json.loads(
                (REPOSITORY_ROOT / source["artifact_ref"]).read_text(encoding="utf-8")
            )
            self.assertNotIn("comparison_facts", document)

    def test_self_asserted_wrapper_without_native_lineage_is_refused(self) -> None:
        with _copied_fixture_repository() as repository_root:
            manifest, records = _load_fixture(repository_root)
            _rewrite_source(
                repository_root,
                manifest,
                "DERIV-SYNTH-INDEPENDENT-REVIEW-001",
                {
                    "record_ref": "DERIV-SYNTH-INDEPENDENT-REVIEW-001",
                    "disposition": "self-asserted equivalence",
                },
            )
            with self.assertRaisesRegex(
                ComparisonValidationError, "governed schema"
            ):
                self.validate(manifest, records, repository_root)

    def test_direct_classification_requires_all_checks_established(self) -> None:
        manifest, records = _load_fixture()
        dimension = copy.deepcopy(list(records.values())[0][1])
        dimension["comparability"]["requirements_checked"][0]["status"] = (
            "NOT_ESTABLISHED"
        )
        _replace_dimension(manifest, records, 0, dimension)
        with self.assertRaises((ValidationError, ComparisonValidationError)):
            self.validate(manifest, records)


if __name__ == "__main__":
    unittest.main()
