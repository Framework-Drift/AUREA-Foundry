"""Deliberate entry point for the independently approved frozen Qwen pilot."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.pilot_executor import PilotExecutionEngine


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-frozen-pilot", action="store_true", required=True)
    parser.add_argument("--run-id", required=True)
    arguments = parser.parse_args()
    if not arguments.execute_frozen_pilot:
        parser.error("explicit frozen-pilot execution authorization is required")
    repository_root = Path(__file__).resolve().parents[1]
    experiment_root = repository_root / "experiments" / "qwen3-4b-pilot-v1"
    engine = PilotExecutionEngine(
        repository_root=repository_root,
        generated_run_root=experiment_root / "outputs" / arguments.run_id,
        durable_records_root=experiment_root / "records",
    )
    result = engine.run()
    print(f"completed protocol {result.protocol_sha256}")
    for condition in result.conditions:
        print(condition.experiment["experiment_id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
