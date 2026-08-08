"""Deliberate entry point for the independently approved frozen Qwen pilot."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.pilot_executor import PilotExecutionEngine, PilotRunFailed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-frozen-pilot", action="store_true", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--experiment-revision", required=True, type=int)
    arguments = parser.parse_args()
    if not arguments.execute_frozen_pilot:
        parser.error("explicit frozen-pilot execution authorization is required")
    repository_root = Path(__file__).resolve().parents[1]
    experiment_root = repository_root / "experiments" / "qwen3-4b-pilot-v1"
    engine = PilotExecutionEngine(
        repository_root=repository_root,
        generated_runs_root=experiment_root / "outputs",
        durable_records_root=experiment_root / "records",
        run_id=arguments.run_id,
        experiment_revision=arguments.experiment_revision,
    )
    try:
        result = engine.run()
    except PilotRunFailed as error:
        result = error.result
        print(str(error))
        for condition in result.conditions:
            print(
                condition.experiment["experiment_id"],
                condition.experiment["revision"],
                condition.experiment["status"],
            )
        return 1
    print(f"completed protocol {result.protocol_sha256}")
    for condition in result.conditions:
        print(
            condition.experiment["experiment_id"],
            condition.experiment["revision"],
            condition.experiment["status"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
