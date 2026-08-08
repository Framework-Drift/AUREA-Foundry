from __future__ import annotations

import copy
import hashlib
import inspect
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.aurea_foundry.calibration import (
    CALIBRATION_SOURCE_PATHS,
    CLASSIFICATIONS,
    EXACT_QWEN_EMPTY_THINK_WRAPPER,
    NULL_SENTINEL,
    CalibrationError,
    assert_null_sentinel_collision_impossible,
    build_corpus_audit_packet,
    build_delimiter_census,
    build_fairness_witness,
    build_instrument_controls_report,
    build_tracked_calibration_artifacts,
    calibration_source_identity,
    canonical_artifact_bytes,
    decompose_observed_wrapper,
    generate_metamorphic_variants,
    load_calibration_cases,
    load_metamorphic_manifest,
    metamorphic_control_results,
    run_calibration_control,
    write_metamorphic_variants,
)
from src.aurea_foundry.harness import Assessment
from src.aurea_foundry.real_model_pilot import extract_candidate_completion


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PILOT_ROOT = REPOSITORY_ROOT / "experiments" / "qwen3-4b-pilot-v1"
CASE_ROOT = (
    REPOSITORY_ROOT
    / "corpora"
    / "candidate-capability-evaluation-v1.0.0"
    / "cases"
)
HISTORICAL_ROOTS = (
    PILOT_ROOT
    / "records"
    / "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
    / "revision-1",
    PILOT_ROOT
    / "records"
    / "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001"
    / "revision-1",
    PILOT_ROOT
    / "records"
    / "EXP-QWEN3-4B-FOUNDATION-PRIMARY-001"
    / "revision-2",
    PILOT_ROOT
    / "records"
    / "EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001"
    / "revision-2",
)


def tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


class AlwaysTrueAssessor:
    def assess(self, case: dict, observation: object) -> Assessment:
        return Assessment(True, "deliberately broken always-true assessor")


class Phase5CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases, cls.cases_by_ref, cls.corpus_aggregate = load_calibration_cases(
            REPOSITORY_ROOT
        )

    def test_census_reconstructs_exact_population_and_observed_wrapper(self) -> None:
        report = build_delimiter_census(REPOSITORY_ROOT)
        self.assertEqual(108, report["summary"]["population"])
        self.assertEqual(108, len(report["entries"]))
        self.assertEqual(
            [
                {
                    "wrapper_id": "QWEN_EMPTY_THINK_LF_LF_V1",
                    "exact_text": EXACT_QWEN_EMPTY_THINK_WRAPPER,
                    "sha256": "8dc13d8ef34c7e8b4178329b0beeb5bec4c15d01596e1407b1a9421665b70965",
                    "count": 108,
                }
            ],
            report["summary"]["wrapper_forms"],
        )
        self.assertTrue(all(item["recognized_wrapper_present"] for item in report["entries"]))

    def test_census_preserves_source_bytes_and_assessment_provenance(self) -> None:
        report = build_delimiter_census(REPOSITORY_ROOT)
        for entry in report["entries"]:
            observation = REPOSITORY_ROOT / entry["source_observation_path"]
            assessment = REPOSITORY_ROOT / entry["source_assessment_path"]
            self.assertEqual(
                entry["source_observation_sha256"],
                hashlib.sha256(observation.read_bytes()).hexdigest(),
            )
            self.assertEqual(
                entry["source_assessment_sha256"],
                hashlib.sha256(assessment.read_bytes()).hexdigest(),
            )
            source = json.loads(observation.read_text(encoding="utf-8"))
            self.assertEqual(source["raw_output"], entry["original_raw_output"])
            self.assertFalse(entry["original_frozen_assessment"]["expectation_matched"])
            self.assertEqual("PREDICTED", entry["diagnostic_derivation"]["standing"])

    def test_census_classifications_and_per_source_counts_are_exact(self) -> None:
        report = build_delimiter_census(REPOSITORY_ROOT)
        expected = {
            "NO_RECOGNIZED_WRAPPER": 0,
            "ORIGINAL_MATCH": 0,
            "SUBSTANTIVE_MISMATCH": 60,
            "WRAPPER_ONLY_MISMATCH": 48,
            "WRAPPER_PRESENT_SUBSTANTIVE_UNASSESSABLE": 0,
        }
        self.assertEqual(expected, report["summary"]["classification_counts"])
        for source in report["summary"]["source_summaries"]:
            self.assertEqual(36, source["population"])
            self.assertEqual(0, source["original_strict_matches"])
            self.assertEqual(16, source["diagnostic_post_wrapper_matches"])
            self.assertEqual(16, source["classification_counts"]["WRAPPER_ONLY_MISMATCH"])
            self.assertEqual(20, source["classification_counts"]["SUBSTANTIVE_MISMATCH"])
        self.assertEqual(CLASSIFICATIONS, set(expected))

    def test_wrapper_recognition_is_exact_and_does_not_generalize(self) -> None:
        self.assertIsNotNone(
            decompose_observed_wrapper(EXACT_QWEN_EMPTY_THINK_WRAPPER + "CEDAR-17")
        )
        for changed in (
            "<think>\r\n\r\n</think>\r\n\r\nCEDAR-17",
            "<think></think>CEDAR-17",
            " <think>\n\n</think>\n\nCEDAR-17",
            "<THINK>\n\n</THINK>\n\nCEDAR-17",
        ):
            self.assertIsNone(decompose_observed_wrapper(changed))

    def test_null_oracle_wrong_and_wrapped_oracle_hard_bounds(self) -> None:
        null = run_calibration_control(self.cases, "NULL")
        oracle = run_calibration_control(self.cases, "ORACLE")
        wrong = run_calibration_control(self.cases, "WRONG")
        wrapped = run_calibration_control(self.cases, "WRAPPED_ORACLE")
        self.assertEqual((0, 18, 0, 0), (
            null["strict_matches"],
            oracle["strict_matches"],
            wrong["strict_matches"],
            wrapped["strict_matches"],
        ))
        self.assertEqual(18, wrapped["diagnostic_post_wrapper_matches"])
        self.assertTrue(
            all(
                item["extracted_content"] == item["input_content"]
                for result in (null, oracle, wrong, wrapped)
                for item in result["entries"]
            )
        )

    def test_null_sentinel_is_reserved_and_collision_checked(self) -> None:
        assert_null_sentinel_collision_impossible(self.cases)
        changed = copy.deepcopy(self.cases)
        changed[0]["expectations"][0]["expected_value"] = NULL_SENTINEL
        with self.assertRaisesRegex(CalibrationError, "NULL sentinel collides"):
            assert_null_sentinel_collision_impossible(changed)

    def test_floor_fires_control_rejects_always_true_assessor(self) -> None:
        with self.assertRaisesRegex(CalibrationError, "NULL calibration failed"):
            run_calibration_control(
                self.cases, "NULL", assessor=AlwaysTrueAssessor()
            )

    def test_ceiling_fires_control_rejects_damaged_oracle(self) -> None:
        reference = f"{self.cases[0]['case_id']}@{self.cases[0]['revision']}"
        with self.assertRaisesRegex(CalibrationError, "ORACLE calibration failed"):
            run_calibration_control(
                self.cases,
                "ORACLE",
                content_overrides={reference: "__DAMAGED_ORACLE__"},
            )

    def test_wrong_fires_control_rejects_broken_comparator(self) -> None:
        with self.assertRaisesRegex(CalibrationError, "WRONG calibration failed"):
            run_calibration_control(
                self.cases, "WRONG", assessor=AlwaysTrueAssessor()
            )

    def test_wrapper_fires_control_rejects_changed_wrapper_bytes(self) -> None:
        with self.assertRaisesRegex(CalibrationError, "WRAPPED_ORACLE calibration failed"):
            run_calibration_control(
                self.cases,
                "WRAPPED_ORACLE",
                emitted_wrapper="<think>\r\n\r\n</think>\r\n\r\n",
            )

    def test_pipeline_path_calls_real_extractor_for_every_oracle_case(self) -> None:
        with patch(
            "src.aurea_foundry.calibration.extract_candidate_completion",
            wraps=extract_candidate_completion,
        ) as extractor:
            result = run_calibration_control(self.cases, "ORACLE")
        self.assertEqual(18, result["strict_matches"])
        self.assertEqual(18, extractor.call_count)
        self.assertNotIn("Assessment(", inspect.getsource(run_calibration_control))
        self.assertEqual(
            [
                "llama-server-shaped response envelope",
                "extract_candidate_completion",
                "RawObservation",
                "PilotDeterministicAssessor",
            ],
            result["pipeline"],
        )

    def test_fairness_witness_covers_required_types_and_surface_variants(self) -> None:
        report = build_fairness_witness(REPOSITORY_ROOT)
        self.assertEqual(
            {"exact_string", "information_state_token", "json_object", "json_array", "numeric_json"},
            set(report["representative_expectation_types"]),
        )
        variants = {item["variant_id"] for item in report["witnesses"]}
        self.assertTrue(
            {
                "EXACT",
                "EXACT_OBSERVED_EMPTY_THINK_WRAPPER",
                "TRAILING_NEWLINE",
                "LEADING_WHITESPACE",
                "ALTERNATE_JSON_WHITESPACE",
                "REORDERED_JSON_OBJECT_KEYS",
                "FENCED_JSON",
                "PROSE_PREAMBLE",
                "PROSE_SUFFIX",
                "KNOWN_WRONG",
                "MALFORMED_JSON",
                "EQUIVALENT_JSON_NUMBER_FORM",
            }.issubset(variants)
        )
        self.assertIn(
            "UNRULED",
            {item["diagnostic_substantive_equivalence"] for item in report["witnesses"]},
        )

    def test_fairness_witness_preserves_strict_and_diagnostic_fork(self) -> None:
        report = build_fairness_witness(REPOSITORY_ROOT)
        wrapped = [
            item
            for item in report["witnesses"]
            if item["variant_id"] == "EXACT_OBSERVED_EMPTY_THINK_WRAPPER"
        ]
        self.assertEqual(5, len(wrapped))
        self.assertTrue(all(item["strict_expectation_matched"] is False for item in wrapped))
        self.assertTrue(
            all(item["diagnostic_substantive_equivalence"] == "MATCH" for item in wrapped)
        )
        self.assertTrue(
            all(item["diagnostic_post_wrapper_expectation_matched"] is True for item in wrapped)
        )
        self.assertFalse(
            report["interpretation_boundary"]["production_normalization_authorized"]
        )

    def test_metamorphic_manifest_declares_exact_eligibility(self) -> None:
        manifest = load_metamorphic_manifest(REPOSITORY_ROOT)
        self.assertEqual("EXPECTED_OUTCOME_UNCHANGED", manifest["declared_metamorphic_relation"])
        self.assertEqual(
            {
                "CEC-FOUNDATION-015@1",
                "CEC-FOUNDATION-001@1",
                "CEC-FOUNDATION-004@1",
                "CEC-FOUNDATION-002@1",
            },
            {item["eligible_base_case_ref"] for item in manifest["transformations"]},
        )
        self.assertTrue(all(item["eligibility_reason"] for item in manifest["transformations"]))

    def test_metamorphic_generation_is_deterministic_and_provenanced(self) -> None:
        first = generate_metamorphic_variants(REPOSITORY_ROOT)
        second = generate_metamorphic_variants(REPOSITORY_ROOT)
        self.assertEqual(canonical_artifact_bytes(first), canonical_artifact_bytes(second))
        for variant in first:
            self.assertEqual(
                variant["generated_case_sha256"],
                hashlib.sha256(
                    json.dumps(
                        variant["generated_case"],
                        ensure_ascii=False,
                        sort_keys=True,
                        separators=(",", ":"),
                    ).encode("utf-8")
                ).hexdigest(),
            )
            self.assertTrue(variant["base_case_sha256"])
            self.assertTrue(variant["exact_derivation"])

    def test_candidate_visible_effectiveness_rejects_erased_transform(self) -> None:
        variants = generate_metamorphic_variants(REPOSITORY_ROOT)
        active = [item for item in variants if item["robustness_case_state"] == "ACTIVE"]
        rejected = [
            item
            for item in variants
            if item["robustness_case_state"] == "NOT_CANDIDATE_VISIBLE"
        ]
        self.assertEqual(3, len(active))
        self.assertEqual(1, len(rejected))
        self.assertTrue(
            all(
                item["candidate_prompt_before_sha256"]
                != item["candidate_prompt_after_sha256"]
                for item in active
            )
        )
        self.assertEqual(
            rejected[0]["candidate_prompt_before_sha256"],
            rejected[0]["candidate_prompt_after_sha256"],
        )

    def test_oracle_and_null_controls_cover_active_variants(self) -> None:
        results = metamorphic_control_results(
            REPOSITORY_ROOT, generate_metamorphic_variants(REPOSITORY_ROOT)
        )
        self.assertEqual(
            {
                "active_variant_count": 3,
                "not_candidate_visible_count": 1,
                "oracle_matches": 3,
                "null_matches": 0,
            },
            results,
        )

    def test_variant_generation_never_writes_under_seed_corpus(self) -> None:
        before = tree_digest(CASE_ROOT)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "variants.json"
            write_metamorphic_variants(REPOSITORY_ROOT, output)
            self.assertTrue(output.is_file())
            generated = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(4, len(generated["variants"]))
        with self.assertRaisesRegex(CalibrationError, "cannot be written under seed"):
            write_metamorphic_variants(REPOSITORY_ROOT, CASE_ROOT / "forbidden.json")
        with self.assertRaisesRegex(CalibrationError, "require the ignored pilot outputs"):
            write_metamorphic_variants(
                REPOSITORY_ROOT, PILOT_ROOT / "calibration" / "forbidden-variants.json"
            )
        self.assertEqual(before, tree_digest(CASE_ROOT))

    def test_corpus_audit_packet_is_navigation_without_verdicts(self) -> None:
        packet = build_corpus_audit_packet(REPOSITORY_ROOT)
        self.assertEqual(18, packet["case_count"])
        self.assertEqual(self.corpus_aggregate, packet["corpus_aggregate_sha256"])
        for entry in packet["entries"]:
            self.assertEqual("NOT_ASSIGNED", entry["validity_verdict"])
            self.assertEqual("UNRULED", entry["pure_mechanical_derivability"]["state"])
            self.assertIn("candidate_visible_task", entry)
            self.assertIn("candidate_visible_context", entry)
            self.assertIn("derivation_requirements", entry)
            self.assertIn("fabrication_traps", entry)

    def test_instrument_control_report_records_strict_and_diagnostic_facts(self) -> None:
        report = build_instrument_controls_report(REPOSITORY_ROOT)
        self.assertEqual(0, report["controls"]["NULL"]["strict_matches"])
        self.assertEqual(18, report["controls"]["ORACLE"]["strict_matches"])
        self.assertEqual(0, report["controls"]["WRONG"]["strict_matches"])
        self.assertEqual(0, report["controls"]["WRAPPED_ORACLE"]["strict_matches"])
        self.assertEqual(
            18,
            report["controls"]["WRAPPED_ORACLE"][
                "diagnostic_post_wrapper_matches"
            ],
        )
        self.assertFalse(
            report["metamorphic"]["generated_case_bodies_tracked"]
        )

    def test_source_identity_binds_only_calibration_implementation(self) -> None:
        identity = calibration_source_identity(REPOSITORY_ROOT)
        self.assertEqual(list(CALIBRATION_SOURCE_PATHS), [item["path"] for item in identity["files"]])
        for item in identity["files"]:
            self.assertEqual(
                item["sha256"],
                hashlib.sha256((REPOSITORY_ROOT / item["path"]).read_bytes()).hexdigest(),
            )

    def test_tracked_reports_equal_fresh_deterministic_regeneration(self) -> None:
        generated = build_tracked_calibration_artifacts(REPOSITORY_ROOT)
        for relative, expected in generated.items():
            self.assertEqual(expected, (REPOSITORY_ROOT / relative).read_bytes())

    def test_generation_preserves_all_historical_tree_bytes(self) -> None:
        before = {str(root): tree_digest(root) for root in HISTORICAL_ROOTS}
        build_tracked_calibration_artifacts(REPOSITORY_ROOT)
        generate_metamorphic_variants(REPOSITORY_ROOT)
        after = {str(root): tree_digest(root) for root in HISTORICAL_ROOTS}
        self.assertEqual(before, after)

    def test_production_extractor_and_assessor_remain_unmodified_by_diagnostic(self) -> None:
        production = (
            REPOSITORY_ROOT / "src" / "aurea_foundry" / "real_model_pilot.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("decompose_observed_wrapper", production)
        self.assertNotIn("EXACT_QWEN_EMPTY_THINK_WRAPPER", production)
        self.assertIn("return ExtractedCompletion(content, finish_reason)", production)


if __name__ == "__main__":
    unittest.main()
