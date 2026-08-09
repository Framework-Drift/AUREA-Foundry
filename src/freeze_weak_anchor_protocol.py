"""Build the deterministic weak-anchor protocol artifact before inference.

This authoring utility performs no model or server action.  It exists so the
tracked protocol can be regenerated from exact repository inputs and reviewed
as bytes before any future execution approval is supplied.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from aurea_foundry.calibration import generate_metamorphic_variants  # noqa: E402
from aurea_foundry.real_model_pilot import canonical_json_bytes  # noqa: E402
from aurea_foundry.weak_anchor import (  # noqa: E402
    WEAK_ANCHOR_IMPLEMENTATION_VERSION,
    WEAK_ANCHOR_PROTOCOL_DIGEST_PATH,
    WEAK_ANCHOR_PROTOCOL_PATH,
    WEAK_ANCHOR_PROTOCOL_VERSION,
    validate_weak_anchor_protocol,
)


SOURCE_FILES = (
    "schemas/capability-evaluation-case.v1.schema.json",
    "schemas/derivation-chain.v1.schema.json",
    "src/aurea_foundry/__init__.py",
    "src/aurea_foundry/harness.py",
    "src/aurea_foundry/calibration.py",
    "src/aurea_foundry/real_model_pilot.py",
    "src/aurea_foundry/weak_anchor.py",
    "src/freeze_weak_anchor_protocol.py",
    "src/rehearse_weak_anchor.py",
    "experiments/qwen3-4b-pilot-v1/calibration/metamorphic-transformations.v2.json",
    "experiments/qwen3-4b-pilot-v1/calibration/calibration-source-manifest.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/capability-manifest.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/runtime-relationship.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/acquisition-provenance.v1.json",
    "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/runtime-provenance.v1.json",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _execution_source(root: Path) -> dict[str, Any]:
    files = {relative: sha256_bytes((root / relative).read_bytes()) for relative in SOURCE_FILES}
    ordered = [{"path": path, "sha256": digest} for path, digest in files.items()]
    return {
        "hash_algorithm": "SHA-256",
        "aggregate_sha256": sha256_bytes(canonical_json_bytes(ordered)),
        "files": files,
        "git_control_role": "INTEGRITY_CONTROL_NOT_EPISTEMIC_FACT",
    }


def build_protocol(root: Path) -> dict[str, Any]:
    root = root.resolve()
    prior = _load_json(
        root / "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.5.json"
    )
    capability_manifest = _load_json(
        root
        / "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/capability-manifest.v1.json"
    )
    acquisition = _load_json(
        root
        / "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/acquisition-provenance.v1.json"
    )
    model = acquisition["selected_artifact"]
    artifact = capability_manifest["artifacts"][0]

    runtime = copy.deepcopy(prior["runtime"])
    runtime["arguments"] = [
        "18081" if value == "18080" else value for value in runtime["arguments"]
    ]
    runtime["chat_template"] = "JINJA_TEMPLATE_EMBEDDED_IN_EXACT_MODEL_METADATA"
    runtime["thinking_mode"] = "NON_THINKING"
    runtime["thinking_controls"] = [
        "fixed /no_think in the system protocol",
        "fixed /no_think suffix in every user message",
        "server --reasoning off",
        "request reasoning_effort=none",
        "request reasoning_format=none",
    ]
    runtime["output_limit_rationale"] = (
        "The 18 seed cases and nine reviewed active derived variants require short scalars, "
        "state tokens, arrays, and small objects. The 256-token cap is retained as an explicit "
        "deployment-interface bound, not inherited as a model-quality assumption."
    )

    candidate_interface = copy.deepcopy(prior["candidate_interface"])
    candidate_interface["normalization"] = "NONE_VERBATIM_EXTRACTION"
    candidate_interface["measurement_scope_note"] = (
        "The weak-anchor pilot measures the exact frozen interface over governed seed cases "
        "and reviewed derived variants. Strict conformance and substantive interpretation "
        "remain separate; no wrapper stripping is authorized."
    )

    architecture = copy.deepcopy(prior["architecture"])
    architecture["port"] = 18081
    architecture["decision"] = (
        "One temporary loopback-only single-slot llama-server process per attempt is the "
        "reviewed reusable lifecycle. Port 18081 gives this separately identified profile a "
        "fixed fail-closed listener distinct from the historical 4B profile; there is no fallback."
    )
    architecture["production_entrypoint"] = (
        "DEFERRED_UNTIL_INDEPENDENT_PROTOCOL_REVIEW; future execution must supply the exact "
        "reviewed protocol SHA-256 and pass all pre-load integrity gates"
    )
    architecture["executor"] = "FUTURE_WEAK_ANCHOR_EXECUTION_USING_FROZEN_PROFILE"

    variants = generate_metamorphic_variants(root)
    active = sorted(
        (item for item in variants if item["candidate_visible_after_serialization"]),
        key=lambda item: item["variant_id"],
    )
    rejected = [item for item in variants if not item["candidate_visible_after_serialization"]]
    active_records = [
        {
            "variant_id": item["variant_id"],
            "base_case_ref": item["base_case_ref"],
            "generated_case_sha256": item["generated_case_sha256"],
            "declared_metamorphic_relation": item["declared_metamorphic_relation"],
            "candidate_visible_after_serialization": True,
        }
        for item in active
    ]

    corpus = copy.deepcopy(prior["corpus"])
    corpus["selection_rule"] = (
        "all 18 accepted SLM-applicable seed cases; no expected behavior or difficulty selection"
    )
    corpus["ordering"] = "seed case_id/revision ascending, then active variant_id ascending"

    condition = {
        "condition_id": "WEAK_ANCHOR_PRIMARY_NON_THINKING",
        "purpose": (
            "Single prospective intermediate discriminator profile. A second temperature-zero "
            "condition is deliberately not inherited from the 4B pilot; two attempts measure "
            "repeatability without adding an unrelated decoding profile."
        ),
        "attempts": 2,
        "seed": 424242,
        "thinking_mode": "NON_THINKING",
        "sampling": {
            "temperature": 0.7,
            "top_p": 0.8,
            "top_k": 20,
            "min_p": 0.0,
            "presence_penalty": 1.5,
        },
        "ordering": "18 seed cases then nine active variants, each in frozen order",
        "repeatability_scope": "WITHIN_EXECUTION_PROFILE_ONLY",
        "post_result_tuning": "PROHIBITED",
    }

    protocol = {
        "protocol_id": "PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1",
        "protocol_version": WEAK_ANCHOR_PROTOCOL_VERSION,
        "status": "FROZEN_AWAITING_INDEPENDENT_REVIEW",
        "implementation_version": WEAK_ANCHOR_IMPLEMENTATION_VERSION,
        "capability": {
            "capability_id": capability_manifest["capability_id"],
            "manifest_ref": (
                "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/"
                "capability-manifest.v1.json"
            ),
            "experimental_role": "WEAK_LOCAL_ANCHOR",
            "model": {
                "artifact_id": artifact["artifact_id"],
                "name": model["filename"],
                "publisher": model["publisher"],
                "revision": model["immutable_revision"],
                "format": model["format"],
                "quantization": model["quantization"],
                "byte_size": model["upstream_byte_size"],
                "sha256": model["upstream_lfs_sha256"],
                "path": capability_manifest["artifacts"][0]["acquisition"]["storage_location"],
            },
            "standing": "EXPERIMENTAL_ACQUISITION_HISTORY_ONLY",
        },
        "execution_profile_identity": {
            "execution_profile_id": "EXEC-QWEN3-0.6B-Q8-0-PRIMARY-NONTHINK-V1",
            "capability_identity_is_execution_profile": False,
            "identity_dimensions": [
                "model artifact Q8_0",
                "llama.cpp b10330 Windows Vulkan runtime",
                "embedded Jinja chat template",
                "fixed Foundry candidate interface",
                "non-thinking controls",
                "publisher-informed sampling",
                "seed 424242",
                "4096 context",
                "256 output-token cap",
                "single-slot sequential temporary-server lifecycle",
            ],
            "comparison_limit": (
                "Future differences from Qwen3-4B cannot be attributed solely to parameter "
                "count because artifact quantization differs (Q8_0 versus Q4_K_M)."
            ),
        },
        "corpus": corpus,
        "metamorphic_surface": {
            "specification_ref": (
                "experiments/qwen3-4b-pilot-v1/calibration/"
                "metamorphic-transformations.v2.json"
            ),
            "specification_sha256": sha256_bytes(
                (
                    root
                    / "experiments/qwen3-4b-pilot-v1/calibration/"
                    "metamorphic-transformations.v2.json"
                ).read_bytes()
            ),
            "active_variant_count": len(active),
            "rejected_not_candidate_visible_count": len(rejected),
            "active_variants": active_records,
            "ordered_active_variant_ids": [item["variant_id"] for item in active],
            "preflight_schema_validation": (
                'SchemaCatalog.validate("capability_case", transformed_case)'
            ),
            "validation_order": "AFTER_TRANSFORMATION_BEFORE_CANDIDATE_SERIALIZATION",
            "seed_cases_mutated": False,
        },
        "candidate_interface": candidate_interface,
        "architecture": architecture,
        "runtime": runtime,
        "conditions": [condition],
        "startup_guard": {
            **copy.deepcopy(prior["startup_guard"]),
            "ownership_rule": prior["startup_guard"]["ownership_rule"].replace(
                "127.0.0.1:18080", "127.0.0.1:18081"
            ),
            "device_preflight": copy.deepcopy(prior["startup_guard"]["device_preflight"]),
        },
        "assessment": copy.deepcopy(prior["assessment"]),
        "completion": copy.deepcopy(prior["completion"]),
        "timeouts": {
            "server_startup_seconds": 180,
            "per_item_seconds": 120,
            "server_shutdown_seconds": 15,
            "behavior": (
                "Timeout is a failed unscored observation with exact partial evidence; "
                "zero retries."
            ),
        },
        "retry_policy": {
            "automatic_retries_per_item": 0,
            "reason": "Retries can select a better stochastic result and obscure fixed history.",
        },
        "identity": {
            "scope": (
                "condition, base case or variant execution_ref, exact execution_ref digest, and "
                "attempt are present in every observation/derivation/assessment/"
                "evidence/execution ID"
            ),
            "variant_identity_required": True,
            "reordering_collision_behavior": "REFUSE",
        },
        "evidence": {
            "capture_before_parsing": True,
            "raw_candidate_output": "VERBATIM_NO_NORMALIZATION",
            "per_item": [
                "exact candidate-message bytes",
                "exact canonical HTTP request-body bytes",
                "exact HTTP response-body bytes",
                "transport metadata",
                "raw observation",
                "deterministic assessment",
                "variant-aware derivation chain",
            ],
            "resource_measurements": {
                "startup_and_load_duration": "MEASURE_WHEN_REAL_EXECUTION_IS_AUTHORIZED",
                "per_item_latency": "MEASURE_WHEN_REAL_EXECUTION_IS_AUTHORIZED",
                "process_memory": "WINDOWS_PROCESS_SPECIFIC_OR_EXPLICIT_MISSING_STATE",
                "process_attributable_vram": "NOT_DETERMINABLE_FROM_RECORD",
            },
        },
        "promotion": {
            "generated_root": "experiments/qwen3-0.6b-weak-anchor-v1/outputs/{run_id}",
            "durable_root": (
                "experiments/qwen3-0.6b-weak-anchor-v1/records/{experiment_id}/revision-{revision}"
            ),
            "reference_base": "POSIX paths relative to durable experiment record root",
            "normalization": "PROHIBITED",
            "existing_root_behavior": "REFUSE_WITHOUT_OVERWRITE",
            "rerun_rule": "new positive revision and new run ID after separate authorization",
        },
        "path_budget": {
            "platform": "SUPPORTED_FOUNDRY_WINDOWS_ENVIRONMENT",
            "maximum_absolute_path_characters": 259,
            "maximum_component_characters": 255,
            "guard_order": "BEFORE_EXPERIMENT_HISTORY_OR_MODEL_LOAD",
            "over_budget_behavior": "ABORT_WITHOUT_HISTORY_MODEL_LOAD_OR_SERVER",
        },
        "review_authorization": {
            "expected_identity_source": "INDEPENDENT_REVIEW_EXECUTION_INPUT",
            "cli_option": "--approved-protocol-sha256",
            "format": "64_LOWERCASE_HEX_SHA256",
            "default": "PROHIBITED",
            "comparison_order": "IMMEDIATELY_AFTER_PROTOCOL_LOAD",
            "mismatch_behavior": "ABORT_BEFORE_MODEL_OR_CANDIDATE_EXECUTION",
        },
        "execution_source": _execution_source(root),
        "rehearsal": {
            "mode": "NO_MODEL_DETERMINISTIC_ORACLE_CONTROL",
            "planned_item_count_per_attempt": 27,
            "planned_history_count": 54,
            "model_load_prohibited": True,
            "model_backed_server_prohibited": True,
            "candidate_api_request_prohibited": True,
            "failure_states_injected": [
                "FAILED_TIMEOUT",
                "FAILED_TRANSPORT",
                "FAILED_HTTP",
                "FAILED_EXTRACTION",
                "FAILED_TRUNCATION",
                "FAILED_RESOURCE_MEASUREMENT",
            ],
        },
        "standing": {
            "admitted_to_aurea": False,
            "score_exportable_to_arbitration": False,
            "trust_weight_exportable": False,
            "corroboration_weight_exportable": False,
            "real_model_execution_authorized": False,
        },
        "primary_sources": [
            {
                "role": (
                    "exact 0.6B model identity, Q8_0, mode, sampling, context, "
                    "and llama.cpp guidance"
                ),
                "url": (
                    "https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/blob/"
                    "23749fefcc72300e3a2ad315e1317431b06b590a/README.md"
                ),
            },
            {
                "role": "exact runtime server arguments and OpenAI-compatible endpoint",
                "url": (
                    "https://github.com/ggml-org/llama.cpp/blob/"
                    "687e7789271ec1276e3470f158428e11a4f80b6f/tools/server/README.md"
                ),
            },
        ],
        "limitations": [
            "No Qwen3-0.6B model load, server start, inference, candidate request, "
            "or case execution occurs in this pass.",
            "Model/runtime compatibility remains NOT_TESTED despite exact "
            "non-inference identity checks.",
            "Strict interface assessment remains frozen; no wrapper stripping or "
            "semantic normalization is authorized.",
            "The nine active variants are derived calibration material, not seed cases.",
            "Independent protocol review and separate execution authorization are "
            "required before inference.",
            "Passing no-model controls does not establish complete instrument calibration "
            "or capability quality.",
        ],
    }
    validate_weak_anchor_protocol(protocol)
    return protocol


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository-root", type=Path, default=REPOSITORY_ROOT)
    args = parser.parse_args()
    root = args.repository_root.resolve()
    protocol = build_protocol(root)
    raw = json.dumps(protocol, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"
    path = root / WEAK_ANCHOR_PROTOCOL_PATH
    digest_path = root / WEAK_ANCHOR_PROTOCOL_DIGEST_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    digest = sha256_bytes(raw)
    digest_path.write_text(
        f"{digest}  {WEAK_ANCHOR_PROTOCOL_PATH.name}\n", encoding="ascii", newline="\n"
    )
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
