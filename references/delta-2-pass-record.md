# DELTA-2 -- PASS RECORD: PROBE CENSUSED, VAULT LANDED, BOTH PROTOCOLS FROZEN

**Pass**: DELTA-2 under the hundred-fourteenth entry (PATH v140), executing the
addendum-1 runbook (`references/delta-2-addendum-1-runbook.md`, committed at
`e814e05`) as written.
**Parent at start**: `e814e05`, reflog verified, tree clean.
**Verdict**: the gate opened on measurement and the whole staged sequence
completed. The DELTA-1 probe ran once and COMPLETED with a uniform census; the
14B vault entry landed; both DELTA-2 protocol identities froze against the one
stabilized aggregate. Suite **355 green (343 + 12), zero failures, zero
skips**; every ruled text file lands LF.

---

## 1. The memory gate

Three stable readings with the probe's own instrument
(`measure_available_memory_mib`, GlobalMemoryStatusEx), 20 s cadence:
**9,598 / 9,628 / 9,634 MiB** -- all clear of the non-revisable 9,500 MiB
threshold. The probe was launched deliberately, immediately after the third
reading, per the runbook's own section 3. The probe's own preflight remained
the arbiter and passed.

## 2. Commit proofs

| commit | carries |
|---|---|
| `3f78b31` | the probe's durable record (4 files, staged byte-exact under `records/** -text`), the probe-records `.gitattributes` line, the payload-exemption widening in `test_capability_acquisition.py`, the retired absence pin in `test_delta1_wrapper_probe.py` (name kept, refusal-spends-nothing property kept, `hashlib` joined the imports) |
| `aa36836` | the 14B vault entry (manifest byte-exact from the runbook, sha256 `b184f61a621cf3e9689945b8373b4283b8e57b248153a09c8d3614d467033421`; runtime-provenance byte-identical to the incumbent's, sha256 `9f0d736c452334cf4c276fa393ff34b06a7d44fe9444da4d362d11b8b244f31d` both sides) plus the five staged `.gitattributes` lines -- the last bound-source edit before the aggregate stabilized |
| `60f3fc7` | the generator amendment (divergence 1 below) |
| `dbff0da` | the freeze: both documents, both sidecars, and the pins file `tests/test_delta2_protocol_authoring.py` |
| `b02f11c` | the protocol-population census widening 7 -> 9 (divergence 2 below) |

Graph witness: `git merge-base --is-ancestor aa36836 dbff0da` holds and is now
a committed pin (`PinTenGraphWitness`); the aggregate stabilized before either
identity froze against it.

## 3. The probe's committed record, cited

- Record `experiments/qwen3-14b-wrapper-probe-v1/records/wrapper-census.v1.json`,
  sha256 `b3d0c66de1ae88f6ff9e60f78f1b58dfe173d8d46eee188c3e4d2429df846212`,
  sidecar MATCH, status COMPLETED, citing commit `3f78b31`.
- **Wrapper profile**: all 36 of 36 censused generations
  `RECOGNIZED_EXACT_CENSUSED_WRAPPER`; declared profile
  `EXACT_CENSUSED_EMPTY_THINK_PREFIX`, no STOP. Both documents declare exactly
  this, by citation.
- **Serving parameters**, by citation from the same record: llama-server ran
  the frozen arguments (`--gpu-layers auto`, `--device Vulkan0`);
  launch-to-ready measured 4,296,999,999 ns (~4.3 s) inside the frozen 180 s
  startup budget; **the record carries no per-layer offload split** (the
  frozen log surface does not emit one at this verbosity), so none is
  declared -- absence as absence. The dossier's 29/40 stays uncited inference,
  ruling operative part 3 applied as staged.
- The artifact digest inside the record equals the ratified
  `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0`
  at revision `530227a7d994db8eca5ab5ced2fb692b614357fd`.

## 4. The frozen identities -- the review-supplied values DELTA-3 runs against

| document | tree (PATH) | protocol_id (IDENTITY) | sha256 (= sidecar) | budget |
|---|---|---|---|---|
| A -- authority-boundary, 24 | `experiments/qwen3-14b-ab-v1` | `PILOT-QWEN3-14B-AUTHBOUND-V1.6` | `e7e61f95ce63feb1de76162d4c155502d6989b420b07d83564df970031c13522` | longest 254, margin +5, max run-id 18 |
| B -- foundation, 18 | `experiments/qwen3-14b-pilot-v1` | `PILOT-QWEN3-14B-FOUNDATION-V1.6` | `347a9efde489040e4b0bdad12fc1d157724370c9b314ddc945026926e1af3929` | longest 255, margin +4, max run-id 17 |

Determinism: two independent `--plan` runs and the one `--freeze` produced
identical digests (three agreeing derivations); the pin
`PinTwoTheBuildRederivesTheCommittedBytes` re-derives the committed bytes on
every suite run.

**Shared post-entry execution-source aggregate**:
`2ffe81d315f5d40f467cb76ffea34c2f5f435f14777a8f6975d707f183406433` -- one
value, byte-identical across both documents, superseding the gate record's
interim `125e1c51...` by construction. The bound list carries 14 files: the
two 14B vault files, `.gitattributes`, the two post-widening sources
(`src/aurea_foundry/real_model_pilot.py`, `src/run_qwen_pilot.py`), and no 4B
vault path.

Corpus constancy: authority-boundary aggregate
`93f3a849b828fdeec36394139a43387b977c882182af1757e4d18a0489ace30e` (24 cases),
foundation `cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348`
(18 cases) -- both equal their established values.

## 5. The three guards, named with their pins

- **GUARD ONE** (promotion SET from `canonical_promotion_roots`, never
  inherited): `PinsOneAndEightLoaderPromotionAndRuledTrees` asserts promotion
  equality with the canonical derivation on both frozen documents; both took
  the `SELF_ROOTED` branch.
- **GUARD TWO** (path-budget preflight): the guards file's committed
  fires-control refuses `qwen3-14b-authority-boundary-v1`;
  `PinNinePathBudgetOnTheAuthoredProduct` re-measures the budget on the
  authored product itself, both trees passing with margin and run-id room.
- **GUARD THREE** (`enforce_self_rooted_promotion` on the generator's own
  product): witnessed `SELF_ROOTED` at freeze time in the freeze output, and
  held permanently by the same pins-1+8 test.

## 6. Suite and pins, from the finished tree

```
Ran 355 tests -- OK (zero failures, zero skips)
```

343 inherited + 12 in `tests/test_delta2_protocol_authoring.py`:
`PinsOneAndEightLoaderPromotionAndRuledTrees` (1),
`PinTwoTheBuildRederivesTheCommittedBytes` (1),
`PinsThreeAndTenOneAggregateAndTheBoundList` (1),
`PinFourExtensionReadBackAndTheCitation` (1) -- read-back A ON/ON/measured,
B OFF/OFF/measured, both equal to the record's profile, citation commit and
record digest quoted in both documents' limitations,
`PinFiveCrossLinksAndIdentityDiscipline` (2),
`PinSixTheCorporaVerify` (1),
`PinNinePathBudgetOnTheAuthoredProduct` (1),
`FreezeOnceFiresControl` (1) -- a second freeze refuses,
`TheVaultEntryPins` (2) -- schema-valid manifest identifying exactly the
ratified artifact; runtime-provenance byte-identical to the incumbent's,
`PinTenGraphWitness` (1).

CRLF: every ruled text file this pass wrote is LF in index and working tree.
The only CRLF bytes in the pass's changed files are inside
`records/server/stderr.bin`, raw probe evidence deliberately staged
unconverted under `-text`.

## 7. Divergences and stated calls, this pass

1. **The frozen generator was amended before it could execute** (`60f3fc7`).
   `rename_experiment_identity` guarded leftover tokens with a bare
   `"4B" in renamed` -- but the mandated target `QWEN3-14B` contains `4B` as a
   substring, so the guard refused every correct rename the ruling requires;
   both `--plan` runs refused identically. The amendment names the OLD token
   (`QWEN3-4B`), keeping the guard's intent exactly. Precedent: the probe
   instrument, frozen at `5cef5fb`, was amended at `3ba780c` before it
   executed.
2. **The protocol-population census widened 7 -> 9** (`b02f11c`).
   `test_delta0_records_root_seam.py` walks every protocol tree asserting the
   self-rooted law and pins the population count. Every document -- including
   both new ones -- took an acceptance branch; only the count pin fired. The
   runbook did not stage this edit; it is the same discipline as the staged
   absence-pin retirement: a census pin follows the legitimate population.
3. **Pin 9 implemented as the path budget on the authored product.** The
   external base specification's numbering is not in the repository; the
   runbook names pin 9 only "on the authored product". The guards file
   explicitly called its budget test a stand-in on the 4B document until the
   product existed; re-measuring on the authored product is the completion
   that reading implies.
4. **Pin 5's `4B`-token check is scoped to identity-bearing strings** with the
   pattern `(?<!1)4[Bb]`, not a raw-byte scan: hex digests can contain a
   coincidental `4b`, and a bare `4B` test refuses the mandated `14B` -- the
   same defect class divergence 1 removed from the generator.
5. **`FOUNDRY_STATUS.md` untouched**: the delta arc records in `references/`,
   as every delta pass before this one did.

## 8. STOP set -- final disposition

| STOP condition | disposition |
|---|---|
| memory preflight refuses | **clear** -- three readings 9,598-9,634 MiB, probe's own preflight passed |
| probe record FAILED or STOP profile | **clear** -- COMPLETED, uniform 36/36, declarable profile |
| artifact digest mismatches | **clear** -- verified inside the probe's own record |
| either corpus aggregate moves | **clear** -- both equal their established values |
| path budget refuses the ruled trees | **clear** -- +5 and +4 with run-id room; the natural naming remains a committed fires-control |
| generator cannot self-validate without weakening the loader's law | **clear** -- GUARD THREE witnessed `SELF_ROOTED` on both products through the loader's own law |
