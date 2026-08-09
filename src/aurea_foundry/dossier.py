"""Deterministic Phase-6 capability-dossier assembly and source validation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator


CAPABILITY_ID = "CAP-QWEN3-4B-GGUF-Q4-K-M-001"
DOSSIER_ID = "DOS-QWEN3-4B-GGUF-Q4-K-M-001"
REVIEWED_BASELINE = "3518dd811616f95d2a27a0499024ebb89b5a608f"
MANIFEST_PATH = (
    "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/"
    "capability-manifest.v1.json"
)
RUNTIME_PATH = (
    "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/"
    "runtime-provenance.v1.json"
)
EXPERIMENT_REFS = (
    "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1",
    "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1",
    "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2",
    "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@2",
)
EXPERIMENT_PATHS = {
    experiment_ref: (
        "experiments/qwen3-4b-pilot-v1/records/"
        f"{experiment_ref.split('@', 1)[0]}/revision-{experiment_ref.split('@', 1)[1]}/"
        "experiment-record.v1.json"
    )
    for experiment_ref in EXPERIMENT_REFS
}
RESOURCE_NAMES = frozenset(
    {
        "candidate invocation duration",
        "condition procedure duration",
        "peak process-attributable Vulkan VRAM",
        "server PeakWorkingSetSize",
        "server PrivateUsage",
        "temporary server startup/load duration",
    }
)
STANDING = {
    "admitted_to_aurea": False,
    "score_exportable_to_arbitration": False,
    "trust_weight_exportable": False,
    "corroboration_weight_exportable": False,
}
PROHIBITED_ROLES = (
    "truth arbiter",
    "evidence adjudicator",
    "collapse-pressure producer",
    "trust-weight source",
    "arbitration-weight source",
    "corroboration-weight source",
    "goal authority",
    "action authority",
    "AUREA Core store writer",
    "model/tool-directed AUREA egress mechanism",
)
CANDIDATE_ROLES = ("candidate externally invoked local generative assertion source",)
BAR_IMPLICATIONS = {"status": "NOT_ASSESSED", "items": []}


class DossierValidationError(ValueError):
    """The dossier or its frozen source population is inconsistent."""


def canonical_json_bytes(value: Any) -> bytes:
    """Return deterministic compact JSON bytes for identities."""

    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def artifact_json_bytes(value: Any) -> bytes:
    """Return deterministic readable JSON artifact bytes."""

    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _experiment_ref(record: dict[str, Any]) -> str:
    return f"{record['experiment_id']}@{record['revision']}"


def _load_sources(repository_root: Path) -> dict[str, dict[str, Any]]:
    sources = {
        experiment_ref: load_json(repository_root / path)
        for experiment_ref, path in EXPERIMENT_PATHS.items()
    }
    for experiment_ref, record in sources.items():
        if _experiment_ref(record) != experiment_ref:
            raise DossierValidationError(
                f"experiment source identity mismatch for {experiment_ref}"
            )
        if record.get("capability_refs") != [CAPABILITY_ID]:
            raise DossierValidationError(
                f"experiment {experiment_ref} does not declare {CAPABILITY_ID}"
            )
    return sources


def _ordered_unique(values: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(values))


def _derivation_paths(sources: dict[str, dict[str, Any]]) -> list[str]:
    paths: list[str] = []
    for experiment_ref in EXPERIMENT_REFS:
        record_path = Path(EXPERIMENT_PATHS[experiment_ref])
        for reference in sources[experiment_ref].get("derivation_chain_refs", []):
            if not isinstance(reference, str):
                raise DossierValidationError(
                    f"{experiment_ref} has unavailable top-level derivation provenance"
                )
            paths.append((record_path.parent / reference).as_posix())
    if len(paths) != len(set(paths)):
        raise DossierValidationError("resolved derivation paths are not unique")
    return paths


def _failure_entries(sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    failed_ref = "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1"
    failed_record = sources[failed_ref]
    if failed_record["status"] != "FAILED":
        raise DossierValidationError(f"{failed_ref} is not the accepted FAILED history")
    failures = failed_record["results"]["failures"]
    if len(failures) != 1 or failures[0]["classification"] != "FAILED_EXECUTOR":
        raise DossierValidationError(
            f"{failed_ref} no longer contains the accepted procedure failure"
        )
    source = failures[0]
    provenance = source["derivation_chain_refs"]
    if not isinstance(provenance, dict) or provenance.get("state") != (
        "NOT_DETERMINABLE_FROM_RECORD"
    ):
        raise DossierValidationError(
            "TEMPZERO revision 1 must retain unavailable derivation provenance"
        )
    return [
        {
            "failure_ref": source["failure_id"],
            "experiment_ref": failed_ref,
            "case_ref": source["case_ref"],
            "description": source["description"],
            "derivation_chain_refs": provenance,
        }
    ]


def _repeatability_entries(
    sources: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for experiment_ref in EXPERIMENT_REFS:
        record = sources[experiment_ref]
        if record["status"] == "COMPLETED":
            repeatability = record["repeatability"]
            assessment = (
                "REPEATED_IDENTICALLY"
                if repeatability["identical_observations"]
                else "REPEATED_WITH_VARIATION"
            )
            entries.append(
                {
                    "experiment_ref": experiment_ref,
                    "assessment": assessment,
                    "attempt_count": repeatability["attempt_count"],
                    "notes": repeatability["variation_notes"],
                }
            )
        else:
            if "repeatability" in record:
                raise DossierValidationError(
                    f"failed history {experiment_ref} unexpectedly claims repeatability"
                )
            entries.append(
                {
                    "experiment_ref": experiment_ref,
                    "assessment": {
                        "state": "NOT_DETERMINABLE_FROM_RECORD",
                        "reason": (
                            "The accepted procedure failed before repeatability was "
                            "established."
                        ),
                    },
                    "notes": "Unavailable for this exact failed experiment revision.",
                }
            )
    return entries


def _missing_reason(measurement: dict[str, Any]) -> str:
    unit = measurement.get("unit")
    if isinstance(unit, dict) and unit.get("state") == (
        "NOT_DETERMINABLE_FROM_RECORD"
    ):
        return unit["reason"]
    raise DossierValidationError(
        f"missing measurement {measurement.get('measurement_id')} has no reason"
    )


def _resource_entries(sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for experiment_ref in EXPERIMENT_REFS:
        for measurement in sources[experiment_ref]["results"]["measurements"]:
            name = measurement["name"]
            if name == "deterministic expectation match":
                continue
            if name not in RESOURCE_NAMES:
                raise DossierValidationError(
                    f"unclassified resource measurement {name!r} in {experiment_ref}"
                )
            entry = {
                "resource": name,
                "observation_state": measurement["observation_state"],
                "unit": measurement["unit"],
                "experiment_ref": experiment_ref,
                "measurement_ref": measurement["measurement_id"],
            }
            if measurement["observation_state"] == "MEASURED":
                value = measurement.get("value")
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise DossierValidationError(
                        f"resource {measurement['measurement_id']} is not numeric"
                    )
                entry["value"] = value
            elif measurement["observation_state"] == (
                "NOT_DETERMINABLE_FROM_RECORD"
            ):
                entry["value"] = {
                    "state": "NOT_DETERMINABLE_FROM_RECORD",
                    "reason": _missing_reason(measurement),
                }
            else:
                raise DossierValidationError(
                    f"unsupported resource state in {measurement['measurement_id']}"
                )
            entries.append(entry)
    return entries


def _verify_strict_history(sources: dict[str, dict[str, Any]]) -> None:
    for experiment_ref in EXPERIMENT_REFS:
        record = sources[experiment_ref]
        if record["status"] != "COMPLETED":
            continue
        comparisons = [
            measurement
            for measurement in record["results"]["measurements"]
            if measurement["name"] == "deterministic expectation match"
        ]
        if len(comparisons) != 36 or any(
            measurement.get("value") is not False for measurement in comparisons
        ):
            raise DossierValidationError(
                f"{experiment_ref} no longer carries the accepted strict 0/36 result"
            )


def build_dossier(repository_root: Path) -> dict[str, Any]:
    """Derive the authorized dossier from accepted immutable records."""

    repository_root = repository_root.resolve()
    capability_manifest = load_json(repository_root / MANIFEST_PATH)
    if capability_manifest.get("capability_id") != CAPABILITY_ID:
        raise DossierValidationError("capability manifest identity mismatch")
    sources = _load_sources(repository_root)
    _verify_strict_history(sources)
    case_refs = _ordered_unique(
        case_ref
        for experiment_ref in EXPERIMENT_REFS
        for case_ref in sources[experiment_ref]["case_refs"]
    )
    return {
        "schema_version": "2.0.0",
        "dossier_id": DOSSIER_ID,
        "revision": 1,
        "capability_ref": CAPABILITY_ID,
        "manifest_ref": MANIFEST_PATH,
        "evidence": {
            "experiment_refs": list(EXPERIMENT_REFS),
            "case_refs": case_refs,
            "artifact_refs": [MANIFEST_PATH, RUNTIME_PATH],
        },
        "failures": _failure_entries(sources),
        "resource_use": _resource_entries(sources),
        "repeatability": _repeatability_entries(sources),
        "candidate_roles": list(CANDIDATE_ROLES),
        "prohibited_roles": list(PROHIBITED_ROLES),
        "bar_implications": dict(BAR_IMPLICATIONS),
        "derivation_chain_refs": _derivation_paths(sources),
        "limitations": [
            (
                "The three completed histories each retain 0/36 deterministic "
                "expectation matches under their frozen strict assessor; this dossier "
                "does not normalize or reassess candidate output."
            ),
            (
                "TEMPZERO revision 1 is an accepted procedure/control failure, not a "
                "measured candidate-performance failure."
            ),
            (
                "Accepted post-hoc wrapper diagnostics are not included as dossier "
                "evidence and do not alter strict experiment history."
            ),
            (
                "Candidate-role language grants no Ruling-70 ingress authorization, "
                "consumer selection, integration authority, or model-directed egress."
            ),
        ],
        "standing": dict(STANDING),
    }


def expected_source_paths(
    sources: dict[str, dict[str, Any]],
) -> list[str]:
    """Return the exact ordered source population implied by accepted records."""

    return [
        MANIFEST_PATH,
        RUNTIME_PATH,
        *(EXPERIMENT_PATHS[reference] for reference in EXPERIMENT_REFS),
        *_derivation_paths(sources),
    ]


def build_source_manifest(repository_root: Path) -> dict[str, Any]:
    repository_root = repository_root.resolve()
    sources = _load_sources(repository_root)
    entries = []
    for path in expected_source_paths(sources):
        source = repository_root / path
        if not source.is_file():
            raise DossierValidationError(f"missing dossier source: {path}")
        entries.append(
            {
                "path": path,
                "sha256": sha256_bytes(source.read_bytes()),
            }
        )
    return {
        "source_manifest_version": "1.0.0",
        "source_manifest_id": "DOS-QWEN3-4B-GGUF-Q4-K-M-001-SOURCES-V1",
        "dossier_id": DOSSIER_ID,
        "reviewed_construction_baseline": REVIEWED_BASELINE,
        "hash_algorithm": "sha256",
        "source_files": entries,
        "source_aggregate_sha256": sha256_bytes(canonical_json_bytes(entries)),
        "standing": "SOURCE_IDENTITY_ONLY_NO_AUTHORITY",
    }


def validate_source_manifest(
    repository_root: Path,
    manifest: dict[str, Any],
    sources: dict[str, dict[str, Any]],
) -> None:
    expected_keys = {
        "source_manifest_version",
        "source_manifest_id",
        "dossier_id",
        "reviewed_construction_baseline",
        "hash_algorithm",
        "source_files",
        "source_aggregate_sha256",
        "standing",
    }
    if set(manifest) != expected_keys:
        raise DossierValidationError("source manifest vocabulary is not closed")
    expected_metadata = {
        "source_manifest_version": "1.0.0",
        "source_manifest_id": "DOS-QWEN3-4B-GGUF-Q4-K-M-001-SOURCES-V1",
        "dossier_id": DOSSIER_ID,
        "reviewed_construction_baseline": REVIEWED_BASELINE,
        "hash_algorithm": "sha256",
        "standing": "SOURCE_IDENTITY_ONLY_NO_AUTHORITY",
    }
    if any(manifest.get(key) != value for key, value in expected_metadata.items()):
        raise DossierValidationError("source manifest metadata mismatch")
    expected_paths = expected_source_paths(sources)
    entries = manifest["source_files"]
    if [entry.get("path") for entry in entries] != expected_paths:
        raise DossierValidationError("source set or ordering differs from records")
    if manifest.get("source_aggregate_sha256") != sha256_bytes(
        canonical_json_bytes(entries)
    ):
        raise DossierValidationError("source aggregate identity mismatch")
    for entry in entries:
        if set(entry) != {"path", "sha256"}:
            raise DossierValidationError("source entry vocabulary is not closed")
        path = repository_root / entry["path"]
        if not path.is_file() or sha256_bytes(path.read_bytes()) != entry["sha256"]:
            raise DossierValidationError(f"source byte identity mismatch: {entry['path']}")


def _validate_derivations(repository_root: Path, paths: list[str]) -> None:
    schema = load_json(repository_root / "schemas/derivation-chain.v1.schema.json")
    validator = Draft202012Validator(schema)
    for path in paths:
        source = repository_root / path
        if not source.is_file():
            raise DossierValidationError(f"nonexistent derivation reference: {path}")
        validator.validate(load_json(source))


def validate_dossier(
    repository_root: Path,
    dossier: dict[str, Any],
    source_manifest: dict[str, Any],
) -> None:
    """Apply Draft 2020-12 plus source-bound semantic validation."""

    repository_root = repository_root.resolve()
    schema = load_json(repository_root / "schemas/capability-dossier.v2.schema.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(dossier)
    if dossier.get("dossier_id") != DOSSIER_ID:
        raise DossierValidationError("dossier identity mismatch")
    if dossier.get("capability_ref") != CAPABILITY_ID:
        raise DossierValidationError("dossier capability mismatch")
    if dossier.get("manifest_ref") != MANIFEST_PATH:
        raise DossierValidationError("dossier manifest reference mismatch")
    capability_manifest = load_json(repository_root / dossier["manifest_ref"])
    if capability_manifest.get("capability_id") != dossier["capability_ref"]:
        raise DossierValidationError("manifest and dossier capability differ")
    sources = _load_sources(repository_root)
    validate_source_manifest(repository_root, source_manifest, sources)
    if dossier["evidence"]["experiment_refs"] != list(EXPERIMENT_REFS):
        raise DossierValidationError("experiment references are not the authorized set")
    if any("@" not in reference for reference in dossier["evidence"]["experiment_refs"]):
        raise DossierValidationError("unrevisioned experiment reference")
    expected_case_refs = _ordered_unique(
        case_ref
        for experiment_ref in EXPERIMENT_REFS
        for case_ref in sources[experiment_ref]["case_refs"]
    )
    if dossier["evidence"]["case_refs"] != expected_case_refs:
        raise DossierValidationError("case references differ from source records")
    if dossier["evidence"]["artifact_refs"] != [MANIFEST_PATH, RUNTIME_PATH]:
        raise DossierValidationError("artifact references differ from frozen provenance")
    if dossier["failures"] != _failure_entries(sources):
        raise DossierValidationError("dossier failures differ from accepted source")
    expected_repeatability = _repeatability_entries(sources)
    if dossier["repeatability"] != expected_repeatability:
        raise DossierValidationError("repeatability differs from exact source histories")
    scopes = [entry["experiment_ref"] for entry in dossier["repeatability"]]
    if len(scopes) != len(set(scopes)):
        raise DossierValidationError("duplicate repeatability scope")
    if dossier["resource_use"] != _resource_entries(sources):
        raise DossierValidationError("resource evidence differs from source measurements")
    expected_derivations = _derivation_paths(sources)
    if dossier["derivation_chain_refs"] != expected_derivations:
        raise DossierValidationError("derivation references differ from source records")
    _validate_derivations(repository_root, expected_derivations)
    if dossier["standing"] != STANDING:
        raise DossierValidationError("standing boundary changed")
    if dossier["candidate_roles"] != list(CANDIDATE_ROLES):
        raise DossierValidationError("candidate role differs from authorized scope")
    if dossier["prohibited_roles"] != list(PROHIBITED_ROLES):
        raise DossierValidationError("prohibited-role boundary changed")
    if dossier["bar_implications"] != BAR_IMPLICATIONS:
        raise DossierValidationError("BAR implications exceed NOT_ASSESSED")
    serialized_refs = canonical_json_bytes(
        {
            "capability_ref": dossier["capability_ref"],
            "experiment_refs": dossier["evidence"]["experiment_refs"],
            "artifact_refs": dossier["evidence"]["artifact_refs"],
        }
    ).decode("utf-8")
    if "WEAK-ANCHOR" in serialized_refs or "0.6B" in serialized_refs:
        raise DossierValidationError("weak-anchor evidence contaminated the dossier")
    _verify_strict_history(sources)


def generate_dossier(repository_root: Path, output_directory: Path) -> tuple[Path, Path]:
    """Generate, validate, and write the two deterministic durable artifacts."""

    repository_root = repository_root.resolve()
    dossier_path = output_directory / "capability-dossier.v2.json"
    source_manifest_path = output_directory / "source-manifest.v1.json"
    existing = (dossier_path.is_file(), source_manifest_path.is_file())
    if any(existing) and not all(existing):
        raise DossierValidationError("partial durable dossier output already exists")
    if all(existing):
        existing_dossier = load_json(dossier_path)
        existing_manifest = load_json(source_manifest_path)
        validate_dossier(repository_root, existing_dossier, existing_manifest)
    else:
        existing_dossier = None
        existing_manifest = None

    dossier = build_dossier(repository_root)
    source_manifest = build_source_manifest(repository_root)
    validate_dossier(repository_root, dossier, source_manifest)
    if existing_dossier is not None:
        if artifact_json_bytes(existing_dossier) != artifact_json_bytes(dossier):
            raise DossierValidationError("durable dossier differs from regeneration")
        if artifact_json_bytes(existing_manifest) != artifact_json_bytes(source_manifest):
            raise DossierValidationError(
                "durable source manifest differs from regeneration"
            )
        return dossier_path, source_manifest_path

    output_directory.mkdir(parents=True, exist_ok=True)
    dossier_path.write_bytes(artifact_json_bytes(dossier))
    source_manifest_path.write_bytes(artifact_json_bytes(source_manifest))
    return dossier_path, source_manifest_path
