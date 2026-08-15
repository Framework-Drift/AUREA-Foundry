"""Phase-7 Option-C comparison package composition validation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from .harness import load_json


LAYER_LISTS = {
    "CAPABILITY": "capability_refs",
    "EXPERIMENT_HISTORY": "experiment_history_refs",
    "DOSSIER": "dossier_refs",
}
NATIVE_SOURCE_SCHEMA_FILES = {
    "CAPABILITY": "capability-manifest.v1.schema.json",
    "EXPERIMENT_HISTORY": "experiment-record.v1.schema.json",
    "DERIVATION_CHAIN": "derivation-chain.v1.schema.json",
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
DIRECT_REQUIREMENT_NATIVE_POINTERS = {
    "CORPUS_AND_CASE_REVISIONS": ("/case_refs",),
    "EXPECTED_OUTCOME_DEFINITIONS": (
        "/parameters/expected_outcome_contract_ref",
    ),
    "POPULATION_AND_DENOMINATOR": ("/case_refs", "/results/case_results"),
    "CANDIDATE_VISIBLE_INTERFACE": ("/parameters/candidate_visible_interface",),
    "SCORING_AND_ASSESSMENT": ("/parameters/assessment_contract_ref",),
    "EXECUTION_PROFILE_SEMANTICS": (
        "/runtime",
        "/hardware",
        "/environment",
        "/parameters",
    ),
    "ATTEMPT_AND_REPEATABILITY_SCOPE": ("/repeatability",),
    "MEASUREMENT_DEFINITION_AND_UNITS": ("/parameters/measurement_contract",),
    "FAILURE_ABSTENTION_AND_MISSINGNESS_TREATMENT": (
        "/parameters/outcome_treatment_contract_ref",
    ),
    "RECONSTRUCTABLE_PROVENANCE": ("/derivation_chain_refs",),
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


def _native_source_schema_filename(
    source_kind: str, document: dict[str, Any]
) -> str:
    if source_kind in NATIVE_SOURCE_SCHEMA_FILES:
        return NATIVE_SOURCE_SCHEMA_FILES[source_kind]
    if source_kind == "DOSSIER":
        schema_version = document.get("schema_version")
        if schema_version == "1.0.0":
            return "capability-dossier.v1.schema.json"
        if schema_version == "2.0.0":
            return "capability-dossier.v2.schema.json"
        raise ComparisonValidationError(
            f"unsupported DOSSIER schema version: {schema_version!r}"
        )
    raise ComparisonValidationError(
        f"unsupported comparison construction source kind: {source_kind}"
    )


def _native_source_identity(source_kind: str, document: dict[str, Any]) -> str:
    if source_kind == "CAPABILITY":
        return document["capability_id"]
    if source_kind == "EXPERIMENT_HISTORY":
        return f"{document['experiment_id']}@{document['revision']}"
    if source_kind == "DOSSIER":
        return f"{document['dossier_id']}@{document['revision']}"
    if source_kind == "DERIVATION_CHAIN":
        return document["derivation_chain_id"]
    raise ComparisonValidationError(
        f"unsupported comparison construction source kind: {source_kind}"
    )


def _load_native_source(
    repository_root: Path, source_kind: str, artifact_ref: str
) -> tuple[bytes, dict[str, Any], str]:
    path = _artifact_path(repository_root, artifact_ref)
    if not path.is_file():
        raise ComparisonValidationError(f"missing construction source: {artifact_ref}")
    raw_bytes = path.read_bytes()
    try:
        document = json.loads(raw_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ComparisonValidationError(
            f"construction source has no supported native JSON shape: {artifact_ref}"
        ) from exc
    if not isinstance(document, dict):
        raise ComparisonValidationError(
            f"construction source is not a native JSON record: {artifact_ref}"
        )
    schema_filename = _native_source_schema_filename(source_kind, document)
    schema = load_json(repository_root / "schemas" / schema_filename)
    try:
        Draft202012Validator(
            schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        ).validate(document)
    except ValidationError as exc:
        raise ComparisonValidationError(
            f"{source_kind} construction source does not match its governed schema: "
            f"{artifact_ref}"
        ) from exc
    return raw_bytes, document, _native_source_identity(source_kind, document)


def resolve_comparison_source_identity(
    repository_root: Path, source_kind: str, artifact_ref: str
) -> str:
    """Resolve one comparison source identity from validated native bytes."""

    repository_root = repository_root.resolve()
    _, _, identity = _load_native_source(
        repository_root, source_kind, artifact_ref
    )
    return identity


def execution_profile_ref(experiment_history_ref: str) -> str:
    """Name the fixed v1 execution-profile view of one native history."""

    return f"{experiment_history_ref}#execution-profile-v1"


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
        raw_bytes, document, native_identity = _load_native_source(
            repository_root,
            source["source_kind"],
            source["artifact_ref"],
        )
        if sha256_bytes(raw_bytes) != source["sha256"]:
            raise ComparisonValidationError(
                f"construction source byte identity mismatch: {source['artifact_ref']}"
            )
        if native_identity != source["record_ref"]:
            raise ComparisonValidationError(
                f"construction source native identity mismatch: "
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
    expected_profiles = [
        execution_profile_ref(history_ref)
        for history_ref in manifest["experiment_history_refs"]
    ]
    if manifest["execution_profile_refs"] != expected_profiles:
        raise ComparisonValidationError(
            "execution_profile_refs differs from deterministic native-history views"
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


def _resolve_exact_member_bindings(
    requirement_id: str,
    requirement_sources: list[str],
    check: dict[str, Any],
    members: list[dict[str, Any]],
    source_documents: dict[str, dict[str, Any]],
    expected_pointers: tuple[str, ...],
) -> list[Any]:
    bindings = check["evidence_bindings"]
    member_ids = [binding["member_ref"] for binding in bindings]
    expected_member_ids = [member["member_id"] for member in members]
    if len(member_ids) != len(set(member_ids)) or set(member_ids) != set(
        expected_member_ids
    ):
        raise ComparisonValidationError(
            f"deterministic requirement does not bind every population member exactly "
            f"once: {requirement_id}"
        )
    binding_sources = [binding["source_ref"] for binding in bindings]
    if len(binding_sources) != len(set(binding_sources)):
        raise ComparisonValidationError(
            f"deterministic requirement reuses one source for multiple members: "
            f"{requirement_id}"
        )
    if set(binding_sources) != set(requirement_sources):
        raise ComparisonValidationError(
            f"deterministic requirement sources differ from its evidence bindings: "
            f"{requirement_id}"
        )
    pointer_sets = [tuple(binding["json_pointers"]) for binding in bindings]
    if len(set(pointer_sets)) != 1 or pointer_sets[0] != expected_pointers:
        raise ComparisonValidationError(
            f"deterministic requirement does not bind its fixed native fields: "
            f"{requirement_id}"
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
                f"{requirement_id}"
            )
        if source_ref not in source_documents:
            raise ComparisonValidationError(
                f"deterministic evidence does not bind a native construction source: "
                f"{requirement_id}"
            )
        document = source_documents[source_ref]
        values.append(
            [
                _json_pointer(document, pointer)
                for pointer in binding["json_pointers"]
            ]
        )
    return values


def _validate_deterministic_requirement(
    requirement: dict[str, Any],
    members: list[dict[str, Any]],
    source_documents: dict[str, dict[str, Any]],
    source_kinds: dict[str, str],
) -> None:
    check = requirement.get("deterministic_check")
    if check is None:
        raise ComparisonValidationError(
            f"deterministically established requirement lacks an exact check: "
            f"{requirement['requirement_id']}"
        )
    values = _resolve_exact_member_bindings(
        requirement["requirement_id"],
        requirement["source_refs"],
        check,
        members,
        source_documents,
        DIRECT_REQUIREMENT_NATIVE_POINTERS[requirement["requirement_id"]],
    )
    if any(
        source_kinds[binding["source_ref"]] != "EXPERIMENT_HISTORY"
        for binding in check["evidence_bindings"]
    ):
        raise ComparisonValidationError(
            f"deterministic v1 requirement must bind native experiment history: "
            f"{requirement['requirement_id']}"
        )
    if len({_canonical_json(value) for value in values}) != 1:
        raise ComparisonValidationError(
            f"exact native evidence values differ: {requirement['requirement_id']}"
        )


def _is_interpretive_review_chain(document: dict[str, Any]) -> bool:
    return any(
        step["operation_kind"] == "INTERPRETIVE"
        and step["output_epistemic_status"] == "INTERPRETIVE"
        for step in document["steps"]
    )


def _validate_review_lineage(
    source_refs: list[str],
    derivation_refs: list[str],
    source_kinds: dict[str, str],
    source_documents: dict[str, dict[str, Any]],
    label: str,
) -> None:
    if not derivation_refs:
        raise ComparisonValidationError(f"{label} lacks derivation provenance")
    _require_subset(derivation_refs, set(source_refs), f"{label} derivation source")
    upstream_refs = {
        ref for ref in source_refs if source_kinds[ref] != "DERIVATION_CHAIN"
    }
    review_refs = []
    for ref in derivation_refs:
        if source_kinds[ref] != "DERIVATION_CHAIN":
            raise ComparisonValidationError(
                f"{label} cites a non-derivation as its derivation"
            )
        document = source_documents[ref]
        if not _is_interpretive_review_chain(document):
            continue
        review_inputs = {
            input_ref
            for step in document["steps"]
            if step["operation_kind"] == "INTERPRETIVE"
            for input_ref in step["input_refs"]
        }
        if upstream_refs.issubset(review_inputs):
            review_refs.append(ref)
    if not review_refs:
        raise ComparisonValidationError(
            f"{label} lacks an independently reviewed source-and-derivation chain"
        )


def _validate_not_applicable_requirement(
    requirement: dict[str, Any],
    comparability: dict[str, Any],
    members: list[dict[str, Any]],
    source_kinds: dict[str, str],
    source_documents: dict[str, dict[str, Any]],
) -> None:
    basis = requirement["not_applicable_basis"]
    if basis["basis_kind"] == "DETERMINISTIC_EXACT_SOURCE_VALUE":
        check = basis["deterministic_check"]
        expected_pointer = (
            "/parameters/requirement_applicability/"
            f"{requirement['requirement_id']}"
        )
        if any(
            binding["json_pointers"] != [expected_pointer]
            or source_kinds[binding["source_ref"]] != "EXPERIMENT_HISTORY"
            for binding in check["evidence_bindings"]
        ):
            raise ComparisonValidationError(
                f"deterministic non-applicability must bind the fixed native "
                f"experiment applicability field: {requirement['requirement_id']}"
            )
        values = _resolve_exact_member_bindings(
            requirement["requirement_id"],
            requirement["source_refs"],
            check,
            members,
            source_documents,
            (expected_pointer,),
        )
        if any(value != [False] for value in values):
            raise ComparisonValidationError(
                f"deterministic non-applicability is not exactly false in every "
                f"bound native source: {requirement['requirement_id']}"
            )
        return
    if comparability["basis_kind"] != "INDEPENDENT_INTERPRETIVE_REVIEW":
        raise ComparisonValidationError(
            f"interpretive non-applicability cannot be laundered as deterministic: "
            f"{requirement['requirement_id']}"
        )
    _validate_review_lineage(
        requirement["source_refs"],
        basis["derivation_chain_refs"],
        source_kinds,
        source_documents,
        f"interpretive non-applicability {requirement['requirement_id']}",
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
    known_references = {
        **known_sources,
        **{
            profile_ref: "EXECUTION_PROFILE_VIEW"
            for profile_ref in manifest["execution_profile_refs"]
        },
    }
    dimension_sources = set(dimension["source_refs"])
    _require_subset(
        dimension["source_refs"], set(known_references), "dimension source reference"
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
        permitted_profiles = {
            execution_profile_ref(history_ref)
            for history_ref in member["experiment_history_refs"]
        }
        if member["execution_profile_ref"] not in permitted_profiles:
            raise ComparisonValidationError(
                "population execution profile is not derived from its native history"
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

    for requirement in comparability["requirements_checked"]:
        status = requirement["status"]
        if status == "NOT_APPLICABLE":
            _validate_not_applicable_requirement(
                requirement,
                comparability,
                members,
                known_references,
                source_documents,
            )
            continue
        if status != "ESTABLISHED":
            continue
        if "deterministic_check" in requirement:
            _validate_deterministic_requirement(
                requirement, members, source_documents, known_references
            )
        elif comparability["basis_kind"] == "INDEPENDENT_INTERPRETIVE_REVIEW":
            _validate_review_lineage(
                requirement["source_refs"],
                comparability["derivation_chain_refs"],
                known_references,
                source_documents,
                f"interpretively established requirement {requirement['requirement_id']}",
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
            for ref in comparability["derivation_chain_refs"]
            if known_references[ref] == "DERIVATION_CHAIN"
            and _is_interpretive_review_chain(source_documents[ref])
        }
        if not review_sources:
            raise ComparisonValidationError(
                "interpretive comparability lacks an independent-review source"
            )
        if any(
            known_references[ref] != "DERIVATION_CHAIN"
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
            or known_references[algorithm_ref] != "DERIVATION_CHAIN"
        ):
            raise ComparisonValidationError(
                "diagnostic algorithm is not an exact algorithm source"
            )
        algorithm_identity = (
            f"algorithm:{diagnostic['algorithm']['algorithm_id']}@"
            f"{diagnostic['algorithm']['version']}"
        )
        if not any(
            step["output_ref"] == algorithm_identity
            for step in source_documents[algorithm_ref]["steps"]
        ):
            raise ComparisonValidationError(
                "diagnostic algorithm identity is absent from its governed derivation"
            )
        if algorithm_ref not in diagnostic["derivation_chain_refs"]:
            raise ComparisonValidationError(
                "diagnostic algorithm source is absent from its derivation chain"
            )
        if any(
            known_references[ref] != "DERIVATION_CHAIN"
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
