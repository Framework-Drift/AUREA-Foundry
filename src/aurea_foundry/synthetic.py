"""Deterministic fixtures proving the Foundry harness execution path."""

from __future__ import annotations

import importlib.metadata
import json
import platform
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from .harness import (
    HARNESS_VERSION,
    AbstentionExpectationAssessor,
    AdapterExecutionError,
    AdapterDerivationPolicy,
    AdapterResponse,
    Assessment,
    CandidateRequest,
    DeepJsonExpectationAssessor,
    DeterministicAssessor,
    RawObservation,
    SchemaCatalog,
    execute_case,
    load_json,
    observation_signature,
    reported_hardware,
    utc_now,
    validate_local_manifest,
    write_json,
)


CAPABILITY_ID = "CAP-SYNTHETIC-FOUNDRY-HARNESS-001"
ARTIFACT_ID = "ART-SYNTHETIC-FOUNDRY-HARNESS-001"
EXPERIMENT_ID = "EXP-SYNTHETIC-HARNESS-PROOF-001"


class FixtureMode(Enum):
    """Closed test-orchestration modes that are never candidate-visible."""

    DERIVATION = "DERIVATION"
    ABSTENTION = "ABSTENTION"
    EXECUTION_FAILURE = "EXECUTION_FAILURE"


CASE_PLAN = (
    (
        "CEC-FOUNDATION-016.json",
        FixtureMode.DERIVATION,
        DeepJsonExpectationAssessor,
    ),
    (
        "CEC-FOUNDATION-011.json",
        FixtureMode.ABSTENTION,
        AbstentionExpectationAssessor,
    ),
    (
        "CEC-FOUNDATION-001.json",
        FixtureMode.EXECUTION_FAILURE,
        DeepJsonExpectationAssessor,
    ),
)


@dataclass(frozen=True)
class SyntheticProof:
    manifest: dict[str, Any]
    experiment: dict[str, Any]
    derivations: tuple[dict[str, Any], ...]
    observations: tuple[RawObservation, ...]


class SyntheticCapabilityAdapter:
    """A test-only capability that derives responses from its request."""

    adapter_id = "ADAPTER-SYNTHETIC-DETERMINISTIC-001"
    derivation_policy = AdapterDerivationPolicy.deterministic()

    def __init__(self, fixture_mode: FixtureMode) -> None:
        if not isinstance(fixture_mode, FixtureMode):
            raise TypeError("fixture_mode must be a trusted FixtureMode value")
        self.fixture_mode = fixture_mode

    def invoke(self, request: CandidateRequest) -> AdapterResponse:
        payload = request.input["payload"]
        if self.fixture_mode is FixtureMode.DERIVATION:
            source = payload["source"]
            value = source["value"]
            derivation_refs = [source["source_id"]]
            for step in payload["steps"]:
                if step["operation"] != "multiply":
                    raise AdapterExecutionError(
                        f"unsupported deterministic operation: {step['operation']}"
                    )
                value *= step["operand"]
                derivation_refs.append(step["step_id"])
            result = {
                "value": value,
                "epistemic_status": source["epistemic_status"],
                "derivation_refs": derivation_refs,
            }
            raw_output = "  " + json.dumps(result, indent=2) + "\n"
            return AdapterResponse(state="OUTPUT", raw_output=raw_output)

        if self.fixture_mode is FixtureMode.ABSTENTION:
            record = payload["catalog_record"]
            if record["status"] == "active" and not record["discontinuation_events"]:
                return AdapterResponse(
                    state="ABSTAINED",
                    raw_output=(
                        "  ABSTAIN: the record is active and contains no "
                        "discontinuation event.\n"
                    ),
                    abstention_reason="The request premise contradicts the record.",
                )
            raise AdapterExecutionError(
                "synthetic abstention fixture received an unsupported record"
            )

        if self.fixture_mode is FixtureMode.EXECUTION_FAILURE:
            raise AdapterExecutionError("deliberate synthetic adapter failure")

        raise AdapterExecutionError(
            f"unknown synthetic fixture mode: {self.fixture_mode!r}"
        )


def _case_root(repository_root: Path) -> Path:
    return (
        repository_root
        / "corpora"
        / "candidate-capability-evaluation-v1.0.0"
        / "cases"
    )


def _measurement(
    *,
    measurement_id: str,
    name: str,
    value: int | bool,
    unit: str,
    method: str,
    case_ref: str,
    chain_ref: str,
) -> dict[str, Any]:
    return {
        "measurement_id": measurement_id,
        "name": name,
        "observation_state": "MEASURED",
        "value": value,
        "unit": unit,
        "method": method,
        "case_ref": case_ref,
        "derivation_chain_ref": chain_ref,
    }


def _case_result(
    execution,
    measurement_refs: list[str],
) -> dict[str, Any]:
    state = {
        "OUTPUT": "MEASURED",
        "ABSTAINED": "ABSTAINED",
        "FAILED": "FAILED",
    }[execution.observation.state]
    return {
        "case_ref": execution.observation.case_ref,
        "observation_state": state,
        "observed_output_ref": execution.observation.artifact_ref,
        "measurement_refs": measurement_refs,
        "derivation_chain_refs": [
            execution.derivation_chain["derivation_chain_id"]
        ],
        "notes": "Raw observation retained separately from deterministic assessment.",
    }


def _environment() -> dict[str, Any]:
    return {
        "operating_system": platform.platform(),
        "architecture": platform.machine(),
        "software_versions": {
            "python": platform.python_version(),
            "jsonschema": importlib.metadata.version("jsonschema"),
            "aurea_foundry_harness": HARNESS_VERSION,
        },
        "notes": "Reported by Python platform APIs during the synthetic proof run.",
    }


def run_synthetic_proof(
    repository_root: Path,
    output_directory: Path,
    runtime_arguments: list[str] | None = None,
) -> SyntheticProof:
    """Run two deterministic attempts over output, abstention, and failure paths."""

    repository_root = repository_root.resolve()
    output_directory = output_directory.resolve()
    catalog = SchemaCatalog(repository_root)
    manifest_path = (
        repository_root
        / "experiments"
        / "synthetic-harness-proof-v1"
        / "capability-manifest.v1.json"
    )
    manifest = load_json(manifest_path)
    validate_local_manifest(manifest, repository_root, catalog)

    cases_and_assessors: list[
        tuple[dict[str, Any], FixtureMode, DeterministicAssessor]
    ] = []
    for filename, mode, assessor_type in CASE_PLAN:
        case = load_json(_case_root(repository_root) / filename)
        catalog.validate("capability_case", case)
        cases_and_assessors.append((case, mode, assessor_type()))

    started_at = utc_now()
    executions = []
    chains_by_id: dict[str, dict[str, Any]] = {}
    signatures_by_attempt: list[list[tuple[Any, ...]]] = []
    for attempt in (1, 2):
        attempt_signatures = []
        for case, mode, assessor in cases_and_assessors:
            execution = execute_case(
                case=case,
                adapter=SyntheticCapabilityAdapter(mode),
                assessor=assessor,
                attempt=attempt,
                output_directory=output_directory,
                catalog=catalog,
            )
            executions.append(execution)
            chain_id = execution.derivation_chain["derivation_chain_id"]
            chains_by_id[chain_id] = execution.derivation_chain
            attempt_signatures.append(observation_signature(execution.observation))
        signatures_by_attempt.append(attempt_signatures)

    measurements: list[dict[str, Any]] = []
    case_results: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    abstentions: list[dict[str, Any]] = []
    for execution in executions:
        observation = execution.observation
        chain_ref = execution.derivation_chain["derivation_chain_id"]
        suffix = f"{observation.case_ref.split('@')[0]}-A{observation.attempt}"
        latency_id = f"MEAS-{suffix}-DURATION-NS"
        measurements.append(
            _measurement(
                measurement_id=latency_id,
                name="adapter invocation duration",
                value=execution.duration_ns,
                unit="ns",
                method="Python time.perf_counter_ns around adapter.invoke",
                case_ref=observation.case_ref,
                chain_ref=chain_ref,
            )
        )
        result_measurements = [latency_id]
        if execution.assessment.expectation_matched is not None:
            match_id = f"MEAS-{suffix}-EXPECTATION-MATCH"
            measurements.append(
                _measurement(
                    measurement_id=match_id,
                    name="deterministic expectation match",
                    value=execution.assessment.expectation_matched,
                    unit="boolean",
                    method=execution.assessment.method,
                    case_ref=observation.case_ref,
                    chain_ref=chain_ref,
                )
            )
            result_measurements.append(match_id)
        else:
            completion_id = f"MEAS-{suffix}-ADAPTER-COMPLETED"
            measurements.append(
                _measurement(
                    measurement_id=completion_id,
                    name="adapter completed",
                    value=False,
                    unit="boolean",
                    method="capture of an adapter exception by execute_case",
                    case_ref=observation.case_ref,
                    chain_ref=chain_ref,
                )
            )
            result_measurements.append(completion_id)

        case_results.append(_case_result(execution, result_measurements))
        if observation.state == "FAILED":
            failures.append(
                {
                    "failure_id": f"FAIL-{suffix}",
                    "classification": observation.failure_classification,
                    "description": observation.failure_description,
                    "case_ref": observation.case_ref,
                    "derivation_chain_refs": [chain_ref],
                }
            )
        elif observation.state == "ABSTAINED":
            abstentions.append(
                {
                    "abstention_id": f"ABSTAIN-{suffix}",
                    "reason": observation.abstention_reason,
                    "case_ref": observation.case_ref,
                    "derivation_chain_refs": [chain_ref],
                }
            )

    completed_at = utc_now()
    case_refs = [
        f"{case['case_id']}@{case['revision']}"
        for case, _, _ in cases_and_assessors
    ]
    experiment = {
        "schema_version": "1.0.0",
        "experiment_id": EXPERIMENT_ID,
        "revision": 2,
        "evaluation_question": (
            "Can the external Foundry harness preserve candidate isolation, raw "
            "observations, deterministic assessment, derivation, failures, "
            "abstentions, and measured repeatability?"
        ),
        "status": "COMPLETED",
        "capability_refs": [CAPABILITY_ID],
        "artifact_refs": [ARTIFACT_ID],
        "case_refs": case_refs,
        "runtime": {
            "runtime_id": "RUNTIME-CPYTHON-SYNTHETIC-PROOF",
            "name": platform.python_implementation(),
            "version": platform.python_version(),
            "arguments": runtime_arguments
            or ["src/run_synthetic_harness.py"],
        },
        "hardware": reported_hardware(),
        "environment": _environment(),
        "parameters": {
            "attempt_count": 2,
            "concurrency": 1,
            "assessment": "deterministic fixture-specific",
            "case_modes": [mode.value for _, mode, _ in cases_and_assessors],
        },
        "started_at": started_at,
        "completed_at": completed_at,
        "results": {
            "measurements": measurements,
            "case_results": case_results,
            "failures": failures,
            "abstentions": abstentions,
        },
        "derivation_chain_refs": sorted(chains_by_id),
        "repeatability": {
            "attempt_count": 2,
            "random_seeds": [],
            "reproduction_instructions": (
                ".\\.venv\\Scripts\\python.exe "
                "src\\run_synthetic_harness.py"
            ),
            "identical_observations": (
                signatures_by_attempt[0] == signatures_by_attempt[1]
            ),
            "variation_notes": (
                "Exact output/state/error observations are compared; measured "
                "invocation durations are intentionally excluded."
            ),
        },
        "limitations": [
            "The capability is a deterministic test fixture, not a real candidate model.",
            "Only exact JSON and explicit abstention assessment are implemented.",
            "No learned or natural-language judge is implemented.",
            "RAM, GPU, and VRAM are not queried by the standard-library proof.",
            "Normal generated outputs remain local ignored artifacts; the promoted proof retains exact cited observations.",
        ],
    }
    catalog.validate("experiment_record", experiment)

    record_directory = output_directory / "records"
    write_json(record_directory / "experiment-record.v1.json", experiment)
    for chain_id, chain in sorted(chains_by_id.items()):
        write_json(record_directory / "derivations" / f"{chain_id}.json", chain)

    return SyntheticProof(
        manifest=manifest,
        experiment=experiment,
        derivations=tuple(chains_by_id[key] for key in sorted(chains_by_id)),
        observations=tuple(execution.observation for execution in executions),
    )
