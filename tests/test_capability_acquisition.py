"""Guards for real capability acquisition records and ignored payloads."""

from __future__ import annotations

import hashlib
import json
import subprocess
import unittest
from pathlib import Path, PurePosixPath
from typing import Any

from jsonschema import Draft202012Validator


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CAPABILITY_ID = "CAP-QWEN3-4B-GGUF-Q4-K-M-001"
RECORD_ROOT = REPOSITORY_ROOT / "vault" / "capabilities" / CAPABILITY_ID
MANIFEST_PATH = RECORD_ROOT / "capability-manifest.v1.json"
RUNTIME_PATH = RECORD_ROOT / "runtime-provenance.v1.json"
WEAK_CAPABILITY_ID = "CAP-QWEN3-0.6B-GGUF-Q8-0-001"
WEAK_RECORD_ROOT = (
    REPOSITORY_ROOT / "vault" / "capabilities" / WEAK_CAPABILITY_ID
)
WEAK_MANIFEST_PATH = WEAK_RECORD_ROOT / "capability-manifest.v1.json"
WEAK_PROVENANCE_PATH = WEAK_RECORD_ROOT / "acquisition-provenance.v1.json"
WEAK_RUNTIME_PATH = WEAK_RECORD_ROOT / "runtime-relationship.v1.json"
SCHEMA_PATH = REPOSITORY_ROOT / "schemas" / "capability-manifest.v1.schema.json"
MODEL_STORAGE = (
    "vault/models/qwen3-4b-gguf/"
    "bc640142c66e1fdd12af0bd68f40445458f3869b/"
    "Qwen3-4B-Q4_K_M.gguf"
)
RUNTIME_STORAGE = (
    "vault/runtime_packages/llama.cpp/b10330/"
    "llama-b10330-bin-win-vulkan-x64.zip"
)
WEAK_MODEL_STORAGE = (
    "vault/models/qwen3-0.6b-gguf/"
    "23749fefcc72300e3a2ad315e1317431b06b590a/"
    "Qwen3-0.6B-Q8_0.gguf"
)
WEAK_MODEL_SIZE = 639446688
WEAK_MODEL_SHA256 = (
    "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031"
)
PROHIBITED_AUTHORITY_FIELDS = {
    "admitted_to_aurea",
    "arbitration_weight",
    "corroboration_weight",
    "corroboration_weight_exportable",
    "score_exportable_to_arbitration",
    "trust_weight",
    "trust_weight_exportable",
}


def _walk_keys(value: Any):
    if isinstance(value, dict):
        for key, nested in value.items():
            yield key
            yield from _walk_keys(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _walk_keys(nested)


def _git(*arguments: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *arguments],
        cwd=REPOSITORY_ROOT,
        check=check,
        capture_output=True,
        text=True,
    )


def _assert_no_payload_is_tracked(paths: list[str]) -> None:
    forbidden_extensions = {".gguf", ".bin", ".dll", ".exe", ".zip"}
    for tracked_path in paths:
        normalized = PurePosixPath(tracked_path)
        durable_pilot_evidence = (
            tracked_path.startswith(
                (
                    "experiments/qwen3-4b-pilot-v1/records/",
                    "experiments/qwen3-0.6b-weak-anchor-v1/records/",
                    "experiments/qwen3-14b-wrapper-probe-v1/records/",
                    "experiments/qwen3-14b-ab-v1/records/",
                    "experiments/qwen3-14b-pilot-v1/records/",
                )
            )
            and normalized.suffix.lower() == ".bin"
            and (
                "raw-evidence" in normalized.parts
                or "server" in normalized.parts
            )
        )
        if durable_pilot_evidence:
            continue
        if (
            tracked_path.startswith("vault/models/")
            or tracked_path.startswith("vault/runtime_packages/")
            or normalized.suffix.lower() in forbidden_extensions
        ):
            raise AssertionError(f"acquired payload is tracked: {tracked_path}")


class CapabilityAcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.runtime = json.loads(RUNTIME_PATH.read_text(encoding="utf-8"))
        cls.weak_manifest = json.loads(
            WEAK_MANIFEST_PATH.read_text(encoding="utf-8")
        )
        cls.weak_provenance = json.loads(
            WEAK_PROVENANCE_PATH.read_text(encoding="utf-8")
        )
        cls.weak_runtime = json.loads(
            WEAK_RUNTIME_PATH.read_text(encoding="utf-8")
        )

    def test_manifest_is_schema_valid_and_exactly_identifies_artifact(self) -> None:
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(
            self.schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        ).validate(self.manifest)

        self.assertEqual(self.manifest["capability_id"], CAPABILITY_ID)
        self.assertEqual(self.manifest["capability_type"], "SLM")
        artifact = self.manifest["artifacts"][0]
        self.assertEqual(artifact["revision"]["kind"], "COMMIT")
        self.assertEqual(
            artifact["revision"]["identifier"],
            "bc640142c66e1fdd12af0bd68f40445458f3869b",
        )
        self.assertEqual(artifact["hash"]["algorithm"], "sha256")
        self.assertEqual(
            artifact["hash"]["digest"],
            "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5",
        )
        self.assertEqual(artifact["acquisition"]["status"], "ACQUIRED")
        self.assertEqual(artifact["acquisition"]["storage_location"], MODEL_STORAGE)

    def test_acquisition_records_do_not_claim_authority(self) -> None:
        for record_name, record in (
            ("manifest", self.manifest),
            ("runtime provenance", self.runtime),
            ("weak-anchor manifest", self.weak_manifest),
            ("weak-anchor provenance", self.weak_provenance),
            ("weak-anchor runtime relationship", self.weak_runtime),
        ):
            with self.subTest(record=record_name):
                self.assertFalse(PROHIBITED_AUTHORITY_FIELDS & set(_walk_keys(record)))

        fires_control = json.loads(json.dumps(self.manifest))
        fires_control["artifacts"][0]["trust_weight"] = 0.9
        self.assertIn("trust_weight", set(_walk_keys(fires_control)))

    def test_support_runtime_identity_is_exact_and_not_an_evaluation(self) -> None:
        self.assertEqual(self.runtime["version"], "b10330")
        self.assertEqual(
            self.runtime["source"]["commit"],
            "687e7789271ec1276e3470f158428e11a4f80b6f",
        )
        release = self.runtime["release_artifact"]
        self.assertEqual(release["byte_size"], 34146638)
        self.assertEqual(
            release["sha256"],
            "b4fcc9a055b8d4e3f2c0c14345c3eff0f5233a163e237979316835a4cc6d02f6",
        )
        self.assertTrue(release["upstream_digest_match"])
        self.assertEqual(
            self.runtime["acquisition"]["status"], "ACQUIRED_NOT_EVALUATED"
        )

    def test_weak_anchor_manifest_and_provenance_are_exact(self) -> None:
        Draft202012Validator(
            self.schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        ).validate(self.weak_manifest)

        self.assertEqual(self.weak_manifest["capability_id"], WEAK_CAPABILITY_ID)
        self.assertEqual(self.weak_manifest["capability_type"], "SLM")
        artifact = self.weak_manifest["artifacts"][0]
        self.assertEqual(
            artifact["revision"]["identifier"],
            "23749fefcc72300e3a2ad315e1317431b06b590a",
        )
        self.assertEqual(artifact["hash"]["digest"], WEAK_MODEL_SHA256)
        self.assertEqual(
            artifact["acquisition"]["storage_location"], WEAK_MODEL_STORAGE
        )
        self.assertEqual(artifact["license"]["expression"], "Apache-2.0")

        selected = self.weak_provenance["selected_artifact"]
        self.assertEqual(selected["upstream_byte_size"], WEAK_MODEL_SIZE)
        self.assertEqual(selected["upstream_lfs_sha256"], WEAK_MODEL_SHA256)
        observed = self.weak_provenance["local_observation"]
        self.assertEqual(observed["byte_size"], WEAK_MODEL_SIZE)
        self.assertEqual(observed["sha256"], WEAK_MODEL_SHA256)
        self.assertTrue(observed["upstream_identity_match"])
        self.assertEqual(
            self.weak_provenance["candidate_role"]["role"],
            "WEAK_LOCAL_ANCHOR",
        )
        standing = self.weak_provenance["current_standing"]
        self.assertEqual(
            standing,
            {
                "aurea_admission": "NOT_ADMITTED",
                "score_export": "NOT_AUTHORIZED",
                "trust_export": "NOT_AUTHORIZED",
                "corroboration_export": "NOT_AUTHORIZED",
                "arbitration_export": "NOT_AUTHORIZED",
            },
        )

    def test_weak_anchor_local_payload_matches_frozen_identity(self) -> None:
        payload = REPOSITORY_ROOT / WEAK_MODEL_STORAGE
        self.assertTrue(payload.is_file())
        self.assertEqual(payload.stat().st_size, WEAK_MODEL_SIZE)
        digest = hashlib.sha256()
        with payload.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        self.assertEqual(digest.hexdigest(), WEAK_MODEL_SHA256)

    def test_weak_anchor_runtime_compatibility_remains_not_tested(self) -> None:
        self.assertEqual(
            self.weak_runtime["runtime_id"],
            "RUNTIME-LLAMA-CPP-B10330-WIN-VULKAN-X64",
        )
        self.assertEqual(
            self.weak_runtime["model_runtime_compatibility"], "NOT_TESTED"
        )
        self.assertFalse(self.weak_runtime["model_loaded"])
        self.assertFalse(self.weak_runtime["model_backed_server_started"])
        self.assertFalse(self.weak_runtime["generative_inference_performed"])

    def test_acquired_payload_locations_are_ignored_but_records_are_not(self) -> None:
        for payload in (MODEL_STORAGE, RUNTIME_STORAGE, WEAK_MODEL_STORAGE):
            with self.subTest(payload=payload):
                ignored = _git("check-ignore", "--no-index", "--quiet", "--", payload)
                self.assertEqual(ignored.returncode, 0)

        record = MANIFEST_PATH.relative_to(REPOSITORY_ROOT).as_posix()
        not_ignored = _git(
            "check-ignore", "--no-index", "--quiet", "--", record, check=False
        )
        self.assertEqual(not_ignored.returncode, 1)

    def test_only_authorized_weak_anchor_revision_one_history_exists(self) -> None:
        # The acquisition-era absence pin retired when the separately authorized
        # WEAK-P5-R1 execution completed. Generated bytes remain ignored; the
        # single immutable revision-1 durable root is the only admitted history.
        weak_root = (
            REPOSITORY_ROOT / "experiments" / "qwen3-0.6b-weak-anchor-v1"
        )
        outputs = weak_root / "outputs"
        records = weak_root / "records"
        experiment_id = "EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001"
        if outputs.exists():
            self.assertEqual({path.name for path in outputs.iterdir()}, {"WEAK-P5-R1"})
            ignored = _git(
                "check-ignore",
                "--no-index",
                "--quiet",
                "--",
                outputs / "WEAK-P5-R1",
            )
            self.assertEqual(ignored.returncode, 0)
        self.assertEqual({path.name for path in records.iterdir()}, {experiment_id})
        revisions = records / experiment_id
        self.assertEqual({path.name for path in revisions.iterdir()}, {"revision-1"})
        self.assertTrue(
            (revisions / "revision-1" / "experiment-record.v1.json").is_file()
        )
        allowed = {"README.md", "calibration", "protocol", "records", "rehearsal"}
        if outputs.exists():
            allowed.add("outputs")
        self.assertEqual({path.name for path in weak_root.iterdir()}, allowed)

    def test_no_model_or_runtime_payload_is_tracked(self) -> None:
        tracked = _git("ls-files", "-z").stdout.split("\0")
        _assert_no_payload_is_tracked([path for path in tracked if path])

        with self.assertRaises(AssertionError):
            _assert_no_payload_is_tracked(
                ["vault/models/fires-control/candidate.gguf"]
            )
        with self.assertRaises(AssertionError):
            _assert_no_payload_is_tracked(["experiments/unruled-output.bin"])
        _assert_no_payload_is_tracked([
            "experiments/qwen3-4b-pilot-v1/records/EXP-1/revision-1/"
            "raw-evidence/CONDITION/attempt-1/response-bodies/evidence.bin"
        ])
        _assert_no_payload_is_tracked([
            "experiments/qwen3-0.6b-weak-anchor-v1/records/EXP-1/revision-1/"
            "server/WA/attempt-1/stderr.bin"
        ])


if __name__ == "__main__":
    unittest.main()
