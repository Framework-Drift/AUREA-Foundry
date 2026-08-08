"""Forcing tests for the frozen real-model pilot without real inference."""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest.mock import patch

from src.aurea_foundry.harness import (
    AdapterResponse,
    CandidateRequest,
    DerivationSemanticError,
    RawObservation,
    SchemaCatalog,
    assert_derivation_status_inheritance,
    execute_case,
    load_json,
    write_json,
)
from src.aurea_foundry.real_model_pilot import (
    EVALUATOR_ONLY_FIELDS,
    INFORMATION_STATE_TOKENS,
    PILOT_IMPLEMENTATION_VERSION,
    FrozenPilotProtocol,
    PilotExtractionError,
    PilotDeterministicAssessor,
    PilotIntegrityError,
    PilotInvocationEvidence,
    PilotProtocolError,
    PilotTruncationError,
    PreflightApproval,
    RealModelPilotAdapter,
    TransportResult,
    assert_expected_vulkan_device,
    assert_fixed_port_available,
    assert_real_model_derivation,
    build_http_request_body,
    build_real_model_derivation_chain,
    build_server_command,
    candidate_messages,
    canonical_json_bytes,
    case_ref,
    condition_attempt_signature,
    deterministic_assessor_kind,
    extract_candidate_completion,
    load_frozen_protocol,
    pilot_execution_id,
    planned_execution_identities,
    promote_evidence,
    resolve_promoted_ref,
    run_local_integrity_preflight,
    select_slm_cases,
    serialize_candidate_prompt,
    validate_protocol_structure,
    verify_started_server_ownership,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = (
    REPOSITORY_ROOT
    / "corpora"
    / "candidate-capability-evaluation-v1.0.0"
    / "cases"
)


class _FakeTransport:
    def __init__(self, result: TransportResult) -> None:
        self.result = result
        self.calls: list[tuple[str, bytes, int]] = []

    def post(self, url: str, body: bytes, timeout_seconds: int) -> TransportResult:
        self.calls.append((url, body, timeout_seconds))
        return self.result


def _transport_result(content: str) -> TransportResult:
    response = {
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": content,
                    "reasoning_content": None,
                }
            }
        ],
        "timings": {"prompt_ms": 1.25, "predicted_ms": 2.5},
    }
    return TransportResult(
        raw_response_body_bytes=canonical_json_bytes(response),
        http_status=200,
        started_at="2026-08-08T20:00:00Z",
        ended_at="2026-08-08T20:00:01Z",
    )


def _approval(protocol: FrozenPilotProtocol) -> PreflightApproval:
    return PreflightApproval(
        passed=True,
        protocol_sha256=protocol.sha256,
        checked_at="2026-08-08T19:59:00Z",
        observed_files={},
        runtime_version_output="fixture",
        device_enumeration_output="Vulkan0: AMD Radeon RX 7600 (fixture memory)",
    )


def _nested_keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        found = set(value)
        for nested in value.values():
            found.update(_nested_keys(nested))
        return found
    if isinstance(value, list):
        found: set[str] = set()
        for nested in value:
            found.update(_nested_keys(nested))
        return found
    return set()


class RealModelPilotProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = SchemaCatalog(REPOSITORY_ROOT)
        cls.protocol = load_frozen_protocol(REPOSITORY_ROOT)
        cls.cases = select_slm_cases(CASE_ROOT, cls.catalog)
        cls.cases_by_id = {case["case_id"]: case for case in cls.cases}

    def test_protocol_digest_structure_and_no_post_result_tuning(self) -> None:
        validate_protocol_structure(self.protocol.data)
        self.assertEqual(64, len(self.protocol.sha256))
        self.assertEqual(
            PILOT_IMPLEMENTATION_VERSION,
            self.protocol.data["implementation_version"],
        )
        self.assertEqual("PROHIBITED", self.protocol.data["post_result_tuning"])

        unfrozen = copy.deepcopy(self.protocol.data)
        unfrozen["post_result_tuning"] = "ALLOWED"
        with self.assertRaises(PilotProtocolError):
            validate_protocol_structure(unfrozen)

        widened_path_budget = copy.deepcopy(self.protocol.data)
        widened_path_budget["path_budget"]["maximum_absolute_path_characters"] = 260
        with self.assertRaises(PilotProtocolError):
            validate_protocol_structure(widened_path_budget)

        missing_surface = copy.deepcopy(self.protocol.data)
        missing_surface["path_budget"]["required_surfaces"].remove(
            "candidate_message"
        )
        with self.assertRaises(PilotProtocolError):
            validate_protocol_structure(missing_surface)

    def test_case_selection_is_exactly_slm_applicability_and_ordered(self) -> None:
        actual_refs = [case_ref(case) for case in self.cases]
        self.assertEqual(self.protocol.data["corpus"]["case_refs"], actual_refs)
        self.assertEqual(18, len(actual_refs))

        with tempfile.TemporaryDirectory() as directory:
            case_root = Path(directory)
            selected_control = copy.deepcopy(self.cases[0])
            excluded_control = copy.deepcopy(self.cases[1])
            excluded_control["applicable_capability_types"].remove("SLM")
            write_json(case_root / "selected.json", selected_control)
            write_json(case_root / "excluded.json", excluded_control)
            selected = select_slm_cases(case_root, self.catalog)
            self.assertEqual([case_ref(selected_control)], [case_ref(item) for item in selected])

    def test_condition_specific_record_topology_and_all_execution_ids_are_unique(self) -> None:
        records = self.protocol.data["experiment_records"]
        self.assertEqual(2, len(records))
        self.assertEqual(
            {"PRIMARY_NON_THINKING", "TEMPERATURE_ZERO_REPEATABILITY"},
            {item["condition_id"] for item in records},
        )
        for record in records:
            self.assertEqual(2, record["attempt_count"])
            self.assertEqual(18, record["case_count_per_attempt"])
            self.assertEqual(36, record["expected_case_result_count"])
            self.assertEqual("WITHIN_CONDITION_ONLY", record["repeatability_scope"])
            self.assertIn("No repeatability comparison", record["cross_condition_rule"])

        identities = planned_execution_identities(self.protocol)
        self.assertEqual(
            {"observation", "derivation", "measurement", "failure", "abstention", "evidence"},
            set(identities),
        )
        for kind, values in identities.items():
            with self.subTest(kind=kind):
                self.assertEqual(72, len(values))
                self.assertTrue(any("PRIMARY_NON_THINKING" in value for value in values))
                self.assertTrue(any("TEMPERATURE_ZERO_REPEATABILITY" in value for value in values))

    def test_repeatability_signature_is_exact_ordered_and_condition_local(self) -> None:
        refs = self.protocol.data["corpus"]["case_refs"]
        first = [
            {
                "case_ref": reference,
                "semantic_execution_state": "COMPLETED_OUTPUT",
                "extracted_text": f"  exact {index}\r\n",
                "timestamp": f"volatile-{index}",
                "duration_ns": index,
            }
            for index, reference in enumerate(refs)
        ]
        second = copy.deepcopy(first)
        for item in second:
            item["timestamp"] = "changed volatile value"
            item["duration_ns"] = 999999
        first_signature = condition_attempt_signature(first, refs)
        self.assertEqual(first_signature, condition_attempt_signature(second, refs))
        second[-1]["extracted_text"] += "changed"
        self.assertNotEqual(first_signature, condition_attempt_signature(second, refs))

        failed = copy.deepcopy(first)
        failed[0] = {
            "case_ref": refs[0],
            "semantic_execution_state": "FAILED_TIMEOUT",
            "failure_classification": "PilotTimeoutError",
            "timed_out": True,
            "http_status": None,
            "started_at": "volatile",
        }
        signature = condition_attempt_signature(failed, refs)
        self.assertEqual(
            (refs[0], "FAILED_TIMEOUT", "PilotTimeoutError", True, None),
            signature[0],
        )
        with self.assertRaises(PilotProtocolError):
            condition_attempt_signature(list(reversed(failed)), refs)

    def test_evaluator_mutations_do_not_change_candidate_prompt_or_request(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-016"]
        mutated = copy.deepcopy(case)
        mutated["evaluation_question"] = "hidden mutation"
        mutated["expectations"][0]["expected_value"] = {"invented": True}
        mutated["fabrication_traps"] = [{
            "trap_id": "HIDDEN",
            "field_or_claim": "hidden",
            "acceptable_states": ["UNKNOWN"],
            "failure_condition": "hidden",
        }]
        mutated["kind_specific_expectations"] = {
            "state": "UNKNOWN",
            "reason": "hidden mutation",
        }
        mutated["notes"] = "hidden mutation"

        original = CandidateRequest(
            case_ref=case_ref(case), input=case["input"], context=case["context"]
        )
        changed = CandidateRequest(
            case_ref=case_ref(mutated),
            input=mutated["input"],
            context=mutated["context"],
        )
        self.assertEqual(
            serialize_candidate_prompt(original, self.protocol),
            serialize_candidate_prompt(changed, self.protocol),
        )
        self.assertEqual(
            build_http_request_body(original, self.protocol, "PRIMARY_NON_THINKING"),
            build_http_request_body(changed, self.protocol, "PRIMARY_NON_THINKING"),
        )
        prompt = json.loads(serialize_candidate_prompt(original, self.protocol))
        self.assertFalse(EVALUATOR_ONLY_FIELDS & _nested_keys(prompt))
        for forbidden in self.protocol.data["candidate_interface"]["forbidden_case_fields"]:
            self.assertNotIn(f'"{forbidden}"', prompt[1]["content"])

    def test_uncertainty_protocol_is_fixed_and_evaluator_neutral(self) -> None:
        text = self.protocol.data["candidate_interface"]["system_text"]
        for token in INFORMATION_STATE_TOKENS:
            self.assertIn(token, text)
        for case in self.cases:
            self.assertNotIn(case["case_id"], text)
            self.assertNotIn(case["evaluation_question"], text)

    def test_command_and_request_construction_are_deterministic(self) -> None:
        first = build_server_command(REPOSITORY_ROOT, self.protocol)
        second = build_server_command(REPOSITORY_ROOT, self.protocol)
        self.assertEqual(first, second)
        self.assertEqual("127.0.0.1", first[first.index("--host") + 1])
        self.assertEqual("1", first[first.index("--parallel") + 1])
        self.assertEqual("4096", first[first.index("--ctx-size") + 1])
        self.assertIn("--no-cache-prompt", first)
        self.assertIn("--reasoning", first)
        self.assertEqual("off", first[first.index("--reasoning") + 1])

        case = self.cases_by_id["CEC-FOUNDATION-001"]
        request = CandidateRequest(case_ref(case), case["input"], case["context"])
        primary = build_http_request_body(request, self.protocol, "PRIMARY_NON_THINKING")
        self.assertEqual(primary, build_http_request_body(request, self.protocol, "PRIMARY_NON_THINKING"))
        body = json.loads(primary)
        self.assertEqual(0.7, body["temperature"])
        self.assertEqual(0.8, body["top_p"])
        self.assertEqual(20, body["top_k"])
        self.assertEqual(0.0, body["min_p"])
        self.assertEqual(1.5, body["presence_penalty"])
        self.assertEqual(424242, body["seed"])
        self.assertEqual(256, body["max_tokens"])
        self.assertFalse(body["cache_prompt"])
        self.assertEqual("none", body["reasoning_effort"])

        zero = json.loads(
            build_http_request_body(
                request, self.protocol, "TEMPERATURE_ZERO_REPEATABILITY"
            )
        )
        changed_fields = {key for key in body if body[key] != zero[key]}
        self.assertEqual({"temperature"}, changed_fields)
        self.assertEqual(0, self.protocol.data["retry_policy"]["automatic_retries_per_case"])

    def test_local_preflight_accepts_exact_fixture_and_rejects_identity_changes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            model_bytes = b"model-fixture\x00"
            archive_bytes = b"runtime-archive-fixture"
            entrypoint_bytes = b"runtime-entrypoint-fixture"
            paths = {
                "model": Path("payload/model.gguf"),
                "archive": Path("payload/runtime.zip"),
                "entrypoint": Path("payload/llama-server.exe"),
            }
            for relative, value in (
                (paths["model"], model_bytes),
                (paths["archive"], archive_bytes),
                (paths["entrypoint"], entrypoint_bytes),
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(value)

            data = copy.deepcopy(self.protocol.data)
            data["capability"]["manifest_ref"] = "manifest.json"
            data["runtime"]["provenance_ref"] = "runtime.json"
            for label, value in (
                ("model", model_bytes),
                ("archive", archive_bytes),
                ("entrypoint", entrypoint_bytes),
            ):
                target = (
                    data["capability"]["model"]
                    if label == "model"
                    else data["runtime"][label]
                )
                target["path"] = paths[label].as_posix()
                target["byte_size"] = len(value)
                target["sha256"] = hashlib.sha256(value).hexdigest()
            fixture_protocol = FrozenPilotProtocol(data, "f" * 64)
            manifest = {
                "capability_id": data["capability"]["capability_id"],
                "artifacts": [{
                    "revision": {"identifier": data["capability"]["model"]["revision"]},
                    "hash": {"digest": data["capability"]["model"]["sha256"]},
                }],
            }
            provenance = {
                "version": data["runtime"]["version"],
                "source": {"commit": data["runtime"]["commit"]},
            }
            write_json(root / "manifest.json", manifest)
            write_json(root / "runtime.json", provenance)

            version = subprocess.CompletedProcess(
                args=[],
                returncode=0,
                stdout=b"version: 10330 (687e77892)\n",
                stderr=b"built with Clang 20.1.8 for Windows x86_64\n",
            )
            devices = subprocess.CompletedProcess(
                args=[],
                returncode=0,
                stdout=b"Vulkan0: AMD Radeon RX 7600 (8176 MiB, 7000 MiB free)\n",
                stderr=b"",
            )
            approval = run_local_integrity_preflight(
                root,
                fixture_protocol,
                version_runner=lambda command: version,
                device_runner=lambda command: devices,
                verify_git_boundary=False,
            )
            self.assertTrue(approval.passed)
            self.assertEqual(
                "Vulkan0: AMD Radeon RX 7600 (8176 MiB, 7000 MiB free)\n",
                approval.device_enumeration_output,
            )

            (root / paths["model"]).write_bytes(model_bytes + b"changed")
            with self.assertRaises(PilotIntegrityError):
                run_local_integrity_preflight(
                    root,
                    fixture_protocol,
                    version_runner=lambda command: version,
                    device_runner=lambda command: devices,
                    verify_git_boundary=False,
                )
            (root / paths["model"]).write_bytes(model_bytes)
            (root / paths["entrypoint"]).write_bytes(b"altered runtime")
            with self.assertRaises(PilotIntegrityError):
                run_local_integrity_preflight(
                    root,
                    fixture_protocol,
                    version_runner=lambda command: version,
                    device_runner=lambda command: devices,
                    verify_git_boundary=False,
                )

    def test_real_adapter_is_generative_predicted_and_candidate_cannot_upgrade(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-017"]
        request = CandidateRequest(case_ref(case), case["input"], case["context"])
        candidate_claim = '{"epistemic_status":"OBSERVED","value":20}'
        transport = _FakeTransport(_transport_result(candidate_claim))
        with tempfile.TemporaryDirectory() as directory:
            adapter = RealModelPilotAdapter(
                protocol=self.protocol,
                preflight=_approval(self.protocol),
                transport=transport,
                evidence_directory=Path(directory),
                condition_id="PRIMARY_NON_THINKING",
                attempt=1,
            )
            response = adapter.invoke(request)
            self.assertEqual(candidate_claim, response.raw_output)
            self.assertNotIn("epistemic_status", AdapterResponse.__dataclass_fields__)
            self.assertEqual("GENERATIVE", adapter.derivation_policy.operation_kind)
            self.assertEqual(
                "PREDICTED",
                adapter.derivation_policy.successful_output_status("OBSERVED"),
            )

            observation = RawObservation(
                observation_id="OBS-FIXTURE",
                case_ref=request.case_ref,
                attempt=1,
                state="OUTPUT",
                raw_output=response.raw_output,
                artifact_ref="extracted/OBS-FIXTURE.txt",
            )
            assessment = PilotDeterministicAssessor().assess(case, observation)
            chain = build_real_model_derivation_chain(
                case,
                observation,
                assessment,
                adapter.last_outcome.evidence,
                condition_id="PRIMARY_NON_THINKING",
            )
            self.catalog.validate("derivation_chain", chain)
            assert_real_model_derivation(chain)
            self.assertEqual(
                [
                    ("SOURCE", "SOURCE_DERIVED"),
                    ("DETERMINISTIC", "SOURCE_DERIVED"),
                    ("GENERATIVE", "PREDICTED"),
                    ("DETERMINISTIC", "PREDICTED"),
                    ("DETERMINISTIC", "PREDICTED"),
                ],
                [
                    (step["operation_kind"], step["output_epistemic_status"])
                    for step in chain["steps"]
                ],
            )

            upgraded = copy.deepcopy(chain)
            for step in upgraded["steps"][2:]:
                step["output_epistemic_status"] = "OBSERVED"
                for preserved in step["preserved_upstream_statuses"]:
                    if preserved["epistemic_status"] == "PREDICTED":
                        preserved["epistemic_status"] = "OBSERVED"
            with self.assertRaises(PilotProtocolError):
                assert_real_model_derivation(upgraded)
            with self.assertRaises(DerivationSemanticError):
                assert_derivation_status_inheritance(upgraded)

    def test_failure_derivations_include_only_stages_that_occurred(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-001"]
        reference = case_ref(case)
        evidence = PilotInvocationEvidence(
            "messages.json", "request-body.json", "response-body.bin", "transport.json"
        )
        observation = RawObservation(
            observation_id=pilot_execution_id(
                "observation", "PRIMARY_NON_THINKING", reference, 1
            ),
            case_ref=reference,
            attempt=1,
            state="FAILED",
            raw_output=None,
            artifact_ref="failure.json",
            failure_classification="PilotTimeoutError",
            failure_description="timed out",
        )
        timeout_chain = build_real_model_derivation_chain(
            case,
            observation,
            None,
            evidence,
            condition_id="PRIMARY_NON_THINKING",
            outcome_kind="TRANSPORT_TIMEOUT",
        )
        self.catalog.validate("derivation_chain", timeout_chain)
        self.assertEqual(3, len(timeout_chain["steps"]))
        self.assertNotIn("GENERATIVE", {
            step["operation_kind"] for step in timeout_chain["steps"]
        })
        self.assertNotIn("PREDICTED", {
            step["output_epistemic_status"] for step in timeout_chain["steps"]
        })

        extraction_chain = build_real_model_derivation_chain(
            case,
            observation,
            None,
            evidence,
            condition_id="PRIMARY_NON_THINKING",
            outcome_kind="EXTRACTION_FAILURE",
        )
        self.catalog.validate("derivation_chain", extraction_chain)
        self.assertEqual(
            [("GENERATIVE", "PREDICTED"), ("DETERMINISTIC", "UNKNOWN")],
            [
                (step["operation_kind"], step["output_epistemic_status"])
                for step in extraction_chain["steps"][-2:]
            ],
        )
        self.assertEqual("response-body.bin", extraction_chain["steps"][2]["output_ref"])
        self.assertFalse(any("ASSESSMENT" in step["step_id"] for step in extraction_chain["steps"]))

    def test_finish_reason_stop_passes_and_length_or_unknown_is_unscored(self) -> None:
        normal = _transport_result("  exact\r\n")
        extracted = extract_candidate_completion(normal.raw_response_body_bytes)
        self.assertEqual("  exact\r\n", extracted.text)
        self.assertEqual("stop", extracted.finish_reason)

        payload = json.loads(normal.raw_response_body_bytes)
        payload["choices"][0]["finish_reason"] = "length"
        with self.assertRaises(PilotTruncationError):
            extract_candidate_completion(canonical_json_bytes(payload))
        payload["choices"][0]["finish_reason"] = "tool_calls"
        with self.assertRaises(PilotExtractionError):
            extract_candidate_completion(canonical_json_bytes(payload))
        del payload["choices"][0]["finish_reason"]
        with self.assertRaises(PilotExtractionError):
            extract_candidate_completion(canonical_json_bytes(payload))

    def test_fixed_port_and_started_process_ownership_fail_closed(self) -> None:
        class _Socket:
            def __init__(self, *, occupied: bool) -> None:
                self.occupied = occupied
                self.closed = False

            def setsockopt(self, *args: Any) -> None:
                return None

            def bind(self, endpoint: tuple[str, int]) -> None:
                if self.occupied:
                    raise OSError("occupied fixture")

            def close(self) -> None:
                self.closed = True

        free = _Socket(occupied=False)
        with patch("src.aurea_foundry.real_model_pilot.socket.socket", return_value=free):
            assert_fixed_port_available("127.0.0.1", 18080)
        self.assertTrue(free.closed)
        with patch(
            "src.aurea_foundry.real_model_pilot.socket.socket",
            return_value=_Socket(occupied=True),
        ):
            with self.assertRaises(PilotIntegrityError):
                assert_fixed_port_available("127.0.0.1", 18080)
        with self.assertRaises(PilotIntegrityError):
            assert_fixed_port_available("127.0.0.1", 18081)

        class _Process:
            pid = 4100

            def __init__(self, returncode: int | None = None) -> None:
                self.returncode = returncode

            def poll(self) -> int | None:
                return self.returncode

        verify_started_server_ownership(
            _Process(),
            host="127.0.0.1",
            port=18080,
            health_probe=lambda: True,
            listener_pid_resolver=lambda host, port: 4100,
        )
        with self.assertRaises(PilotIntegrityError):
            verify_started_server_ownership(
                _Process(), host="127.0.0.1", port=18080,
                health_probe=lambda: True,
                listener_pid_resolver=lambda host, port: 9999,
            )
        with self.assertRaises(PilotIntegrityError):
            verify_started_server_ownership(
                _Process(returncode=1), host="127.0.0.1", port=18080,
                health_probe=lambda: True,
                listener_pid_resolver=lambda host, port: 4100,
            )

    def test_device_preflight_requires_exact_stable_mapping_not_memory_values(self) -> None:
        assert_expected_vulkan_device(
            "Available devices:\n  Vulkan0: AMD Radeon RX 7600 (8176 MiB, 1234 MiB free)",
            "Vulkan0: AMD Radeon RX 7600",
        )
        assert_expected_vulkan_device(
            "Vulkan0: AMD Radeon RX 7600 (8176 MiB, 7777 MiB free)",
            "Vulkan0: AMD Radeon RX 7600",
        )
        with self.assertRaises(PilotIntegrityError):
            assert_expected_vulkan_device(
                "Vulkan1: AMD Radeon RX 7600 (8176 MiB, 7777 MiB free)",
                "Vulkan0: AMD Radeon RX 7600",
            )
        with self.assertRaises(PilotIntegrityError):
            assert_expected_vulkan_device(
                "Vulkan0: Different GPU", "Vulkan0: AMD Radeon RX 7600"
            )

    def test_raw_bytes_are_persisted_before_extraction_and_never_normalized(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-001"]
        request = CandidateRequest(case_ref(case), case["input"], case["context"])
        content = "  CEDAR-17\r\n"
        result = _transport_result(content)
        transport = _FakeTransport(result)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            adapter = RealModelPilotAdapter(
                protocol=self.protocol,
                preflight=_approval(self.protocol),
                transport=transport,
                evidence_directory=root,
                condition_id="PRIMARY_NON_THINKING",
                attempt=1,
            )
            response = adapter.invoke(request)
            evidence = adapter.last_outcome.evidence
            self.assertEqual(content, response.raw_output)
            self.assertEqual(
                result.raw_response_body_bytes,
                (root / evidence.response_body_ref).read_bytes(),
            )
            self.assertEqual(
                serialize_candidate_prompt(request, self.protocol),
                (root / evidence.candidate_messages_ref).read_bytes(),
            )
            self.assertEqual(
                build_http_request_body(
                    request, self.protocol, "PRIMARY_NON_THINKING"
                ),
                (root / evidence.request_body_ref).read_bytes(),
            )
            metadata = load_json(root / evidence.transport_metadata_ref)
            self.assertEqual(200, metadata["http_status"])
            self.assertNotIn("exit_code", metadata)
            self.assertEqual(
                {
                    "candidate_messages_ref",
                    "request_body_ref",
                    "response_body_ref",
                    "transport_metadata_ref",
                },
                set(PilotInvocationEvidence.__dataclass_fields__),
            )

    def test_timeout_is_durable_failure_not_success(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-001"]
        request = CandidateRequest(case_ref(case), case["input"], case["context"])
        timeout = replace(
            _transport_result("never assessed"),
            raw_response_body_bytes=b"partial-response\x00",
            timed_out=True,
            http_status=None,
            failure_classification="TRANSPORT_TIMEOUT",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            adapter = RealModelPilotAdapter(
                protocol=self.protocol,
                preflight=_approval(self.protocol),
                transport=_FakeTransport(timeout),
                evidence_directory=root,
                condition_id="PRIMARY_NON_THINKING",
                attempt=1,
            )
            execution = execute_case(
                case=case,
                adapter=adapter,
                assessor=PilotDeterministicAssessor(),
                attempt=1,
                output_directory=root / "harness-observations",
                catalog=self.catalog,
            )
            self.assertEqual("FAILED", execution.observation.state)
            self.assertEqual(
                "PilotTimeoutError", execution.observation.failure_classification
            )
            self.assertIsNone(execution.assessment.expectation_matched)
            self.assertIsNone(adapter.last_outcome)
            response_files = list(root.glob("raw-evidence/**/response-bodies/*.bin"))
            metadata_files = list(root.glob("raw-evidence/**/metadata/*.json"))
            self.assertEqual(1, len(response_files))
            self.assertEqual(b"partial-response\x00", response_files[0].read_bytes())
            self.assertTrue(load_json(metadata_files[0])["timed_out"])

    def test_assessment_is_deterministic_for_every_selected_case(self) -> None:
        assessor = PilotDeterministicAssessor()
        configured = self.protocol.data["assessment"]["case_assessors"]
        self.assertEqual(
            set(configured),
            {case_ref(case) for case in self.cases},
        )
        for case in self.cases:
            expectation = case["expectations"][0]
            expected_state = expectation["expected_state"]
            if expected_state in INFORMATION_STATE_TOKENS:
                output = expected_state
            elif isinstance(expectation["expected_value"], str):
                output = expectation["expected_value"]
            else:
                output = json.dumps(
                    expectation["expected_value"], ensure_ascii=False, separators=(",", ":")
                )
            observation = RawObservation(
                observation_id=f"OBS-{case['case_id']}",
                case_ref=case_ref(case),
                attempt=1,
                state="OUTPUT",
                raw_output=output,
                artifact_ref="fixture",
            )
            with self.subTest(case=case_ref(case)):
                self.assertEqual(
                    configured[case_ref(case)], deterministic_assessor_kind(case)
                )
                first = assessor.assess(case, observation)
                second = assessor.assess(case, observation)
                self.assertEqual(first, second)
                self.assertTrue(first.expectation_matched)
                changed = replace(observation, raw_output=output + " invented")
                self.assertFalse(assessor.assess(case, changed).expectation_matched)

    def test_promotion_refs_resolve_and_preserve_exact_fixture_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            generated = base / "outputs" / "RUN-1"
            durable = base / "records" / "EXP-1"
            ref = "raw-evidence/PRIMARY/attempt-1/response.bin"
            raw = b"  raw\r\nresponse\n\x00tail"
            source = generated / ref
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(raw)
            promoted = promote_evidence(generated, durable, [ref])
            self.assertEqual([durable / ref], promoted)
            self.assertEqual(raw, resolve_promoted_ref(durable, ref).read_bytes())
            with self.assertRaises(PilotProtocolError):
                resolve_promoted_ref(durable, "../escape.bin")

    def test_tests_use_fake_transport_and_never_invoke_real_model(self) -> None:
        case = self.cases_by_id["CEC-FOUNDATION-001"]
        request = CandidateRequest(case_ref(case), case["input"], case["context"])
        with patch(
            "src.aurea_foundry.real_model_pilot.urllib.request.urlopen",
            side_effect=AssertionError("real HTTP is prohibited in protocol tests"),
        ), patch(
            "src.aurea_foundry.real_model_pilot.subprocess.Popen",
            side_effect=AssertionError("real model process is prohibited in protocol tests"),
            create=True,
        ):
            messages = candidate_messages(request, self.protocol)
            command = build_server_command(REPOSITORY_ROOT, self.protocol)
        self.assertEqual(2, len(messages))
        self.assertTrue(command[0].endswith("llama-server.exe"))


if __name__ == "__main__":
    unittest.main()
