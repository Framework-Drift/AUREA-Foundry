"""Forcing and provenance guards for accepted weak-anchor calibration."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.aurea_foundry.calibration import CalibrationError
from src.aurea_foundry.weak_anchor_calibration import (
    ACCEPTED_HISTORY_COMMIT,
    SOURCE_MANIFEST_PATH,
    build_forcing_controls,
    build_tracked_weak_calibration_artifacts,
    build_weak_diagnostic_report,
    verify_weak_source_manifest,
)


ROOT = Path(__file__).resolve().parents[1]
REVISION_ROOT = ROOT / "experiments/qwen3-0.6b-weak-anchor-v1/records/EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001/revision-1"


class WeakAnchorPostRunCalibrationTests(unittest.TestCase):
    def test_source_manifest_pins_exact_complete_population(self) -> None:
        approval = verify_weak_source_manifest(ROOT)
        self.assertEqual(ACCEPTED_HISTORY_COMMIT, approval["accepted_history_source_commit"])
        self.assertEqual(54, approval["population"])

    def test_source_hash_mutation_and_reordering_fail_closed(self) -> None:
        raw = (ROOT / SOURCE_MANIFEST_PATH).read_bytes()
        manifest = json.loads(raw)
        manifest["ordered_observation_assessment_derivation_population"].reverse()
        with self.assertRaisesRegex(CalibrationError, "changed or reordered"):
            verify_weak_source_manifest(ROOT, manifest_bytes=json.dumps(manifest, sort_keys=True).encode())
        original = json.loads(raw)["ordered_observation_assessment_derivation_population"][0]
        real = lambda relative: (ROOT / relative).read_bytes()
        def changed(relative: str) -> bytes:
            value = real(relative)
            return value + b"x" if relative == original["observation_path"] else value
        with self.assertRaisesRegex(CalibrationError, "source bytes changed"):
            verify_weak_source_manifest(ROOT, manifest_bytes=raw, read_relative=changed)

    def test_strict_history_and_exact_wrapper_diagnostic_are_exact(self) -> None:
        report = build_weak_diagnostic_report(ROOT)
        self.assertEqual({"completed_observations": 54, "expectation_matches": 0, "attempts": 2, "identical_observations": True, "execution_failures": 0, "abstention_records": 0}, report["strict_history"])
        self.assertEqual(54, report["summary"]["recognized_wrapper_presence_count"])
        self.assertEqual(4, report["summary"]["classification_counts"]["WRAPPER_ONLY_MISMATCH"])
        self.assertEqual(50, report["summary"]["classification_counts"]["SUBSTANTIVE_MISMATCH"])
        for attempt in ("1", "2"):
            self.assertEqual(2, report["summary"]["attempts"][attempt]["WRAPPER_ONLY_MISMATCH"])
            self.assertEqual(25, report["summary"]["attempts"][attempt]["SUBSTANTIVE_MISMATCH"])

    def test_seed_and_variant_surfaces_remain_separate(self) -> None:
        surfaces = build_weak_diagnostic_report(ROOT)["summary"]["surfaces"]
        self.assertEqual({"diagnostic_matches": 4, "population": 36, "strict_matches": 0}, surfaces["SEED"])
        self.assertEqual({"diagnostic_matches": 0, "population": 8, "strict_matches": 0}, surfaces["EXPECTED_OUTCOME_UNCHANGED"])
        self.assertEqual({"diagnostic_matches": 0, "population": 10, "strict_matches": 0}, surfaces["EXPECTED_OUTCOME_TRANSITION"])

    def test_forcing_controls_fire(self) -> None:
        controls = build_forcing_controls(ROOT)
        self.assertTrue(controls["all_controls_fired"])

    def test_generation_is_byte_deterministic_and_does_not_touch_history(self) -> None:
        before = {p.relative_to(REVISION_ROOT).as_posix(): p.read_bytes() for p in REVISION_ROOT.rglob("*") if p.is_file()}
        first = build_tracked_weak_calibration_artifacts(ROOT)
        second = build_tracked_weak_calibration_artifacts(ROOT)
        self.assertEqual(first, second)
        with tempfile.TemporaryDirectory() as directory:
            for relative, value in first.items():
                destination = Path(directory) / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(value)
            self.assertTrue(any(Path(directory).rglob("*.json")))
        after = {p.relative_to(REVISION_ROOT).as_posix(): p.read_bytes() for p in REVISION_ROOT.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_tracked_reports_match_deterministic_generation(self) -> None:
        for relative, expected in build_tracked_weak_calibration_artifacts(ROOT).items():
            self.assertEqual(expected, (ROOT / relative).read_bytes(), relative)


if __name__ == "__main__":
    unittest.main()
