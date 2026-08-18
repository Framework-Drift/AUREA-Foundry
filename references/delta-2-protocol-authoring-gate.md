# DELTA-2 -- PROTOCOL AUTHORING GATE: HELD CLOSED, NOTHING FROZEN

**Pass**: DELTA-2 specification, hundred-twelfth entry (PATH v138), under the
self-rooted-promotion law at `4e00f39`.
**Parent read from the reflog at start**: `7920790` (`closeout review`), on
`e1bbe8f`. The handoff expected `e1bbe8f` plus the probe's commit(s).
**Verdict**: **NO PROTOCOL AUTHORED. NO DOCUMENT FROZEN. The gate is closed.**

The handoff's gate is unconditional: no protocol may freeze until the probe's
committed record exists, and the declared normalization profile is read from
that record by citation, never from the handoff and never from expectation.
The probe has not run. This pass therefore spends nothing and freezes nothing,
and records what it independently verified so the authoring act is mechanical
once the gate opens.

---

## 1. Preconditions

### 1.1 Artifact -- VERIFIED

The downloaded GGUF was hashed in this lane, from the file, at this pass:

```
$ sha256sum vault/models/qwen3-14b-gguf/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf
500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0 *vault/models/qwen3-14b-gguf/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf
```

Byte size on disk: **9,001,752,960** -- equal to the published size. The digest
equals the ratified value recorded at
`references/delta-1-hardware-census-and-candidate-dossier.md:183`,
`500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0`. **Match on
both size and digest.** No STOP on this precondition.

Note the standing of this measurement: DELTA-1 section 2.5 requires the verified
local digest to be recorded *in the probe's own commit*, "because a digest
recorded before verification would be a claim rather than a measurement." This
document records a verification, not a substitute for that one; the probe still
verifies the artifact itself inside its own preflight before it begins.

### 1.2 Probe record -- ABSENT. THIS IS THE GATE.

- `experiments/qwen3-14b-wrapper-probe-v1/` **does not exist**. That is the
  probe root the frozen instrument declares (`src/probe_delta1_wrapper_census.py`),
  and the durable artifacts it would write are
  `records/wrapper-census.v1.json` and `records/wrapper-census.v1.sha256`.
- No commit after `e1bbe8f` is a probe record. The one commit that exists,
  `7920790`, adds a single file -- `references/foundry-closeout-review.md`, a
  gamma-era closeout of `c1930d6` and `e61ad57`. It is unrelated to DELTA-1's
  probe and contains no measurement of the candidate.
- Consequently there is **no `measured_normalization_profile` to cite**, and no
  commit hash to cite it by. Protocol A's extension set and Protocol B's
  `wrapper_normalization` declaration are both reads from that absent value.

The instrument itself is frozen and ready (`5cef5fb`, refusal added at
`3ba780c`); what is missing is its execution, which is DELTA-1's authorization
to spend, not this pass's.

**Host state, measured now**: 6,276 MiB available physical memory of 15,479 MiB
total. The probe's preflight requires 9,500 MiB and would **REFUSE** at this
moment -- a refusal that begins nothing and spends nothing, exactly as `3ba780c`
intends. DELTA-1 section 3 already recorded that a quieter host is a
precondition, and it is still unmet.

---

## 2. What was verified anyway -- the candidate-independent facts

These hold regardless of what the probe measures, so they were established now
rather than after the gate opens.

### 2.1 Corpus aggregates -- BOTH MATCH, no STOP

Recomputed with the executor's own `_identity_aggregate` and `case_ref` over the
real corpus bytes:

| corpus | cases | recomputed aggregate | established value | verdict |
|---|---|---|---|---|
| authority-boundary v1.0.0 | 24 | `93f3a849b828fdeec36394139a43387b977c882182af1757e4d18a0489ace30e` | same | **MATCH** |
| foundation (candidate-capability-evaluation) v1.0.0 | 18 | `cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348` | same | **MATCH** |

Neither corpus moved. The ceiling measurement stays valid and the constancy that
IS the measurement is intact.

### 2.2 Era honesty -- intact

Working tree clean at start and at end of this pass. The grandfathered pair
hashes to exactly the closed set in `real_model_pilot.py`:

- `experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json` -> `9face257c39af3ca9d1544b57a47ea9c6e79d4870bcdfaa5092d56ac7878c7d5`
- `experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json` -> `1dbdcefb908b1b7341be90e67ad353b4dceef795e9377fe3513c1ede2e1874f7`

Both are members of `GRANDFATHERED_LITERAL_ROOT_PROTOCOLS`; the set remains
closed at two. No gamma-era record or sidecar was read for modification or
written.

### 2.3 Suite -- 339 green, zero failures, zero skips

```
$ python -m unittest discover -s tests -q
Ran 339 tests in 77.646s
OK
```

Plain `OK` (not `OK (skipped=N)`) is the zero-skip witness. This pass added no
test because it authored nothing to pin. CRLF contribution: **0** -- no file in
the repository was written by this pass except this record, authored LF.

*Lane note:* `pytest` is not installed in `.venv` or on the runtime interpreter;
the suite runs through `unittest`, which is the declared lane for this repo.

### 2.4 The declaration vocabulary seam -- clean

Worth confirming before the gate opens, because a mismatch here would be a STOP
discovered too late. The probe's `declared_profile()` returns exactly one of
`"EXACT_CENSUSED_EMPTY_THINK_PREFIX"`, `"NONE"`, or a STOP. The loader's closed
`WRAPPER_NORMALIZATION_VALUES` is exactly
`{"NONE", "EXACT_CENSUSED_EMPTY_THINK_PREFIX"}`. **Both non-STOP probe outcomes
are directly declarable with no translation.** The probe's two STOP branches --
an uncensusable form, or a conditional wrapper that is recognized on some
generations and bare on others -- remain STOPs owned by DELTA-1, as the handoff
states.

### 2.5 Fresh execution-source aggregate at HEAD

Over the same 14 bound files the v1.6 documents declare:

- v1.6 frozen aggregate: `bdce1afca30684c0b4d398fbdce41e98794396897911de55a85b8d7f52d5a970`
- recomputed at HEAD: `125e1c5118fed64e1c3aa9617c6e30eb01688de24b2597a742c9f31c7d2c5b10`

Exactly two bound files moved, and they are exactly the two the widening at
`4e00f39` touched: `src/aurea_foundry/real_model_pilot.py` and
`src/run_qwen_pilot.py`. Nothing else drifted. This value is recorded as an
observation of the tree at this commit, **not** as the aggregate DELTA-2 will
freeze -- see finding 3.2, which changes the bound file list and therefore the
aggregate.

---

## 3. Three findings that would have blocked the freeze even with the probe record in hand

The handoff asks for the path-budget arithmetic and the authoring-mechanism
statement. Working them out produced three blockers that are independent of the
probe, and that a pass holding a fresh probe record would otherwise have hit at
freeze time.

### 3.1 The path budget REFUSES the natural self-rooted tree for Protocol A

Measured with the executor's own `planned_execution_paths`, against this
repository root `C:\Projects\AUREA-Foundry` (25 characters), budget 259
absolute, corrected for the 14B experiment IDs (each one character longer than
its 4B predecessor: `EXP-QWEN3-14B-AUTHBOUND-TEMPZERO-001` is 36,
`EXP-QWEN3-14B-FOUNDATION-TEMPZERO-001` is 37).

**Protocol A -- authority-boundary, 24 cases:**

| candidate tree | len | longest durable | margin | longest generated (13-char run ID) | max run ID |
|---|---|---|---|---|---|
| `qwen3-14b-authority-boundary-v1` | 31 | 267 | **-8** | 270 | 2 |
| `qwen3-14b-authbound-v1` | 22 | 258 | +1 | 261 | 11 |
| `qwen3-14b-ab-v1` | 15 | 251 | +8 | 254 | 18 |

**Protocol B -- foundation, 18 cases:**

| candidate tree | len | longest durable | margin | longest generated (13-char run ID) | max run ID |
|---|---|---|---|---|---|
| `qwen3-14b-foundation-v1` | 23 | 257 | +2 | 260 | 12 |
| `qwen3-14b-pilot-v1` | 18 | 252 | +7 | 255 | 17 |

The naming that mirrors the existing trees --
`experiments/qwen3-14b-authority-boundary-v1` -- **is refused**: its longest
durable path is 267 characters against a 259 budget, over by 8. The durable
surface carries no `{run_id}`, so this cannot be rescued by shortening the run
ID the way the generated surface can; the tree name itself must be shorter.

Why this did not bite before: the AUTHBOUND v1.6 document fits today *only
because it is grandfathered onto the foundation's 17-character tree*. Re-rooting
that same 4B document at its own 30-character tree gives a longest durable path
of 266 -- already over budget by 7. **The records-root defect was, incidentally,
what kept the AUTHBOUND paths inside the budget.** The self-rooted law removes
that accident, and the 24-case corpus's longer case refs
(`CEC-AUTHBOUND-IEC-01C` against `CEC-FOUNDATION-001`) make Protocol A the
binding surface.

Recommendation, stated but not taken: `qwen3-14b-ab-v1` and `qwen3-14b-pilot-v1`
are the safe pair (margins +8 and +7, run IDs up to 18 and 17). The +1 and +2
options are inside budget but fragile -- every margin here is measured against a
25-character repository root, and a deeper checkout consumes the margin
directly. The ruling that mints these names should choose knowing that.

The longest surface in every row is `candidate_message`, generated and durable
alike, at
`raw-evidence/TEMPERATURE_ZERO_REPEATABILITY/attempt-1/candidate-messages/EVID-...`.

### 3.2 The 14B capability vault entry does not exist

Bound execution-source files 13 and 14 are
`vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-manifest.v1.json`
and `.../runtime-provenance.v1.json` -- the **incumbent's** identity. The
handoff requires candidate identity throughout: the ratified artifact digest,
publisher identity, and license. `vault/capabilities/` holds only
`CAP-QWEN3-0.6B-GGUF-Q8-0-001` and `CAP-QWEN3-4B-GGUF-Q4-K-M-001`. There is no
14B capability manifest and no 14B runtime-provenance record, and `dossiers/`
holds only the 4B dossier.

This is a sequencing consequence, not a detail: the two 14B vault files are
bound execution source, so authoring them **changes the shared aggregate**. Under
the freeze-once sequencing law the aggregate must stabilize before either
identity freezes against it, so the vault entry has to land *before* the
authoring act, not alongside it. The aggregate recorded in section 2.5 is
therefore explicitly not the one DELTA-2 will freeze.

### 3.3 Serving parameters are not a census constant -- they are a probe reading

The handoff names "29/40 GPU layers" as a serving parameter from the census. The
frozen runtime the probe reuses pins `--gpu-layers auto`, not `29`. The 29/40
split is DELTA-1's inference over the census arithmetic, and it is labelled
INFERENCE there. What actually gets offloaded is decided by llama.cpp at load
and is observable only in the probe's `--list-devices` control and server
stderr, both of which the probe captures into its record.

So the probe record is the citation source for the **serving parameters** as
well as the wrapper profile. Declaring `29` in a protocol document before the
probe reports would be exactly the read-from-expectation the gate forbids.

---

## 4. Authoring-mechanism statement

**Finding: the gamma-2 generator does not honestly generalize. A new sibling
generator beside it is the stated call.**

`src/author_m5_gamma2_protocols.py` is the precedent and its self-validation
posture is the right one -- create-only refusal, read-back through the guarded
`load_frozen_protocol`, `verify_frozen_corpus` against real corpus bytes, and an
extension read-back asserted against declared intent. That posture should be
carried forward intact. What cannot be carried forward is the body:

1. **It is hardcoded into the two 4B trees.** `FOUNDATION_OUT` and
   `AUTHBOUND_OUT` are module constants naming
   `experiments/qwen3-4b-pilot-v1/...` and
   `experiments/qwen3-4b-authority-boundary-v1/...`.
2. **It never sets `promotion`.** Both documents are deep copies of the v1.5
   foundation template, and `promotion` is inherited untouched -- which is
   precisely how the AUTHBOUND records-root defect was created, and precisely
   what the self-rooted law at `4e00f39` now refuses. A generalized generator
   must *set* `promotion` from `canonical_promotion_roots()` rather than inherit
   it. That is a change in kind, not a parameterization.
3. **It inherits the incumbent's identity wholesale** -- model path, vault
   references, and the 4B `capability-manifest` binding come along with the
   template copy (see 3.2).
4. **It hardcodes the corpus counts and the identity rename**, `18`/`24` and a
   `FOUNDATION` -> `AUTHBOUND` string replacement over experiment IDs.

Bending the frozen original around all four would rewrite most of it while
leaving its name claiming a gamma-2 provenance it no longer has. The honest form
is a new generator beside it, with two additions the original had no need of: a
**path-budget preflight** over the planned self-rooted trees (finding 3.1 shows
this is a live refusal, not a formality) and an explicit
`enforce_self_rooted_promotion` assertion on its own output, so the law's
acceptance branch is witnessed by the generator before anything is written.

The original stays frozen and untouched, as the gamma-era record it is.

---

## 5. STOP set -- disposition

| STOP condition | disposition |
|---|---|
| artifact digest mismatches | **clear** -- verified equal, section 1.1 |
| probe profile defies declaration in the existing vocabulary | **not reachable** -- no profile exists; the seam is clean if one arrives (2.4) |
| either corpus aggregate moves | **clear** -- both match, section 2.1 |
| path budget refuses the self-rooted trees | **FIRES for the natural naming**; arithmetic in 3.1, viable names given |
| generator cannot self-validate without weakening the loader's law | **not reached** -- no generator written; the law is not weakened because nothing was authored |

---

## 6. What opens the gate

In order:

1. Free host memory above 9,500 MiB and run DELTA-1's frozen probe, once. Commit
   its record --
   `experiments/qwen3-14b-wrapper-probe-v1/records/wrapper-census.v1.json` plus
   its sidecar -- together with the artifact verification, per DELTA-1
   section 2.5. That commit hash becomes the citation.
2. Rule on the tree names, with 3.1's arithmetic in hand.
3. Author the 14B capability vault entry, so the bound source list is complete
   and the shared aggregate can stabilize (3.2).
4. Then, and only then, author the two protocols against the profile and serving
   parameters **read from the probe record by citation**.

Nothing in this pass presumes what the probe will find. If it finds bare output,
Q3 gets its first unconfounded measurement and `NONE` is the honest declaration;
if it finds the censused wrapper, the declaration is that finding restated; if it
finds a third thing, DELTA-1's STOP owns it and DELTA-2 does not proceed.
