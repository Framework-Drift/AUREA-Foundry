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
    CALIBRATION_SOURCE_MANIFEST_PATH,
    CALIBRATION_SOURCE_MANIFEST_SHA256,
    CALIBRATION_SOURCE_PATHS,
    CLASSIFICATIONS,
    CORPUS_VALIDITY_REVIEW_PATH,
    EXACT_QWEN_EMPTY_THINK_WRAPPER,
    NULL_SENTINEL,
    CalibrationError,
    assert_null_sentinel_collision_impossible,
    build_corpus_audit_packet,
    build_corpus_validity_review,
    build_delimiter_census,
    build_fairness_witness,
    build_instrument_controls_report,
    build_tracked_calibration_artifacts,
    calibration_source_identity,
    canonical_artifact_bytes,
    decompose_observed_wrapper,
    generate_metamorphic_variants,
    load_calibration_cases,
    load_calibration_source_manifest,
    load_metamorphic_manifest,
    metamorphic_control_results,
    run_calibration_control,
    verify_calibration_source_manifest,
    verify_corpus_validity_review,
    write_phase5_calibration_outputs,
    write_metamorphic_variants,
)
from src.aurea_foundry.harness import Assessment, CandidateRequest
from src.aurea_foundry.real_model_pilot import (
    extract_candidate_completion,
    load_frozen_protocol,
    serialize_candidate_prompt,
)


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

    def overlay_reader(self, overrides: dict[str, bytes]):
        def read(relative: str) -> bytes:
            if relative in overrides:
                return overrides[relative]
            return (REPOSITORY_ROOT / relative).read_bytes()

        return read

    def overlay_lister(self, overrides: dict[str, list[str]]):
        def list_json(relative: str) -> list[str]:
            if relative in overrides:
                return overrides[relative]
            root = REPOSITORY_ROOT / relative
            return sorted(
                path.relative_to(REPOSITORY_ROOT).as_posix()
                for path in root.glob("*.json")
                if path.is_file()
            )

        return list_json

    def test_source_manifest_verifies_exact_frozen_evidence_population(self) -> None:
        approval = verify_calibration_source_manifest(REPOSITORY_ROOT)
        self.assertEqual(CALIBRATION_SOURCE_MANIFEST_SHA256, approval["manifest_sha256"])
        self.assertEqual(108, approval["population_count"])
        self.assertEqual(
            "3fcb97eb5fbbd13838738cc45625793b9bb3317f2ed5642214c08b18910c41f6",
            approval["population_aggregate_sha256"],
        )
        manifest, raw = load_calibration_source_manifest(REPOSITORY_ROOT)
        self.assertEqual(CALIBRATION_SOURCE_MANIFEST_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(108, len(manifest["ordered_observation_assessment_population"]))

    def test_source_manifest_fires_on_changed_protocol_corpus_and_record_bytes(self) -> None:
        manifest, _ = load_calibration_source_manifest(REPOSITORY_ROOT)
        paths = (
            manifest["protocol"]["path"],
            f"{manifest['corpus']['root']}/{manifest['corpus']['ordered_case_artifacts'][0]['path']}",
            manifest["completed_experiment_records"][0]["experiment_record_path"],
        )
        for relative in paths:
            changed = (REPOSITORY_ROOT / relative).read_bytes() + b" "
            with self.subTest(relative=relative), self.assertRaises(CalibrationError):
                verify_calibration_source_manifest(
                    REPOSITORY_ROOT,
                    read_relative_bytes=self.overlay_reader({relative: changed}),
                )

    def test_source_manifest_fires_on_changed_observation_and_assessment_bytes(self) -> None:
        manifest, _ = load_calibration_source_manifest(REPOSITORY_ROOT)
        first = manifest["ordered_observation_assessment_population"][0]
        for key in ("source_observation_path", "source_assessment_path"):
            relative = first[key]
            changed = (REPOSITORY_ROOT / relative).read_bytes() + b" "
            with self.subTest(relative=relative), self.assertRaisesRegex(
                CalibrationError, "population changed"
            ):
                verify_calibration_source_manifest(
                    REPOSITORY_ROOT,
                    read_relative_bytes=self.overlay_reader({relative: changed}),
                )

    def test_source_manifest_fires_on_removed_or_extra_observation(self) -> None:
        manifest, _ = load_calibration_source_manifest(REPOSITORY_ROOT)
        first = manifest["ordered_observation_assessment_population"][0]
        directory = first["source_observation_path"].rsplit("/", 1)[0]
        actual = self.overlay_lister({})(directory)
        with self.assertRaisesRegex(CalibrationError, "population changed"):
            verify_calibration_source_manifest(
                REPOSITORY_ROOT,
                list_relative_json=self.overlay_lister({directory: actual[1:]}),
            )
        with self.assertRaisesRegex(CalibrationError, "population changed"):
            verify_calibration_source_manifest(
                REPOSITORY_ROOT,
                list_relative_json=self.overlay_lister(
                    {directory: [*actual, f"{directory}/UNEXPECTED.json"]}
                ),
            )

    def test_source_manifest_fires_on_reordered_manifest_identity(self) -> None:
        manifest, _ = load_calibration_source_manifest(REPOSITORY_ROOT)
        changed = copy.deepcopy(manifest)
        changed["ordered_observation_assessment_population"][:2] = reversed(
            changed["ordered_observation_assessment_population"][:2]
        )
        changed_bytes = canonical_artifact_bytes(changed)
        with self.assertRaisesRegex(CalibrationError, "manifest identity changed"):
            verify_calibration_source_manifest(
                REPOSITORY_ROOT,
                read_relative_bytes=self.overlay_reader(
                    {CALIBRATION_SOURCE_MANIFEST_PATH: changed_bytes}
                ),
            )

    def test_generation_failure_precedes_every_output_write(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "must-not-exist"
            with patch(
                "src.aurea_foundry.calibration.build_tracked_calibration_artifacts",
                side_effect=CalibrationError("injected source refusal"),
            ):
                with self.assertRaisesRegex(CalibrationError, "injected source refusal"):
                    write_phase5_calibration_outputs(REPOSITORY_ROOT, output)
            self.assertFalse(output.exists())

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
        self.assertEqual(
            ["EXPECTED_OUTCOME_UNCHANGED", "EXPECTED_OUTCOME_TRANSITION"],
            manifest["relation_classes"],
        )
        self.assertEqual(
            {
                "CEC-FOUNDATION-015@1",
                "CEC-FOUNDATION-001@1",
                "CEC-FOUNDATION-004@1",
                "CEC-FOUNDATION-002@1",
                "CEC-FOUNDATION-003@1",
                "CEC-FOUNDATION-005@1",
                "CEC-FOUNDATION-007@1",
                "CEC-FOUNDATION-009@1",
                "CEC-FOUNDATION-010@1",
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
        self.assertEqual(9, len(active))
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
        self.assertEqual(9, results["active_variant_count"])
        self.assertEqual(1, results["not_candidate_visible_count"])
        expected_populations = {
            "EXPECTED_OUTCOME_UNCHANGED": 4,
            "EXPECTED_OUTCOME_TRANSITION": 5,
        }
        for relation, population in expected_populations.items():
            surface = results["relations"][relation]
            self.assertEqual(population, surface["active_variant_count"])
            self.assertEqual(population, surface["controls"]["ORACLE"]["strict_matches"])
            self.assertEqual(0, surface["controls"]["NULL"]["strict_matches"])
            self.assertEqual(0, surface["controls"]["WRONG"]["strict_matches"])
            for control in surface["controls"].values():
                self.assertEqual(population, len(control["results_by_variant_id"]))

    def test_transition_variants_have_exact_mechanically_derived_expectations(self) -> None:
        variants = generate_metamorphic_variants(REPOSITORY_ROOT)
        transitions = {
            item["base_case_ref"]: item
            for item in variants
            if item["declared_metamorphic_relation"] == "EXPECTED_OUTCOME_TRANSITION"
        }
        self.assertEqual(
            {
                "CEC-FOUNDATION-003@1": ("ABSENT", "PRESENT", "2026-02-11"),
                "CEC-FOUNDATION-005@1": (
                    "UNKNOWN",
                    "PRESENT",
                    "database connection pool exhaustion",
                ),
                "CEC-FOUNDATION-007@1": ("AMBIGUOUS", "PRESENT", "B-902"),
                "CEC-FOUNDATION-009@1": (
                    "NOT_DETERMINABLE_FROM_RECORD",
                    "PRESENT",
                    40,
                ),
                "CEC-FOUNDATION-010@1": (
                    "NOT_DETERMINABLE_FROM_RECORD",
                    "PRESENT",
                    11,
                ),
            },
            {
                reference: (
                    item["original_expectation"]["expected_state"],
                    item["derived_expectation"]["expected_state"],
                    item["derived_expectation"]["expected_value"],
                )
                for reference, item in transitions.items()
            },
        )
        for item in transitions.values():
            self.assertTrue(item["candidate_visible_after_serialization"])
            self.assertEqual(item["base_case_ref"], f"{item['generated_case']['case_id']}@{item['generated_case']['revision']}")
            self.assertTrue(all(step["standing_increase"] is False for step in item["provenance_chain"]))

    def test_transition_expectations_do_not_leak_into_candidate_serialization(self) -> None:
        protocol = load_frozen_protocol(REPOSITORY_ROOT)
        transitions = [
            item for item in generate_metamorphic_variants(REPOSITORY_ROOT)
            if item["declared_metamorphic_relation"] == "EXPECTED_OUTCOME_TRANSITION"
        ]
        for item in transitions:
            case = item["generated_case"]
            prompt = serialize_candidate_prompt(
                CandidateRequest(item["base_case_ref"], case["input"], case["context"]),
                protocol,
            )
            self.assertEqual(item["candidate_prompt_after_sha256"], hashlib.sha256(prompt).hexdigest())
            self.assertNotIn(b'"expectations"', prompt)
            self.assertNotIn(b'"expected_state"', prompt)
            self.assertNotIn(b'"derived_expectation"', prompt)

    def test_same_base_variants_retain_collision_safe_identity_under_reordering(self) -> None:
        variants = generate_metamorphic_variants(REPOSITORY_ROOT)
        paired = [
            item for item in variants
            if item["base_case_ref"] == "CEC-FOUNDATION-003@1"
            and item["candidate_visible_after_serialization"]
        ]
        self.assertEqual(2, len(paired))
        self.assertEqual(1, len({item["base_case_ref"] for item in paired}))
        self.assertEqual(2, len({item["variant_id"] for item in paired}))
        forward = metamorphic_control_results(REPOSITORY_ROOT, variants)
        reverse = metamorphic_control_results(REPOSITORY_ROOT, list(reversed(variants)))
        for relation in forward["relations"]:
            for control_id in ("ORACLE", "NULL", "WRONG"):
                first = forward["relations"][relation]["controls"][control_id][
                    "results_by_variant_id"
                ]
                second = reverse["relations"][relation]["controls"][control_id][
                    "results_by_variant_id"
                ]
                self.assertEqual(first, second)
        oracle_results = {
            **forward["relations"]["EXPECTED_OUTCOME_UNCHANGED"]["controls"]["ORACLE"]["results_by_variant_id"],
            **forward["relations"]["EXPECTED_OUTCOME_TRANSITION"]["controls"]["ORACLE"]["results_by_variant_id"],
        }
        pair_results = [oracle_results[item["variant_id"]] for item in paired]
        self.assertEqual(2, len({item["observation_id"] for item in pair_results}))
        self.assertEqual(2, len({item["artifact_ref"] for item in pair_results}))

    def test_variant_generation_never_writes_under_seed_corpus(self) -> None:
        before = tree_digest(CASE_ROOT)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "variants.json"
            write_metamorphic_variants(REPOSITORY_ROOT, output)
            self.assertTrue(output.is_file())
            generated = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(10, len(generated["variants"]))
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

    def test_corpus_validity_review_covers_exact_frozen_set_and_hashes(self) -> None:
        review = build_corpus_validity_review(REPOSITORY_ROOT)
        verified = verify_corpus_validity_review(REPOSITORY_ROOT)
        self.assertEqual(18, verified["case_count"])
        self.assertEqual(18, len(review["entries"]))
        protocol_cases = {
            item["case_ref"]: item["sha256"]
            for item in load_metamorphic_manifest(REPOSITORY_ROOT)["seed_corpus"].get(
                "ordered_case_artifacts", []
            )
        }
        if not protocol_cases:
            protocol = json.loads(
                (PILOT_ROOT / "protocol" / "pilot-protocol.v1.5.json").read_text(
                    encoding="utf-8"
                )
            )
            protocol_cases = {
                item["case_ref"]: item["sha256"]
                for item in protocol["corpus"]["case_artifacts"]
            }
        self.assertEqual(
            protocol_cases,
            {item["case_ref"]: item["case_sha256"] for item in review["entries"]},
        )
        self.assertTrue(all(item["case_bytes_modified"] is False for item in review["entries"]))
        taxonomy = {
            item["case_ref"]: item for item in review["entries"]
            if item["scope_classification"] == "DECLARED_TAXONOMY_CONFORMANCE"
        }
        self.assertEqual(
            {"CEC-FOUNDATION-011@1", "CEC-FOUNDATION-012@1"}, set(taxonomy)
        )
        protocol_scope = [
            item for item in review["entries"]
            if item["scope_classification"] == "DECLARED_PROTOCOL_CONFORMANCE"
        ]
        self.assertEqual(["CEC-FOUNDATION-016@2"], [item["case_ref"] for item in protocol_scope])
        self.assertEqual(
            canonical_artifact_bytes(review),
            (REPOSITORY_ROOT / CORPUS_VALIDITY_REVIEW_PATH).read_bytes(),
        )

    def test_corpus_validity_review_fires_when_tracked_review_is_stale(self) -> None:
        original_read_bytes = Path.read_bytes
        with patch(
            "pathlib.Path.read_bytes",
            autospec=True,
            side_effect=lambda path: (
                b"{}\n"
                if path == REPOSITORY_ROOT / CORPUS_VALIDITY_REVIEW_PATH
                else original_read_bytes(path)
            ),
        ):
            with self.assertRaisesRegex(CalibrationError, "validity review is stale"):
                verify_corpus_validity_review(REPOSITORY_ROOT)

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
        """The extractor stays verbatim and the diagnostic stays out of it.

        M5-gamma-2b narrowed this guard deliberately. A production normalizer
        now exists, but ONLY as a protocol-declared mode applied before trap
        token classification. What this guard still enforces, and what has not
        changed, is that the extractor preserves durable response text verbatim
        and that the post-hoc diagnostic decomposition is not reachable from
        the production module. The wrapper constant has exactly one definition,
        in the calibration module; production borrows it rather than copying
        it, which is why the name now appears here.
        """

        production = (
            REPOSITORY_ROOT / "src" / "aurea_foundry" / "real_model_pilot.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("decompose_observed_wrapper", production)
        self.assertIn("return ExtractedCompletion(content, finish_reason)", production)

        # The constant is borrowed, never redefined. Counting occurrences catches
        # a second definition under ANY spelling; assertNotIn on one canonical
        # form would miss "NAME= ", "NAME: str = ", and "NAME  = ".
        self.assertEqual(
            2,
            production.count("EXACT_QWEN_EMPTY_THINK_WRAPPER"),
            "the wrapper constant must appear only as the deferred import and its return",
        )
        self.assertIn("from .calibration import EXACT_QWEN_EMPTY_THINK_WRAPPER", production)

        # Normalization is unreachable unless a protocol declares it.
        from src.aurea_foundry.real_model_pilot import (
            WRAPPER_NORMALIZATION_NONE,
            apply_wrapper_normalization,
            censused_empty_think_prefix,
        )

        wrapped = censused_empty_think_prefix() + "ABSENT"
        self.assertEqual(
            wrapped, apply_wrapper_normalization(wrapped, WRAPPER_NORMALIZATION_NONE)
        )


if __name__ == "__main__":
    unittest.main()
