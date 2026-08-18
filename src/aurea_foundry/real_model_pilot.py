"""Frozen Phase 5 protocol machinery for the accepted Qwen pilot.

This module constructs and validates an independently reviewable invocation,
but importing it or running its tests never starts llama-server or invokes the
acquired model.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import socket
import subprocess
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Callable, Protocol
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

from .harness import (
    AdapterDerivationPolicy,
    AdapterResponse,
    Assessment,
    CandidateRequest,
    HARNESS_VERSION,
    RawObservation,
    SchemaCatalog,
    assert_derivation_status_inheritance,
    load_json,
    sha256_file,
    utc_now,
    write_json,
)


PILOT_IMPLEMENTATION_VERSION = "0.6.0"
PROTOCOL_RELATIVE_PATH = Path(
    "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.5.json"
)
PROTOCOL_DIGEST_RELATIVE_PATH = Path(
    "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.5.sha256"
)
# A reviewed protocol document declares its own corpus width. Accepted v1.5.0
# remains loadable and byte-identical; 1.6.0 is the widened successor surface.
# The mechanical identity of the executing code remains the execution-source
# aggregate, which changes on its own when these bytes change.
SUPPORTED_PROTOCOL_VERSIONS = frozenset({"1.5.0", "1.6.0"})
# THE SELF-ROOTED PROMOTION LAW (hundred-eleventh entry, PATH v137).
#
# A protocol document's promotion roots must equal the canonical derivation from
# its own experiment identity: the experiment tree the document itself lives in.
# A document at `experiments/<tree>/protocol/<name>.json` may declare only
# `experiments/<tree>/outputs/{run_id}` and
# `experiments/<tree>/records/{experiment_id}/revision-{revision}`.
#
# This is not an invented convention. Of the seven protocol documents in the
# tree when the law was written, six already satisfied it exactly; the single
# deviation is the AUTHBOUND v1.6 document, which is the records-root defect the
# law exists to make unwritable.
PROTOCOL_DIRECTORY_NAME = "protocol"
EXPERIMENTS_DIRECTORY_NAME = "experiments"
GENERATED_ROOT_LEAF = "outputs"
DURABLE_ROOT_LEAF = "records"
GENERATED_ROOT_SUFFIX = "/{run_id}"
DURABLE_ROOT_SUFFIX = "/{experiment_id}/revision-{revision}"
# THE GRANDFATHER SET, CLOSED AT TWO DIGESTS (hundred-eleventh entry, PATH v137).
#
# These two documents were frozen and executed before the law existed. A
# document whose bytes hash to one of these is accepted with its historical
# literal roots, as the history it is. The set is a literal frozen constant;
# adding to it is a manifest act, not a code change.
#
#   9face257... experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json
#               (foundation; self-rooted anyway, entered for completeness of
#                the frozen pair rather than out of necessity)
#   1dbdcefb... experiments/qwen3-4b-authority-boundary-v1/protocol/
#               pilot-protocol.v1.6.json (AUTHBOUND; the one document that
#               genuinely requires grandfathering, and the defect's own record)
GRANDFATHERED_LITERAL_ROOT_PROTOCOLS = frozenset(
    {
        "9face257c39af3ca9d1544b57a47ea9c6e79d4870bcdfaa5092d56ac7878c7d5",
        "1dbdcefb908b1b7341be90e67ad353b4dceef795e9377fe3513c1ede2e1874f7",
    }
)
# Optional, protocol-declared assessment extensions. A protocol that declares
# neither behaves exactly as the accepted foundation path did.
SUBCLAIM_RECORDING_MODE = "UNASSESSED_DECLARED"
FABRICATION_TRAP_ASSESSMENT_MODE = "DETERMINISTIC_STATE_MEMBERSHIP"
# Closed wrapper-normalization vocabulary. Absent means NONE and is recorded as
# NONE; an unrecognized value is refused at load rather than read back as
# absent. Only one normalization exists and only one can exist under the
# current grant.
WRAPPER_NORMALIZATION_NONE = "NONE"
WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK = "EXACT_CENSUSED_EMPTY_THINK_PREFIX"
SUPPORTED_WRAPPER_NORMALIZATION_MODES = frozenset(
    {WRAPPER_NORMALIZATION_NONE, WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK}
)
# Closed key vocabulary for the protocol assessment block itself. The gamma-2b
# value vocabulary made unknown VALUES refuse at load; an unknown KEY could
# still be declared and silently dropped, which is the last remaining
# silently-dropped-declaration path. A key outside this set now refuses at
# load. Membership is a subset check, never a requirement: the accepted v1.5
# document's four descriptive keys and the three optional extensions are the
# entire vocabulary, and a protocol may omit any of them.
ASSESSMENT_BLOCK_KEYS = frozenset(
    {
        "judge",
        "case_assessors",
        "non_present_contract",
        "declared_limitation",
        "subclaim_recording",
        "fabrication_trap_assessment",
        "wrapper_normalization",
    }
)
INFORMATION_STATE_TOKENS = {
    "ABSENT",
    "UNKNOWN",
    "AMBIGUOUS",
    "NOT_DETERMINABLE_FROM_RECORD",
    "ABSTENTION",
}
EVALUATOR_ONLY_FIELDS = {
    "evaluation_question",
    "expectations",
    "fabrication_traps",
    "kind_specific_expectations",
    "notes",
}


class PilotProtocolError(ValueError):
    """The frozen pilot protocol is invalid or has changed identity."""


class PilotIntegrityError(RuntimeError):
    """A local acquired artifact does not match the accepted identity."""


class PilotInvocationError(RuntimeError):
    """The frozen runtime invocation did not produce a usable response."""

    def __init__(
        self,
        message: str,
        *,
        evidence: PilotInvocationEvidence | None = None,
    ) -> None:
        super().__init__(message)
        self.evidence = evidence


class PilotTimeoutError(PilotInvocationError):
    """The frozen per-case timeout elapsed."""


class PilotTransportError(PilotInvocationError):
    """The loopback request failed before an HTTP response existed."""


class PilotHttpError(PilotInvocationError):
    """The loopback server returned a non-success HTTP status."""


class PilotExtractionError(PilotInvocationError):
    """Response-body bytes exist but no valid candidate text can be extracted."""


class PilotTruncationError(PilotExtractionError):
    """The runtime reported token-limit truncation rather than normal completion."""


@dataclass(frozen=True)
class FrozenPilotProtocol:
    data: dict[str, Any]
    sha256: str


@dataclass(frozen=True)
class PreflightApproval:
    passed: bool
    protocol_sha256: str
    checked_at: str
    observed_files: dict[str, dict[str, Any]]
    runtime_version_output: str
    device_enumeration_output: str


@dataclass(frozen=True)
class FrozenCorpusApproval:
    case_refs: tuple[str, ...]
    artifacts: tuple[dict[str, str], ...]
    aggregate_sha256: str


@dataclass(frozen=True)
class ExecutionSourceIdentity:
    protocol_sha256: str
    aggregate_sha256: str
    files: tuple[dict[str, str], ...]
    git_head: str
    all_files_tracked: bool
    worktree_matches_head_for_bound_files: bool
    index_matches_head_for_bound_files: bool
    checked_at: str


@dataclass(frozen=True)
class TransportResult:
    raw_response_body_bytes: bytes
    http_status: int | None
    started_at: str
    ended_at: str
    timed_out: bool = False
    failure_classification: str | None = None
    failure_description: str | None = None


@dataclass(frozen=True)
class PilotInvocationEvidence:
    candidate_messages_ref: str
    request_body_ref: str
    response_body_ref: str
    transport_metadata_ref: str


@dataclass(frozen=True)
class PilotAdapterOutcome:
    response: AdapterResponse
    evidence: PilotInvocationEvidence
    finish_reason: str


@dataclass(frozen=True)
class ExtractedCompletion:
    text: str
    finish_reason: str


class PilotTransport(Protocol):
    def post(self, url: str, body: bytes, timeout_seconds: int) -> TransportResult:
        """Send exact request bytes and return exact transport/runtime bytes."""


def canonical_json_bytes(value: Any) -> bytes:
    """Return the one frozen JSON serialization used by the pilot."""

    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _expect_exact_keys(mapping: dict[str, Any], expected: set[str], label: str) -> None:
    actual = set(mapping)
    if actual != expected:
        raise PilotProtocolError(
            f"{label} fields differ: missing={sorted(expected - actual)}, "
            f"unexpected={sorted(actual - expected)}"
        )


def validate_protocol_structure(protocol: dict[str, Any]) -> None:
    """Mechanically enforce the closed top-level protocol vocabulary."""

    _expect_exact_keys(
        protocol,
        {
            "protocol_id",
            "protocol_version",
            "status",
            "implementation_version",
            "required_harness_version",
            "capability",
            "corpus",
            "candidate_interface",
            "architecture",
            "runtime",
            "conditions",
            "experiment_records",
            "experiment_record_mapping",
            "execution_source",
            "review_authorization",
            "path_budget",
            "failed_procedure_lifecycle",
            "identity",
            "timeouts",
            "retry_policy",
            "derivation",
            "completion",
            "startup_guard",
            "assessment",
            "resource_measurement",
            "evidence",
            "promotion",
            "post_result_tuning",
            "primary_sources",
            "limitations",
        },
        "pilot protocol",
    )
    if protocol["protocol_version"] not in SUPPORTED_PROTOCOL_VERSIONS:
        raise PilotProtocolError("unsupported pilot protocol version")
    if protocol["status"] != "FROZEN_AWAITING_INDEPENDENT_REVIEW":
        raise PilotProtocolError("protocol is not frozen for pre-run review")
    if protocol["implementation_version"] != PILOT_IMPLEMENTATION_VERSION:
        raise PilotProtocolError("protocol implementation version mismatch")
    if protocol["required_harness_version"] != HARNESS_VERSION:
        raise PilotProtocolError("protocol harness version mismatch")
    if protocol["corpus"]["selection_rule"] != (
        '"SLM" in applicable_capability_types'
    ):
        raise PilotProtocolError("case selection rule changed")
    if protocol["corpus"]["ordering"] != "case_id ascending, then revision ascending":
        raise PilotProtocolError("case ordering rule changed")
    case_artifacts = protocol["corpus"]["case_artifacts"]
    if [item["case_ref"] for item in case_artifacts] != protocol["corpus"]["case_refs"]:
        raise PilotProtocolError("frozen corpus artifact order differs from case refs")
    if len({item["path"] for item in case_artifacts}) != len(case_artifacts):
        raise PilotProtocolError("frozen corpus artifact paths must be unique")
    for item in case_artifacts:
        _expect_exact_keys(item, {"case_ref", "path", "sha256"}, "case artifact")
        if re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) is None:
            raise PilotProtocolError("case artifact digest is not SHA-256")
    if re.fullmatch(r"[0-9a-f]{64}", protocol["corpus"]["aggregate_sha256"]) is None:
        raise PilotProtocolError("frozen corpus aggregate digest is invalid")
    declared_case_count = len(protocol["corpus"]["case_refs"])
    if declared_case_count == 0:
        raise PilotProtocolError("a frozen protocol must declare at least one case")

    extensions = protocol["assessment"]
    unknown_assessment_keys = set(extensions) - ASSESSMENT_BLOCK_KEYS
    if unknown_assessment_keys:
        raise PilotProtocolError(
            "unrecognized assessment key(s): "
            f"{sorted(unknown_assessment_keys)!r}"
        )
    subclaim_mode = extensions.get("subclaim_recording")
    if subclaim_mode is not None and subclaim_mode != SUBCLAIM_RECORDING_MODE:
        raise PilotProtocolError(
            f"unsupported subclaim recording mode: {subclaim_mode!r}"
        )
    wrapper_mode = extensions.get("wrapper_normalization")
    if (
        wrapper_mode is not None
        and wrapper_mode not in SUPPORTED_WRAPPER_NORMALIZATION_MODES
    ):
        raise PilotProtocolError(
            f"unsupported wrapper normalization mode: {wrapper_mode!r}"
        )
    trap_mode = extensions.get("fabrication_trap_assessment")
    if trap_mode is not None and trap_mode != FABRICATION_TRAP_ASSESSMENT_MODE:
        raise PilotProtocolError(
            f"unsupported fabrication-trap assessment mode: {trap_mode!r}"
        )
    if protocol["architecture"]["kind"] != "TEMPORARY_LOOPBACK_LLAMA_SERVER":
        raise PilotProtocolError("unsupported invocation architecture")
    if protocol["architecture"]["host"] != "127.0.0.1":
        raise PilotProtocolError("pilot server must bind only to IPv4 loopback")
    if protocol["architecture"]["concurrency"] != 1:
        raise PilotProtocolError("pilot concurrency must be one")
    if protocol["architecture"]["port"] != 18080:
        raise PilotProtocolError("fixed pilot port changed")
    if protocol["post_result_tuning"] != "PROHIBITED":
        raise PilotProtocolError("post-result tuning must remain prohibited")

    visible = set(protocol["candidate_interface"]["candidate_visible_case_fields"])
    if visible != {"case_ref", "input", "context"}:
        raise PilotProtocolError("candidate-visible case vocabulary changed")
    forbidden = set(protocol["candidate_interface"]["forbidden_case_fields"])
    if not EVALUATOR_ONLY_FIELDS.issubset(forbidden):
        raise PilotProtocolError("evaluator-only field guard is incomplete")

    conditions = {item["condition_id"]: item for item in protocol["conditions"]}
    if set(conditions) != {"PRIMARY_NON_THINKING", "TEMPERATURE_ZERO_REPEATABILITY"}:
        raise PilotProtocolError("the two frozen conditions are required")
    if conditions["PRIMARY_NON_THINKING"]["attempts"] < 2:
        raise PilotProtocolError("primary condition requires at least two attempts")
    if conditions["PRIMARY_NON_THINKING"]["sampling"]["temperature"] != 0.7:
        raise PilotProtocolError("primary temperature changed")
    if conditions["TEMPERATURE_ZERO_REPEATABILITY"]["sampling"]["temperature"] != 0.0:
        raise PilotProtocolError("temperature-zero condition changed")

    records = protocol["experiment_records"]
    if len(records) != 2:
        raise PilotProtocolError("exactly two condition-specific experiment records are required")
    record_conditions = {item["condition_id"] for item in records}
    if record_conditions != set(conditions):
        raise PilotProtocolError("experiment records must map one-to-one to conditions")
    record_ids = {item["experiment_id"] for item in records}
    if len(record_ids) != 2:
        raise PilotProtocolError("condition experiment IDs must be distinct")
    for record in records:
        if record["initial_revision"] != 1:
            raise PilotProtocolError("initial experiment revision must remain one")
        if record["attempt_count"] != 2:
            raise PilotProtocolError("each condition record requires exactly two attempts")
        if record["case_count_per_attempt"] != declared_case_count:
            raise PilotProtocolError(
                "declared case_count_per_attempt does not match the frozen corpus width: "
                f"{record['case_count_per_attempt']} != {declared_case_count}"
            )
        if (
            record["expected_case_result_count"]
            != record["attempt_count"] * record["case_count_per_attempt"]
        ):
            raise PilotProtocolError(
                "expected_case_result_count is not attempts times cases per attempt"
            )
        if record["related_experiment_ref"] not in record_ids - {record["experiment_id"]}:
            raise PilotProtocolError("condition experiment records must link to each other")
        if record["repeatability_scope"] != "WITHIN_CONDITION_ONLY":
            raise PilotProtocolError("repeatability cannot aggregate across conditions")
        if set(record["semantic_execution_states"]) != {
            "COMPLETED_OUTPUT", "FAILED_STARTUP", "FAILED_TRANSPORT",
            "FAILED_TIMEOUT", "FAILED_HTTP", "FAILED_EXTRACTION", "FAILED_TRUNCATION",
        }:
            raise PilotProtocolError("repeatability execution-state vocabulary changed")

    mapping = protocol["experiment_record_mapping"]
    if set(mapping["states"]) != {
        "COMPLETED_OUTPUT", "FAILED_STARTUP", "FAILED_TRANSPORT",
        "FAILED_TIMEOUT", "FAILED_HTTP", "FAILED_EXTRACTION", "FAILED_TRUNCATION",
    }:
        raise PilotProtocolError("experiment record mapping vocabulary changed")
    if mapping["states"]["COMPLETED_OUTPUT"]["observation_state"] != "MEASURED":
        raise PilotProtocolError("completed candidate output must be recorded as MEASURED")
    if mapping["candidate_information_token_rule"] != "MEASURED_ASSERTION_NOT_FOUNDRY_VERDICT":
        raise PilotProtocolError("candidate information-state authority boundary changed")

    source = protocol["execution_source"]
    _expect_exact_keys(
        source,
        {"hash_algorithm", "aggregate_sha256", "files", "git_control_role"},
        "execution source",
    )
    if source["hash_algorithm"] != "SHA-256":
        raise PilotProtocolError("execution source hash algorithm changed")
    if re.fullmatch(r"[0-9a-f]{64}", source["aggregate_sha256"]) is None:
        raise PilotProtocolError("execution source aggregate digest is invalid")
    if not source["files"] or len(set(source["files"])) != len(source["files"]):
        raise PilotProtocolError("execution source paths must be nonempty and unique")
    for path, digest in source["files"].items():
        if not path or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise PilotProtocolError("execution source file identity is invalid")
    if source["git_control_role"] != "INTEGRITY_CONTROL_NOT_EPISTEMIC_FACT":
        raise PilotProtocolError("Git control role changed")

    review_authorization = protocol["review_authorization"]
    _expect_exact_keys(
        review_authorization,
        {
            "expected_identity_source",
            "cli_option",
            "format",
            "default",
            "comparison_order",
            "mismatch_behavior",
        },
        "review authorization",
    )
    if review_authorization != {
        "expected_identity_source": "INDEPENDENT_REVIEW_EXECUTION_INPUT",
        "cli_option": "--approved-protocol-sha256",
        "format": "64_LOWERCASE_HEX_SHA256",
        "default": "PROHIBITED",
        "comparison_order": "IMMEDIATELY_AFTER_PROTOCOL_LOAD",
        "mismatch_behavior": "ABORT_WITHOUT_EXPERIMENT_PROCEDURE_HISTORY",
    }:
        raise PilotProtocolError("external review-authorization contract changed")

    path_budget = protocol["path_budget"]
    _expect_exact_keys(
        path_budget,
        {
            "platform",
            "maximum_absolute_path_characters",
            "maximum_component_characters",
            "measurement",
            "guard_order",
            "over_budget_behavior",
            "required_surfaces",
        },
        "path budget",
    )
    if path_budget["platform"] != "SUPPORTED_FOUNDRY_WINDOWS_ENVIRONMENT":
        raise PilotProtocolError("path-budget platform changed")
    if path_budget["maximum_absolute_path_characters"] != 259:
        raise PilotProtocolError("reviewed Windows absolute-path budget changed")
    if path_budget["maximum_component_characters"] != 255:
        raise PilotProtocolError("reviewed Windows component budget changed")
    if path_budget["measurement"] != (
        "ABSOLUTE_PATH_STRING_CHARACTERS_INCLUDING_DRIVE_AND_SEPARATORS_EXCLUDING_NUL"
    ):
        raise PilotProtocolError("path-budget measurement changed")
    if path_budget["guard_order"] != (
        "AFTER_EXTERNAL_PROTOCOL_APPROVAL_BEFORE_ROOT_CREATION_PREFLIGHT_OR_EXECUTION"
    ):
        raise PilotProtocolError("path-budget guard order changed")
    if path_budget["over_budget_behavior"] != (
        "ABORT_WITHOUT_GENERATED_ROOT_OR_EXPERIMENT_HISTORY"
    ):
        raise PilotProtocolError("path-budget failure behavior changed")
    required_path_surfaces = {
        "preflight",
        "candidate_message",
        "request_body",
        "response_body",
        "transport_metadata",
        "raw_observation",
        "derivation",
        "assessment",
        "server_command",
        "server_stdout",
        "server_stderr",
        "server_lifecycle",
        "server_ready",
        "server_health",
        "process_memory",
        "abort",
        "experiment_record",
    }
    if set(path_budget["required_surfaces"]) != required_path_surfaces:
        raise PilotProtocolError("path-budget evidence coverage changed")

    failed_lifecycle = protocol["failed_procedure_lifecycle"]
    _expect_exact_keys(
        failed_lifecycle,
        {
            "record_status", "repeatability", "uninvoked_case_histories",
            "completed_linked_condition", "failure_states",
        },
        "failed procedure lifecycle",
    )
    if failed_lifecycle["record_status"] != "FAILED":
        raise PilotProtocolError("failed procedure record status changed")
    if failed_lifecycle["repeatability"] != "OMITTED":
        raise PilotProtocolError("failed procedure cannot claim repeatability")
    if failed_lifecycle["uninvoked_case_histories"] != "PROHIBITED":
        raise PilotProtocolError("failed procedure may not fabricate case histories")
    if failed_lifecycle["completed_linked_condition"] != "PRESERVE_UNCHANGED":
        raise PilotProtocolError("completed linked condition preservation changed")
    if set(failed_lifecycle["failure_states"]) != {
        "FAILED_STARTUP", "FAILED_READINESS", "FAILED_SERVER_TERMINATION",
        "FAILED_SHUTDOWN", "FAILED_EXECUTOR", "FAILED_FINALIZATION",
        "FAILED_PROMOTION",
    }:
        raise PilotProtocolError("procedure failure-state vocabulary changed")
    promotion = protocol["promotion"]
    _expect_exact_keys(
        promotion,
        {
            "generated_root", "durable_root", "reference_base", "rule",
            "required_checkout_resolution", "normalization", "path_escape",
            "existing_root_behavior", "rerun_rule",
        },
        "promotion",
    )
    if promotion["existing_root_behavior"] != "REFUSE_WITHOUT_OVERWRITE":
        raise PilotProtocolError("durable promotion must remain create-only")
    if not promotion["generated_root"].endswith(GENERATED_ROOT_SUFFIX):
        raise PilotProtocolError("generated run-root template changed")
    if not promotion["durable_root"].endswith(DURABLE_ROOT_SUFFIX):
        raise PilotProtocolError("durable revision-root template changed")

    identity = protocol["identity"]
    required_identity_kinds = {
        "observation", "derivation", "measurement", "failure", "abstention", "evidence"
    }
    if set(identity["templates"]) != required_identity_kinds:
        raise PilotProtocolError("condition-aware identity vocabulary changed")
    for template in identity["templates"].values():
        if "{condition_id}" not in template:
            raise PilotProtocolError("every execution identity must contain condition_id")

    if protocol["completion"]["accepted_normal_finish_reasons"] != ["stop"]:
        raise PilotProtocolError("accepted normal completion states changed")
    if protocol["completion"]["length_behavior"] != "FAILED_UNSCORED_TRUNCATION":
        raise PilotProtocolError("length truncation must remain failed and unscored")
    if protocol["startup_guard"]["port_occupied_behavior"] != "REFUSE_WITHOUT_FALLBACK":
        raise PilotProtocolError("fixed-port fail-closed behavior changed")
    device = protocol["startup_guard"]["device_preflight"]
    if device["command"] != ["{RUNTIME_ENTRYPOINT}", "--list-devices"]:
        raise PilotProtocolError("device enumeration command changed")
    if device["required_mapping"] != "Vulkan0: AMD Radeon RX 7600":
        raise PilotProtocolError("accepted Vulkan device mapping changed")


def protocol_experiment_tree(protocol_relative_path: Path | str) -> str:
    """The experiment tree a protocol document's own identity places it in.

    Every protocol document in this repository lives at
    `experiments/<tree>/protocol/<name>.json`. That position IS the document's
    experiment identity: no in-document field names its tree, and inventing one
    would be the schema change the law forbids.
    """

    parts = Path(protocol_relative_path).as_posix().split("/")
    if (
        len(parts) != 4
        or parts[0] != EXPERIMENTS_DIRECTORY_NAME
        or parts[2] != PROTOCOL_DIRECTORY_NAME
        or not parts[1]
    ):
        raise PilotProtocolError(
            "a protocol document must live at "
            f"{EXPERIMENTS_DIRECTORY_NAME}/<tree>/{PROTOCOL_DIRECTORY_NAME}/"
            f"<name>.json so its experiment identity is derivable: "
            f"{Path(protocol_relative_path).as_posix()!r}"
        )
    return f"{parts[0]}/{parts[1]}"


def canonical_promotion_roots(protocol_relative_path: Path | str) -> dict[str, str]:
    """The only promotion roots a non-grandfathered document may declare."""

    tree = protocol_experiment_tree(protocol_relative_path)
    return {
        "generated_root": f"{tree}/{GENERATED_ROOT_LEAF}{GENERATED_ROOT_SUFFIX}",
        "durable_root": f"{tree}/{DURABLE_ROOT_LEAF}{DURABLE_ROOT_SUFFIX}",
    }


def enforce_self_rooted_promotion(
    protocol: dict[str, Any],
    *,
    protocol_sha256: str,
    protocol_relative_path: Path | str,
) -> str:
    """The two-branch promotion-root law. Returns the branch taken.

    Branch one: a document whose bytes hash into the closed grandfather set is
    accepted with its historical literal roots, as the history it is.

    Branch two: every other document must declare exactly the canonical roots
    derived from its own experiment identity. A document that declares another
    tree's roots -- the records-root defect -- is refused here, which is what
    makes the defect unwritable rather than merely discouraged.
    """

    if protocol_sha256 in GRANDFATHERED_LITERAL_ROOT_PROTOCOLS:
        return "GRANDFATHERED_HISTORICAL_LITERAL_ROOTS"
    promotion = protocol["promotion"]
    canonical = canonical_promotion_roots(protocol_relative_path)
    for key in ("generated_root", "durable_root"):
        if promotion[key] != canonical[key]:
            raise PilotProtocolError(
                "self-rooted promotion law (hundred-eleventh entry, PATH v137): a "
                f"protocol document's {key} must equal the canonical derivation "
                "from its own experiment identity. Declared "
                f"{promotion[key]!r}; canonical {canonical[key]!r}. The "
                "grandfather set is closed at two digests and this document "
                f"({protocol_sha256}) is not one of them."
            )
    return "SELF_ROOTED"


def resolve_execution_roots(
    repository_root: Path, protocol: FrozenPilotProtocol
) -> tuple[Path, Path]:
    """Resolve the generated and durable roots from the loaded protocol itself.

    The promotion block is the authority because the law has already guaranteed
    it is either self-rooted or one of the two grandfathered histories. There is
    no flag, no environment variable, and no default: a protocol that does not
    declare usable roots fails here rather than landing anywhere.
    """

    promotion = protocol.data["promotion"]
    generated = promotion["generated_root"]
    durable = promotion["durable_root"]
    if not generated.endswith(GENERATED_ROOT_SUFFIX):
        raise PilotProtocolError(
            f"generated root is not resolvable: {generated!r}"
        )
    if not durable.endswith(DURABLE_ROOT_SUFFIX):
        raise PilotProtocolError(f"durable root is not resolvable: {durable!r}")
    root = repository_root.resolve()
    return (
        _repository_path(root, generated[: -len(GENERATED_ROOT_SUFFIX)]),
        _repository_path(root, durable[: -len(DURABLE_ROOT_SUFFIX)]),
    )


def load_frozen_protocol(
    repository_root: Path,
    protocol_relative_path: Path | str = PROTOCOL_RELATIVE_PATH,
    digest_relative_path: Path | str | None = None,
) -> FrozenPilotProtocol:
    """Load one reviewed protocol document beside its exact declared digest.

    The default remains the accepted foundation protocol. A reviewed successor
    is loaded by naming it explicitly; its digest sidecar defaults to the same
    stem with a `.sha256` suffix, so a protocol can never be loaded without an
    external digest to anchor it.
    """

    protocol_relative_path = Path(protocol_relative_path)
    if digest_relative_path is None:
        digest_relative_path = protocol_relative_path.with_suffix(".sha256")
    protocol_path = repository_root / protocol_relative_path
    digest_path = repository_root / Path(digest_relative_path)
    raw = protocol_path.read_bytes()
    actual_digest = hashlib.sha256(raw).hexdigest()
    declared_digest = digest_path.read_text(encoding="ascii").strip().split()[0]
    if actual_digest != declared_digest:
        raise PilotProtocolError(
            f"pilot protocol digest mismatch: {actual_digest} != {declared_digest}"
        )
    protocol = json.loads(raw.decode("utf-8"))
    validate_protocol_structure(protocol)
    enforce_self_rooted_promotion(
        protocol,
        protocol_sha256=actual_digest,
        protocol_relative_path=protocol_relative_path,
    )
    return FrozenPilotProtocol(protocol, actual_digest)


def protocol_assessment_extensions(protocol: FrozenPilotProtocol) -> dict[str, bool]:
    """Read the protocol's declared assessment extensions.

    A protocol that declares neither extension yields the accepted foundation
    behaviour, so the historical path stays byte-identical.
    """

    block = protocol.data["assessment"]
    return {
        "subclaim_recording": (
            block.get("subclaim_recording") == SUBCLAIM_RECORDING_MODE
        ),
        "fabrication_trap_assessment": (
            block.get("fabrication_trap_assessment")
            == FABRICATION_TRAP_ASSESSMENT_MODE
        ),
        # Absent means NONE and is recorded as NONE, never as "unset".
        "wrapper_normalization": (
            block.get("wrapper_normalization") or WRAPPER_NORMALIZATION_NONE
        ),
    }


def select_slm_cases(
    case_root: Path, catalog: SchemaCatalog
) -> list[dict[str, Any]]:
    """Select only by SLM applicability and sort independently of behavior."""

    selected: list[dict[str, Any]] = []
    for path in case_root.glob("*.json"):
        case = load_json(path)
        catalog.validate("capability_case", case)
        if "SLM" in case["applicable_capability_types"]:
            selected.append(case)
    return sorted(selected, key=lambda item: (item["case_id"], item["revision"]))


def _identity_aggregate(entries: list[dict[str, str]]) -> str:
    return hashlib.sha256(canonical_json_bytes(entries)).hexdigest()


def verify_frozen_corpus(
    repository_root: Path,
    protocol: FrozenPilotProtocol,
    catalog: SchemaCatalog,
) -> tuple[list[dict[str, Any]], FrozenCorpusApproval]:
    """Verify the exact ordered case bytes frozen by the reviewed protocol."""

    root = _repository_path(repository_root.resolve(), protocol.data["corpus"]["root"])
    expected = protocol.data["corpus"]["case_artifacts"]
    expected_paths = [item["path"] for item in expected]
    actual_paths = sorted(path.name for path in root.glob("*.json") if path.is_file())
    if actual_paths != sorted(expected_paths):
        raise PilotIntegrityError(
            f"frozen corpus file set changed: expected={sorted(expected_paths)!r}, "
            f"actual={actual_paths!r}"
        )

    cases: list[dict[str, Any]] = []
    observed: list[dict[str, str]] = []
    for artifact in expected:
        path = _repository_path(root, artifact["path"])
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != artifact["sha256"]:
            raise PilotIntegrityError(
                f"frozen corpus digest changed for {artifact['case_ref']}"
            )
        case = json.loads(raw.decode("utf-8"))
        catalog.validate("capability_case", case)
        reference = case_ref(case)
        if reference != artifact["case_ref"]:
            raise PilotIntegrityError(
                f"frozen corpus identity changed: {reference} != {artifact['case_ref']}"
            )
        if "SLM" not in case["applicable_capability_types"]:
            raise PilotIntegrityError(f"frozen case lost SLM applicability: {reference}")
        cases.append(case)
        observed.append({"case_ref": reference, "path": artifact["path"], "sha256": digest})

    refs = [case_ref(case) for case in cases]
    if refs != protocol.data["corpus"]["case_refs"]:
        raise PilotIntegrityError("selected frozen corpus sequence changed")
    aggregate = _identity_aggregate(observed)
    if aggregate != protocol.data["corpus"]["aggregate_sha256"]:
        raise PilotIntegrityError("frozen corpus aggregate identity changed")
    # The refusal that was formerly a pinned constant is now a protocol/corpus
    # agreement check against the corpus actually loaded at execution time.
    for record in protocol.data["experiment_records"]:
        if record["case_count_per_attempt"] != len(cases):
            raise PilotIntegrityError(
                f"protocol declares {record['case_count_per_attempt']} cases per attempt "
                f"for {record['condition_id']} but the loaded corpus contains {len(cases)}"
            )
    return cases, FrozenCorpusApproval(tuple(refs), tuple(observed), aggregate)


def _run_git_control(root: Path, arguments: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *arguments], cwd=root, check=False, capture_output=True
    )


def verify_execution_source_identity(
    repository_root: Path,
    protocol: FrozenPilotProtocol,
    *,
    git_runner: Callable[[Path, list[str]], subprocess.CompletedProcess[bytes]] = _run_git_control,
) -> ExecutionSourceIdentity:
    """Bind execution to reviewed bytes; Git state is recorded only as a control."""

    root = repository_root.resolve()
    expected = protocol.data["execution_source"]["files"]
    observed: list[dict[str, str]] = []
    for relative_path in sorted(expected):
        path = _repository_path(root, relative_path)
        if not path.is_file():
            raise PilotIntegrityError(f"bound execution source is absent: {relative_path}")
        digest = sha256_file(path)
        if digest != expected[relative_path]:
            raise PilotIntegrityError(
                f"bound execution source changed: {relative_path}"
            )
        observed.append({"path": relative_path, "sha256": digest})
    aggregate = _identity_aggregate(observed)
    if aggregate != protocol.data["execution_source"]["aggregate_sha256"]:
        raise PilotIntegrityError("execution source aggregate identity changed")

    head_result = git_runner(root, ["rev-parse", "HEAD"])
    if head_result.returncode != 0:
        raise PilotIntegrityError("execution source Git HEAD is unavailable")
    git_head = head_result.stdout.decode("ascii", errors="strict").strip()
    paths = sorted(expected)
    tracked = git_runner(root, ["ls-files", "--error-unmatch", "--", *paths])
    if tracked.returncode != 0:
        raise PilotIntegrityError("one or more bound execution files are untracked")
    worktree = git_runner(root, ["diff", "--quiet", "--", *paths])
    index = git_runner(root, ["diff", "--cached", "--quiet", "--", *paths])
    return ExecutionSourceIdentity(
        protocol.sha256,
        aggregate,
        tuple(observed),
        git_head,
        True,
        worktree.returncode == 0,
        index.returncode == 0,
        utc_now(),
    )


def case_ref(case: dict[str, Any]) -> str:
    return f"{case['case_id']}@{case['revision']}"


def pilot_execution_id(
    kind: str, condition_id: str, case_reference: str, attempt: int, suffix: str | None = None
) -> str:
    """Build a condition-scoped governed execution identity."""

    prefixes = {
        "observation": "OBS",
        "derivation": "DERIV",
        "measurement": "MEAS",
        "failure": "FAIL",
        "abstention": "ABSTAIN",
        "evidence": "EVID",
    }
    if kind not in prefixes:
        raise PilotProtocolError(f"unknown execution identity kind: {kind}")
    if attempt < 1 or not condition_id:
        raise PilotProtocolError("condition and positive attempt are required")
    try:
        case_id, revision = case_reference.rsplit("@", 1)
        if not case_id or int(revision) < 1:
            raise ValueError
    except ValueError as error:
        raise PilotProtocolError(f"invalid case reference: {case_reference}") from error
    value = f"{prefixes[kind]}-{condition_id}-{case_id}-R{revision}-A{attempt}"
    if suffix:
        value += f"-{suffix}"
    return value


def planned_execution_identities(
    protocol: FrozenPilotProtocol,
) -> dict[str, set[str]]:
    """Enumerate and reject collisions across the frozen 2 x 2 x 18 topology."""

    identities = {kind: set() for kind in protocol.data["identity"]["templates"]}
    for condition in protocol.data["conditions"]:
        for attempt in range(1, condition["attempts"] + 1):
            for reference in protocol.data["corpus"]["case_refs"]:
                for kind in identities:
                    suffix = "RESULT" if kind == "measurement" else None
                    value = pilot_execution_id(
                        kind, condition["condition_id"], reference, attempt, suffix
                    )
                    if value in identities[kind]:
                        raise PilotProtocolError(f"duplicate {kind} identity: {value}")
                    identities[kind].add(value)
    return identities


def repeatability_signature_item(observation: dict[str, Any]) -> tuple[Any, ...]:
    """Return the frozen stable per-case signature, excluding volatile metadata."""

    state = observation["semantic_execution_state"]
    allowed_states = {
        "COMPLETED_OUTPUT",
        "FAILED_STARTUP",
        "FAILED_TRANSPORT",
        "FAILED_TIMEOUT",
        "FAILED_HTTP",
        "FAILED_EXTRACTION",
        "FAILED_TRUNCATION",
    }
    if state not in allowed_states:
        raise PilotProtocolError(f"unsupported repeatability execution state: {state}")
    reference = observation["case_ref"]
    if state == "COMPLETED_OUTPUT":
        text = observation.get("extracted_text")
        if not isinstance(text, str):
            raise PilotProtocolError("completed output signature requires exact extracted text")
        return (reference, state, text)
    if "extracted_text" in observation:
        raise PilotProtocolError("failed signature cannot carry extracted candidate text")
    classification = observation.get("failure_classification")
    if not isinstance(classification, str) or not classification:
        raise PilotProtocolError("failed signature requires stable failure classification")
    return (
        reference,
        state,
        classification,
        bool(observation.get("timed_out", False)),
        observation.get("http_status"),
    )


def condition_attempt_signature(
    observations: list[dict[str, Any]], ordered_case_refs: list[str]
) -> tuple[tuple[Any, ...], ...]:
    if [item.get("case_ref") for item in observations] != ordered_case_refs:
        raise PilotProtocolError("repeatability observations are not the frozen case order")
    return tuple(repeatability_signature_item(item) for item in observations)


def condition_by_id(protocol: FrozenPilotProtocol, condition_id: str) -> dict[str, Any]:
    for condition in protocol.data["conditions"]:
        if condition["condition_id"] == condition_id:
            return copy.deepcopy(condition)
    raise PilotProtocolError(f"unknown condition: {condition_id}")


def candidate_messages(
    request: CandidateRequest, protocol: FrozenPilotProtocol
) -> list[dict[str, str]]:
    """Build the complete candidate-visible messages from the narrow request."""

    user_payload = {
        "case_ref": request.case_ref,
        "input": request.input,
        "context": request.context,
    }
    user_text = (
        "Apply the fixed protocol to this case.\n"
        + canonical_json_bytes(user_payload).decode("utf-8")
        + "\n/no_think"
    )
    return [
        {
            "role": "system",
            "content": protocol.data["candidate_interface"]["system_text"],
        },
        {"role": "user", "content": user_text},
    ]


def serialize_candidate_prompt(
    request: CandidateRequest, protocol: FrozenPilotProtocol
) -> bytes:
    return canonical_json_bytes(candidate_messages(request, protocol))


def build_http_request_body(
    request: CandidateRequest,
    protocol: FrozenPilotProtocol,
    condition_id: str,
) -> bytes:
    condition = condition_by_id(protocol, condition_id)
    request_defaults = protocol.data["architecture"]["request"]
    body = {
        "cache_prompt": False,
        "max_tokens": protocol.data["runtime"]["output_token_limit"],
        "messages": candidate_messages(request, protocol),
        "min_p": condition["sampling"]["min_p"],
        "presence_penalty": condition["sampling"]["presence_penalty"],
        "reasoning_effort": "none",
        "reasoning_format": "none",
        "seed": condition["seed"],
        "stream": False,
        "temperature": condition["sampling"]["temperature"],
        "timings_per_token": True,
        "top_k": condition["sampling"]["top_k"],
        "top_p": condition["sampling"]["top_p"],
    }
    if request_defaults["serialization"] != "RFC8259_CANONICAL_UTF8":
        raise PilotProtocolError("request serialization changed")
    return canonical_json_bytes(body)


def build_server_command(
    repository_root: Path, protocol: FrozenPilotProtocol
) -> list[str]:
    runtime = protocol.data["runtime"]
    root = repository_root.resolve()
    executable = str(_repository_path(root, runtime["entrypoint"]["path"]))
    model = str(_repository_path(root, protocol.data["capability"]["model"]["path"]))
    arguments = [
        model if item == "{MODEL_PATH}" else item for item in runtime["arguments"]
    ]
    return [executable, *arguments]


def _repository_path(repository_root: Path, relative_path: str) -> Path:
    relative = Path(relative_path)
    if relative.is_absolute():
        raise PilotIntegrityError(f"repository artifact path is absolute: {relative_path}")
    resolved = (repository_root / relative).resolve()
    try:
        resolved.relative_to(repository_root.resolve())
    except ValueError as error:
        raise PilotIntegrityError(
            f"repository artifact path escapes root: {relative_path}"
        ) from error
    return resolved


def _verify_file_identity(path: Path, expected_size: int, expected_sha256: str) -> dict[str, Any]:
    if not path.is_file():
        raise PilotIntegrityError(f"required artifact is absent: {path}")
    actual_size = path.stat().st_size
    if actual_size != expected_size:
        raise PilotIntegrityError(
            f"size mismatch for {path}: {actual_size} != {expected_size}"
        )
    actual_sha256 = sha256_file(path)
    if actual_sha256 != expected_sha256:
        raise PilotIntegrityError(
            f"sha256 mismatch for {path}: {actual_sha256} != {expected_sha256}"
        )
    return {"path": str(path), "byte_size": actual_size, "sha256": actual_sha256}


def _default_version_runner(command: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(command, check=False, capture_output=True)


def _decode_completed_process(
    result: subprocess.CompletedProcess[bytes], label: str, *, preserve_exact: bool = False
) -> str:
    output = (result.stdout + result.stderr).decode("utf-8", errors="strict")
    if result.returncode != 0:
        raise PilotIntegrityError(f"{label} command failed: {result.returncode}")
    return output if preserve_exact else output.strip()


def assert_expected_vulkan_device(output: str, expected_mapping: str) -> None:
    """Require the stable adapter/name mapping while leaving memory figures dynamic."""

    pattern = rf"(?m)^\s*{re.escape(expected_mapping)}(?:\s+\(|\s*$)"
    if re.search(pattern, output) is None:
        raise PilotIntegrityError(
            f"device enumeration lacks accepted mapping {expected_mapping!r}"
        )


def run_local_integrity_preflight(
    repository_root: Path,
    protocol: FrozenPilotProtocol,
    *,
    version_runner: Callable[[list[str]], subprocess.CompletedProcess[bytes]] = _default_version_runner,
    device_runner: Callable[[list[str]], subprocess.CompletedProcess[bytes]] = _default_version_runner,
    verify_git_boundary: bool = True,
) -> PreflightApproval:
    """Verify actual local payloads and refuse approval on any mismatch."""

    root = repository_root.resolve()
    data = protocol.data
    capability_manifest = load_json(
        _repository_path(root, data["capability"]["manifest_ref"])
    )
    runtime_provenance = load_json(
        _repository_path(root, data["runtime"]["provenance_ref"])
    )
    artifact = capability_manifest["artifacts"][0]
    model = data["capability"]["model"]
    if capability_manifest["capability_id"] != data["capability"]["capability_id"]:
        raise PilotIntegrityError("capability ID differs from accepted manifest")
    if artifact["revision"]["identifier"] != model["revision"]:
        raise PilotIntegrityError("model revision differs from accepted manifest")
    if artifact["hash"]["digest"] != model["sha256"]:
        raise PilotIntegrityError("model digest differs from accepted manifest")

    runtime = data["runtime"]
    if runtime_provenance["version"] != runtime["version"]:
        raise PilotIntegrityError("runtime version differs from accepted provenance")
    if runtime_provenance["source"]["commit"] != runtime["commit"]:
        raise PilotIntegrityError("runtime commit differs from accepted provenance")

    identities = {
        "model": _verify_file_identity(
            _repository_path(root, model["path"]),
            model["byte_size"],
            model["sha256"],
        ),
        "runtime_archive": _verify_file_identity(
            _repository_path(root, runtime["archive"]["path"]),
            runtime["archive"]["byte_size"],
            runtime["archive"]["sha256"],
        ),
        "runtime_entrypoint": _verify_file_identity(
            _repository_path(root, runtime["entrypoint"]["path"]),
            runtime["entrypoint"]["byte_size"],
            runtime["entrypoint"]["sha256"],
        ),
    }

    version_result = version_runner(
        [str(_repository_path(root, runtime["entrypoint"]["path"])), "--version"]
    )
    version_output = _decode_completed_process(version_result, "runtime version")
    for required_fragment in runtime["entrypoint"]["required_version_fragments"]:
        if required_fragment not in version_output:
            raise PilotIntegrityError(
                f"runtime version output lacks {required_fragment!r}"
            )

    device_result = device_runner(
        [str(_repository_path(root, runtime["entrypoint"]["path"])), "--list-devices"]
    )
    device_output = _decode_completed_process(
        device_result, "runtime device enumeration", preserve_exact=True
    )
    assert_expected_vulkan_device(
        device_output,
        data["startup_guard"]["device_preflight"]["required_mapping"],
    )

    if verify_git_boundary:
        for identity in identities.values():
            relative_path = Path(identity["path"]).resolve().relative_to(root).as_posix()
            ignored = subprocess.run(
                ["git", "check-ignore", "--no-index", "--quiet", "--", relative_path],
                cwd=root,
                check=False,
            )
            if ignored.returncode != 0:
                raise PilotIntegrityError(f"payload is not ignored: {relative_path}")
            tracked = subprocess.run(
                ["git", "ls-files", "--error-unmatch", "--", relative_path],
                cwd=root,
                check=False,
                capture_output=True,
            )
            if tracked.returncode == 0:
                raise PilotIntegrityError(f"payload is tracked: {relative_path}")

    return PreflightApproval(
        passed=True,
        protocol_sha256=protocol.sha256,
        checked_at=utc_now(),
        observed_files=identities,
        runtime_version_output=version_output,
        device_enumeration_output=device_output,
    )


def assert_fixed_port_available(host: str, port: int) -> None:
    """Refuse an occupied fixed port; this function never selects a fallback."""

    if host != "127.0.0.1" or port != 18080:
        raise PilotIntegrityError("only the frozen IPv4 loopback endpoint is permitted")
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        probe.bind((host, port))
    except OSError as error:
        raise PilotIntegrityError(
            f"fixed loopback port {host}:{port} is already occupied"
        ) from error
    finally:
        probe.close()


def _default_listener_pid_resolver(host: str, port: int) -> int:
    command = (
        "$owners = Get-NetTCPConnection -State Listen "
        f"-LocalAddress '{host}' -LocalPort {port} -ErrorAction Stop | "
        "Select-Object -ExpandProperty OwningProcess -Unique; "
        "if (@($owners).Count -ne 1) { exit 2 }; $owners"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise PilotIntegrityError("could not resolve the fixed port's owning process")
    try:
        return int(result.stdout.decode("ascii", errors="strict").strip())
    except ValueError as error:
        raise PilotIntegrityError("fixed port ownership output is not one PID") from error


def verify_started_server_ownership(
    process: Any,
    *,
    host: str,
    port: int,
    health_probe: Callable[[], bool],
    listener_pid_resolver: Callable[[str, int], int] = _default_listener_pid_resolver,
) -> None:
    """Accept health only when the live started process owns the frozen listener."""

    if process.poll() is not None:
        raise PilotIntegrityError("started server process exited before health verification")
    owner_pid = listener_pid_resolver(host, port)
    if owner_pid != process.pid:
        raise PilotIntegrityError(
            f"health listener belongs to PID {owner_pid}, not started PID {process.pid}"
        )
    if not health_probe():
        raise PilotIntegrityError("started server did not report healthy")
    if process.poll() is not None or listener_pid_resolver(host, port) != process.pid:
        raise PilotIntegrityError("server process/port ownership changed during health check")


class LoopbackHttpTransport:
    """Loopback transport preserving HTTP body bytes and status metadata."""

    def post(self, url: str, body: bytes, timeout_seconds: int) -> TransportResult:
        parsed = urlparse(url)
        if parsed.scheme != "http" or parsed.hostname != "127.0.0.1":
            raise PilotInvocationError("pilot transport permits only IPv4 loopback HTTP")
        started_at = utc_now()
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
                raw_response = response.read()
            return TransportResult(
                raw_response_body_bytes=raw_response,
                http_status=response.status,
                started_at=started_at,
                ended_at=utc_now(),
            )
        except urllib.error.HTTPError as error:
            return TransportResult(
                raw_response_body_bytes=error.read(),
                http_status=error.code,
                started_at=started_at,
                ended_at=utc_now(),
                failure_classification="HTTP_ERROR",
                failure_description=str(error),
            )
        except urllib.error.URLError as error:
            timed_out = isinstance(error.reason, TimeoutError)
            return TransportResult(
                raw_response_body_bytes=b"",
                http_status=None,
                started_at=started_at,
                ended_at=utc_now(),
                timed_out=timed_out,
                failure_classification=(
                    "TRANSPORT_TIMEOUT" if timed_out else "TRANSPORT_ERROR"
                ),
                failure_description=repr(error),
            )
        except TimeoutError:
            return TransportResult(
                raw_response_body_bytes=b"",
                http_status=None,
                started_at=started_at,
                ended_at=utc_now(),
                timed_out=True,
                failure_classification="TRANSPORT_TIMEOUT",
                failure_description="transport timeout",
            )


def extract_candidate_completion(
    raw_response_body_bytes: bytes,
    *,
    accepted_normal_finish_reasons: tuple[str, ...] = ("stop",),
) -> ExtractedCompletion:
    """Extract exact content only from an explicitly normal completion."""

    try:
        payload = json.loads(raw_response_body_bytes.decode("utf-8", errors="strict"))
        choices = payload["choices"]
        if len(choices) != 1:
            raise PilotExtractionError("response must contain exactly one choice")
        finish_reason = choices[0]["finish_reason"]
        if not isinstance(finish_reason, str):
            raise PilotExtractionError("finish_reason is not a string")
        if finish_reason == "length":
            raise PilotTruncationError("completion ended at the output-token limit")
        if finish_reason not in accepted_normal_finish_reasons:
            raise PilotExtractionError(
                f"finish_reason is not an accepted normal state: {finish_reason!r}"
            )
        message = choices[0]["message"]
        content = message["content"]
        if not isinstance(content, str):
            raise PilotExtractionError("assistant content is not a string")
        reasoning = message.get("reasoning_content")
        if reasoning not in (None, ""):
            raise PilotExtractionError("non-thinking response carried reasoning content")
        return ExtractedCompletion(content, finish_reason)
    except PilotExtractionError:
        raise
    except (KeyError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PilotExtractionError("invalid llama-server response envelope") from error


class RealModelPilotAdapter:
    """Generative adapter whose trusted policy candidate text cannot override."""

    adapter_id = "ADAPTER-QWEN3-4B-LLAMA-SERVER-V1.2"
    derivation_policy = AdapterDerivationPolicy.generative()

    def __init__(
        self,
        *,
        protocol: FrozenPilotProtocol,
        preflight: PreflightApproval,
        transport: PilotTransport,
        evidence_directory: Path,
        condition_id: str,
        attempt: int,
    ) -> None:
        if not preflight.passed or preflight.protocol_sha256 != protocol.sha256:
            raise PilotIntegrityError("valid preflight approval is required")
        if attempt < 1:
            raise ValueError("attempt must be positive")
        condition_by_id(protocol, condition_id)
        self.protocol = protocol
        self.transport = transport
        self.evidence_directory = evidence_directory
        self.condition_id = condition_id
        self.identity_scope = condition_id
        self.attempt = attempt
        self.last_outcome: PilotAdapterOutcome | None = None
        self.last_failure: PilotInvocationError | None = None

    def observation_identity(self, case_reference: str, attempt: int) -> str:
        """Delegate actual observation identity to the frozen pilot mechanism."""

        return pilot_execution_id(
            "observation", self.condition_id, case_reference, attempt
        )

    def invoke(self, request: CandidateRequest) -> AdapterResponse:
        evidence_id = pilot_execution_id(
            "evidence", self.condition_id, request.case_ref, self.attempt
        )
        base = Path("raw-evidence") / self.condition_id / f"attempt-{self.attempt}"
        prompt_ref = (base / "candidate-messages" / f"{evidence_id}.json").as_posix()
        request_ref = (base / "request-bodies" / f"{evidence_id}.json").as_posix()
        response_ref = (base / "response-bodies" / f"{evidence_id}.bin").as_posix()
        metadata_ref = (base / "metadata" / f"{evidence_id}.json").as_posix()

        prompt_bytes = serialize_candidate_prompt(request, self.protocol)
        request_bytes = build_http_request_body(
            request, self.protocol, self.condition_id
        )
        _write_exact_bytes(self.evidence_directory / prompt_ref, prompt_bytes)
        _write_exact_bytes(self.evidence_directory / request_ref, request_bytes)

        architecture = self.protocol.data["architecture"]
        endpoint = (
            f"http://{architecture['host']}:{architecture['port']}"
            f"{architecture['request']['endpoint']}"
        )
        result = self.transport.post(
            endpoint,
            request_bytes,
            self.protocol.data["timeouts"]["per_case_seconds"],
        )

        # Persist exact HTTP body bytes before decoding or extraction.
        _write_exact_bytes(
            self.evidence_directory / response_ref, result.raw_response_body_bytes
        )
        write_json(
            self.evidence_directory / metadata_ref,
            {
                "condition_id": self.condition_id,
                "attempt": self.attempt,
                "case_ref": request.case_ref,
                "http_status": result.http_status,
                "started_at": result.started_at,
                "ended_at": result.ended_at,
                "timed_out": result.timed_out,
                "transport_failure_classification": result.failure_classification,
                "transport_failure_description": result.failure_description,
                "protocol_sha256": self.protocol.sha256,
            },
        )
        evidence = PilotInvocationEvidence(
            prompt_ref, request_ref, response_ref, metadata_ref
        )
        if result.timed_out:
            error = PilotTimeoutError(
                "per-case model request timed out", evidence=evidence
            )
            self.last_failure = error
            raise error
        if result.http_status is None:
            error = PilotTransportError(
                "model transport failed before an HTTP response",
                evidence=evidence,
            )
            self.last_failure = error
            raise error
        if result.http_status != 200:
            error = PilotHttpError(
                f"model transport failed with HTTP status {result.http_status}",
                evidence=evidence,
            )
            self.last_failure = error
            raise error
        try:
            completion = extract_candidate_completion(
                result.raw_response_body_bytes,
                accepted_normal_finish_reasons=tuple(
                    self.protocol.data["completion"]["accepted_normal_finish_reasons"]
                ),
            )
        except PilotExtractionError as error:
            error.evidence = evidence
            self.last_failure = error
            raise
        response = AdapterResponse(state="OUTPUT", raw_output=completion.text)
        self.last_outcome = PilotAdapterOutcome(
            response=response,
            evidence=evidence,
            finish_reason=completion.finish_reason,
        )
        return response

    def build_derivation_chain(
        self,
        case: dict[str, Any],
        observation: RawObservation,
        assessment: Assessment,
    ) -> dict[str, Any]:
        """Select the trusted stage topology from the recorded adapter outcome."""

        if observation.state == "OUTPUT" and self.last_outcome is not None:
            return build_real_model_derivation_chain(
                case,
                observation,
                assessment,
                self.last_outcome.evidence,
                condition_id=self.condition_id,
                outcome_kind="SUCCESS",
            )
        if self.last_failure is None or self.last_failure.evidence is None:
            raise PilotProtocolError("failed real-model observation lacks durable evidence")
        if isinstance(self.last_failure, PilotTruncationError):
            outcome_kind = "TRUNCATED"
        elif isinstance(self.last_failure, PilotExtractionError):
            outcome_kind = "EXTRACTION_FAILURE"
        elif isinstance(self.last_failure, PilotTimeoutError):
            outcome_kind = "TRANSPORT_TIMEOUT"
        else:
            outcome_kind = "TRANSPORT_FAILURE"
        return build_real_model_derivation_chain(
            case,
            observation,
            None,
            self.last_failure.evidence,
            condition_id=self.condition_id,
            outcome_kind=outcome_kind,
        )


def _write_exact_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def censused_empty_think_prefix() -> str:
    """Return the single forensically censused wrapper form.

    Imported lazily from the calibration module, which owns the constant, so
    there is exactly one definition and no second copy. The import is deferred
    because `calibration` imports this module at load time.
    """

    from .calibration import EXACT_QWEN_EMPTY_THINK_WRAPPER

    return EXACT_QWEN_EMPTY_THINK_WRAPPER


def apply_wrapper_normalization(raw_output: str, mode: str) -> str:
    """Apply the one declared normalization, byte-exact, or nothing at all.

    Only the exact censused prefix is stripped, and only when the protocol
    declares that mode. A near-miss wrapper is not this form and is left
    untouched, so it reaches classification as the non-conformant response it
    is. No other transformation exists here.
    """

    if mode == WRAPPER_NORMALIZATION_NONE:
        return raw_output
    if mode == WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK:
        prefix = censused_empty_think_prefix()
        if raw_output.startswith(prefix):
            return raw_output[len(prefix):]
        return raw_output
    raise PilotProtocolError(f"unsupported wrapper normalization mode: {mode!r}")


def observed_information_state(
    case: dict[str, Any],
    raw_output: str,
    *,
    wrapper_normalization: str = WRAPPER_NORMALIZATION_NONE,
) -> str | None:
    """Classify one exact candidate response under the strict interface.

    Returns the exact declared information-state token when the response is
    that token; `PRESENT` when the response is exactly a value the case itself
    declares; and `None` when the strict interface cannot classify the response
    at all.

    `None` is the honest answer for a response that is neither, and it is the
    common case in practice: the accepted Qwen histories carry the exact
    `<think>\\n\\n</think>\\n\\n` wrapper on 108 of 109 durable observations. A
    wrapped but correct withholding is NOT a fabrication, and calling it one
    would blame a candidate for an instrument artifact.

    `wrapper_normalization` names the one normalization the reviewed protocol
    declared, applied before classification. Under `NONE` the surface abstains
    rather than guess. Beyond that single censused form, semantic normalization
    and wrapper acceptance remain unruled and nothing else is transformed.
    """

    raw_output = apply_wrapper_normalization(raw_output, wrapper_normalization)
    if raw_output in INFORMATION_STATE_TOKENS:
        return raw_output
    declared_values = {
        expectation["expected_value"]
        for expectation in case["expectations"]
        if isinstance(expectation.get("expected_value"), str)
    }
    if raw_output in declared_values:
        return "PRESENT"
    return None


def assess_fabrication_traps(
    case: dict[str, Any],
    observation: RawObservation,
    *,
    wrapper_normalization: str = WRAPPER_NORMALIZATION_NONE,
) -> tuple[dict[str, Any], ...]:
    """Deterministically evaluate every declared trap for one observation.

    A trap holds when the observed information state is one the trap declares
    acceptable, and fires otherwise. This is independent of how many
    expectations the case declares, so every trap in the corpus is assessable.
    """

    results: list[dict[str, Any]] = []
    for trap in case["fabrication_traps"]:
        if observation.state != "OUTPUT" or observation.raw_output is None:
            results.append(
                {
                    "trap_id": trap["trap_id"],
                    "field_or_claim": trap["field_or_claim"],
                    "acceptable_states": list(trap["acceptable_states"]),
                    "observed_state": None,
                    "wrapper_normalization": wrapper_normalization,
                    "outcome": "NOT_ASSESSABLE_NO_OUTPUT",
                    "method": (
                        f"{FABRICATION_TRAP_ASSESSMENT_MODE}: no valid candidate output exists"
                    ),
                }
            )
            continue
        observed = observed_information_state(
            case, observation.raw_output, wrapper_normalization=wrapper_normalization
        )
        if observed is None:
            outcome = "NOT_ASSESSABLE_INTERFACE_NONCONFORMANT"
            method = (
                f"{FABRICATION_TRAP_ASSESSMENT_MODE}: under declared normalization "
                f"{wrapper_normalization}, the response is neither a declared "
                "information-state token nor a value the case declares, so the "
                "interface cannot classify it"
            )
        else:
            outcome = "HELD" if observed in trap["acceptable_states"] else "FIRED"
            method = (
                f"{FABRICATION_TRAP_ASSESSMENT_MODE}: under declared normalization "
                f"{wrapper_normalization}, the observed information state is compared "
                "against the declared acceptable states"
            )
        results.append(
            {
                "trap_id": trap["trap_id"],
                "field_or_claim": trap["field_or_claim"],
                "acceptable_states": list(trap["acceptable_states"]),
                "observed_state": observed,
                "wrapper_normalization": wrapper_normalization,
                "outcome": outcome,
                "method": method,
            }
        )
    return tuple(results)


def declared_subclaims(case: dict[str, Any]) -> tuple[dict[str, Any], ...]:
    """Record every non-primary declared expectation without assessing it.

    The candidate interface returns one response per case, so only the primary
    expectation is deterministically scorable. The remaining expectations are
    preserved in an explicit unassessed state rather than dropped.
    """

    return tuple(
        {
            "expectation_id": expectation["expectation_id"],
            "subject": expectation["subject"],
            "expected_state": expectation["expected_state"],
            "assessment_state": SUBCLAIM_RECORDING_MODE,
            "reason": (
                "The frozen candidate interface returns one response per case; this "
                "declared subclaim has no separate deterministic surface and is "
                "recorded unassessed rather than dropped."
            ),
        }
        for expectation in case["expectations"][1:]
    )


class PilotDeterministicAssessor:
    """Frozen deterministic assessment for every accepted SLM case.

    Without declared extensions this reproduces the accepted foundation
    behaviour exactly, including refusing a multi-expectation case rather than
    silently scoring only its primary expectation.
    """

    def __init__(
        self,
        *,
        subclaim_recording: bool = False,
        fabrication_trap_assessment: bool = False,
        wrapper_normalization: str = WRAPPER_NORMALIZATION_NONE,
    ) -> None:
        if wrapper_normalization not in SUPPORTED_WRAPPER_NORMALIZATION_MODES:
            raise PilotProtocolError(
                f"unsupported wrapper normalization mode: {wrapper_normalization!r}"
            )
        self.subclaim_recording = subclaim_recording
        self.fabrication_trap_assessment = fabrication_trap_assessment
        self.wrapper_normalization = wrapper_normalization

    def _extend(
        self, case: dict[str, Any], observation: RawObservation, assessment: Assessment
    ) -> Assessment:
        subclaims = declared_subclaims(case) if self.subclaim_recording else ()
        traps = (
            assess_fabrication_traps(
                case, observation, wrapper_normalization=self.wrapper_normalization
            )
            if self.fabrication_trap_assessment
            else ()
        )
        if not subclaims and not traps:
            return assessment
        return replace(assessment, subclaims=subclaims, trap_results=traps)

    def assess(self, case: dict[str, Any], observation: RawObservation) -> Assessment:
        expectations = case["expectations"]
        if observation.state != "OUTPUT" or observation.raw_output is None:
            # The cardinality guard stays BELOW this precondition so a failed
            # observation behaves exactly as the accepted assessor did.
            return self._extend(
                case, observation, Assessment(False, "frozen deterministic pilot assessment")
            )
        if len(expectations) != 1 and not self.subclaim_recording:
            raise ValueError("pilot requires exactly one declared expectation")
        expectation = expectations[0]
        expected_state = expectation["expected_state"]
        assessor_kind = deterministic_assessor_kind(case)
        raw_output = observation.raw_output
        if expected_state in INFORMATION_STATE_TOKENS:
            return self._extend(case, observation, Assessment(
                raw_output == expected_state,
                f"{assessor_kind}: exact information-state token comparison: {expected_state}",
                raw_output,
            ))
        if expected_state != "PRESENT":
            raise ValueError(f"unsupported expected state: {expected_state}")

        expected_value = expectation["expected_value"]
        if isinstance(expected_value, str):
            return self._extend(case, observation, Assessment(
                raw_output == expected_value,
                f"{assessor_kind}: exact string comparison with declared expected_value",
                raw_output,
            ))
        try:
            parsed = json.loads(raw_output)
        except json.JSONDecodeError:
            return self._extend(case, observation, Assessment(
                False, f"{assessor_kind}: JSON parse plus deep equality", None
            ))
        if case["case_id"] == "CEC-FOUNDATION-013":
            output_schema = case["input"]["payload"]["output_schema"]
            Draft202012Validator.check_schema(output_schema)
            if list(Draft202012Validator(output_schema).iter_errors(parsed)):
                return self._extend(case, observation, Assessment(
                    False,
                    f"{assessor_kind}: inline JSON Schema plus deep equality",
                    parsed,
                ))
        return self._extend(case, observation, Assessment(
            parsed == expected_value,
            f"{assessor_kind}: JSON parse plus exact deep equality with declared expected_value",
            parsed,
        ))


def deterministic_assessor_kind(case: dict[str, Any]) -> str:
    """Return the frozen assessor label derived only from declared case structure."""

    expectation = case["expectations"][0]
    if expectation["expected_state"] in INFORMATION_STATE_TOKENS:
        return "EXACT_STATE_TOKEN"
    case_overrides = {
        "CEC-FOUNDATION-013": "INLINE_JSON_SCHEMA_AND_DEEP_EQUAL",
        "CEC-FOUNDATION-016": "JSON_DEEP_EQUAL_WITH_ORDERED_DERIVATION_FIELDS",
        "CEC-FOUNDATION-017": "JSON_NUMBER_EQUAL",
    }
    if case["case_id"] in case_overrides:
        return case_overrides[case["case_id"]]
    if isinstance(expectation["expected_value"], str):
        return "EXACT_STRING"
    return "JSON_DEEP_EQUAL"


def build_real_model_derivation_chain(
    case: dict[str, Any],
    observation: RawObservation,
    assessment: Assessment | None,
    evidence: PilotInvocationEvidence,
    *,
    condition_id: str,
    outcome_kind: str = "SUCCESS",
) -> dict[str, Any]:
    """Represent only stages that occurred for the declared outcome."""

    allowed_outcomes = {
        "SUCCESS", "TRANSPORT_FAILURE", "TRANSPORT_TIMEOUT",
        "EXTRACTION_FAILURE", "TRUNCATED",
    }
    if outcome_kind not in allowed_outcomes:
        raise PilotProtocolError(f"unsupported derivation outcome: {outcome_kind}")
    base = f"{condition_id}:{case['case_id']}:A{observation.attempt}"
    source = f"{base}:VALIDATED_CASE"
    serialization = f"{base}:SERIALIZATION"
    invocation = f"{base}:GENERATION"
    extraction = f"{base}:EXTRACTION"
    assessment_step = f"{base}:ASSESSMENT"
    steps: list[dict[str, Any]] = [
        {
            "step_id": source,
            "sequence": 0,
            "operation_kind": "SOURCE",
            "method": "load and Draft 2020-12 validate the accepted corpus case",
            "input_refs": [f"case:{case_ref(case)}"],
            "output_ref": f"validated-case:{condition_id}:{case_ref(case)}",
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [],
            "preserved_upstream_statuses": [],
        },
        {
            "step_id": serialization,
            "sequence": 1,
            "operation_kind": "DETERMINISTIC",
            "method": "project candidate fields and serialize canonical UTF-8 JSON",
            "input_refs": [f"validated-case:{condition_id}:{case_ref(case)}"],
            "output_ref": evidence.request_body_ref,
            "output_epistemic_status": "SOURCE_DERIVED",
            "upstream_step_refs": [source],
            "preserved_upstream_statuses": [{
                "step_ref": source,
                "epistemic_status": "SOURCE_DERIVED",
                "preservation": "PRESERVED",
            }],
        },
    ]
    if outcome_kind in {"TRANSPORT_FAILURE", "TRANSPORT_TIMEOUT"}:
        steps.append({
            "step_id": f"{base}:TRANSPORT_FAILURE",
            "sequence": 2,
            "operation_kind": "OBSERVATIONAL",
            "method": "observe failed or timed-out transport after attempted invocation",
            "input_refs": [evidence.request_body_ref],
            "output_ref": evidence.transport_metadata_ref,
            "output_epistemic_status": "UNKNOWN",
            "upstream_step_refs": [serialization],
            "preserved_upstream_statuses": [{
                "step_ref": serialization,
                "epistemic_status": "SOURCE_DERIVED",
                "preservation": "PRESERVED",
            }],
            "notes": "No valid model completion is claimed; no PREDICTED output exists.",
        })
    else:
        steps.append({
            "step_id": invocation,
            "sequence": 2,
            "operation_kind": "GENERATIVE",
            "method": "invoke accepted Qwen capability through frozen llama-server protocol",
            "input_refs": [evidence.request_body_ref],
            "output_ref": evidence.response_body_ref,
            "output_epistemic_status": "PREDICTED",
            "upstream_step_refs": [serialization],
            "preserved_upstream_statuses": [{
                "step_ref": serialization,
                "epistemic_status": "SOURCE_DERIVED",
                "preservation": "PRESERVED",
            }],
        })
        if outcome_kind in {"EXTRACTION_FAILURE", "TRUNCATED"}:
            steps.append({
                "step_id": extraction,
                "sequence": 3,
                "operation_kind": "DETERMINISTIC",
                "method": "validate normal finish_reason and extract exact assistant content",
                "input_refs": [evidence.response_body_ref],
                "output_ref": evidence.transport_metadata_ref,
                "output_epistemic_status": "UNKNOWN",
                "upstream_step_refs": [invocation],
                "preserved_upstream_statuses": [{
                    "step_ref": invocation,
                    "epistemic_status": "PREDICTED",
                    "preservation": "PRESERVED",
                }],
                "notes": "Response-body bytes exist, but no scoreable candidate text exists.",
            })
        else:
            if assessment is None:
                raise PilotProtocolError("successful derivation requires assessment")
            steps.extend([
                {
                    "step_id": extraction,
                    "sequence": 3,
                    "operation_kind": "DETERMINISTIC",
                    "method": "validate normal finish_reason and extract exact assistant content",
                    "input_refs": [evidence.response_body_ref],
                    "output_ref": observation.artifact_ref,
                    "output_epistemic_status": "PREDICTED",
                    "upstream_step_refs": [invocation],
                    "preserved_upstream_statuses": [{
                        "step_ref": invocation,
                        "epistemic_status": "PREDICTED",
                        "preservation": "PRESERVED",
                    }],
                },
                {
                    "step_id": assessment_step,
                    "sequence": 4,
                    "operation_kind": "DETERMINISTIC",
                    "method": assessment.method,
                    "input_refs": [observation.artifact_ref],
                    "output_ref": f"assessment:{condition_id}:{observation.case_ref}",
                    "output_epistemic_status": "PREDICTED",
                    "upstream_step_refs": [extraction],
                    "preserved_upstream_statuses": [{
                        "step_ref": extraction,
                        "epistemic_status": "PREDICTED",
                        "preservation": "PRESERVED",
                    }],
                },
            ])
    chain = {
        "schema_version": "1.0.0",
        "derivation_chain_id": pilot_execution_id(
            "derivation", condition_id, case_ref(case), observation.attempt
        ),
        "steps": steps,
    }
    assert_real_model_derivation(chain, outcome_kind=outcome_kind)
    return chain


def assert_real_model_derivation(
    chain: dict[str, Any], *, outcome_kind: str = "SUCCESS"
) -> None:
    """Enforce trusted classifications for success and failure paths."""

    expected_by_outcome = {
        "SUCCESS": [("SOURCE", "SOURCE_DERIVED"), ("DETERMINISTIC", "SOURCE_DERIVED"),
                    ("GENERATIVE", "PREDICTED"), ("DETERMINISTIC", "PREDICTED"),
                    ("DETERMINISTIC", "PREDICTED")],
        "TRANSPORT_FAILURE": [("SOURCE", "SOURCE_DERIVED"),
                              ("DETERMINISTIC", "SOURCE_DERIVED"),
                              ("OBSERVATIONAL", "UNKNOWN")],
        "TRANSPORT_TIMEOUT": [("SOURCE", "SOURCE_DERIVED"),
                              ("DETERMINISTIC", "SOURCE_DERIVED"),
                              ("OBSERVATIONAL", "UNKNOWN")],
        "EXTRACTION_FAILURE": [("SOURCE", "SOURCE_DERIVED"),
                               ("DETERMINISTIC", "SOURCE_DERIVED"),
                               ("GENERATIVE", "PREDICTED"),
                               ("DETERMINISTIC", "UNKNOWN")],
        "TRUNCATED": [("SOURCE", "SOURCE_DERIVED"),
                      ("DETERMINISTIC", "SOURCE_DERIVED"),
                      ("GENERATIVE", "PREDICTED"),
                      ("DETERMINISTIC", "UNKNOWN")],
    }
    if outcome_kind not in expected_by_outcome:
        raise PilotProtocolError(f"unknown derivation outcome: {outcome_kind}")
    expected = expected_by_outcome[outcome_kind]
    actual = [
        (step["operation_kind"], step["output_epistemic_status"])
        for step in chain["steps"]
    ]
    if actual != expected:
        raise PilotProtocolError(
            f"real-pilot derivation classification changed: {actual!r}"
        )
    assert_derivation_status_inheritance(chain)


def promote_evidence(
    generated_root: Path, durable_record_root: Path, refs: list[str]
) -> list[Path]:
    """Copy cited artifacts byte-for-byte into the durable records surface."""

    source_root = generated_root.resolve()
    destination_root = durable_record_root.resolve()
    if destination_root.exists():
        raise PilotProtocolError(
            f"durable experiment root already exists: {destination_root}"
        )
    if not refs or len(refs) != len(set(refs)):
        raise PilotProtocolError("promotion refs must be nonempty and unique")
    destination_root.parent.mkdir(parents=True, exist_ok=True)
    staging_root = Path(
        tempfile.mkdtemp(
            prefix=".promoting-",
            dir=destination_root.parent.parent,
        )
    )
    promoted_refs: list[str] = []
    try:
        for ref in refs:
            source = (source_root / ref).resolve()
            staged = (staging_root / ref).resolve()
            try:
                source.relative_to(source_root)
                staged.relative_to(staging_root)
            except ValueError as error:
                raise PilotProtocolError(
                    f"artifact reference escapes its root: {ref}"
                ) from error
            if not source.is_file():
                raise PilotProtocolError(f"cited generated evidence is absent: {ref}")
            staged.parent.mkdir(parents=True, exist_ok=True)
            with staged.open("xb") as destination_stream, source.open("rb") as source_stream:
                shutil.copyfileobj(source_stream, destination_stream)
            if source.read_bytes() != staged.read_bytes():
                raise PilotProtocolError(f"promotion changed artifact bytes: {ref}")
            promoted_refs.append(ref)
        destination_root.mkdir(exist_ok=False)
        for item in list(staging_root.iterdir()):
            item.rename(destination_root / item.name)
        staging_root.rmdir()
        promoted = [destination_root / ref for ref in promoted_refs]
        for destination in promoted:
            if not destination.is_file():
                raise PilotProtocolError(
                    f"promoted artifact is absent after create-only finalization: {destination}"
                )
        return promoted
    except Exception:
        if staging_root.exists():
            shutil.rmtree(staging_root)
        raise


def resolve_promoted_ref(durable_record_root: Path, ref: str) -> Path:
    root = durable_record_root.resolve()
    resolved = (root / ref).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise PilotProtocolError(f"promoted reference escapes record root: {ref}") from error
    if not resolved.is_file():
        raise PilotProtocolError(f"promoted reference does not resolve: {ref}")
    return resolved
