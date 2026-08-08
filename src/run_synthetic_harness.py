"""Run the deterministic Phase 3 Foundry harness proof."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from aurea_foundry.synthetic import run_synthetic_proof


def main() -> int:
    repository_root = Path(__file__).resolve().parents[1]
    default_output = (
        repository_root
        / "experiments"
        / "synthetic-harness-proof-v1"
        / "outputs"
        / "latest"
    )
    parser = argparse.ArgumentParser(
        description="Run the deterministic AUREA Foundry harness proof twice."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_output,
        help="Generated run directory; the repository default is Git-ignored.",
    )
    args = parser.parse_args()
    output_directory = (
        args.output_dir
        if args.output_dir.is_absolute()
        else repository_root / args.output_dir
    )
    proof = run_synthetic_proof(
        repository_root,
        output_directory,
        runtime_arguments=[Path(sys.argv[0]).as_posix(), *sys.argv[1:]],
    )
    print(
        json.dumps(
            {
                "experiment_id": proof.experiment["experiment_id"],
                "status": proof.experiment["status"],
                "attempt_count": proof.experiment["repeatability"]["attempt_count"],
                "identical_observations": proof.experiment["repeatability"][
                    "identical_observations"
                ],
                "output_directory": str(output_directory.resolve()),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
