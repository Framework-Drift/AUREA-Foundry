"""Author the two DELTA-2 protocols for the 14B candidate under the self-rooted law.

Authorized by the hundred-twelfth entry (PATH v138, DELTA-2 base specification)
as amended by the hundred-thirteenth entry (PATH v139, the ruling). This is the
sibling generator the gate record's section 4 called for: the gamma-2 generator
(`author_m5_gamma2_protocols.py`) stays frozen and untouched because it inherits
`promotion` from its template -- the exact mechanism that created the
records-root defect -- and is hardcoded into the two 4B trees and the 4B
capability identity. This sibling carries the same self-validation posture and
adds the ruling's three mandatory guards:

  GUARD ONE   promotion is SET from `canonical_promotion_roots()`, never
              inherited from any template.
  GUARD TWO   a path-budget preflight over the generator's own planned output,
              using the executor's own `enforce_pre_execution_path_budget`;
              an over-budget tree is refused before anything is written.
  GUARD THREE an explicit `enforce_self_rooted_promotion` assertion against the
              generator's own product: the law's acceptance branch
              (`SELF_ROOTED`) is witnessed before the freeze act completes.

Citation discipline (the DELTA-2 gate, unconditional): the declared
`wrapper_normalization` profile and every serving-parameter fact are READ FROM
THE PROBE'S COMMITTED RECORD, verified against its sidecar digest and against
the bytes at its citing commit. If the record is absent, FAILED, or carries a
STOP profile, this generator refuses and writes nothing -- refusals before
freeze spend nothing. The record carries what it carries: facts it does not
hold (for example a per-layer offload split, which the frozen log surface does
not emit) are declared as unobserved, never invented.

Freeze-once: CREATE-ONLY. If either output exists the freeze refuses.
Determinism: `--plan` builds both documents fully in memory and prints their
digests without writing; two independent `--plan` runs must agree, and
`--freeze` re-derives the same bytes (the gamma-2 determinism evidence, now a
pin).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Invoked as `python src\author_delta2_protocols.py`; src/ is on sys.path, so
# imports use the same form as every other src/ entry point.
from aurea_foundry.harness import SchemaCatalog  # noqa: E402
from aurea_foundry.pilot_executor import (  # noqa: E402
    enforce_pre_execution_path_budget,
)
from aurea_foundry.real_model_pilot import (  # noqa: E402
    FrozenPilotProtocol,
    PilotIntegrityError,
    WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK,
    WRAPPER_NORMALIZATION_NONE,
    _identity_aggregate,
    canonical_json_bytes,
    canonical_promotion_roots,
    case_ref,
    enforce_self_rooted_promotion,
    load_frozen_protocol,
    protocol_assessment_extensions,
    verify_frozen_corpus,
)

# ---------------------------------------------------------------------------
# Ruled identities (hundred-thirteenth entry, operative part 1).
# The tree is a PATH chosen for path-budget margin; the protocol_id is an
# IDENTITY and carries the full names.
# ---------------------------------------------------------------------------
RULED_TREE_A = "qwen3-14b-ab-v1"
RULED_TREE_B = "qwen3-14b-pilot-v1"

PROTOCOL_ID_A = "PILOT-QWEN3-14B-AUTHBOUND-V1.6"
PROTOCOL_ID_B = "PILOT-QWEN3-14B-FOUNDATION-V1.6"

TEMPLATE_A = "experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json"
TEMPLATE_B = "experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json"

OUT_A = REPO_ROOT / "experiments" / RULED_TREE_A / "protocol" / "pilot-protocol.v1.6.json"
OUT_B = REPO_ROOT / "experiments" / RULED_TREE_B / "protocol" / "pilot-protocol.v1.6.json"

# The ratified candidate identity (DELTA-1 committed dossier; re-verified by the
# probe inside its own record, which is the citation source below).
CAPABILITY_ID = "CAP-QWEN3-14B-GGUF-Q4-K-M-001"
CANDIDATE = {
    "repository": "Qwen/Qwen3-14B-GGUF",
    "revision": "530227a7d994db8eca5ab5ced2fb692b614357fd",
    "filename": "Qwen3-14B-Q4_K_M.gguf",
    "published_byte_size": 9001752960,
    "published_sha256": (
        "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0"
    ),
    "license": "Apache-2.0",
}

INCUMBENT_CAPABILITY_PREFIX = "vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/"
NEW_MANIFEST = f"vault/capabilities/{CAPABILITY_ID}/capability-manifest.v1.json"
NEW_PROVENANCE = f"vault/capabilities/{CAPABILITY_ID}/runtime-provenance.v1.json"

PROBE_TREE = "experiments/qwen3-14b-wrapper-probe-v1"
PROBE_RECORD_RELATIVE = f"{PROBE_TREE}/records/wrapper-census.v1.json"
PROBE_STDERR_RELATIVE = f"{PROBE_TREE}/records/server/stderr.bin"

# Candidate-independent facts: if either moves, the corpus changed and the
# ceiling measurement is void (base specification section 3).
ESTABLISHED_CORPUS_AGGREGATES = {
    "corpora/authority-boundary-v1.0.0/cases": (
        "93f3a849b828fdeec36394139a43387b977c882182af1757e4d18a0489ace30e"
    ),
    "corpora/candidate-capability-evaluation-v1.0.0/cases": (
        "cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348"
    ),
}

# The representative run-id length GUARD TWO enumerates with -- the same
# 13-character form the gate record's arithmetic reviewed.
REPRESENTATIVE_RUN_ID = "delta3-a-0001"


class AuthoringRefused(SystemExit):
    """A refusal before freeze; nothing was written, nothing was spent."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"REFUSED: {reason}")


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _git(*arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=str(REPO_ROOT),
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise AuthoringRefused(
            f"git {' '.join(arguments)} failed: "
            f"{completed.stderr.decode('utf-8', errors='replace').strip()}"
        )
    return completed.stdout.decode("utf-8", errors="replace")


# ---------------------------------------------------------------------------
# The probe citation: everything the two documents declare about the candidate's
# measured behaviour comes from here, verified, or the generator refuses.
# ---------------------------------------------------------------------------


def read_probe_citation() -> dict:
    record_path = REPO_ROOT / PROBE_RECORD_RELATIVE
    if not record_path.is_file():
        raise AuthoringRefused(
            "the DELTA-2 gate is closed: the probe's committed record "
            f"({PROBE_RECORD_RELATIVE}) does not exist. No protocol may freeze "
            "until it does, and its measured profile is read by citation."
        )
    raw = record_path.read_bytes()
    record_digest = sha256_bytes(raw)
    sidecar = record_path.with_suffix(".sha256")
    declared = sidecar.read_text(encoding="ascii").strip().split()[0]
    if record_digest != declared:
        raise AuthoringRefused(
            f"probe record digest mismatch: {record_digest} != sidecar {declared}"
        )
    record = json.loads(raw.decode("utf-8"))

    if record.get("status") != "COMPLETED":
        raise AuthoringRefused(
            f"the probe record's status is {record.get('status')!r}, not "
            "COMPLETED; a FAILED probe authorizes nothing here"
        )
    profile_block = record.get("measured_normalization_profile") or {}
    if profile_block.get("stop"):
        raise AuthoringRefused(
            "the probe measured a profile outside the declarable vocabulary "
            f"({profile_block.get('reason')!r}); DELTA-1's STOP owns this and "
            "DELTA-2 does not proceed"
        )
    profile = profile_block.get("profile")
    if profile not in (
        WRAPPER_NORMALIZATION_NONE,
        WRAPPER_NORMALIZATION_CENSUSED_EMPTY_THINK,
    ):
        raise AuthoringRefused(
            f"the probe profile {profile!r} is not in the loader's closed "
            "wrapper-normalization vocabulary"
        )

    artifact = record.get("artifact") or {}
    if artifact.get("local_sha256") != CANDIDATE["published_sha256"]:
        raise AuthoringRefused(
            "the probe's verified artifact digest "
            f"{artifact.get('local_sha256')!r} is not the ratified "
            f"{CANDIDATE['published_sha256']}"
        )
    if artifact.get("byte_size") != CANDIDATE["published_byte_size"]:
        raise AuthoringRefused("the probe's verified artifact byte size moved")

    # The citation commit: the probe tree must be committed and clean, and the
    # committed bytes must be the working bytes, or the citation is a claim.
    dirty = _git("status", "--porcelain", "--", PROBE_TREE).strip()
    if dirty:
        raise AuthoringRefused(
            f"the probe tree is not clean in git:\n{dirty}\n"
            "the citation must point at committed bytes"
        )
    commit = _git("log", "-n", "1", "--format=%H", "--", PROBE_TREE).strip()
    if not commit:
        raise AuthoringRefused("the probe record is not committed; no citation exists")
    committed = subprocess.run(
        ["git", "show", f"{commit}:{PROBE_RECORD_RELATIVE}"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        check=False,
    )
    if committed.returncode != 0 or sha256_bytes(committed.stdout) != record_digest:
        raise AuthoringRefused(
            "the working-tree probe record does not match the bytes at its "
            f"citing commit {commit}"
        )

    counts = record.get("counts") or {}
    generation_count = sum(counts.values())
    design = record.get("census_design") or {}
    if generation_count != design.get("generation_count"):
        raise AuthoringRefused(
            f"probe census counts sum to {generation_count}, not the designed "
            f"{design.get('generation_count')}"
        )

    ready = record.get("server_ready") or {}
    launch_to_ready_ns = ready.get("launch_to_ready_ns")
    if not isinstance(launch_to_ready_ns, int):
        raise AuthoringRefused("the probe record carries no launch-to-ready measurement")

    devices_stdout = (
        (record.get("runtime_controls") or {}).get("devices", {}).get("stdout", "")
    )
    argv = (record.get("server_command") or {}).get("argv") or []
    if "--gpu-layers" not in argv:
        raise AuthoringRefused("the probe's server argv carries no --gpu-layers")
    gpu_layers_argument = argv[argv.index("--gpu-layers") + 1]

    # The layer split, IF the record carries one. The frozen log surface at
    # this verbosity has not emitted one historically; absence is declared as
    # absence, never filled from the dossier's inference.
    stderr_path = REPO_ROOT / PROBE_STDERR_RELATIVE
    offload_split = None
    if stderr_path.is_file():
        stderr_text = stderr_path.read_bytes().decode("utf-8", errors="replace")
        matches = set(
            re.findall(r"offloaded (\d+)/(\d+) layers to GPU", stderr_text)
        )
        if len(matches) == 1:
            observed, total = next(iter(matches))
            offload_split = f"{observed}/{total}"
        elif len(matches) > 1:
            raise AuthoringRefused(
                f"the probe stderr carries contradictory offload splits: {matches}"
            )

    return {
        "record_relative": PROBE_RECORD_RELATIVE,
        "record_sha256": record_digest,
        "commit": commit,
        "profile": profile,
        "profile_reason": profile_block.get("reason"),
        "counts": dict(sorted(counts.items())),
        "generation_count": generation_count,
        "launch_to_ready_ns": launch_to_ready_ns,
        "gpu_layers_argument": gpu_layers_argument,
        "offload_split": offload_split,
        "devices_stdout_sha256": sha256_bytes(devices_stdout.encode("utf-8")),
        "artifact_verified_at": artifact.get("verified_at"),
    }


# ---------------------------------------------------------------------------
# Builders.
# ---------------------------------------------------------------------------


def execution_source_block(template_source: dict) -> dict:
    """The DELTA-2 bound-source list: the template's files with the incumbent's
    vault identity replaced by the candidate's, re-hashed at the current tree."""

    relative_paths = [
        path
        for path in template_source["files"]
        if not path.startswith(INCUMBENT_CAPABILITY_PREFIX)
    ]
    relative_paths.extend([NEW_MANIFEST, NEW_PROVENANCE])
    files: dict[str, str] = {}
    for relative_path in sorted(relative_paths):
        path = REPO_ROOT / relative_path
        if not path.is_file():
            raise AuthoringRefused(
                f"bound execution source absent: {relative_path} -- the 14B "
                "vault entry must land (its own commit) before the aggregate "
                "can stabilize"
            )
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


def recomputed_corpus_block(template_corpus: dict) -> dict:
    """Measure the corpus exactly as verify_frozen_corpus will; the result must
    equal the template's block byte-for-byte -- the constancy IS the ceiling
    measurement."""

    root = REPO_ROOT / template_corpus["root"]
    cases = []
    for path in sorted(root.glob("*.json")):
        case = json.loads(path.read_bytes().decode("utf-8"))
        if "SLM" not in case["applicable_capability_types"]:
            raise AuthoringRefused(f"case without SLM applicability: {path.name}")
        cases.append((case, path))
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
    block = {
        "root": template_corpus["root"],
        "selection_rule": template_corpus["selection_rule"],
        "ordering": template_corpus["ordering"],
        "case_refs": [item["case_ref"] for item in artifacts],
        "case_artifacts": artifacts,
        "aggregate_sha256": _identity_aggregate(artifacts),
    }
    if canonical_json_bytes(block) != canonical_json_bytes(template_corpus):
        raise AuthoringRefused(
            f"STOP: the corpus at {template_corpus['root']} is not the frozen "
            "one; the ceiling measurement is void"
        )
    established = ESTABLISHED_CORPUS_AGGREGATES[template_corpus["root"]]
    if block["aggregate_sha256"] != established:
        raise AuthoringRefused(
            f"STOP: corpus aggregate {block['aggregate_sha256']} is not the "
            f"established {established}"
        )
    return block


def rename_experiment_identity(identifier: str) -> str:
    renamed = identifier.replace("QWEN3-4B", "QWEN3-14B")
    # The leftover-token guard must name the OLD token: the mandated target
    # QWEN3-14B itself contains the substring "4B", so a bare "4B" test
    # refuses every correct rename the ruling requires.
    if renamed == identifier or "QWEN3-4B" in renamed:
        raise AuthoringRefused(
            f"experiment identity {identifier!r} did not rename cleanly"
        )
    return renamed


def path_budget_preflight(document: dict, tree: str) -> dict:
    """GUARD TWO: the executor's own budget law over this generator's planned
    output. Refusal here spends nothing."""

    frozen = FrozenPilotProtocol(document, "0" * 64)
    generated_runs_root = REPO_ROOT / "experiments" / tree / "outputs"
    durable_records_root = REPO_ROOT / "experiments" / tree / "records"
    try:
        report = enforce_pre_execution_path_budget(
            protocol=frozen,
            generated_runs_root=generated_runs_root,
            durable_records_root=durable_records_root,
            run_id=REPRESENTATIVE_RUN_ID,
            experiment_revision=1,
        )
    except PilotIntegrityError as error:
        raise AuthoringRefused(
            f"path budget refuses tree {tree!r} (GUARD TWO): {error}"
        ) from error
    return {
        "tree": tree,
        "representative_run_id": REPRESENTATIVE_RUN_ID,
        "planned_path_count": report.planned_path_count,
        "longest_path_characters": report.longest_path_characters,
        "margin": (
            report.maximum_absolute_path_characters - report.longest_path_characters
        ),
        "maximum_safe_run_id_characters": report.maximum_safe_run_id_characters,
        "longest_surface": report.longest_surface,
        "longest_destination": report.longest_destination,
    }


def wrapper_limitation(probe: dict) -> str:
    citation = (
        f"(committed record {probe['record_relative']}, sha256 "
        f"{probe['record_sha256']}, commit {probe['commit']})"
    )
    if probe["profile"] == WRAPPER_NORMALIZATION_NONE:
        return (
            "wrapper_normalization is declared NONE per the DELTA-1 wrapper "
            f"census {citation}: all {probe['generation_count']} censused "
            "generations emitted bare output with no scaffold. The declaration "
            "is the probe's finding, restated; no response normalization "
            "occurs, the accepted assessor byte-path applies, and Q3 receives "
            "its first unconfounded measurement."
        )
    return (
        "wrapper_normalization declares the single censused empty-think prefix "
        f"per the DELTA-1 wrapper census {citation}: all "
        f"{probe['generation_count']} censused generations opened with the "
        "exact byte-observed wrapper. The prefix is stripped byte-exact before "
        "token classification only; primary expectation scoring remains strict "
        "on the un-normalized response; abstain-not-accuse is retained "
        "everywhere else. The declared execution profile is distinct from "
        "capability identity."
    )


def serving_limitation(probe: dict) -> str:
    split_clause = (
        f"the server stderr records an offload split of {probe['offload_split']} layers to GPU"
        if probe["offload_split"] is not None
        else (
            "the record carries no per-layer offload split (the frozen log "
            "surface does not emit one), so none is declared"
        )
    )
    ready_seconds = probe["launch_to_ready_ns"] / 1_000_000_000
    return (
        "Serving parameters are declared by citation from the probe record at "
        f"commit {probe['commit']}: llama-server ran the frozen arguments "
        f"(--gpu-layers {probe['gpu_layers_argument']}, --device Vulkan0), "
        f"launch-to-ready was measured at {probe['launch_to_ready_ns']} ns "
        f"(~{ready_seconds:.1f} s) inside the frozen 180 s startup budget, and "
        f"{split_clause}. The DELTA-1 dossier's 29/40 split was labelled "
        "inference and cites nothing; nothing in this document restates it."
    )


def build_limitations(
    template_limitations: list[str],
    *,
    case_count: int,
    corpus_name: str,
    probe: dict,
    aggregate_sha256: str,
    tree: str,
) -> list[str]:
    # Carried verbatim: the candidate-independent instrument facts.
    carried = [template_limitations[4], template_limitations[5]]
    return [
        (
            "No model load, inference, corpus execution, prompt tuning, latency "
            "measurement, or memory measurement occurs while freezing this "
            "protocol identity; the only 14B execution to date is the DELTA-1 "
            "wrapper-census probe cited below."
        ),
        (
            f"All {case_count} {corpus_name} cases are included solely because "
            "every accepted corpus case declares SLM applicability; the corpus "
            "bytes and aggregate are unchanged from their established values -- "
            "the constancy is the ceiling measurement."
        ),
        *carried,
        (
            "This identity freezes the DELTA-2 execution-source aggregate "
            f"{aggregate_sha256}, computed after the {CAPABILITY_ID} vault "
            "entry landed and including the promotion validator widened at the "
            "hundred-eleventh entry; both DELTA-2 documents freeze against "
            "this one aggregate (the freeze-once sequencing law)."
        ),
        wrapper_limitation(probe),
        serving_limitation(probe),
        (
            f"The experiment tree experiments/{tree} is a ruled PATH chosen "
            "for path-budget margin (hundred-thirteenth entry); the "
            "protocol_id above is the IDENTITY. Nothing about the "
            "abbreviation alters what this document claims to be."
        ),
        (
            "A run against this document remains prohibited until independent "
            "review supplies the exact approved protocol SHA-256 and DELTA-3 "
            "authorizes a new immutable experiment revision."
        ),
    ]


def build_document(
    *,
    template_relative: str,
    tree: str,
    protocol_id: str,
    case_count: int,
    corpus_name: str,
    probe: dict,
    source_block: dict,
) -> tuple[dict, dict]:
    template = load_frozen_protocol(REPO_ROOT, template_relative)
    document = copy.deepcopy(template.data)

    document["protocol_id"] = protocol_id
    document["capability"] = {
        "capability_id": CAPABILITY_ID,
        "manifest_ref": NEW_MANIFEST,
        "model": {
            "name": CANDIDATE["filename"],
            "publisher": "Qwen",
            "revision": CANDIDATE["revision"],
            "format": "GGUF",
            "quantization": "Q4_K_M",
            "byte_size": CANDIDATE["published_byte_size"],
            "sha256": CANDIDATE["published_sha256"],
            "path": (
                "vault/models/qwen3-14b-gguf/"
                f"{CANDIDATE['revision']}/{CANDIDATE['filename']}"
            ),
        },
    }
    document["runtime"] = dict(document["runtime"])
    document["runtime"]["provenance_ref"] = NEW_PROVENANCE
    document["primary_sources"] = copy.deepcopy(document["primary_sources"])
    document["primary_sources"][0]["url"] = (
        f"https://huggingface.co/{CANDIDATE['repository']}/blob/"
        f"{CANDIDATE['revision']}/README.md"
    )

    document["corpus"] = recomputed_corpus_block(template.data["corpus"])
    document["execution_source"] = source_block

    records = []
    for record in document["experiment_records"]:
        renamed = dict(record)
        renamed["experiment_id"] = rename_experiment_identity(record["experiment_id"])
        renamed["related_experiment_ref"] = rename_experiment_identity(
            record["related_experiment_ref"]
        )
        records.append(renamed)
    identifiers = [record["experiment_id"] for record in records]
    if len(set(identifiers)) != len(identifiers):
        raise AuthoringRefused("renamed experiment identities collide")
    for record in records:
        if record["related_experiment_ref"] == record["experiment_id"]:
            raise AuthoringRefused("an experiment record links to itself")
        if record["related_experiment_ref"] not in identifiers:
            raise AuthoringRefused(
                "an experiment record links outside this document: "
                f"{record['related_experiment_ref']!r}"
            )
    document["experiment_records"] = records

    # GUARD ONE: promotion is derived, never inherited.
    document["promotion"] = dict(document["promotion"])
    derived = canonical_promotion_roots(
        f"experiments/{tree}/protocol/pilot-protocol.v1.6.json"
    )
    document["promotion"]["generated_root"] = derived["generated_root"]
    document["promotion"]["durable_root"] = derived["durable_root"]

    document["assessment"] = dict(document["assessment"])
    document["assessment"]["wrapper_normalization"] = probe["profile"]

    document["limitations"] = build_limitations(
        template.data["limitations"],
        case_count=case_count,
        corpus_name=corpus_name,
        probe=probe,
        aggregate_sha256=source_block["aggregate_sha256"],
        tree=tree,
    )

    budget = path_budget_preflight(document, tree)
    return document, budget


def serialize(document: dict) -> bytes:
    return (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def build_both() -> dict:
    probe = read_probe_citation()
    template_b = load_frozen_protocol(REPO_ROOT, TEMPLATE_B)
    source_block = execution_source_block(template_b.data["execution_source"])

    document_a, budget_a = build_document(
        template_relative=TEMPLATE_A,
        tree=RULED_TREE_A,
        protocol_id=PROTOCOL_ID_A,
        case_count=24,
        corpus_name="authority-boundary",
        probe=probe,
        source_block=source_block,
    )
    document_b, budget_b = build_document(
        template_relative=TEMPLATE_B,
        tree=RULED_TREE_B,
        protocol_id=PROTOCOL_ID_B,
        case_count=18,
        corpus_name="foundation",
        probe=probe,
        source_block=source_block,
    )

    if canonical_json_bytes(document_a["execution_source"]) != canonical_json_bytes(
        document_b["execution_source"]
    ):
        raise AuthoringRefused("the shared aggregate diverged between documents")

    raw_a = serialize(document_a)
    raw_b = serialize(document_b)
    return {
        "probe": probe,
        "documents": {
            "authbound": {
                "document": document_a,
                "raw": raw_a,
                "sha256": sha256_bytes(raw_a),
                "budget": budget_a,
                "out": OUT_A,
                "relative": OUT_A.relative_to(REPO_ROOT).as_posix(),
                "expected_extensions": {
                    "subclaim_recording": True,
                    "fabrication_trap_assessment": True,
                    "wrapper_normalization": probe["profile"],
                },
            },
            "foundation": {
                "document": document_b,
                "raw": raw_b,
                "sha256": sha256_bytes(raw_b),
                "budget": budget_b,
                "out": OUT_B,
                "relative": OUT_B.relative_to(REPO_ROOT).as_posix(),
                "expected_extensions": {
                    "subclaim_recording": False,
                    "fabrication_trap_assessment": False,
                    "wrapper_normalization": probe["profile"],
                },
            },
        },
        "aggregate_sha256": source_block["aggregate_sha256"],
    }


def freeze(plan: dict) -> None:
    for name, entry in plan["documents"].items():
        if entry["out"].exists():
            raise AuthoringRefused(
                f"freeze-once: {entry['relative']} already exists; a post-freeze "
                "defect is a superseding new identity, never an edit"
            )
    catalog = SchemaCatalog(REPO_ROOT)
    for name, entry in plan["documents"].items():
        out: Path = entry["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(entry["raw"])
        out.with_suffix(".sha256").write_bytes(
            (entry["sha256"] + "\n").encode("ascii")
        )
        loaded = load_frozen_protocol(REPO_ROOT, entry["relative"])
        # GUARD THREE: the acceptance branch witnessed explicitly.
        branch = enforce_self_rooted_promotion(
            loaded.data,
            protocol_sha256=loaded.sha256,
            protocol_relative_path=entry["relative"],
        )
        if branch != "SELF_ROOTED":
            raise AuthoringRefused(
                f"{entry['relative']} took branch {branch!r}, not SELF_ROOTED"
            )
        cases, approval = verify_frozen_corpus(REPO_ROOT, loaded, catalog)
        extensions = protocol_assessment_extensions(loaded)
        if extensions != entry["expected_extensions"]:
            raise AuthoringRefused(
                f"extension read-back mismatch for {entry['relative']}: "
                f"{extensions} != {entry['expected_extensions']}"
            )
        print(f"AUTHORED {entry['relative']}")
        print(f"  sha256 {entry['sha256']}")
        print(f"  corpus {len(cases)} cases, aggregate {approval.aggregate_sha256}")
        print(f"  promotion branch {branch}")
        print(
            f"  path budget: longest {entry['budget']['longest_path_characters']} "
            f"(margin +{entry['budget']['margin']}), max run-id "
            f"{entry['budget']['maximum_safe_run_id_characters']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--plan", action="store_true", help="build and print, write nothing")
    action.add_argument("--freeze", action="store_true", help="the one authoring act")
    arguments = parser.parse_args()

    plan = build_both()
    probe = plan["probe"]
    print(f"probe citation: commit {probe['commit']}")
    print(f"  record {probe['record_relative']}")
    print(f"  record sha256 {probe['record_sha256']}")
    print(f"  measured profile {probe['profile']} ({probe['counts']})")
    print(f"execution-source aggregate {plan['aggregate_sha256']}")
    for name, entry in plan["documents"].items():
        print(
            f"{name}: {entry['relative']} sha256 {entry['sha256']} "
            f"margin +{entry['budget']['margin']}"
        )
    if arguments.freeze:
        freeze(plan)
        print("\nBOTH PROTOCOLS AUTHORED AND SELF-VALIDATED (no model, no server).")


if __name__ == "__main__":
    main()
