"""Generate deterministic Phase 5 calibration artifacts without inference."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.calibration import write_phase5_calibration_outputs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--variants-output", type=Path)
    arguments = parser.parse_args()
    repository_root = Path(__file__).resolve().parents[1]
    output_root = arguments.output_root.resolve()
    for message in write_phase5_calibration_outputs(
        repository_root, output_root, arguments.variants_output
    ):
        print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
