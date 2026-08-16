"""Deliberate entry point for the independently approved frozen Qwen pilot."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.pilot_executor import (
    PilotExecutionEngine,
    PilotRunFailed,
    validate_approved_protocol_sha256,
)


def _approved_protocol_sha256_argument(value: str) -> str:
    try:
        return validate_approved_protocol_sha256(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
    except RuntimeError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-frozen-pilot", action="store_true", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--experiment-revision", required=True, type=int)
    parser.add_argument(
        "--approved-protocol-sha256",
        required=True,
        type=_approved_protocol_sha256_argument,
        help="exact lowercase SHA-256 supplied by independent protocol review",
    )
    parser.add_argument(
        "--protocol",
        default=None,
        help=(
            "repository-relative path of the reviewed protocol document; "
            "defaults to the accepted foundation protocol"
        ),
    )
    return parser


def main() -> int:
    parser = build_argument_parser()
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
        approved_protocol_sha256=arguments.approved_protocol_sha256,
        **(
            {"protocol_relative_path": arguments.protocol}
            if arguments.protocol is not None
            else {}
        ),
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
