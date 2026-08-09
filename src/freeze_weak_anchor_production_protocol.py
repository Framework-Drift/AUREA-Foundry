"""Freeze protocol v1.1 around the actual weak-anchor production bytes."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aurea_foundry.harness import HARNESS_VERSION  # noqa: E402
from aurea_foundry.real_model_pilot import canonical_json_bytes  # noqa: E402
from aurea_foundry.weak_anchor import (  # noqa: E402
    load_weak_anchor_execution_items,
    load_weak_anchor_protocol,
)
from aurea_foundry.weak_anchor_executor import (  # noqa: E402
    WEAK_ANCHOR_EXPERIMENT_ID,
    WEAK_ANCHOR_INITIAL_REVISION,
    WEAK_ANCHOR_PRODUCTION_DIGEST_PATH,
    WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION,
    WeakAnchorPilotAdapter,
    validate_weak_anchor_production_protocol,
)


SOURCE_FILES = (
    "schemas/capability-evaluation-case.v1.schema.json",
    "schemas/capability-manifest.v1.schema.json",
    "schemas/derivation-chain.v1.schema.json",
    "schemas/experiment-record.v1.schema.json",
    "src/aurea_foundry/__init__.py",
    "src/aurea_foundry/harness.py",
    "src/aurea_foundry/calibration.py",
    "src/aurea_foundry/real_model_pilot.py",
    "src/aurea_foundry/pilot_executor.py",
    "src/aurea_foundry/weak_anchor.py",
    "src/aurea_foundry/weak_anchor_executor.py",
    "src/freeze_weak_anchor_protocol.py",
    "src/freeze_weak_anchor_production_protocol.py",
    "src/run_weak_anchor_pilot.py",
    "experiments/qwen3-4b-pilot-v1/calibration/metamorphic-transformations.v2.json",
    "experiments/qwen3-4b-pilot-v1/calibration/calibration-source-manifest.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/capability-manifest.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/runtime-relationship.v1.json",
    "vault/capabilities/CAP-QWEN3-0.6B-GGUF-Q8-0-001/acquisition-provenance.v1.json",
    "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/runtime-provenance.v1.json",
)


def _source_identity(root: Path) -> dict[str, Any]:
    files = {
        relative: hashlib.sha256((root / relative).read_bytes()).hexdigest()
        for relative in SOURCE_FILES
    }
    ordered = [{"path": path, "sha256": files[path]} for path in sorted(files)]
    return {
        "hash_algorithm": "SHA-256",
        "aggregate_sha256": hashlib.sha256(canonical_json_bytes(ordered)).hexdigest(),
        "files": files,
        "git_control_role": "INTEGRITY_CONTROL_NOT_EPISTEMIC_FACT",
    }


def build_protocol(root: Path) -> dict[str, Any]:
    root = root.resolve()
    historical = load_weak_anchor_protocol(root)
    items = load_weak_anchor_execution_items(root, historical)
    data = copy.deepcopy(historical.data)
    data["protocol_id"] = WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID
    data["protocol_version"] = WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION
    data["implementation_version"] = WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION
    data["status"] = "FROZEN_AWAITING_INDEPENDENT_REVIEW"
    data["required_harness_version"] = HARNESS_VERSION
    data["adapter_id"] = WeakAnchorPilotAdapter.adapter_id
    data["production_entrypoint"] = "src/run_weak_anchor_pilot.py"
    data["supersession"] = {
        "historical_protocol_id": historical.data["protocol_id"],
        "historical_protocol_version": historical.data["protocol_version"],
        "historical_protocol_sha256": historical.sha256,
        "preservation": "V1.0_REMAINS_IMMUTABLE_HISTORICAL_EVIDENCE",
        "correction": (
            "V1.1 binds the production executor, governed experiment topology, "
            "actual production path geometry, and full injectable dress rehearsal."
        ),
        "treatment_changed": False,
    }
    seed_refs = list(data["corpus"]["case_refs"])
    data["corpus"]["seed_case_refs"] = seed_refs
    data["corpus"]["case_refs"] = [item.execution_ref for item in items]
    corpus_entries = [
        {
            "case_ref": item.execution_ref,
            "path": (
                item.derivation_provenance[0].get("path")
                or f"DERIVED:{item.execution_ref}"
            ),
            "sha256": item.generated_case_sha256,
        }
        for item in items
    ]
    data["corpus"]["execution_aggregate_sha256"] = hashlib.sha256(
        canonical_json_bytes(corpus_entries)
    ).hexdigest()
    data["experiment_records"] = [
        {
            "experiment_id": WEAK_ANCHOR_EXPERIMENT_ID,
            "condition_id": data["conditions"][0]["condition_id"],
            "initial_revision": WEAK_ANCHOR_INITIAL_REVISION,
            "case_count_per_attempt": 27,
            "expected_case_result_count": 54,
            "related_experiment_ref": None,
        }
    ]
    data["timeouts"]["per_case_seconds"] = data["timeouts"].pop(
        "per_item_seconds"
    )
    data["resource_measurement"] = {
        "server_startup_or_load_duration": (
            "monotonic process-start to owned ready response"
        ),
        "per_case_latency": "monotonic time around exact candidate invocation",
        "total_experiment_duration": (
            "elapsed monotonic time through attempted lifecycle cleanup"
        ),
        "host_process_memory": (
            "Windows OpenProcess plus GetProcessMemoryInfo for the exact server PID"
        ),
        "gpu_vram": {
            "state": "NOT_DETERMINABLE_FROM_RECORD",
            "reason": (
                "No reviewed process-attributable Vulkan VRAM surface exists."
            ),
        },
        "sampling_interval_ms": 100,
        "failure_rule": (
            "A failed resource probe remains explicit missing measurement evidence."
        ),
    }
    data["path_budget"] = {
        "platform": "SUPPORTED_FOUNDRY_WINDOWS_ENVIRONMENT",
        "maximum_absolute_path_characters": 259,
        "maximum_component_characters": 255,
        "guard_order": (
            "AFTER_EXTERNAL_PROTOCOL_APPROVAL_BEFORE_OUTPUT_ROOT_CORPUS_SOURCE_"
            "PAYLOAD_PORT_PROCESS_OR_HISTORY"
        ),
        "required_surfaces": [
            "preflight",
            "candidate_message",
            "request_body",
            "response_body",
            "transport_metadata",
            "raw_observation",
            "derivation",
            "assessment",
            "measurement",
            "server_command",
            "server_stdout",
            "server_stderr",
            "server_lifecycle",
            "server_ready",
            "server_health",
            "process_memory",
            "abort",
            "experiment_record",
        ],
        "over_budget_behavior": "ABORT_WITHOUT_HISTORY_OR_PROCESS_START",
    }
    data["execution_source"] = _source_identity(root)
    data["rehearsal"] = {
        "mode": "ACTUAL_PRODUCTION_EXECUTOR_WITH_INJECTED_NON_MODEL_BOUNDARIES",
        "successful_history_count": 54,
        "model_load_prohibited": True,
        "model_backed_server_prohibited": True,
        "candidate_api_request_prohibited": True,
    }
    data["limitations"] = [
        *data["limitations"],
        "Protocol v1.1 and its production engine require independent review before execution.",
        "Model/runtime compatibility remains NOT_TESTED in the no-model dress rehearsal.",
    ]
    validate_weak_anchor_production_protocol(data)
    return data


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository-root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.repository_root.resolve()
    data = build_protocol(root)
    raw = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"
    destination = root / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH
    digest_path = root / WEAK_ANCHOR_PRODUCTION_DIGEST_PATH
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    digest_path.write_text(
        f"{digest}  {destination.name}\n", encoding="ascii", newline="\n"
    )
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
