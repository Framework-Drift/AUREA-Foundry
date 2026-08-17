# DELTA-0 Records-Root Seam Blocker

**Lane:** `BUILDER` (seam construction)
**Unit:** `DELTA-0 — the records-root seam`
**Date:** 2026-08-17
**Baseline:** `e61ad57` (era-honesty replay extended over AUTHBOUND, suite 287 green)
**Authorization:** hundred-tenth entry (PATH v136), NEXT_ARC_GROUNDING.md DELTA-0,
discharging the twenty-third finding's standing law
**Result:** `STOPPED — NO SEAM BUILT`

The stop is the one section 2 of the handoff names: frozen content BINDS the old
roots such that the seam would contradict a frozen document at execution. What
follows is that interaction verbatim, with the census that found it and the
executed controls that fix it as fact rather than reading.

---

## 1. The census — where the roots are actually constructed

One site constructs the runner's roots. `src/run_qwen_pilot.py`, lines 51–56:

```python
    repository_root = Path(__file__).resolve().parents[1]
    experiment_root = repository_root / "experiments" / "qwen3-4b-pilot-v1"
    engine = PilotExecutionEngine(
        repository_root=repository_root,
        generated_runs_root=experiment_root / "outputs",
        durable_records_root=experiment_root / "records",
```

Downstream the engine only ever resolves and re-uses what it was handed —
`PilotExecutionEngine.__init__` (`pilot_executor.py:1112–1113`),
`generated_run_root` (`:1140`), `_durable_root` (`:1147`), and the preflight
guard `enforce_pre_execution_path_budget` (`:1190`) via `planned_execution_paths`
(`:584–585`). None of them re-derives a root; none of them consults the protocol
for one. The gamma-3 finding named the pin correctly and the pin is exactly one
line: `run_qwen_pilot.py:52`. Changing that one line is the whole mechanical
surface of the seam, and DELTA-0's bounds cover it.

## 2. The honest derivations, and how they split

The handoff directs the derivation at what the protocol document already carries
— its experiment IDs or its own directory — and forbids inventing a field. Two
candidates are honest over the document. They do not agree.

**D1 — the document's own directory.** Every protocol in the tree lives at
`<experiment-root>/protocol/<name>.json`; foundation, AUTHBOUND, and weak-anchor
all hold this shape. So `experiment_root = protocol_relative_path.parent.parent`,
pure over the loaded path, no flag, no environment, no fallback. This satisfies
pin 3 and reverses the gamma-3 defect as pin 2 requires.

**D2 — the document's own `promotion` block.** The document already states, in
frozen bytes, where its generated and durable records go. Deriving from
`promotion.generated_root` / `promotion.durable_root` is by construction
incapable of contradicting the document.

The experiment IDs are not a third candidate: `EXP-QWEN3-4B-AUTHBOUND-PRIMARY-001`
does not derive `qwen3-4b-authority-boundary-v1` by any honest rule — `AUTHBOUND`
and `authority-boundary` are not the same token, and inventing the mapping would
be a schema change wearing a derivation's name.

## 3. The interaction — verbatim

### 3.1 The frozen AUTHBOUND document binds the foundation tree

`experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json`,
digest `1dbdcefb908b1b7341be90e67ad353b4dceef795e9377fe3513c1ede2e1874f7`
(actual == declared sidecar, verified at this baseline), `promotion` block,
verbatim:

```json
  "generated_root": "experiments/qwen3-4b-pilot-v1/outputs/{run_id}",
  "durable_root": "experiments/qwen3-4b-pilot-v1/records/{experiment_id}/revision-{revision}",
```

Those are the only two path-bearing strings in either v1.6 document, found by
walking both documents whole. The AUTHBOUND protocol — which lives under
`experiments/qwen3-4b-authority-boundary-v1/` — declares in its own frozen bytes
that its records belong under the **foundation** tree.

Under D1 the runner would write AUTHBOUND records to
`experiments/qwen3-4b-authority-boundary-v1/{outputs,records}/` while the
document loaded, digest-anchored, and validated in that same execution says they
go to `experiments/qwen3-4b-pilot-v1/{outputs,records}/`. That is a direct
contradiction with a frozen document at execution — not a documentary
discrepancy discovered afterward, but a disagreement live inside the run between
the runner's behaviour and the bytes the run was authorized against.

Under D2 the runner reads those same strings and puts AUTHBOUND records back
under the foundation tree — reproducing the gamma-3 defect exactly, and failing
pin 2, which requires its reversal.

### 3.2 The `path_budget` blocks are clean

For completeness, since section 2 names them specifically: neither v1.6
`path_budget` block binds a root. Both carry only
`maximum_absolute_path_characters` (259), `maximum_component_characters` (255),
`measurement`, `guard_order`, `over_budget_behavior`, and the seventeen
`required_surfaces`. Pointing the guard at derived roots contradicts nothing in
either `path_budget`. The bind is in `promotion`, not in the budget.

### 3.3 The validator pins the foundation root for every protocol, forever

This is the part that makes the seam unbuildable rather than merely contested.
`src/aurea_foundry/real_model_pilot.py`, lines 533–536, inside
`validate_protocol_structure`:

```python
    if promotion["durable_root"] != (
        "experiments/qwen3-4b-pilot-v1/records/{experiment_id}/revision-{revision}"
    ):
        raise PilotProtocolError("durable revision-root template changed")
```

`validate_protocol_structure` is called by `load_frozen_protocol`
(`real_model_pilot.py:587`), which `PilotExecutionEngine.run()` calls as its
first act (`pilot_executor.py:1176`) — before the digest comparison against the
approved SHA-256, before the path-budget guard, before any root is touched. The
pin therefore fires **at execution**, on every protocol, whatever its identity.

The consequence reaches past the frozen pair: a *future* protocol authored
honestly for its own experiment tree cannot be loaded at all. It would be refused
before the seam ever got the chance to derive anything from it. The seam DELTA-0
specifies governs future protocols, and today no future protocol can honestly
declare the roots the seam would derive.

## 4. Executed controls

Run at this baseline against `validate_protocol_structure`, in memory, with no
document on disk modified:

| Control | Input | Result |
|---|---|---|
| 1 | frozen AUTHBOUND v1.6 exactly as it stands | **ACCEPTED** |
| 2 | same document, `promotion` roots self-rooted to `experiments/qwen3-4b-authority-boundary-v1/...` | **REFUSED** — `durable revision-root template changed` |
| 3 | foundation v1.6, `durable_root` retargeted to a hypothetical `experiments/some-future-experiment-v1/...` | **REFUSED** — `durable revision-root template changed` |

Control 1 establishes that the contradiction is live and currently latent, not
hypothetical: the document that binds the wrong tree is accepted today. Control 2
establishes that the frozen pair cannot be reconciled with D1 even in principle.
Control 3 establishes that the refusal is general — it is not about the AUTHBOUND
document, it is about every document that is not the foundation.

## 5. Why this was not built anyway

DELTA-0's bounds are `run_qwen_pilot.py` and tests only, with no protocol
document changes. Every route out of the interaction leaves those bounds:

- **Build D1 regardless.** Pins 1–5 would pass on the slate, and the seam would
  ship carrying a live contradiction with a frozen, digest-anchored document —
  the "declared material silently diverges from performed behaviour" hazard the
  gamma-2 authoring blocker already refused one layer up. The contradiction would
  be invisible in the tests, because the tests would assert the seam's behaviour,
  not the document's declaration.
- **Build D2.** Consistent with the documents and unbuildable as a seam: it
  fails pin 2 by design and, per control 3, is refused for every future protocol
  that would need it.
- **Relax the validator at `real_model_pilot.py:533`.** Outside DELTA-0's bounds,
  and substantively a change to what a protocol document is permitted to declare
  — which is the schema-and-review surface, not the runner's.
- **Reauthor the AUTHBOUND `promotion` block.** Explicitly excluded ("no protocol
  document changes"), and it would break the document's frozen digest, the
  gamma-3 runs' authorization, and the qualification record that cites it.

Section 2 of the handoff already anticipates this and rules it: "the seam governs
FUTURE protocols, and how it meets the frozen pair is a ruling, not a
reinterpretation." The builder does not have that ruling, so nothing was built.

## 6. What a ruling would need to settle

1. **The scope of `promotion` under a derived-roots seam.** Is `promotion` a
   *declaration of fact* about where records land — in which case the seam must
   agree with it, and D1 is unavailable for any document that names another
   tree — or is it a *contract on the promotion discipline* (create-only,
   no normalization, no path escape, refs relative to the durable root) whose
   root templates the seam supersedes? The second reading makes D1 lawful and
   makes `real_model_pilot.py:533` the thing that must change.
2. **Whether `real_model_pilot.py:533` may be widened, and to what.** The
   honest widening is a template check rather than a literal one — that
   `durable_root` ends `records/{experiment_id}/revision-{revision}` and that its
   prefix matches the document's own directory. That is a src change beyond
   DELTA-0's bounds and needs its own authorization and review.
3. **How the frozen v1.6 pair is treated.** Grandfathered as pre-seam documents
   whose `promotion` roots are read as historical, or held as binding — in which
   case any future AUTHBOUND run needs a new reviewed protocol identity
   regardless, and the seam only ever meets documents authored after it.

Items 1 and 2 are jointly sufficient: with them settled, the seam is one line in
`run_qwen_pilot.py` plus a widened check, and pins 1–5 become straightforwardly
witnessable.

## 7. Standing

Nothing under the foundation tree moved. No document was edited, no digest
changed, no src changed, no model executed. The suite stands where it stood:

```
Ran 287 tests in 78.130s
OK
```

287 tests, zero failures, zero skips, the 276-artifact era-honesty replay passing
over the records exactly where they are. This record creates no measurement, no
capability conclusion, no verdict, and no standing. The twenty-third finding's
standing law is undischarged: a records-root seam is still required before any
future AUTHBOUND run, and it is now blocked on a ruling rather than on
construction.
