"""Acceptance-side pins for the two authored DELTA-2 protocol documents.

The guards file (`test_delta2_generator_guards.py`) held the refusal side
before the gate opened. These are the pins it deferred until the product
existed, landing with the freeze commit as the addendum-1 runbook stages
them (`references/delta-2-addendum-1-runbook.md`, step 3): the guarded
loader and the SELF_ROOTED branch on both documents, the build re-deriving
the committed bytes, the one shared aggregate and its bound list, the
extension read-back against the probe record's measured profile, the
cross-link and identity discipline, the corpora at their established
aggregates, the path budget on the authored product, the freeze-once
fires-control, the 14B vault-entry pins, and the graph witness that the
vault commit precedes the freeze commit.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import author_delta2_protocols as generator  # noqa: E402
from aurea_foundry.harness import SchemaCatalog  # noqa: E402
from aurea_foundry.real_model_pilot import (  # noqa: E402
    canonical_json_bytes,
    canonical_promotion_roots,
    enforce_self_rooted_promotion,
    load_frozen_protocol,
    protocol_assessment_extensions,
    verify_frozen_corpus,
)

DOCUMENTS = {
    "authbound": {
        "relative": "experiments/qwen3-14b-ab-v1/protocol/pilot-protocol.v1.6.json",
        "tree": "qwen3-14b-ab-v1",
        "protocol_id": "PILOT-QWEN3-14B-AUTHBOUND-V1.6",
        "case_count": 24,
        "corpus_aggregate": (
            "93f3a849b828fdeec36394139a43387b977c882182af1757e4d18a0489ace30e"
        ),
        "extensions": {
            "subclaim_recording": True,
            "fabrication_trap_assessment": True,
        },
    },
    "foundation": {
        "relative": "experiments/qwen3-14b-pilot-v1/protocol/pilot-protocol.v1.6.json",
        "tree": "qwen3-14b-pilot-v1",
        "protocol_id": "PILOT-QWEN3-14B-FOUNDATION-V1.6",
        "case_count": 18,
        "corpus_aggregate": (
            "cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348"
        ),
        "extensions": {
            "subclaim_recording": False,
            "fabrication_trap_assessment": False,
        },
    },
}

PROBE_RECORD_RELATIVE = (
    "experiments/qwen3-14b-wrapper-probe-v1/records/wrapper-census.v1.json"
)
RATIFIED_ARTIFACT_SHA256 = (
    "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0"
)
RATIFIED_REVISION = "530227a7d994db8eca5ab5ced2fb692b614357fd"
NEW_CAPABILITY_ROOT = (
    REPOSITORY_ROOT / "vault" / "capabilities" / "CAP-QWEN3-14B-GGUF-Q4-K-M-001"
)
INCUMBENT_CAPABILITY_ROOT = (
    REPOSITORY_ROOT / "vault" / "capabilities" / "CAP-QWEN3-4B-GGUF-Q4-K-M-001"
)
POST_WIDENING_SOURCES = (
    "src/aurea_foundry/real_model_pilot.py",
    "src/run_qwen_pilot.py",
)
# The stale token is the OLD identity: a bare "4B" test would refuse the
# mandated QWEN3-14B, whose name contains "4B" as a substring.
STALE_4B_TOKEN = re.compile(r"(?<!1)4[Bb]")


def _git(*arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        check=True,
        text=True,
    )
    return completed.stdout.strip()


def _load(name: str):
    return load_frozen_protocol(REPOSITORY_ROOT, DOCUMENTS[name]["relative"])


def _identity_strings(document: dict) -> list[str]:
    """The identity-bearing strings pin 5's token discipline governs."""

    strings = [
        document["protocol_id"],
        document["capability"]["capability_id"],
        document["capability"]["manifest_ref"],
        document["capability"]["model"]["name"],
        document["capability"]["model"]["path"],
        document["runtime"]["provenance_ref"],
        document["promotion"]["generated_root"],
        document["promotion"]["durable_root"],
        document["corpus"]["root"],
        document["primary_sources"][0]["url"],
    ]
    for record in document["experiment_records"]:
        strings.append(record["experiment_id"])
        strings.append(record["related_experiment_ref"])
    strings.extend(document["execution_source"]["files"])
    return strings


class PinsOneAndEightLoaderPromotionAndRuledTrees(unittest.TestCase):
    """Pins 1+8: the guarded loader accepts both documents, the SELF_ROOTED
    branch is witnessed, promotion equals the canonical derivation, and the
    identities live at the ruled trees."""

    def test_both_documents_take_the_self_rooted_branch(self) -> None:
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                loaded = _load(name)
                branch = enforce_self_rooted_promotion(
                    loaded.data,
                    protocol_sha256=loaded.sha256,
                    protocol_relative_path=spec["relative"],
                )
                self.assertEqual("SELF_ROOTED", branch)
                derived = canonical_promotion_roots(spec["relative"])
                self.assertEqual(
                    derived["generated_root"],
                    loaded.data["promotion"]["generated_root"],
                )
                self.assertEqual(
                    derived["durable_root"],
                    loaded.data["promotion"]["durable_root"],
                )
                self.assertEqual(spec["protocol_id"], loaded.data["protocol_id"])
                self.assertIn(f"experiments/{spec['tree']}/", spec["relative"])


class PinTwoTheBuildRederivesTheCommittedBytes(unittest.TestCase):
    """Pin 2: the generator's build, run now, produces byte-for-byte the
    documents on disk -- the determinism evidence, held as a pin."""

    def test_build_both_matches_the_frozen_bytes_and_sidecars(self) -> None:
        plan = generator.build_both()
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                entry = plan["documents"][name]
                disk = (REPOSITORY_ROOT / spec["relative"]).read_bytes()
                self.assertEqual(entry["raw"], disk)
                sidecar = (
                    (REPOSITORY_ROOT / spec["relative"])
                    .with_suffix(".sha256")
                    .read_text(encoding="ascii")
                    .strip()
                )
                self.assertEqual(entry["sha256"], sidecar)
                self.assertEqual(
                    hashlib.sha256(disk).hexdigest(), entry["sha256"]
                )


class PinsThreeAndTenOneAggregateAndTheBoundList(unittest.TestCase):
    """Pins 3+10: one execution-source aggregate, byte-identical across both
    documents; the bound list carries the 14B vault files, `.gitattributes`,
    and the two post-widening sources; no 4B vault path remains."""

    def test_the_shared_aggregate_and_the_bound_list(self) -> None:
        source_a = _load("authbound").data["execution_source"]
        source_b = _load("foundation").data["execution_source"]
        self.assertEqual(
            canonical_json_bytes(source_a), canonical_json_bytes(source_b)
        )
        files = source_a["files"]
        self.assertIn(generator.NEW_MANIFEST, files)
        self.assertIn(generator.NEW_PROVENANCE, files)
        self.assertIn(".gitattributes", files)
        for widened in POST_WIDENING_SOURCES:
            self.assertIn(widened, files)
        for path in files:
            self.assertFalse(
                path.startswith(generator.INCUMBENT_CAPABILITY_PREFIX),
                f"a 4B vault path remains bound: {path}",
            )


class PinFourExtensionReadBackAndTheCitation(unittest.TestCase):
    """Pin 4: extension read-back is A ON/ON/measured and B OFF/OFF/measured,
    the measured profile equal to the probe record's; the citation commit and
    the record digest are quoted in both documents' limitations."""

    def setUp(self) -> None:
        record_path = REPOSITORY_ROOT / PROBE_RECORD_RELATIVE
        raw = record_path.read_bytes()
        self.record_sha256 = hashlib.sha256(raw).hexdigest()
        self.profile = json.loads(raw.decode("utf-8"))[
            "measured_normalization_profile"
        ]["profile"]
        self.citing_commit = _git(
            "log", "-n", "1", "--format=%H", "--",
            "experiments/qwen3-14b-wrapper-probe-v1",
        )

    def test_extensions_and_citation_in_both_documents(self) -> None:
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                loaded = _load(name)
                self.assertEqual(
                    {**spec["extensions"], "wrapper_normalization": self.profile},
                    protocol_assessment_extensions(loaded),
                )
                limitations = " ".join(loaded.data["limitations"])
                self.assertIn(self.record_sha256, limitations)
                self.assertIn(self.citing_commit, limitations)
                self.assertIn(PROBE_RECORD_RELATIVE, limitations)


class PinFiveCrossLinksAndIdentityDiscipline(unittest.TestCase):
    """Pin 5: experiment cross-links resolve to each other within the
    document, never to self; no stale 4B token survives in any
    identity-bearing string."""

    def test_cross_links_resolve_within_each_document(self) -> None:
        for name in DOCUMENTS:
            with self.subTest(document=name):
                records = _load(name).data["experiment_records"]
                identifiers = {record["experiment_id"] for record in records}
                self.assertEqual(len(records), len(identifiers))
                for record in records:
                    self.assertNotEqual(
                        record["experiment_id"],
                        record["related_experiment_ref"],
                    )
                    self.assertIn(
                        record["related_experiment_ref"], identifiers
                    )

    def test_no_stale_4b_token_in_identity_strings(self) -> None:
        for name in DOCUMENTS:
            with self.subTest(document=name):
                for value in _identity_strings(_load(name).data):
                    self.assertNotIn("QWEN3-4B", value)
                    self.assertIsNone(
                        STALE_4B_TOKEN.search(value),
                        f"stale 4B token in {value!r}",
                    )


class PinSixTheCorporaVerify(unittest.TestCase):
    """Pin 6: both corpora verify against real bytes and their aggregates
    equal the established values -- the constancy IS the ceiling
    measurement."""

    def test_both_corpora_verify_at_their_established_aggregates(self) -> None:
        catalog = SchemaCatalog(REPOSITORY_ROOT)
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                cases, approval = verify_frozen_corpus(
                    REPOSITORY_ROOT, _load(name), catalog
                )
                self.assertEqual(spec["case_count"], len(cases))
                self.assertEqual(
                    spec["corpus_aggregate"], approval.aggregate_sha256
                )


class PinNinePathBudgetOnTheAuthoredProduct(unittest.TestCase):
    """Pin 9: the path budget, measured on the authored product itself (the
    guards file used the 4B document as a stand-in), passes both ruled trees
    with margin and run-id room."""

    def test_both_ruled_trees_pass_with_margin_and_run_id_room(self) -> None:
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                report = generator.path_budget_preflight(
                    _load(name).data, spec["tree"]
                )
                self.assertGreaterEqual(report["margin"], 0)
                self.assertGreater(
                    report["maximum_safe_run_id_characters"],
                    len(generator.REPRESENTATIVE_RUN_ID),
                )


class FreezeOnceFiresControl(unittest.TestCase):
    """A second freeze refuses: the authored identities are create-only and a
    post-freeze defect is a superseding new identity, never an edit."""

    def test_a_second_freeze_refuses_on_the_existing_product(self) -> None:
        for name, spec in DOCUMENTS.items():
            with self.subTest(document=name):
                with self.assertRaises(generator.AuthoringRefused) as caught:
                    generator.freeze(
                        {
                            "documents": {
                                name: {
                                    "out": REPOSITORY_ROOT / spec["relative"],
                                    "relative": spec["relative"],
                                }
                            }
                        }
                    )
                self.assertIn("freeze-once", str(caught.exception))


class TheVaultEntryPins(unittest.TestCase):
    """The 14B vault entry: a schema-valid manifest identifying exactly the
    ratified artifact, and a runtime-provenance record byte-identical to the
    incumbent's."""

    def test_manifest_is_schema_valid_and_identifies_the_ratified_artifact(
        self,
    ) -> None:
        schema = json.loads(
            (
                REPOSITORY_ROOT / "schemas" / "capability-manifest.v1.schema.json"
            )
            .read_bytes()
            .decode("utf-8")
        )
        manifest = json.loads(
            (NEW_CAPABILITY_ROOT / "capability-manifest.v1.json")
            .read_bytes()
            .decode("utf-8")
        )
        Draft202012Validator(schema).validate(manifest)
        self.assertEqual(
            "CAP-QWEN3-14B-GGUF-Q4-K-M-001", manifest["capability_id"]
        )
        self.assertEqual(1, len(manifest["artifacts"]))
        artifact = manifest["artifacts"][0]
        self.assertEqual(RATIFIED_ARTIFACT_SHA256, artifact["hash"]["digest"])
        self.assertEqual(RATIFIED_REVISION, artifact["revision"]["identifier"])
        self.assertEqual(
            "vault/models/qwen3-14b-gguf/"
            f"{RATIFIED_REVISION}/Qwen3-14B-Q4_K_M.gguf",
            artifact["acquisition"]["storage_location"],
        )

    def test_runtime_provenance_is_byte_identical_to_the_incumbents(self) -> None:
        self.assertEqual(
            (INCUMBENT_CAPABILITY_ROOT / "runtime-provenance.v1.json").read_bytes(),
            (NEW_CAPABILITY_ROOT / "runtime-provenance.v1.json").read_bytes(),
        )


class PinTenGraphWitness(unittest.TestCase):
    """Pin 10's graph witness: the vault-entry commit is an ancestor of the
    freeze commit -- the aggregate stabilized before anything froze against
    it."""

    def test_the_vault_commit_precedes_the_freeze_commit(self) -> None:
        vault_commit = _git(
            "log", "-n", "1", "--format=%H", "--",
            "vault/capabilities/CAP-QWEN3-14B-GGUF-Q4-K-M-001",
        )
        freeze_commit = _git(
            "log", "-n", "1", "--format=%H", "--",
            DOCUMENTS["authbound"]["relative"],
            DOCUMENTS["foundation"]["relative"],
        )
        self.assertTrue(vault_commit)
        self.assertTrue(freeze_commit)
        self.assertNotEqual(vault_commit, freeze_commit)
        ancestry = subprocess.run(
            [
                "git", "merge-base", "--is-ancestor",
                vault_commit, freeze_commit,
            ],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
        )
        self.assertEqual(0, ancestry.returncode)


if __name__ == "__main__":
    unittest.main()
