"""Controls for the M5-gamma-2c assessment-block key vocabulary.

Gamma-2b closed the VALUE vocabulary: an unrecognized wrapper-normalization
value refuses at load. The `assessment` block's KEYS remained open, so a frozen
protocol could still appear to declare an assessment behaviour under a
misspelled or novel key and have it silently dropped -- the last remaining
silently-dropped-declaration path, deferred out of gamma-2b and authorized as
gamma-2c by the ninety-fourth manifest entry.

These controls prove four things:

1. A misspelled or unknown key in the assessment block REFUSES AT LOAD, and
   the refusal names the offending key(s).
2. The refusal is non-vacuous: the identical document with only the offending
   key removed validates, so the refusal comes from the key and nothing else.
3. A valid block still loads -- the accepted v1.5 document exactly as frozen,
   and the same document carrying all three extensions at their supported
   values.
4. The vocabulary constant and the validator agree: every extension key the
   code reads is a member, so the guard cannot silently orphan a real seam.

No model is loaded and no server is started.
"""

from __future__ import annotations

import copy
import unittest
from pathlib import Path

from src.aurea_foundry.real_model_pilot import (
    ASSESSMENT_BLOCK_KEYS,
    FABRICATION_TRAP_ASSESSMENT_MODE,
    SUBCLAIM_RECORDING_MODE,
    WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK,
    PilotProtocolError,
    load_frozen_protocol,
    protocol_assessment_extensions,
    validate_protocol_structure,
)

ROOT = Path(__file__).resolve().parents[1]


class AssessmentKeyVocabularyRefusalTests(unittest.TestCase):
    """Unknown assessment keys must refuse at load, never drop silently."""

    def setUp(self) -> None:
        self.data = copy.deepcopy(load_frozen_protocol(ROOT).data)

    def test_misspelled_extension_key_is_refused(self) -> None:
        """The near-miss spelling of a real extension cannot slip through."""

        self.data["assessment"]["wraper_normalization"] = (
            WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK
        )
        with self.assertRaises(PilotProtocolError) as raised:
            validate_protocol_structure(self.data)
        self.assertIn("unrecognized assessment key", str(raised.exception))
        self.assertIn("wraper_normalization", str(raised.exception))

    def test_pluralized_extension_key_is_refused(self) -> None:
        self.data["assessment"]["subclaim_recordings"] = SUBCLAIM_RECORDING_MODE
        with self.assertRaises(PilotProtocolError) as raised:
            validate_protocol_structure(self.data)
        self.assertIn("subclaim_recordings", str(raised.exception))

    def test_novel_key_is_refused_and_named(self) -> None:
        """A key nobody has ever defined refuses the same way."""

        self.data["assessment"]["semantic_equivalence"] = "PERMISSIVE"
        with self.assertRaises(PilotProtocolError) as raised:
            validate_protocol_structure(self.data)
        self.assertIn("semantic_equivalence", str(raised.exception))

    def test_multiple_unknown_keys_are_all_named(self) -> None:
        self.data["assessment"]["wraper_normalization"] = "NONE"
        self.data["assessment"]["novel_key"] = True
        with self.assertRaises(PilotProtocolError) as raised:
            validate_protocol_structure(self.data)
        message = str(raised.exception)
        self.assertIn("novel_key", message)
        self.assertIn("wraper_normalization", message)

    def test_refusal_is_non_vacuous(self) -> None:
        """The same document minus only the offending key validates.

        This proves the refusal comes from the unknown key and from nothing
        else in the mutated document.
        """

        self.data["assessment"]["wraper_normalization"] = "NONE"
        with self.assertRaises(PilotProtocolError):
            validate_protocol_structure(self.data)
        del self.data["assessment"]["wraper_normalization"]
        validate_protocol_structure(self.data)


class AssessmentKeyVocabularyAcceptanceTests(unittest.TestCase):
    """The closed vocabulary admits everything it is supposed to admit."""

    def setUp(self) -> None:
        self.data = copy.deepcopy(load_frozen_protocol(ROOT).data)

    def test_accepted_v15_document_validates_unchanged(self) -> None:
        """Era honesty at the load seam: the frozen document's keys are all
        members of the vocabulary, so v1.5 loads exactly as before."""

        validate_protocol_structure(self.data)
        self.assertTrue(
            set(self.data["assessment"]) <= ASSESSMENT_BLOCK_KEYS,
            "the accepted v1.5 assessment keys must all be vocabulary members",
        )

    def test_all_three_extensions_at_supported_values_validate(self) -> None:
        self.data["assessment"]["subclaim_recording"] = SUBCLAIM_RECORDING_MODE
        self.data["assessment"]["fabrication_trap_assessment"] = (
            FABRICATION_TRAP_ASSESSMENT_MODE
        )
        self.data["assessment"]["wrapper_normalization"] = (
            WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK
        )
        validate_protocol_structure(self.data)

    def test_membership_is_subset_not_requirement(self) -> None:
        """Omitting an optional descriptive key must not refuse: the
        vocabulary bounds what may appear, never what must appear."""

        del self.data["assessment"]["declared_limitation"]
        validate_protocol_structure(self.data)


class VocabularyAndReaderAgreementTests(unittest.TestCase):
    """The guard cannot orphan a seam the extension reader actually uses."""

    def test_every_extension_the_reader_returns_is_a_vocabulary_member(self) -> None:
        protocol = load_frozen_protocol(ROOT)
        extension_keys = set(protocol_assessment_extensions(protocol))
        self.assertTrue(
            extension_keys <= ASSESSMENT_BLOCK_KEYS,
            "an extension read by the code but absent from the vocabulary "
            "would be refused at load the moment a protocol declared it",
        )

    def test_vocabulary_is_exactly_the_documented_seven(self) -> None:
        """A silent widening of the vocabulary is itself a change worth a
        failing test: the set is frozen at the seven documented members."""

        self.assertEqual(
            ASSESSMENT_BLOCK_KEYS,
            {
                "judge",
                "case_assessors",
                "non_present_contract",
                "declared_limitation",
                "subclaim_recording",
                "fabrication_trap_assessment",
                "wrapper_normalization",
            },
        )


if __name__ == "__main__":
    unittest.main()
