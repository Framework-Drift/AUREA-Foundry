"""Freeze consistency-corrected weak-anchor production protocol v1.2."""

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

from aurea_foundry.real_model_pilot import canonical_json_bytes  # noqa: E402
from aurea_foundry.weak_anchor_executor import (  # noqa: E402
    WEAK_ANCHOR_PRODUCTION_DIGEST_PATH,
    WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH,
    WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION,
    validate_weak_anchor_production_protocol,
)


HISTORICAL_V11_PATH = Path(
    "experiments/qwen3-0.6b-weak-anchor-v1/protocol/"
    "weak-anchor-production-protocol.v1.1.json"
)
HISTORICAL_V11_SHA256 = (
    "43c5649de7b6e657f6faee9e0e47f71b4ab7d9d5f1dc891b1e54812040fe8915"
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
    "src/freeze_weak_anchor_production_protocol_v1_2.py",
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
    historical_raw = (root / HISTORICAL_V11_PATH).read_bytes()
    if hashlib.sha256(historical_raw).hexdigest() != HISTORICAL_V11_SHA256:
        raise RuntimeError("historical weak-anchor production protocol v1.1 changed")
    data = copy.deepcopy(json.loads(historical_raw.decode("utf-8")))
    data["protocol_id"] = WEAK_ANCHOR_PRODUCTION_PROTOCOL_ID
    data["protocol_version"] = WEAK_ANCHOR_PRODUCTION_PROTOCOL_VERSION
    data["implementation_version"] = WEAK_ANCHOR_PRODUCTION_IMPLEMENTATION_VERSION
    data["architecture"]["production_entrypoint"] = "src/run_weak_anchor_pilot.py"
    data["architecture"]["executor"] = {
        "module": "src/aurea_foundry/weak_anchor_executor.py",
        "class": "WeakAnchorProductionEngine",
    }
    data["supersession"] = {
        "historical_protocol_id": "PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1.1",
        "historical_protocol_version": "1.1.0",
        "historical_protocol_sha256": HISTORICAL_V11_SHA256,
        "preservation": "V1.1_REMAINS_IMMUTABLE_REVIEWED_WITH_BLOCKER_EVIDENCE",
        "correction": (
            "V1.2 binds the architecture production entrypoint, executor module, "
            "and WeakAnchorProductionEngine class and corrects one-condition record truth."
        ),
        "treatment_changed": False,
    }
    data["execution_source"] = _source_identity(root)
    data["limitations"] = [
        limitation
        for limitation in data["limitations"]
        if "Protocol v1.1 and its production engine require" not in limitation
    ]
    data["limitations"].append(
        "Protocol v1.2 requires independent review before any execution authorization."
    )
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
    destination.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    digest_path.write_text(
        f"{digest}  {destination.name}\n", encoding="ascii", newline="\n"
    )
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
