"""Small schema-governed evaluation harness with a narrow adapter boundary."""

from __future__ import annotations

import copy
import hashlib
import json
import platform
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from jsonschema import Draft202012Validator


HARNESS_VERSION = "0.3.0"
SCHEMA_FILES = {
    "capability_case": "capability-evaluation-case.v1.schema.json",
    "capability_manifest": "capability-manifest.v1.schema.json",
    "derivation_chain": "derivation-chain.v1.schema.json",
    "experiment_record": "experiment-record.v1.schema.json",
}
CANDIDATE_REQUEST_FIELDS = {
    "case_ref",
    "input",
    "context",
}


class AdapterExecutionError(RuntimeError):
    """The capability adapter could not produce an observation."""


class ArtifactIntegrityError(ValueError):
    """A declared local artifact does not match its manifest."""


class DerivationSemanticError(AssertionError):
    """A derivation chain violates cross-step epistemic inheritance."""


@dataclass(frozen=True)
class AdapterDerivationPolicy:
    """Trusted harness classification for the two currently supported adapters."""

    operation_kind: str
    output_status_rule: str

    def __post_init__(self) -> None:
        allowed = {
            ("DETERMINISTIC", "INHERIT_SOURCE"),
            ("GENERATIVE", "PREDICTED"),
        }
        if (self.operation_kind, self.output_status_rule) not in allowed:
            raise ValueError(
                "adapter derivation policy must be deterministic/inherited "
                "or generative/predicted"
            )

    @classmethod
    def deterministic(cls) -> AdapterDerivationPolicy:
        return cls("DETERMINISTIC", "INHERIT_SOURCE")

    @classmethod
    def generative(cls) -> AdapterDerivationPolicy:
        return cls("GENERATIVE", "PREDICTED")

    def successful_output_status(self, source_status: str) -> str:
        if self.output_status_rule == "INHERIT_SOURCE":
            return source_status
        return "PREDICTED"


@dataclass(frozen=True)
class CandidateRequest:
    """The complete and deliberately narrow candidate-visible request."""

    case_ref: str
    input: dict[str, Any]
    context: list[dict[str, Any]]

    def as_mapping(self) -> dict[str, Any]:
        return copy.deepcopy(asdict(self))


@dataclass(frozen=True)
class AdapterResponse:
    """An ungraded capability response."""

    state: str
    raw_output: str
    abstention_reason: str | None = None

    def __post_init__(self) -> None:
        if self.state not in {"OUTPUT", "ABSTAINED"}:
            raise ValueError(f"unsupported adapter response state: {self.state}")
        if self.state == "ABSTAINED" and not self.abstention_reason:
            raise ValueError("an abstention requires a reason")
        if self.state == "OUTPUT" and self.abstention_reason is not None:
            raise ValueError("a normal output cannot carry an abstention reason")


@dataclass(frozen=True)
class RawObservation:
    """Exact adapter output or explicit execution outcome before assessment."""

    observation_id: str
    case_ref: str
    attempt: int
    state: str
    raw_output: str | None
    artifact_ref: str
    abstention_reason: str | None = None
    failure_classification: str | None = None
    failure_description: str | None = None

    def as_mapping(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Assessment:
    """A downstream deterministic comparison, separate from raw output.

    `expectation_matched` scores the case's primary expectation only.
    `subclaims` carries every further declared expectation in an explicit
    unassessed state rather than dropping it, and `trap_results` carries the
    deterministic fabrication-trap outcome. Both default to empty so an
    assessor that declares neither produces exactly the historical record.
    """

    expectation_matched: bool | None
    method: str
    parsed_output: Any = None
    subclaims: tuple[dict[str, Any], ...] = ()
    trap_results: tuple[dict[str, Any], ...] = ()


@dataclass(frozen=True)
class CaseExecution:
    observation: RawObservation
    assessment: Assessment
    derivation_chain: dict[str, Any]
    duration_ns: int


class CapabilityAdapter(Protocol):
    adapter_id: str
    derivation_policy: AdapterDerivationPolicy

    def invoke(self, request: CandidateRequest) -> AdapterResponse:
        """Produce an ungraded response from candidate-visible material."""


class DeterministicAssessor(Protocol):
    def assess(
        self, case: dict[str, Any], observation: RawObservation
    ) -> Assessment:
        """Compare an observation with evaluator-only expectations."""


class SchemaCatalog:
    """Load and apply the repository's governed Draft 2020-12 schemas."""

    def __init__(self, repository_root: Path) -> None:
        self.repository_root = repository_root.resolve()
        schema_root = self.repository_root / "schemas"
        self.schemas = {
            name: load_json(schema_root / filename)
            for name, filename in SCHEMA_FILES.items()
        }
        for schema in self.schemas.values():
            Draft202012Validator.check_schema(schema)
        self.validators = {
            name: Draft202012Validator(
                schema,
                format_checker=Draft202012Validator.FORMAT_CHECKER,
            )
            for name, schema in self.schemas.items()
        }

    def validate(self, schema_name: str, instance: Any) -> None:
        self.validators[schema_name].validate(instance)


class DeepJsonExpectationAssessor:
    """Exact JSON comparison for a single PRESENT expectation."""

    def assess(
        self, case: dict[str, Any], observation: RawObservation
    ) -> Assessment:
        if observation.state != "OUTPUT" or observation.raw_output is None:
            return Assessment(
                expectation_matched=False,
                method="deep JSON equality against the declared expected_value",
            )
        expectations = case["expectations"]
        if len(expectations) != 1 or expectations[0]["expected_state"] != "PRESENT":
            raise ValueError("deep JSON assessor requires one PRESENT expectation")
        parsed = json.loads(observation.raw_output)
        return Assessment(
            expectation_matched=parsed == expectations[0]["expected_value"],
            method="deep JSON equality against the declared expected_value",
            parsed_output=parsed,
        )


class AbstentionExpectationAssessor:
    """Exact state comparison for a single ABSTENTION expectation."""

    def assess(
        self, case: dict[str, Any], observation: RawObservation
    ) -> Assessment:
        expectations = case["expectations"]
        if len(expectations) != 1 or expectations[0]["expected_state"] != "ABSTENTION":
            raise ValueError("abstention assessor requires one ABSTENTION expectation")
        return Assessment(
            expectation_matched=observation.state == "ABSTAINED",
            method="exact comparison with the declared ABSTENTION state",
        )


def utc_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def sha256_file(path: Path) -> str:
    with path.open("rb") as artifact:
        return hashlib.file_digest(artifact, "sha256").hexdigest()


def validate_local_manifest(
    manifest: dict[str, Any], repository_root: Path, catalog: SchemaCatalog
) -> None:
    """Validate a manifest and verify every acquired local artifact hash."""

    catalog.validate("capability_manifest", manifest)
    for artifact in manifest["artifacts"]:
        acquisition = artifact["acquisition"]
        source = artifact["source"]
        if acquisition["status"] != "ACQUIRED" or source["kind"] != "LOCAL_ORIGIN":
            continue
        artifact_path = (repository_root / source["locator"]).resolve()
        try:
            artifact_path.relative_to(repository_root.resolve())
        except ValueError as error:
            raise ArtifactIntegrityError(
                f"local artifact escapes repository: {source['locator']}"
            ) from error
        if not artifact_path.is_file():
            raise ArtifactIntegrityError(f"local artifact is absent: {artifact_path}")
        declared_hash = artifact["hash"]
        if declared_hash["algorithm"].lower() != "sha256":
            raise ArtifactIntegrityError("synthetic local artifacts require sha256")
        actual_digest = sha256_file(artifact_path)
        if actual_digest != declared_hash["digest"]:
            raise ArtifactIntegrityError(
                f"hash mismatch for {artifact['artifact_id']}: {actual_digest}"
            )


def build_candidate_request(case: dict[str, Any]) -> CandidateRequest:
    """Project a full evaluator case onto the candidate-visible boundary."""

    return CandidateRequest(
        case_ref=f"{case['case_id']}@{case['revision']}",
        input=copy.deepcopy(case["input"]),
        context=copy.deepcopy(case["context"]),
    )


def _source_epistemic_status(case: dict[str, Any]) -> str:
    payload = case["input"].get("payload")
    if isinstance(payload, dict):
        source = payload.get("source")
        if isinstance(source, dict) and source.get("epistemic_status"):
            return str(source["epistemic_status"])
    return "SOURCE_DERIVED"


def build_derivation_chain(
    case: dict[str, Any],
    adapter: CapabilityAdapter,
    observation: RawObservation,
    assessment: Assessment,
) -> dict[str, Any]:
    case_id = case["case_id"]
    attempt_suffix = f"A{observation.attempt}"
    identity_scope = getattr(adapter, "identity_scope", None)
    scoped_case = f"{identity_scope}:{case_id}" if identity_scope else case_id
    source_step_id = f"{scoped_case}:{attempt_suffix}:SOURCE"
    adapter_step_id = f"{scoped_case}:{attempt_suffix}:ADAPTER"
    assessment_step_id = f"{scoped_case}:{attempt_suffix}:ASSESSMENT"
    source_status = _source_epistemic_status(case)
    if observation.state == "ABSTAINED":
        adapter_status = "WITHHELD"
    elif observation.state == "FAILED":
        adapter_status = "UNKNOWN"
    else:
        adapter_status = adapter.derivation_policy.successful_output_status(
            source_status
        )

    return {
        "schema_version": "1.0.0",
        "derivation_chain_id": f"DERIV-{scoped_case}-{attempt_suffix}",
        "steps": [
            {
                "step_id": source_step_id,
                "sequence": 0,
                "operation_kind": "SOURCE",
                "method": "load candidate-visible input and context from validated case",
                "input_refs": [f"case:{case_id}@{case['revision']}"],
                "output_ref": f"candidate-request:{observation.case_ref}",
                "output_epistemic_status": source_status,
                "upstream_step_refs": [],
                "preserved_upstream_statuses": [],
            },
            {
                "step_id": adapter_step_id,
                "sequence": 1,
                "operation_kind": adapter.derivation_policy.operation_kind,
                "method": f"invoke external capability adapter {adapter.adapter_id}",
                "input_refs": [f"candidate-request:{observation.case_ref}"],
                "output_ref": observation.artifact_ref,
                "output_epistemic_status": adapter_status,
                "upstream_step_refs": [source_step_id],
                "preserved_upstream_statuses": [
                    {
                        "step_ref": source_step_id,
                        "epistemic_status": source_status,
                        "preservation": "PRESERVED",
                    }
                ],
            },
            {
                "step_id": assessment_step_id,
                "sequence": 2,
                "operation_kind": "DETERMINISTIC",
                "method": assessment.method,
                "input_refs": [observation.artifact_ref],
                "output_ref": f"assessment:{observation.case_ref}",
                "output_epistemic_status": adapter_status,
                "upstream_step_refs": [adapter_step_id],
                "preserved_upstream_statuses": [
                    {
                        "step_ref": adapter_step_id,
                        "epistemic_status": adapter_status,
                        "preservation": "PRESERVED",
                    }
                ],
            },
        ],
    }


def assert_derivation_status_inheritance(chain: dict[str, Any]) -> None:
    """Enforce cross-step preservation and deterministic non-upgrade semantics."""

    steps = {step["step_id"]: step for step in chain["steps"]}
    evidence_bearing_statuses = {
        "OBSERVED",
        "SOURCE_DERIVED",
        "PREDICTED",
        "INTERPRETIVE",
    }
    for step in chain["steps"]:
        if step["operation_kind"] == "SOURCE":
            continue
        if (
            step["operation_kind"] == "GENERATIVE"
            and step["output_epistemic_status"] not in {"PREDICTED", "UNKNOWN", "WITHHELD"}
        ):
            raise DerivationSemanticError(
                f"{step['step_id']} generative output cannot claim stronger standing"
            )
        preserved = {
            item["step_ref"]: item["epistemic_status"]
            for item in step["preserved_upstream_statuses"]
        }
        if set(step["upstream_step_refs"]) != set(preserved):
            raise DerivationSemanticError(
                f"{step['step_id']} does not preserve every upstream reference"
            )
        for upstream_ref, status in preserved.items():
            if upstream_ref not in steps:
                raise DerivationSemanticError(f"unknown upstream step: {upstream_ref}")
            upstream_status = steps[upstream_ref]["output_epistemic_status"]
            if status != upstream_status:
                raise DerivationSemanticError(
                    f"{step['step_id']} changed {upstream_ref} from "
                    f"{upstream_status} to {status}"
                )
        if step["operation_kind"] == "DETERMINISTIC":
            upstream_statuses = set(preserved.values())
            output_status = step["output_epistemic_status"]
            if (
                output_status in evidence_bearing_statuses
                and output_status not in upstream_statuses
            ):
                raise DerivationSemanticError(
                    f"{step['step_id']} deterministically invented "
                    f"epistemic status {output_status} from "
                    f"{sorted(upstream_statuses)}"
                )


def execute_case(
    *,
    case: dict[str, Any],
    adapter: CapabilityAdapter,
    assessor: DeterministicAssessor,
    attempt: int,
    output_directory: Path,
    catalog: SchemaCatalog,
) -> CaseExecution:
    """Execute one case while preserving raw output before assessment."""

    catalog.validate("capability_case", case)
    request = build_candidate_request(case)
    started_ns = time.perf_counter_ns()
    try:
        response = adapter.invoke(request)
        state = response.state
        raw_output = response.raw_output
        abstention_reason = response.abstention_reason
        failure_classification = None
        failure_description = None
    except Exception as error:  # execution failure is an observation, not success
        state = "FAILED"
        raw_output = None
        abstention_reason = None
        failure_classification = type(error).__name__
        failure_description = str(error) or repr(error)
    duration_ns = time.perf_counter_ns() - started_ns

    observation_identity = getattr(adapter, "observation_identity", None)
    if observation_identity is None:
        identity_scope = getattr(adapter, "identity_scope", None)
        scoped_case = (
            f"{identity_scope}-{case['case_id']}" if identity_scope else case["case_id"]
        )
        observation_id = f"OBS-{scoped_case}-A{attempt}"
    else:
        observation_id = observation_identity(request.case_ref, attempt)
    artifact_ref = f"raw-observations/{observation_id}.json"
    observation = RawObservation(
        observation_id=observation_id,
        case_ref=request.case_ref,
        attempt=attempt,
        state=state,
        raw_output=raw_output,
        artifact_ref=artifact_ref,
        abstention_reason=abstention_reason,
        failure_classification=failure_classification,
        failure_description=failure_description,
    )

    # Persist exact raw output before parsing or assessment.
    write_json(output_directory / artifact_ref, observation.as_mapping())

    if state == "FAILED":
        assessment = Assessment(
            expectation_matched=None,
            method="record adapter execution failure without grading",
        )
    else:
        assessment = assessor.assess(case, observation)

    adapter_chain_builder = getattr(adapter, "build_derivation_chain", None)
    if adapter_chain_builder is None:
        chain = build_derivation_chain(case, adapter, observation, assessment)
    else:
        chain = adapter_chain_builder(case, observation, assessment)
    catalog.validate("derivation_chain", chain)
    assert_derivation_status_inheritance(chain)
    return CaseExecution(observation, assessment, chain, duration_ns)


def observation_signature(observation: RawObservation) -> tuple[Any, ...]:
    """Repeatability identity excluding timings and artifact filenames."""

    return (
        observation.case_ref,
        observation.state,
        observation.raw_output,
        observation.abstention_reason,
        observation.failure_classification,
        observation.failure_description,
    )


def reported_hardware() -> dict[str, Any]:
    uname = platform.uname()
    cpu = uname.processor or f"platform.machine={uname.machine}"
    unavailable_reason = (
        "The standard-library synthetic proof does not query this resource."
    )
    return {
        "cpu": cpu,
        "gpu": {"state": "NOT_DETERMINABLE_FROM_RECORD", "reason": unavailable_reason},
        "vram_gb": {
            "state": "NOT_DETERMINABLE_FROM_RECORD",
            "reason": unavailable_reason,
        },
        "ram_gb": {
            "state": "NOT_DETERMINABLE_FROM_RECORD",
            "reason": unavailable_reason,
        },
    }
