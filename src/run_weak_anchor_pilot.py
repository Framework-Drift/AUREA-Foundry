"""Deliberate production entrypoint for the reviewed weak-anchor protocol."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.pilot_executor import (
    PilotRunFailed,
    validate_approved_protocol_sha256,
)
from aurea_foundry.weak_anchor_executor import WeakAnchorProductionEngine


def _approved_digest(value: str) -> str:
    try:
        return validate_approved_protocol_sha256(value)
    except (ValueError, RuntimeError) as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-frozen-pilot", action="store_true", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--experiment-revision", required=True, type=int)
    parser.add_argument(
        "--approved-protocol-sha256",
        required=True,
        type=_approved_digest,
        help="exact lowercase SHA-256 supplied by independent protocol review",
    )
    return parser


def main() -> int:
    arguments = build_argument_parser().parse_args()
    root = Path(__file__).resolve().parents[1]
    experiment_root = root / "experiments" / "qwen3-0.6b-weak-anchor-v1"
    engine = WeakAnchorProductionEngine(
        repository_root=root,
        generated_runs_root=experiment_root / "outputs",
        durable_records_root=experiment_root / "records",
        run_id=arguments.run_id,
        experiment_revision=arguments.experiment_revision,
        approved_protocol_sha256=arguments.approved_protocol_sha256,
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
