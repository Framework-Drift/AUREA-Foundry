"""Phase-7 Option-C comparison package composition validation."""

from __future__ import annotations

import hashlib
import json
import posixpath
import re
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from .harness import (
    DerivationSemanticError,
    assert_derivation_status_inheritance,
    load_json,
)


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
COMPARISON_REVIEW_SCHEMA_FILES = {
    "1.0.0": "comparison-review.v1.schema.json",
    "2.0.0": "comparison-review.v2.schema.json",
}
COMPARISON_SCHEMA_FILES = {
    "1.0.0": {
        "comparison_dimension_record": "comparison-dimension-record.v1.schema.json",
        "comparison_manifest": "comparison-manifest.v1.schema.json",
    },
    "2.0.0": {
        "comparison_dimension_record": "comparison-dimension-record.v2.schema.json",
        "comparison_manifest": "comparison-manifest.v2.schema.json",
    },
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
FIXED_PROJECTION_REQUIREMENTS = frozenset(
    {
        "CORPUS_AND_CASE_REVISIONS",
        "EXECUTION_PROFILE_SEMANTICS",
        "ATTEMPT_AND_REPEATABILITY_SCOPE",
    }
)
FAILURE_STAGE_BY_CLASSIFICATION = {
    "FAILED_PREFLIGHT": "PREFLIGHT",
    "FAILED_STARTUP": "STARTUP",
    "FAILED_INVOCATION": "INVOCATION",
    "FAILED_TRANSPORT": "TRANSPORT",
    "FAILED_HTTP": "HTTP",
    "FAILED_EXTRACTION": "EXTRACTION",
    "FAILED_TRUNCATION": "TRUNCATION",
    "FAILED_STORAGE": "STORAGE",
    "FAILED_EXECUTOR": "EXECUTOR",
    "FAILED_ASSESSMENT": "ASSESSMENT",
    "FAILED_FINALIZATION": "FINALIZATION",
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
    repository_root: Path, comparison_version: str
) -> dict[str, Draft202012Validator]:
    """Load one explicitly selected comparison representation schema family."""

    schema_files = COMPARISON_SCHEMA_FILES.get(comparison_version)
    if schema_files is None:
        raise ComparisonValidationError(
            f"unsupported comparison representation version: {comparison_version!r}"
        )
    validators = {}
    for name, filename in schema_files.items():
        schema = load_json(repository_root / "schemas" / filename)
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(
            schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
    return validators


def _native_source_schema_filename(
    source_kind: str,
    document: dict[str, Any],
    comparison_version: str,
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
    if source_kind == "COMPARISON_REVIEW":
        filename = COMPARISON_REVIEW_SCHEMA_FILES.get(comparison_version)
        if filename is None:
            raise ComparisonValidationError(
                f"unsupported comparison review version: {comparison_version!r}"
            )
        return filename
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
    if source_kind == "COMPARISON_REVIEW":
        return f"{document['review_id']}@{document['revision']}"
    raise ComparisonValidationError(
        f"unsupported comparison construction source kind: {source_kind}"
    )


def _load_native_source(
    repository_root: Path,
    source_kind: str,
    artifact_ref: str,
    comparison_version: str = "1.0.0",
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
    schema_filename = _native_source_schema_filename(
        source_kind, document, comparison_version
    )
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
    if source_kind == "DERIVATION_CHAIN":
        try:
            assert_derivation_status_inheritance(document)
        except DerivationSemanticError as exc:
            raise ComparisonValidationError(
                f"DERIVATION_CHAIN construction source violates status inheritance: "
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


def _validate_source_freeze_v1(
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


def _canonical_v2_repository_ref(reference: str, label: str) -> str:
    """Require an exact normalized repository-relative POSIX reference."""

    if not isinstance(reference, str) or not reference:
        raise ComparisonValidationError(f"{label} is not a non-empty string")
    if (
        "\\" in reference
        or reference.startswith("/")
        or reference.startswith("//")
        or re.match(r"^[A-Za-z]:", reference)
    ):
        raise ComparisonValidationError(f"non-canonical {label}: {reference}")
    normalized = posixpath.normpath(reference)
    if (
        normalized in {"", "."}
        or normalized != reference
        or normalized == ".."
        or normalized.startswith("../")
    ):
        raise ComparisonValidationError(f"non-canonical {label}: {reference}")
    return normalized


def derivation_source_ref(artifact_ref: str) -> str:
    """Return the deterministic v2 identity of one exact derivation occurrence."""

    canonical_ref = _canonical_v2_repository_ref(
        artifact_ref, "derivation artifact reference"
    )
    return f"DERIVATION_SOURCE:{canonical_ref}"


def _validate_source_freeze_v2(
    repository_root: Path, manifest: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    sources = manifest["construction_sources"]
    for source in sources:
        _canonical_v2_repository_ref(
            source["artifact_ref"], "construction source artifact reference"
        )

    source_refs = [source["source_ref"] for source in sources]
    artifact_refs = [source["artifact_ref"] for source in sources]
    _require_unique(source_refs, "construction source occurrence reference")
    _require_unique(artifact_refs, "construction source artifact reference")

    sources_by_record: dict[str, list[dict[str, Any]]] = {}
    for source in sources:
        sources_by_record.setdefault(source["record_ref"], []).append(source)
    for record_ref, occurrences in sources_by_record.items():
        if len(occurrences) > 1 and any(
            occurrence["source_kind"] != "DERIVATION_CHAIN"
            for occurrence in occurrences
        ):
            raise ComparisonValidationError(
                "repeated construction source native identity is not exclusively "
                f"DERIVATION_CHAIN: {record_ref}"
            )

    source_documents: dict[str, dict[str, Any]] = {}
    for source in sources:
        raw_bytes, document, native_identity = _load_native_source(
            repository_root,
            source["source_kind"],
            source["artifact_ref"],
            "2.0.0",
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
        expected_source_ref = (
            derivation_source_ref(source["artifact_ref"])
            if source["source_kind"] == "DERIVATION_CHAIN"
            else source["record_ref"]
        )
        if source["source_ref"] != expected_source_ref:
            raise ComparisonValidationError(
                f"construction source occurrence identity mismatch: "
                f"{source['artifact_ref']}"
            )
        source_documents[source["source_ref"]] = document

    for source_kind, list_name in LAYER_LISTS.items():
        expected = [
            source["source_ref"]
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


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _required_parameter(document: dict[str, Any], name: str) -> Any:
    parameters = document["parameters"]
    if name not in parameters:
        raise ComparisonValidationError(
            f"native experiment lacks required comparison projection field: {name}"
        )
    return parameters[name]


def project_native_comparison_requirement(
    requirement_id: str, document: dict[str, Any]
) -> dict[str, Any]:
    """Return the fixed v1 eligibility projection, excluding outcome values."""

    if requirement_id == "CORPUS_AND_CASE_REVISIONS":
        return {
            "case_refs": document["case_refs"],
            "corpus_aggregate_sha256": _required_parameter(
                document, "corpus_aggregate_sha256"
            ),
        }
    if requirement_id == "EXECUTION_PROFILE_SEMANTICS":
        return {
            "runtime": document["runtime"],
            "hardware": document["hardware"],
            "environment": document["environment"],
            "condition_id": _required_parameter(document, "condition_id"),
            "sampling": _required_parameter(document, "sampling"),
            "protocol_sha256": _required_parameter(document, "protocol_sha256"),
            "execution_source_aggregate_sha256": _required_parameter(
                document, "execution_source_aggregate_sha256"
            ),
        }
    if requirement_id == "ATTEMPT_AND_REPEATABILITY_SCOPE":
        repeatability = document.get("repeatability")
        if not isinstance(repeatability, dict):
            raise ComparisonValidationError(
                "native experiment lacks repeatability scope"
            )
        return {
            "condition_id": _required_parameter(document, "condition_id"),
            "sampling": _required_parameter(document, "sampling"),
            "parameter_attempt_count": _required_parameter(
                document, "attempt_count"
            ),
            "case_count_per_attempt": _required_parameter(
                document, "case_count_per_attempt"
            ),
            "repeatability_attempt_count": repeatability["attempt_count"],
            "random_seeds": repeatability["random_seeds"],
        }
    raise ComparisonValidationError(
        f"no fixed native eligibility projection exists: {requirement_id}"
    )


def project_v2_native_measurement_definition(
    measurement: Mapping[str, Any],
) -> dict[str, Any]:
    """Project only the native definition fields admitted by the v2 coverage rule."""

    return {
        "case_ref": measurement.get("case_ref"),
        "name": measurement["name"],
        "unit": measurement["unit"],
        "method": measurement["method"],
    }


def project_v2_native_measurement_definition_multiset(
    measurements: list[Mapping[str, Any]],
) -> tuple[bytes, ...]:
    """Return the canonical, multiplicity-preserving v2 definition multiset."""

    return tuple(
        sorted(
            _canonical_json(project_v2_native_measurement_definition(measurement))
            for measurement in measurements
        )
    )


def _member_history_ref(member: dict[str, Any]) -> str:
    histories = member["experiment_history_refs"]
    if len(histories) != 1:
        raise ComparisonValidationError(
            "comparison v1 requires exactly one experiment history per member"
        )
    return histories[0]


def _native_measurement(
    document: dict[str, Any], measurement_id: str
) -> dict[str, Any]:
    matches = [
        item
        for item in document["results"]["measurements"]
        if item["measurement_id"] == measurement_id
    ]
    if len(matches) != 1:
        raise ComparisonValidationError(
            f"native measurement identity does not resolve exactly once: "
            f"{measurement_id}"
        )
    return matches[0]


def validate_native_strict_measurement_evidence(
    *,
    history_ref: str,
    history_document: dict[str, Any],
    evidence: dict[str, Any],
    derivation_documents: Mapping[str, dict[str, Any]],
) -> dict[str, Any]:
    """Validate strict measurement content and its separately bound epistemic status."""

    native_binding = evidence["native_measurement"]
    if native_binding["source_ref"] != history_ref:
        raise ComparisonValidationError(
            "strict evidence is bound to another experiment history"
        )
    measurement = _native_measurement(
        history_document, native_binding["measurement_id"]
    )
    expected_content = {
        "state": "AVAILABLE",
        "observation_state": measurement["observation_state"],
        "measurement_name": measurement["name"],
        "value": measurement.get("value"),
        "unit": measurement["unit"],
    }
    actual_content = {
        "state": evidence["state"],
        "observation_state": evidence["observation_state"],
        "measurement_name": evidence["measurement_name"],
        "value": evidence["value"],
        "unit": evidence.get("unit"),
    }
    if "case_ref" in measurement or "case_ref" in evidence:
        expected_content["case_ref"] = measurement.get("case_ref")
        actual_content["case_ref"] = evidence.get("case_ref")
    if measurement["observation_state"] != "MEASURED" or actual_content != expected_content:
        raise ComparisonValidationError(
            "strict evidence changes native measurement content"
        )

    epistemic_binding = evidence["epistemic_binding"]
    binding_kind = epistemic_binding["binding_kind"]
    native_derivation_ref = measurement.get("derivation_chain_ref")
    if binding_kind == "NO_NATIVE_DERIVATION":
        if native_derivation_ref is not None or evidence["derivation_chain_refs"]:
            raise ComparisonValidationError(
                "no-native-derivation binding contradicts the native measurement"
            )
        if set(evidence["source_refs"]) != {history_ref}:
            raise ComparisonValidationError(
                "strict evidence sources differ from its no-derivation binding"
            )
        if evidence["epistemic_status"] != "NOT_DETERMINABLE_FROM_RECORD":
            raise ComparisonValidationError(
                "strict evidence without native derivation claims epistemic status"
            )
        return measurement

    if native_derivation_ref is None:
        raise ComparisonValidationError(
            "strict epistemic binding invents a native derivation"
        )
    if (
        epistemic_binding["native_derivation_chain_ref"] != native_derivation_ref
        or native_derivation_ref
        not in history_document.get("derivation_chain_refs", [])
    ):
        raise ComparisonValidationError(
            "strict epistemic binding changes the native derivation reference"
        )
    derivation_source_ref = epistemic_binding["derivation_source_ref"]
    if evidence["derivation_chain_refs"] != [derivation_source_ref]:
        raise ComparisonValidationError(
            "strict evidence does not preserve its governed derivation source"
        )
    if set(evidence["source_refs"]) != {history_ref, derivation_source_ref}:
        raise ComparisonValidationError(
            "strict evidence sources differ from its epistemic binding"
        )
    if derivation_source_ref not in derivation_documents:
        raise ComparisonValidationError(
            "strict epistemic binding does not resolve a governed derivation"
        )
    derivation = derivation_documents[derivation_source_ref]
    try:
        assert_derivation_status_inheritance(derivation)
    except DerivationSemanticError as exc:
        raise ComparisonValidationError(
            "strict epistemic derivation violates status inheritance"
        ) from exc

    if binding_kind != "NATIVE_OUTPUT_NOT_DETERMINABLE":
        raise ComparisonValidationError(
            "experiment-record v1 does not bind measurements to derivation outputs"
        )
    if evidence["epistemic_status"] != "NOT_DETERMINABLE_FROM_RECORD":
        raise ComparisonValidationError(
            "chain-bound measurement claims a determined epistemic status"
        )
    return measurement


def resolve_native_derivation_source_ref(
    manifest: dict[str, Any], history_ref: str, native_derivation_ref: str
) -> str:
    # The accepted v1 read-only resolver helper historically accepted a minimal
    # in-memory source manifest without a schema_version. Full package validation
    # still dispatches unknown/missing versions fail-closed through its schema.
    comparison_version = manifest.get("schema_version") or "1.0.0"
    if comparison_version == "2.0.0":
        sources = manifest["construction_sources"]
        history_matches = [
            source
            for source in sources
            if source["source_ref"] == history_ref
            and source["source_kind"] == "EXPERIMENT_HISTORY"
        ]
        if len(history_matches) != 1:
            raise ComparisonValidationError(
                f"native history source occurrence does not resolve exactly once: "
                f"{history_ref}"
            )
        history_artifact_ref = _canonical_v2_repository_ref(
            history_matches[0]["artifact_ref"],
            "native history artifact reference",
        )
        resolved_artifact_ref = posixpath.normpath(
            posixpath.join(
                posixpath.dirname(history_artifact_ref),
                native_derivation_ref,
            )
        )
        if re.search(r"(?:^|/)[A-Za-z]:", resolved_artifact_ref):
            raise ComparisonValidationError(
                "non-canonical resolved native derivation artifact reference: "
                f"{resolved_artifact_ref}"
            )
        native_artifact_ref = _canonical_v2_repository_ref(
            resolved_artifact_ref,
            "resolved native derivation artifact reference",
        )
        matches = [
            source
            for source in sources
            if source["artifact_ref"] == native_artifact_ref
        ]
        if len(matches) != 1:
            raise ComparisonValidationError(
                f"native derivation reference does not resolve exactly once: "
                f"{history_ref} -> {native_derivation_ref}"
            )
        if matches[0]["source_kind"] != "DERIVATION_CHAIN":
            raise ComparisonValidationError(
                "native derivation reference resolves to a non-derivation source: "
                f"{history_ref} -> {native_derivation_ref}"
            )
        return matches[0]["source_ref"]
    if comparison_version != "1.0.0":
        raise ComparisonValidationError(
            f"unsupported comparison representation version: {comparison_version!r}"
        )

    sources = {
        source["record_ref"]: source for source in manifest["construction_sources"]
    }
    direct = sources.get(native_derivation_ref)
    if direct is not None and direct["source_kind"] == "DERIVATION_CHAIN":
        return native_derivation_ref
    history_source = sources[history_ref]
    native_artifact_ref = posixpath.normpath(
        posixpath.join(
            posixpath.dirname(history_source["artifact_ref"]),
            native_derivation_ref,
        )
    )
    matches = [
        source["record_ref"]
        for source in manifest["construction_sources"]
        if source["source_kind"] == "DERIVATION_CHAIN"
        and posixpath.normpath(source["artifact_ref"]) == native_artifact_ref
    ]
    if len(matches) != 1:
        raise ComparisonValidationError(
            f"native derivation reference does not resolve exactly once: "
            f"{history_ref} -> {native_derivation_ref}"
        )
    return matches[0]


def _resolve_exact_member_bindings(
    requirement: dict[str, Any],
    members: list[dict[str, Any]],
    source_documents: dict[str, dict[str, Any]],
    source_kinds: dict[str, str],
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    requirement_id = requirement["requirement_id"]
    check = requirement["deterministic_check"]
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
    members_by_id = {member["member_id"]: member for member in members}
    resolved = []
    for binding in bindings:
        member = members_by_id[binding["member_ref"]]
        source_ref = binding["source_ref"]
        if source_ref != _member_history_ref(member):
            raise ComparisonValidationError(
                f"deterministic evidence is not bound to its population member: "
                f"{requirement_id}"
            )
        if source_kinds.get(source_ref) != "EXPERIMENT_HISTORY":
            raise ComparisonValidationError(
                f"deterministic evidence does not bind a native construction source: "
                f"{requirement_id}"
            )
        resolved.append((binding, source_documents[source_ref]))
    return resolved


def _validate_deterministic_requirement(
    manifest: dict[str, Any],
    dimension: dict[str, Any],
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
    requirement_id = requirement["requirement_id"]
    method = check["method"]
    comparison_version = manifest["schema_version"]
    resolved = _resolve_exact_member_bindings(
        requirement, members, source_documents, source_kinds
    )
    history_refs = {binding["source_ref"] for binding, _ in resolved}

    if method == "FIXED_NATIVE_REQUIREMENT_PROJECTION_EQUALITY":
        if requirement_id not in FIXED_PROJECTION_REQUIREMENTS:
            raise ComparisonValidationError(
                f"fixed projection cannot establish substantive semantics: "
                f"{requirement_id}"
            )
        if any(set(binding) != {"member_ref", "source_ref"} for binding, _ in resolved):
            raise ComparisonValidationError(
                f"fixed projection binding carries unsupported selectors: "
                f"{requirement_id}"
            )
        projections = [
            project_native_comparison_requirement(requirement_id, document)
            for _, document in resolved
        ]
        expected_sources = history_refs
    elif method == "NATIVE_MEASUREMENT_DEFINITION_EQUALITY":
        if comparison_version != "1.0.0":
            raise ComparisonValidationError(
                "v1 native measurement selection is not permitted in comparison v2"
            )
        if requirement_id != "MEASUREMENT_DEFINITION_AND_UNITS":
            raise ComparisonValidationError(
                "native measurement projection is assigned to the wrong requirement"
            )
        projections = []
        for binding, document in resolved:
            if set(binding) != {"member_ref", "source_ref", "measurement_id"}:
                raise ComparisonValidationError(
                    "measurement definition binding is not exact"
                )
            measurement = _native_measurement(document, binding["measurement_id"])
            projections.append(
                {
                    "name": measurement["name"],
                    "unit": measurement["unit"],
                    "method": measurement["method"],
                }
            )
        expected_sources = history_refs
    elif method == "STRICT_EVIDENCE_MEASUREMENT_DEFINITION_COVERAGE_EQUALITY":
        if comparison_version != "2.0.0":
            raise ComparisonValidationError(
                "strict-evidence coverage is not permitted in comparison v1"
            )
        if requirement_id != "MEASUREMENT_DEFINITION_AND_UNITS":
            raise ComparisonValidationError(
                "strict-evidence coverage is assigned to the wrong requirement"
            )
        if any(
            set(binding) != {"member_ref", "source_ref"}
            for binding, _ in resolved
        ):
            raise ComparisonValidationError(
                "strict-evidence coverage binding carries unsupported selectors"
            )
        measurements_by_member: dict[str, list[Mapping[str, Any]]] = {
            binding["member_ref"]: [] for binding, _ in resolved
        }
        members_by_id = {member["member_id"]: member for member in members}
        for evidence in dimension["strict_evidence"]:
            member_ref = evidence["member_ref"]
            member = members_by_id[member_ref]
            history_ref = _member_history_ref(member)
            if evidence["native_measurement"]["source_ref"] != history_ref:
                raise ComparisonValidationError(
                    "strict-evidence coverage contains a cross-member native binding"
                )
            measurement = _native_measurement(
                source_documents[history_ref],
                evidence["native_measurement"]["measurement_id"],
            )
            measurements_by_member[member_ref].append(measurement)
        if any(not values for values in measurements_by_member.values()):
            raise ComparisonValidationError(
                "strict-evidence measurement-definition coverage is vacuous"
            )
        projections = [
            project_v2_native_measurement_definition_multiset(
                measurements_by_member[binding["member_ref"]]
            )
            for binding, _ in resolved
        ]
        expected_sources = history_refs
    elif method == "INDEPENDENT_NATIVE_PROVENANCE_SUFFICIENCY":
        if requirement_id != "RECONSTRUCTABLE_PROVENANCE":
            raise ComparisonValidationError(
                "native provenance sufficiency is assigned to the wrong requirement"
            )
        cited_derivations: set[str] = set()
        for binding, document in resolved:
            if set(binding) != {
                "member_ref",
                "source_ref",
                "derivation_chain_refs",
            }:
                raise ComparisonValidationError("provenance binding is not exact")
            native_refs = document.get("derivation_chain_refs", [])
            governed_refs = [
                resolve_native_derivation_source_ref(
                    manifest, binding["source_ref"], native_ref
                )
                for native_ref in native_refs
            ]
            if binding["derivation_chain_refs"] != governed_refs:
                raise ComparisonValidationError(
                    "provenance binding does not preserve native derivation identities"
                )
            for ref in governed_refs:
                if source_kinds.get(ref) != "DERIVATION_CHAIN":
                    raise ComparisonValidationError(
                        f"native provenance does not resolve to a governed chain: {ref}"
                    )
                cited_derivations.add(ref)
        expected_sources = history_refs | cited_derivations
        projections = []
    else:
        raise ComparisonValidationError(
            f"unsupported deterministic requirement method: {method}"
        )

    if set(requirement["source_refs"]) != expected_sources:
        raise ComparisonValidationError(
            f"deterministic requirement sources differ from its exact bindings: "
            f"{requirement_id}"
        )
    canonical_projections = [
        value if isinstance(value, (list, tuple)) else _canonical_json(value)
        for value in projections
    ]
    if canonical_projections and any(
        value != canonical_projections[0] for value in canonical_projections[1:]
    ):
        raise ComparisonValidationError(
            f"fixed native eligibility projections differ: {requirement_id}"
        )


def _validate_review_attestation(
    manifest: dict[str, Any],
    dimension: dict[str, Any],
    requirement: dict[str, Any],
    review_ref: str,
    derivation_refs: list[str],
    source_kinds: dict[str, str],
    source_documents: dict[str, dict[str, Any]],
    expected_disposition: str,
) -> None:
    label = f"review attestation for {requirement['requirement_id']}"
    if source_kinds.get(review_ref) != "COMPARISON_REVIEW":
        raise ComparisonValidationError(f"{label} is not a typed comparison review")
    review = source_documents[review_ref]
    subject = review["subject"]
    expected_subject = {
        "comparison_id": manifest["comparison_id"],
        "comparison_revision": manifest["revision"],
        "dimension_id": dimension["dimension_id"],
        "dimension_revision": dimension["revision"],
        "requirement_id": requirement["requirement_id"],
    }
    if subject != expected_subject or review["disposition"] != expected_disposition:
        raise ComparisonValidationError(f"{label} has the wrong exact subject or disposition")
    if not derivation_refs:
        raise ComparisonValidationError(f"{label} lacks derivation provenance")
    if review["derivation_chain_refs"] != derivation_refs:
        raise ComparisonValidationError(f"{label} changes its derivation identities")
    expected_reviewed = [
        _member_history_ref(member) for member in dimension["population_members"]
    ]
    if review["reviewed_source_refs"] != expected_reviewed:
        raise ComparisonValidationError(f"{label} changes its exact reviewed sources")
    expected_sources = set(expected_reviewed) | {review_ref, *derivation_refs}
    if set(requirement["source_refs"]) != expected_sources:
        raise ComparisonValidationError(f"{label} sources do not match its attestation")
    for ref in derivation_refs:
        if source_kinds.get(ref) != "DERIVATION_CHAIN":
            raise ComparisonValidationError(
                f"{label} cites a non-derivation as its derivation"
            )
    matching_steps = [
        step
        for ref in derivation_refs
        for step in source_documents[ref]["steps"]
        if step["operation_kind"] == "INTERPRETIVE"
        and step["output_epistemic_status"] == "INTERPRETIVE"
        and step["output_ref"] == f"review:{review_ref}"
        and set(step["input_refs"]) == set(expected_reviewed)
    ]
    if len(matching_steps) != 1:
        raise ComparisonValidationError(
            f"{label} lacks one exact human-review derivation output"
        )


def _validate_not_applicable_requirement(
    manifest: dict[str, Any],
    dimension: dict[str, Any],
    requirement: dict[str, Any],
    comparability: dict[str, Any],
    members: list[dict[str, Any]],
    source_kinds: dict[str, str],
    source_documents: dict[str, dict[str, Any]],
) -> None:
    basis = requirement["not_applicable_basis"]
    if basis["basis_kind"] == "DETERMINISTIC_EXACT_SOURCE_VALUE":
        check = basis["deterministic_check"]
        if check["method"] != "FIXED_NATIVE_REQUIREMENT_APPLICABILITY_FALSE":
            raise ComparisonValidationError(
                "deterministic non-applicability uses an unsupported method"
            )
        check_requirement = {
            **requirement,
            "deterministic_check": {
                "method": "FIXED_NATIVE_REQUIREMENT_PROJECTION_EQUALITY",
                "evidence_bindings": check["evidence_bindings"],
            },
        }
        resolved = _resolve_exact_member_bindings(
            check_requirement, members, source_documents, source_kinds
        )
        if set(requirement["source_refs"]) != {
            binding["source_ref"] for binding, _ in resolved
        }:
            raise ComparisonValidationError(
                "deterministic non-applicability sources differ from bindings"
            )
        applicability_key = requirement["requirement_id"]
        if any(
            set(binding) != {"member_ref", "source_ref"}
            or document["parameters"].get("requirement_applicability", {}).get(
                applicability_key
            )
            is not False
            for binding, document in resolved
        ):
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
    _validate_review_attestation(
        manifest,
        dimension,
        requirement,
        basis["review_attestation_ref"],
        basis["derivation_chain_refs"],
        source_kinds,
        source_documents,
        "NOT_APPLICABLE",
    )


def _validate_dimension_semantics(
    manifest: dict[str, Any],
    dimension: dict[str, Any],
    source_documents: dict[str, dict[str, Any]],
) -> None:
    comparison_version = manifest["schema_version"]
    source_key = "source_ref" if comparison_version == "2.0.0" else "record_ref"
    known_sources = {
        source[source_key]: source["source_kind"]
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
        history_ref = _member_history_ref(member)
        if history_ref not in manifest["experiment_history_refs"]:
            raise ComparisonValidationError(
                "population experiment history is outside manifest"
            )
        if member["execution_profile_ref"] != execution_profile_ref(history_ref):
            raise ComparisonValidationError(
                "population execution profile is not derived from its native history"
            )
        history = source_documents[history_ref]
        if member["capability_ref"] not in history["capability_refs"]:
            raise ComparisonValidationError(
                "population history is not affiliated with the member capability"
            )
        required_member_sources = {
            member["capability_ref"],
            member["execution_profile_ref"],
            history_ref,
        }
        dossier_ref = member.get("dossier_ref")
        if dossier_ref is not None:
            if dossier_ref not in manifest["dossier_refs"]:
                raise ComparisonValidationError("population dossier is outside manifest")
            dossier = source_documents[dossier_ref]
            if dossier["capability_ref"] != member["capability_ref"]:
                raise ComparisonValidationError(
                    "population dossier is affiliated with another capability"
                )
            if history_ref not in dossier["evidence"]["experiment_refs"]:
                raise ComparisonValidationError(
                    "population dossier omits the member experiment revision"
                )
            required_member_sources.add(dossier_ref)
        if not required_member_sources.issubset(dimension_sources):
            raise ComparisonValidationError(
                "dimension omits an exact population-layer source"
            )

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
    deferred_coverage_requirements: list[dict[str, Any]] = []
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
                manifest,
                dimension,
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
            if "review_attestation_ref" in requirement:
                raise ComparisonValidationError(
                    f"established requirement mixes deterministic and review paths: "
                    f"{requirement['requirement_id']}"
                )
            if (
                comparison_version == "2.0.0"
                and requirement["deterministic_check"]["method"]
                == "STRICT_EVIDENCE_MEASUREMENT_DEFINITION_COVERAGE_EQUALITY"
            ):
                deferred_coverage_requirements.append(requirement)
            else:
                _validate_deterministic_requirement(
                    manifest,
                    dimension,
                    requirement,
                    members,
                    source_documents,
                    known_references,
                )
        elif (
            comparability["basis_kind"] == "INDEPENDENT_INTERPRETIVE_REVIEW"
            and "review_attestation_ref" in requirement
        ):
            _validate_review_attestation(
                manifest,
                dimension,
                requirement,
                requirement["review_attestation_ref"],
                comparability["derivation_chain_refs"],
                known_references,
                source_documents,
                "ESTABLISHED",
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
            if known_references[ref] == "COMPARISON_REVIEW"
        }
        if not review_sources:
            raise ComparisonValidationError(
                "interpretive comparability lacks a typed independent-review source"
            )
        if any(
            known_references[ref] != "DERIVATION_CHAIN"
            for ref in comparability["derivation_chain_refs"]
        ):
            raise ComparisonValidationError(
                "interpretive comparability cites a non-derivation as its derivation"
            )

    member_id_set = set(member_ids)
    members_by_id = {member["member_id"]: member for member in members}

    def validate_measurement_binding(
        item: dict[str, Any], label: str
    ) -> tuple[str, dict[str, Any], dict[str, Any]]:
        member = members_by_id[item["member_ref"]]
        binding = item["native_measurement"]
        history_ref = _member_history_ref(member)
        if binding["source_ref"] != history_ref:
            raise ComparisonValidationError(
                f"{label} is bound to another member's experiment history"
            )
        measurement = _native_measurement(
            source_documents[history_ref], binding["measurement_id"]
        )
        derivations = item["derivation_chain_refs"]
        native_derivation = measurement.get("derivation_chain_ref")
        expected_derivations = (
            [
                resolve_native_derivation_source_ref(
                    manifest, history_ref, native_derivation
                )
            ]
            if native_derivation
            else []
        )
        if derivations != expected_derivations:
            raise ComparisonValidationError(
                f"{label} does not preserve its native derivation identity"
            )
        if native_derivation and native_derivation not in source_documents[
            history_ref
        ].get("derivation_chain_refs", []):
            raise ComparisonValidationError(
                f"{label} derivation is absent from its native history provenance"
            )
        expected_sources = {history_ref, *derivations}
        if set(item["source_refs"]) != expected_sources:
            raise ComparisonValidationError(
                f"{label} sources differ from its exact native binding"
            )
        for ref in derivations:
            if (
                ref not in dimension_sources
                or known_references.get(ref) != "DERIVATION_CHAIN"
            ):
                raise ComparisonValidationError(
                    f"{label} cites an ungoverned derivation chain"
                )
        return history_ref, measurement, member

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
        _, measurement, _ = validate_measurement_binding(
            evidence, "strict evidence"
        )
        if evidence["evidence_kind"] == "STRICT_MEASUREMENT":
            validate_native_strict_measurement_evidence(
                history_ref=evidence["native_measurement"]["source_ref"],
                history_document=source_documents[
                    evidence["native_measurement"]["source_ref"]
                ],
                evidence=evidence,
                derivation_documents={
                    ref: source_documents[ref]
                    for ref in evidence["derivation_chain_refs"]
                },
            )
        else:
            if (
                evidence["measurement_name"] != measurement["name"]
                or evidence["state"] != measurement["observation_state"]
                or evidence["reason"] != measurement["method"]
                or "value" in measurement
            ):
                raise ComparisonValidationError(
                    "unavailable strict evidence contradicts its native observation"
                )
    _require_unique(evidence_ids, "strict evidence identity")

    # Coverage is intentionally evaluated only after every selected strict item has
    # passed the normal native-content and exact-occurrence validation above.
    for requirement in deferred_coverage_requirements:
        _validate_deterministic_requirement(
            manifest,
            dimension,
            requirement,
            members,
            source_documents,
            known_references,
        )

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
        history_ref, measurement, _ = validate_measurement_binding(
            diagnostic, "diagnostic"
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
        expected_output = f"diagnostic:{diagnostic['diagnostic_id']}"
        measurement_input = (
            f"measurement:{history_ref}#"
            f"{diagnostic['native_measurement']['measurement_id']}"
        )
        result_steps = [
            step
            for ref in diagnostic["derivation_chain_refs"]
            for step in source_documents[ref]["steps"]
            if step["operation_kind"] == "DETERMINISTIC"
            and step["output_ref"] == expected_output
            and set(step["input_refs"]) == {algorithm_identity, measurement_input}
        ]
        if (
            diagnostic["derivation_output_ref"] != expected_output
            or len(result_steps) != 1
            or result_steps[0]["output_epistemic_status"]
            != diagnostic["inherited_epistemic_status"]
        ):
            raise ComparisonValidationError(
                "diagnostic is not bound to one exact deterministic result output"
            )
        expected_content = {
            "diagnostic_name": measurement["name"],
            "value": measurement.get("value"),
            "unit": measurement["unit"],
        }
        actual_content = {
            "diagnostic_name": diagnostic["diagnostic_name"],
            "value": diagnostic["value"],
            "unit": diagnostic.get("unit"),
        }
        if measurement["observation_state"] != "MEASURED" or actual_content != expected_content:
            raise ComparisonValidationError(
                "diagnostic changes its native deterministic result content"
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
        member = members_by_id[failure["member_ref"]]
        history_ref = _member_history_ref(member)
        binding = failure["native_failure"]
        if binding["source_ref"] != history_ref:
            raise ComparisonValidationError(
                "failure is bound to another member's experiment history"
            )
        matches = [
            item
            for item in source_documents[history_ref]["results"]["failures"]
            if item["failure_id"] == binding["failure_id"]
        ]
        if len(matches) != 1 or failure["failure_id"] != binding["failure_id"]:
            raise ComparisonValidationError(
                "failure native identity does not resolve exactly once"
            )
        native_failure = matches[0]
        if (
            failure["classification"] != native_failure["classification"]
            or failure["description"] != native_failure["description"]
        ):
            raise ComparisonValidationError(
                "failure changes native classification or description"
            )
        expected_stage = FAILURE_STAGE_BY_CLASSIFICATION.get(
            native_failure["classification"]
        )
        if expected_stage is None or failure["execution_stage"] != expected_stage:
            raise ComparisonValidationError(
                "failure stage is not the closed mapping of native classification"
            )
        native_locators = native_failure["derivation_chain_refs"]
        if not isinstance(native_locators, list):
            native_locators = []
        native_derivations = (
            [
                resolve_native_derivation_source_ref(
                    manifest, history_ref, native_locator
                )
                for native_locator in native_locators
            ]
            if comparison_version == "2.0.0"
            else native_locators
        )
        if set(failure["source_refs"]) != {history_ref, *native_derivations}:
            raise ComparisonValidationError(
                "failure sources do not preserve native failure provenance"
            )
        if any(
            ref
            not in source_documents[history_ref].get("derivation_chain_refs", [])
            for ref in native_locators
        ):
            raise ComparisonValidationError(
                "failure derivation is absent from native history provenance"
            )
        if any(
            ref not in dimension_sources
            or known_references.get(ref) != "DERIVATION_CHAIN"
            for ref in native_derivations
        ):
            raise ComparisonValidationError(
                "failure cites an ungoverned native derivation"
            )
        expected_failure_output = (
            f"failure:{history_ref}#{binding['failure_id']}"
        )
        if native_derivations and not any(
            step["output_ref"] == expected_failure_output
            and step["output_epistemic_status"] == "OBSERVED"
            for ref in native_derivations
            for step in source_documents[ref]["steps"]
        ):
            raise ComparisonValidationError(
                "failure derivation does not emit the exact native failure"
            )
        if failure["causal_attribution"] != "NOT_DETERMINABLE_FROM_RECORD":
            raise ComparisonValidationError(
                "comparison v1 has no typed causal-attestation basis"
            )
        if failure["attribution_evidence_refs"]:
            raise ComparisonValidationError(
                "indeterminate causal attribution cannot cite causal evidence"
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
    comparison_version = manifest.get("schema_version")
    validators = _comparison_validators(repository_root, comparison_version)
    validators["comparison_manifest"].validate(manifest)
    source_documents = (
        _validate_source_freeze_v1(repository_root, manifest)
        if comparison_version == "1.0.0"
        else _validate_source_freeze_v2(repository_root, manifest)
    )

    references = manifest["dimension_record_refs"]
    artifact_refs = [reference["artifact_ref"] for reference in references]
    dimension_ids = [reference["dimension_id"] for reference in references]
    _require_unique(artifact_refs, "dimension artifact reference")
    _require_unique(dimension_ids, "dimension identity")
    if comparison_version == "2.0.0":
        for artifact_ref in artifact_refs:
            _canonical_v2_repository_ref(
                artifact_ref, "dimension artifact reference"
            )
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
