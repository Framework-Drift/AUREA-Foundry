"""Phase-7 Option-C comparison package composition validation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator

from .harness import load_json


LAYER_LISTS = {
    "CAPABILITY": "capability_refs",
    "EXECUTION_PROFILE": "execution_profile_refs",
    "EXPERIMENT_HISTORY": "experiment_history_refs",
    "DOSSIER": "dossier_refs",
}
COMPARISON_SCHEMA_FILES = {
    "comparison_dimension_record": "comparison-dimension-record.v1.schema.json",
    "comparison_manifest": "comparison-manifest.v1.schema.json",
}


class ComparisonValidationError(AssertionError):
    """A comparison package violates source or cross-record semantics."""


def artifact_json_bytes(value: Any) -> bytes:
    """Return the repository's deterministic human-inspectable JSON encoding."""

    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _artifact_path(repository_root: Path, reference: str) -> Path:
    candidate = (repository_root / reference).resolve()
    if not candidate.is_relative_to(repository_root):
        raise ComparisonValidationError(
            f"comparison artifact escapes repository root: {reference}"
        )
    return candidate


def _require_unique(values: list[str], label: str) -> None:
    if len(values) != len(set(values)):
        raise ComparisonValidationError(f"duplicate {label}")


def _require_subset(values: list[str], allowed: set[str], label: str) -> None:
    unknown = set(values) - allowed
    if unknown:
        raise ComparisonValidationError(f"unknown {label}: {sorted(unknown)}")


def _comparison_validators(
    repository_root: Path,
) -> dict[str, Draft202012Validator]:
    """Load the new schemas without changing the frozen Phase-3 catalog surface."""

    validators = {}
    for name, filename in COMPARISON_SCHEMA_FILES.items():
        schema = load_json(repository_root / "schemas" / filename)
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(
            schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
    return validators


def _validate_source_freeze(repository_root: Path, manifest: dict[str, Any]) -> None:
    sources = manifest["construction_sources"]
    record_refs = [source["record_ref"] for source in sources]
    artifact_refs = [source["artifact_ref"] for source in sources]
    _require_unique(record_refs, "construction source record reference")
    _require_unique(artifact_refs, "construction source artifact reference")
    for source in sources:
        path = _artifact_path(repository_root, source["artifact_ref"])
        if not path.is_file():
            raise ComparisonValidationError(
                f"missing construction source: {source['artifact_ref']}"
            )
        if sha256_bytes(path.read_bytes()) != source["sha256"]:
            raise ComparisonValidationError(
                f"construction source byte identity mismatch: {source['artifact_ref']}"
            )
    for source_kind, list_name in LAYER_LISTS.items():
        expected = [
            source["record_ref"]
            for source in sources
            if source["source_kind"] == source_kind
        ]
        if manifest[list_name] != expected:
            raise ComparisonValidationError(
                f"{list_name} differs from the ordered construction-source layer"
            )


def _validate_dimension_semantics(
    manifest: dict[str, Any], dimension: dict[str, Any]
) -> None:
    known_sources = {
        source["record_ref"]: source["source_kind"]
        for source in manifest["construction_sources"]
    }
    dimension_sources = set(dimension["source_refs"])
    _require_subset(
        dimension["source_refs"], set(known_sources), "dimension source reference"
    )

    parent = dimension["parent_comparison"]
    if parent["comparison_id"] != manifest["comparison_id"]:
        raise ComparisonValidationError("dimension parent comparison identity mismatch")
    if parent["revision"] != manifest["revision"]:
        raise ComparisonValidationError("dimension parent comparison revision mismatch")

    members = dimension["population_members"]
    member_ids = [member["member_id"] for member in members]
    _require_unique(member_ids, "population member identity")
    for member in members:
        if member["capability_ref"] not in manifest["capability_refs"]:
            raise ComparisonValidationError("population capability is outside manifest")
        if member["execution_profile_ref"] not in manifest["execution_profile_refs"]:
            raise ComparisonValidationError(
                "population execution profile is outside manifest"
            )
        _require_subset(
            member["experiment_history_refs"],
            set(manifest["experiment_history_refs"]),
            "population experiment history",
        )
        dossier_ref = member.get("dossier_ref")
        if dossier_ref is not None and dossier_ref not in manifest["dossier_refs"]:
            raise ComparisonValidationError("population dossier is outside manifest")

    comparability = dimension["comparability"]
    requirement_ids = [
        requirement["requirement_id"]
        for requirement in comparability["requirements_checked"]
    ]
    _require_unique(requirement_ids, "comparability requirement")
    _require_subset(
        comparability["source_refs"],
        dimension_sources,
        "comparability source reference",
    )
    _require_subset(
        comparability["derivation_chain_refs"],
        dimension_sources,
        "comparability derivation reference",
    )
    for requirement in comparability["requirements_checked"]:
        _require_subset(
            requirement["source_refs"],
            dimension_sources,
            "requirement source reference",
        )

    statuses = {
        requirement["status"]
        for requirement in comparability["requirements_checked"]
    }
    classification = comparability["classification"]
    if classification == "DIRECTLY_COMPARABLE" and statuses != {"ESTABLISHED"}:
        raise ComparisonValidationError(
            "direct comparability requires every checked requirement to be established"
        )
    if classification in {"CONTEXTUAL_ONLY", "NOT_COMPARABLE"} and statuses == {
        "ESTABLISHED"
    }:
        raise ComparisonValidationError(
            "a non-direct classification requires a non-established requirement"
        )
    if (
        classification == "NOT_DETERMINABLE_FROM_RECORD"
        and "NOT_DETERMINABLE_FROM_RECORD" not in statuses
    ):
        raise ComparisonValidationError(
            "indeterminate comparability requires an indeterminate requirement"
        )

    if comparability["basis_kind"] == "INDEPENDENT_INTERPRETIVE_REVIEW":
        review_sources = {
            ref
            for ref in comparability["source_refs"]
            if known_sources[ref] == "INDEPENDENT_REVIEW"
        }
        if not review_sources:
            raise ComparisonValidationError(
                "interpretive comparability lacks an independent-review source"
            )
        if any(
            known_sources[ref] != "DERIVATION_CHAIN"
            for ref in comparability["derivation_chain_refs"]
        ):
            raise ComparisonValidationError(
                "interpretive comparability cites a non-derivation as its derivation"
            )

    member_id_set = set(member_ids)
    evidence_ids: list[str] = []
    for evidence in dimension["strict_evidence"]:
        evidence_ids.append(evidence["evidence_id"])
        if evidence["member_ref"] not in member_id_set:
            raise ComparisonValidationError("strict evidence names unknown member")
        _require_subset(
            evidence["source_refs"], dimension_sources, "strict evidence source"
        )
        derivations = evidence.get("derivation_chain_refs", [])
        _require_subset(derivations, dimension_sources, "strict derivation reference")
    _require_unique(evidence_ids, "strict evidence identity")

    diagnostic_ids: list[str] = []
    for diagnostic in dimension["diagnostics"]:
        diagnostic_ids.append(diagnostic["diagnostic_id"])
        if diagnostic["member_ref"] not in member_id_set:
            raise ComparisonValidationError("diagnostic names unknown member")
        _require_subset(
            diagnostic["source_refs"], dimension_sources, "diagnostic source"
        )
        _require_subset(
            diagnostic["derivation_chain_refs"],
            dimension_sources,
            "diagnostic derivation reference",
        )
        algorithm_ref = diagnostic["algorithm"]["source_ref"]
        if (
            algorithm_ref not in dimension_sources
            or known_sources[algorithm_ref] != "DIAGNOSTIC_ALGORITHM"
        ):
            raise ComparisonValidationError(
                "diagnostic algorithm is not an exact algorithm source"
            )
        if any(
            known_sources[ref] != "DERIVATION_CHAIN"
            for ref in diagnostic["derivation_chain_refs"]
        ):
            raise ComparisonValidationError(
                "diagnostic cites a non-derivation as its derivation"
            )
    _require_unique(diagnostic_ids, "diagnostic identity")

    failure_ids: list[str] = []
    for failure in dimension["failures"]:
        failure_ids.append(failure["failure_id"])
        if failure["member_ref"] not in member_id_set:
            raise ComparisonValidationError("failure names unknown member")
        _require_subset(failure["source_refs"], dimension_sources, "failure source")
        _require_subset(
            failure["attribution_evidence_refs"],
            dimension_sources,
            "failure attribution source",
        )
    _require_unique(failure_ids, "failure identity")


def validate_comparison_records(
    repository_root: Path,
    manifest_ref: str,
    manifest: dict[str, Any],
    dimension_records: Mapping[str, tuple[bytes, dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Validate schemas, exact sources, and Option-C cross-record composition."""

    repository_root = repository_root.resolve()
    validators = _comparison_validators(repository_root)
    validators["comparison_manifest"].validate(manifest)
    _validate_source_freeze(repository_root, manifest)

    references = manifest["dimension_record_refs"]
    artifact_refs = [reference["artifact_ref"] for reference in references]
    dimension_ids = [reference["dimension_id"] for reference in references]
    _require_unique(artifact_refs, "dimension artifact reference")
    _require_unique(dimension_ids, "dimension identity")
    if set(dimension_records) != set(artifact_refs):
        raise ComparisonValidationError(
            "loaded dimension set differs from manifest composition"
        )

    ordered_records = []
    for reference in references:
        raw_bytes, record = dimension_records[reference["artifact_ref"]]
        if sha256_bytes(raw_bytes) != reference["sha256"]:
            raise ComparisonValidationError(
                f"dimension byte identity mismatch: {reference['artifact_ref']}"
            )
        if json.loads(raw_bytes) != record:
            raise ComparisonValidationError(
                f"parsed dimension differs from its exact bytes: {reference['artifact_ref']}"
            )
        validators["comparison_dimension_record"].validate(record)
        if record["dimension_id"] != reference["dimension_id"]:
            raise ComparisonValidationError("dimension reference identity mismatch")
        if record["revision"] != reference["revision"]:
            raise ComparisonValidationError("dimension reference revision mismatch")
        if record["parent_comparison"]["manifest_ref"] != manifest_ref:
            raise ComparisonValidationError("dimension parent manifest reference mismatch")
        _validate_dimension_semantics(manifest, record)
        ordered_records.append(record)
    return ordered_records


def load_and_validate_comparison_package(
    repository_root: Path, manifest_ref: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Load one manifest and its exact ordered dimension records from the repo."""

    repository_root = repository_root.resolve()
    manifest_path = _artifact_path(repository_root, manifest_ref)
    if not manifest_path.is_file():
        raise ComparisonValidationError(f"missing comparison manifest: {manifest_ref}")
    manifest = load_json(manifest_path)
    records: dict[str, tuple[bytes, dict[str, Any]]] = {}
    for reference in manifest.get("dimension_record_refs", []):
        artifact_ref = reference.get("artifact_ref", "")
        path = _artifact_path(repository_root, artifact_ref)
        if not path.is_file():
            raise ComparisonValidationError(f"missing dimension record: {artifact_ref}")
        raw_bytes = path.read_bytes()
        records[artifact_ref] = (raw_bytes, json.loads(raw_bytes))
    return manifest, validate_comparison_records(
        repository_root, manifest_ref, manifest, records
    )
