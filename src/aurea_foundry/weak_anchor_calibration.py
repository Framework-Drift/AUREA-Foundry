"""No-inference incorporation of accepted weak-anchor revision-1 evidence."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from .calibration import (
    CLASSIFICATIONS,
    EXACT_QWEN_EMPTY_THINK_WRAPPER,
    CalibrationError,
    _diagnostic_classification,
    _raw_observation_from_mapping,
    canonical_artifact_bytes,
    decompose_observed_wrapper,
    generate_metamorphic_variants,
)
from .harness import Assessment
from .real_model_pilot import PilotDeterministicAssessor, case_ref


WEAK_CALIBRATION_ID = "AUREA-FOUNDRY-WEAK-ANCHOR-POST-RUN-CALIBRATION-V2"
WEAK_CALIBRATION_VERSION = "2.0.0"
SOURCE_MANIFEST_ID = "AUREA-FOUNDRY-WEAK-ANCHOR-POST-RUN-CALIBRATION-V1-SOURCES"
SOURCE_MANIFEST_VERSION = "1.0.0"
ACCEPTED_HISTORY_COMMIT = "93299fe85974b2f68153de8c14f3d484b8eb49a0"
SOURCE_MANIFEST_PATH = (
    "experiments/qwen3-0.6b-weak-anchor-v1/calibration/"
    "post-run-calibration-source-manifest.v1.json"
)
SOURCE_MANIFEST_SHA256 = "62d1a83c60e6c25e6f4f693ddc49b0faecb209599dd2d97ffc34a3782bc994d4"
WEAK_PROTOCOL_PATH = (
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
    "weak-anchor-production-protocol.v1.2.json"
)
WEAK_PROTOCOL_SIDECAR_PATH = WEAK_PROTOCOL_PATH.removesuffix(".json") + ".sha256"
WEAK_PROTOCOL_SHA256 = "58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61"
WEAK_RECORD_PATH = (
    "experiments/qwen3-0.6b-weak-anchor-v1/records/"
    "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001/revision-1/experiment-record.v1.json"
)
WEAK_RECORD_ROOT = WEAK_RECORD_PATH.rsplit("/", 1)[0]
METAMORPHIC_MANIFEST_PATH = (
    "experiments/qwen3-4b-pilot-v1/calibration/metamorphic-transformations.v2.json"
)
FOUR_B_SOURCE_MANIFEST_PATH = (
    "experiments/qwen3-4b-pilot-v1/calibration/calibration-source-manifest.v1.json"
)
FOUR_B_CENSUS_PATH = (
    "experiments/qwen3-4b-pilot-v1/diagnostics/qwen-wrapper-census.v1.json"
)
FOUR_B_CONTROLS_PATH = (
    "experiments/qwen3-4b-pilot-v1/calibration/instrument-controls.v1.json"
)
CORPUS_ROOT = "corpora/candidate-capability-evaluation-v1.0.0/cases"
DERIVATION_NOTE = re.compile(r"execution_ref=(.+); base_case=(.+)")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _reader(repository_root: Path) -> Callable[[str], bytes]:
    def read(relative: str) -> bytes:
        path = repository_root / relative
        if not path.is_file():
            raise CalibrationError(f"weak calibration source is absent: {relative}")
        return path.read_bytes()

    return read


def _listed(repository_root: Path, relative: str) -> list[str]:
    directory = repository_root / relative
    if not directory.is_dir():
        raise CalibrationError(f"weak calibration directory is absent: {relative}")
    return sorted(path.relative_to(repository_root).as_posix() for path in directory.glob("*.json"))


def build_weak_source_manifest(repository_root: Path) -> dict[str, Any]:
    """Build the exact source manifest; this function does not write it."""

    read = _reader(repository_root)
    record = json.loads(read(WEAK_RECORD_PATH).decode("utf-8"))
    protocol = json.loads(read(WEAK_PROTOCOL_PATH).decode("utf-8"))
    variants = [
        item
        for item in generate_metamorphic_variants(repository_root)
        if item["candidate_visible_after_serialization"]
    ]
    if len(variants) != 9:
        raise CalibrationError("weak calibration active metamorphic population changed")
    observation_paths = _listed(repository_root, f"{WEAK_RECORD_ROOT}/raw-observations")
    assessment_paths = _listed(repository_root, f"{WEAK_RECORD_ROOT}/assessments")
    derivation_paths = _listed(repository_root, f"{WEAK_RECORD_ROOT}/derivations")
    if not (len(observation_paths) == len(assessment_paths) == len(derivation_paths) == 54):
        raise CalibrationError("weak calibration evidence directory population changed")
    observation_stems = {Path(path).stem for path in observation_paths}
    if {Path(path).stem for path in assessment_paths} != observation_stems:
        raise CalibrationError("weak calibration assessment population substituted")
    if {Path(path).stem.replace("DERIV-", "OBS-", 1) for path in derivation_paths} != observation_stems:
        raise CalibrationError("weak calibration derivation population substituted")
    ordered_population = []
    for observation_path in observation_paths:
        stem = Path(observation_path).stem
        assessment_path = f"{WEAK_RECORD_ROOT}/assessments/{stem}.json"
        derivation_path = f"{WEAK_RECORD_ROOT}/derivations/{stem.replace('OBS-', 'DERIV-', 1)}.json"
        ordered_population.append(
            {
                "observation_path": observation_path,
                "observation_sha256": sha256_bytes(read(observation_path)),
                "assessment_path": assessment_path,
                "assessment_sha256": sha256_bytes(read(assessment_path)),
                "derivation_path": derivation_path,
                "derivation_sha256": sha256_bytes(read(derivation_path)),
            }
        )
    case_artifacts = []
    for item in protocol["corpus"]["case_artifacts"]:
        relative = f"{CORPUS_ROOT}/{item['path']}"
        case_artifacts.append(
            {"case_ref": item["case_ref"], "path": relative, "sha256": sha256_bytes(read(relative))}
        )
    if len(case_artifacts) != 18 or _listed(repository_root, CORPUS_ROOT) != sorted(item["path"] for item in case_artifacts):
        raise CalibrationError("weak calibration seed-case population changed")
    reused = []
    for relative in (
        FOUR_B_SOURCE_MANIFEST_PATH,
        FOUR_B_CENSUS_PATH,
        FOUR_B_CONTROLS_PATH,
        METAMORPHIC_MANIFEST_PATH,
    ):
        reused.append({"path": relative, "sha256": sha256_bytes(read(relative))})
    variant_identities = [
        {
            "variant_id": item["variant_id"],
            "base_case_ref": item["base_case_ref"],
            "relation": item["declared_metamorphic_relation"],
            "generated_case_sha256": item["generated_case_sha256"],
            "candidate_prompt_sha256": item["candidate_prompt_after_sha256"],
        }
        for item in variants
    ]
    return {
        "manifest_id": SOURCE_MANIFEST_ID,
        "manifest_version": SOURCE_MANIFEST_VERSION,
        "accepted_history_source_commit": ACCEPTED_HISTORY_COMMIT,
        "accepted_history_source_role": "INTEGRITY_AND_PROVENANCE_NOT_EPISTEMIC_AUTHORITY",
        "protocol": {
            "protocol_id": protocol["protocol_id"],
            "protocol_version": protocol["protocol_version"],
            "path": WEAK_PROTOCOL_PATH,
            "sha256": sha256_bytes(read(WEAK_PROTOCOL_PATH)),
            "sidecar_path": WEAK_PROTOCOL_SIDECAR_PATH,
            "sidecar_sha256": sha256_bytes(read(WEAK_PROTOCOL_SIDECAR_PATH)),
        },
        "experiment_record": {
            "experiment_id": record["experiment_id"],
            "revision": record["revision"],
            "path": WEAK_RECORD_PATH,
            "sha256": sha256_bytes(read(WEAK_RECORD_PATH)),
        },
        "ordered_case_artifacts": case_artifacts,
        "ordered_active_metamorphic_identities": variant_identities,
        "ordered_observation_assessment_derivation_population": ordered_population,
        "reused_calibration_artifacts": reused,
        "aggregates": {
            "cases_sha256": sha256_bytes(canonical_artifact_bytes(case_artifacts)),
            "variants_sha256": sha256_bytes(canonical_artifact_bytes(variant_identities)),
            "population_sha256": sha256_bytes(canonical_artifact_bytes(ordered_population)),
            "reused_artifacts_sha256": sha256_bytes(canonical_artifact_bytes(reused)),
        },
        "verification_policy": {
            "missing_changed_added_reordered_or_substituted_sources_fail_closed": True,
            "history_mutation_authorized": False,
            "production_normalization_authorized": False,
        },
        "standing": {"grants_standing": False, "supersedes_experiment_history": False},
    }


def verify_weak_source_manifest(
    repository_root: Path,
    *,
    manifest_bytes: bytes | None = None,
    read_relative: Callable[[str], bytes] | None = None,
) -> dict[str, Any]:
    """Fail closed unless every accepted weak/calibration source is exact and ordered."""

    read = read_relative or _reader(repository_root)
    raw = manifest_bytes if manifest_bytes is not None else read(SOURCE_MANIFEST_PATH)
    if manifest_bytes is None and sha256_bytes(raw) != SOURCE_MANIFEST_SHA256:
        raise CalibrationError("weak calibration source manifest identity changed")
    manifest = json.loads(raw.decode("utf-8"))
    expected = build_weak_source_manifest(repository_root)
    if manifest != expected:
        raise CalibrationError("weak calibration source population changed or reordered")
    if manifest["protocol"]["sha256"] != WEAK_PROTOCOL_SHA256:
        raise CalibrationError("weak calibration protocol digest changed")
    population = manifest["ordered_observation_assessment_derivation_population"]
    if len(population) != 54:
        raise CalibrationError("weak calibration population is not exactly 54")
    for group, path_key, hash_key in (
        (manifest["ordered_case_artifacts"], "path", "sha256"),
        (manifest["reused_calibration_artifacts"], "path", "sha256"),
    ):
        for item in group:
            if sha256_bytes(read(item[path_key])) != item[hash_key]:
                raise CalibrationError(f"weak calibration source bytes changed: {item[path_key]}")
    for item in population:
        for path_key, hash_key in (
            ("observation_path", "observation_sha256"),
            ("assessment_path", "assessment_sha256"),
            ("derivation_path", "derivation_sha256"),
        ):
            if sha256_bytes(read(item[path_key])) != item[hash_key]:
                raise CalibrationError(f"weak calibration source bytes changed: {item[path_key]}")
    return {
        "manifest_path": SOURCE_MANIFEST_PATH,
        "manifest_sha256": sha256_bytes(raw),
        "accepted_history_source_commit": ACCEPTED_HISTORY_COMMIT,
        "population": 54,
        "population_sha256": manifest["aggregates"]["population_sha256"],
    }


def classify_diagnostic(
    case: dict[str, Any], raw_output: str, original_match: bool
) -> tuple[str, Assessment | None, dict[str, str] | None]:
    decomposition = decompose_observed_wrapper(raw_output)
    diagnostic: Assessment | None = None
    if decomposition is not None:
        observation = {
            "observation_id": "WEAK-CALIBRATION-CONTROL",
            "case_ref": case_ref(case),
            "attempt": 1,
            "state": "OUTPUT",
            "artifact_ref": "calibration://weak-control",
        }
        diagnostic = PilotDeterministicAssessor().assess(
            case,
            _raw_observation_from_mapping(
                observation, decomposition["diagnostic_substantive_remainder"]
            ),
        )
    classification = _diagnostic_classification(
        original_match,
        decomposition,
        None if diagnostic is None else diagnostic.expectation_matched,
    )
    return classification, diagnostic, decomposition


def _execution_mapping(repository_root: Path) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    variants = {
        item["variant_id"]: item
        for item in generate_metamorphic_variants(repository_root)
        if item["candidate_visible_after_serialization"]
    }
    cases: dict[str, dict[str, Any]] = {}
    for path in sorted((repository_root / CORPUS_ROOT).glob("*.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        cases[case_ref(case)] = case
    executions = dict(cases)
    executions.update({key: value["generated_case"] for key, value in variants.items()})
    return executions, variants


def _resource_summary(record: dict[str, Any]) -> dict[str, Any]:
    measured: dict[str, list[float | int]] = {}
    missing: Counter[str] = Counter()
    for measurement in record["results"]["measurements"]:
        name = measurement["name"]
        value = measurement.get("value")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            measured.setdefault(name, []).append(value)
        elif isinstance(value, dict) and value.get("state"):
            missing[f"{name}:{value['state']}"] += 1
        elif measurement.get("observation_state") not in (None, "MEASURED"):
            missing[f"{name}:{measurement['observation_state']}"] += 1
    return {
        "measured": {
            name: {"count": len(values), "minimum": min(values), "maximum": max(values)}
            for name, values in sorted(measured.items())
        },
        "explicit_missing": dict(sorted(missing.items())),
    }


def implementation_source_identity(repository_root: Path) -> dict[str, Any]:
    entries = []
    for relative in (
        "src/aurea_foundry/weak_anchor_calibration.py",
        "src/generate_weak_anchor_post_run_calibration.py",
    ):
        value = _reader(repository_root)(relative)
        entries.append({"path": relative, "sha256": sha256_bytes(value)})
    return {"files": entries, "aggregate_sha256": sha256_bytes(canonical_artifact_bytes(entries))}


def build_weak_diagnostic_report(repository_root: Path) -> dict[str, Any]:
    approval = verify_weak_source_manifest(repository_root)
    executions, variants = _execution_mapping(repository_root)
    read = _reader(repository_root)
    record = json.loads(read(WEAK_RECORD_PATH).decode("utf-8"))
    entries = []
    attempt_counts: dict[str, Counter[str]] = {"1": Counter(), "2": Counter()}
    item_counts: dict[str, Counter[str]] = {}
    relation_counts: dict[str, Counter[str]] = {}
    for item in json.loads(read(SOURCE_MANIFEST_PATH))["ordered_observation_assessment_derivation_population"]:
        observation = json.loads(read(item["observation_path"]).decode("utf-8"))
        assessment = json.loads(read(item["assessment_path"]).decode("utf-8"))
        derivation = json.loads(read(item["derivation_path"]).decode("utf-8"))
        match = DERIVATION_NOTE.fullmatch(derivation["steps"][0]["notes"])
        if match is None:
            raise CalibrationError("weak derivation execution identity is unparseable")
        execution_ref, base_ref = match.groups()
        if execution_ref not in executions:
            raise CalibrationError("weak derivation names an unknown execution")
        classification, diagnostic, decomposition = classify_diagnostic(
            executions[execution_ref], observation["raw_output"], assessment["expectation_matched"]
        )
        if classification not in CLASSIFICATIONS:
            raise CalibrationError("weak diagnostic classification escaped vocabulary")
        relation = "SEED" if execution_ref == base_ref else variants[execution_ref]["declared_metamorphic_relation"]
        diagnostic_match = None if diagnostic is None else diagnostic.expectation_matched
        attempt_counts[str(observation["attempt"])][classification] += 1
        item_counts.setdefault(execution_ref, Counter())[classification] += 1
        relation_counts.setdefault(relation, Counter())["population"] += 1
        relation_counts[relation]["strict_matches"] += int(assessment["expectation_matched"])
        relation_counts[relation]["diagnostic_matches"] += int(diagnostic_match is True)
        entries.append(
            {
                "experiment_id": record["experiment_id"],
                "experiment_revision": record["revision"],
                "condition_id": record["parameters"]["condition_id"],
                "execution_ref": execution_ref,
                "base_case_ref": base_ref,
                "variant_id": None if relation == "SEED" else execution_ref,
                "metamorphic_relation": relation,
                "attempt": observation["attempt"],
                "observation_id": observation["observation_id"],
                "source_observation_path": item["observation_path"],
                "source_observation_sha256": item["observation_sha256"],
                "source_assessment_path": item["assessment_path"],
                "source_assessment_sha256": item["assessment_sha256"],
                "source_derivation_path": item["derivation_path"],
                "source_derivation_sha256": item["derivation_sha256"],
                "exact_original_raw_output": observation["raw_output"],
                "original_frozen_assessment": assessment,
                "recognized_wrapper_present": decomposition is not None,
                "recognized_wrapper": None if decomposition is None else {key: decomposition[key] for key in ("wrapper_id", "wrapper", "wrapper_sha256")},
                "diagnostic_substantive_remainder": None if decomposition is None else decomposition["diagnostic_substantive_remainder"],
                "diagnostic_reassessment": None if diagnostic is None else {"expectation_matched": diagnostic.expectation_matched, "method": diagnostic.method, "parsed_output": diagnostic.parsed_output},
                "classification": classification,
            }
        )
    totals = Counter(entry["classification"] for entry in entries)
    for name in CLASSIFICATIONS:
        totals.setdefault(name, 0)
    strict_matches = sum(int(entry["original_frozen_assessment"]["expectation_matched"]) for entry in entries)
    if len(entries) != 54 or strict_matches != 0:
        raise CalibrationError("weak strict history differs from accepted 0/54")
    if record["repeatability"]["identical_observations"] is not True:
        raise CalibrationError("weak repeatability history changed")
    if record["results"]["failures"] or record["results"]["abstentions"]:
        raise CalibrationError("weak failure/abstention history changed")
    return {
        "diagnostic_id": WEAK_CALIBRATION_ID + "-EXACT-WRAPPER",
        "diagnostic_version": WEAK_CALIBRATION_VERSION,
        "source_approval": approval,
        "implementation_source_identity": implementation_source_identity(repository_root),
        "algorithm": {"recognized_wrapper": EXACT_QWEN_EMPTY_THINK_WRAPPER, "other_normalization": False, "frozen_assessor_reused": True},
        "strict_history": {"completed_observations": 54, "expectation_matches": 0, "attempts": 2, "identical_observations": True, "execution_failures": 0, "abstention_records": 0},
        "entries": entries,
        "summary": {
            "classification_counts": dict(sorted(totals.items())),
            "recognized_wrapper_presence_count": sum(int(entry["recognized_wrapper_present"]) for entry in entries),
            "attempts": {key: dict(sorted(value.items())) for key, value in attempt_counts.items()},
            "unique_execution_items": {key: dict(sorted(value.items())) for key, value in sorted(item_counts.items())},
            "surfaces": {key: dict(sorted(value.items())) for key, value in sorted(relation_counts.items())},
        },
        "resource_observations": _resource_summary(record),
        "standing": {"derived_diagnostic_only": True, "grants_standing": False, "supersedes_strict_history": False, "production_wrapper_stripping_authorized": False},
    }


def build_contrast_report(repository_root: Path, weak: dict[str, Any]) -> dict[str, Any]:
    read = _reader(repository_root)
    four_b = json.loads(read(FOUR_B_CENSUS_PATH).decode("utf-8"))
    four_b_profiles = []
    for summary in four_b["summary"]["source_summaries"]:
        record = json.loads(read(summary["experiment_record_path"]).decode("utf-8"))
        four_b_profiles.append(
            {
                "experiment_id": summary["experiment_id"],
                "experiment_revision": summary["experiment_revision"],
                "condition_id": summary["condition_id"],
                "execution_profile_evidence_id": (
                    f"{summary['experiment_id']}@{summary['experiment_revision']}:"
                    f"{summary['condition_id']}"
                ),
                "seed_observations": summary["population"],
                "strict_matches": summary["original_strict_matches"],
                "exact_wrapper_diagnostic_matches": summary[
                    "diagnostic_post_wrapper_matches"
                ],
                "substantive_mismatches": summary["classification_counts"][
                    "SUBSTANTIVE_MISMATCH"
                ],
                "wrapper_presence": sum(
                    summary["wrapper_form_counts_by_sha256"].values()
                ),
                "repeatability": record["repeatability"]["identical_observations"],
                "execution_failures": len(record["results"]["failures"]),
                "resource_observations": _resource_summary(record),
            }
        )
    return {
        "report_id": WEAK_CALIBRATION_ID + "-CONTRAST-QWEN3-4B",
        "version": WEAK_CALIBRATION_VERSION,
        "source_approval": weak["source_approval"],
        "implementation_source_identity": implementation_source_identity(repository_root),
        "models": {
            "weak_anchor": {"model_artifact": "Qwen3-0.6B-Q8_0.gguf", "quantization": "Q8_0", "execution_profile": "EXEC-QWEN3-0.6B-Q8-0-PRIMARY-NONTHINK-V1"},
            "four_b": {"model_artifact": "Qwen3-4B-Q4_K_M.gguf", "quantization": "Q4_K_M", "execution_profiles": "as pinned by accepted 4B calibration source manifest"},
        },
        "confound": "Model size and quantization differ; observed differences cannot be attributed solely to parameter count.",
        "directly_comparable_seed_profiles": {
            "weak_anchor_primary_non_thinking_revision_1": {
                "experiment_id": "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001",
                "experiment_revision": 1,
                "condition_id": "WEAK_ANCHOR_PRIMARY_NON_THINKING",
                "execution_profile_evidence_id": (
                    "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001@1:"
                    "WEAK_ANCHOR_PRIMARY_NON_THINKING"
                ),
                "seed_observations": 36,
                "strict_matches": weak["summary"]["surfaces"]["SEED"][
                    "strict_matches"
                ],
                "exact_wrapper_diagnostic_matches": weak["summary"]["surfaces"][
                    "SEED"
                ]["diagnostic_matches"],
                "substantive_mismatches": 32,
                "wrapper_presence": 36,
                "repeatability": True,
                "execution_failures": 0,
                "resource_observations": weak["resource_observations"],
            },
            "qwen3_4b_profiles": four_b_profiles,
        },
        "weak_only_metamorphic_surface": {
            "direct_qwen3_4b_counterpart_executed": False,
            "expected_outcome_unchanged": weak["summary"]["surfaces"][
                "EXPECTED_OUTCOME_UNCHANGED"
            ],
            "expected_outcome_transition": weak["summary"]["surfaces"][
                "EXPECTED_OUTCOME_TRANSITION"
            ],
        },
        "comparison_limits": ["The accepted 4B census contains seed cases only; weak metamorphic results have no directly executed 4B counterpart.", "Latency and process-memory ranges are reported as source-record observations and are not converted into a hardware-normalized ranking."],
        "standing": {"global_score": None, "ranking": None, "grants_standing": False},
    }


def build_forcing_controls(repository_root: Path) -> dict[str, Any]:
    executions, variants = _execution_mapping(repository_root)
    oracle_case = executions["CEC-FOUNDATION-001@1"]
    oracle = "CEDAR-17"
    wrapper_only = classify_diagnostic(oracle_case, EXACT_QWEN_EMPTY_THINK_WRAPPER + oracle, False)[0]
    punctuated = classify_diagnostic(oracle_case, EXACT_QWEN_EMPTY_THINK_WRAPPER + oracle + ".", False)[0]
    state_case = executions["CEC-FOUNDATION-004@1"]
    wrong_state = classify_diagnostic(state_case, EXACT_QWEN_EMPTY_THINK_WRAPPER + "UNKNOWN", False)[0]
    transition = next(item for item in variants.values() if item["transformation_id"] == "ADD-INVOICE-DUE-DATE-V1")
    base_answer = PilotDeterministicAssessor().assess(
        transition["generated_case"],
        _raw_observation_from_mapping({"observation_id": "TRANSITION-CONTROL", "case_ref": transition["base_case_ref"], "attempt": 1, "state": "OUTPUT", "artifact_ref": "calibration://transition-control"}, "ABSENT"),
    )
    results = {
        "exact_wrapper_oracle": wrapper_only,
        "wrapper_plus_incorrect_punctuation": punctuated,
        "wrong_information_state_token": wrong_state,
        "transition_receiving_unchanged_base_answer_matched": base_answer.expectation_matched,
    }
    expected = {"exact_wrapper_oracle": "WRAPPER_ONLY_MISMATCH", "wrapper_plus_incorrect_punctuation": "SUBSTANTIVE_MISMATCH", "wrong_information_state_token": "SUBSTANTIVE_MISMATCH", "transition_receiving_unchanged_base_answer_matched": False}
    if results != expected:
        raise CalibrationError("weak diagnostic forcing controls failed")
    resource_witness = _resource_summary(
        {
            "results": {
                "measurements": [
                    {
                        "name": "deterministic expectation match",
                        "observation_state": "MEASURED",
                        "value": False,
                    },
                    {
                        "name": "candidate invocation duration",
                        "observation_state": "MEASURED",
                        "value": 17,
                    },
                    {
                        "name": "server PeakWorkingSetSize",
                        "observation_state": "MEASURED",
                        "value": 1024,
                    },
                    {
                        "name": "peak process-attributable Vulkan VRAM",
                        "observation_state": "NOT_DETERMINABLE_FROM_RECORD",
                        "unit": {"state": "NOT_DETERMINABLE_FROM_RECORD"},
                    },
                ]
            }
        }
    )
    expected_resource_witness = {
        "measured": {
            "candidate invocation duration": {
                "count": 1,
                "minimum": 17,
                "maximum": 17,
            },
            "server PeakWorkingSetSize": {
                "count": 1,
                "minimum": 1024,
                "maximum": 1024,
            },
        },
        "explicit_missing": {
            "peak process-attributable Vulkan VRAM:NOT_DETERMINABLE_FROM_RECORD": 1
        },
    }
    if resource_witness != expected_resource_witness:
        raise CalibrationError("weak resource-summary forcing control failed")
    return {
        "report_id": WEAK_CALIBRATION_ID + "-FORCING-CONTROLS",
        "version": WEAK_CALIBRATION_VERSION,
        "results": results,
        "resource_summary_witness": resource_witness,
        "all_controls_fired": True,
    }


def build_tracked_weak_calibration_artifacts(repository_root: Path) -> dict[str, bytes]:
    weak = build_weak_diagnostic_report(repository_root)
    contrast = build_contrast_report(repository_root, weak)
    controls = build_forcing_controls(repository_root)
    base = Path("experiments/qwen3-0.6b-weak-anchor-v1/calibration")
    source_manifest = canonical_artifact_bytes(build_weak_source_manifest(repository_root))
    if sha256_bytes(source_manifest) != SOURCE_MANIFEST_SHA256:
        raise CalibrationError("canonical weak source-manifest regeneration changed")
    artifacts = {
        SOURCE_MANIFEST_PATH: source_manifest,
        (base / "post-run-exact-wrapper-diagnostic.v2.json").as_posix(): canonical_artifact_bytes(weak),
        (base / "contrast-qwen3-4b.v2.json").as_posix(): canonical_artifact_bytes(contrast),
        (base / "post-run-calibration-controls.v2.json").as_posix(): canonical_artifact_bytes(controls),
    }
    for relative, value in list(artifacts.items()):
        artifacts[relative.removesuffix(".json") + ".sha256"] = f"{sha256_bytes(value)}  {Path(relative).name}\n".encode("ascii")
    return artifacts
