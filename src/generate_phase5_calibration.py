"""Generate deterministic Phase 5 calibration artifacts without inference."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.calibration import (
    build_tracked_calibration_artifacts,
    write_metamorphic_variants,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--variants-output", type=Path)
    arguments = parser.parse_args()
    repository_root = Path(__file__).resolve().parents[1]
    output_root = arguments.output_root.resolve()
    for relative, value in build_tracked_calibration_artifacts(repository_root).items():
        destination = output_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(value)
        print(f"{relative} {len(value)} bytes")
    if arguments.variants_output is not None:
        destination = write_metamorphic_variants(
            repository_root, arguments.variants_output
        )
        print(f"metamorphic variants {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
