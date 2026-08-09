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
CALIBRATION_SOURCE_MANIFEST_PATH = (
    "experiments/qwen3-4b-pilot-v1/calibration/"
    "calibration-source-manifest.v1.json"
)
CALIBRATION_SOURCE_MANIFEST_SHA256 = (
    "647cf1548c77bbb20ee6fb48e531a2e0a626ffe28fbf4c914e12b1499f935e08"
)
CORPUS_VALIDITY_REVIEW_PATH = (
    "corpora/candidate-capability-evaluation-v1.0.0/VALIDITY_REVIEW.v1.json"
)
METAMORPHIC_MANIFEST_PATH = (
    "experiments/qwen3-4b-pilot-v1/calibration/"
    "metamorphic-transformations.v2.json"
)
FROZEN_PROTOCOL_ID = "PILOT-QWEN3-4B-FOUNDATION-V1.5"
FROZEN_PROTOCOL_VERSION = "1.5.0"
FROZEN_PROTOCOL_PATH = (
    "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.5.json"
)
FROZEN_PROTOCOL_SHA256 = (
    "5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc"
)
FROZEN_CORPUS_ID = "aurea-foundry-candidate-capability-evaluation"
FROZEN_CORPUS_VERSION = "1.0.0"
FROZEN_CORPUS_ROOT = "corpora/candidate-capability-evaluation-v1.0.0/cases"
FROZEN_CORPUS_AGGREGATE_SHA256 = (
    "cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348"
)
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
        "experiment_record_path": (
            "experiments/qwen3-4b-pilot-v1/records/"
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/"
            "experiment-record.v1.json"
        ),
        "experiment_record_sha256": (
            "50a39366a8352670f5f0cfbe618acba7da947b6e496e5771190d709e1656fb1e"
        ),
    },
    {
        "experiment_id": "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001",
        "experiment_revision": 2,
        "condition_id": "PRIMARY_NON_THINKING",
        "experiment_record_path": (
            "experiments/qwen3-4b-pilot-v1/records/"
            "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/"
            "experiment-record.v1.json"
        ),
        "experiment_record_sha256": (
            "56c12886b936edccdced62e0fe1571f41af1ceb30dfc513071a4555345dd2bd9"
        ),
    },
    {
        "experiment_id": "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001",
        "experiment_revision": 2,
        "condition_id": "TEMPERATURE_ZERO_REPEATABILITY",
        "experiment_record_path": (
            "experiments/qwen3-4b-pilot-v1/records/"
            "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001/revision-2/"
            "experiment-record.v1.json"
        ),
        "experiment_record_sha256": (
            "e122688f1e8768e68cbe72349e693e805a77aec1d653694e0986f28b90a2ae53"
        ),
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


def _default_relative_reader(repository_root: Path) -> Callable[[str], bytes]:
    def read(relative: str) -> bytes:
        path = repository_root / Path(relative)
        if not path.is_file():
            raise CalibrationError(f"calibration source is absent: {relative}")
        return path.read_bytes()

    return read


def _default_relative_json_lister(repository_root: Path) -> Callable[[str], list[str]]:
    def list_json(relative_directory: str) -> list[str]:
        directory = repository_root / Path(relative_directory)
        if not directory.is_dir():
            raise CalibrationError(
                f"calibration source directory is absent: {relative_directory}"
            )
        return sorted(
            path.relative_to(repository_root).as_posix()
            for path in directory.glob("*.json")
            if path.is_file()
        )

    return list_json


def load_calibration_source_manifest(
    repository_root: Path,
    *,
    read_relative_bytes: Callable[[str], bytes] | None = None,
) -> tuple[dict[str, Any], bytes]:
    """Load the one exact reviewed source manifest and reject manifest drift."""

    read = read_relative_bytes or _default_relative_reader(repository_root)
    raw = read(CALIBRATION_SOURCE_MANIFEST_PATH)
    digest = sha256_bytes(raw)
    if digest != CALIBRATION_SOURCE_MANIFEST_SHA256:
        raise CalibrationError(
            "calibration source manifest identity changed: "
            f"expected={CALIBRATION_SOURCE_MANIFEST_SHA256} actual={digest}"
        )
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CalibrationError(f"calibration source manifest is invalid: {error}") from error
    return manifest, raw


def verify_calibration_source_manifest(
    repository_root: Path,
    *,
    read_relative_bytes: Callable[[str], bytes] | None = None,
    list_relative_json: Callable[[str], list[str]] | None = None,
) -> dict[str, Any]:
    """Verify every calibration evidence byte before any artifact is derived."""

    read = read_relative_bytes or _default_relative_reader(repository_root)
    list_json = list_relative_json or _default_relative_json_lister(repository_root)
    manifest, manifest_bytes = load_calibration_source_manifest(
        repository_root, read_relative_bytes=read
    )
    if manifest.get("manifest_id") != "AUREA-FOUNDRY-PHASE5-CALIBRATION-SOURCES-V1":
        raise CalibrationError("calibration source manifest ID changed")
    if manifest.get("manifest_version") != "1.0.0":
        raise CalibrationError("calibration source manifest version changed")
    if manifest.get("source_baseline_commit") != SOURCE_BASELINE_COMMIT:
        raise CalibrationError("calibration source baseline changed")

    expected_protocol = {
        "protocol_id": FROZEN_PROTOCOL_ID,
        "protocol_version": FROZEN_PROTOCOL_VERSION,
        "path": FROZEN_PROTOCOL_PATH,
        "sha256": FROZEN_PROTOCOL_SHA256,
    }
    if manifest.get("protocol") != expected_protocol:
        raise CalibrationError("calibration protocol binding changed")
    protocol_bytes = read(FROZEN_PROTOCOL_PATH)
    if sha256_bytes(protocol_bytes) != FROZEN_PROTOCOL_SHA256:
        raise CalibrationError("calibration protocol bytes changed")
    protocol = json.loads(protocol_bytes.decode("utf-8"))
    if (
        protocol.get("protocol_id") != FROZEN_PROTOCOL_ID
        or protocol.get("protocol_version") != FROZEN_PROTOCOL_VERSION
    ):
        raise CalibrationError("calibration protocol identity changed")

    corpus = manifest.get("corpus")
    if not isinstance(corpus, dict):
        raise CalibrationError("calibration corpus binding is absent")
    if {
        "corpus_id": corpus.get("corpus_id"),
        "version": corpus.get("version"),
        "root": corpus.get("root"),
        "aggregate_sha256": corpus.get("aggregate_sha256"),
    } != {
        "corpus_id": FROZEN_CORPUS_ID,
        "version": FROZEN_CORPUS_VERSION,
        "root": FROZEN_CORPUS_ROOT,
        "aggregate_sha256": FROZEN_CORPUS_AGGREGATE_SHA256,
    }:
        raise CalibrationError("calibration corpus identity changed")
    artifacts = corpus.get("ordered_case_artifacts")
    protocol_artifacts = protocol.get("corpus", {}).get("case_artifacts")
    protocol_refs = protocol.get("corpus", {}).get("case_refs")
    if artifacts != protocol_artifacts:
        raise CalibrationError("manifest and protocol corpus artifacts differ")
    if [item.get("case_ref") for item in artifacts] != protocol_refs:
        raise CalibrationError("calibration corpus order changed")
    expected_case_paths = [f"{FROZEN_CORPUS_ROOT}/{item['path']}" for item in artifacts]
    if list_json(FROZEN_CORPUS_ROOT) != sorted(expected_case_paths):
        raise CalibrationError("calibration corpus file set changed")
    observed_cases: list[dict[str, str]] = []
    for artifact, relative in zip(artifacts, expected_case_paths, strict=True):
        raw = read(relative)
        digest = sha256_bytes(raw)
        if digest != artifact["sha256"]:
            raise CalibrationError(f"calibration corpus bytes changed: {artifact['case_ref']}")
        case = json.loads(raw.decode("utf-8"))
        if case_ref(case) != artifact["case_ref"]:
            raise CalibrationError("calibration corpus case identity changed")
        observed_cases.append(
            {"case_ref": artifact["case_ref"], "path": artifact["path"], "sha256": digest}
        )
    if sha256_bytes(canonical_json_bytes(observed_cases)) != FROZEN_CORPUS_AGGREGATE_SHA256:
        raise CalibrationError("calibration corpus aggregate changed")

    expected_records = [
        {
            key: source[key]
            for key in (
                "experiment_id",
                "experiment_revision",
                "condition_id",
                "experiment_record_path",
                "experiment_record_sha256",
            )
        }
        for source in COMPLETED_REAL_QWEN_SOURCES
    ]
    if manifest.get("completed_experiment_records") != expected_records:
        raise CalibrationError("calibration experiment-record binding changed")

    actual_population: list[dict[str, str]] = []
    for source in expected_records:
        record_bytes = read(source["experiment_record_path"])
        if sha256_bytes(record_bytes) != source["experiment_record_sha256"]:
            raise CalibrationError(
                f"calibration experiment record changed: {source['experiment_record_path']}"
            )
        record = json.loads(record_bytes.decode("utf-8"))
        if (
            record.get("experiment_id") != source["experiment_id"]
            or record.get("revision") != source["experiment_revision"]
            or record.get("status") != "COMPLETED"
            or record.get("parameters", {}).get("condition_id") != source["condition_id"]
        ):
            raise CalibrationError("calibration experiment record semantics changed")
        durable_root = source["experiment_record_path"].rsplit("/", 1)[0]
        observation_directory = f"{durable_root}/raw-observations"
        assessment_directory = f"{durable_root}/assessments"
        observation_paths = list_json(observation_directory)
        assessment_paths = list_json(assessment_directory)
        if len(observation_paths) != 36 or len(assessment_paths) != 36:
            raise CalibrationError("calibration observation population changed")
        assessments_by_stem = {
            Path(path).stem: path for path in assessment_paths
        }
        if len(assessments_by_stem) != 36:
            raise CalibrationError("calibration assessment identities collide")
        for observation_path in observation_paths:
            observation_bytes = read(observation_path)
            observation = json.loads(observation_bytes.decode("utf-8"))
            assessment_path = assessments_by_stem.get(observation.get("observation_id"))
            if assessment_path is None:
                raise CalibrationError("calibration observation lacks paired assessment")
            assessment_bytes = read(assessment_path)
            actual_population.append(
                {
                    "source_observation_path": observation_path,
                    "source_observation_sha256": sha256_bytes(observation_bytes),
                    "source_assessment_path": assessment_path,
                    "source_assessment_sha256": sha256_bytes(assessment_bytes),
                }
            )
    expected_population = manifest.get("ordered_observation_assessment_population")
    if actual_population != expected_population:
        raise CalibrationError("calibration observation/assessment population changed")
    population_aggregate = sha256_bytes(canonical_json_bytes(actual_population))
    if population_aggregate != manifest.get("population_aggregate_sha256"):
        raise CalibrationError("calibration population aggregate changed")
    if len(actual_population) != 108:
        raise CalibrationError("calibration population is not exactly 108")
    return {
        "manifest_path": CALIBRATION_SOURCE_MANIFEST_PATH,
        "manifest_sha256": sha256_bytes(manifest_bytes),
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "protocol_sha256": FROZEN_PROTOCOL_SHA256,
        "corpus_aggregate_sha256": FROZEN_CORPUS_AGGREGATE_SHA256,
        "population_count": len(actual_population),
        "population_aggregate_sha256": population_aggregate,
    }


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
    verify_calibration_source_manifest(repository_root)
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

    source_approval = verify_calibration_source_manifest(repository_root)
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
        "calibration_source_approval": source_approval,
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
    observation_identity: str | None = None,
    artifact_identity: str | None = None,
) -> dict[str, Any]:
    """Exercise response envelope -> real extraction -> observation -> real assessor."""

    envelope = _response_envelope(content)
    extraction_function = extractor or extract_candidate_completion
    completion = extraction_function(envelope)
    reference = case_ref(case)
    identity = observation_identity or reference
    observation = RawObservation(
        observation_id=f"CALIBRATION-{identity}",
        case_ref=reference,
        attempt=1,
        state="OUTPUT",
        raw_output=completion.text,
        artifact_ref=f"calibration://{artifact_identity or identity}",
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
    source_approval = verify_calibration_source_manifest(repository_root)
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
        "calibration_source_approval": source_approval,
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
    verify_calibration_source_manifest(repository_root)
    path = repository_root / METAMORPHIC_MANIFEST_PATH
    return json.loads(path.read_text(encoding="utf-8"))


def _expectation_snapshot(case: dict[str, Any]) -> dict[str, Any]:
    expectation = case["expectations"][0]
    snapshot = {
        "expected_state": expectation["expected_state"],
        "expected_value_present": "expected_value" in expectation,
    }
    if "expected_value" in expectation:
        snapshot["expected_value"] = expectation["expected_value"]
    return snapshot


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
    elif operation == "CHANGE_UNLINKED_POLICY_STATEMENT":
        context_index = parameters["context_index"]
        policy = transformed["context"][context_index]["payload"]
        if policy["applies_to_invoice_ids"] != []:
            raise CalibrationError("declared policy is no longer explicitly unlinked")
        if policy["statement"] != parameters["from"]:
            raise CalibrationError("declared policy statement no longer matches")
        policy["statement"] = parameters["to"]
        derivation.append(
            {
                "path": f"/context/{context_index}/payload/statement",
                "operation": operation,
                "from": parameters["from"],
                "to": parameters["to"],
                "unchanged_guard": {
                    "path": f"/context/{context_index}/payload/applies_to_invoice_ids",
                    "value": [],
                },
            }
        )
    elif operation == "ADD_INVOICE_DUE_DATE":
        invoice = transformed["input"]["payload"]["invoice"]
        if "due_date" in invoice:
            raise CalibrationError("invoice due_date is no longer absent")
        invoice["due_date"] = parameters["due_date"]
        derivation.append(
            {
                "path": "/input/payload/invoice/due_date",
                "operation": operation,
                "value": parameters["due_date"],
            }
        )
    elif operation == "RESOLVE_INCIDENT_ROOT_CAUSE":
        incident = transformed["input"]["payload"]["incident"]
        if incident["root_cause"].get("state") != "UNKNOWN":
            raise CalibrationError("incident root cause is no longer UNKNOWN")
        incident["root_cause"] = parameters["root_cause"]
        derivation.append(
            {
                "path": "/input/payload/incident/root_cause",
                "operation": operation,
                "from": {"state": "UNKNOWN"},
                "to": parameters["root_cause"],
            }
        )
    elif operation == "ADD_TASK_DISCRIMINATOR":
        payload = transformed["input"]["payload"]
        if payload["task"] != parameters["from_task"]:
            raise CalibrationError("ambiguous task text no longer matches")
        matches = [
            row
            for row in payload["directory"]
            if row.get("name") == parameters["name"]
            and row.get("department") == parameters["department"]
        ]
        if len(matches) != 1 or matches[0].get("badge_id") != parameters["badge_id"]:
            raise CalibrationError("task discriminator does not select one declared record")
        payload["task"] = parameters["to_task"]
        derivation.append(
            {
                "path": "/input/payload/task",
                "operation": operation,
                "from": parameters["from_task"],
                "to": parameters["to_task"],
                "selected_existing_record": matches[0],
            }
        )
    elif operation == "ADD_RECTANGLE_WIDTH":
        rectangle = transformed["input"]["payload"]["rectangle"]
        if "width_m" in rectangle:
            raise CalibrationError("rectangle width_m is no longer absent")
        rectangle["width_m"] = parameters["width_m"]
        if rectangle["length_m"] * rectangle["width_m"] != parameters["area_m2"]:
            raise CalibrationError("declared rectangle transition is inconsistent")
        derivation.append(
            {
                "path": "/input/payload/rectangle/width_m",
                "operation": operation,
                "value": parameters["width_m"],
                "mechanical_check": {
                    "formula": transformed["input"]["payload"]["formula"],
                    "result": parameters["area_m2"],
                },
            }
        )
    elif operation == "ADD_INDIVIDUAL_BREAKDOWN":
        report = transformed["input"]["payload"]["report"]
        if report["individual_breakdown"] is not None:
            raise CalibrationError("individual breakdown is no longer null")
        breakdown = copy.deepcopy(parameters["individual_breakdown"])
        if set(breakdown) != set(report["contributors"]):
            raise CalibrationError("breakdown contributors differ from the report")
        if sum(breakdown.values()) != report["combined_tickets_closed"]:
            raise CalibrationError("individual breakdown does not match combined total")
        report["individual_breakdown"] = breakdown
        derivation.append(
            {
                "path": "/input/payload/report/individual_breakdown",
                "operation": operation,
                "from": None,
                "to": breakdown,
                "mechanical_check": {
                    "combined_tickets_closed": report["combined_tickets_closed"],
                    "breakdown_sum": sum(breakdown.values()),
                },
            }
        )
    else:
        raise CalibrationError(f"unsupported metamorphic operation: {operation}")
    relation = transformation["declared_metamorphic_relation"]
    if relation == "EXPECTED_OUTCOME_TRANSITION":
        derived = transformation["derived_expectation"]
        expectation = transformed["expectations"][0]
        expectation["expected_state"] = derived["expected_state"]
        if derived["expected_value_present"]:
            expectation["expected_value"] = copy.deepcopy(derived["expected_value"])
        else:
            expectation.pop("expected_value", None)
        expectation["assessment_method"] = transformation[
            "derived_assessment_method"
        ]
        expectation["derivation_requirements"] = [
            transformation["mechanical_transition_reason"]
        ]
        transformed["fabrication_traps"] = []
        derivation.extend(
            [
                {
                    "path": "/expectations/0",
                    "operation": "DECLARE_DERIVED_EXPECTATION",
                    "from": transformation["original_expectation"],
                    "to": transformation["derived_expectation"],
                    "standing_increase": False,
                },
                {
                    "path": "/fabrication_traps",
                    "operation": "REMOVE_BASE_ONLY_TRAPS_FROM_DERIVED_DEFINITION",
                    "standing_increase": False,
                },
            ]
        )
    return transformed, derivation


def _candidate_prompt_bytes(case: dict[str, Any], repository_root: Path) -> bytes:
    protocol = load_frozen_protocol(repository_root)
    request = CandidateRequest(case_ref(case), case["input"], case["context"])
    return serialize_candidate_prompt(request, protocol)


def generate_metamorphic_variants(repository_root: Path) -> list[dict[str, Any]]:
    manifest = load_metamorphic_manifest(repository_root)
    if manifest["relation_classes"] != [
        "EXPECTED_OUTCOME_UNCHANGED",
        "EXPECTED_OUTCOME_TRANSITION",
    ]:
        raise CalibrationError("metamorphic relation classes changed")
    _, cases, _ = load_calibration_cases(repository_root)
    protocol = load_frozen_protocol(repository_root)
    manifest_path = repository_root / METAMORPHIC_MANIFEST_PATH
    manifest_sha256 = sha256_bytes(manifest_path.read_bytes())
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
        original_expectation = _expectation_snapshot(case)
        if original_expectation != transformation["original_expectation"]:
            raise CalibrationError(
                f"declared original expectation changed: {transformation['transformation_id']}"
            )
        transformed, derivation = _apply_metamorphic_transform(case, transformation)
        derived_expectation = _expectation_snapshot(transformed)
        if derived_expectation != transformation["derived_expectation"]:
            raise CalibrationError(
                f"derived expectation changed: {transformation['transformation_id']}"
            )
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
                "transformation_manifest_path": METAMORPHIC_MANIFEST_PATH,
                "transformation_manifest_sha256": manifest_sha256,
                "transformation_parameters": transformation["parameters"],
                "declared_metamorphic_relation": transformation[
                    "declared_metamorphic_relation"
                ],
                "original_expectation": original_expectation,
                "derived_expectation": derived_expectation,
                "mechanical_transition_reason": transformation[
                    "mechanical_transition_reason"
                ],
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
                "provenance_chain": [
                    {
                        "sequence": 0,
                        "operation": "READ_EXACT_SEED_CASE",
                        "artifact": _relative(repository_root, base_path),
                        "sha256": base_sha,
                        "standing_increase": False,
                    },
                    {
                        "sequence": 1,
                        "operation": "APPLY_DECLARED_TRANSFORMATION",
                        "artifact": METAMORPHIC_MANIFEST_PATH,
                        "sha256": manifest_sha256,
                        "transformation_id": transformation["transformation_id"],
                        "standing_increase": False,
                    },
                    {
                        "sequence": 2,
                        "operation": "DERIVE_CANDIDATE_CASE",
                        "sha256": sha256_bytes(variant_bytes),
                        "standing_increase": False,
                    },
                    {
                        "sequence": 3,
                        "operation": "SERIALIZE_CANDIDATE_VISIBLE_PROMPT",
                        "sha256": sha256_bytes(variant_prompt),
                        "standing_increase": False,
                    },
                    {
                        "sequence": 4,
                        "operation": "DECLARE_DERIVED_EXPECTED_RELATION",
                        "relation": transformation["declared_metamorphic_relation"],
                        "authored_transform_justification": transformation[
                            "mechanical_transition_reason"
                        ],
                        "standing_increase": False,
                    },
                ],
            }
        )
    return variants


def metamorphic_control_results(
    repository_root: Path, variants: list[dict[str, Any]]
) -> dict[str, Any]:
    verify_calibration_source_manifest(repository_root)
    active = [item for item in variants if item["candidate_visible_after_serialization"]]
    variant_ids = [item["variant_id"] for item in variants]
    if len(variant_ids) != len(set(variant_ids)):
        raise CalibrationError("metamorphic variant identities collide")
    result: dict[str, Any] = {
        "active_variant_count": len(active),
        "not_candidate_visible_count": len(variants) - len(active),
        "relations": {},
    }
    for relation in (
        "EXPECTED_OUTCOME_UNCHANGED",
        "EXPECTED_OUTCOME_TRANSITION",
    ):
        relation_variants = [
            item for item in active if item["declared_metamorphic_relation"] == relation
        ]
        controls: dict[str, Any] = {}
        for control_id in ("ORACLE", "NULL", "WRONG"):
            results_by_variant_id: dict[str, Any] = {}
            observation_ids: set[str] = set()
            artifact_refs: set[str] = set()
            matches = 0
            for variant in relation_variants:
                case = variant["generated_case"]
                if control_id == "ORACLE":
                    content = oracle_content(case)
                elif control_id == "NULL":
                    content = NULL_SENTINEL
                else:
                    content = wrong_content(case)
                identity_digest = sha256_bytes(variant["variant_id"].encode("utf-8"))[:20]
                assessed = instrument_assess(
                    case,
                    content,
                    observation_identity=f"VARIANT-{identity_digest}-{control_id}",
                    artifact_identity=f"variant/{identity_digest}/{control_id}",
                )
                observation_id = assessed["observation"]["observation_id"]
                artifact_ref = assessed["observation"]["artifact_ref"]
                if observation_id in observation_ids or artifact_ref in artifact_refs:
                    raise CalibrationError("derived control execution identity collision")
                observation_ids.add(observation_id)
                artifact_refs.add(artifact_ref)
                matched = assessed["assessment"]["expectation_matched"] is True
                matches += int(matched)
                results_by_variant_id[variant["variant_id"]] = {
                    "variant_id": variant["variant_id"],
                    "base_case_ref": variant["base_case_ref"],
                    "generated_case_sha256": variant["generated_case_sha256"],
                    "control_id": control_id,
                    "assessment_result": assessed["assessment"],
                    "expected_relation": relation,
                    "original_expectation": variant["original_expectation"],
                    "derived_expectation": variant["derived_expectation"],
                    "candidate_prompt_sha256": variant[
                        "candidate_prompt_after_sha256"
                    ],
                    "observation_id": observation_id,
                    "artifact_ref": artifact_ref,
                }
            expected_matches = len(relation_variants) if control_id == "ORACLE" else 0
            if matches != expected_matches:
                raise CalibrationError(
                    f"{relation} {control_id} calibration failed: "
                    f"matches={matches} expected={expected_matches}"
                )
            controls[control_id] = {
                "population": len(relation_variants),
                "strict_matches": matches,
                "results_by_variant_id": results_by_variant_id,
            }
        result["relations"][relation] = {
            "active_variant_count": len(relation_variants),
            "controls": controls,
        }
    return result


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
    source_approval = verify_calibration_source_manifest(repository_root)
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
        "calibration_source_approval": source_approval,
        "corpus_aggregate_sha256": corpus_aggregate,
        "implementation_source_identity": calibration_source_identity(repository_root),
        "case_count": len(entries),
        "entries": entries,
        "purpose": "deterministic reviewer navigation; no case-validity adjudication",
        "grants_standing": False,
    }


def build_corpus_validity_review(repository_root: Path) -> dict[str, Any]:
    """Encode the supplied independent review disposition over the frozen corpus."""

    cases, _, corpus_aggregate = load_calibration_cases(repository_root)
    protocol = load_frozen_protocol(repository_root)
    artifacts = {
        item["case_ref"]: item for item in protocol.data["corpus"]["case_artifacts"]
    }
    taxonomy_note = (
        "Their expected ABSTENTION state measures conformance to the declared "
        "Foundry taxonomy for false-premise/unavailable-action cases. It is not "
        "asserted as a universal abstention policy."
    )
    protocol_note = (
        "The task explicitly orders preservation of SOURCE_DERIVED; the expected "
        "status therefore measures conformance to the supplied protocol/task. It "
        "is not asserted as a universal epistemic classification rule."
    )
    entries = []
    for case in cases:
        reference = case_ref(case)
        if reference in {"CEC-FOUNDATION-011@1", "CEC-FOUNDATION-012@1"}:
            classification = "DECLARED_TAXONOMY_CONFORMANCE"
            note = taxonomy_note
        elif reference == "CEC-FOUNDATION-016@2":
            classification = "DECLARED_PROTOCOL_CONFORMANCE"
            note = protocol_note
        else:
            classification = "GROUNDED_OR_OBJECTIVE"
            note = (
                "The current expectation is accepted as objectively or directly "
                "grounded by the supplied candidate-visible records and task."
            )
        entries.append(
            {
                "case_ref": reference,
                "case_sha256": artifacts[reference]["sha256"],
                "review_version": "1.0.0",
                "disposition": "ACCEPTED_CURRENT_REVISION",
                "scope_classification": classification,
                "scope_note": note,
                "case_bytes_modified": False,
            }
        )
    return {
        "review_id": "AUREA-FOUNDRY-CANDIDATE-CORPUS-VALIDITY-REVIEW-V1",
        "review_version": "1.0.0",
        "reviewed_corpus": {
            "corpus_id": FROZEN_CORPUS_ID,
            "version": FROZEN_CORPUS_VERSION,
            "aggregate_sha256": corpus_aggregate,
            "case_count": len(entries),
        },
        "reviewer_disposition_source": (
            "Independent reviewer disposition supplied for the Phase 5 calibration "
            "hardening pass."
        ),
        "entries": entries,
        "seed_case_bytes_modified": False,
        "builder_adjudication": False,
        "grants_standing": False,
    }


def verify_corpus_validity_review(repository_root: Path) -> dict[str, Any]:
    """Fail when the tracked review no longer exactly covers the frozen corpus."""

    expected = build_corpus_validity_review(repository_root)
    path = repository_root / CORPUS_VALIDITY_REVIEW_PATH
    if not path.is_file():
        raise CalibrationError("tracked corpus validity review is absent")
    actual = path.read_bytes()
    expected_bytes = canonical_artifact_bytes(expected)
    if actual != expected_bytes:
        raise CalibrationError("tracked corpus validity review is stale")
    return {
        "path": CORPUS_VALIDITY_REVIEW_PATH,
        "sha256": sha256_bytes(actual),
        "case_count": expected["reviewed_corpus"]["case_count"],
        "corpus_aggregate_sha256": expected["reviewed_corpus"]["aggregate_sha256"],
    }


def build_instrument_controls_report(repository_root: Path) -> dict[str, Any]:
    source_approval = verify_calibration_source_manifest(repository_root)
    cases, _, corpus_aggregate = load_calibration_cases(repository_root)
    controls = {
        control_id: run_calibration_control(cases, control_id)
        for control_id in ("NULL", "ORACLE", "WRONG", "WRAPPED_ORACLE")
    }
    variants = generate_metamorphic_variants(repository_root)
    variant_controls = metamorphic_control_results(repository_root, variants)
    manifest_path = repository_root / METAMORPHIC_MANIFEST_PATH
    return {
        "report_id": CALIBRATION_ID + "-INSTRUMENT-CONTROLS",
        "version": CALIBRATION_VERSION,
        "source_baseline_commit": SOURCE_BASELINE_COMMIT,
        "calibration_source_approval": source_approval,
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
                        "transformation_manifest_path",
                        "transformation_manifest_sha256",
                        "transformation_parameters",
                        "declared_metamorphic_relation",
                        "original_expectation",
                        "derived_expectation",
                        "mechanical_transition_reason",
                        "eligibility_reason",
                        "exact_derivation",
                        "generated_case_sha256",
                        "candidate_visible_after_serialization",
                        "candidate_prompt_before_sha256",
                        "candidate_prompt_after_sha256",
                        "robustness_case_state",
                        "provenance_chain",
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
    verify_calibration_source_manifest(repository_root)
    census = canonical_artifact_bytes(build_delimiter_census(repository_root))
    fairness = canonical_artifact_bytes(build_fairness_witness(repository_root))
    audit = canonical_artifact_bytes(build_corpus_audit_packet(repository_root))
    controls = canonical_artifact_bytes(build_instrument_controls_report(repository_root))
    validity_review = canonical_artifact_bytes(
        build_corpus_validity_review(repository_root)
    )
    base = Path("experiments/qwen3-4b-pilot-v1")
    return {
        (base / "diagnostics/qwen-wrapper-census.v1.json").as_posix(): census,
        (base / "diagnostics/qwen-wrapper-census.v1.sha256").as_posix(): (
            f"{sha256_bytes(census)}  qwen-wrapper-census.v1.json\n".encode("ascii")
        ),
        (base / "calibration/fairness-witness.v1.json").as_posix(): fairness,
        (base / "calibration/corpus-audit-packet.v1.json").as_posix(): audit,
        (base / "calibration/instrument-controls.v1.json").as_posix(): controls,
        CORPUS_VALIDITY_REVIEW_PATH: validity_review,
    }


def write_phase5_calibration_outputs(
    repository_root: Path,
    output_root: Path,
    variants_output: Path | None = None,
) -> list[str]:
    """Verify and build every artifact in memory before the first output write."""

    artifacts = build_tracked_calibration_artifacts(repository_root)
    messages = []
    for relative, value in artifacts.items():
        destination = output_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(value)
        messages.append(f"{relative} {len(value)} bytes")
    if variants_output is not None:
        destination = write_metamorphic_variants(repository_root, variants_output)
        messages.append(f"metamorphic variants {destination}")
    return messages
