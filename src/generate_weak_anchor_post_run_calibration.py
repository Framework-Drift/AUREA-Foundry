"""Generate accepted weak-anchor post-run calibration artifacts without inference."""

from __future__ import annotations

import argparse
from pathlib import Path

from aurea_foundry.weak_anchor_calibration import build_tracked_weak_calibration_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    repository_root = Path(__file__).resolve().parents[1]
    for relative, value in build_tracked_weak_calibration_artifacts(repository_root).items():
        destination = args.output_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(value)
        print(f"{relative} {len(value)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
