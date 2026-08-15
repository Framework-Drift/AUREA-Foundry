"""Phase-7 comparison-representation v2 mechanics and fires-controls."""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from src.aurea_foundry.comparison import (
    ComparisonValidationError,
    _validate_source_freeze_v2,
    artifact_json_bytes,
    derivation_source_ref,
    load_and_validate_comparison_package,
    project_v2_native_measurement_definition,
    project_v2_native_measurement_definition_multiset,
    resolve_native_derivation_source_ref,
    sha256_bytes,
    validate_comparison_records,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
V2_MANIFEST_REF = (
    "tests/fixtures/phase7-comparison/v2/valid/comparison-manifest.v2.json"
)
V1_MANIFEST_REF = "tests/fixtures/phase7-comparison/valid/comparison-manifest.v1.json"
V2_FIXTURE_ROOT_REF = "tests/fixtures/phase7-comparison/v2/valid"
SHARED_CHAIN_ID = "DERIV-SYNTH-V2-SHARED-001"


def _load_package_records(
    manifest_ref: str,
    repository_root: Path = REPOSITORY_ROOT,
) -> tuple[dict[str, Any], dict[str, tuple[bytes, dict[str, Any]]]]:
    manifest = json.loads((repository_root / manifest_ref).read_text("utf-8"))
    records = {}
    for reference in manifest["dimension_record_refs"]:
        raw = (repository_root / reference["artifact_ref"]).read_bytes()
        records[reference["artifact_ref"]] = (raw, json.loads(raw))
    return manifest, records


@contextmanager
def _copied_comparison_repository():
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory)
        shutil.copytree(REPOSITORY_ROOT / "schemas", root / "schemas")
        destination = root / "tests/fixtures/phase7-comparison"
        destination.parent.mkdir(parents=True)
        shutil.copytree(
            REPOSITORY_ROOT / "tests/fixtures/phase7-comparison", destination
        )
        yield root


def _replace_dimension(
    manifest: dict[str, Any],
    records: dict[str, tuple[bytes, dict[str, Any]]],
    dimension: dict[str, Any],
) -> None:
    reference = manifest["dimension_record_refs"][0]
    raw = artifact_json_bytes(dimension)
    reference["sha256"] = sha256_bytes(raw)
    records[reference["artifact_ref"]] = (raw, dimension)


def _source(
    manifest: dict[str, Any], source_ref: str
) -> dict[str, Any]:
    return next(
        item
        for item in manifest["construction_sources"]
        if item["source_ref"] == source_ref
    )


def _rewrite_source(
    repository_root: Path,
    manifest: dict[str, Any],
    source_ref: str,
    document: dict[str, Any],
) -> None:
    source = _source(manifest, source_ref)
    raw = artifact_json_bytes(document)
    (repository_root / source["artifact_ref"]).write_bytes(raw)
    source["sha256"] = sha256_bytes(raw)


def _mutate_history(
    repository_root: Path,
    manifest: dict[str, Any],
    history_ref: str,
    mutation: Callable[[dict[str, Any]], None],
) -> None:
    source = _source(manifest, history_ref)
    history = json.loads(
        (repository_root / source["artifact_ref"]).read_text("utf-8")
    )
    mutation(history)
    _rewrite_source(repository_root, manifest, history_ref, history)


def _coverage_requirement(dimension: dict[str, Any]) -> dict[str, Any]:
    return next(
        item
        for item in dimension["comparability"]["requirements_checked"]
        if item["requirement_id"] == "MEASUREMENT_DEFINITION_AND_UNITS"
    )


def _replace_exact_string(value: Any, old: str, new: str) -> Any:
    if value == old:
        return new
    if isinstance(value, dict):
        return {
            key: _replace_exact_string(item, old, new)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_replace_exact_string(item, old, new) for item in value]
    return value


class Phase7ComparisonV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validators = {}
        for name in ("manifest", "dimension-record", "review"):
            schema_path = REPOSITORY_ROOT / "schemas" / f"comparison-{name}.v2.schema.json"
            schema = json.loads(schema_path.read_text("utf-8"))
            Draft202012Validator.check_schema(schema)
            cls.validators[name] = Draft202012Validator(schema)

    def validate(
        self,
        manifest: dict[str, Any],
        records: dict[str, tuple[bytes, dict[str, Any]]],
        repository_root: Path = REPOSITORY_ROOT,
        manifest_ref: str = V2_MANIFEST_REF,
    ) -> list[dict[str, Any]]:
        return validate_comparison_records(
            repository_root, manifest_ref, manifest, records
        )

    def test_v2_schemas_are_distinct_draft_2020_12_version_2(self) -> None:
        for name in ("manifest", "dimension-record", "review"):
            schema = self.validators[name].schema
            self.assertEqual(
                schema["$schema"], "https://json-schema.org/draft/2020-12/schema"
            )
            self.assertEqual(schema["properties"]["schema_version"]["const"], "2.0.0")
            self.assertTrue(schema["$id"].endswith(":2.0.0"))

    def test_valid_v2_package_keeps_same_id_same_bytes_as_two_occurrences(self) -> None:
        manifest, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, V2_MANIFEST_REF
        )
        occurrences = [
            item
            for item in manifest["construction_sources"]
            if item["record_ref"] == SHARED_CHAIN_ID
        ]
        self.assertEqual(len(occurrences), 2)
        self.assertEqual(len({item["source_ref"] for item in occurrences}), 2)
        self.assertEqual(len({item["sha256"] for item in occurrences}), 1)
        self.assertEqual(len(dimensions), 1)
        for history_ref, expected in zip(
            manifest["experiment_history_refs"], occurrences, strict=True
        ):
            self.assertEqual(
                resolve_native_derivation_source_ref(
                    manifest, history_ref, "derivations/shared.json"
                ),
                expected["source_ref"],
            )

    def test_v2_source_occurrence_uniqueness_and_identity_controls(self) -> None:
        mutations = {
            "duplicate source_ref": lambda m: m["construction_sources"][5].update(
                source_ref=m["construction_sources"][4]["source_ref"]
            ),
            "duplicate artifact": lambda m: m["construction_sources"][5].update(
                artifact_ref=m["construction_sources"][4]["artifact_ref"]
            ),
            "repeated non-derivation": lambda m: m["construction_sources"][1].update(
                record_ref=m["construction_sources"][0]["record_ref"]
            ),
            "mixed repeated identity": lambda m: m["construction_sources"][4].update(
                record_ref=m["construction_sources"][0]["record_ref"]
            ),
            "arbitrary derivation source_ref": lambda m: m["construction_sources"][4].update(
                source_ref="DERIVATION_SOURCE:arbitrary"
            ),
            "non-derivation source_ref mismatch": lambda m: m["construction_sources"][0].update(
                source_ref="CAP-ARBITRARY"
            ),
            "loaded derivation identity mismatch": lambda m: m["construction_sources"][4].update(
                record_ref="DERIV-WRONG"
            ),
            "wrong frozen hash": lambda m: m["construction_sources"][4].update(
                sha256="0" * 64
            ),
        }
        for label, mutation in mutations.items():
            with self.subTest(label=label):
                manifest, records = _load_package_records(V2_MANIFEST_REF)
                mutation(manifest)
                with self.assertRaises((ComparisonValidationError, ValidationError)):
                    self.validate(manifest, records)

    def test_v2_rejects_every_noncanonical_construction_path_class(self) -> None:
        references = (
            "./foo.json",
            "foo/../bar.json",
            "foo//bar.json",
            "../outside.json",
            "/absolute.json",
            "C:/absolute.json",
            "C:drive-relative.json",
            r"\\server\share\artifact.json",
            r"foo\bar.json",
        )
        for reference in references:
            with self.subTest(reference=reference):
                manifest, records = _load_package_records(V2_MANIFEST_REF)
                manifest["construction_sources"][4]["artifact_ref"] = reference
                with self.assertRaisesRegex(
                    ComparisonValidationError, "non-canonical"
                ):
                    self.validate(manifest, records)

    def test_history_relative_resolver_rejects_path_substitution_and_ambiguity(self) -> None:
        manifest, _ = _load_package_records(V2_MANIFEST_REF)
        history_ref = "EXP-SYNTH-A@1"
        expected = resolve_native_derivation_source_ref(
            manifest, history_ref, "derivations/shared.json"
        )
        occurrence = _source(manifest, expected)

        missing = copy.deepcopy(manifest)
        missing["construction_sources"].remove(
            _source(missing, expected)
        )
        with self.assertRaisesRegex(ComparisonValidationError, "exactly once"):
            resolve_native_derivation_source_ref(
                missing, history_ref, "derivations/shared.json"
            )

        ambiguous = copy.deepcopy(manifest)
        duplicate = copy.deepcopy(occurrence)
        duplicate["source_ref"] += ":DUPLICATE"
        ambiguous["construction_sources"].append(duplicate)
        with self.assertRaisesRegex(ComparisonValidationError, "exactly once"):
            resolve_native_derivation_source_ref(
                ambiguous, history_ref, "derivations/shared.json"
            )

        wrong_kind = copy.deepcopy(manifest)
        _source(wrong_kind, expected)["source_kind"] = "CAPABILITY"
        with self.assertRaisesRegex(ComparisonValidationError, "non-derivation"):
            resolve_native_derivation_source_ref(
                wrong_kind, history_ref, "derivations/shared.json"
            )

        # The other occurrence has the same native ID and bytes. Neither fact may
        # substitute for the missing exact revision-scoped path.
        substituted = copy.deepcopy(missing)
        self.assertTrue(
            any(
                item["record_ref"] == occurrence["record_ref"]
                and item["sha256"] == occurrence["sha256"]
                for item in substituted["construction_sources"]
            )
        )
        with self.assertRaisesRegex(ComparisonValidationError, "exactly once"):
            resolve_native_derivation_source_ref(
                substituted, history_ref, "derivations/shared.json"
            )

    def test_history_relative_resolver_normalizes_only_the_resolved_path(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            dimension = copy.deepcopy(next(iter(records.values()))[1])
            history_ref = "EXP-SYNTH-A@1"
            old_locator = "derivations/shared.json"
            native_locator = "../sibling/derivation.json"

            history_source = _source(manifest, history_ref)
            history = json.loads(
                (root / history_source["artifact_ref"]).read_text("utf-8")
            )
            history = _replace_exact_string(history, old_locator, native_locator)
            history_artifact_ref = "records/revision-1/history.json"
            history_raw = artifact_json_bytes(history)
            history_path = root / history_artifact_ref
            history_path.parent.mkdir(parents=True, exist_ok=True)
            history_path.write_bytes(history_raw)
            history_source.update(
                artifact_ref=history_artifact_ref,
                sha256=sha256_bytes(history_raw),
            )

            old_derivation_ref = derivation_source_ref(
                f"{V2_FIXTURE_ROOT_REF}/member-a/derivations/shared.json"
            )
            derivation_source = _source(manifest, old_derivation_ref)
            derivation_raw = (root / derivation_source["artifact_ref"]).read_bytes()
            derivation_artifact_ref = "records/sibling/derivation.json"
            resolved_source_ref = derivation_source_ref(derivation_artifact_ref)
            derivation_path = root / derivation_artifact_ref
            derivation_path.parent.mkdir(parents=True, exist_ok=True)
            derivation_path.write_bytes(derivation_raw)
            derivation_source.update(
                source_ref=resolved_source_ref,
                artifact_ref=derivation_artifact_ref,
            )

            dimension = _replace_exact_string(
                dimension, old_derivation_ref, resolved_source_ref
            )
            for evidence in dimension["strict_evidence"]:
                if evidence["member_ref"] == "MEMBER-A":
                    evidence["epistemic_binding"][
                        "native_derivation_chain_ref"
                    ] = native_locator
            _replace_dimension(manifest, records, dimension)

            [validated] = self.validate(manifest, records, root)
            stored_history = json.loads(history_path.read_text("utf-8"))
            self.assertEqual(
                stored_history["results"]["measurements"][0][
                    "derivation_chain_ref"
                ],
                native_locator,
            )
            self.assertIn(native_locator, stored_history["derivation_chain_refs"])
            self.assertEqual(
                next(
                    evidence
                    for evidence in validated["strict_evidence"]
                    if evidence["member_ref"] == "MEMBER-A"
                )["epistemic_binding"]["native_derivation_chain_ref"],
                native_locator,
            )
            self.assertEqual(
                resolve_native_derivation_source_ref(
                    manifest, history_ref, native_locator
                ),
                resolved_source_ref,
            )
            self.assertEqual(
                derivation_source["artifact_ref"],
                "records/sibling/derivation.json",
            )

            escaping_locator = "../../../outside.json"
            escaped_history = _replace_exact_string(
                stored_history, native_locator, escaping_locator
            )
            escaped_history_raw = artifact_json_bytes(escaped_history)
            history_path.write_bytes(escaped_history_raw)
            history_source["sha256"] = sha256_bytes(escaped_history_raw)
            escaped_dimension = _replace_exact_string(
                dimension, native_locator, escaping_locator
            )
            _replace_dimension(manifest, records, escaped_dimension)
            with self.assertRaisesRegex(
                ComparisonValidationError,
                "non-canonical resolved native derivation artifact reference",
            ):
                self.validate(manifest, records, root)

            for prohibited_locator in (
                "/absolute.json",
                "C:/absolute.json",
                "C:drive-relative.json",
                r"\\server\share\artifact.json",
                r"sibling\derivation.json",
            ):
                with self.subTest(prohibited_locator=prohibited_locator):
                    with self.assertRaisesRegex(
                        ComparisonValidationError,
                        "resolved native derivation artifact reference",
                    ):
                        resolve_native_derivation_source_ref(
                            manifest, history_ref, prohibited_locator
                        )

    def test_invalid_derivation_schema_status_and_bytes_fail_closed(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            ref = derivation_source_ref(
                f"{V2_FIXTURE_ROOT_REF}/member-a/derivations/shared.json"
            )
            source = _source(manifest, ref)
            document = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            document["steps"] = []
            _rewrite_source(root, manifest, ref, document)
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(manifest, records, root)

        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            ref = derivation_source_ref(f"{V2_FIXTURE_ROOT_REF}/review/derivation.json")
            source = _source(manifest, ref)
            document = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            document["steps"][-1]["preserved_upstream_statuses"][0][
                "epistemic_status"
            ] = "UNKNOWN"
            _rewrite_source(root, manifest, ref, document)
            with self.assertRaisesRegex(ComparisonValidationError, "status inheritance"):
                self.validate(manifest, records, root)

    def test_v2_source_freeze_reports_governed_defects_before_source_ref(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            ref = derivation_source_ref(
                f"{V2_FIXTURE_ROOT_REF}/member-a/derivations/shared.json"
            )
            source = _source(manifest, ref)
            document = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            document["steps"] = []
            _rewrite_source(root, manifest, ref, document)
            source["source_ref"] = "DERIVATION_SOURCE:arbitrary-schema"
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(manifest, records, root)

        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            ref = derivation_source_ref(f"{V2_FIXTURE_ROOT_REF}/review/derivation.json")
            source = _source(manifest, ref)
            document = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            document["steps"][-1]["preserved_upstream_statuses"][0][
                "epistemic_status"
            ] = "UNKNOWN"
            _rewrite_source(root, manifest, ref, document)
            source["source_ref"] = "DERIVATION_SOURCE:arbitrary-status"
            with self.assertRaisesRegex(ComparisonValidationError, "status inheritance"):
                self.validate(manifest, records, root)

        manifest, records = _load_package_records(V2_MANIFEST_REF)
        ref = derivation_source_ref(
            f"{V2_FIXTURE_ROOT_REF}/member-a/derivations/shared.json"
        )
        source = _source(manifest, ref)
        source.update(
            sha256="0" * 64,
            source_ref="DERIVATION_SOURCE:arbitrary-hash",
        )
        with self.assertRaisesRegex(ComparisonValidationError, "byte identity mismatch"):
            self.validate(manifest, records)

        manifest, records = _load_package_records(V2_MANIFEST_REF)
        source = _source(manifest, ref)
        source.update(
            record_ref="DERIV-WRONG",
            source_ref="DERIVATION_SOURCE:arbitrary-native-identity",
        )
        with self.assertRaisesRegex(ComparisonValidationError, "native identity mismatch"):
            self.validate(manifest, records)

        manifest, records = _load_package_records(V2_MANIFEST_REF)
        source = _source(manifest, ref)
        source["source_ref"] = "DERIVATION_SOURCE:arbitrary-occurrence"
        with self.assertRaisesRegex(
            ComparisonValidationError, "occurrence identity mismatch"
        ):
            self.validate(manifest, records)

    def test_v1_dispatch_and_valid_package_remain_accepted(self) -> None:
        manifest, dimensions = load_and_validate_comparison_package(
            REPOSITORY_ROOT, V1_MANIFEST_REF
        )
        self.assertEqual(manifest["schema_version"], "1.0.0")
        self.assertEqual(len(dimensions), 4)
        result = resolve_native_derivation_source_ref(
            manifest, "EXP-SYNTH-A@1", "DERIV-SYNTH-RESULT-A-001"
        )
        self.assertEqual(result, "DERIV-SYNTH-RESULT-A-001")

    def test_unknown_and_manifest_dimension_cross_versions_fail_closed(self) -> None:
        manifest, records = _load_package_records(V2_MANIFEST_REF)
        manifest["schema_version"] = "3.0.0"
        with self.assertRaisesRegex(ComparisonValidationError, "unsupported"):
            self.validate(manifest, records)

        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimension = copy.deepcopy(next(iter(records.values()))[1])
        dimension["schema_version"] = "1.0.0"
        _replace_dimension(manifest, records, dimension)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

        manifest, records = _load_package_records(V1_MANIFEST_REF)
        first_ref = manifest["dimension_record_refs"][0]["artifact_ref"]
        dimension = copy.deepcopy(records[first_ref][1])
        dimension["schema_version"] = "2.0.0"
        raw = artifact_json_bytes(dimension)
        manifest["dimension_record_refs"][0]["sha256"] = sha256_bytes(raw)
        records[first_ref] = (raw, dimension)
        with self.assertRaises(ValidationError):
            self.validate(
                manifest,
                records,
                manifest_ref=V1_MANIFEST_REF,
            )

    def test_comparison_review_cross_versions_fail_closed(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            review_ref = "REVIEW-SYNTH-V2-EXPECTED@1"
            source = _source(manifest, review_ref)
            review = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            review["schema_version"] = "1.0.0"
            _rewrite_source(root, manifest, review_ref, review)
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(manifest, records, root)

        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V1_MANIFEST_REF, root)
            source = next(
                item
                for item in manifest["construction_sources"]
                if item["source_kind"] == "COMPARISON_REVIEW"
            )
            review = json.loads((root / source["artifact_ref"]).read_text("utf-8"))
            review["schema_version"] = "2.0.0"
            raw = artifact_json_bytes(review)
            (root / source["artifact_ref"]).write_bytes(raw)
            source["sha256"] = sha256_bytes(raw)
            with self.assertRaisesRegex(ComparisonValidationError, "governed schema"):
                self.validate(
                    manifest,
                    records,
                    root,
                    V1_MANIFEST_REF,
                )

    def test_v2_deterministic_binding_schemas_are_method_specific(self) -> None:
        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimension = copy.deepcopy(next(iter(records.values()))[1])
        requirement = _coverage_requirement(dimension)
        requirement["deterministic_check"]["evidence_bindings"][0][
            "measurement_id"
        ] = "MEAS-SYNTH-DEFINITION-ONE"
        _replace_dimension(manifest, records, dimension)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimension = copy.deepcopy(next(iter(records.values()))[1])
        _coverage_requirement(dimension)["deterministic_check"]["method"] = (
            "NATIVE_MEASUREMENT_DEFINITION_EQUALITY"
        )
        _replace_dimension(manifest, records, dimension)
        with self.assertRaises(ValidationError):
            self.validate(manifest, records)

        schema = self.validators["dimension-record"].schema
        serialized = json.dumps(
            schema["$defs"]["deterministic_requirement_check"], sort_keys=True
        )
        for forbidden in (
            "measurement_id",
            "json_pointer",
            "case_selector",
            "projection_selector",
            "derivation_selector",
        ):
            self.assertNotIn(forbidden, serialized)

    def test_complete_coverage_preserves_multiplicity_and_excludes_results(self) -> None:
        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimensions = self.validate(manifest, records)
        evidence = dimensions[0]["strict_evidence"]
        self.assertEqual(Counter(item["member_ref"] for item in evidence), {
            "MEMBER-A": 2,
            "MEMBER-B": 2,
        })
        self.assertNotEqual(evidence[0]["value"], evidence[2]["value"])
        self.assertNotEqual(evidence[1]["value"], evidence[3]["value"])

        histories = []
        for history_ref in manifest["experiment_history_refs"]:
            source = _source(manifest, history_ref)
            histories.append(
                json.loads((REPOSITORY_ROOT / source["artifact_ref"]).read_text("utf-8"))
            )
        projected = [
            project_v2_native_measurement_definition_multiset(
                history["results"]["measurements"]
            )
            for history in histories
        ]
        self.assertEqual(projected[0], projected[1])
        for entry in projected[0]:
            self.assertNotIn(b'"value"', entry)
            self.assertNotIn(b'"observation_state"', entry)

    def test_coverage_rejects_asymmetric_extra_missing_and_duplicate_items(self) -> None:
        for mutation in ("extra", "missing", "duplicate"):
            with self.subTest(mutation=mutation):
                manifest, records = _load_package_records(V2_MANIFEST_REF)
                dimension = copy.deepcopy(next(iter(records.values()))[1])
                if mutation in {"extra", "duplicate"}:
                    item = copy.deepcopy(dimension["strict_evidence"][0])
                    item["evidence_id"] = f"STRICT-A-{mutation.upper()}"
                    dimension["strict_evidence"].append(item)
                else:
                    dimension["strict_evidence"].pop(0)
                _replace_dimension(manifest, records, dimension)
                with self.assertRaisesRegex(
                    ComparisonValidationError, "projections differ"
                ):
                    self.validate(manifest, records)

    def test_coverage_rejects_changed_definition_fields_and_case_swaps(self) -> None:
        for mutation in ("name", "unit", "method", "case_swap"):
            with self.subTest(mutation=mutation), _copied_comparison_repository() as root:
                manifest, records = _load_package_records(V2_MANIFEST_REF, root)
                dimension = copy.deepcopy(next(iter(records.values()))[1])

                def change(history: dict[str, Any]) -> None:
                    measurements = history["results"]["measurements"]
                    if mutation == "name":
                        measurements[1]["name"] = "changed definition name"
                    elif mutation == "unit":
                        measurements[1]["unit"] = "changed-unit"
                    elif mutation == "method":
                        measurements[1]["method"] = "Changed deterministic method."
                    else:
                        measurements[0]["case_ref"], measurements[1]["case_ref"] = (
                            measurements[1]["case_ref"],
                            measurements[0]["case_ref"],
                        )

                _mutate_history(root, manifest, "EXP-SYNTH-A@1", change)
                a_evidence = [
                    item
                    for item in dimension["strict_evidence"]
                    if item["member_ref"] == "MEMBER-A"
                ]
                if mutation == "name":
                    a_evidence[1]["measurement_name"] = "changed definition name"
                elif mutation == "unit":
                    a_evidence[1]["unit"] = "changed-unit"
                elif mutation == "case_swap":
                    a_evidence[0]["case_ref"], a_evidence[1]["case_ref"] = (
                        a_evidence[1]["case_ref"],
                        a_evidence[0]["case_ref"],
                    )
                _replace_dimension(manifest, records, dimension)
                with self.assertRaisesRegex(
                    ComparisonValidationError, "projections differ"
                ):
                    self.validate(manifest, records, root)

    def test_coverage_nonvacuity_rejects_all_empty_and_one_member_empty(self) -> None:
        for mutation in ("all", "one-member"):
            with self.subTest(mutation=mutation):
                manifest, records = _load_package_records(V2_MANIFEST_REF)
                dimension = copy.deepcopy(next(iter(records.values()))[1])
                dimension["strict_evidence"] = (
                    []
                    if mutation == "all"
                    else [
                        item
                        for item in dimension["strict_evidence"]
                        if item["member_ref"] == "MEMBER-B"
                    ]
                )
                _replace_dimension(manifest, records, dimension)
                with self.assertRaisesRegex(ComparisonValidationError, "vacuous"):
                    self.validate(manifest, records)

    def test_invalid_strict_evidence_cannot_enter_coverage(self) -> None:
        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimension = copy.deepcopy(next(iter(records.values()))[1])
        dimension["strict_evidence"][0]["value"] = "invented"
        _replace_dimension(manifest, records, dimension)
        with self.assertRaisesRegex(ComparisonValidationError, "changes native"):
            self.validate(manifest, records)

    def test_native_case_ref_omission_projects_as_null(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            dimension = copy.deepcopy(next(iter(records.values()))[1])
            for member, history_ref, value in (
                ("A", "EXP-SYNTH-A@1", 11),
                ("B", "EXP-SYNTH-B@1", 29),
            ):
                measurement = {
                    "measurement_id": "MEAS-SYNTH-NO-CASE",
                    "name": "synthetic no-case definition",
                    "observation_state": "MEASURED",
                    "value": value,
                    "unit": "count",
                    "method": "Measure one history-level synthetic fact.",
                    "derivation_chain_ref": "derivations/shared.json",
                }
                _mutate_history(
                    root,
                    manifest,
                    history_ref,
                    lambda history, measurement=measurement: history["results"][
                        "measurements"
                    ].append(measurement),
                )
                template = copy.deepcopy(
                    next(
                        item
                        for item in dimension["strict_evidence"]
                        if item["member_ref"] == f"MEMBER-{member}"
                    )
                )
                template.update(
                    evidence_id=f"STRICT-{member}-NO-CASE",
                    measurement_name="synthetic no-case definition",
                    value=value,
                    unit="count",
                )
                template.pop("case_ref", None)
                template["native_measurement"]["measurement_id"] = (
                    "MEAS-SYNTH-NO-CASE"
                )
                dimension["strict_evidence"].append(template)
            _replace_dimension(manifest, records, dimension)
            self.validate(manifest, records, root)
            projection = project_v2_native_measurement_definition(
                {
                    "name": "n",
                    "unit": "u",
                    "method": "m",
                }
            )
            self.assertIsNone(projection["case_ref"])

    def test_paired_removal_leaves_coverage_equal_but_population_unestablished(self) -> None:
        manifest, records = _load_package_records(V2_MANIFEST_REF)
        dimension = copy.deepcopy(next(iter(records.values()))[1])
        dimension["strict_evidence"] = [
            item
            for item in dimension["strict_evidence"]
            if not item["evidence_id"].endswith("-TWO")
        ]
        _replace_dimension(manifest, records, dimension)
        [validated] = self.validate(manifest, records)
        population = next(
            item
            for item in validated["comparability"]["requirements_checked"]
            if item["requirement_id"] == "POPULATION_AND_DENOMINATOR"
        )
        self.assertEqual(population["status"], "NOT_DETERMINABLE_FROM_RECORD")
        self.assertNotIn("deterministic_check", population)

    def test_diagnostics_and_failures_use_occurrence_refs_not_native_locators(self) -> None:
        with _copied_comparison_repository() as root:
            manifest, records = _load_package_records(V2_MANIFEST_REF, root)
            dimension = copy.deepcopy(next(iter(records.values()))[1])

            diagnostic_artifact = (
                f"{V2_FIXTURE_ROOT_REF}/member-a/derivations/diagnostic.json"
            )
            diagnostic_ref = derivation_source_ref(diagnostic_artifact)
            diagnostic_chain = {
                "schema_version": "1.0.0",
                "derivation_chain_id": "DERIV-SYNTH-V2-DIAGNOSTIC",
                "steps": [
                    {
                        "step_id": "algorithm",
                        "sequence": 0,
                        "operation_kind": "SOURCE",
                        "method": "Bind the exact diagnostic algorithm.",
                        "input_refs": [],
                        "output_ref": "algorithm:ALG-SYNTH-V2@1.0.0",
                        "output_epistemic_status": "SOURCE_DERIVED",
                        "upstream_step_refs": [],
                        "preserved_upstream_statuses": [],
                    },
                    {
                        "step_id": "measurement",
                        "sequence": 1,
                        "operation_kind": "SOURCE",
                        "method": "Bind the exact native diagnostic measurement.",
                        "input_refs": ["EXP-SYNTH-A@1"],
                        "output_ref": "measurement:EXP-SYNTH-A@1#MEAS-SYNTH-V2-DIAGNOSTIC",
                        "output_epistemic_status": "OBSERVED",
                        "upstream_step_refs": [],
                        "preserved_upstream_statuses": [],
                    },
                    {
                        "step_id": "result",
                        "sequence": 2,
                        "operation_kind": "DETERMINISTIC",
                        "method": "Apply the frozen diagnostic algorithm.",
                        "input_refs": [
                            "algorithm:ALG-SYNTH-V2@1.0.0",
                            "measurement:EXP-SYNTH-A@1#MEAS-SYNTH-V2-DIAGNOSTIC",
                        ],
                        "output_ref": "diagnostic:DIAGNOSTIC-V2-A",
                        "output_epistemic_status": "SOURCE_DERIVED",
                        "upstream_step_refs": ["algorithm", "measurement"],
                        "preserved_upstream_statuses": [
                            {
                                "step_ref": "algorithm",
                                "epistemic_status": "SOURCE_DERIVED",
                                "preservation": "PRESERVED",
                            },
                            {
                                "step_ref": "measurement",
                                "epistemic_status": "OBSERVED",
                                "preservation": "PRESERVED",
                            },
                        ],
                    },
                ],
            }
            failure_artifact = (
                f"{V2_FIXTURE_ROOT_REF}/member-b/derivations/failure.json"
            )
            failure_ref = derivation_source_ref(failure_artifact)
            failure_chain = {
                "schema_version": "1.0.0",
                "derivation_chain_id": "DERIV-SYNTH-V2-FAILURE",
                "steps": [
                    {
                        "step_id": "failure",
                        "sequence": 0,
                        "operation_kind": "SOURCE",
                        "method": "Bind the exact native transport failure.",
                        "input_refs": ["EXP-SYNTH-B@1"],
                        "output_ref": "failure:EXP-SYNTH-B@1#FAIL-SYNTH-V2-B",
                        "output_epistemic_status": "OBSERVED",
                        "upstream_step_refs": [],
                        "preserved_upstream_statuses": [],
                    }
                ],
            }
            for artifact_ref, source_ref, record_ref, document in (
                (
                    diagnostic_artifact,
                    diagnostic_ref,
                    "DERIV-SYNTH-V2-DIAGNOSTIC",
                    diagnostic_chain,
                ),
                (
                    failure_artifact,
                    failure_ref,
                    "DERIV-SYNTH-V2-FAILURE",
                    failure_chain,
                ),
            ):
                raw = artifact_json_bytes(document)
                path = root / artifact_ref
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
                manifest["construction_sources"].append(
                    {
                        "source_kind": "DERIVATION_CHAIN",
                        "source_ref": source_ref,
                        "record_ref": record_ref,
                        "artifact_ref": artifact_ref,
                        "sha256": sha256_bytes(raw),
                    }
                )
                dimension["source_refs"].append(source_ref)

            provenance = next(
                item
                for item in dimension["comparability"]["requirements_checked"]
                if item["requirement_id"] == "RECONSTRUCTABLE_PROVENANCE"
            )
            provenance["source_refs"].extend([diagnostic_ref, failure_ref])
            provenance["deterministic_check"]["evidence_bindings"][0][
                "derivation_chain_refs"
            ].append(diagnostic_ref)
            provenance["deterministic_check"]["evidence_bindings"][1][
                "derivation_chain_refs"
            ].append(failure_ref)
            dimension["comparability"]["source_refs"].extend(
                [diagnostic_ref, failure_ref]
            )

            def add_diagnostic(history: dict[str, Any]) -> None:
                history["results"]["measurements"].append(
                    {
                        "measurement_id": "MEAS-SYNTH-V2-DIAGNOSTIC",
                        "name": "synthetic v2 diagnostic",
                        "observation_state": "MEASURED",
                        "value": True,
                        "unit": "boolean",
                        "method": "Apply the frozen diagnostic algorithm.",
                        "case_ref": "CASE-SYNTH-001@1",
                        "derivation_chain_ref": "derivations/diagnostic.json",
                    }
                )
                history["derivation_chain_refs"].append(
                    "derivations/diagnostic.json"
                )

            def add_failure(history: dict[str, Any]) -> None:
                history["results"]["failures"].append(
                    {
                        "failure_id": "FAIL-SYNTH-V2-B",
                        "classification": "FAILED_TRANSPORT",
                        "description": "Synthetic transport failure with unresolved cause.",
                        "case_ref": "CASE-SYNTH-001@1",
                        "derivation_chain_refs": ["derivations/failure.json"],
                    }
                )
                history["derivation_chain_refs"].append("derivations/failure.json")

            _mutate_history(root, manifest, "EXP-SYNTH-A@1", add_diagnostic)
            _mutate_history(root, manifest, "EXP-SYNTH-B@1", add_failure)
            dimension["diagnostics"] = [
                {
                    "evidence_kind": "DERIVED_DIAGNOSTIC",
                    "diagnostic_id": "DIAGNOSTIC-V2-A",
                    "member_ref": "MEMBER-A",
                    "state": "AVAILABLE",
                    "diagnostic_name": "synthetic v2 diagnostic",
                    "value": True,
                    "unit": "boolean",
                    "native_measurement": {
                        "source_ref": "EXP-SYNTH-A@1",
                        "measurement_id": "MEAS-SYNTH-V2-DIAGNOSTIC",
                    },
                    "derivation_output_ref": "diagnostic:DIAGNOSTIC-V2-A",
                    "algorithm": {
                        "algorithm_id": "ALG-SYNTH-V2",
                        "version": "1.0.0",
                        "source_ref": diagnostic_ref,
                    },
                    "source_refs": ["EXP-SYNTH-A@1", diagnostic_ref],
                    "derivation_chain_refs": [diagnostic_ref],
                    "inherited_epistemic_status": "SOURCE_DERIVED",
                    "limitations": ["Synthetic diagnostic only."],
                }
            ]
            dimension["failures"] = [
                {
                    "failure_id": "FAIL-SYNTH-V2-B",
                    "member_ref": "MEMBER-B",
                    "native_failure": {
                        "source_ref": "EXP-SYNTH-B@1",
                        "failure_id": "FAIL-SYNTH-V2-B",
                    },
                    "classification": "FAILED_TRANSPORT",
                    "execution_stage": "TRANSPORT",
                    "causal_attribution": "NOT_DETERMINABLE_FROM_RECORD",
                    "description": "Synthetic transport failure with unresolved cause.",
                    "source_refs": ["EXP-SYNTH-B@1", failure_ref],
                    "attribution_evidence_refs": [],
                }
            ]
            _replace_dimension(manifest, records, dimension)
            self.validate(manifest, records, root)

            v1_style = copy.deepcopy(dimension)
            v1_style["diagnostics"][0]["source_refs"][1] = (
                "derivations/diagnostic.json"
            )
            _replace_dimension(manifest, records, v1_style)
            with self.assertRaises(ComparisonValidationError):
                self.validate(manifest, records, root)

            v1_style = copy.deepcopy(dimension)
            v1_style["failures"][0]["source_refs"][1] = (
                "derivations/failure.json"
            )
            _replace_dimension(manifest, records, v1_style)
            with self.assertRaises(ComparisonValidationError):
                self.validate(manifest, records, root)

    def test_v2_review_preserves_human_boundary_and_no_authority_fields(self) -> None:
        review_path = (
            REPOSITORY_ROOT / V2_FIXTURE_ROOT_REF / "review/review.v2.json"
        )
        review = json.loads(review_path.read_text("utf-8"))
        self.validators["review"].validate(review)
        self.assertEqual(review["reviewer"]["reviewer_kind"], "HUMAN")
        self.assertEqual(review["reviewer"]["candidate_relationship"], "NONE")
        for field in ("score", "rank", "winner", "standing", "admission"):
            mutated = copy.deepcopy(review)
            mutated[field] = "UNAUTHORIZED"
            with self.assertRaises(ValidationError):
                self.validators["review"].validate(mutated)

    def test_read_only_qwen_production_shape_witness(self) -> None:
        base = (
            "experiments/qwen3-4b-pilot-v1/records/"
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
        )
        history_artifacts = [
            f"{base}/revision-1/experiment-record.v1.json",
            f"{base}/revision-2/experiment-record.v1.json",
        ]
        histories = [
            json.loads((REPOSITORY_ROOT / ref).read_text("utf-8"))
            for ref in history_artifacts
        ]
        selected = [
            [
                measurement
                for measurement in history["results"]["measurements"]
                if measurement["name"] == "deterministic expectation match"
            ]
            for history in histories
        ]
        self.assertEqual([len(items) for items in selected], [36, 36])

        history_refs = [
            f"{history['experiment_id']}@{history['revision']}"
            for history in histories
        ]
        construction_sources = []
        for history_ref, artifact_ref in zip(
            history_refs, history_artifacts, strict=True
        ):
            raw = (REPOSITORY_ROOT / artifact_ref).read_bytes()
            construction_sources.append(
                {
                    "source_kind": "EXPERIMENT_HISTORY",
                    "source_ref": history_ref,
                    "record_ref": history_ref,
                    "artifact_ref": artifact_ref,
                    "sha256": sha256_bytes(raw),
                }
            )
        for history_artifact, measurements in zip(
            history_artifacts, selected, strict=True
        ):
            history_directory = Path(history_artifact).parent
            for measurement in measurements:
                locator = measurement["derivation_chain_ref"]
                artifact_ref = (history_directory / Path(locator)).as_posix()
                raw = (REPOSITORY_ROOT / artifact_ref).read_bytes()
                chain = json.loads(raw)
                construction_sources.append(
                    {
                        "source_kind": "DERIVATION_CHAIN",
                        "source_ref": derivation_source_ref(artifact_ref),
                        "record_ref": chain["derivation_chain_id"],
                        "artifact_ref": artifact_ref,
                        "sha256": sha256_bytes(raw),
                    }
                )
        witness_manifest = {
            "schema_version": "2.0.0",
            "construction_sources": construction_sources,
            "capability_refs": [],
            "experiment_history_refs": history_refs,
            "dossier_refs": [],
            "execution_profile_refs": [
                f"{history_ref}#execution-profile-v1"
                for history_ref in history_refs
            ],
        }
        source_documents = _validate_source_freeze_v2(
            REPOSITORY_ROOT, witness_manifest
        )
        occurrence_refs = []
        for history_ref, history, measurements in zip(
            history_refs, histories, selected, strict=True
        ):
            for measurement in measurements:
                locator = measurement["derivation_chain_ref"]
                self.assertIn(locator, history["derivation_chain_refs"])
                occurrence_refs.append(
                    resolve_native_derivation_source_ref(
                        witness_manifest, history_ref, locator
                    )
                )
        self.assertEqual(len(occurrence_refs), 72)
        self.assertEqual(len(set(occurrence_refs)), 72)
        native_ids = [
            source_documents[source_ref]["derivation_chain_id"]
            for source_ref in occurrence_refs
        ]
        native_id_counts = Counter(native_ids)
        self.assertEqual(len(native_id_counts), 36)
        self.assertEqual(set(native_id_counts.values()), {2})

        sources_by_id: dict[str, list[dict[str, Any]]] = {}
        for source in construction_sources[2:]:
            sources_by_id.setdefault(source["record_ref"], []).append(source)
        for pair in sources_by_id.values():
            self.assertEqual(len(pair), 2)
            self.assertEqual(pair[0]["sha256"], pair[1]["sha256"])
            self.assertNotEqual(pair[0]["source_ref"], pair[1]["source_ref"])

        multisets = [
            project_v2_native_measurement_definition_multiset(measurements)
            for measurements in selected
        ]
        self.assertEqual([len(multiset) for multiset in multisets], [36, 36])
        self.assertEqual(multisets[0], multisets[1])
        for entry in multisets[0]:
            projection = json.loads(entry)
            self.assertEqual(
                set(projection), {"case_ref", "name", "unit", "method"}
            )
            self.assertNotIn("value", projection)


if __name__ == "__main__":
    unittest.main()
