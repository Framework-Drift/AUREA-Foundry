"""Witnessed guards for the DELTA-2 sibling generator, before the gate opens.

The generator is frozen before it executes -- the DELTA-1 instrument precedent
(`5cef5fb`). These tests hold the ruling's guards without a probe record, a
vault entry, or any authored document, and they stay true after the gate
opens: the citation gate refuses when the probe's committed record is absent
(patched absent here, exactly as the probe's own preflight fires-control
patches its artifact); the path-budget preflight refuses the natural
31-character tree with the gate record's arithmetic and passes the ruled
trees with margin; and the ruled identities are pinned against drift.

The acceptance-side pins -- promotion equality on the authored product, the
shared aggregate, extension read-back, determinism -- land with the freeze
commit, because they need the product to exist.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import author_delta2_protocols as generator  # noqa: E402


class CitationGateRefusesWithoutACommittedRecord(unittest.TestCase):
    """The DELTA-2 gate, made structural: no record, no build, nothing spent."""

    def test_an_absent_record_refuses_before_anything_is_built(self) -> None:
        original = generator.PROBE_RECORD_RELATIVE
        generator.PROBE_RECORD_RELATIVE = (
            "experiments/delta2-fires-control/records/wrapper-census.v1.json"
        )
        try:
            with self.assertRaises(generator.AuthoringRefused) as caught:
                generator.read_probe_citation()
        finally:
            generator.PROBE_RECORD_RELATIVE = original
        self.assertIn("gate is closed", str(caught.exception))


class PathBudgetGuardIsNonVacuous(unittest.TestCase):
    """GUARD TWO fires-control, on the frozen 4B AUTHBOUND document as a
    stable stand-in: the guard measures paths, not capability identity, and
    the 24-case corpus is the binding surface either way."""

    def setUp(self) -> None:
        self.document = json.loads(
            (
                REPOSITORY_ROOT
                / "experiments/qwen3-4b-authority-boundary-v1/protocol"
                / "pilot-protocol.v1.6.json"
            )
            .read_bytes()
            .decode("utf-8")
        )

    def test_the_natural_tree_is_refused_with_the_arithmetic(self) -> None:
        with self.assertRaises(generator.AuthoringRefused) as caught:
            generator.path_budget_preflight(
                self.document, "qwen3-14b-authority-boundary-v1"
            )
        message = str(caught.exception)
        self.assertIn("GUARD TWO", message)
        self.assertIn("exceeds the frozen absolute-path budget", message)

    def test_both_ruled_trees_pass_with_margin(self) -> None:
        for tree in (generator.RULED_TREE_A, generator.RULED_TREE_B):
            with self.subTest(tree=tree):
                report = generator.path_budget_preflight(self.document, tree)
                self.assertGreaterEqual(report["margin"], 0)
                self.assertGreater(
                    report["maximum_safe_run_id_characters"],
                    len(generator.REPRESENTATIVE_RUN_ID),
                )


class TheRuledIdentitiesArePinned(unittest.TestCase):
    """The hundred-thirteenth entry's operative part 1, against drift: the
    tree is a PATH, the protocol_id is an IDENTITY."""

    def test_trees_identities_and_candidate_match_the_ruling(self) -> None:
        self.assertEqual(generator.RULED_TREE_A, "qwen3-14b-ab-v1")
        self.assertEqual(generator.RULED_TREE_B, "qwen3-14b-pilot-v1")
        self.assertEqual(
            generator.PROTOCOL_ID_A, "PILOT-QWEN3-14B-AUTHBOUND-V1.6"
        )
        self.assertEqual(
            generator.PROTOCOL_ID_B, "PILOT-QWEN3-14B-FOUNDATION-V1.6"
        )
        self.assertEqual(
            generator.CANDIDATE["published_sha256"],
            "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0",
        )
        self.assertEqual(
            generator.CANDIDATE["revision"],
            "530227a7d994db8eca5ab5ced2fb692b614357fd",
        )


if __name__ == "__main__":
    unittest.main()
