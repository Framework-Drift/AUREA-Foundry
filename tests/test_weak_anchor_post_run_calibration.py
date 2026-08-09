"""Forcing and provenance guards for accepted weak-anchor calibration."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from src.aurea_foundry.calibration import CalibrationError
from src.aurea_foundry.weak_anchor_calibration import (
    ACCEPTED_HISTORY_COMMIT,
    SOURCE_MANIFEST_PATH,
    build_forcing_controls,
    build_contrast_report,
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
        self.assertEqual(
            "62d1a83c60e6c25e6f4f693ddc49b0faecb209599dd2d97ffc34a3782bc994d4",
            approval["manifest_sha256"],
        )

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
        missing = controls["resource_summary_witness"]["explicit_missing"]
        measured = controls["resource_summary_witness"]["measured"]
        self.assertNotIn("deterministic expectation match:MEASURED", missing)
        self.assertEqual(
            1,
            missing[
                "peak process-attributable Vulkan VRAM:"
                "NOT_DETERMINABLE_FROM_RECORD"
            ],
        )
        self.assertEqual(17, measured["candidate invocation duration"]["minimum"])
        self.assertEqual(1024, measured["server PeakWorkingSetSize"]["maximum"])

    def test_contrast_is_seed_only_and_profile_separated(self) -> None:
        weak = build_weak_diagnostic_report(ROOT)
        contrast = build_contrast_report(ROOT, weak)
        surfaces = contrast["directly_comparable_seed_profiles"]
        weak_profile = surfaces["weak_anchor_primary_non_thinking_revision_1"]
        self.assertEqual((36, 0, 4, 32), (
            weak_profile["seed_observations"],
            weak_profile["strict_matches"],
            weak_profile["exact_wrapper_diagnostic_matches"],
            weak_profile["substantive_mismatches"],
        ))
        four_b = surfaces["qwen3_4b_profiles"]
        self.assertEqual(3, len(four_b))
        self.assertEqual(
            [
                ("PRIMARY_NON_THINKING", 1),
                ("PRIMARY_NON_THINKING", 2),
                ("TEMPERATURE_ZERO_REPEATABILITY", 2),
            ],
            [(item["condition_id"], item["experiment_revision"]) for item in four_b],
        )
        for profile in four_b:
            self.assertEqual((36, 0, 16, 20), (
                profile["seed_observations"],
                profile["strict_matches"],
                profile["exact_wrapper_diagnostic_matches"],
                profile["substantive_mismatches"],
            ))
        self.assertFalse(
            contrast["weak_only_metamorphic_surface"][
                "direct_qwen3_4b_counterpart_executed"
            ]
        )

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
        generated = build_tracked_weak_calibration_artifacts(ROOT)
        self.assertEqual(8, len(generated))
        for relative, expected in generated.items():
            self.assertEqual(expected, (ROOT / relative).read_bytes(), relative)
        manifest = generated[SOURCE_MANIFEST_PATH]
        sidecar = generated[SOURCE_MANIFEST_PATH.removesuffix(".json") + ".sha256"]
        self.assertEqual(
            f"{hashlib.sha256(manifest).hexdigest()}  "
            "post-run-calibration-source-manifest.v1.json\n".encode("ascii"),
            sidecar,
        )


if __name__ == "__main__":
    unittest.main()
