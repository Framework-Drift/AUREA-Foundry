"""Production validation and fires-controls for the first Phase-6 dossier."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema.exceptions import ValidationError

from src.aurea_foundry import dossier as dossier_module
from src.aurea_foundry.dossier import (
    CAPABILITY_ID,
    DOSSIER_ID,
    EXPERIMENT_PATHS,
    EXPERIMENT_REFS,
    MANIFEST_PATH,
    DossierValidationError,
    artifact_json_bytes,
    build_dossier,
    build_source_manifest,
    generate_dossier,
    load_json,
    sha256_bytes,
    validate_dossier,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DOSSIER_PATH = (
    REPOSITORY_ROOT
    / "dossiers"
    / CAPABILITY_ID
    / "capability-dossier.v2.json"
)
SOURCE_MANIFEST_PATH = DOSSIER_PATH.with_name("source-manifest.v1.json")


class CapabilityDossierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dossier = load_json(DOSSIER_PATH)
        cls.source_manifest = load_json(SOURCE_MANIFEST_PATH)

    def validate(self, dossier=None, source_manifest=None) -> None:
        validate_dossier(
            REPOSITORY_ROOT,
            self.dossier if dossier is None else dossier,
            self.source_manifest if source_manifest is None else source_manifest,
        )

    def test_tracked_dossier_is_schema_valid_and_source_complete(self) -> None:
        self.validate()
        self.assertEqual(self.dossier["dossier_id"], DOSSIER_ID)
        self.assertEqual(self.dossier["capability_ref"], CAPABILITY_ID)
        self.assertEqual(self.dossier["manifest_ref"], MANIFEST_PATH)
        self.assertEqual(
            self.dossier["evidence"]["experiment_refs"], list(EXPERIMENT_REFS)
        )
        self.assertEqual(len(self.dossier["repeatability"]), 4)
        self.assertEqual(len(self.dossier["derivation_chain_refs"]), 108)
        self.assertEqual(len(self.source_manifest["source_files"]), 114)

    def test_generation_is_byte_deterministic_without_candidate_execution(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            first_dossier, first_manifest = generate_dossier(
                REPOSITORY_ROOT, Path(first)
            )
            second_dossier, second_manifest = generate_dossier(
                REPOSITORY_ROOT, Path(second)
            )
            self.assertEqual(first_dossier.read_bytes(), second_dossier.read_bytes())
            self.assertEqual(first_manifest.read_bytes(), second_manifest.read_bytes())
            self.assertEqual(first_dossier.read_bytes(), DOSSIER_PATH.read_bytes())
            self.assertEqual(
                first_manifest.read_bytes(), SOURCE_MANIFEST_PATH.read_bytes()
            )

        source = Path(dossier_module.__file__).read_text(encoding="utf-8")
        for forbidden in ("subprocess", "llama-server", "requests", "urllib"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    def test_generation_refuses_partial_or_changed_durable_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "capability-dossier.v2.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(DossierValidationError):
                generate_dossier(REPOSITORY_ROOT, output)

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            generate_dossier(REPOSITORY_ROOT, output)
            changed = load_json(output / "capability-dossier.v2.json")
            changed["limitations"][0] += " altered"
            (output / "capability-dossier.v2.json").write_bytes(
                artifact_json_bytes(changed)
            )
            with self.assertRaises(DossierValidationError):
                generate_dossier(REPOSITORY_ROOT, output)

    def test_tempzero_revision_one_is_procedure_failure_without_derivation(self) -> None:
        self.assertEqual(len(self.dossier["failures"]), 1)
        failure = self.dossier["failures"][0]
        self.assertEqual(
            failure["experiment_ref"],
            "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1",
        )
        self.assertEqual(
            failure["derivation_chain_refs"]["state"],
            "NOT_DETERMINABLE_FROM_RECORD",
        )
        self.assertTrue(failure["derivation_chain_refs"]["reason"])

    def test_repeatability_is_exactly_scoped_and_duplicate_scope_fires(self) -> None:
        states = {
            entry["experiment_ref"]: entry["assessment"]
            for entry in self.dossier["repeatability"]
        }
        self.assertEqual(set(states), set(EXPERIMENT_REFS))
        for experiment_ref in (
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1",
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
            "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@2",
        ):
            self.assertEqual(states[experiment_ref], "REPEATED_IDENTICALLY")
        self.assertEqual(
            states["EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1"]["state"],
            "NOT_DETERMINABLE_FROM_RECORD",
        )

        duplicate = copy.deepcopy(self.dossier)
        duplicate["repeatability"][1]["experiment_ref"] = (
            duplicate["repeatability"][0]["experiment_ref"]
        )
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=duplicate)

    def test_unrevisioned_and_weak_anchor_experiment_refs_fire(self) -> None:
        unrevisioned = copy.deepcopy(self.dossier)
        unrevisioned["evidence"]["experiment_refs"][0] = (
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
        )
        with self.assertRaises((ValidationError, DossierValidationError)):
            self.validate(dossier=unrevisioned)

        contaminated = copy.deepcopy(self.dossier)
        contaminated["evidence"]["experiment_refs"][0] = (
            "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001@1"
        )
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=contaminated)

    def test_source_hash_substitution_set_and_order_controls_fire(self) -> None:
        changed_hash = copy.deepcopy(self.source_manifest)
        changed_hash["source_files"][0]["sha256"] = "0" * 64
        with self.assertRaises(DossierValidationError):
            self.validate(source_manifest=changed_hash)

        substituted = copy.deepcopy(self.source_manifest)
        substituted["source_files"][0]["path"] = substituted["source_files"][1][
            "path"
        ]
        with self.assertRaises(DossierValidationError):
            self.validate(source_manifest=substituted)

        reordered = copy.deepcopy(self.source_manifest)
        reordered["source_files"][0], reordered["source_files"][1] = (
            reordered["source_files"][1],
            reordered["source_files"][0],
        )
        with self.assertRaises(DossierValidationError):
            self.validate(source_manifest=reordered)

        added = copy.deepcopy(self.source_manifest)
        added["source_files"].append(copy.deepcopy(added["source_files"][-1]))
        with self.assertRaises(DossierValidationError):
            self.validate(source_manifest=added)

    def test_failure_description_provenance_and_classification_controls_fire(self) -> None:
        changed_description = copy.deepcopy(self.dossier)
        changed_description["failures"][0]["description"] += " altered"
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=changed_description)

        changed_provenance = copy.deepcopy(self.dossier)
        changed_provenance["failures"][0]["derivation_chain_refs"]["reason"] += (
            " altered"
        )
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=changed_provenance)

        target = (
            REPOSITORY_ROOT
            / EXPERIMENT_PATHS[
                "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1"
            ]
        ).resolve()
        real_load_json = dossier_module.load_json

        def altered_source(path: Path):
            value = real_load_json(path)
            if path.resolve() == target:
                value["results"]["failures"][0]["classification"] = "FAILED_TIMEOUT"
            return value

        with patch.object(dossier_module, "load_json", side_effect=altered_source):
            with self.assertRaises(DossierValidationError):
                self.validate()

    def test_resource_values_units_missingness_and_references_are_source_exact(self) -> None:
        resources = self.dossier["resource_use"]
        self.assertEqual(len(resources), 443)
        self.assertNotIn(
            "deterministic expectation match",
            {entry["resource"] for entry in resources},
        )
        unavailable = [
            entry
            for entry in resources
            if entry["observation_state"] == "NOT_DETERMINABLE_FROM_RECORD"
        ]
        self.assertEqual(len(unavailable), 108)
        self.assertTrue(
            all(entry["value"]["state"] == "NOT_DETERMINABLE_FROM_RECORD" for entry in unavailable)
        )
        self.assertTrue(all(entry["value"] != 0 for entry in unavailable))

        changed_value = copy.deepcopy(self.dossier)
        changed_value["resource_use"][0]["value"] += 1
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=changed_value)

        changed_unit = copy.deepcopy(self.dossier)
        changed_unit["resource_use"][0]["unit"] = "fabricated-unit"
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=changed_unit)

        changed_reference = copy.deepcopy(self.dossier)
        changed_reference["resource_use"][0]["measurement_ref"] = "MEAS-MISSING"
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=changed_reference)

    def test_derivation_manifest_capability_and_standing_controls_fire(self) -> None:
        missing_derivation = copy.deepcopy(self.dossier)
        missing_derivation["derivation_chain_refs"][0] = "missing-derivation.json"
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=missing_derivation)

        wrong_manifest = copy.deepcopy(self.dossier)
        wrong_manifest["manifest_ref"] = (
            "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/"
            "capability-manifest.v1.json"
        )
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=wrong_manifest)

        wrong_capability = copy.deepcopy(self.dossier)
        wrong_capability["capability_ref"] = "CAP-QWEN3-0.6B-GGUF-Q8-0-001"
        with self.assertRaises(DossierValidationError):
            self.validate(dossier=wrong_capability)

        for standing_field in self.dossier["standing"]:
            changed_standing = copy.deepcopy(self.dossier)
            changed_standing["standing"][standing_field] = True
            with self.subTest(standing_field=standing_field):
                with self.assertRaises(ValidationError):
                    self.validate(dossier=changed_standing)

    def test_roles_bar_and_diagnostic_exclusion_preserve_boundary(self) -> None:
        self.assertEqual(
            self.dossier["candidate_roles"],
            ["candidate externally invoked local generative assertion source"],
        )
        self.assertEqual(
            self.dossier["bar_implications"], {"status": "NOT_ASSESSED", "items": []}
        )
        self.assertEqual(self.dossier["standing"], dossier_module.STANDING)
        expected_prohibitions = set(dossier_module.PROHIBITED_ROLES)
        self.assertEqual(set(self.dossier["prohibited_roles"]), expected_prohibitions)
        source_paths = [
            entry["path"] for entry in self.source_manifest["source_files"]
        ]
        self.assertFalse(any("calibration" in path for path in source_paths))
        self.assertFalse(any("diagnostic" in path for path in source_paths))

    def test_tracked_hashes_match_fresh_derived_artifacts(self) -> None:
        self.assertEqual(
            DOSSIER_PATH.read_bytes(), artifact_json_bytes(build_dossier(REPOSITORY_ROOT))
        )
        self.assertEqual(
            SOURCE_MANIFEST_PATH.read_bytes(),
            artifact_json_bytes(build_source_manifest(REPOSITORY_ROOT)),
        )
        self.assertEqual(
            sha256_bytes(DOSSIER_PATH.read_bytes()),
            sha256_bytes(artifact_json_bytes(self.dossier)),
        )


if __name__ == "__main__":
    unittest.main()
