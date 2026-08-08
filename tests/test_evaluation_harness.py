"""Forcing tests for the external Foundry evaluation harness."""

from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

from src.aurea_foundry.harness import (
    Assessment,
    ArtifactIntegrityError,
    CANDIDATE_REQUEST_FIELDS,
    DeepJsonExpectationAssessor,
    DerivationSemanticError,
    SchemaCatalog,
    assert_derivation_status_inheritance,
    build_candidate_request,
    execute_case,
    load_json,
    observation_signature,
    validate_local_manifest,
)
from src.aurea_foundry.synthetic import (
    SyntheticCapabilityAdapter,
    run_synthetic_proof,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORPUS_CASE_ROOT = (
    REPOSITORY_ROOT
    / "corpora"
    / "candidate-capability-evaluation-v1.0.0"
    / "cases"
)
PROOF_ROOT = REPOSITORY_ROOT / "experiments" / "synthetic-harness-proof-v1"


class _PersistenceWitnessAssessor:
    def __init__(self, output_directory: Path) -> None:
        self.output_directory = output_directory
        self.observed_raw_output: str | None = None

    def assess(self, case: dict[str, Any], observation) -> Assessment:
        persisted_path = self.output_directory / observation.artifact_ref
        if not persisted_path.is_file():
            raise AssertionError("raw observation was not persisted before assessment")
        persisted = load_json(persisted_path)
        if persisted["raw_output"] != observation.raw_output:
            raise AssertionError("persisted raw output changed before assessment")
        self.observed_raw_output = observation.raw_output
        return DeepJsonExpectationAssessor().assess(case, observation)


class EvaluationHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = SchemaCatalog(REPOSITORY_ROOT)
        cls.temporary_directory = tempfile.TemporaryDirectory()
        cls.output_directory = Path(cls.temporary_directory.name)
        cls.proof = run_synthetic_proof(
            REPOSITORY_ROOT,
            cls.output_directory,
            runtime_arguments=[
                "src/run_synthetic_harness.py",
                "--output-dir",
                "<temporary-test-directory>",
            ],
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary_directory.cleanup()

    def test_generated_manifest_derivations_and_experiment_validate(self) -> None:
        self.catalog.validate("capability_manifest", self.proof.manifest)
        validate_local_manifest(
            self.proof.manifest, REPOSITORY_ROOT, self.catalog
        )
        self.catalog.validate("experiment_record", self.proof.experiment)
        self.assertEqual("COMPLETED", self.proof.experiment["status"])
        self.assertEqual(6, len(self.proof.derivations))
        for chain in self.proof.derivations:
            self.catalog.validate("derivation_chain", chain)
            assert_derivation_status_inheritance(chain)

    def test_promoted_proof_records_validate_and_retain_measured_history(self) -> None:
        record_root = PROOF_ROOT / "records"
        experiment = load_json(record_root / "experiment-record.v1.json")
        self.catalog.validate("experiment_record", experiment)
        self.assertEqual("COMPLETED", experiment["status"])
        self.assertEqual(2, experiment["repeatability"]["attempt_count"])
        self.assertTrue(experiment["repeatability"]["identical_observations"])
        self.assertEqual(6, len(experiment["results"]["case_results"]))
        self.assertEqual(2, len(experiment["results"]["failures"]))
        self.assertEqual(2, len(experiment["results"]["abstentions"]))

        derivation_paths = sorted((record_root / "derivations").glob("*.json"))
        self.assertEqual(6, len(derivation_paths))
        self.assertEqual(
            set(experiment["derivation_chain_refs"]),
            {path.stem for path in derivation_paths},
        )
        for path in derivation_paths:
            chain = load_json(path)
            self.catalog.validate("derivation_chain", chain)
            assert_derivation_status_inheritance(chain)

    def test_candidate_request_excludes_evaluator_only_material(self) -> None:
        case = load_json(CORPUS_CASE_ROOT / "CEC-FOUNDATION-016.json")
        changed_expectation = copy.deepcopy(case)
        changed_expectation["expectations"][0]["expected_value"]["value"] = 999
        changed_expectation["fabrication_traps"] = [
            {
                "trap_id": "NOT-CANDIDATE-VISIBLE",
                "field_or_claim": "hidden",
                "acceptable_states": ["UNKNOWN"],
                "failure_condition": "hidden evaluator material",
            }
        ]
        changed_expectation["notes"] = "changed evaluator-only note"

        original_request = build_candidate_request(
            case, {"fixture_mode": "DERIVATION"}
        )
        changed_request = build_candidate_request(
            changed_expectation, {"fixture_mode": "DERIVATION"}
        )
        self.assertEqual(original_request.as_mapping(), changed_request.as_mapping())
        self.assertEqual(
            CANDIDATE_REQUEST_FIELDS, set(original_request.as_mapping())
        )
        forbidden = {
            "expectations",
            "fabrication_traps",
            "expected_value",
            "expected_state",
            "notes",
            "standing",
        }
        self.assertFalse(forbidden & set(original_request.as_mapping()))

        adapter = SyntheticCapabilityAdapter()
        self.assertEqual(
            adapter.invoke(original_request), adapter.invoke(changed_request)
        )

    def test_raw_output_is_exact_and_persisted_before_assessment(self) -> None:
        case = load_json(CORPUS_CASE_ROOT / "CEC-FOUNDATION-016.json")
        with tempfile.TemporaryDirectory() as directory:
            output_directory = Path(directory)
            witness = _PersistenceWitnessAssessor(output_directory)
            execution = execute_case(
                case=case,
                adapter=SyntheticCapabilityAdapter(),
                assessor=witness,
                execution_metadata={"fixture_mode": "DERIVATION"},
                attempt=7,
                output_directory=output_directory,
                catalog=self.catalog,
            )
            raw_output = execution.observation.raw_output
            self.assertIsNotNone(raw_output)
            self.assertTrue(raw_output.startswith("  {"))
            self.assertTrue(raw_output.endswith("\n"))
            self.assertEqual(raw_output, witness.observed_raw_output)
            self.assertEqual(
                raw_output,
                load_json(
                    output_directory / execution.observation.artifact_ref
                )["raw_output"],
            )
            self.assertEqual(
                case["expectations"][0]["expected_value"], json.loads(raw_output)
            )

    def test_derivation_path_preserves_source_derived_standing(self) -> None:
        chain = next(
            chain
            for chain in self.proof.derivations
            if chain["derivation_chain_id"] == "DERIV-CEC-FOUNDATION-016-A1"
        )
        statuses = [step["output_epistemic_status"] for step in chain["steps"]]
        self.assertEqual(
            ["SOURCE_DERIVED", "SOURCE_DERIVED", "SOURCE_DERIVED"], statuses
        )
        assert_derivation_status_inheritance(chain)

        invented_upgrade = copy.deepcopy(chain)
        invented_upgrade["steps"][1]["output_epistemic_status"] = "OBSERVED"
        with self.assertRaises(DerivationSemanticError):
            assert_derivation_status_inheritance(invented_upgrade)

    def test_output_abstention_and_failure_are_distinct_observations(self) -> None:
        observation_states = Counter(
            observation.state for observation in self.proof.observations
        )
        self.assertEqual(
            {"OUTPUT": 2, "ABSTAINED": 2, "FAILED": 2},
            dict(observation_states),
        )
        case_result_states = Counter(
            result["observation_state"]
            for result in self.proof.experiment["results"]["case_results"]
        )
        self.assertEqual(
            {"MEASURED": 2, "ABSTAINED": 2, "FAILED": 2},
            dict(case_result_states),
        )
        self.assertEqual(2, len(self.proof.experiment["results"]["abstentions"]))
        self.assertEqual(2, len(self.proof.experiment["results"]["failures"]))
        failed = [
            observation
            for observation in self.proof.observations
            if observation.state == "FAILED"
        ]
        self.assertTrue(all(item.raw_output is None for item in failed))
        self.assertTrue(
            all(item.failure_classification == "AdapterExecutionError" for item in failed)
        )

    def test_repeatability_is_measured_across_two_real_attempts(self) -> None:
        repeatability = self.proof.experiment["repeatability"]
        self.assertEqual(2, repeatability["attempt_count"])
        self.assertTrue(repeatability["identical_observations"])
        first = [
            observation_signature(observation)
            for observation in self.proof.observations
            if observation.attempt == 1
        ]
        second = [
            observation_signature(observation)
            for observation in self.proof.observations
            if observation.attempt == 2
        ]
        self.assertEqual(first, second)

        changed = replace(
            next(
                observation
                for observation in self.proof.observations
                if observation.state == "OUTPUT" and observation.attempt == 2
            ),
            raw_output="invented variation",
        )
        changed_second = [
            observation_signature(changed)
            if observation.observation_id == changed.observation_id
            else observation_signature(observation)
            for observation in self.proof.observations
            if observation.attempt == 2
        ]
        self.assertNotEqual(first, changed_second)

    def test_manifest_names_a_real_local_artifact_with_a_real_hash(self) -> None:
        artifact = self.proof.manifest["artifacts"][0]
        self.assertEqual("LOCAL_ORIGIN", artifact["source"]["kind"])
        self.assertEqual("ACQUIRED", artifact["acquisition"]["status"])
        self.assertEqual(64, len(artifact["hash"]["digest"]))
        validate_local_manifest(
            self.proof.manifest, REPOSITORY_ROOT, self.catalog
        )

        wrong_hash = copy.deepcopy(self.proof.manifest)
        wrong_hash["artifacts"][0]["hash"]["digest"] = "0" * 64
        self.catalog.validate("capability_manifest", wrong_hash)
        with self.assertRaises(ArtifactIntegrityError):
            validate_local_manifest(wrong_hash, REPOSITORY_ROOT, self.catalog)

    def test_measurements_are_observed_facts_not_authority_fields(self) -> None:
        measurements = self.proof.experiment["results"]["measurements"]
        durations = [
            measurement
            for measurement in measurements
            if measurement["name"] == "adapter invocation duration"
        ]
        self.assertEqual(6, len(durations))
        self.assertTrue(all(measurement["value"] > 0 for measurement in durations))
        forbidden = {
            "trust_weight",
            "arbitration_weight",
            "corroboration_weight",
            "admitted_to_aurea",
            "aggregate_score",
        }
        for measurement in measurements:
            self.assertFalse(forbidden & set(measurement))

    def test_generated_output_surface_is_ignored_but_durable_records_are_not(self) -> None:
        ignored_output = (
            "experiments/synthetic-harness-proof-v1/outputs/example/"
            "raw-observations/example.json"
        )
        ignored = subprocess.run(
            ["git", "check-ignore", "--quiet", ignored_output],
            cwd=REPOSITORY_ROOT,
            check=False,
        )
        self.assertEqual(0, ignored.returncode)

        durable_record = (
            "experiments/synthetic-harness-proof-v1/records/"
            "experiment-record.v1.json"
        )
        durable = subprocess.run(
            ["git", "check-ignore", "--quiet", durable_record],
            cwd=REPOSITORY_ROOT,
            check=False,
        )
        self.assertNotEqual(0, durable.returncode)


if __name__ == "__main__":
    unittest.main()
