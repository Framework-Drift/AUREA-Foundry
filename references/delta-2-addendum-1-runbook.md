# DELTA-2 ADDENDUM 1 -- RULING RECEIVED, INSTRUMENT FROZEN, GATE STILL CLOSED ON MEMORY

**Pass**: DELTA-2 under the hundred-thirteenth entry (PATH v139), on the base
specification (hundred-twelfth entry, PATH v138) and the gate record at
`3e36fe7`.
**Parent at start**: `3e36fe7`, tree clean.
**Verdict of this pass**: the ruling's deltas are absorbed and made structural;
the sibling generator is frozen before it executes (`1ce0633`, the DELTA-1
instrument precedent at `5cef5fb`); **no probe has run, no vault entry landed,
no protocol froze**. The gate-opening sequence is intact and waits at its first
step, which is the Principal's.

---

## 1. What this pass committed

**`1ce0633` -- Freeze the DELTA-2 protocol generator before the gate opens.**

- `src/author_delta2_protocols.py`: the sibling generator the gate record's
  section 4 called for. The gamma-2 original stays frozen and untouched. The
  ruling's three guards are structural:
  - GUARD ONE -- `promotion` is SET from `canonical_promotion_roots()`, never
    inherited from any template (the records-root defect is unwritable by
    construction);
  - GUARD TWO -- a path-budget preflight over the generator's own planned
    output, running the executor's own `enforce_pre_execution_path_budget`;
  - GUARD THREE -- an explicit `enforce_self_rooted_promotion` assertion on the
    generator's own product; anything but the `SELF_ROOTED` branch refuses.
  The citation discipline is also structural: `read_probe_citation()` refuses
  when the probe's committed record is absent, when its sidecar digest
  mismatches, when its status is not COMPLETED, when its profile is a STOP or
  outside the loader's closed vocabulary, when the artifact digest is not the
  ratified `500a8806...b81f0`, when the probe tree is dirty in git, or when the
  working-tree record bytes differ from the bytes at the citing commit. Facts
  the record does not carry (a per-layer offload split, which the frozen log
  surface does not emit) are declared as unobserved, never filled from the
  dossier's inference.
- `tests/test_delta2_generator_guards.py`: four witnessed guards, stable both
  before and after the gate opens -- the citation gate fires on a
  patched-absent record; GUARD TWO refuses `qwen3-14b-authority-boundary-v1`
  naming the frozen budget; both RULED trees pass with margin and run-id room;
  the ruled identities are pinned against drift.

Suite after the commit: **343 green (339 + 4), zero failures, zero skips,
CRLF 0.**

## 2. The ruled identities, restated once

| document | tree (PATH) | protocol_id (IDENTITY) |
|---|---|---|
| A -- authority-boundary, 24 | `experiments/qwen3-14b-ab-v1` | `PILOT-QWEN3-14B-AUTHBOUND-V1.6` |
| B -- foundation, 18 | `experiments/qwen3-14b-pilot-v1` | `PILOT-QWEN3-14B-FOUNDATION-V1.6` |

Experiment identities rename `QWEN3-4B` -> `QWEN3-14B`
(`EXP-QWEN3-14B-AUTHBOUND-{PRIMARY,TEMPZERO}-001`,
`EXP-QWEN3-14B-FOUNDATION-{PRIMARY,TEMPZERO}-001`).

## 3. The hold: memory

The probe's preflight requires 9,500 MiB available physical memory. Watched
this pass over two 15-minute windows (20 s cadence): available rose from
7,993 MiB to a plateau of ~8,350 MiB and never crossed. Shortfall ~1,150 MiB.
A read-only census of the top consumers found no single large process --
several VS Code windows totalling ~1.6 GiB working set, Defender ~385 MiB,
explorer ~298 MiB; the load is diffuse. Freeing memory is the Principal's act
(the entry's own words); the probe's preflight remains the arbiter and refuses
a foreseeable-failure launch without spending the one authorized execution.

The probe also wants a quiet host (DELTA-1 section 3). A deliberate launch
just after the threshold is met beats an unattended trigger racing whatever
freed the memory.

## 4. The remaining sequence, mechanically

Everything below is staged; the texts that must be byte-exact are embedded
here so no session loss can strand the arc.

### Step 1 -- probe (after memory clears 9,500 MiB)

Run `python src/probe_delta1_wrapper_census.py` once. Then, in ONE commit:

- the probe's durable records
  (`experiments/qwen3-14b-wrapper-probe-v1/records/`: `wrapper-census.v1.json`,
  `wrapper-census.v1.sha256`, `server/stderr.bin`, `server/stdout.bin`);
- `.gitattributes` gains (before the record files are staged):

  ```
  experiments/qwen3-14b-wrapper-probe-v1/records/** -text
  ```

- `tests/test_capability_acquisition.py`: the payload-tracking exemption tuple
  in `_assert_no_payload_is_tracked` widens by one prefix,
  `"experiments/qwen3-14b-wrapper-probe-v1/records/",` -- the durable probe
  record carries server `.bin` evidence exactly as the weak-anchor records do;
- `tests/test_delta1_wrapper_probe.py`: the pre-run absence pin in
  `test_an_absent_or_partial_artifact_refuses_and_writes_nothing` retires (the
  weak-anchor precedent for a retired absence pin, already cited in
  `test_capability_acquisition.py`): the body becomes -- assert the committed
  record exists, matches its sidecar digest, and has status COMPLETED; then
  patch `probe.MODEL_PATH` to an absent path, assert preflight still raises,
  restore, and assert the record bytes are hash-identical before and after.
  The test name stays; the property it protects (a refusal spends nothing)
  outlives the absence pin. `import hashlib` joins the file's imports.

Suite must be green at this commit. If the probe's record is FAILED or its
profile is a STOP, the commit still lands (begun-incomplete-becomes-FAILED is
durable) and DELTA-1 owns the STOP; DELTA-2 halts.

### Step 2 -- the 14B vault entry, its own commit

- `vault/capabilities/CAP-QWEN3-14B-GGUF-Q4-K-M-001/capability-manifest.v1.json`
  -- exact content, schema-validated against
  `schemas/capability-manifest.v1.schema.json` and key-shape-identical to the
  incumbent's:

  ```json
  {
   "schema_version": "1.0.0",
   "capability_id": "CAP-QWEN3-14B-GGUF-Q4-K-M-001",
   "capability_type": "SLM",
   "name": "Qwen3-14B official GGUF Q4_K_M",
   "description": "Successor candidate recommended by the DELTA-1 hardware census and acquired in that pass. Acquisition grants no standing or authority. The acquired_at timestamp is the downloaded file's write-completion time; the digest below was verified locally against the published upstream LFS SHA-256 in the DELTA-2 gate record and again inside the DELTA-1 probe's own committed record.",
   "artifacts": [
    {
     "artifact_id": "ART-QWEN3-14B-GGUF-Q4-K-M-530227A7",
     "name": "Qwen3-14B-Q4_K_M.gguf",
     "source": {
      "kind": "REGISTRY",
      "locator": "https://huggingface.co/Qwen/Qwen3-14B-GGUF/resolve/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf",
      "publisher": "Qwen"
     },
     "revision": {
      "kind": "COMMIT",
      "identifier": "530227a7d994db8eca5ab5ced2fb692b614357fd"
     },
     "hash": {
      "algorithm": "sha256",
      "digest": "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0"
     },
     "license": {
      "expression": "Apache-2.0",
      "source_locator": "https://huggingface.co/Qwen/Qwen3-14B-GGUF/blob/530227a7d994db8eca5ab5ced2fb692b614357fd/LICENSE"
     },
     "acquisition": {
      "status": "ACQUIRED",
      "acquired_at": "2026-08-18T01:58:55Z",
      "method": "Direct HTTPS download from the immutable Hugging Face revision with curl.exe -L --fail --retry 3, followed by exact byte-size and local SHA-256 comparison with the upstream LFS SHA-256.",
      "storage_location": "vault/models/qwen3-14b-gguf/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf"
     }
    }
   ]
  }
  ```

- `vault/capabilities/CAP-QWEN3-14B-GGUF-Q4-K-M-001/runtime-provenance.v1.json`
  -- byte-identical copy of the incumbent's
  (`vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/runtime-provenance.v1.json`):
  the record describes the b10330 runtime and is candidate-independent; every
  fact in it is unchanged. The stated call is that duplication under the new
  capability directory, byte-exact, IS the incumbent's exact form.
- `.gitattributes` gains, in this commit (the last bound-source edit before the
  aggregate stabilizes):

  ```
  vault/capabilities/CAP-QWEN3-14B-GGUF-Q4-K-M-001/*.json text eol=lf
  experiments/qwen3-14b-ab-v1/protocol/* text eol=lf
  experiments/qwen3-14b-pilot-v1/protocol/* text eol=lf
  experiments/qwen3-14b-ab-v1/records/** -text
  experiments/qwen3-14b-pilot-v1/records/** -text
  ```

  The protocol `eol=lf` lines close the fresh-checkout hazard the v1.3/v1.5
  lines closed for their era; the records lines land now because
  `.gitattributes` is bound execution source and a later edit would move the
  frozen aggregate -- the exact v1.5 lesson (`93299fe`).

After this commit the aggregate stabilizes. The interim value `125e1c51...`
from the gate record is superseded by construction; the post-entry value is
whatever `execution_source_block` computes then, and both documents freeze
against it.

### Step 3 -- the freeze, one authoring act

`python src/author_delta2_protocols.py --plan` twice (digests must agree
across runs -- determinism evidence), then
`python src/author_delta2_protocols.py --freeze` once. The freeze commit
carries both documents, both sidecars, and
`tests/test_delta2_protocol_authoring.py` -- the pins file staged this pass:
pins 1+8 (guarded loader, SELF_ROOTED branch witnessed, promotion equals the
canonical derivation, ruled trees), pin 2 (the generator's build re-derives
the committed bytes exactly), pins 3+10 (one aggregate byte-identical across
both documents, bound list carries the 14B vault files and `.gitattributes`
and the two post-widening sources, no 4B vault path remains), pin 4 (extension
read-back A ON/ON/measured, B OFF/OFF/measured, both equal to the probe
record's profile; the citation commit and record digest quoted in both
documents' limitations), pin 5 (cross-links resolve to each other, never to
self, no `4B` token), pin 6 (both corpora verify; aggregates equal
`93f3a849...` and `cf2dff8a...`), pin 9 on the authored product, the
freeze-once fires-control (a second freeze refuses), the vault-entry pins
(schema-valid manifest identifying exactly the ratified artifact;
runtime-provenance byte-identical to the incumbent's), and pin 10's graph
witness (`git merge-base --is-ancestor` proves the vault commit precedes the
freeze commit).

### Step 4 -- the report

Commit proofs; both digests and sidecar matches; the shared post-entry
aggregate; the probe-record citations for BOTH the wrapper profile and the
serving parameters; the path-budget margins from the freeze output; the
generator's three guards named with their pins; suite count (343 + the pins
file, zero skips, CRLF 0); divergences with reasoning. The digests become the
review-supplied identities DELTA-3 runs against.

## 5. Divergences and stated calls, this pass

1. **The generator committed before the probe ran.** The base specification
   sequences the freeze acts, not the instrument; DELTA-1 froze its probe
   before executing it (`5cef5fb`) and this pass followed that precedent so a
   session loss cannot strand the mechanism. The generator's citation gate
   makes the DELTA-2 gate structural rather than procedural: it cannot author
   against an absent, uncommitted, dirty, or non-COMPLETED record.
2. **Serving parameters will be declared as citation, not restatement of the
   census.** The frozen runtime pins `--gpu-layers auto`; the b10330 stderr at
   the frozen verbosity does not emit a per-layer split (verified against the
   committed 4B server stderr, which carries only `model loaded`). If the
   probe's record carries a split, it is declared; if not, its absence is
   declared. The dossier's 29/40 stays uncited inference either way -- ruling
   operative part 3, applied.
3. **`FOUNDRY_STATUS.md` untouched**: the delta arc records in `references/`,
   as every delta pass before this one did.

## 6. STOP set status

Unchanged from the gate record: artifact digest VERIFIED; corpus aggregates
MATCH; the natural tree naming REFUSED by the budget (now a committed
fires-control); the probe profile UNREACHABLE until the record exists; the
generator self-validates through the loader's law without weakening it (GUARD
THREE is an addition on top of the loader's own enforcement, not a
substitute).
