"""Run the frozen weak-anchor no-model rehearsal only."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from aurea_foundry.weak_anchor import (  # noqa: E402
    WEAK_ANCHOR_REHEARSAL_REPORT_DIGEST_PATH,
    WEAK_ANCHOR_REHEARSAL_REPORT_PATH,
    canonical_rehearsal_report_bytes,
    run_no_model_rehearsal,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rehearse the frozen Qwen3-0.6B weak-anchor topology without a model"
    )
    parser.add_argument(
        "--approved-protocol-sha256",
        required=True,
        help="independently reviewed 64-lowercase-hex protocol digest",
    )
    parser.add_argument("--repository-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--write-tracked-report", action="store_true")
    args = parser.parse_args()
    root = args.repository_root.resolve()
    report = run_no_model_rehearsal(
        root,
        approved_protocol_sha256=args.approved_protocol_sha256,
    )
    raw = canonical_rehearsal_report_bytes(report)
    digest = hashlib.sha256(raw).hexdigest()
    if args.write_tracked_report:
        destination = root / WEAK_ANCHOR_REHEARSAL_REPORT_PATH
        digest_path = root / WEAK_ANCHOR_REHEARSAL_REPORT_DIGEST_PATH
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        digest_path.write_text(
            f"{digest}  {WEAK_ANCHOR_REHEARSAL_REPORT_PATH.name}\n",
            encoding="ascii",
            newline="\n",
        )
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
