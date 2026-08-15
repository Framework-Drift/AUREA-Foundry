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
COMPARABILITY_REQUIREMENTS = frozenset(
    {
        "CORPUS_AND_CASE_REVISIONS",
        "EXPECTED_OUTCOME_DEFINITIONS",
        "POPULATION_AND_DENOMINATOR",
        "CANDIDATE_VISIBLE_INTERFACE",
        "SCORING_AND_ASSESSMENT",
        "EXECUTION_PROFILE_SEMANTICS",
        "ATTEMPT_AND_REPEATABILITY_SCOPE",
        "MEASUREMENT_DEFINITION_AND_UNITS",
        "FAILURE_ABSTENTION_AND_MISSINGNESS_TREATMENT",
        "RECONSTRUCTABLE_PROVENANCE",
    }
)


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


def _validate_source_freeze(
    repository_root: Path, manifest: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    sources = manifest["construction_sources"]
    record_refs = [source["record_ref"] for source in sources]
    artifact_refs = [source["artifact_ref"] for source in sources]
    _require_unique(record_refs, "construction source record reference")
    _require_unique(artifact_refs, "construction source artifact reference")
    source_documents = {}
    for source in sources:
        path = _artifact_path(repository_root, source["artifact_ref"])
        if not path.is_file():
            raise ComparisonValidationError(
                f"missing construction source: {source['artifact_ref']}"
            )
        raw_bytes = path.read_bytes()
        if sha256_bytes(raw_bytes) != source["sha256"]:
            raise ComparisonValidationError(
                f"construction source byte identity mismatch: {source['artifact_ref']}"
            )
        try:
            document = json.loads(raw_bytes)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ComparisonValidationError(
                f"construction source has no supported v1 JSON identity: "
                f"{source['artifact_ref']}"
            ) from exc
        if not isinstance(document, dict) or not isinstance(
            document.get("record_ref"), str
        ):
            raise ComparisonValidationError(
                f"construction source has no supported v1 record_ref identity: "
                f"{source['artifact_ref']}"
            )
        if document["record_ref"] != source["record_ref"]:
            raise ComparisonValidationError(
                f"construction source record identity mismatch: "
                f"{source['artifact_ref']}"
            )
        source_documents[source["record_ref"]] = document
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
    return source_documents


def _json_pointer(document: Any, pointer: str) -> Any:
    if not pointer.startswith("/"):
        raise ComparisonValidationError(
            f"deterministic evidence pointer is not absolute: {pointer}"
        )
    current = document
    for encoded_token in pointer[1:].split("/"):
        token = encoded_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif isinstance(current, list) and token.isdigit():
            index = int(token)
            if index >= len(current):
                raise ComparisonValidationError(
                    f"deterministic evidence pointer does not resolve: {pointer}"
                )
            current = current[index]
        else:
            raise ComparisonValidationError(
                f"deterministic evidence pointer does not resolve: {pointer}"
            )
    return current


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _validate_deterministic_requirement(
    requirement: dict[str, Any],
    members: list[dict[str, Any]],
    source_documents: dict[str, dict[str, Any]],
) -> None:
    check = requirement.get("deterministic_check")
    if check is None:
        raise ComparisonValidationError(
            f"deterministically established requirement lacks an exact check: "
            f"{requirement['requirement_id']}"
        )
    bindings = check["evidence_bindings"]
    member_ids = [binding["member_ref"] for binding in bindings]
    expected_member_ids = [member["member_id"] for member in members]
    if len(member_ids) != len(set(member_ids)) or set(member_ids) != set(
        expected_member_ids
    ):
        raise ComparisonValidationError(
            f"deterministic requirement does not bind every population member exactly "
            f"once: {requirement['requirement_id']}"
        )
    binding_sources = [binding["source_ref"] for binding in bindings]
    if len(binding_sources) != len(set(binding_sources)):
        raise ComparisonValidationError(
            f"deterministic requirement reuses one source for multiple members: "
            f"{requirement['requirement_id']}"
        )
    if set(binding_sources) != set(requirement["source_refs"]):
        raise ComparisonValidationError(
            f"deterministic requirement sources differ from its evidence bindings: "
            f"{requirement['requirement_id']}"
        )

    members_by_id = {member["member_id"]: member for member in members}
    values = []
    for binding in bindings:
        member = members_by_id[binding["member_ref"]]
        permitted_sources = {
            member["capability_ref"],
            member["execution_profile_ref"],
            *member["experiment_history_refs"],
        }
        if "dossier_ref" in member:
            permitted_sources.add(member["dossier_ref"])
        source_ref = binding["source_ref"]
        if source_ref not in permitted_sources:
            raise ComparisonValidationError(
                f"deterministic evidence is not bound to its population member: "
                f"{requirement['requirement_id']}"
            )
        document = source_documents[source_ref]
        fact = _json_pointer(document, binding["json_pointer"])
        expected_fact_keys = {"requirement_id", "grounding", "value"}
        if not isinstance(fact, dict) or set(fact) != expected_fact_keys:
            raise ComparisonValidationError(
                f"deterministic evidence is not a closed comparison fact: "
                f"{requirement['requirement_id']}"
            )
        if fact["requirement_id"] != requirement["requirement_id"]:
            raise ComparisonValidationError(
                f"deterministic evidence supports a different requirement: "
                f"{requirement['requirement_id']}"
            )
        if fact["grounding"] != "DETERMINISTIC_RECORDED_FACT":
            raise ComparisonValidationError(
                f"interpretive evidence cannot establish a deterministic requirement: "
                f"{requirement['requirement_id']}"
            )
        values.append(_canonical_json(fact["value"]))
    if len(set(values)) != 1:
        raise ComparisonValidationError(
            f"deterministic evidence values differ: {requirement['requirement_id']}"
        )


def _validate_dimension_semantics(
    manifest: dict[str, Any],
    dimension: dict[str, Any],
    source_documents: dict[str, dict[str, Any]],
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
            set(comparability["source_refs"]),
            "requirement source reference",
        )

    classification = comparability["classification"]
    if classification == "DIRECTLY_COMPARABLE" and set(
        requirement_ids
    ) != COMPARABILITY_REQUIREMENTS:
        raise ComparisonValidationError(
            "direct comparability requires complete accepted-requirement accounting"
        )

    known_source_kinds = {
        source["record_ref"]: source["source_kind"]
        for source in manifest["construction_sources"]
    }
    for requirement in comparability["requirements_checked"]:
        status = requirement["status"]
        if status == "NOT_APPLICABLE":
            if requirement["source_refs"] or "deterministic_check" in requirement:
                raise ComparisonValidationError(
                    f"non-applicable requirement carries establishment evidence: "
                    f"{requirement['requirement_id']}"
                )
            continue
        if status != "ESTABLISHED":
            continue
        if "deterministic_check" in requirement:
            _validate_deterministic_requirement(
                requirement, members, source_documents
            )
        elif comparability["basis_kind"] == "INDEPENDENT_INTERPRETIVE_REVIEW":
            if not any(
                known_source_kinds[source_ref] == "INDEPENDENT_REVIEW"
                for source_ref in requirement["source_refs"]
            ):
                raise ComparisonValidationError(
                    f"interpretively established requirement lacks review evidence: "
                    f"{requirement['requirement_id']}"
                )
        else:
            raise ComparisonValidationError(
                f"established requirement has no permitted establishment path: "
                f"{requirement['requirement_id']}"
            )

    statuses = {
        requirement["status"]
        for requirement in comparability["requirements_checked"]
    }
    if classification == "DIRECTLY_COMPARABLE" and not statuses.issubset(
        {"ESTABLISHED", "NOT_APPLICABLE"}
    ):
        raise ComparisonValidationError(
            "direct comparability requires every applicable requirement to be established"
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
    source_documents = _validate_source_freeze(repository_root, manifest)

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
        _validate_dimension_semantics(manifest, record, source_documents)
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
