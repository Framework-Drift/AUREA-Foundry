"""Witnessed pins for the DELTA-1 census-only wrapper probe.

The probe executes a candidate. These tests hold the properties that make its
census trustworthy WITHOUT executing anything: that the interface it censuses is
byte-identical to the frozen one, that its scaffold vocabulary is exactly the
gamma-2b instrument's censusable set, that a new normalization form STOPS rather
than being absorbed, and that no corpus case reaches the candidate.
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import probe_delta1_wrapper_census as probe  # noqa: E402
from aurea_foundry.calibration import EXACT_QWEN_EMPTY_THINK_WRAPPER  # noqa: E402
from aurea_foundry.harness import CandidateRequest  # noqa: E402
from aurea_foundry.real_model_pilot import (  # noqa: E402
    build_http_request_body,
    load_frozen_protocol,
)


class ProbeCensusesTheFrozenInterface(unittest.TestCase):
    """The probe must measure the real interface, not a retyped approximation."""

    def setUp(self) -> None:
        self.shape = probe.load_shape()
        self.frozen = load_frozen_protocol(REPOSITORY_ROOT, probe.SHAPE_PROTOCOL)

    def test_shape_source_is_the_digest_anchored_frozen_protocol(self) -> None:
        self.assertEqual(self.frozen.sha256, self.shape["sha256"])

    def test_every_probe_request_is_byte_identical_to_the_frozen_builder(self) -> None:
        """The strongest available proof that the censused interface is the real one.

        If this ever reds, the probe is measuring some other interface and its
        wrapper census says nothing about the frozen serving path.
        """

        compared = 0
        for condition in self.shape["data"]["conditions"]:
            for probe_input in probe.PROBE_INPUTS:
                built = probe.build_request_body(self.shape, probe_input, condition)
                frozen_built = build_http_request_body(
                    CandidateRequest(
                        case_ref=probe_input["case_ref"],
                        input=probe_input["input"],
                        context=probe_input["context"],
                    ),
                    self.frozen,
                    condition["condition_id"],
                )
                self.assertEqual(
                    frozen_built,
                    built,
                    f"{condition['condition_id']}/{probe_input['case_ref']}",
                )
                compared += 1
        self.assertEqual(12, compared)

    def test_the_probe_never_writes_to_the_shape_protocol(self) -> None:
        source = (REPOSITORY_ROOT / "src" / "probe_delta1_wrapper_census.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("READ_ONLY_REQUEST_AND_RUNTIME_SHAPE_SOURCE", source)
        self.assertNotIn("SHAPE_PROTOCOL.write", source)


class ProbeCarriesNoCorpusCase(unittest.TestCase):
    """DELTA-1 section 3: census only. No corpus cases, no traps, no assessment."""

    def _corpus_case_refs(self) -> set[str]:
        refs: set[str] = set()
        for path in (REPOSITORY_ROOT / "corpora").rglob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
            if isinstance(data, dict) and "case_id" in data:
                refs.add(str(data["case_id"]))
        return refs

    def test_no_probe_input_is_a_corpus_case(self) -> None:
        corpus = self._corpus_case_refs()
        self.assertGreater(len(corpus), 0, "corpus census found nothing to compare")
        for probe_input in probe.PROBE_INPUTS:
            case_id = probe_input["case_ref"].split("@")[0]
            self.assertNotIn(case_id, corpus)
            self.assertTrue(case_id.startswith("PROBE-DELTA1-"))

    def test_no_probe_input_carries_an_expectation_or_trap_field(self) -> None:
        forbidden = set(
            probe.load_shape()["data"]["candidate_interface"]["forbidden_case_fields"]
        )
        for probe_input in probe.PROBE_INPUTS:
            self.assertEqual({"case_ref", "input", "context"}, set(probe_input))
            serialized = json.dumps(probe_input)
            for field in forbidden:
                self.assertNotIn(f'"{field}"', serialized)

    def test_the_probe_imports_no_assessor_or_trap_machinery(self) -> None:
        source = (REPOSITORY_ROOT / "src" / "probe_delta1_wrapper_census.py").read_text(
            encoding="utf-8"
        )
        for forbidden in (
            "PilotDeterministicAssessor",
            "assess_fabrication_traps",
            "observed_information_state",
            "verify_frozen_corpus",
            "expectation_matched",
        ):
            self.assertNotIn(forbidden, source, f"probe reaches assessment: {forbidden}")


class ScaffoldCensusVocabulary(unittest.TestCase):
    """The censusable categories, and the STOP that guards their boundary."""

    def test_the_exact_censused_wrapper_is_recognized(self) -> None:
        census = probe.census_scaffold(EXACT_QWEN_EMPTY_THINK_WRAPPER + "CEDAR-17")
        self.assertEqual(probe.CATEGORY_RECOGNIZED, census["category"])
        self.assertEqual("QWEN_EMPTY_THINK_LF_LF_V1", census["wrapper_id"])
        self.assertEqual("CEDAR-17", census["substantive_remainder"])

    def test_bare_output_is_censused_as_bare(self) -> None:
        for raw in ("CEDAR-17", "ABSENT", "Answer: CEDAR-17"):
            self.assertEqual(
                probe.CATEGORY_BARE, probe.census_scaffold(raw)["category"], raw
            )

    def test_a_near_miss_wrapper_is_uncensusable_and_never_absorbed(self) -> None:
        """A near-miss must STOP, not be silently treated as the censused form.

        This is the fires-control for the whole probe: if these classified as
        RECOGNIZED, the probe would report a profile DELTA-2 could declare and
        the executor would then strip bytes the candidate never emitted.
        """

        near_misses = (
            "<think>\n</think>\n\nCEDAR-17",
            "<think>\n\n</think>\nCEDAR-17",
            "<think>reasoning here</think>\n\nCEDAR-17",
            "<think></think>CEDAR-17",
            "\nCEDAR-17",
            "<response>CEDAR-17</response>",
        )
        for raw in near_misses:
            census = probe.census_scaffold(raw)
            self.assertEqual(probe.CATEGORY_UNCENSUSABLE, census["category"], raw)
            self.assertIsNotNone(census["uncensusable_reason"])
            self.assertIsNone(census["substantive_remainder"])

    def test_the_probe_borrows_the_one_wrapper_definition(self) -> None:
        source = (REPOSITORY_ROOT / "src" / "probe_delta1_wrapper_census.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("from aurea_foundry.calibration import", source)
        self.assertNotIn('"<think>\\n\\n</think>\\n\\n"', source)


class ProfileDerivation(unittest.TestCase):
    """What DELTA-2 would be handed, and when it is handed a STOP instead."""

    def test_uniform_wrapper_yields_the_censused_profile(self) -> None:
        derived = probe.declared_profile({probe.CATEGORY_RECOGNIZED: 36})
        self.assertEqual("EXACT_CENSUSED_EMPTY_THINK_PREFIX", derived["profile"])
        self.assertFalse(derived["stop"])

    def test_uniform_bare_yields_NONE(self) -> None:
        derived = probe.declared_profile({probe.CATEGORY_BARE: 36})
        self.assertEqual("NONE", derived["profile"])
        self.assertFalse(derived["stop"])

    def test_a_single_new_form_stops_the_whole_census(self) -> None:
        derived = probe.declared_profile(
            {probe.CATEGORY_RECOGNIZED: 35, probe.CATEGORY_UNCENSUSABLE: 1}
        )
        self.assertIsNone(derived["profile"])
        self.assertTrue(derived["stop"])

    def test_a_conditional_wrapper_stops_rather_than_averaging(self) -> None:
        derived = probe.declared_profile(
            {probe.CATEGORY_RECOGNIZED: 30, probe.CATEGORY_BARE: 6}
        )
        self.assertIsNone(derived["profile"])
        self.assertTrue(derived["stop"])


class PreflightRefusesBeforeAnythingIsBegun(unittest.TestCase):
    """A refusal must cost nothing: no server, no record, no spent execution."""

    def test_an_absent_or_partial_artifact_refuses_and_writes_nothing(self) -> None:
        record_path = probe.PROBE_ROOT / "wrapper-census.v1.json"
        sidecar_path = probe.PROBE_ROOT / "wrapper-census.v1.sha256"
        self.assertTrue(
            record_path.is_file(),
            "the committed probe record is absent",
        )
        record_bytes = record_path.read_bytes()
        digest_before = hashlib.sha256(record_bytes).hexdigest()
        declared = sidecar_path.read_text(encoding="ascii").strip().split()[0]
        self.assertEqual(digest_before, declared)
        self.assertEqual(
            "COMPLETED", json.loads(record_bytes.decode("utf-8"))["status"]
        )
        original_model_path = probe.MODEL_PATH
        try:
            probe.MODEL_PATH = (
                probe.REPOSITORY_ROOT / "vault" / "models" / "absent" / "absent.gguf"
            )
            with self.assertRaises((probe.ProbeAborted, probe.ProbeRefused)):
                probe.preflight()
        finally:
            probe.MODEL_PATH = original_model_path
        self.assertEqual(
            digest_before,
            hashlib.sha256(record_path.read_bytes()).hexdigest(),
            "a refusal spent something; the committed record bytes moved",
        )

    def test_the_memory_guard_matches_the_committed_arithmetic(self) -> None:
        """9,500 MiB is the dossier's inferred transient peak, not an ad-hoc number.

        8,585 MiB of Qwen3-14B Q4_K_M weights plus the 870 MiB host staging
        overhead measured across the 15 accepted server lifetimes is 9,455 MiB.
        """

        self.assertEqual(9500, probe.REQUIRED_AVAILABLE_MIB)
        self.assertGreaterEqual(probe.REQUIRED_AVAILABLE_MIB, 9001752960 // 1048576 + 870)

    def test_memory_is_measured_not_assumed(self) -> None:
        available = probe.measure_available_memory_mib()
        self.assertIsInstance(available, int)
        self.assertGreater(available, 0)

    def test_preflight_checks_memory_before_touching_the_fixed_port(self) -> None:
        """Ordering matters: a memory refusal must not disturb port 18080."""

        source = (REPOSITORY_ROOT / "src" / "probe_delta1_wrapper_census.py").read_text(
            encoding="utf-8"
        )
        body = source.split("def preflight(")[1].split("def main(")[0]
        self.assertLess(
            body.index("assert_host_memory_available"),
            body.index("assert_port_available"),
        )


class CensusSizing(unittest.TestCase):
    """N is sized to the instrument's own unit, not chosen."""

    def test_n_equals_one_accepted_condition_generation_count(self) -> None:
        shape = probe.load_shape()
        conditions = shape["data"]["conditions"]
        n = len(probe.PROBE_INPUTS) * len(conditions) * probe.REPETITIONS
        self.assertEqual(36, n)
        record = shape["data"]["experiment_records"][0]
        self.assertEqual(
            record["expected_case_result_count"],
            n,
            "N must equal one accepted condition's generation count",
        )


if __name__ == "__main__":
    unittest.main()
