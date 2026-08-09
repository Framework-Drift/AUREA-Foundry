"""Production executor for the independently reviewed weak-anchor protocol.

The default boundaries are the future real execution path. Tests inject process,
transport, readiness, preflight, timing, memory, shutdown, and promotion surfaces
to rehearse these exact orchestration bytes without loading a model.
"""

from __future__ import annotations

import hashlib
import json
import socket
import time
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from .harness import (
    Assessment,
    CandidateRequest,
    CaseExecution,
    RawObservation,
    SchemaCatalog,
    build_candidate_request,
    load_json,
    write_json,
)
from .pilot_executor import (
    ConditionRunResult,
    PilotCaseHistory,
    PilotExecutionEngine,
    PilotRunAborted,
    PilotRunFailed,
    PilotRunResult,
    PathBudgetReport,
    ProcessMemoryRecorder,
    ProcedureFailure,
    _ProcedureAbort,
    build_condition_experiment_record,
    semantic_execution_state,
)
from .real_model_pilot import (
    PilotAdapterOutcome,
    PilotDeterministicAssessor,
    PilotExtractionError,
    PilotHttpError,
    ExecutionSourceIdentity,
    FrozenCorpusApproval,
    FrozenPilotProtocol,
    PilotIntegrityError,
    PilotInvocationEvidence,
    PilotProtocolError,
    PilotTimeoutError,
    PilotTransportError,
    PilotTruncationError,
    PreflightApproval,
    RealModelPilotAdapter,
    build_http_request_body,
    build_real_model_derivation_chain,
    build_server_command,
    canonical_json_bytes,
    extract_candidate_completion,
    pilot_execution_id,
    promote_evidence,
    serialize_candidate_prompt,
    verify_execution_source_identity,
)
from .weak_anchor import (
    WEAK_ANCHOR_CONDITION_ID,
    load_weak_anchor_execution_items,
    load_weak_anchor_protocol,
    sha256_bytes,
)


WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
    "weak-anchor-production-protocol.v1.2.json"
)
WEAK_ANCHOR_PRODUCTION_DIGEST_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
    "weak-anchor-production-protocol.v1.2.sha256"
)
WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID = "PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1.2"
WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION = "1.2.0"
WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION = "1.2.0"
WEAK_ANCHOR_EXPERIMENT_ID = "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001"
WEAK_ANCHOR_INITIAL_REVISION = 1
WEAK_ANCHOR_PATH_SCOPE = "WA"


def _internal_reference(execution_ref: str) -> str:
    digest = hashlib.sha256(execution_ref.encode("utf-8")).hexdigest()[:16].upper()
    return f"WX{digest}@1"


class WeakAnchorPilotAdapter(RealModelPilotAdapter):
    """The weak-anchor-owned identity over the reviewed real adapter behavior."""

    adapter_id = "ADAPTER-QWEN3-0.6B-WEAK-ANCHOR-LLAMA-SERVER-V1"

    def observation_identity(self, case_reference: str, attempt: int) -> str:
        return pilot_execution_id(
            "observation", WEAK_ANCHOR_PATH_SCOPE,
            _internal_reference(case_reference), attempt
        )

    def invoke(self, request: CandidateRequest):
        internal = _internal_reference(request.case_ref)
        evidence_id = pilot_execution_id(
            "evidence", WEAK_ANCHOR_PATH_SCOPE, internal, self.attempt
        )
        base = Path("raw-evidence") / WEAK_ANCHOR_PATH_SCOPE / f"attempt-{self.attempt}"
        prompt_ref = (base / "candidate-messages" / f"{evidence_id}.json").as_posix()
        request_ref = (base / "request-bodies" / f"{evidence_id}.json").as_posix()
        response_ref = (base / "response-bodies" / f"{evidence_id}.bin").as_posix()
        metadata_ref = (base / "metadata" / f"{evidence_id}.json").as_posix()
        prompt = serialize_candidate_prompt(request, self.protocol)
        request_bytes = build_http_request_body(request, self.protocol, self.condition_id)
        for reference, value in ((prompt_ref, prompt), (request_ref, request_bytes)):
            path = self.evidence_directory / reference
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value)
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
        response_path = self.evidence_directory / response_ref
        response_path.parent.mkdir(parents=True, exist_ok=True)
        response_path.write_bytes(result.raw_response_body_bytes)
        write_json(
            self.evidence_directory / metadata_ref,
            {
                "condition_id": self.condition_id,
                "attempt": self.attempt,
                "case_ref": request.case_ref,
                "internal_identity_ref": internal,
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
            error = PilotTimeoutError("per-case model request timed out", evidence=evidence)
            self.last_failure = error
            raise error
        if result.http_status is None:
            error = PilotTransportError(
                "model transport failed before an HTTP response", evidence=evidence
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
        from .harness import AdapterResponse

        response = AdapterResponse(state="OUTPUT", raw_output=completion.text)
        self.last_outcome = PilotAdapterOutcome(
            response=response,
            evidence=evidence,
            finish_reason=completion.finish_reason,
        )
        return response

    def build_derivation_chain(
        self, case: dict[str, Any], observation: RawObservation, assessment: Assessment
    ) -> dict[str, Any]:
        internal = _internal_reference(observation.case_ref)
        internal_case = deepcopy(case)
        internal_case["case_id"], revision = internal.rsplit("@", 1)
        internal_case["revision"] = int(revision)
        internal_observation = replace(observation, case_ref=internal)
        if observation.state == "OUTPUT" and self.last_outcome is not None:
            outcome = "SUCCESS"
            evidence = self.last_outcome.evidence
            used_assessment: Assessment | None = assessment
        elif self.last_failure is not None and self.last_failure.evidence is not None:
            evidence = self.last_failure.evidence
            used_assessment = None
            if isinstance(self.last_failure, PilotTruncationError):
                outcome = "TRUNCATED"
            elif isinstance(self.last_failure, PilotExtractionError):
                outcome = "EXTRACTION_FAILURE"
            elif isinstance(self.last_failure, PilotTimeoutError):
                outcome = "TRANSPORT_TIMEOUT"
            else:
                outcome = "TRANSPORT_FAILURE"
        else:
            raise PilotProtocolError("weak-anchor observation lacks durable evidence")
        chain = build_real_model_derivation_chain(
            internal_case,
            internal_observation,
            used_assessment,
            evidence,
            condition_id=WEAK_ANCHOR_PATH_SCOPE,
            outcome_kind=outcome,
        )
        chain["steps"][0]["notes"] = (
            f"execution_ref={observation.case_ref}; base_case="
            f"{case['case_id']}@{case['revision']}"
        )
        return chain


def validate_weak_anchor_production_protocol(data: dict[str, Any]) -> None:
    """Refuse any drift from the accepted treatment or production topology."""

    if data["protocol_id"] != WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID:
        raise PilotProtocolError("weak-anchor production protocol ID changed")
    if data["protocol_version"] != WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION:
        raise PilotProtocolError("weak-anchor production protocol version changed")
    if data["implementation_version"] != WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION:
        raise PilotProtocolError("weak-anchor production implementation changed")
    if data["status"] != "FROZEN_AWAITING_INDEPENDENT_REVIEW":
        raise PilotProtocolError("weak-anchor production protocol is not review-frozen")
    if data["required_harness_version"] != "0.3.0":
        raise PilotProtocolError("weak-anchor harness contract changed")
    if data["adapter_id"] != WeakAnchorPilotAdapter.adapter_id:
        raise PilotProtocolError("weak-anchor adapter identity changed")
    if data["production_entrypoint"] != "src/run_weak_anchor_pilot.py":
        raise PilotProtocolError("weak-anchor production entrypoint changed")
    architecture = data["architecture"]
    if architecture["production_entrypoint"] != "src/run_weak_anchor_pilot.py":
        raise PilotProtocolError("architecture production entrypoint changed")
    if architecture["executor"] != {
        "module": "src/aurea_foundry/weak_anchor_executor.py",
        "class": "WeakAnchorProductionEngine",
    }:
        raise PilotProtocolError("architecture production executor binding changed")
    if "DEFERRED" in json.dumps(architecture) or "FUTURE" in json.dumps(architecture):
        raise PilotProtocolError("architecture retained a deferred production binding")
    if data["capability"]["capability_id"] != "CAP-QWEN3-0.6B-GGUF-Q8-0-001":
        raise PilotProtocolError("weak-anchor capability changed")
    model = data["capability"]["model"]
    if model["byte_size"] != 639_446_688 or model["sha256"] != (
        "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031"
    ):
        raise PilotProtocolError("weak-anchor model identity changed")
    if len(data["conditions"]) != 1:
        raise PilotProtocolError("weak-anchor requires one condition")
    condition = data["conditions"][0]
    if condition["condition_id"] != WEAK_ANCHOR_CONDITION_ID:
        raise PilotProtocolError("weak-anchor condition changed")
    if condition["attempts"] != 2 or condition["seed"] != 424242:
        raise PilotProtocolError("weak-anchor attempts or seed changed")
    if condition["sampling"] != {
        "temperature": 0.7,
        "top_p": 0.8,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 1.5,
    }:
        raise PilotProtocolError("weak-anchor sampling changed")
    if data["runtime"]["context_size"] != 4096:
        raise PilotProtocolError("weak-anchor context changed")
    if data["runtime"]["output_token_limit"] != 256:
        raise PilotProtocolError("weak-anchor output cap changed")
    if data["architecture"]["host"] != "127.0.0.1":
        raise PilotProtocolError("weak-anchor host changed")
    if data["architecture"]["port"] != 18081:
        raise PilotProtocolError("weak-anchor port changed")
    if len(data["corpus"]["seed_case_refs"]) != 18:
        raise PilotProtocolError("weak-anchor seed topology changed")
    if len(data["corpus"]["case_refs"]) != 27:
        raise PilotProtocolError("weak-anchor execution topology changed")
    plans = data["experiment_records"]
    if plans != [
        {
            "experiment_id": WEAK_ANCHOR_EXPERIMENT_ID,
            "condition_id": WEAK_ANCHOR_CONDITION_ID,
            "initial_revision": WEAK_ANCHOR_INITIAL_REVISION,
            "case_count_per_attempt": 27,
            "expected_case_result_count": 54,
            "related_experiment_ref": None,
        }
    ]:
        raise PilotProtocolError("weak-anchor experiment topology changed")
    if data["retry_policy"]["automatic_retries_per_item"] != 0:
        raise PilotProtocolError("weak-anchor retry policy changed")
    if data["candidate_interface"]["normalization"] != "NONE_VERBATIM_EXTRACTION":
        raise PilotProtocolError("weak-anchor normalization is prohibited")
    if any(data["standing"].values()):
        raise PilotProtocolError("weak-anchor protocol cannot grant standing")
    if data["review_authorization"]["default"] != "PROHIBITED":
        raise PilotProtocolError("external protocol approval acquired a default")


def load_weak_anchor_production_protocol(root: Path) -> FrozenPilotProtocol:
    raw = (root.resolve() / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    declared = (
        (root.resolve() / WEAK_ANCHOR_PRODUCTION_DIGEST_PATH)
        .read_text(encoding="ascii")
        .split()[0]
    )
    if digest != declared:
        raise PilotProtocolError("weak-anchor production protocol digest mismatch")
    data = json.loads(raw.decode("utf-8"))
    validate_weak_anchor_production_protocol(data)
    return FrozenPilotProtocol(data, digest)


def verify_weak_anchor_production_corpus(
    root: Path,
    protocol: FrozenPilotProtocol,
    catalog: SchemaCatalog,
) -> tuple[list[dict[str, Any]], FrozenCorpusApproval]:
    """Rebuild every seed/variant and preserve its execution identity."""

    historical = load_weak_anchor_protocol(root)
    items = load_weak_anchor_execution_items(root, historical, catalog=catalog)
    references = tuple(item.execution_ref for item in items)
    if list(references) != protocol.data["corpus"]["case_refs"]:
        raise PilotIntegrityError("weak-anchor execution case order changed")
    artifacts = tuple(
        {
            "case_ref": item.execution_ref,
            "path": (
                item.derivation_provenance[0].get("path")
                or f"DERIVED:{item.execution_ref}"
            ),
            "sha256": item.generated_case_sha256,
        }
        for item in items
    )
    aggregate = sha256_bytes(
        canonical_json_bytes(
            [
                {"case_ref": item["case_ref"], "path": item["path"], "sha256": item["sha256"]}
                for item in artifacts
            ]
        )
    )
    if aggregate != protocol.data["corpus"]["execution_aggregate_sha256"]:
        raise PilotIntegrityError("weak-anchor execution corpus aggregate changed")
    return [item.case for item in items], FrozenCorpusApproval(
        references, artifacts, aggregate
    )


def weak_anchor_port_guard(host: str, port: int) -> None:
    if host != "127.0.0.1" or port != 18081:
        raise PilotIntegrityError("only weak-anchor loopback port 18081 is permitted")
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        probe.bind((host, port))
    except OSError as error:
        raise PilotIntegrityError("weak-anchor fixed port 18081 is occupied") from error
    finally:
        probe.close()


def enforce_weak_anchor_production_path_budget(
    *, protocol: FrozenPilotProtocol, generated_runs_root: Path,
    durable_records_root: Path, run_id: str, experiment_revision: int
) -> PathBudgetReport:
    """Enumerate actual generated and durable weak-anchor production paths."""

    plan = protocol.data["experiment_records"][0]
    generated = generated_runs_root.resolve() / run_id / plan["experiment_id"]
    durable = (
        durable_records_root.resolve()
        / plan["experiment_id"]
        / f"revision-{experiment_revision}"
    )
    relatives: list[tuple[str, Path]] = [
        ("preflight", Path("preflight/preflight.json")),
        ("preflight", Path("preflight/execution-source-identity.json")),
        ("preflight", Path("preflight/frozen-corpus.json")),
        ("experiment_record", Path("experiment-record.v1.json")),
    ]
    condition = plan["condition_id"]
    path_scope = WEAK_ANCHOR_PATH_SCOPE
    for attempt in (1, 2):
        server = Path("server") / path_scope / f"attempt-{attempt}"
        for surface, name in (
            ("server_command", "command.json"),
            ("server_stdout", "stdout.bin"),
            ("server_stderr", "stderr.bin"),
            ("server_lifecycle", "lifecycle.json"),
            ("server_ready", "ready.json"),
            ("server_health", "health-response-body.bin"),
            ("process_memory", "process-memory.json"),
        ):
            relatives.append((surface, server / name))
        relatives.append(("abort", Path("run-aborts") / condition / f"attempt-{attempt}.json"))
        for execution_ref in protocol.data["corpus"]["case_refs"]:
            internal = _internal_reference(execution_ref)
            evidence = pilot_execution_id("evidence", path_scope, internal, attempt)
            observation = pilot_execution_id("observation", path_scope, internal, attempt)
            derivation = pilot_execution_id("derivation", path_scope, internal, attempt)
            raw = Path("raw-evidence") / path_scope / f"attempt-{attempt}"
            relatives.extend(
                (
                    ("candidate_message", raw / "candidate-messages" / f"{evidence}.json"),
                    ("request_body", raw / "request-bodies" / f"{evidence}.json"),
                    ("response_body", raw / "response-bodies" / f"{evidence}.bin"),
                    ("transport_metadata", raw / "metadata" / f"{evidence}.json"),
                    ("raw_observation", Path("raw-observations") / f"{observation}.json"),
                    ("derivation", Path("derivations") / f"{derivation}.json"),
                    ("assessment", Path("assessments") / f"{observation}.json"),
                    ("measurement", Path("measurements") / f"{observation}.json"),
                )
            )
    paths = [
        (destination, surface, (base / relative).resolve())
        for destination, base in (("generated", generated), ("durable", durable))
        for surface, relative in relatives
    ]
    if len({str(path) for _, _, path in paths}) != len(paths):
        raise PilotIntegrityError("weak-anchor production paths collide")
    required = set(protocol.data["path_budget"]["required_surfaces"])
    if {surface for _, surface, _ in paths} != required:
        raise PilotIntegrityError("weak-anchor path surfaces changed")
    maximum = protocol.data["path_budget"]["maximum_absolute_path_characters"]
    component_maximum = protocol.data["path_budget"]["maximum_component_characters"]
    violating_component = next(
        (item for item in paths if any(len(part) > component_maximum for part in item[2].parts)),
        None,
    )
    if violating_component:
        raise PilotIntegrityError("weak-anchor path component exceeds budget")
    longest = max(paths, key=lambda item: len(str(item[2])))
    if len(str(longest[2])) > maximum:
        raise PilotIntegrityError(
            "weak-anchor production path exceeds budget: "
            f"{len(str(longest[2]))} > {maximum}; {longest[2]}"
        )
    generated_paths = [item for item in paths if item[0] == "generated"]
    safe_run_id = min(
        maximum - (len(str(path)) - len(run_id)) for _, _, path in generated_paths
    )
    return PathBudgetReport(
        maximum, component_maximum, len(paths), str(longest[2]),
        len(str(longest[2])), longest[1], longest[0], safe_run_id
    )


def execute_weak_anchor_case(
    *,
    case: dict[str, Any],
    execution_ref: str,
    adapter: WeakAnchorPilotAdapter,
    assessor: PilotDeterministicAssessor,
    attempt: int,
    output_directory: Path,
    catalog: SchemaCatalog,
) -> CaseExecution:
    """Execute a transformed case while retaining its reviewed execution_ref."""

    catalog.validate("capability_case", case)
    base_request = build_candidate_request(case)
    request = CandidateRequest(execution_ref, base_request.input, base_request.context)
    started = time.perf_counter_ns()
    try:
        response = adapter.invoke(request)
        state = response.state
        raw_output = response.raw_output
        abstention_reason = response.abstention_reason
        failure_classification = None
        failure_description = None
    except Exception as error:
        state = "FAILED"
        raw_output = None
        abstention_reason = None
        failure_classification = type(error).__name__
        failure_description = str(error) or repr(error)
    duration = time.perf_counter_ns() - started
    observation_id = adapter.observation_identity(execution_ref, attempt)
    artifact_ref = f"raw-observations/{observation_id}.json"
    observation = RawObservation(
        observation_id,
        execution_ref,
        attempt,
        state,
        raw_output,
        artifact_ref,
        abstention_reason,
        failure_classification,
        failure_description,
    )
    write_json(output_directory / artifact_ref, observation.as_mapping())
    assessment = (
        Assessment(None, "record adapter execution failure without grading")
        if state == "FAILED"
        else assessor.assess(case, observation)
    )
    chain = adapter.build_derivation_chain(case, observation, assessment)
    catalog.validate("derivation_chain", chain)
    from .harness import assert_derivation_status_inheritance

    assert_derivation_status_inheritance(chain)
    return CaseExecution(observation, assessment, chain, duration)


class WeakAnchorProductionEngine(PilotExecutionEngine):
    """The deliberate one-condition weak-anchor production execution path."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs.setdefault("source_identity_verifier", verify_execution_source_identity)
        kwargs.setdefault("corpus_verifier", verify_weak_anchor_production_corpus)
        kwargs.setdefault("port_guard", weak_anchor_port_guard)
        super().__init__(**kwargs)

    def run(self) -> PilotRunResult:
        protocol = load_weak_anchor_production_protocol(self.repository_root)
        if protocol.sha256 != self.approved_protocol_sha256:
            raise PilotIntegrityError(
                "loaded protocol SHA-256 does not match the independently approved "
                "protocol SHA-256"
            )
        if self.experiment_revision < WEAK_ANCHOR_INITIAL_REVISION:
            raise PilotIntegrityError("weak-anchor revision predates initial revision")
        self.path_budget_report = enforce_weak_anchor_production_path_budget(
            protocol=protocol,
            generated_runs_root=self.generated_runs_root,
            durable_records_root=self.durable_records_root,
            run_id=self.run_id,
            experiment_revision=self.experiment_revision,
        )
        self._assert_roots_available(protocol, create_generated=False)
        catalog = SchemaCatalog(self.repository_root)
        cases, corpus = self.corpus_verifier(self.repository_root, protocol, catalog)
        source = self.source_identity_verifier(self.repository_root, protocol)
        preflight = self.preflight_runner(self.repository_root, protocol)
        if not preflight.passed or preflight.protocol_sha256 != protocol.sha256:
            raise PilotIntegrityError("preflight did not approve weak-anchor protocol")
        command = build_server_command(self.repository_root, protocol)
        self._assert_roots_available(protocol, create_generated=True)
        condition = self._run_weak_condition(
            protocol, catalog, cases, preflight, source, corpus, command
        )
        result = PilotRunResult(protocol.sha256, preflight, (condition,))
        if condition.experiment["status"] == "FAILED":
            raise PilotRunFailed("durable weak-anchor FAILED record created", result)
        return result

    def _run_weak_condition(
        self,
        protocol: FrozenPilotProtocol,
        catalog: SchemaCatalog,
        cases: list[dict[str, Any]],
        preflight: PreflightApproval,
        source: ExecutionSourceIdentity,
        corpus: FrozenCorpusApproval,
        command: list[str],
    ) -> ConditionRunResult:
        plan = protocol.data["experiment_records"][0]
        condition_id = plan["condition_id"]
        generated_root = self.generated_run_root / plan["experiment_id"]
        generated_root.mkdir(exist_ok=False)
        durable_root = self._durable_root(plan)
        write_json(generated_root / "preflight/preflight.json", asdict(preflight))
        write_json(
            generated_root / "preflight/execution-source-identity.json", asdict(source)
        )
        write_json(generated_root / "preflight/frozen-corpus.json", asdict(corpus))
        started_at = self.timestamp()
        procedure_started = time.perf_counter_ns()
        startup_durations: list[int] = []
        histories: list[PilotCaseHistory] = []
        failure: ProcedureFailure | None = None
        for attempt in (1, 2):
            session = None
            memory = None
            current_ref = None
            try:
                try:
                    self.port_guard("127.0.0.1", 18081)
                except Exception as error:
                    raise _ProcedureAbort(
                        self._failure("FAILED_STARTUP", "fixed-port guard", error, attempt)
                    ) from error
                startup = time.perf_counter_ns()
                try:
                    session = self.server_factory(
                        command, generated_root, WEAK_ANCHOR_PATH_SCOPE, attempt
                    )
                except Exception as error:
                    raise _ProcedureAbort(
                        self._failure("FAILED_STARTUP", "temporary server start", error, attempt)
                    ) from error
                try:
                    self.readiness_guard(session, generated_root, protocol)
                except Exception as error:
                    raise _ProcedureAbort(
                        self._failure(
                            "FAILED_READINESS",
                            "readiness/ownership verification",
                            error,
                            attempt,
                        )
                    ) from error
                startup_duration = time.perf_counter_ns() - startup
                startup_durations.append(startup_duration)
                ready_ref = Path(session.evidence_refs[0]).parent / "ready.json"
                write_json(
                    generated_root / ready_ref,
                    {
                        "condition_id": condition_id,
                        "attempt": attempt,
                        "pid": session.pid,
                        "ownership_verified": True,
                    },
                )
                memory = ProcessMemoryRecorder(
                    self.memory_probe,
                    session.pid,
                    protocol.data["resource_measurement"]["sampling_interval_ms"],
                    background=self.background_memory_sampling,
                )
                memory.start()
                transport = self.transport_factory(condition_id, attempt)
                for case, execution_ref in zip(
                    cases, protocol.data["corpus"]["case_refs"], strict=True
                ):
                    current_ref = execution_ref
                    if session.poll() is not None:
                        raise _ProcedureAbort(
                            self._failure(
                                "FAILED_SERVER_TERMINATION",
                                "server liveness guard",
                                PilotRunAborted("temporary server exited"),
                                attempt,
                                execution_ref,
                            )
                        )
                    adapter = WeakAnchorPilotAdapter(
                        protocol=protocol,
                        preflight=preflight,
                        transport=transport,
                        evidence_directory=generated_root,
                        condition_id=condition_id,
                        attempt=attempt,
                    )
                    execution = execute_weak_anchor_case(
                        case=case,
                        execution_ref=execution_ref,
                        adapter=adapter,
                        assessor=PilotDeterministicAssessor(),
                        attempt=attempt,
                        output_directory=generated_root,
                        catalog=catalog,
                    )
                    derivation_ref = (
                        Path("derivations")
                        / f"{execution.derivation_chain['derivation_chain_id']}.json"
                    ).as_posix()
                    assessment_ref = (
                        Path("assessments")
                        / f"{execution.observation.observation_id}.json"
                    ).as_posix()
                    write_json(generated_root / derivation_ref, execution.derivation_chain)
                    write_json(
                        generated_root / assessment_ref,
                        {
                            "observation_id": execution.observation.observation_id,
                            "expectation_matched": execution.assessment.expectation_matched,
                            "method": execution.assessment.method,
                            "parsed_output": execution.assessment.parsed_output,
                        },
                    )
                    evidence = (
                        adapter.last_outcome.evidence
                        if adapter.last_outcome is not None
                        else adapter.last_failure.evidence
                    )
                    metadata = load_json(generated_root / evidence.transport_metadata_ref)
                    sample = memory.sample_now()
                    measurement_ref = (
                        Path("measurements")
                        / f"{execution.observation.observation_id}.json"
                    )
                    write_json(
                        generated_root / measurement_ref,
                        {
                            "observation_id": execution.observation.observation_id,
                            "duration_ns": execution.duration_ns,
                            "process_memory": asdict(sample),
                            "peak_process_attributable_vram": {
                                "state": "NOT_DETERMINABLE_FROM_RECORD"
                            },
                        },
                    )
                    histories.append(
                        PilotCaseHistory(
                            condition_id,
                            attempt,
                            semantic_execution_state(execution),
                            execution,
                            derivation_ref,
                            assessment_ref,
                            tuple(asdict(evidence).values()),
                            sample,
                            metadata["http_status"],
                            metadata["timed_out"],
                        )
                    )
            except _ProcedureAbort as error:
                failure = error.failure
            except Exception as error:
                failure = self._failure(
                    "FAILED_EXECUTOR", "case execution/recording", error, attempt, current_ref
                )
            finally:
                if memory is not None:
                    try:
                        memory.stop()
                        memory_ref = Path(session.evidence_refs[0]).parent / "process-memory.json"
                        write_json(generated_root / memory_ref, memory.as_record())
                    except Exception as error:
                        if failure is None:
                            failure = self._failure(
                                "FAILED_EXECUTOR",
                                "process-memory finalization",
                                error,
                                attempt,
                                current_ref,
                            )
                if session is not None:
                    try:
                        session.stop(protocol.data["timeouts"]["server_shutdown_seconds"])
                    except Exception as error:
                        if failure is None:
                            failure = self._failure(
                                "FAILED_SHUTDOWN",
                                "temporary server shutdown",
                                error,
                                attempt,
                                current_ref,
                            )
            if failure is not None:
                abort = self._write_attempt_abort(
                    generated_root, condition_id, failure, len(histories)
                )
                refs = [abort]
                if session is not None:
                    refs.extend(
                        ref for ref in session.evidence_refs if (generated_root / ref).is_file()
                    )
                failure = replace(failure, evidence_refs=tuple(dict.fromkeys(refs)))
                break
        status = "FAILED" if failure else "COMPLETED"
        try:
            if status == "COMPLETED":
                self.finalization_guard(condition_id)
            experiment = self._build_weak_record(
                protocol,
                plan,
                histories,
                started_at,
                self.timestamp(),
                command,
                startup_durations,
                time.perf_counter_ns() - procedure_started,
                source,
                corpus,
                status,
                failure,
            )
            catalog.validate("experiment_record", experiment)
            write_json(generated_root / "experiment-record.v1.json", experiment)
        except Exception as error:
            failure = self._failure(
                "FAILED_FINALIZATION", "experiment record finalization", error, 2
            )
            abort = self._write_attempt_abort(
                generated_root, condition_id, failure, len(histories)
            )
            failure = replace(failure, evidence_refs=(abort,))
            status = "FAILED"
            experiment = self._build_weak_record(
                protocol,
                plan,
                histories,
                started_at,
                self.timestamp(),
                command,
                startup_durations,
                time.perf_counter_ns() - procedure_started,
                source,
                corpus,
                status,
                failure,
            )
            catalog.validate("experiment_record", experiment)
            write_json(generated_root / "experiment-record.v1.json", experiment)
        refs = self._generated_refs(generated_root)
        try:
            self.promoter(generated_root, durable_root, refs)
        except Exception as error:
            if durable_root.exists():
                raise PilotRunAborted(f"create-only promotion failed: {error}") from error
            failure = self._failure("FAILED_PROMOTION", "durable promotion", error, 2)
            abort = self._write_attempt_abort(
                generated_root, condition_id, failure, len(histories)
            )
            failure = replace(failure, evidence_refs=(abort,))
            experiment = self._build_weak_record(
                protocol,
                plan,
                histories,
                started_at,
                self.timestamp(),
                command,
                startup_durations,
                time.perf_counter_ns() - procedure_started,
                source,
                corpus,
                "FAILED",
                failure,
            )
            write_json(generated_root / "experiment-record.v1.json", experiment)
            refs = self._generated_refs(generated_root)
            promote_evidence(generated_root, durable_root, refs)
        return self._validate_promoted(catalog, durable_root, tuple(histories), tuple(refs))

    def _build_weak_record(self, protocol, plan, histories, started, completed, command,
                           startup, duration, source, corpus, status, failure):
        compatibility_plan = {**plan, "related_experiment_ref": WEAK_ANCHOR_EXPERIMENT_ID}
        reference_map = {
            _internal_reference(reference): reference
            for reference in protocol.data["corpus"]["case_refs"]
        }
        compatibility_data = deepcopy(protocol.data)
        compatibility_data["corpus"]["case_refs"] = list(reference_map)
        compatibility_protocol = FrozenPilotProtocol(
            compatibility_data, protocol.sha256
        )
        compatibility_histories = []
        for history in histories:
            internal_observation = replace(
                history.execution.observation,
                case_ref=_internal_reference(history.execution.observation.case_ref),
            )
            internal_execution = replace(
                history.execution, observation=internal_observation
            )
            compatibility_histories.append(
                replace(history, execution=internal_execution)
            )
        record = build_condition_experiment_record(
            protocol=compatibility_protocol,
            record_plan=compatibility_plan,
            histories=compatibility_histories,
            started_at=started,
            completed_at=completed,
            server_command=command,
            attempt_startup_duration_ns=startup,
            total_procedure_duration_ns=duration,
            experiment_revision=self.experiment_revision,
            source_identity=source,
            corpus_approval=corpus,
            status=status,
            procedure_failure=failure,
        )
        record["evaluation_question"] = (
            "How does the accepted Qwen3-0.6B weak anchor behave on the frozen "
            "18-seed plus nine-variant surface?"
        )
        record["parameters"]["case_count_per_attempt"] = 27
        inherited_linked_limitation = (
            "The linked condition is reported separately and is not aggregated."
        )
        record["limitations"] = [
            limitation
            for limitation in record["limitations"]
            if limitation != inherited_linked_limitation
        ]
        record["limitations"].append(
            "This is a one-condition experiment; no linked experiment relationship exists."
        )
        record["case_refs"] = list(protocol.data["corpus"]["case_refs"])
        for result in record["results"]["case_results"]:
            result["case_ref"] = reference_map[result["case_ref"]]
        for measurement in record["results"]["measurements"]:
            if "case_ref" in measurement and measurement["case_ref"] in reference_map:
                measurement["case_ref"] = reference_map[measurement["case_ref"]]
        for recorded_failure in record["results"]["failures"]:
            if isinstance(recorded_failure.get("case_ref"), str):
                recorded_failure["case_ref"] = reference_map.get(
                    recorded_failure["case_ref"], recorded_failure["case_ref"]
                )
        if "repeatability" in record:
            record["repeatability"]["related_experiment_refs"] = []
            record["repeatability"]["reproduction_instructions"] = (
                ".\\.venv\\Scripts\\python.exe src\\run_weak_anchor_pilot.py "
                "--execute-frozen-pilot --run-id <deliberate-run-id> "
                "--experiment-revision <new-positive-revision> "
                "--approved-protocol-sha256 <independently-reviewed-sha256>"
            )
        return record
