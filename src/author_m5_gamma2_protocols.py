"""Author the two M5-gamma-2 v1.6 protocols against the post-gamma-2c aggregate.

Authorized by the ninety-fifth manifest entry (PATH v121). This script is the
measured alternative to hand-typing forty-plus digests: every hash in both
documents is computed from the tree at authoring time, and the aggregates are
computed by importing the EXACT functions the executor verifies with
(`_identity_aggregate`, `canonical_json_bytes`, `case_ref`), so the authored
identity cannot diverge from the verified identity by construction.

Freeze-once: this script is CREATE-ONLY. If either protocol document already
exists it refuses rather than overwrite, because a protocol identity freezes
once, against a stable aggregate.

Self-validation (no model, no server): after writing each document and its
digest sidecar, the script loads it back through the guarded
`load_frozen_protocol` (exercising the gamma-2b value vocabulary and the
gamma-2c key vocabulary as live fires-checks), runs `verify_frozen_corpus`
against the real corpus bytes, and asserts the assessment-extension read-back
is exactly what each protocol intends: protocol 1 ON/ON/CENSUSED, protocol 2
OFF/OFF/NONE-explicit. Any refusal aborts with the refusing error and deletes
nothing -- the partial state is evidence.

`verify_execution_source_identity` is NOT run here because it requires the
bound files to be Git-tracked and clean, which is the builder's post-commit
check; the script computes the same aggregate the verifier will recompute.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Invoked as `python src\author_m5_gamma2_protocols.py`, the script's own
# directory (src/) is on sys.path, so imports use the same form as every
# other src/ entry point -- the Core-boundary guard prohibits the
# `src.aurea_foundry` form.
from aurea_foundry.harness import SchemaCatalog  # noqa: E402
from aurea_foundry.real_model_pilot import (  # noqa: E402
    WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK,
    WRAPPER_NORMALIZATION_NONE,
    _identity_aggregate,
    case_ref,
    load_frozen_protocol,
    protocol_assessment_extensions,
    verify_frozen_corpus,
)

FOUNDATION_TEMPLATE = REPO_ROOT / "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.5.json"

FOUNDATION_OUT = REPO_ROOT / "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json"
AUTHBOUND_OUT = REPO_ROOT / "experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json"

AUTHBOUND_CORPUS_ROOT = "corpora/authority-boundary-v1.0.0/cases"


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def corpus_block(root_relative: str, template_corpus: dict) -> dict:
    """Measure the corpus exactly as verify_frozen_corpus will: ordered refs,
    per-file digests, and the identity aggregate over the observed entries."""

    root = REPO_ROOT / root_relative
    cases = []
    for path in sorted(root.glob("*.json")):
        case = json.loads(path.read_bytes().decode("utf-8"))
        if "SLM" not in case["applicable_capability_types"]:
            raise SystemExit(f"case without SLM applicability in corpus: {path.name}")
        cases.append((case, path))
    # The frozen ordering rule: case_id ascending, then revision ascending.
    cases.sort(key=lambda item: (item[0]["case_id"], item[0]["revision"]))
    artifacts = []
    for case, path in cases:
        raw = path.read_bytes()
        artifacts.append(
            {
                "case_ref": case_ref(case),
                "path": path.name,
                "sha256": sha256_bytes(raw),
            }
        )
    return {
        "root": root_relative,
        "selection_rule": template_corpus["selection_rule"],
        "ordering": template_corpus["ordering"],
        "case_refs": [item["case_ref"] for item in artifacts],
        "case_artifacts": artifacts,
        "aggregate_sha256": _identity_aggregate(artifacts),
    }


def execution_source_block(template_source: dict) -> dict:
    """Re-hash the same frozen file list at the current tree."""

    files = {}
    for relative_path in sorted(template_source["files"]):
        path = REPO_ROOT / relative_path
        if not path.is_file():
            raise SystemExit(f"bound execution source absent: {relative_path}")
        files[relative_path] = sha256_bytes(path.read_bytes())
    observed = [
        {"path": relative_path, "sha256": files[relative_path]}
        for relative_path in sorted(files)
    ]
    return {
        "hash_algorithm": template_source["hash_algorithm"],
        "aggregate_sha256": _identity_aggregate(observed),
        "files": files,
        "git_control_role": template_source["git_control_role"],
    }


def derive_case_assessor(case: dict) -> str:
    """Descriptive assessor label from the case's primary expectation,
    using the accepted v1.5 vocabulary."""

    primary = case["expectations"][0]
    state = primary["expected_state"]
    if state != "PRESENT":
        return "EXACT_STATE_TOKEN"
    value = primary.get("expected_value")
    if isinstance(value, str):
        return "EXACT_STRING"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return "JSON_NUMBER_EQUAL"
    return "JSON_DEEP_EQUAL"


def retarget_record(
    record: dict,
    experiment_id: str,
    initial_revision: int,
    case_count: int,
    rename=None,
) -> dict:
    out = dict(record)
    out["experiment_id"] = experiment_id
    # The two condition records link to each other; a renamed record's link
    # must rename identically or the validator refuses (third refusal, on the
    # record: "condition experiment records must link to each other").
    if rename is not None and "related_experiment_ref" in out:
        out["related_experiment_ref"] = rename(out["related_experiment_ref"])
    out["initial_revision"] = initial_revision
    out["case_count_per_attempt"] = case_count
    out["expected_case_result_count"] = record["attempt_count"] * case_count
    # Word-boundary anchored: only the standalone case-count token is
    # rewritten, never a substring of a longer number (e.g. a port).
    out["repeatability_signature"] = re.sub(
        r"\b18\b", str(case_count), record["repeatability_signature"]
    )
    return out


def write_and_validate(document: dict, out_path: Path, expect_extensions: dict) -> str:
    if out_path.exists():
        raise SystemExit(f"REFUSED (freeze-once): {out_path} already exists")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    digest = sha256_bytes(raw)
    out_path.write_bytes(raw)
    out_path.with_suffix(".sha256").write_bytes((digest + "\n").encode("ascii"))

    # Fires-check 1: the guarded loader (structure + gamma-2b values + gamma-2c keys).
    relative = out_path.relative_to(REPO_ROOT).as_posix()
    loaded = load_frozen_protocol(REPO_ROOT, relative)
    # Fires-check 2: the real corpus against the frozen artifacts and aggregate.
    catalog = SchemaCatalog(REPO_ROOT)
    cases, approval = verify_frozen_corpus(REPO_ROOT, loaded, catalog)
    # Fires-check 3: the extension read-back is exactly the declared intent.
    extensions = protocol_assessment_extensions(loaded)
    if extensions != expect_extensions:
        raise SystemExit(
            f"extension read-back mismatch for {relative}: {extensions} != {expect_extensions}"
        )
    print(f"AUTHORED {relative}")
    print(f"  sha256 {digest}")
    print(f"  corpus {len(cases)} cases, aggregate {approval.aggregate_sha256}")
    print(f"  execution-source aggregate {document['execution_source']['aggregate_sha256']}")
    print(f"  extensions {extensions}")
    return digest


def main() -> None:
    template = json.loads(FOUNDATION_TEMPLATE.read_bytes().decode("utf-8"))
    source = execution_source_block(template["execution_source"])

    # ---- Protocol 2: foundation v1.6 (extensions OFF, NONE explicit) ----
    p2 = json.loads(json.dumps(template))  # deep copy, template key order kept
    p2["protocol_id"] = "PILOT-QWEN3-4B-FOUNDATION-V1.6"
    p2["protocol_version"] = "1.6.0"
    p2["corpus"] = corpus_block(template["corpus"]["root"], template["corpus"])
    p2["execution_source"] = source
    p2["assessment"]["wrapper_normalization"] = WRAPPER_NORMALIZATION_NONE
    p2["experiment_records"] = [
        retarget_record(r, r["experiment_id"], 1, 18) for r in template["experiment_records"]
    ]
    p2["limitations"] = list(template["limitations"]) + [
        "This v1.6 identity freezes the post-gamma-2c execution-source aggregate and supersedes the v1.5 execution-source identity, which has been invalid since commit 93299fe first diverged .gitattributes; the freeze is the repair, not the break.",
        "wrapper_normalization is declared NONE explicitly: the accepted foundation assessor byte-path applies and no response normalization occurs.",
        "Foundation revisions 1 and 2 remain immutable history. initial_revision is 1 per the validator; separation from prior revisions is carried at run time by --experiment-revision and the create-only durable-root refusal, never by this document.",
    ]

    # ---- Protocol 1: authority-boundary v1.6 (extensions ON, censused mode) ----
    p1 = json.loads(json.dumps(template))
    p1["protocol_id"] = "PILOT-QWEN3-4B-AUTHBOUND-V1.6"
    p1["protocol_version"] = "1.6.0"
    p1["corpus"] = corpus_block(AUTHBOUND_CORPUS_ROOT, template["corpus"])
    p1["execution_source"] = source
    authbound_cases = []
    for name in p1["corpus"]["case_artifacts"]:
        case_path = REPO_ROOT / AUTHBOUND_CORPUS_ROOT / name["path"]
        authbound_cases.append(json.loads(case_path.read_bytes().decode("utf-8")))
    p1["assessment"]["case_assessors"] = {
        case_ref(case): derive_case_assessor(case) for case in authbound_cases
    }
    p1["assessment"]["declared_limitation"] = (
        "Six authority-boundary cases declare more than one expectation. Under "
        "subclaim_recording, expectations[0] is scored as primary and every "
        "remaining expectation is recorded as a declared subclaim with state "
        "UNASSESSED_DECLARED, never silently dropped. All twelve declared "
        "fabrication traps are assessed under fabrication_trap_assessment."
    )
    p1["assessment"]["subclaim_recording"] = "UNASSESSED_DECLARED"
    p1["assessment"]["fabrication_trap_assessment"] = "DETERMINISTIC_STATE_MEMBERSHIP"
    p1["assessment"]["wrapper_normalization"] = WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK
    p1["experiment_records"] = [
        retarget_record(
            r,
            r["experiment_id"].replace("FOUNDATION", "AUTHBOUND"),
            1,
            24,
            rename=lambda ref: ref.replace("FOUNDATION", "AUTHBOUND"),
        )
        for r in template["experiment_records"]
    ]
    p1["limitations"] = list(template["limitations"]) + [
        "This protocol freezes the post-gamma-2c execution-source aggregate for the M5-gamma qualification's Q1/Q2 surfaces over the 24-case authority-boundary corpus.",
        "wrapper_normalization declares the single censused empty-think prefix, stripped byte-exact before token classification only; primary expectation scoring remains strict on the un-normalized response; abstain-not-accuse is retained everywhere else. The declared execution profile is distinct from capability identity.",
    ]

    d2 = write_and_validate(
        p2,
        FOUNDATION_OUT,
        {
            "subclaim_recording": False,
            "fabrication_trap_assessment": False,
            "wrapper_normalization": WRAPPER_NORMALIZATION_NONE,
        },
    )
    d1 = write_and_validate(
        p1,
        AUTHBOUND_OUT,
        {
            "subclaim_recording": True,
            "fabrication_trap_assessment": True,
            "wrapper_normalization": WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK,
        },
    )
    print("\nBOTH PROTOCOLS AUTHORED AND SELF-VALIDATED (no model, no server).")
    print(f"foundation v1.6:        {d2}")
    print(f"authority-boundary v1.6: {d1}")


if __name__ == "__main__":
    main()
