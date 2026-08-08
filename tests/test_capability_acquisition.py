"""Guards for the first real capability acquisition records."""

from __future__ import annotations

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
            tracked_path.startswith("experiments/qwen3-4b-pilot-v1/records/")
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

    def test_acquired_payload_locations_are_ignored_but_records_are_not(self) -> None:
        for payload in (MODEL_STORAGE, RUNTIME_STORAGE):
            with self.subTest(payload=payload):
                ignored = _git("check-ignore", "--no-index", "--quiet", "--", payload)
                self.assertEqual(ignored.returncode, 0)

        record = MANIFEST_PATH.relative_to(REPOSITORY_ROOT).as_posix()
        not_ignored = _git(
            "check-ignore", "--no-index", "--quiet", "--", record, check=False
        )
        self.assertEqual(not_ignored.returncode, 1)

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


if __name__ == "__main__":
    unittest.main()
