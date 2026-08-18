"""Deliberate entry point for the independently approved frozen Qwen pilot."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.pilot_executor import (
    PilotExecutionEngine,
    PilotRunFailed,
    validate_approved_protocol_sha256,
)
from aurea_foundry.real_model_pilot import (
    PROTOCOL_RELATIVE_PATH,
    PilotProtocolError,
    load_frozen_protocol,
    resolve_execution_roots,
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
    protocol_relative_path = (
        arguments.protocol if arguments.protocol is not None else PROTOCOL_RELATIVE_PATH
    )
    # The records-root seam. The roots come from the loaded protocol's own
    # declared promotion block, which the self-rooted promotion law has already
    # guaranteed is either the canonical derivation from the document's own
    # experiment identity or one of the two closed grandfathered histories.
    # There is deliberately no flag, no environment variable, and no
    # default-to-foundation fallback: a protocol that cannot resolve its own
    # roots fails here rather than writing into someone else's tree.
    try:
        protocol = load_frozen_protocol(repository_root, protocol_relative_path)
    except PilotProtocolError as error:
        parser.error(str(error))
    if protocol.sha256 != arguments.approved_protocol_sha256:
        parser.error(
            "loaded protocol SHA-256 does not match the independently approved "
            f"protocol SHA-256: {protocol.sha256} != "
            f"{arguments.approved_protocol_sha256}"
        )
    generated_runs_root, durable_records_root = resolve_execution_roots(
        repository_root, protocol
    )
    engine = PilotExecutionEngine(
        repository_root=repository_root,
        generated_runs_root=generated_runs_root,
        durable_records_root=durable_records_root,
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
