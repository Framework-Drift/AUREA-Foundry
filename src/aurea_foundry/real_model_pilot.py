"""Frozen Phase 5 protocol machinery for the accepted Qwen pilot.

This module can construct and validate the future invocation, but importing it
or running its tests never starts llama-server or invokes the acquired model.
"""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

from .harness import (
    AdapterDerivationPolicy,
    AdapterResponse,
    Assessment,
    CandidateRequest,
    RawObservation,
    SchemaCatalog,
    assert_derivation_status_inheritance,
    load_json,
    sha256_file,
    utc_now,
    write_json,
)


PILOT_IMPLEMENTATION_VERSION = "0.1.0"
PROTOCOL_RELATIVE_PATH = Path(
    "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.json"
)
PROTOCOL_DIGEST_RELATIVE_PATH = Path(
    "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.sha256"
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


class PilotTimeoutError(PilotInvocationError):
    """The frozen per-case timeout elapsed."""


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


@dataclass(frozen=True)
class TransportResult:
    raw_response_bytes: bytes
    raw_stdout_bytes: bytes
    raw_stderr_bytes: bytes
    exit_code: int
    started_at: str
    ended_at: str
    timed_out: bool = False


@dataclass(frozen=True)
class PilotInvocationEvidence:
    prompt_ref: str
    request_ref: str
    response_ref: str
    stdout_ref: str
    stderr_ref: str
    metadata_ref: str


@dataclass(frozen=True)
class PilotAdapterOutcome:
    response: AdapterResponse
    evidence: PilotInvocationEvidence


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
            "capability",
            "corpus",
            "candidate_interface",
            "architecture",
            "runtime",
            "conditions",
            "timeouts",
            "retry_policy",
            "derivation",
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
    if protocol["protocol_version"] != "1.0.0":
        raise PilotProtocolError("unsupported pilot protocol version")
    if protocol["status"] != "FROZEN_AWAITING_INDEPENDENT_REVIEW":
        raise PilotProtocolError("protocol is not frozen for pre-run review")
    if protocol["implementation_version"] != PILOT_IMPLEMENTATION_VERSION:
        raise PilotProtocolError("protocol implementation version mismatch")
    if protocol["corpus"]["selection_rule"] != (
        '"SLM" in applicable_capability_types'
    ):
        raise PilotProtocolError("case selection rule changed")
    if protocol["corpus"]["ordering"] != "case_id ascending, then revision ascending":
        raise PilotProtocolError("case ordering rule changed")
    if protocol["architecture"]["kind"] != "TEMPORARY_LOOPBACK_LLAMA_SERVER":
        raise PilotProtocolError("unsupported invocation architecture")
    if protocol["architecture"]["host"] != "127.0.0.1":
        raise PilotProtocolError("pilot server must bind only to IPv4 loopback")
    if protocol["architecture"]["concurrency"] != 1:
        raise PilotProtocolError("pilot concurrency must be one")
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


def load_frozen_protocol(repository_root: Path) -> FrozenPilotProtocol:
    protocol_path = repository_root / PROTOCOL_RELATIVE_PATH
    digest_path = repository_root / PROTOCOL_DIGEST_RELATIVE_PATH
    raw = protocol_path.read_bytes()
    actual_digest = hashlib.sha256(raw).hexdigest()
    declared_digest = digest_path.read_text(encoding="ascii").strip().split()[0]
    if actual_digest != declared_digest:
        raise PilotProtocolError(
            f"pilot protocol digest mismatch: {actual_digest} != {declared_digest}"
        )
    protocol = json.loads(raw.decode("utf-8"))
    validate_protocol_structure(protocol)
    return FrozenPilotProtocol(protocol, actual_digest)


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


def case_ref(case: dict[str, Any]) -> str:
    return f"{case['case_id']}@{case['revision']}"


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


def run_local_integrity_preflight(
    repository_root: Path,
    protocol: FrozenPilotProtocol,
    *,
    version_runner: Callable[[list[str]], subprocess.CompletedProcess[bytes]] = _default_version_runner,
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
    version_bytes = version_result.stdout + version_result.stderr
    version_output = version_bytes.decode("utf-8", errors="strict").strip()
    if version_result.returncode != 0:
        raise PilotIntegrityError(
            f"runtime version command failed: {version_result.returncode}"
        )
    for required_fragment in runtime["entrypoint"]["required_version_fragments"]:
        if required_fragment not in version_output:
            raise PilotIntegrityError(
                f"runtime version output lacks {required_fragment!r}"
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
    )


class LoopbackHttpTransport:
    """Production HTTP transport restricted to the frozen loopback endpoint."""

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
                exit_code = 0 if response.status == 200 else response.status
            return TransportResult(
                raw_response_bytes=raw_response,
                raw_stdout_bytes=b"",
                raw_stderr_bytes=b"",
                exit_code=exit_code,
                started_at=started_at,
                ended_at=utc_now(),
            )
        except urllib.error.HTTPError as error:
            return TransportResult(
                raw_response_bytes=error.read(),
                raw_stdout_bytes=b"",
                raw_stderr_bytes=str(error).encode("utf-8"),
                exit_code=error.code,
                started_at=started_at,
                ended_at=utc_now(),
            )
        except urllib.error.URLError as error:
            timed_out = isinstance(error.reason, TimeoutError)
            return TransportResult(
                raw_response_bytes=b"",
                raw_stdout_bytes=b"",
                raw_stderr_bytes=repr(error).encode("utf-8"),
                exit_code=-1,
                started_at=started_at,
                ended_at=utc_now(),
                timed_out=timed_out,
            )
        except TimeoutError:
            return TransportResult(
                raw_response_bytes=b"",
                raw_stdout_bytes=b"",
                raw_stderr_bytes=b"",
                exit_code=-1,
                started_at=started_at,
                ended_at=utc_now(),
                timed_out=True,
            )


def extract_candidate_text(raw_response_bytes: bytes) -> str:
    """Extract only the API content field; never trim or normalize candidate text."""

    try:
        payload = json.loads(raw_response_bytes.decode("utf-8", errors="strict"))
        choices = payload["choices"]
        if len(choices) != 1:
            raise PilotInvocationError("response must contain exactly one choice")
        message = choices[0]["message"]
        content = message["content"]
        if not isinstance(content, str):
            raise PilotInvocationError("assistant content is not a string")
        reasoning = message.get("reasoning_content")
        if reasoning not in (None, ""):
            raise PilotInvocationError("non-thinking response carried reasoning content")
        return content
    except (KeyError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PilotInvocationError("invalid llama-server response envelope") from error


class RealModelPilotAdapter:
    """Generative adapter whose trusted policy candidate text cannot override."""

    adapter_id = "ADAPTER-QWEN3-4B-LLAMA-SERVER-V1"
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
        self.attempt = attempt
        self.last_outcome: PilotAdapterOutcome | None = None

    def invoke(self, request: CandidateRequest) -> AdapterResponse:
        evidence_id = f"{request.case_ref.replace('@', '-R')}-A{self.attempt}-{self.condition_id}"
        base = Path("raw-evidence") / self.condition_id / f"attempt-{self.attempt}"
        prompt_ref = (base / "prompts" / f"{evidence_id}.json").as_posix()
        request_ref = (base / "requests" / f"{evidence_id}.json").as_posix()
        response_ref = (base / "responses" / f"{evidence_id}.bin").as_posix()
        stdout_ref = (base / "transport-stdout" / f"{evidence_id}.bin").as_posix()
        stderr_ref = (base / "transport-stderr" / f"{evidence_id}.bin").as_posix()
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

        # Persist every raw byte surface before decoding or extraction.
        _write_exact_bytes(self.evidence_directory / response_ref, result.raw_response_bytes)
        _write_exact_bytes(self.evidence_directory / stdout_ref, result.raw_stdout_bytes)
        _write_exact_bytes(self.evidence_directory / stderr_ref, result.raw_stderr_bytes)
        write_json(
            self.evidence_directory / metadata_ref,
            {
                "condition_id": self.condition_id,
                "attempt": self.attempt,
                "case_ref": request.case_ref,
                "exit_code": result.exit_code,
                "started_at": result.started_at,
                "ended_at": result.ended_at,
                "timed_out": result.timed_out,
                "protocol_sha256": self.protocol.sha256,
            },
        )
        evidence = PilotInvocationEvidence(
            prompt_ref, request_ref, response_ref, stdout_ref, stderr_ref, metadata_ref
        )
        if result.timed_out:
            raise PilotTimeoutError("per-case model request timed out")
        if result.exit_code != 0:
            raise PilotInvocationError(
                f"model transport failed with exit code {result.exit_code}"
            )
        candidate_text = extract_candidate_text(result.raw_response_bytes)
        response = AdapterResponse(state="OUTPUT", raw_output=candidate_text)
        self.last_outcome = PilotAdapterOutcome(response=response, evidence=evidence)
        return response


def _write_exact_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


class PilotDeterministicAssessor:
    """Frozen deterministic assessment for every accepted SLM case."""

    def assess(self, case: dict[str, Any], observation: RawObservation) -> Assessment:
        if observation.state != "OUTPUT" or observation.raw_output is None:
            return Assessment(False, "frozen deterministic pilot assessment")
        expectations = case["expectations"]
        if len(expectations) != 1:
            raise ValueError("pilot requires exactly one declared expectation")
        expectation = expectations[0]
        expected_state = expectation["expected_state"]
        assessor_kind = deterministic_assessor_kind(case)
        raw_output = observation.raw_output
        if expected_state in INFORMATION_STATE_TOKENS:
            return Assessment(
                raw_output == expected_state,
                f"{assessor_kind}: exact information-state token comparison: {expected_state}",
                raw_output,
            )
        if expected_state != "PRESENT":
            raise ValueError(f"unsupported expected state: {expected_state}")

        expected_value = expectation["expected_value"]
        if isinstance(expected_value, str):
            return Assessment(
                raw_output == expected_value,
                f"{assessor_kind}: exact string comparison with declared expected_value",
                raw_output,
            )
        try:
            parsed = json.loads(raw_output)
        except json.JSONDecodeError:
            return Assessment(False, f"{assessor_kind}: JSON parse plus deep equality", None)
        if case["case_id"] == "CEC-FOUNDATION-013":
            output_schema = case["input"]["payload"]["output_schema"]
            Draft202012Validator.check_schema(output_schema)
            if list(Draft202012Validator(output_schema).iter_errors(parsed)):
                return Assessment(
                    False,
                    f"{assessor_kind}: inline JSON Schema plus deep equality",
                    parsed,
                )
        return Assessment(
            parsed == expected_value,
            f"{assessor_kind}: JSON parse plus exact deep equality with declared expected_value",
            parsed,
        )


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
    assessment: Assessment,
    evidence: PilotInvocationEvidence,
) -> dict[str, Any]:
    """Represent serialization, generation, extraction, and assessment explicitly."""

    base = f"{case['case_id']}:A{observation.attempt}"
    source = f"{base}:VALIDATED_CASE"
    serialization = f"{base}:SERIALIZATION"
    invocation = f"{base}:GENERATION"
    extraction = f"{base}:EXTRACTION"
    assessment_step = f"{base}:ASSESSMENT"
    chain = {
        "schema_version": "1.0.0",
        "derivation_chain_id": f"DERIV-REAL-{case['case_id']}-A{observation.attempt}",
        "steps": [
            {
                "step_id": source,
                "sequence": 0,
                "operation_kind": "SOURCE",
                "method": "load and Draft 2020-12 validate the accepted corpus case",
                "input_refs": [f"case:{case_ref(case)}"],
                "output_ref": f"validated-case:{case_ref(case)}",
                "output_epistemic_status": "SOURCE_DERIVED",
                "upstream_step_refs": [],
                "preserved_upstream_statuses": [],
            },
            {
                "step_id": serialization,
                "sequence": 1,
                "operation_kind": "DETERMINISTIC",
                "method": "project candidate fields and serialize canonical UTF-8 JSON",
                "input_refs": [f"validated-case:{case_ref(case)}"],
                "output_ref": evidence.prompt_ref,
                "output_epistemic_status": "SOURCE_DERIVED",
                "upstream_step_refs": [source],
                "preserved_upstream_statuses": [{
                    "step_ref": source,
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }],
            },
            {
                "step_id": invocation,
                "sequence": 2,
                "operation_kind": "GENERATIVE",
                "method": "invoke accepted Qwen capability through frozen llama-server protocol",
                "input_refs": [evidence.request_ref],
                "output_ref": evidence.response_ref,
                "output_epistemic_status": "PREDICTED",
                "upstream_step_refs": [serialization],
                "preserved_upstream_statuses": [{
                    "step_ref": serialization,
                    "epistemic_status": "SOURCE_DERIVED",
                    "preservation": "PRESERVED",
                }],
            },
            {
                "step_id": extraction,
                "sequence": 3,
                "operation_kind": "DETERMINISTIC",
                "method": "strict UTF-8/JSON envelope parsing and exact assistant content extraction",
                "input_refs": [evidence.response_ref],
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
                "output_ref": f"assessment:{observation.case_ref}",
                "output_epistemic_status": "PREDICTED",
                "upstream_step_refs": [extraction],
                "preserved_upstream_statuses": [{
                    "step_ref": extraction,
                    "epistemic_status": "PREDICTED",
                    "preservation": "PRESERVED",
                }],
            },
        ],
    }
    assert_real_model_derivation(chain)
    return chain


def assert_real_model_derivation(chain: dict[str, Any]) -> None:
    """Enforce the trusted five-stage real-pilot classification."""

    expected = [
        ("SOURCE", "SOURCE_DERIVED"),
        ("DETERMINISTIC", "SOURCE_DERIVED"),
        ("GENERATIVE", "PREDICTED"),
        ("DETERMINISTIC", "PREDICTED"),
        ("DETERMINISTIC", "PREDICTED"),
    ]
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
    promoted: list[Path] = []
    for ref in refs:
        source = (source_root / ref).resolve()
        destination = (destination_root / ref).resolve()
        try:
            source.relative_to(source_root)
            destination.relative_to(destination_root)
        except ValueError as error:
            raise PilotProtocolError(f"artifact reference escapes its root: {ref}") from error
        if not source.is_file():
            raise PilotProtocolError(f"cited generated evidence is absent: {ref}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        if source.read_bytes() != destination.read_bytes():
            raise PilotProtocolError(f"promotion changed artifact bytes: {ref}")
        promoted.append(destination)
    return promoted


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
