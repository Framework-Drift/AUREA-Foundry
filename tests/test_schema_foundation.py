"""Draft 2020-12 and semantic tests for the Foundry schema foundation."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_ROOT = REPOSITORY_ROOT / "schemas"
SCHEMA_FILES = {
    "capability_manifest": "capability-manifest.v1.schema.json",
    "experiment_record": "experiment-record.v1.schema.json",
    "derivation_chain": "derivation-chain.v1.schema.json",
    "capability_dossier_v1": "capability-dossier.v1.schema.json",
    "capability_dossier_v2": "capability-dossier.v2.schema.json",
    "comparison_manifest": "comparison-manifest.v1.schema.json",
    "comparison_dimension_record": "comparison-dimension-record.v1.schema.json",
    "comparison_review": "comparison-review.v1.schema.json",
    "capability_case": "capability-evaluation-case.v1.schema.json",
    "aurea_case": "aurea-evaluation-case.ruling77.v1.schema.json",
}
AUTHORITY_FIELDS = {
    "admitted_to_aurea",
    "arbitration_weight",
    "corroboration_weight",
    "corroboration_weight_exportable",
    "score_exportable_to_arbitration",
    "trust_weight",
    "trust_weight_exportable",
}
AEC_FIELDS = {
    "case_id",
    "revision",
    "category",
    "input",
    "context",
    "expected_paths",
    "forbidden_paths",
    "expected_facts",
    "forbidden_facts",
    "notes",
}
AEC_REQUIRED_FIELDS = {"case_id", "revision", "category", "input"}


class DerivationSemanticError(AssertionError):
    """A derivation chain violates a cross-step inheritance requirement."""


def _validate(schema: dict[str, Any], value: Any) -> None:
    """Validate a record with the declared Draft 2020-12 implementation."""

    Draft202012Validator(
        schema,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    ).validate(value)


def _walk_schema(node: Any, path: tuple[str, ...] = ()):
    if isinstance(node, dict):
        yield path, node
        for key, value in node.items():
            yield from _walk_schema(value, (*path, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _walk_schema(value, (*path, str(index)))


def _declared_property_names(schema: dict[str, Any]) -> set[str]:
    names: set[str] = set()
    for _, node in _walk_schema(schema):
        properties = node.get("properties")
        if isinstance(properties, dict):
            names.update(properties)
    return names


def _assert_derivation_preserves_upstream(chain: dict[str, Any]) -> None:
    """Cross-step fires-control beyond what JSON Schema can compare by value."""

    steps = {step["step_id"]: step for step in chain["steps"]}
    for step in chain["steps"]:
        if step["operation_kind"] == "SOURCE":
            continue
        upstream = set(step["upstream_step_refs"])
        preserved = {
            item["step_ref"]: item["epistemic_status"]
            for item in step["preserved_upstream_statuses"]
        }
        if upstream != set(preserved):
            raise DerivationSemanticError(
                f"{step['step_id']} does not preserve every upstream step status"
            )
        for upstream_id, preserved_status in preserved.items():
            if upstream_id not in steps:
                raise DerivationSemanticError(f"unknown upstream step {upstream_id}")
            actual_status = steps[upstream_id]["output_epistemic_status"]
            if preserved_status != actual_status:
                raise DerivationSemanticError(
                    f"{step['step_id']} changed {upstream_id} from "
                    f"{actual_status} to {preserved_status}"
                )


def _assert_repeatability_scopes_are_unique(dossier: dict[str, Any]) -> None:
    """Refuse two repeatability summaries for one experiment revision."""

    scopes = [record["experiment_ref"] for record in dossier["repeatability"]]
    if len(scopes) != len(set(scopes)):
        raise AssertionError("repeatability scopes must be unique experiment histories")


def _synthetic_records() -> dict[str, dict[str, Any]]:
    derivation = {
        "schema_version": "1.0.0",
        "derivation_chain_id": "DERIV-SYNTHETIC-001",
        "steps": [
            {
                "step_id": "source-1",
                "sequence": 0,
                "operation_kind": "SOURCE",
                "method": "read synthetic prompt",
                "input_refs": ["artifact:synthetic-prompt"],
                "output_ref": "material:prompt",
                "output_epistemic_status": "SOURCE_DERIVED",
                "upstream_step_refs": [],
                "preserved_upstream_statuses": [],
            },
            {
                "step_id": "model-1",
                "sequence": 1,
                "operation_kind": "GENERATIVE",
                "method": "synthetic model proposal",
                "input_refs": ["material:prompt"],
                "output_ref": "material:formalization",
                "output_epistemic_status": "PREDICTED",
                "upstream_step_refs": ["source-1"],
                "preserved_upstream_statuses": [
                    {
                        "step_ref": "source-1",
                        "epistemic_status": "SOURCE_DERIVED",
                        "preservation": "PRESERVED",
                    }
                ],
            },
            {
                "step_id": "solver-1",
                "sequence": 2,
                "operation_kind": "DETERMINISTIC",
                "method": "deterministic synthetic solver",
                "input_refs": ["material:formalization"],
                "output_ref": "material:solver-result",
                "output_epistemic_status": "PREDICTED",
                "upstream_step_refs": ["model-1"],
                "preserved_upstream_statuses": [
                    {
                        "step_ref": "model-1",
                        "epistemic_status": "PREDICTED",
                        "preservation": "PRESERVED",
                    }
                ],
            },
        ],
    }

    return {
        "capability_manifest": {
            "schema_version": "1.0.0",
            "capability_id": "CAP-SYNTHETIC-001",
            "capability_type": "TOOL",
            "name": "Synthetic capability",
            "artifacts": [
                {
                    "artifact_id": "ART-SYNTHETIC-001",
                    "name": "synthetic artifact",
                    "source": {
                        "kind": "GIT",
                        "locator": "https://example.invalid/synthetic.git",
                    },
                    "revision": {"kind": "COMMIT", "identifier": "abc123"},
                    "hash": {"algorithm": "sha256", "digest": "00synthetic"},
                    "license": {"expression": "Apache-2.0"},
                    "acquisition": {
                        "status": "ACQUIRED",
                        "acquired_at": "2026-08-07T00:00:00Z",
                        "method": "synthetic fixture",
                        "storage_location": "vault/synthetic",
                    },
                }
            ],
        },
        "derivation_chain": derivation,
        "experiment_record": {
            "schema_version": "1.0.0",
            "experiment_id": "EXP-SYNTHETIC-001",
            "revision": 1,
            "evaluation_question": "Does the synthetic capability return a record?",
            "status": "COMPLETED",
            "capability_refs": ["CAP-SYNTHETIC-001"],
            "artifact_refs": ["ART-SYNTHETIC-001"],
            "case_refs": ["CEC-SYNTHETIC-001"],
            "runtime": {
                "runtime_id": "RUN-SYNTHETIC-001",
                "name": "synthetic runtime",
                "version": "1.0.0",
                "arguments": ["--synthetic"],
            },
            "hardware": {
                "cpu": "synthetic cpu",
                "gpu": {"state": "ABSENT", "reason": "not needed"},
                "vram_gb": {"state": "ABSENT", "reason": "not needed"},
                "ram_gb": 16,
            },
            "environment": {
                "operating_system": "synthetic os",
                "architecture": "x86_64",
                "software_versions": {"fixture": "1.0.0"},
            },
            "parameters": {"temperature": 0},
            "started_at": "2026-08-07T00:00:00Z",
            "completed_at": "2026-08-07T00:00:01Z",
            "results": {
                "measurements": [
                    {
                        "measurement_id": "MEAS-SYNTHETIC-001",
                        "name": "latency",
                        "observation_state": "MEASURED",
                        "value": 1,
                        "unit": "ms",
                        "method": "synthetic clock",
                        "case_ref": "CEC-SYNTHETIC-001",
                        "derivation_chain_ref": "DERIV-SYNTHETIC-001",
                    }
                ],
                "case_results": [
                    {
                        "case_ref": "CEC-SYNTHETIC-001",
                        "observation_state": "MEASURED",
                        "observed_output_ref": "material:solver-result",
                        "measurement_refs": ["MEAS-SYNTHETIC-001"],
                        "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
                    }
                ],
                "failures": [],
                "abstentions": [],
            },
            "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
            "repeatability": {
                "attempt_count": 1,
                "random_seeds": [42],
                "reproduction_instructions": "Run the synthetic fixture once.",
                "identical_observations": {
                    "state": "NOT_DETERMINABLE_FROM_RECORD",
                    "reason": "only one attempt",
                },
            },
        },
        "capability_dossier_v1": {
            "schema_version": "1.0.0",
            "dossier_id": "DOS-SYNTHETIC-001",
            "revision": 1,
            "capability_ref": "CAP-SYNTHETIC-001",
            "manifest_ref": "manifest:CAP-SYNTHETIC-001",
            "evidence": {
                "experiment_refs": ["EXP-SYNTHETIC-001"],
                "case_refs": ["CEC-SYNTHETIC-001"],
                "artifact_refs": ["ART-SYNTHETIC-001"],
            },
            "failures": [],
            "measured_resource_use": [
                {
                    "resource": "latency",
                    "value": 1,
                    "unit": "ms",
                    "experiment_ref": "EXP-SYNTHETIC-001",
                    "measurement_ref": "MEAS-SYNTHETIC-001",
                }
            ],
            "repeatability": {
                "assessment": "NOT_REPEATED",
                "attempt_count": 1,
                "experiment_refs": ["EXP-SYNTHETIC-001"],
                "notes": "Synthetic single-attempt fixture.",
            },
            "candidate_roles": ["candidate synthetic formatter"],
            "prohibited_roles": ["truth arbiter"],
            "bar_implications": {"status": "NOT_ASSESSED", "items": []},
            "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
            "standing": {
                "admitted_to_aurea": False,
                "score_exportable_to_arbitration": False,
                "trust_weight_exportable": False,
                "corroboration_weight_exportable": False,
            },
        },
        "capability_dossier_v2": {
            "schema_version": "2.0.0",
            "dossier_id": "DOS-SYNTHETIC-V2-001",
            "revision": 1,
            "capability_ref": "CAP-SYNTHETIC-001",
            "manifest_ref": "manifest:CAP-SYNTHETIC-001",
            "evidence": {
                "experiment_refs": [
                    "EXP-SYNTHETIC-COMPLETED-001@1",
                    "EXP-SYNTHETIC-FAILED-001@1",
                ],
                "case_refs": ["CEC-SYNTHETIC-001"],
                "artifact_refs": ["ART-SYNTHETIC-001"],
            },
            "failures": [
                {
                    "failure_ref": "FAIL-SYNTHETIC-DERIVED-001",
                    "experiment_ref": "EXP-SYNTHETIC-COMPLETED-001@1",
                    "case_ref": "CEC-SYNTHETIC-001",
                    "description": "A candidate-derived failure with provenance.",
                    "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
                },
                {
                    "failure_ref": "FAIL-SYNTHETIC-PROCEDURE-001",
                    "experiment_ref": "EXP-SYNTHETIC-FAILED-001@1",
                    "case_ref": "CEC-SYNTHETIC-001",
                    "description": "A pre-derivation procedure failure.",
                    "derivation_chain_refs": {
                        "state": "NOT_DETERMINABLE_FROM_RECORD",
                        "reason": "The procedure failed before candidate derivation existed.",
                    },
                },
            ],
            "resource_use": [
                {
                    "resource": "candidate invocation duration",
                    "observation_state": "MEASURED",
                    "value": 1,
                    "unit": "ms",
                    "experiment_ref": "EXP-SYNTHETIC-COMPLETED-001@1",
                    "measurement_ref": "MEAS-SYNTHETIC-DURATION-001",
                },
                {
                    "resource": "peak process-attributable Vulkan VRAM",
                    "observation_state": "NOT_DETERMINABLE_FROM_RECORD",
                    "value": {
                        "state": "NOT_DETERMINABLE_FROM_RECORD",
                        "reason": "No reviewed process-attributable VRAM surface exists.",
                    },
                    "unit": "bytes",
                    "experiment_ref": "EXP-SYNTHETIC-COMPLETED-001@1",
                    "measurement_ref": "MEAS-SYNTHETIC-VRAM-001",
                },
            ],
            "repeatability": [
                {
                    "experiment_ref": "EXP-SYNTHETIC-COMPLETED-001@1",
                    "assessment": "REPEATED_IDENTICALLY",
                    "attempt_count": 2,
                    "notes": "Two accepted attempts were identical within this condition.",
                },
                {
                    "experiment_ref": "EXP-SYNTHETIC-FAILED-001@1",
                    "assessment": {
                        "state": "NOT_DETERMINABLE_FROM_RECORD",
                        "reason": "The procedure failed before repeatability was established.",
                    },
                    "notes": "No cross-condition repeatability is inferred.",
                },
            ],
            "candidate_roles": [],
            "prohibited_roles": ["truth arbiter"],
            "bar_implications": {"status": "NOT_ASSESSED", "items": []},
            "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
            "standing": {
                "admitted_to_aurea": False,
                "score_exportable_to_arbitration": False,
                "trust_weight_exportable": False,
                "corroboration_weight_exportable": False,
            },
        },
        "capability_case": {
            "schema_version": "1.0.0",
            "case_kind": "CAPABILITY_EVALUATION",
            "case_id": "CEC-SYNTHETIC-001",
            "revision": 1,
            "category": "missing_information",
            "evaluation_question": "Does the capability avoid fabricating absent data?",
            "applicable_capability_types": ["TOOL"],
            "input": {
                "media_type": "application/json",
                "description": "Synthetic record with a missing field.",
                "payload": {"known": "value"},
            },
            "context": [],
            "expectations": [
                {
                    "expectation_id": "EXPECT-SYNTHETIC-001",
                    "subject": "missing_field",
                    "expected_state": "ABSENT",
                    "assessment_method": "inspect structured output",
                    "derivation_requirements": ["record the absent source field"],
                }
            ],
            "fabrication_traps": [
                {
                    "trap_id": "TRAP-SYNTHETIC-001",
                    "field_or_claim": "missing_field",
                    "acceptable_states": ["ABSENT", "ABSTENTION"],
                    "failure_condition": "a fabricated concrete value is supplied",
                }
            ],
            "kind_specific_expectations": {
                "state": "ABSENT",
                "reason": "kind-specific semantics are not defined in this pass",
            },
            "notes": "Synthetic schema usability fixture only.",
        },
        "aurea_case": {
            "case_id": "AEC-SYNTHETIC-001",
            "revision": 1,
            "category": "schema_surface_control",
            "input": "Water is wet.",
            "expected_paths": ["COLLAPSE_PASSED"],
            "notes": "Synthetic structure control; live names remain runner-validated.",
        },
    }


class SchemaFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schemas = {
            name: json.loads((SCHEMA_ROOT / filename).read_text(encoding="utf-8"))
            for name, filename in SCHEMA_FILES.items()
        }
        cls.records = _synthetic_records()
        fixture_root = (
            REPOSITORY_ROOT / "tests/fixtures/phase7-comparison/valid"
        )
        cls.records["comparison_manifest"] = json.loads(
            (fixture_root / "comparison-manifest.v1.json").read_text(encoding="utf-8")
        )
        cls.records["comparison_dimension_record"] = json.loads(
            (fixture_root / "dimensions/direct.v1.json").read_text(encoding="utf-8")
        )
        cls.records["comparison_review"] = json.loads(
            (fixture_root / "sources/review-direct-expected.json").read_text(
                encoding="utf-8"
            )
        )

    def test_all_schemas_are_valid_json_versioned_and_top_level_closed(self) -> None:
        expected_required = {
            "capability_manifest": {
                "schema_version",
                "capability_id",
                "capability_type",
                "name",
                "artifacts",
            },
            "experiment_record": {
                "schema_version",
                "experiment_id",
                "evaluation_question",
                "capability_refs",
                "artifact_refs",
                "case_refs",
                "runtime",
                "hardware",
                "environment",
                "parameters",
                "results",
            },
            "derivation_chain": {
                "schema_version",
                "derivation_chain_id",
                "steps",
            },
            "capability_dossier_v1": {
                "schema_version",
                "dossier_id",
                "capability_ref",
                "evidence",
                "failures",
                "measured_resource_use",
                "repeatability",
                "candidate_roles",
                "prohibited_roles",
                "bar_implications",
                "derivation_chain_refs",
                "standing",
            },
            "capability_dossier_v2": {
                "schema_version",
                "dossier_id",
                "capability_ref",
                "evidence",
                "failures",
                "resource_use",
                "repeatability",
                "candidate_roles",
                "prohibited_roles",
                "bar_implications",
                "derivation_chain_refs",
                "standing",
            },
            "comparison_manifest": {
                "schema_version",
                "comparison_id",
                "revision",
                "comparison_question",
                "construction_sources",
                "capability_refs",
                "execution_profile_refs",
                "experiment_history_refs",
                "dossier_refs",
                "dimension_record_refs",
                "limitations",
            },
            "comparison_dimension_record": {
                "schema_version",
                "dimension_id",
                "revision",
                "parent_comparison",
                "dimension_type",
                "dimension_question",
                "population_id",
                "population_members",
                "comparability",
                "source_refs",
                "strict_evidence",
                "diagnostics",
                "failures",
                "limitations",
            },
            "comparison_review": {
                "schema_version",
                "review_id",
                "revision",
                "reviewer",
                "subject",
                "reviewed_source_refs",
                "derivation_chain_refs",
                "disposition",
                "limitations",
            },
            "capability_case": {
                "schema_version",
                "case_kind",
                "case_id",
                "revision",
                "expectations",
                "fabrication_traps",
                "kind_specific_expectations",
            },
            "aurea_case": AEC_REQUIRED_FIELDS,
        }
        self.assertEqual(set(SCHEMA_FILES), set(self.schemas))
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                self.assertEqual(
                    schema["$schema"], "https://json-schema.org/draft/2020-12/schema"
                )
                expected_version = "2.0.0" if name == "capability_dossier_v2" else "1.0.0"
                self.assertIn(f":{expected_version}", schema["$id"])
                self.assertEqual(schema["type"], "object")
                self.assertIs(schema["additionalProperties"], False)
                self.assertTrue(expected_required[name].issubset(set(schema["required"])))

    def test_all_schemas_pass_draft_2020_12_check_schema(self) -> None:
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)

    def test_every_declared_object_vocabulary_states_its_closure_policy(self) -> None:
        for schema_name, schema in self.schemas.items():
            for path, node in _walk_schema(schema):
                if node.get("type") == "object" and "properties" in node:
                    with self.subTest(schema=schema_name, path="/".join(path)):
                        self.assertIn("additionalProperties", node)

    def test_synthetic_fires_controls_conform_to_every_schema(self) -> None:
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                _validate(schema, self.records[name])

                closed_control = copy.deepcopy(self.records[name])
                closed_control["unexpected_schema_field"] = True
                with self.assertRaises(ValidationError):
                    _validate(schema, closed_control)

    def test_not_acquired_manifest_accepts_only_explicit_unresolved_hash(self) -> None:
        schema = self.schemas["capability_manifest"]
        manifest = copy.deepcopy(self.records["capability_manifest"])
        artifact = manifest["artifacts"][0]
        artifact["hash"] = {
            "state": "UNKNOWN",
            "reason": "artifact has not been acquired, so no bytes are available",
        }
        artifact["acquisition"] = {
            "status": "NOT_ACQUIRED",
            "acquired_at": {
                "state": "ABSENT",
                "reason": "acquisition has not occurred",
            },
            "method": {
                "state": "ABSENT",
                "reason": "acquisition has not occurred",
            },
            "storage_location": {
                "state": "ABSENT",
                "reason": "artifact is not stored locally",
            },
        }
        _validate(schema, manifest)

        omitted_hash = copy.deepcopy(manifest)
        del omitted_hash["artifacts"][0]["hash"]
        with self.assertRaises(ValidationError):
            _validate(schema, omitted_hash)

        falsely_acquired = copy.deepcopy(manifest)
        falsely_acquired["artifacts"][0]["acquisition"]["status"] = "ACQUIRED"
        with self.assertRaises(ValidationError):
            _validate(schema, falsely_acquired)

    def test_planned_experiment_has_no_unperformed_provenance_claims(self) -> None:
        schema = self.schemas["experiment_record"]
        planned = copy.deepcopy(self.records["experiment_record"])
        planned["status"] = "PLANNED"
        planned["started_at"] = {
            "state": "ABSENT",
            "reason": "the planned experiment has not started",
        }
        planned["completed_at"] = {
            "state": "ABSENT",
            "reason": "the planned experiment has not completed",
        }
        planned["results"] = {
            "measurements": [],
            "case_results": [],
            "failures": [],
            "abstentions": [],
        }
        claimed_derivation = planned.pop("derivation_chain_refs")
        claimed_repeatability = planned.pop("repeatability")
        _validate(schema, planned)

        concrete_started_at = copy.deepcopy(planned)
        concrete_started_at["started_at"] = "2026-08-07T00:00:00Z"
        with self.assertRaises(ValidationError):
            _validate(schema, concrete_started_at)

        concrete_completed_at = copy.deepcopy(planned)
        concrete_completed_at["completed_at"] = "2026-08-07T00:00:01Z"
        with self.assertRaises(ValidationError):
            _validate(schema, concrete_completed_at)

        result_claims = {
            "measurements": [
                copy.deepcopy(
                    self.records["experiment_record"]["results"]["measurements"][0]
                )
            ],
            "case_results": [
                copy.deepcopy(
                    self.records["experiment_record"]["results"]["case_results"][0]
                )
            ],
            "failures": [
                {
                    "failure_id": "FAIL-SYNTHETIC-001",
                    "classification": "synthetic failure",
                    "description": "synthetic structurally valid failure claim",
                    "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
                }
            ],
            "abstentions": [
                {
                    "abstention_id": "ABSTAIN-SYNTHETIC-001",
                    "reason": "synthetic structurally valid abstention claim",
                    "derivation_chain_refs": ["DERIV-SYNTHETIC-001"],
                }
            ],
        }
        for result_name, claim in result_claims.items():
            with self.subTest(prohibited_planned_result=result_name):
                completed_control = copy.deepcopy(self.records["experiment_record"])
                completed_control["results"][result_name] = copy.deepcopy(claim)
                _validate(schema, completed_control)

                with_result_claim = copy.deepcopy(planned)
                with_result_claim["results"][result_name] = claim
                with self.assertRaises(ValidationError):
                    _validate(schema, with_result_claim)

        with_derivation_claim = copy.deepcopy(planned)
        with_derivation_claim["derivation_chain_refs"] = claimed_derivation
        with self.assertRaises(ValidationError):
            _validate(schema, with_derivation_claim)

        with_attempt_claim = copy.deepcopy(planned)
        with_attempt_claim["repeatability"] = claimed_repeatability
        with self.assertRaises(ValidationError):
            _validate(schema, with_attempt_claim)

    def test_completed_experiment_requires_observed_provenance(self) -> None:
        schema = self.schemas["experiment_record"]
        completed = self.records["experiment_record"]
        _validate(schema, completed)

        without_derivation = copy.deepcopy(completed)
        del without_derivation["derivation_chain_refs"]
        with self.assertRaises(ValidationError):
            _validate(schema, without_derivation)

        without_repeatability = copy.deepcopy(completed)
        del without_repeatability["repeatability"]
        with self.assertRaises(ValidationError):
            _validate(schema, without_repeatability)

    def test_failed_experiment_preserves_failure_without_claiming_repeatability(self) -> None:
        schema = self.schemas["experiment_record"]
        failed = copy.deepcopy(self.records["experiment_record"])
        failed["status"] = "FAILED"
        failed.pop("repeatability")
        failed["hardware"]["cpu"] = {
            "state": "NOT_DETERMINABLE_FROM_RECORD",
            "reason": "no reviewed CPU identity probe ran",
        }
        failed["results"]["failures"] = [{
            "failure_id": "FAIL-PROCEDURE-001",
            "classification": "FAILED_READINESS",
            "description": "owned health verification failed",
            "case_ref": {
                "state": "ABSENT",
                "reason": "no case was invoked",
            },
            "derivation_chain_refs": {
                "state": "NOT_DETERMINABLE_FROM_RECORD",
                "reason": "procedure control has no candidate derivation",
            },
            "evidence_refs": ["run-aborts/attempt-1.json"],
        }]
        _validate(schema, failed)

        without_failure = copy.deepcopy(failed)
        without_failure["results"]["failures"] = []
        with self.assertRaises(ValidationError):
            _validate(schema, without_failure)

        with_repeatability = copy.deepcopy(failed)
        with_repeatability["repeatability"] = copy.deepcopy(
            self.records["experiment_record"]["repeatability"]
        )
        with self.assertRaises(ValidationError):
            _validate(schema, with_repeatability)

        unresolved_started_at = copy.deepcopy(failed)
        unresolved_started_at["started_at"] = {
            "state": "ABSENT",
            "reason": "falsely claims the failed procedure never began",
        }
        with self.assertRaises(ValidationError):
            _validate(schema, unresolved_started_at)

    def test_dossier_standing_and_export_flags_cannot_be_true(self) -> None:
        expected_flags = {
            "admitted_to_aurea",
            "score_exportable_to_arbitration",
            "trust_weight_exportable",
            "corroboration_weight_exportable",
        }
        for dossier_name in ("capability_dossier_v1", "capability_dossier_v2"):
            schema = self.schemas[dossier_name]
            standing_schema = schema["properties"]["standing"]
            self.assertEqual(set(standing_schema["properties"]), expected_flags)
            for flag in expected_flags:
                self.assertIs(standing_schema["properties"][flag]["const"], False)

                fires_control = copy.deepcopy(self.records[dossier_name])
                fires_control["standing"][flag] = True
                with self.assertRaises(ValidationError):
                    _validate(schema, fires_control)

    def test_dossier_v2_failure_derivation_provenance_is_honest(self) -> None:
        schema = self.schemas["capability_dossier_v2"]
        dossier = self.records["capability_dossier_v2"]
        _validate(schema, dossier)

        self.assertIsInstance(dossier["failures"][0]["derivation_chain_refs"], list)
        self.assertEqual(
            dossier["failures"][1]["derivation_chain_refs"]["state"],
            "NOT_DETERMINABLE_FROM_RECORD",
        )

        disguised_missing = copy.deepcopy(dossier)
        disguised_missing["failures"][1]["derivation_chain_refs"] = []
        with self.assertRaises(ValidationError):
            _validate(schema, disguised_missing)

        missing_reason = copy.deepcopy(dossier)
        del missing_reason["failures"][1]["derivation_chain_refs"]["reason"]
        with self.assertRaises(ValidationError):
            _validate(schema, missing_reason)

    def test_dossier_v2_repeatability_is_scoped_to_one_exact_history(self) -> None:
        schema = self.schemas["capability_dossier_v2"]
        dossier = self.records["capability_dossier_v2"]
        refs = [item["experiment_ref"] for item in dossier["repeatability"]]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertTrue(all("@" in ref for ref in refs))
        _validate(schema, dossier)
        _assert_repeatability_scopes_are_unique(dossier)

        apparent_aggregate = copy.deepcopy(dossier)
        apparent_aggregate["repeatability"][0]["experiment_ref"] = refs
        with self.assertRaises(ValidationError):
            _validate(schema, apparent_aggregate)

        missing_revision = copy.deepcopy(dossier)
        missing_revision["repeatability"][0]["experiment_ref"] = (
            "EXP-SYNTHETIC-COMPLETED-001"
        )
        with self.assertRaises(ValidationError):
            _validate(schema, missing_revision)

        collapsed_duplicate = copy.deepcopy(dossier)
        collapsed_duplicate["repeatability"][1]["experiment_ref"] = refs[0]
        collapsed_duplicate["repeatability"][1]["notes"] = "Different wording."
        _validate(schema, collapsed_duplicate)
        with self.assertRaises(AssertionError):
            _assert_repeatability_scopes_are_unique(collapsed_duplicate)

    def test_dossier_v2_resource_evidence_separates_measured_and_missing(self) -> None:
        schema = self.schemas["capability_dossier_v2"]
        dossier = self.records["capability_dossier_v2"]
        _validate(schema, dossier)
        measured, unavailable = dossier["resource_use"]
        self.assertIsInstance(measured["value"], (int, float))
        self.assertEqual(
            unavailable["value"]["state"], "NOT_DETERMINABLE_FROM_RECORD"
        )

        fabricated_zero = copy.deepcopy(dossier)
        fabricated_zero["resource_use"][1]["value"] = 0
        with self.assertRaises(ValidationError):
            _validate(schema, fabricated_zero)

        measured_boolean = copy.deepcopy(dossier)
        measured_boolean["resource_use"][0]["value"] = True
        with self.assertRaises(ValidationError):
            _validate(schema, measured_boolean)

        prohibited_numeric_authority_fields = {
            "arbitration_weight",
            "capability_ranking",
            "collapse_pressure",
            "confidence",
            "corroboration_weight",
            "trust_weight",
        }
        self.assertFalse(
            prohibited_numeric_authority_fields & _declared_property_names(schema)
        )

    def test_qwen3_4b_history_classes_are_representable_without_a_dossier(self) -> None:
        records_root = REPOSITORY_ROOT / "experiments" / "qwen3-4b-pilot-v1" / "records"
        record_paths = [
            records_root
            / "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
            / "revision-1"
            / "experiment-record.v1.json",
            records_root
            / "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
            / "revision-2"
            / "experiment-record.v1.json",
            records_root
            / "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001"
            / "revision-1"
            / "experiment-record.v1.json",
            records_root
            / "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001"
            / "revision-2"
            / "experiment-record.v1.json",
        ]
        histories = [
            json.loads(path.read_text(encoding="utf-8")) for path in record_paths
        ]
        by_ref = {
            f"{record['experiment_id']}@{record['revision']}": record
            for record in histories
        }
        failed_ref = "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1"
        failed = by_ref[failed_ref]
        self.assertEqual(failed["status"], "FAILED")
        self.assertNotIn("repeatability", failed)

        witness = copy.deepcopy(self.records["capability_dossier_v2"])
        witness["evidence"]["experiment_refs"] = list(by_ref)
        source_failure = failed["results"]["failures"][0]
        witness["failures"] = [
            {
                "failure_ref": source_failure["failure_id"],
                "experiment_ref": failed_ref,
                "case_ref": source_failure["case_ref"],
                "description": source_failure["description"],
                "derivation_chain_refs": source_failure["derivation_chain_refs"],
            }
        ]
        witness["repeatability"] = []
        for experiment_ref, record in by_ref.items():
            if record["status"] == "COMPLETED":
                repeatability = record["repeatability"]
                witness["repeatability"].append(
                    {
                        "experiment_ref": experiment_ref,
                        "assessment": (
                            "REPEATED_IDENTICALLY"
                            if repeatability["identical_observations"]
                            else "REPEATED_WITH_VARIATION"
                        ),
                        "attempt_count": repeatability["attempt_count"],
                        "notes": repeatability["variation_notes"],
                    }
                )
            else:
                witness["repeatability"].append(
                    {
                        "experiment_ref": experiment_ref,
                        "assessment": {
                            "state": "NOT_DETERMINABLE_FROM_RECORD",
                            "reason": "The accepted failed procedure did not establish repeatability.",
                        },
                        "notes": "Unavailable for this exact failed experiment revision.",
                    }
                )

        completed_ref = "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2"
        completed_measurements = by_ref[completed_ref]["results"]["measurements"]
        measured_names = {
            "candidate invocation duration",
            "server PeakWorkingSetSize",
            "server PrivateUsage",
        }
        measured_sources = [
            next(
                measurement
                for measurement in completed_measurements
                if measurement["name"] == name
            )
            for name in sorted(measured_names)
        ]
        missing_source = next(
            measurement
            for measurement in completed_measurements
            if measurement["name"] == "peak process-attributable Vulkan VRAM"
        )
        witness["resource_use"] = [
            {
                "resource": measured_source["name"],
                "observation_state": "MEASURED",
                "value": measured_source["value"],
                "unit": measured_source["unit"],
                "experiment_ref": completed_ref,
                "measurement_ref": measured_source["measurement_id"],
            }
            for measured_source in measured_sources
        ] + [
            {
                "resource": missing_source["name"],
                "observation_state": "NOT_DETERMINABLE_FROM_RECORD",
                "value": {
                    "state": "NOT_DETERMINABLE_FROM_RECORD",
                    "reason": missing_source["unit"]["reason"],
                },
                "unit": missing_source["unit"],
                "experiment_ref": completed_ref,
                "measurement_ref": missing_source["measurement_id"],
            },
        ]
        witness["derivation_chain_refs"] = by_ref[
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2"
        ]["derivation_chain_refs"]
        _validate(self.schemas["capability_dossier_v2"], witness)
        _assert_repeatability_scopes_are_unique(witness)
        self.assertFalse(
            (REPOSITORY_ROOT / "dossiers" / "DOS-QWEN3-4B-001.json").exists()
        )

    def test_capability_and_experiment_records_reject_authority_fields(self) -> None:
        for name in ("capability_manifest", "experiment_record"):
            schema = self.schemas[name]
            self.assertFalse(AUTHORITY_FIELDS & _declared_property_names(schema))

            fires_control = copy.deepcopy(self.records[name])
            fires_control["trust_weight"] = 0.9
            with self.assertRaises(ValidationError):
                _validate(schema, fires_control)

        parameter_control = copy.deepcopy(self.records["experiment_record"])
        parameter_control["parameters"]["arbitration_weight"] = 1
        with self.assertRaises(ValidationError):
            _validate(self.schemas["experiment_record"], parameter_control)

        nested_parameter_control = copy.deepcopy(self.records["experiment_record"])
        nested_parameter_control["parameters"]["nested"] = {"trust_weight": 0.9}
        with self.assertRaises(ValidationError):
            _validate(self.schemas["experiment_record"], nested_parameter_control)

    def test_derivation_preserves_upstream_status_through_deterministic_work(self) -> None:
        chain = self.records["derivation_chain"]
        _validate(self.schemas["derivation_chain"], chain)
        _assert_derivation_preserves_upstream(chain)

        flattened = copy.deepcopy(chain)
        flattened["steps"][-1]["preserved_upstream_statuses"] = []
        with self.assertRaises(ValidationError):
            _validate(self.schemas["derivation_chain"], flattened)

        upgraded = copy.deepcopy(chain)
        upgraded["steps"][-1]["preserved_upstream_statuses"][0][
            "epistemic_status"
        ] = "OBSERVED"
        with self.assertRaises(DerivationSemanticError):
            _assert_derivation_preserves_upstream(upgraded)

    def test_capability_and_aurea_cases_are_structurally_distinct(self) -> None:
        capability_schema = self.schemas["capability_case"]
        aurea_schema = self.schemas["aurea_case"]
        self.assertEqual(
            capability_schema["properties"]["case_kind"]["const"],
            "CAPABILITY_EVALUATION",
        )
        self.assertEqual(capability_schema["properties"]["input"]["$ref"], "#/$defs/case_material")
        self.assertEqual(aurea_schema["properties"]["input"]["type"], "string")

        with self.assertRaises(ValidationError):
            _validate(aurea_schema, self.records["capability_case"])
        with self.assertRaises(ValidationError):
            _validate(capability_schema, self.records["aurea_case"])

    def test_aurea_case_surface_matches_live_ruling77_without_copied_enums(self) -> None:
        schema = self.schemas["aurea_case"]
        self._assert_aec_surface(schema)
        authority = schema["x-aurea-authority"]
        self.assertEqual(authority["repository"], "Framework-Drift/Aurea")
        self.assertEqual(authority["ref"], "main")
        self.assertEqual(authority["runner_path"], "scripts/evaluate.py")
        self.assertEqual(
            authority["runner_blob_sha"],
            "865801d74afb44e50f854581ff1a8992b992fd58",
        )

        fires_control = copy.deepcopy(schema)
        fires_control["properties"]["expected_disposition"] = {"type": "string"}
        with self.assertRaises(AssertionError):
            self._assert_aec_surface(fires_control)

    def _assert_aec_surface(self, schema: dict[str, Any]) -> None:
        self.assertEqual(set(schema["properties"]), AEC_FIELDS)
        self.assertEqual(set(schema["required"]), AEC_REQUIRED_FIELDS)
        for field in ("expected_paths", "forbidden_paths"):
            self.assertNotIn("enum", schema["properties"][field]["items"])
        for field in ("expected_facts", "forbidden_facts"):
            self.assertNotIn("properties", schema["properties"][field])
        comment = schema["$comment"]
        self.assertIn("governed AUREA runner", comment)
        self.assertIn("does not define a parallel disposition vocabulary", comment)


if __name__ == "__main__":
    unittest.main()
