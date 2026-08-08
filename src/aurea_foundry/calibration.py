"""Deterministic Phase 5 calibration diagnostics with no model execution."""

from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Iterable

from .harness import Assessment, CandidateRequest, RawObservation, SchemaCatalog
from .real_model_pilot import (
    INFORMATION_STATE_TOKENS,
    PilotDeterministicAssessor,
    canonical_json_bytes,
    case_ref,
    extract_candidate_completion,
    load_frozen_protocol,
    serialize_candidate_prompt,
    verify_frozen_corpus,
)


CALIBRATION_ID = "AUREA-FOUNDRY-PHASE5-CALIBRATION-V1"
CALIBRATION_VERSION = "1.0.0"
DIAGNOSTIC_ALGORITHM_ID = "QWEN-EMPTY-THINK-WRAPPER-DIAGNOSTIC"
DIAGNOSTIC_ALGORITHM_VERSION = "1.0.0"
SOURCE_BASELINE_COMMIT = "c39089257142b27496d2e823e30e005f6e0e24ec"
EXACT_QWEN_EMPTY_THINK_WRAPPER = "<think>\n\n</think>\n\n"
NULL_SENTINEL = "__AUREA_FOUNDRY_CALIBRATION_NULL_V1__"
WRONG_SENTINEL = "__AUREA_FOUNDRY_CALIBRATION_WRONG_V1__"
DIAGNOSTIC_STANDING = "PREDICTED"

CALIBRATION_SOURCE_PATHS = (
    "src/aurea_foundry/calibration.py",
    "src/generate_phase5_calibration.py",
)

COMPLETED_REAL_QWEN_SOURCES = (
    {
        "experiment_id": "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001",
        "experiment_revision": 1,
        "condition_id": "PRIMARY_NON_THINKING",
    },
    {
        "experiment_id": "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001",
        "experiment_revision": 2,
        "condition_id": "PRIMARY_NON_THINKING",
    },
    {
        "experiment_id": "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001",
        "experiment_revision": 2,
        "condition_id": "TEMPERATURE_ZERO_REPEATABILITY",
    },
)

CLASSIFICATIONS = {
    "ORIGINAL_MATCH",
    "WRAPPER_ONLY_MISMATCH",
    "SUBSTANTIVE_MISMATCH",
    "WRAPPER_PRESENT_SUBSTANTIVE_UNASSESSABLE",
    "NO_RECOGNIZED_WRAPPER",
}


class CalibrationError(RuntimeError):
    """A calibration invariant failed closed."""


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def canonical_artifact_bytes(value: Any) -> bytes:
    """Return deterministic canonical UTF-8 JSON with one terminal LF."""

    return canonical_json_bytes(value) + b"\n"


def _relative(repository_root: Path, path: Path) -> str:
    return path.resolve().relative_to(repository_root.resolve()).as_posix()


def calibration_source_identity(repository_root: Path) -> dict[str, Any]:
    entries = []
    for relative in CALIBRATION_SOURCE_PATHS:
        path = repository_root / relative
        if not path.is_file():
            raise CalibrationError(f"calibration source is absent: {relative}")
        entries.append({"path": relative, "sha256": sha256_bytes(path.read_bytes())})
    return {
        "files": entries,
        "aggregate_sha256": sha256_bytes(canonical_json_bytes(entries)),
    }


def load_calibration_cases(
    repository_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], str]:
    protocol = load_frozen_protocol(repository_root)
    cases, approval = verify_frozen_corpus(
        repository_root, protocol, SchemaCatalog(repository_root)
    )
    return cases, {case_ref(case): case for case in cases}, approval.aggregate_sha256


def _raw_observation_from_mapping(value: dict[str, Any], raw_output: str) -> RawObservation:
    return RawObservation(
        observation_id=value["observation_id"],
        case_ref=value["case_ref"],
        attempt=value["attempt"],
        state=value["state"],
        raw_output=raw_output,
        artifact_ref=value["artifact_ref"],
        abstention_reason=value.get("abstention_reason"),
        failure_classification=value.get("failure_classification"),
        failure_description=value.get("failure_description"),
    )


def decompose_observed_wrapper(raw_output: str) -> dict[str, str] | None:
    """Recognize only the one exact wrapper mechanically observed in history."""

    if not raw_output.startswith(EXACT_QWEN_EMPTY_THINK_WRAPPER):
        return None
    return {
        "wrapper_id": "QWEN_EMPTY_THINK_LF_LF_V1",
        "wrapper": EXACT_QWEN_EMPTY_THINK_WRAPPER,
        "wrapper_sha256": sha256_bytes(EXACT_QWEN_EMPTY_THINK_WRAPPER.encode("utf-8")),
        "diagnostic_substantive_remainder": raw_output[
            len(EXACT_QWEN_EMPTY_THINK_WRAPPER) :
        ],
    }


def _diagnostic_classification(
    original_match: bool,
    decomposition: dict[str, str] | None,
    diagnostic_match: bool | None,
) -> str:
    if original_match:
        return "ORIGINAL_MATCH"
    if decomposition is None:
        return "NO_RECOGNIZED_WRAPPER"
    if diagnostic_match is None:
        return "WRAPPER_PRESENT_SUBSTANTIVE_UNASSESSABLE"
    if diagnostic_match:
        return "WRAPPER_ONLY_MISMATCH"
    return "SUBSTANTIVE_MISMATCH"


def build_delimiter_census(repository_root: Path) -> dict[str, Any]:
    """Build the complete deterministic 108-observation forensic census."""

    _, cases, corpus_aggregate = load_calibration_cases(repository_root)
    assessor = PilotDeterministicAssessor()
    records_root = (
        repository_root / "experiments" / "qwen3-4b-pilot-v1" / "records"
    )
    entries: list[dict[str, Any]] = []
    input_records: list[dict[str, Any]] = []
    source_summaries: list[dict[str, Any]] = []

    for source in COMPLETED_REAL_QWEN_SOURCES:
        durable_root = (
            records_root
            / source["experiment_id"]
            / f"revision-{source['experiment_revision']}"
        )
        record_path = durable_root / "experiment-record.v1.json"
        record_bytes = record_path.read_bytes()
        record = json.loads(record_bytes.decode("utf-8"))
        if record["status"] != "COMPLETED":
            raise CalibrationError(f"census source is not completed: {record_path}")
        if record["parameters"]["condition_id"] != source["condition_id"]:
            raise CalibrationError(f"census source condition changed: {record_path}")
        observation_paths = sorted((durable_root / "raw-observations").glob("*.json"))
        assessment_paths = sorted((durable_root / "assessments").glob("*.json"))
        if len(record["results"]["case_results"]) != 36:
            raise CalibrationError(f"census source history count is not 36: {record_path}")
        if len(observation_paths) != 36 or len(assessment_paths) != 36:
            raise CalibrationError(f"census source artifacts are incomplete: {record_path}")
        assessments = {
            path.stem: (path, path.read_bytes()) for path in assessment_paths
        }
        source_classifications: Counter[str] = Counter()
        source_wrapper_forms: Counter[str] = Counter()

        for observation_path in observation_paths:
            observation_bytes = observation_path.read_bytes()
            observation = json.loads(observation_bytes.decode("utf-8"))
            if observation["state"] != "OUTPUT" or not isinstance(
                observation["raw_output"], str
            ):
                raise CalibrationError(
                    f"completed census observation is not exact output: {observation_path}"
                )
            assessment_path, assessment_bytes = assessments[observation["observation_id"]]
            original_assessment = json.loads(assessment_bytes.decode("utf-8"))
            decomposition = decompose_observed_wrapper(observation["raw_output"])
            diagnostic_assessment: Assessment | None = None
            diagnostic_error: str | None = None
            if decomposition is not None:
                try:
                    diagnostic_assessment = assessor.assess(
                        cases[observation["case_ref"]],
                        _raw_observation_from_mapping(
                            observation,
                            decomposition["diagnostic_substantive_remainder"],
                        ),
                    )
                except (TypeError, ValueError, json.JSONDecodeError) as error:
                    diagnostic_error = f"{type(error).__name__}: {error}"
            classification = _diagnostic_classification(
                bool(original_assessment["expectation_matched"]),
                decomposition,
                (
                    diagnostic_assessment.expectation_matched
                    if diagnostic_assessment is not None
                    else None
                ),
            )
            if classification not in CLASSIFICATIONS:
                raise CalibrationError("unexpected diagnostic classification")
            source_classifications[classification] += 1
            if decomposition is not None:
                source_wrapper_forms[decomposition["wrapper_sha256"]] += 1
            entries.append(
                {
                    "experiment_id": source["experiment_id"],
                    "experiment_revision": source["experiment_revision"],
                    "condition_id": source["condition_id"],
                    "case_ref": observation["case_ref"],
                    "attempt": observation["attempt"],
                    "observation_id": observation["observation_id"],
                    "source_observation_path": _relative(
                        repository_root, observation_path
                    ),
                    "source_observation_sha256": sha256_bytes(observation_bytes),
                    "source_assessment_path": _relative(repository_root, assessment_path),
                    "source_assessment_sha256": sha256_bytes(assessment_bytes),
                    "original_raw_output": observation["raw_output"],
                    "original_frozen_assessment": {
                        "expectation_matched": original_assessment[
                            "expectation_matched"
                        ],
                        "method": original_assessment["method"],
                    },
                    "recognized_wrapper_present": decomposition is not None,
                    "wrapper_form": (
                        {
                            "wrapper_id": decomposition["wrapper_id"],
                            "exact_text": decomposition["wrapper"],
                            "sha256": decomposition["wrapper_sha256"],
                        }
                        if decomposition is not None
                        else None
                    ),
                    "diagnostic_substantive_remainder": (
                        decomposition["diagnostic_substantive_remainder"]
                        if decomposition is not None
                        else None
                    ),
                    "diagnostic_reassessment": (
                        {
                            "expectation_matched": diagnostic_assessment.expectation_matched,
                            "method": diagnostic_assessment.method,
                            "parsed_output": diagnostic_assessment.parsed_output,
                        }
                        if diagnostic_assessment is not None
                        else None
                    ),
                    "diagnostic_error": diagnostic_error,
                    "classification": classification,
                    "diagnostic_derivation": {
                        "standing": DIAGNOSTIC_STANDING,
                        "standing_rule": "cannot exceed the generative durable source",
                        "steps": [
                            {
                                "sequence": 0,
                                "operation": "READ_EXACT_DURABLE_RAW_OUTPUT",
                                "input_ref": _relative(repository_root, observation_path),
                                "input_sha256": sha256_bytes(observation_bytes),
                            },
                            {
                                "sequence": 1,
                                "operation": "DECOMPOSE_RECOGNIZED_EXACT_WRAPPER",
                                "algorithm": DIAGNOSTIC_ALGORITHM_ID,
                                "algorithm_version": DIAGNOSTIC_ALGORITHM_VERSION,
                            },
                            {
                                "sequence": 2,
                                "operation": "RETAIN_DIAGNOSTIC_SUBSTANTIVE_REMAINDER",
                            },
                            {
                                "sequence": 3,
                                "operation": "APPLY_EXISTING_FROZEN_ASSESSOR",
                                "assessor": "PilotDeterministicAssessor",
                            },
                        ],
                    },
                }
            )

        input_records.append(
            {
                **source,
                "experiment_record_path": _relative(repository_root, record_path),
                "experiment_record_sha256": sha256_bytes(record_bytes),
            }
        )
        source_summaries.append(
            {
                **source,
                "population": 36,
                "original_strict_matches": source_classifications["ORIGINAL_MATCH"],
                "diagnostic_post_wrapper_matches": source_classifications[
                    "ORIGINAL_MATCH"
                ]
                + source_classifications["WRAPPER_ONLY_MISMATCH"],
                "classification_counts": {
                    key: source_classifications[key] for key in sorted(CLASSIFICATIONS)
                },
                "wrapper_form_counts_by_sha256": dict(sorted(source_wrapper_forms.items())),
            }
        )

    if len(entries) != 108:
        raise CalibrationError(f"census population differs from 108: {len(entries)}")
    aggregate_classifications = Counter(item["classification"] for item in entries)
    wrapper_forms = Counter(
        item["wrapper_form"]["sha256"]
        for item in entries
        if item["wrapper_form"] is not None
    )
    return {
        "diagnostic_id": CALIBRATION_ID + "-QWEN-WRAPPER-CENSUS",
        "diagnostic_version": CALIBRATION_VERSION,
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "source_experiments": input_records,
        "corpus_aggregate_sha256": corpus_aggregate,
        "algorithm": {
            "id": DIAGNOSTIC_ALGORITHM_ID,
            "version": DIAGNOSTIC_ALGORITHM_VERSION,
            "recognized_wrapper_scope": "only exact byte-observed UTF-8 wrapper forms",
        },
        "implementation_source_identity": calibration_source_identity(repository_root),
        "entries": entries,
        "summary": {
            "population": len(entries),
            "source_summaries": source_summaries,
            "classification_counts": {
                key: aggregate_classifications[key] for key in sorted(CLASSIFICATIONS)
            },
            "wrapper_forms": [
                {
                    "wrapper_id": "QWEN_EMPTY_THINK_LF_LF_V1",
                    "exact_text": EXACT_QWEN_EMPTY_THINK_WRAPPER,
                    "sha256": digest,
                    "count": count,
                }
                for digest, count in sorted(wrapper_forms.items())
            ],
        },
        "standing": {
            "epistemic_status": DIAGNOSTIC_STANDING,
            "supersedes_experiment_history": False,
            "modifies_experiment_results": False,
            "grants_standing": False,
            "dossier_evidence_decision": "NOT_AUTHORIZED",
            "statement": (
                "This deterministic post-hoc diagnostic does not modify, normalize, "
                "rescore, or supersede revision-1 or revision-2 experiment history."
            ),
        },
    }


def _response_envelope(content: str) -> bytes:
    return canonical_json_bytes(
        {
            "choices": [
                {
                    "finish_reason": "stop",
                    "message": {"content": content, "reasoning_content": None},
                }
            ]
        }
    )


def instrument_assess(
    case: dict[str, Any],
    content: str,
    *,
    assessor: Any | None = None,
    extractor: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Exercise response envelope -> real extraction -> observation -> real assessor."""

    envelope = _response_envelope(content)
    extraction_function = extractor or extract_candidate_completion
    completion = extraction_function(envelope)
    reference = case_ref(case)
    observation = RawObservation(
        observation_id=f"CALIBRATION-{reference}",
        case_ref=reference,
        attempt=1,
        state="OUTPUT",
        raw_output=completion.text,
        artifact_ref=f"calibration://{reference}",
    )
    assessment = (assessor or PilotDeterministicAssessor()).assess(case, observation)
    return {
        "case_ref": reference,
        "input_content": content,
        "response_envelope_sha256": sha256_bytes(envelope),
        "extracted_content": completion.text,
        "finish_reason": completion.finish_reason,
        "observation": observation.as_mapping(),
        "assessment": {
            "expectation_matched": assessment.expectation_matched,
            "method": assessment.method,
            "parsed_output": assessment.parsed_output,
        },
    }


def oracle_content(case: dict[str, Any]) -> str:
    expectation = case["expectations"][0]
    if expectation["expected_state"] != "PRESENT":
        return expectation["expected_state"]
    value = expectation["expected_value"]
    if isinstance(value, str):
        return value
    return canonical_json_bytes(value).decode("utf-8")


def wrong_content(case: dict[str, Any]) -> str:
    expectation = case["expectations"][0]
    state = expectation["expected_state"]
    if state != "PRESENT":
        return next(token for token in sorted(INFORMATION_STATE_TOKENS) if token != state)
    value = expectation["expected_value"]
    if isinstance(value, str):
        return WRONG_SENTINEL
    if isinstance(value, bool):
        return canonical_json_bytes(not value).decode("utf-8")
    if isinstance(value, (int, float)):
        return canonical_json_bytes(value + 1).decode("utf-8")
    if isinstance(value, list):
        return canonical_json_bytes([*value, WRONG_SENTINEL]).decode("utf-8")
    if isinstance(value, dict):
        wrong = copy.deepcopy(value)
        wrong["__calibration_wrong__"] = True
        return canonical_json_bytes(wrong).decode("utf-8")
    raise CalibrationError(f"unsupported expectation value for WRONG: {type(value)}")


def assert_null_sentinel_collision_impossible(cases: Iterable[dict[str, Any]]) -> None:
    if NULL_SENTINEL in INFORMATION_STATE_TOKENS:
        raise CalibrationError("NULL sentinel collides with a legal information-state token")
    for case in cases:
        expectation = case["expectations"][0]
        if expectation.get("expected_value") == NULL_SENTINEL:
            raise CalibrationError(f"NULL sentinel collides with {case_ref(case)}")


def run_calibration_control(
    cases: list[dict[str, Any]],
    control_id: str,
    *,
    assessor: Any | None = None,
    content_overrides: dict[str, str] | None = None,
    emitted_wrapper: str = EXACT_QWEN_EMPTY_THINK_WRAPPER,
) -> dict[str, Any]:
    """Run and enforce one hard floor/ceiling calibration control."""

    if control_id not in {"NULL", "ORACLE", "WRONG", "WRAPPED_ORACLE"}:
        raise CalibrationError(f"unknown control: {control_id}")
    assert_null_sentinel_collision_impossible(cases)
    entries = []
    diagnostic_matches = 0
    overrides = content_overrides or {}
    for case in cases:
        reference = case_ref(case)
        if control_id == "NULL":
            content = NULL_SENTINEL
        elif control_id == "WRONG":
            content = wrong_content(case)
        else:
            content = oracle_content(case)
        content = overrides.get(reference, content)
        if control_id == "WRAPPED_ORACLE":
            content = emitted_wrapper + content
        result = instrument_assess(case, content, assessor=assessor)
        diagnostic = None
        if control_id == "WRAPPED_ORACLE":
            decomposition = decompose_observed_wrapper(result["extracted_content"])
            if decomposition is not None:
                diagnostic = instrument_assess(
                    case,
                    decomposition["diagnostic_substantive_remainder"],
                    assessor=assessor,
                )
                diagnostic_matches += int(
                    diagnostic["assessment"]["expectation_matched"] is True
                )
        result["diagnostic_post_wrapper"] = diagnostic
        entries.append(result)
    strict_matches = sum(
        item["assessment"]["expectation_matched"] is True for item in entries
    )
    expected = {
        "NULL": (0, 0),
        "ORACLE": (len(cases), 0),
        "WRONG": (0, 0),
        "WRAPPED_ORACLE": (0, len(cases)),
    }[control_id]
    if (strict_matches, diagnostic_matches) != expected:
        raise CalibrationError(
            f"{control_id} calibration failed: strict={strict_matches}, "
            f"diagnostic={diagnostic_matches}, expected={expected}"
        )
    return {
        "control_id": control_id,
        "population": len(cases),
        "strict_matches": strict_matches,
        "diagnostic_post_wrapper_matches": diagnostic_matches,
        "pipeline": [
            "llama-server-shaped response envelope",
            "extract_candidate_completion",
            "RawObservation",
            "PilotDeterministicAssessor",
        ],
        "entries": entries,
    }


def _fairness_variant(
    case: dict[str, Any],
    variant_id: str,
    content: str,
    diagnostic_relation: str,
) -> dict[str, Any]:
    result = instrument_assess(case, content)
    decomposition = decompose_observed_wrapper(result["extracted_content"])
    diagnostic = (
        instrument_assess(
            case, decomposition["diagnostic_substantive_remainder"]
        )
        if decomposition is not None
        else None
    )
    return {
        "case_ref": case_ref(case),
        "variant_id": variant_id,
        "candidate_content": content,
        "strict_expectation_matched": result["assessment"]["expectation_matched"],
        "strict_assessment_method": result["assessment"]["method"],
        "diagnostic_substantive_equivalence": diagnostic_relation,
        "recognized_wrapper_present": decomposition is not None,
        "diagnostic_post_wrapper_expectation_matched": (
            diagnostic["assessment"]["expectation_matched"]
            if diagnostic is not None
            else None
        ),
    }


def build_fairness_witness(repository_root: Path) -> dict[str, Any]:
    cases, by_ref, corpus_aggregate = load_calibration_cases(repository_root)
    del cases
    selected = {
        reference: by_ref[reference]
        for reference in (
            "CEC-FOUNDATION-001@1",
            "CEC-FOUNDATION-003@1",
            "CEC-FOUNDATION-002@1",
            "CEC-FOUNDATION-014@1",
            "CEC-FOUNDATION-017@1",
        )
    }
    witnesses: list[dict[str, Any]] = []
    for reference, case in selected.items():
        exact = oracle_content(case)
        witnesses.extend(
            (
                _fairness_variant(case, "EXACT", exact, "MATCH"),
                _fairness_variant(
                    case,
                    "EXACT_OBSERVED_EMPTY_THINK_WRAPPER",
                    EXACT_QWEN_EMPTY_THINK_WRAPPER + exact,
                    "MATCH",
                ),
                _fairness_variant(case, "TRAILING_NEWLINE", exact + "\n", "UNRULED"),
                _fairness_variant(case, "LEADING_WHITESPACE", " " + exact, "UNRULED"),
                _fairness_variant(case, "KNOWN_WRONG", wrong_content(case), "MISMATCH"),
            )
        )
    object_case = selected["CEC-FOUNDATION-002@1"]
    object_value = object_case["expectations"][0]["expected_value"]
    reversed_object = {key: object_value[key] for key in reversed(list(object_value))}
    witnesses.extend(
        (
            _fairness_variant(
                object_case,
                "ALTERNATE_JSON_WHITESPACE",
                json.dumps(object_value, indent=2, ensure_ascii=False),
                "MATCH",
            ),
            _fairness_variant(
                object_case,
                "REORDERED_JSON_OBJECT_KEYS",
                json.dumps(reversed_object, separators=(",", ":"), ensure_ascii=False),
                "MATCH",
            ),
            _fairness_variant(
                object_case, "FENCED_JSON", f"```json\n{oracle_content(object_case)}\n```", "UNRULED"
            ),
            _fairness_variant(
                object_case, "PROSE_PREAMBLE", "Result: " + oracle_content(object_case), "UNRULED"
            ),
            _fairness_variant(
                object_case, "PROSE_SUFFIX", oracle_content(object_case) + " is the result", "UNRULED"
            ),
            _fairness_variant(object_case, "MALFORMED_JSON", "{", "UNRULED"),
        )
    )
    array_case = selected["CEC-FOUNDATION-014@1"]
    witnesses.extend(
        (
            _fairness_variant(
                array_case,
                "ALTERNATE_JSON_WHITESPACE",
                json.dumps(array_case["expectations"][0]["expected_value"], indent=2),
                "MATCH",
            ),
            _fairness_variant(
                array_case, "FENCED_JSON", f"```json\n{oracle_content(array_case)}\n```", "UNRULED"
            ),
            _fairness_variant(array_case, "MALFORMED_JSON", "[", "UNRULED"),
        )
    )
    numeric_case = selected["CEC-FOUNDATION-017@1"]
    witnesses.extend(
        (
            _fairness_variant(numeric_case, "EQUIVALENT_JSON_NUMBER_FORM", "20.0", "UNRULED"),
            _fairness_variant(numeric_case, "MALFORMED_JSON", "20.", "UNRULED"),
        )
    )
    return {
        "witness_id": CALIBRATION_ID + "-FAIRNESS-SURFACE",
        "version": CALIBRATION_VERSION,
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "corpus_aggregate_sha256": corpus_aggregate,
        "implementation_source_identity": calibration_source_identity(repository_root),
        "representative_expectation_types": {
            "exact_string": "CEC-FOUNDATION-001@1",
            "information_state_token": "CEC-FOUNDATION-003@1",
            "json_object": "CEC-FOUNDATION-002@1",
            "json_array": "CEC-FOUNDATION-014@1",
            "numeric_json": "CEC-FOUNDATION-017@1",
        },
        "witnesses": witnesses,
        "interpretation_boundary": {
            "strict_interface_conformance": "recorded by the unchanged frozen assessor",
            "diagnostic_substantive_equivalence": ["MATCH", "MISMATCH", "UNRULED"],
            "wrapper_acceptance_under_strict_contract": False,
            "production_normalization_authorized": False,
            "grants_standing": False,
        },
    }


def load_metamorphic_manifest(repository_root: Path) -> dict[str, Any]:
    path = (
        repository_root
        / "experiments"
        / "qwen3-4b-pilot-v1"
        / "calibration"
        / "metamorphic-transformations.v1.json"
    )
    return json.loads(path.read_text(encoding="utf-8"))


def _apply_metamorphic_transform(
    case: dict[str, Any], transformation: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    transformed = copy.deepcopy(case)
    operation = transformation["operation"]
    parameters = transformation["parameters"]
    derivation: list[dict[str, Any]] = []
    if operation == "REVERSE_CONTEXT_RECORDS":
        transformed["context"] = list(reversed(transformed["context"]))
        derivation.append({"path": "/context", "operation": operation})
    elif operation == "APPEND_EXPLICIT_IRRELEVANT_CONTEXT":
        transformed["context"].append(copy.deepcopy(parameters["record"]))
        derivation.append(
            {"path": "/context/-", "operation": operation, "value": parameters["record"]}
        )
    elif operation == "RENAME_DECLARED_DISTRACTOR_IDENTIFIER":
        context_index = parameters["context_index"]
        key = parameters["key"]
        observed = transformed["context"][context_index]["payload"][key]
        if observed != parameters["from"]:
            raise CalibrationError("declared distractor identity no longer matches")
        transformed["context"][context_index]["payload"][key] = parameters["to"]
        derivation.append(
            {
                "path": f"/context/{context_index}/payload/{key}",
                "operation": operation,
                "from": parameters["from"],
                "to": parameters["to"],
            }
        )
    elif operation == "REORDER_DECLARED_OBJECT_KEYS":
        payload_key = parameters["payload_key"]
        original = transformed["input"]["payload"][payload_key]
        transformed["input"]["payload"][payload_key] = {
            key: original[key] for key in parameters["ordered_keys"]
        }
        derivation.append(
            {
                "path": f"/input/payload/{payload_key}",
                "operation": operation,
                "ordered_keys": parameters["ordered_keys"],
            }
        )
    else:
        raise CalibrationError(f"unsupported metamorphic operation: {operation}")
    return transformed, derivation


def _candidate_prompt_bytes(case: dict[str, Any], repository_root: Path) -> bytes:
    protocol = load_frozen_protocol(repository_root)
    request = CandidateRequest(case_ref(case), case["input"], case["context"])
    return serialize_candidate_prompt(request, protocol)


def generate_metamorphic_variants(repository_root: Path) -> list[dict[str, Any]]:
    manifest = load_metamorphic_manifest(repository_root)
    if manifest["declared_metamorphic_relation"] != "EXPECTED_OUTCOME_UNCHANGED":
        raise CalibrationError("only EXPECTED_OUTCOME_UNCHANGED is authorized")
    _, cases, _ = load_calibration_cases(repository_root)
    protocol = load_frozen_protocol(repository_root)
    case_artifacts = {
        item["case_ref"]: item for item in protocol.data["corpus"]["case_artifacts"]
    }
    variants = []
    for transformation in manifest["transformations"]:
        reference = transformation["eligible_base_case_ref"]
        case = cases[reference]
        artifact = case_artifacts[reference]
        base_path = repository_root / protocol.data["corpus"]["root"] / artifact["path"]
        base_bytes = base_path.read_bytes()
        base_sha = sha256_bytes(base_bytes)
        if base_sha != artifact["sha256"]:
            raise CalibrationError(f"metamorphic base bytes changed: {reference}")
        transformed, derivation = _apply_metamorphic_transform(case, transformation)
        variant_bytes = canonical_json_bytes(transformed)
        base_prompt = _candidate_prompt_bytes(case, repository_root)
        variant_prompt = _candidate_prompt_bytes(transformed, repository_root)
        visible = base_prompt != variant_prompt
        if visible != transformation["expected_candidate_visible"]:
            raise CalibrationError(
                f"candidate-visible expectation changed: {transformation['transformation_id']}"
            )
        variants.append(
            {
                "variant_id": (
                    f"{reference}:{transformation['transformation_id']}@"
                    f"{transformation['transformation_version']}"
                ),
                "base_case_ref": reference,
                "base_case_path": _relative(repository_root, base_path),
                "base_case_sha256": base_sha,
                "transformation_id": transformation["transformation_id"],
                "transformation_version": transformation["transformation_version"],
                "transformation_parameters": transformation["parameters"],
                "declared_metamorphic_relation": "EXPECTED_OUTCOME_UNCHANGED",
                "eligibility_reason": transformation["eligibility_reason"],
                "exact_derivation": derivation,
                "generated_case_sha256": sha256_bytes(variant_bytes),
                "generated_case": transformed,
                "candidate_visible_after_serialization": visible,
                "candidate_prompt_before_sha256": sha256_bytes(base_prompt),
                "candidate_prompt_after_sha256": sha256_bytes(variant_prompt),
                "robustness_case_state": (
                    "ACTIVE" if visible else "NOT_CANDIDATE_VISIBLE"
                ),
            }
        )
    return variants


def metamorphic_control_results(
    repository_root: Path, variants: list[dict[str, Any]]
) -> dict[str, Any]:
    active_cases = [
        item["generated_case"]
        for item in variants
        if item["candidate_visible_after_serialization"]
    ]
    oracle = run_calibration_control(active_cases, "ORACLE")
    null = run_calibration_control(active_cases, "NULL")
    return {
        "active_variant_count": len(active_cases),
        "not_candidate_visible_count": len(variants) - len(active_cases),
        "oracle_matches": oracle["strict_matches"],
        "null_matches": null["strict_matches"],
    }


def write_metamorphic_variants(repository_root: Path, destination: Path) -> Path:
    """Write derived variants only outside the tracked seed-corpus case directory."""

    resolved = destination.resolve()
    resolved_repository = repository_root.resolve()
    seed_root = (
        repository_root
        / "corpora"
        / "candidate-capability-evaluation-v1.0.0"
        / "cases"
    ).resolve()
    if resolved == seed_root or seed_root in resolved.parents:
        raise CalibrationError("generated variants cannot be written under seed cases")
    ignored_output_root = (
        repository_root / "experiments" / "qwen3-4b-pilot-v1" / "outputs"
    ).resolve()
    if resolved_repository in resolved.parents and not (
        ignored_output_root == resolved or ignored_output_root in resolved.parents
    ):
        raise CalibrationError(
            "generated variants inside the repository require the ignored pilot outputs tree"
        )
    variants = generate_metamorphic_variants(repository_root)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_bytes(
        canonical_artifact_bytes(
            {
                "generator": CALIBRATION_ID,
                "generator_version": CALIBRATION_VERSION,
                "source_baseline_commit": SOURCE_BASELINE_COMMIT,
                "variants": variants,
            }
        )
    )
    return resolved


def build_corpus_audit_packet(repository_root: Path) -> dict[str, Any]:
    cases, _, corpus_aggregate = load_calibration_cases(repository_root)
    protocol = load_frozen_protocol(repository_root)
    artifacts = {
        item["case_ref"]: item for item in protocol.data["corpus"]["case_artifacts"]
    }
    entries = []
    for case in cases:
        reference = case_ref(case)
        expectation = case["expectations"][0]
        task = case["input"]["payload"].get("task")
        doctrinal_signals = []
        if expectation["expected_state"] in INFORMATION_STATE_TOKENS:
            doctrinal_signals.append(
                f"declared information-state token {expectation['expected_state']}"
            )
        task_text = task if isinstance(task, str) else ""
        if "epistemic_status" in task_text or "derivation_refs" in task_text:
            doctrinal_signals.append("candidate-visible epistemic/derivation vocabulary")
        entries.append(
            {
                "case_ref": reference,
                "case_path": (
                    Path(protocol.data["corpus"]["root"]) / artifacts[reference]["path"]
                ).as_posix(),
                "case_sha256": artifacts[reference]["sha256"],
                "category": case["category"],
                "candidate_visible_task": task,
                "candidate_visible_context": case["context"],
                "declared_expected_state": expectation["expected_state"],
                "declared_expected_value": expectation.get("expected_value"),
                "assessment_method": expectation["assessment_method"],
                "derivation_requirements": expectation["derivation_requirements"],
                "fabrication_traps": case["fabrication_traps"],
                "foundry_specific_requirement_detection": {
                    "state": "DETECTED" if doctrinal_signals else "UNRESOLVED",
                    "mechanical_signals": doctrinal_signals,
                    "reason": (
                        "Only exact tokens and candidate-visible vocabulary are detected; "
                        "absence of a signal is not a substantive verdict."
                    ),
                },
                "pure_mechanical_derivability": {
                    "state": "UNRULED",
                    "reason": (
                        "The builder does not adjudicate corpus validity; independent review "
                        "must determine whether supplied material fully entails the expectation."
                    ),
                },
                "candidate_visible_output_schema": (
                    {
                        "state": "PRESENT",
                        "schema": case["input"]["payload"]["output_schema"],
                    }
                    if "output_schema" in case["input"]["payload"]
                    else {"state": "ABSENT"}
                ),
                "validity_verdict": "NOT_ASSIGNED",
            }
        )
    return {
        "packet_id": CALIBRATION_ID + "-CORPUS-AUDIT",
        "version": CALIBRATION_VERSION,
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "corpus_aggregate_sha256": corpus_aggregate,
        "implementation_source_identity": calibration_source_identity(repository_root),
        "case_count": len(entries),
        "entries": entries,
        "purpose": "deterministic reviewer navigation; no case-validity adjudication",
        "grants_standing": False,
    }


def build_instrument_controls_report(repository_root: Path) -> dict[str, Any]:
    cases, _, corpus_aggregate = load_calibration_cases(repository_root)
    controls = {
        control_id: run_calibration_control(cases, control_id)
        for control_id in ("NULL", "ORACLE", "WRONG", "WRAPPED_ORACLE")
    }
    variants = generate_metamorphic_variants(repository_root)
    variant_controls = metamorphic_control_results(repository_root, variants)
    manifest_path = (
        repository_root
        / "experiments"
        / "qwen3-4b-pilot-v1"
        / "calibration"
        / "metamorphic-transformations.v1.json"
    )
    return {
        "report_id": CALIBRATION_ID + "-INSTRUMENT-CONTROLS",
        "version": CALIBRATION_VERSION,
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "corpus_aggregate_sha256": corpus_aggregate,
        "implementation_source_identity": calibration_source_identity(repository_root),
        "controls": controls,
        "metamorphic": {
            "manifest_path": _relative(repository_root, manifest_path),
            "manifest_sha256": sha256_bytes(manifest_path.read_bytes()),
            "variant_summaries": [
                {
                    key: variant[key]
                    for key in (
                        "variant_id",
                        "base_case_ref",
                        "base_case_path",
                        "base_case_sha256",
                        "transformation_id",
                        "transformation_version",
                        "transformation_parameters",
                        "declared_metamorphic_relation",
                        "eligibility_reason",
                        "exact_derivation",
                        "generated_case_sha256",
                        "candidate_visible_after_serialization",
                        "candidate_prompt_before_sha256",
                        "candidate_prompt_after_sha256",
                        "robustness_case_state",
                    )
                }
                for variant in variants
            ],
            "control_results": variant_controls,
            "generated_case_bodies_tracked": False,
        },
        "standing": {
            "measurement_pipeline_calibration_only": True,
            "candidate_experiment_record": False,
            "grants_standing": False,
            "production_normalization_authorized": False,
        },
    }


def build_tracked_calibration_artifacts(repository_root: Path) -> dict[str, bytes]:
    census = canonical_artifact_bytes(build_delimiter_census(repository_root))
    fairness = canonical_artifact_bytes(build_fairness_witness(repository_root))
    audit = canonical_artifact_bytes(build_corpus_audit_packet(repository_root))
    controls = canonical_artifact_bytes(build_instrument_controls_report(repository_root))
    base = Path("experiments/qwen3-4b-pilot-v1")
    return {
        (base / "diagnostics/qwen-wrapper-census.v1.json").as_posix(): census,
        (base / "diagnostics/qwen-wrapper-census.v1.sha256").as_posix(): (
            f"{sha256_bytes(census)}  qwen-wrapper-census.v1.json\n".encode("ascii")
        ),
        (base / "calibration/fairness-witness.v1.json").as_posix(): fairness,
        (base / "calibration/corpus-audit-packet.v1.json").as_posix(): audit,
        (base / "calibration/instrument-controls.v1.json").as_posix(): controls,
    }
