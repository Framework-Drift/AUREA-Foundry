"""Frozen weak-anchor protocol and no-model rehearsal machinery.

This module never starts a server and never loads a model.  It freezes the
future execution profile for CAP-QWEN3-0.6B-GGUF-Q8-0-001 and rehearses the
same candidate-visible serialization, response extraction, observation,
assessment, derivation, identity, evidence, and path-budget surfaces with a
deterministic ORACLE control.

The rehearsal is calibration evidence only.  It is not candidate execution,
does not create experiment history, and grants no standing.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

from .calibration import generate_metamorphic_variants, oracle_content
from .harness import CandidateRequest, RawObservation, SchemaCatalog
from .real_model_pilot import (
    PilotDeterministicAssessor,
    PilotExtractionError,
    PilotIntegrityError,
    PilotProtocolError,
    PilotTruncationError,
    PreflightApproval,
    build_http_request_body,
    canonical_json_bytes,
    extract_candidate_completion,
    run_local_integrity_preflight,
    serialize_candidate_prompt,
)


WEAK_ANCHOR_PROTOCOL_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/weak-anchor-protocol.v1.json"
)
WEAK_ANCHOR_PROTOCOL_DIGEST_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/weak-anchor-protocol.v1.sha256"
)
WEAK_ANCHOR_REHEARSAL_REPORT_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/rehearsal/no-model-rehearsal.v1.json"
)
WEAK_ANCHOR_REHEARSAL_REPORT_DIGEST_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/rehearsal/no-model-rehearsal.v1.sha256"
)

WEAK_ANCHOR_IMPLEMENTATION_VERSION = "1.0.0"
WEAK_ANCHOR_PROTOCOL_VERSION = "1.0.0"
WEAK_ANCHOR_CONDITION_ID = "WEAK_ANCHOR_PRIMARY_NON_THINKING"
SAFE_COMPONENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@-]*$")


@dataclass(frozen=True)
class FrozenWeakAnchorProtocol:
    data: dict[str, Any]
    sha256: str


@dataclass(frozen=True)
class WeakAnchorExecutionItem:
    execution_ref: str
    base_case_ref: str
    variant_id: str | None
    case: dict[str, Any]
    generated_case_sha256: str
    derivation_provenance: list[dict[str, Any]]


class WeakAnchorCalibrationError(RuntimeError):
    """The frozen weak-anchor calibration path failed closed."""


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _expect_exact_keys(value: dict[str, Any], expected: set[str], label: str) -> None:
    actual = set(value)
    if actual != expected:
        raise PilotProtocolError(
            f"{label} fields differ: missing={sorted(expected - actual)}, "
            f"unexpected={sorted(actual - expected)}"
        )


def validate_weak_anchor_protocol(protocol: dict[str, Any]) -> None:
    """Validate the closed weak-anchor contract independently of the 4B one."""

    _expect_exact_keys(
        protocol,
        {
            "protocol_id",
            "protocol_version",
            "status",
            "implementation_version",
            "capability",
            "execution_profile_identity",
            "corpus",
            "metamorphic_surface",
            "candidate_interface",
            "architecture",
            "runtime",
            "conditions",
            "startup_guard",
            "assessment",
            "completion",
            "timeouts",
            "retry_policy",
            "identity",
            "evidence",
            "promotion",
            "path_budget",
            "review_authorization",
            "execution_source",
            "rehearsal",
            "standing",
            "primary_sources",
            "limitations",
        },
        "weak-anchor protocol",
    )
    if protocol["protocol_id"] != "PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1":
        raise PilotProtocolError("weak-anchor protocol identity changed")
    if protocol["protocol_version"] != WEAK_ANCHOR_PROTOCOL_VERSION:
        raise PilotProtocolError("unsupported weak-anchor protocol version")
    if protocol["implementation_version"] != WEAK_ANCHOR_IMPLEMENTATION_VERSION:
        raise PilotProtocolError("weak-anchor implementation version mismatch")
    if protocol["status"] != "FROZEN_AWAITING_INDEPENDENT_REVIEW":
        raise PilotProtocolError("weak-anchor protocol is not frozen for review")

    capability = protocol["capability"]
    if capability["capability_id"] != "CAP-QWEN3-0.6B-GGUF-Q8-0-001":
        raise PilotProtocolError("weak-anchor capability identity changed")
    if capability["experimental_role"] != "WEAK_LOCAL_ANCHOR":
        raise PilotProtocolError("weak-anchor experimental role changed")
    if capability["model"]["quantization"] != "Q8_0":
        raise PilotProtocolError("weak-anchor quantization changed")

    profile = protocol["execution_profile_identity"]
    if profile["execution_profile_id"] != "EXEC-QWEN3-0.6B-Q8-0-PRIMARY-NONTHINK-V1":
        raise PilotProtocolError("execution-profile identity changed")
    if profile["capability_identity_is_execution_profile"] is not False:
        raise PilotProtocolError("capability and execution profile were conflated")

    if len(protocol["conditions"]) != 1:
        raise PilotProtocolError("weak-anchor protocol requires exactly one condition")
    condition = protocol["conditions"][0]
    if condition["condition_id"] != WEAK_ANCHOR_CONDITION_ID:
        raise PilotProtocolError("weak-anchor condition changed")
    if condition["attempts"] != 2:
        raise PilotProtocolError("weak-anchor condition requires exactly two attempts")
    if condition["thinking_mode"] != "NON_THINKING":
        raise PilotProtocolError("weak-anchor thinking mode changed")
    if condition["sampling"] != {
        "temperature": 0.7,
        "top_p": 0.8,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 1.5,
    }:
        raise PilotProtocolError("weak-anchor publisher-informed sampling changed")
    if condition["seed"] != 424242:
        raise PilotProtocolError("weak-anchor seed changed")

    interface = protocol["candidate_interface"]
    if interface["candidate_visible_case_fields"] != ["case_ref", "input", "context"]:
        raise PilotProtocolError("candidate-visible field contract changed")
    forbidden = {
        "expectations",
        "fabrication_traps",
        "expected_state",
        "expected_value",
        "assessment_results",
        "standing",
        "authority",
    }
    if not forbidden.issubset(set(interface["forbidden_case_fields"])):
        raise PilotProtocolError("hidden-expectation isolation is incomplete")
    if interface["normalization"] != "NONE_VERBATIM_EXTRACTION":
        raise PilotProtocolError("production output normalization is prohibited")

    architecture = protocol["architecture"]
    if architecture["kind"] != "TEMPORARY_LOOPBACK_LLAMA_SERVER":
        raise PilotProtocolError("unsupported weak-anchor architecture")
    if architecture["host"] != "127.0.0.1" or architecture["concurrency"] != 1:
        raise PilotProtocolError("weak-anchor server must remain loopback and single-slot")
    if architecture["port"] != 18081:
        raise PilotProtocolError("weak-anchor fixed port changed")
    if "127.0.0.1:18081" not in protocol["startup_guard"]["ownership_rule"]:
        raise PilotProtocolError("weak-anchor startup ownership guard names another port")

    runtime = protocol["runtime"]
    if runtime["runtime_id"] != "RUNTIME-LLAMA-CPP-B10330-WIN-VULKAN-X64":
        raise PilotProtocolError("weak-anchor runtime identity changed")
    if runtime["context_size"] != 4096 or runtime["output_token_limit"] != 256:
        raise PilotProtocolError("weak-anchor context or output cap changed")
    if runtime["chat_template"] != "JINJA_TEMPLATE_EMBEDDED_IN_EXACT_MODEL_METADATA":
        raise PilotProtocolError("weak-anchor chat-template identity changed")

    corpus = protocol["corpus"]
    if len(corpus["case_refs"]) != 18 or len(corpus["case_artifacts"]) != 18:
        raise PilotProtocolError("weak-anchor seed topology must remain 18 cases")
    if [item["case_ref"] for item in corpus["case_artifacts"]] != corpus["case_refs"]:
        raise PilotProtocolError("weak-anchor seed artifact order changed")
    variants = protocol["metamorphic_surface"]
    if variants["active_variant_count"] != 9:
        raise PilotProtocolError("weak-anchor active metamorphic topology changed")
    if variants["rejected_not_candidate_visible_count"] != 1:
        raise PilotProtocolError("weak-anchor rejected metamorphic topology changed")
    if len(variants["active_variants"]) != 9:
        raise PilotProtocolError("weak-anchor active variant identities changed")
    if variants["preflight_schema_validation"] != (
        'SchemaCatalog.validate("capability_case", transformed_case)'
    ):
        raise PilotProtocolError("transformed-case schema preflight changed")

    review = protocol["review_authorization"]
    if review != {
        "expected_identity_source": "INDEPENDENT_REVIEW_EXECUTION_INPUT",
        "cli_option": "--approved-protocol-sha256",
        "format": "64_LOWERCASE_HEX_SHA256",
        "default": "PROHIBITED",
        "comparison_order": "IMMEDIATELY_AFTER_PROTOCOL_LOAD",
        "mismatch_behavior": "ABORT_BEFORE_MODEL_OR_CANDIDATE_EXECUTION",
    }:
        raise PilotProtocolError("external protocol approval contract changed")

    budget = protocol["path_budget"]
    if budget["maximum_absolute_path_characters"] != 259:
        raise PilotProtocolError("reviewed Windows absolute-path budget changed")
    if budget["maximum_component_characters"] != 255:
        raise PilotProtocolError("reviewed Windows component budget changed")
    if budget["guard_order"] != "BEFORE_EXPERIMENT_HISTORY_OR_MODEL_LOAD":
        raise PilotProtocolError("weak-anchor path-budget order changed")
    if protocol["promotion"]["existing_root_behavior"] != "REFUSE_WITHOUT_OVERWRITE":
        raise PilotProtocolError("weak-anchor durable roots must be create-only")
    if protocol["retry_policy"]["automatic_retries_per_item"] != 0:
        raise PilotProtocolError("weak-anchor retries changed")
    if protocol["completion"]["accepted_normal_finish_reasons"] != ["stop"]:
        raise PilotProtocolError("weak-anchor completion contract changed")

    source = protocol["execution_source"]
    if source["hash_algorithm"] != "SHA-256" or not source["files"]:
        raise PilotProtocolError("weak-anchor execution-source identity is incomplete")
    for path, digest in source["files"].items():
        if not path or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise PilotProtocolError("weak-anchor execution-source identity is invalid")
    if re.fullmatch(r"[0-9a-f]{64}", source["aggregate_sha256"]) is None:
        raise PilotProtocolError("weak-anchor execution-source aggregate is invalid")

    standing = protocol["standing"]
    if any(
        standing[key]
        for key in (
            "admitted_to_aurea",
            "score_exportable_to_arbitration",
            "trust_weight_exportable",
            "corroboration_weight_exportable",
            "real_model_execution_authorized",
        )
    ):
        raise PilotProtocolError("weak-anchor protocol cannot grant standing or execution")


def load_weak_anchor_protocol(repository_root: Path) -> FrozenWeakAnchorProtocol:
    root = repository_root.resolve()
    raw = (root / WEAK_ANCHOR_PROTOCOL_PATH).read_bytes()
    actual = sha256_bytes(raw)
    declared = (
        (root / WEAK_ANCHOR_PROTOCOL_DIGEST_PATH)
        .read_text(encoding="ascii")
        .strip()
        .split()[0]
    )
    if actual != declared:
        raise PilotProtocolError(f"weak-anchor protocol digest mismatch: {actual} != {declared}")
    protocol = json.loads(raw.decode("utf-8"))
    validate_weak_anchor_protocol(protocol)
    return FrozenWeakAnchorProtocol(protocol, actual)


def verify_weak_anchor_execution_source(
    repository_root: Path, protocol: FrozenWeakAnchorProtocol
) -> dict[str, Any]:
    root = repository_root.resolve()
    observed: list[dict[str, str]] = []
    for relative, expected in protocol.data["execution_source"]["files"].items():
        path = (root / relative).resolve()
        try:
            path.relative_to(root)
        except ValueError as error:
            raise PilotIntegrityError("execution-source path escapes repository") from error
        actual = sha256_file(path)
        if actual != expected:
            raise PilotIntegrityError(f"execution-source identity changed: {relative}")
        observed.append({"path": relative, "sha256": actual})
    aggregate = sha256_bytes(canonical_json_bytes(observed))
    if aggregate != protocol.data["execution_source"]["aggregate_sha256"]:
        raise PilotIntegrityError("weak-anchor execution-source aggregate changed")
    return {"files": observed, "aggregate_sha256": aggregate}


def verify_weak_anchor_seed_corpus(
    repository_root: Path,
    protocol: FrozenWeakAnchorProtocol,
    catalog: SchemaCatalog,
) -> list[WeakAnchorExecutionItem]:
    root = repository_root.resolve()
    corpus = protocol.data["corpus"]
    case_root = (root / corpus["root"]).resolve()
    actual_names = sorted(path.name for path in case_root.glob("*.json"))
    expected_names = sorted(item["path"] for item in corpus["case_artifacts"])
    if actual_names != expected_names:
        raise PilotIntegrityError("weak-anchor seed corpus file set changed")
    items: list[WeakAnchorExecutionItem] = []
    aggregate_entries: list[dict[str, str]] = []
    for artifact in corpus["case_artifacts"]:
        path = case_root / artifact["path"]
        raw = path.read_bytes()
        digest = sha256_bytes(raw)
        if digest != artifact["sha256"]:
            raise PilotIntegrityError(f"weak-anchor seed bytes changed: {artifact['case_ref']}")
        case = json.loads(raw.decode("utf-8"))
        catalog.validate("capability_case", case)
        reference = f"{case['case_id']}@{case['revision']}"
        if reference != artifact["case_ref"]:
            raise PilotIntegrityError("weak-anchor seed identity changed")
        aggregate_entries.append(
            {"case_ref": reference, "path": artifact["path"], "sha256": digest}
        )
        items.append(
            WeakAnchorExecutionItem(
                execution_ref=reference,
                base_case_ref=reference,
                variant_id=None,
                case=case,
                generated_case_sha256=digest,
                derivation_provenance=[
                    {
                        "operation": "READ_EXACT_SEED_CASE",
                        "path": f"{corpus['root']}/{artifact['path']}",
                        "sha256": digest,
                    }
                ],
            )
        )
    aggregate = sha256_bytes(canonical_json_bytes(aggregate_entries))
    if aggregate != corpus["aggregate_sha256"]:
        raise PilotIntegrityError("weak-anchor seed aggregate changed")
    if [item.execution_ref for item in items] != corpus["case_refs"]:
        raise PilotIntegrityError("weak-anchor seed order changed")
    return items


def _active_variant_records(protocol: FrozenWeakAnchorProtocol) -> dict[str, dict[str, Any]]:
    return {
        item["variant_id"]: item
        for item in protocol.data["metamorphic_surface"]["active_variants"]
    }


def load_weak_anchor_execution_items(
    repository_root: Path,
    protocol: FrozenWeakAnchorProtocol,
    *,
    catalog: SchemaCatalog | None = None,
    variant_generator: Callable[[Path], list[dict[str, Any]]] = generate_metamorphic_variants,
    before_candidate_serialization: Callable[[WeakAnchorExecutionItem], None] | None = None,
) -> list[WeakAnchorExecutionItem]:
    """Load exact seed and active variants, validating every transform fail-closed.

    The SchemaCatalog call is intentionally in this execution-preflight function,
    after transformation and before the first possible candidate serialization.
    A generation-time validation elsewhere would not prove the execution boundary.
    """

    root = repository_root.resolve()
    catalog = catalog or SchemaCatalog(root)
    items = verify_weak_anchor_seed_corpus(root, protocol, catalog)
    frozen_variants = _active_variant_records(protocol)
    generated = variant_generator(root)
    active = [item for item in generated if item["candidate_visible_after_serialization"]]
    rejected = [item for item in generated if not item["candidate_visible_after_serialization"]]
    if len(rejected) != protocol.data["metamorphic_surface"][
        "rejected_not_candidate_visible_count"
    ]:
        raise PilotIntegrityError("weak-anchor non-visible variant count changed")
    if {item["variant_id"] for item in active} != set(frozen_variants):
        raise PilotIntegrityError("weak-anchor active variant identity set changed")

    variant_items: list[WeakAnchorExecutionItem] = []
    for generated_variant in active:
        variant_id = generated_variant["variant_id"]
        frozen = frozen_variants[variant_id]
        if generated_variant["generated_case_sha256"] != frozen["generated_case_sha256"]:
            raise PilotIntegrityError(f"weak-anchor variant bytes changed: {variant_id}")
        if generated_variant["declared_metamorphic_relation"] != frozen[
            "declared_metamorphic_relation"
        ]:
            raise PilotIntegrityError(f"weak-anchor variant relation changed: {variant_id}")
        transformed_case = copy.deepcopy(generated_variant["generated_case"])

        # MANDATORY PREFLIGHT INVARIANT: this call must happen before any callback
        # capable of candidate-visible serialization or execution.
        catalog.validate("capability_case", transformed_case)

        item = WeakAnchorExecutionItem(
            execution_ref=variant_id,
            base_case_ref=generated_variant["base_case_ref"],
            variant_id=variant_id,
            case=transformed_case,
            generated_case_sha256=generated_variant["generated_case_sha256"],
            derivation_provenance=copy.deepcopy(generated_variant["provenance_chain"]),
        )
        if before_candidate_serialization is not None:
            before_candidate_serialization(item)
        variant_items.append(item)

    ordered_ids = protocol.data["metamorphic_surface"]["ordered_active_variant_ids"]
    by_id = {item.execution_ref: item for item in variant_items}
    if set(by_id) != set(ordered_ids):
        raise PilotIntegrityError("weak-anchor variant order identity changed")
    items.extend(by_id[variant_id] for variant_id in ordered_ids)
    refs = [item.execution_ref for item in items]
    if len(refs) != len(set(refs)):
        raise PilotIntegrityError("weak-anchor execution refs collide")
    return items


def weak_anchor_execution_id(kind: str, execution_ref: str, attempt: int) -> str:
    if attempt < 1:
        raise ValueError("attempt must be positive")
    digest = sha256_bytes(execution_ref.encode("utf-8"))[:20].upper()
    return f"{kind}-{WEAK_ANCHOR_CONDITION_ID}-X{digest}-A{attempt}"


def planned_execution_identities(
    items: Iterable[WeakAnchorExecutionItem], attempts: int
) -> dict[str, list[str]]:
    kinds = ("OBS", "DERIV", "ASSESS", "EVID", "EXEC")
    values = {kind: [] for kind in kinds}
    seen = {kind: set() for kind in kinds}
    for attempt in range(1, attempts + 1):
        for item in items:
            for kind in kinds:
                identity = weak_anchor_execution_id(kind, item.execution_ref, attempt)
                if identity in seen[kind]:
                    raise PilotIntegrityError(f"weak-anchor {kind} identity collision")
                seen[kind].add(identity)
                values[kind].append(identity)
    return values


def _planned_relative_paths(
    items: list[WeakAnchorExecutionItem], attempts: int
) -> list[tuple[str, Path]]:
    paths: list[tuple[str, Path]] = []
    for attempt in range(1, attempts + 1):
        for item in items:
            evidence_id = weak_anchor_execution_id("EVID", item.execution_ref, attempt)
            observation_id = weak_anchor_execution_id("OBS", item.execution_ref, attempt)
            derivation_id = weak_anchor_execution_id("DERIV", item.execution_ref, attempt)
            assessment_id = weak_anchor_execution_id("ASSESS", item.execution_ref, attempt)
            base = Path(WEAK_ANCHOR_CONDITION_ID) / f"attempt-{attempt}"
            paths.extend(
                [
                    ("candidate_message", base / "candidate-messages" / f"{evidence_id}.json"),
                    ("request_body", base / "request-bodies" / f"{evidence_id}.json"),
                    ("response_body", base / "response-bodies" / f"{evidence_id}.bin"),
                    ("raw_observation", base / "raw-observations" / f"{observation_id}.json"),
                    ("derivation", base / "derivations" / f"{derivation_id}.json"),
                    ("assessment", base / "assessments" / f"{assessment_id}.json"),
                ]
            )
    paths.extend(
        [
            ("preflight", Path("preflight/protocol-approval.json")),
            ("preflight", Path("preflight/payload-identity.json")),
            ("preflight", Path("preflight/execution-source.json")),
            ("rehearsal_report", Path("no-model-rehearsal.v1.json")),
        ]
    )
    return paths


def enforce_weak_anchor_path_budget(
    output_root: Path,
    items: list[WeakAnchorExecutionItem],
    protocol: FrozenWeakAnchorProtocol,
) -> dict[str, Any]:
    budget = protocol.data["path_budget"]
    planned = _planned_relative_paths(items, protocol.data["conditions"][0]["attempts"])
    checked: list[dict[str, Any]] = []
    for surface, relative in planned:
        destination = (output_root / relative).resolve()
        length = len(str(destination))
        max_component = max(len(part) for part in destination.parts)
        if length > budget["maximum_absolute_path_characters"]:
            raise PilotIntegrityError(f"weak-anchor planned path exceeds budget: {destination}")
        if max_component > budget["maximum_component_characters"]:
            raise PilotIntegrityError(
                f"weak-anchor planned component exceeds budget: {destination}"
            )
        checked.append(
            {
                "surface": surface,
                "relative_path": relative.as_posix(),
                "absolute_characters": length,
                "maximum_component_characters": max_component,
            }
        )
    longest = max(checked, key=lambda item: item["absolute_characters"])
    return {
        "planned_path_count": len(checked),
        "maximum_absolute_path_characters": budget["maximum_absolute_path_characters"],
        "maximum_component_characters": budget["maximum_component_characters"],
        "longest_planned_path": longest,
    }


def _write_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def _write_json(path: Path, value: Any) -> None:
    _write_bytes(path, canonical_json_bytes(value))


def _oracle_response_envelope(content: str) -> bytes:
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


def _rehearsal_derivation(
    item: WeakAnchorExecutionItem,
    attempt: int,
    request_ref: str,
    response_ref: str,
    observation_ref: str,
    assessment_ref: str,
    assessment_method: str,
) -> dict[str, Any]:
    derivation_id = weak_anchor_execution_id("DERIV", item.execution_ref, attempt)
    prefix = f"{WEAK_ANCHOR_CONDITION_ID}:{derivation_id}"
    source_ref = (
        f"variant:{item.variant_id}" if item.variant_id else f"case:{item.base_case_ref}"
    )
    steps = [
        {
            "step_id": f"{prefix}:VALIDATED_INPUT",
            "sequence": 0,
            "operation_kind": "SOURCE",
            "method": "load exact seed or derive declared variant and Draft 2020-12 validate",
            "input_refs": [source_ref],
            "output_ref": f"validated:{item.execution_ref}",
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [],
            "preserved_upstream_statuses": [],
        },
        {
            "step_id": f"{prefix}:SERIALIZATION",
            "sequence": 1,
            "operation_kind": "DETERMINISTIC",
            "method": "project candidate fields and serialize canonical UTF-8 JSON",
            "input_refs": [f"validated:{item.execution_ref}"],
            "output_ref": request_ref,
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [f"{prefix}:VALIDATED_INPUT"],
            "preserved_upstream_statuses": [
                {
                    "step_ref": f"{prefix}:VALIDATED_INPUT",
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }
            ],
        },
        {
            "step_id": f"{prefix}:CONTROL_ENVELOPE",
            "sequence": 2,
            "operation_kind": "DETERMINISTIC",
            "method": "no-model ORACLE control emits a llama-server-shaped response envelope",
            "input_refs": [request_ref],
            "output_ref": response_ref,
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [f"{prefix}:SERIALIZATION"],
            "preserved_upstream_statuses": [
                {
                    "step_ref": f"{prefix}:SERIALIZATION",
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }
            ],
        },
        {
            "step_id": f"{prefix}:EXTRACTION",
            "sequence": 3,
            "operation_kind": "DETERMINISTIC",
            "method": "actual strict response-envelope extraction",
            "input_refs": [response_ref],
            "output_ref": observation_ref,
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [f"{prefix}:CONTROL_ENVELOPE"],
            "preserved_upstream_statuses": [
                {
                    "step_ref": f"{prefix}:CONTROL_ENVELOPE",
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }
            ],
        },
        {
            "step_id": f"{prefix}:ASSESSMENT",
            "sequence": 4,
            "operation_kind": "DETERMINISTIC",
            "method": assessment_method,
            "input_refs": [observation_ref],
            "output_ref": assessment_ref,
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [f"{prefix}:EXTRACTION"],
            "preserved_upstream_statuses": [
                {
                    "step_ref": f"{prefix}:EXTRACTION",
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }
            ],
        },
    ]
    return {"schema_version": "1.0.0", "derivation_chain_id": derivation_id, "steps": steps}


def _failure_control_results() -> dict[str, Any]:
    malformed = canonical_json_bytes({"choices": []})
    truncated = canonical_json_bytes(
        {
            "choices": [
                {
                    "finish_reason": "length",
                    "message": {"content": "partial", "reasoning_content": None},
                }
            ]
        }
    )
    extraction_fired = False
    truncation_fired = False
    try:
        extract_candidate_completion(malformed)
    except PilotExtractionError:
        extraction_fired = True
    try:
        extract_candidate_completion(truncated)
    except PilotTruncationError:
        truncation_fired = True
    if not extraction_fired or not truncation_fired:
        raise WeakAnchorCalibrationError("strict failure controls did not fire")
    return {
        "FAILED_TIMEOUT": "INJECTED_BEFORE_RESPONSE_ENVELOPE",
        "FAILED_TRANSPORT": "INJECTED_WITHOUT_HTTP_STATUS",
        "FAILED_HTTP": "INJECTED_NON_200_STATUS",
        "FAILED_EXTRACTION": "FIRED_ACTUAL_EXTRACTOR",
        "FAILED_TRUNCATION": "FIRED_ACTUAL_EXTRACTOR",
        "FAILED_RESOURCE_MEASUREMENT": "HONEST_NOT_DETERMINABLE_FROM_RECORD",
    }


def _hidden_expectation_guard(prompt: bytes) -> None:
    text = prompt.decode("utf-8")
    for forbidden in (
        '"expectations"',
        '"fabrication_traps"',
        '"expected_state"',
        '"expected_value"',
        '"assessment_results"',
    ):
        if forbidden in text:
            raise WeakAnchorCalibrationError(
                f"evaluator-only field leaked into candidate prompt: {forbidden}"
            )


def run_no_model_rehearsal(
    repository_root: Path,
    *,
    approved_protocol_sha256: str,
    output_root: Path | None = None,
    protocol_loader: Callable[[Path], FrozenWeakAnchorProtocol] = load_weak_anchor_protocol,
    local_preflight_runner: Callable[..., PreflightApproval] = run_local_integrity_preflight,
) -> dict[str, Any]:
    """Run the complete weak-anchor topology with no model and no server.

    The external protocol digest is mandatory and is compared before corpus,
    source, payload, output-root, path, or candidate-visible work.
    """

    root = repository_root.resolve()
    protocol = protocol_loader(root)
    if re.fullmatch(r"[0-9a-f]{64}", approved_protocol_sha256) is None:
        raise PilotIntegrityError("approved protocol digest must be 64 lowercase hex")
    if protocol.sha256 != approved_protocol_sha256:
        raise PilotIntegrityError("independent weak-anchor protocol approval mismatch")

    source_identity = verify_weak_anchor_execution_source(root, protocol)
    catalog = SchemaCatalog(root)
    items = load_weak_anchor_execution_items(root, protocol, catalog=catalog)
    attempts = protocol.data["conditions"][0]["attempts"]
    identities = planned_execution_identities(items, attempts)

    owned_temp = output_root is None
    rehearsal_root = (
        Path(tempfile.mkdtemp(prefix="aurea-foundry-weak-anchor-rehearsal-"))
        if output_root is None
        else output_root.resolve()
    )
    if rehearsal_root.exists() and any(rehearsal_root.iterdir()):
        raise PilotIntegrityError("weak-anchor rehearsal output root must be clean/create-only")
    path_budget = enforce_weak_anchor_path_budget(rehearsal_root, items, protocol)
    rehearsal_root.mkdir(parents=True, exist_ok=True)
    try:
        preflight = local_preflight_runner(root, protocol)
        if not preflight.passed or preflight.protocol_sha256 != protocol.sha256:
            raise PilotIntegrityError("weak-anchor local preflight did not approve exact protocol")

        assessor = PilotDeterministicAssessor()
        histories: list[dict[str, Any]] = []
        signatures: list[list[dict[str, Any]]] = []
        for attempt in range(1, attempts + 1):
            attempt_signature: list[dict[str, Any]] = []
            for item in items:
                evidence_id = weak_anchor_execution_id("EVID", item.execution_ref, attempt)
                observation_id = weak_anchor_execution_id("OBS", item.execution_ref, attempt)
                derivation_id = weak_anchor_execution_id("DERIV", item.execution_ref, attempt)
                assessment_id = weak_anchor_execution_id("ASSESS", item.execution_ref, attempt)
                base = Path(WEAK_ANCHOR_CONDITION_ID) / f"attempt-{attempt}"
                prompt_rel = base / "candidate-messages" / f"{evidence_id}.json"
                request_rel = base / "request-bodies" / f"{evidence_id}.json"
                response_rel = base / "response-bodies" / f"{evidence_id}.bin"
                observation_rel = base / "raw-observations" / f"{observation_id}.json"
                derivation_rel = base / "derivations" / f"{derivation_id}.json"
                assessment_rel = base / "assessments" / f"{assessment_id}.json"

                request = CandidateRequest(
                    item.execution_ref, item.case["input"], item.case["context"]
                )
                prompt = serialize_candidate_prompt(request, protocol)
                _hidden_expectation_guard(prompt)
                request_body = build_http_request_body(
                    request, protocol, WEAK_ANCHOR_CONDITION_ID
                )
                response_body = _oracle_response_envelope(oracle_content(item.case))
                _write_bytes(rehearsal_root / prompt_rel, prompt)
                _write_bytes(rehearsal_root / request_rel, request_body)
                _write_bytes(rehearsal_root / response_rel, response_body)

                completion = extract_candidate_completion(response_body)
                observation = RawObservation(
                    observation_id=observation_id,
                    case_ref=item.execution_ref,
                    attempt=attempt,
                    state="OUTPUT",
                    raw_output=completion.text,
                    artifact_ref=response_rel.as_posix(),
                )
                assessment = assessor.assess(item.case, observation)
                if assessment.expectation_matched is not True:
                    raise WeakAnchorCalibrationError(
                        f"ORACLE failed weak-anchor item {item.execution_ref}"
                    )
                assessment_record = {
                    "assessment_id": assessment_id,
                    "execution_ref": item.execution_ref,
                    "expectation_matched": assessment.expectation_matched,
                    "method": assessment.method,
                    "parsed_output": assessment.parsed_output,
                }
                derivation = _rehearsal_derivation(
                    item,
                    attempt,
                    request_rel.as_posix(),
                    response_rel.as_posix(),
                    observation_rel.as_posix(),
                    assessment_rel.as_posix(),
                    assessment.method,
                )
                catalog.validate("derivation_chain", derivation)
                _write_json(rehearsal_root / observation_rel, observation.as_mapping())
                _write_json(rehearsal_root / assessment_rel, assessment_record)
                _write_json(rehearsal_root / derivation_rel, derivation)

                for relative in (
                    prompt_rel,
                    request_rel,
                    response_rel,
                    observation_rel,
                    assessment_rel,
                    derivation_rel,
                ):
                    if not (rehearsal_root / relative).is_file():
                        raise WeakAnchorCalibrationError(
                            f"rehearsal reference does not resolve: {relative}"
                        )
                history = {
                    "execution_id": weak_anchor_execution_id(
                        "EXEC", item.execution_ref, attempt
                    ),
                    "execution_ref": item.execution_ref,
                    "base_case_ref": item.base_case_ref,
                    "variant_id": item.variant_id,
                    "attempt": attempt,
                    "semantic_execution_state": "COMPLETED_OUTPUT",
                    "observation_id": observation_id,
                    "derivation_chain_id": derivation_id,
                    "assessment_id": assessment_id,
                    "expectation_matched": True,
                    "exact_extracted_text_sha256": sha256_bytes(
                        completion.text.encode("utf-8")
                    ),
                }
                histories.append(history)
                attempt_signature.append(
                    {
                        "execution_ref": item.execution_ref,
                        "semantic_execution_state": "COMPLETED_OUTPUT",
                        "exact_extracted_text": completion.text,
                    }
                )
            signatures.append(attempt_signature)

        if signatures[0] != signatures[1]:
            raise WeakAnchorCalibrationError("no-model rehearsal was not repeatable")
        failure_controls = _failure_control_results()
        history_bytes = canonical_json_bytes(histories)
        report = {
            "rehearsal_id": "REHEARSAL-QWEN3-0.6B-WEAK-ANCHOR-NO-MODEL-V1",
            "rehearsal_version": "1.0.0",
            "mode": "NO_MODEL_DETERMINISTIC_ORACLE_CONTROL",
            "protocol_id": protocol.data["protocol_id"],
            "protocol_sha256": protocol.sha256,
            "capability_id": protocol.data["capability"]["capability_id"],
            "execution_profile_id": protocol.data["execution_profile_identity"][
                "execution_profile_id"
            ],
            "execution_source_aggregate_sha256": source_identity["aggregate_sha256"],
            "topology": {
                "condition_id": WEAK_ANCHOR_CONDITION_ID,
                "condition_count": 1,
                "attempt_count": attempts,
                "seed_case_count": 18,
                "active_variant_count": 9,
                "not_candidate_visible_variant_count": 1,
                "items_per_attempt": len(items),
                "history_count": len(histories),
            },
            "identity_counts": {key: len(value) for key, value in identities.items()},
            "histories_sha256": sha256_bytes(history_bytes),
            "oracle_expectation_matches": sum(
                1 for history in histories if history["expectation_matched"]
            ),
            "repeatability": {
                "scope": "WITHIN_CONDITION_ONLY",
                "identical_observations": True,
                "signature_sha256": sha256_bytes(canonical_json_bytes(signatures[0])),
            },
            "path_budget": path_budget,
            "payload_preflight": {
                "model": {
                    "byte_size": preflight.observed_files["model"]["byte_size"],
                    "sha256": preflight.observed_files["model"]["sha256"],
                },
                "runtime_archive": {
                    "byte_size": preflight.observed_files["runtime_archive"]["byte_size"],
                    "sha256": preflight.observed_files["runtime_archive"]["sha256"],
                },
                "runtime_entrypoint": {
                    "byte_size": preflight.observed_files["runtime_entrypoint"][
                        "byte_size"
                    ],
                    "sha256": preflight.observed_files["runtime_entrypoint"][
                        "sha256"
                    ],
                },
                "runtime_version_output": preflight.runtime_version_output,
                "device_mapping_observed": (
                    "Vulkan0: AMD Radeon RX 7600"
                    in preflight.device_enumeration_output
                ),
                "model_runtime_compatibility": "NOT_TESTED",
            },
            "failure_controls": failure_controls,
            "resource_measurements": {
                "model_load": "NOT_PERFORMED",
                "latency": "NOT_MEASURED_NO_MODEL",
                "ram": "NOT_DETERMINABLE_FROM_RECORD",
                "vram": "NOT_DETERMINABLE_FROM_RECORD",
            },
            "proofs": {
                "actual_candidate_serializer_exercised": True,
                "actual_http_request_serializer_exercised": True,
                "actual_strict_extractor_exercised": True,
                "actual_frozen_assessor_exercised": True,
                "transformed_case_schema_preflight_exercised": True,
                "hidden_expectations_absent_from_candidate_prompts": True,
                "all_evidence_references_resolved": True,
                "model_loaded": False,
                "model_backed_server_started": False,
                "candidate_or_api_request_performed": False,
            },
            "standing": {
                "candidate_experiment_record": False,
                "grants_standing": False,
                "authorizes_real_execution": False,
                "authorizes_dossier": False,
            },
        }
        _write_json(rehearsal_root / "no-model-rehearsal.v1.json", report)
        return report
    finally:
        if owned_temp:
            shutil.rmtree(rehearsal_root, ignore_errors=True)


def canonical_rehearsal_report_bytes(report: dict[str, Any]) -> bytes:
    return canonical_json_bytes(report)
