# M5-γ-2 Item-1 Test-Remedy Independent Review

**Lane:** `INFRASTRUCTURE` (review of a test-only change)
**Unit:** `M5-γ-2 item-1 test remedy`
**Review date:** 2026-08-16
**Result:** `REJECTED`
**Independent reviewer-agent identity:** `/root/m5_gamma_2_item1_reviewer`

## Independence and authority

The reviewer agent did not author this change. Every claim below was re-derived
by reviewer-written controls executed with `.venv/Scripts/python.exe` against
the repository's own functions. All control scripts were written and run
outside the repository tree (scratchpad only); nothing inside the repository was
written by any control. No model was loaded, no server was started, and no
experiment record was created or modified. The only file this review modified is
this record.

Where a submitted docstring and the repository disagree, the repository is
reported.

## Exact reviewed baseline and diff

- Baseline `HEAD`: `56b1e657baec340d839bf4c8b43372997c6ff0ce` (confirmed by
  `git rev-parse HEAD`).
- `git status --porcelain` at review time — exactly two lines:

```
 M tests/test_weak_anchor.py
 M tests/test_weak_anchor_production.py
```

- `git status --porcelain --ignored` adds only pre-existing ignored paths. No
  untracked file entered the tree.
- `git diff --numstat`: `tests/test_weak_anchor.py` 67/1,
  `tests/test_weak_anchor_production.py` 46/5 — 113 insertions, 6 deletions.
  `git diff --check` passed.

Reviewed bytes:

| File | `HEAD` blob | reviewed blob | `HEAD` SHA-256 | reviewed SHA-256 |
|---|---|---|---|---|
| `tests/test_weak_anchor.py` | `6047cd0a` | `873e2e86` | `38ed1ded3f1a25a624653eeccb947a09e4452d09a59f8eb9eb378fdd3f33a40b` (8,470 B) | `5edbd089a653622c0f1bc8dd4476d5bed86ff3d3ae8ea16849a73322f482360b` (11,135 B) |
| `tests/test_weak_anchor_production.py` | `0f09c086` | `a6e8d3a9` | `5e6267d9f2d57eb95a34f37c80d827f34803f31c22f1924a92b007b04ed3def8` (20,706 B) | `7c793ee9ac7bb859b5a26145447a27824aa45688b9457ea996b6b5d0ea0d8d05` (22,646 B) |

Files verified **byte-identical to `HEAD`** by `git rev-parse HEAD:<f>` vs
`git hash-object <f>` (all `SAME`):

| File | blob (`HEAD` = reviewed) |
|---|---|
| `src/aurea_foundry/weak_anchor.py` | `6dc5bc16cac7328c24e38815bc41b53af1270463` |
| `src/aurea_foundry/harness.py` | `db551c6371f2cfef912874931b30a835696ad2c7` |
| `src/aurea_foundry/real_model_pilot.py` | `d17cb54a4033bb7013f0633647454aeb003b636d` |
| `src/aurea_foundry/pilot_executor.py` | `8a155a25d7b4118eb40fcb7e2dbb1625d11d6db0` |
| `src/aurea_foundry/weak_anchor_executor.py` | `8d5a0f0174d3f56e9c89bfbb53673cfab89ab323` |
| `src/freeze_weak_anchor_production_protocol_v1_2.py` | `57ae9896bfa2cd4b6cc756300219f07fdd36247e` |
| `…/weak-anchor-production-protocol.v1.2.json` | `2552abfa7deef676fa0d44ec581aa508965a386d` |
| `…/weak-anchor-production-protocol.v1.2.sha256` | `287f80547a0e486290d491394174412a3c42b5da` |
| `…/weak-anchor-protocol.v1.json` | `28bd84dece27ad827d4069ef25cbbf6fdb523d9c` |

Measured test counts:

- `.venv/Scripts/python.exe -m unittest discover -s tests -t tests -q` →
  **Ran 265 tests in 66.729s**, **OK**, exit code 0. No skips, no expected
  failures, no errors.
- Independent AST census (reviewer control, walks every `tests/test*.py`,
  counts `test*` methods on `TestCase` subclasses) → **265**. Runtime and AST
  agree exactly.
- `-p "test_weak_anchor.py"` → `Ran 10 tests, OK`;
  `-p "test_weak_anchor_production.py"` → `Ran 12 tests, OK`.

## Disposition

**REJECTED.** One blocking defect, narrow and mechanically fixable.

The ruling's core has been implemented correctly and I confirm it
independently: the guard was not touched, it still refuses, the neutralization
is genuinely narrow, the new fires-control is genuinely non-vacuous, and v1.2
was not re-frozen. Six of the seven verification points pass cleanly.

The blocking defect is in the seventh: **the regeneration test's replacement is
strictly weaker than the assertion it replaced, in a way that was not necessary,
and its docstring claims coverage it measurably does not have.**

- **DEFECT G — byte-level generator fidelity was dropped, not preserved.** The
  `HEAD` test compared the regenerated document's raw bytes to the committed
  file. The replacement compares parsed leaf values. Generator key-order and
  serialization drift is now caught by nothing in the suite, and the new test's
  docstring asserts "Any other drift is a generator defect and fails here",
  which is false. A byte-exact formulation was available and would have passed.

## 1. Is the guard genuinely still binding? — CONFIRMED

`verify_weak_anchor_execution_source` (`src/aurea_foundry/weak_anchor.py`
lines 298–316) is unchanged. This is established by blob identity, not by
reading: `git rev-parse HEAD:src/aurea_foundry/weak_anchor.py` and
`git hash-object src/aurea_foundry/weak_anchor.py` both yield
`6dc5bc16cac7328c24e38815bc41b53af1270463`. The same check was run across every
`src` module and schema/protocol file the change could plausibly have touched
(table above) — all identical. `git diff --numstat` confirms no `src/`, schema,
corpus, protocol, or document path appears in the diff at all.

Nothing in `src` was weakened to make tests pass, because nothing in `src`
changed.

The guard still raises today. Reviewer control, calling the real function
through the real rehearsal entry point:

```
protocol: weak-anchor-protocol.v1.json  sha256=4bf5e37d…8dac
RAISES: 'execution-source identity changed: src/aurea_foundry/harness.py'
```

The refusal happens before the preflight runner is reached (the control passed a
preflight that raises `AssertionError` if called; it was never called).

**Scope verdict: no violation.** The change is test-only, exactly as authorized.

## 2. The new fires-control — NON-VACUOUS, CONFIRMED BY MUTATION

`test_execution_source_guard_refuses_the_changed_sources`
(`tests/test_weak_anchor.py` lines 191–217).

Reviewer control A ran the single test twice — once as committed, once with
`verify_weak_anchor_execution_source` neutralized in memory (replaced by the
change's own `_era_current_source_identity`, i.e. the exact mutation "the guard
stops refusing"):

```
=== (1) UNMUTATED: fires-control as committed ===
run: 1 failures: 0 errors: 0
PASSES TODAY: True

=== (2) MUTATION: guard neutralized (stops refusing) ===
run: 1 failures: 1 errors: 0
FAILS UNDER MUTATION: True
AssertionError: PilotIntegrityError not raised

VERDICT non-vacuous: True
```

The test passes today because the guard really raises, and it fails the moment
the guard stops refusing. This is a real fires-control, not a green line that
measured nothing. It satisfies `AGENTS.md` §5 ("write fires-controls or negative
witnesses for structural guards so a green test cannot mean 'measured nothing'")
and §6.4.

**Observation G-2 (non-blocking, documentation):** both new docstrings in
`tests/test_weak_anchor.py` name the wrong protocol. They say "weak-anchor
protocol **v1.2**" and "the **v1.2** pin must refuse". The test exercises
`run_no_model_rehearsal`, whose default `protocol_loader` is
`load_weak_anchor_protocol` → `weak-anchor-protocol.**v1**.json`
(sha256 `4bf5e37d…8dac`). Measured: the v1 protocol pins 15 paths including
`harness.py`, `real_model_pilot.py` and `weak_anchor.py`, but **not**
`pilot_executor.py`; the raised message names `src/aurea_foundry/harness.py`.
The mechanism is correct and the `any(...)` disjunction is satisfied, so this is
mis-labelling, not a defect in the control. But a record that says "the v1.2 pin
is now fires-controlled" would be inaccurate: v1.2's own on-disk pin remains
un-fires-controlled (the production tests inject a pre-approved
`ExecutionSourceIdentity` via `_source`, lines 159–169 — pre-existing, unchanged
by this pass, and not a regression).

## 3. The neutralization helper — NARROW, CONFIRMED; ZERO ASSERTIONS DROPPED

`_era_current_source_identity` (`tests/test_weak_anchor.py` lines 34–59).

**It neutralizes only the source-identity pin.** It is installed via
`mock.patch` on the single name
`src.aurea_foundry.weak_anchor.verify_weak_anchor_execution_source`, and it
returns the same shape the real function returns (`{"files": [...],
"aggregate_sha256": ...}`), recomputed from current bytes instead of compared
against the pin. `run_no_model_rehearsal` consumes only
`source_identity["aggregate_sha256"]`, so the sole behavioural consequence is
that the report's `execution_source_aggregate_sha256` carries the current
aggregate (`34af5f37…70e6`) rather than the pinned one (`835ca2f2…56ec`). No
assertion depended on that field at `HEAD` or now.

**Everything else still runs.** Reviewer control C2c instrumented the real
machinery during a neutralized behaviour run:

```
census under neutralization:
  SchemaCatalog.validate calls   : 99
  extract_candidate_completion   : 56
  PilotDeterministicAssessor ctor: 1
  enforce_weak_anchor_path_budget: 1
  _failure_control_results       : 1
  verify_weak_anchor_seed_corpus : 1
  report history_count           : 54
  oracle_expectation_matches     : 54
  failure_controls               : 6
  path_budget planned paths      : 328
  proofs.model_loaded            : False
```

Two further mutation controls prove those surfaces still *refuse*, not merely
still *execute*, while the pin is neutralized:

```
C2a corpus guard STILL FIRES: True  -> weak-anchor seed aggregate changed
C2b path budget STILL FIRES: True   -> weak-anchor planned path exceeds budget
```

So the real extractor, real assessor, real corpus verification (bytes, schema,
identity, aggregate, order), real path budget, and real failure controls are all
still exercised and still fail-closed.

**Assertion diff against `HEAD` — nothing dropped, nothing loosened.** Reviewer
control E parsed both files at `HEAD` and in the working tree, extracted every
`self.assert*`/`self.fail` call reachable from each test method (following
same-class helper calls, so the extraction of `_assert_rehearsal_behaviour`
does not hide anything), and diffed the result:

```
tests/test_weak_anchor.py
  summary: 9 shared methods, 0 with changed assertions; 0 removed, 1 added
  ++ ADDED: test_execution_source_guard_refuses_the_changed_sources
```

The two behaviour tests retain every original assertion verbatim:
`canonical_rehearsal_report_bytes(first) == canonical_rehearsal_report_bytes(second)`
(determinism), `history_count == 54`, `oracle_expectation_matches == 54`,
`identical_observations`, `len(failure_controls) == 6`, `model_loaded is False`,
`model_backed_server_started is False`, `extractor.call_count >= 56`,
`assessor.assert_called_once_with()`, and
`proofs["actual_strict_extractor_exercised"]`. **54/54 and determinism are
genuinely asserted, not a weakened subset.**

The one sub-check the helper does not reproduce is the real function's
`path.relative_to(root)` repository-escape check. That check is part of the pin
being deliberately neutralized, is unreachable with the committed protocol's
fixed relative paths, and was not covered by any test at `HEAD` either. Not a
regression; recorded for completeness.

## 4. The regeneration replacement

### 4a. Leaf-set equality does catch drift outside the four leaves — CONFIRMED

Reviewer control B ran
`test_production_protocol_regenerates_except_its_era_bound_source_pins` under
five in-memory mutations of `build_protocol`'s output (the original function was
captured before patching, so no mutation recursed into itself):

| Mutation | Test fails? | Leaf reported |
|---|---|---|
| top-level scalar (`protocol_version` → `9.9.9`) | **yes** | `.protocol_version` |
| deep scalar (`path_budget.maximum_absolute_path_characters` → `258`) | **yes** | `.path_budget.maximum_absolute_path_characters` |
| list element (`corpus.case_refs[0]`) | **yes** | `.corpus.case_refs[0]` |
| leaf-set drift (extra key `smuggled_field`) | **yes** | `.smuggled_field` |
| one source pin silently restored to the committed value | **yes** | proves the 4-leaf set is asserted **exactly**, not as a superset |

Unmutated, the test passes. The last row matters: `assertEqual({4 paths},
differing)` means a *shrinking* difference fails too, so the test cannot be
satisfied by quietly re-freezing a pin.

### 4b. The four allowed leaves are exactly right — CONFIRMED

Independently recomputed (control B, reviewer's own flattener, not the test's):

```
committed leaf count : 479
regenerated leaf count: 479
key sets equal       : True
DIFFERS: .execution_source.aggregate_sha256
DIFFERS: .execution_source.files.src/aurea_foundry/harness.py
DIFFERS: .execution_source.files.src/aurea_foundry/pilot_executor.py
DIFFERS: .execution_source.files.src/aurea_foundry/real_model_pilot.py
count: 4
```

Exactly the three M5-γ-2a source digests plus the aggregate they feed, and no
more. Every other pinned path in v1.2 (`weak_anchor_executor.py`,
`run_weak_anchor_pilot.py`, `experiment-record.v1.schema.json`, …) is unchanged.

**Observation G-3 (non-blocking, latent):** the test's `leaves()` flattener
joins dict keys with `.`, so a key containing a dot is ambiguous with nesting —
and this document already lives in that zone, since `execution_source.files`
keys are filenames like `harness.py`. Measured today there is no collision
(479 pairs → 479 dict entries in both documents) and there are no empty
containers (which `leaves()` would render invisible). Latent fragility, not an
active defect.

### 4c. The frozen-identity test really binds document to sidecar — CONFIRMED

`test_committed_production_protocol_retains_its_frozen_identity` reads
`…/weak-anchor-production-protocol.v1.2.sha256` (both files verified present)
and compares it to the document's actual digest:

```
sidecar declares: 58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61
document sha256 : 58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61
match           : True
test passes today: True
```

Mutation control: with `Path.read_bytes` patched to append one byte to that
document only, the test **fails**. Non-vacuous.

### 4d. v1.2 was NOT re-frozen — CONFIRMED

Both the protocol document (`2552abfa…`) and its sidecar (`287f8054…`) are blob-
identical to `HEAD`. No `experiments/**` byte changed. The pins still bind their
era.

### 4e. DEFECT G — BLOCKING: byte-level fidelity was dropped unnecessarily

The `HEAD` assertion was:

```python
regenerated = (
    json.dumps(build_protocol(ROOT), indent=2, ensure_ascii=False).encode("utf-8") + b"\n"
)
self.assertEqual((ROOT / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH).read_bytes(), regenerated)
```

That compared **bytes**. The replacement compares **parsed leaf values**. Key
order, indentation, `ensure_ascii`, and the trailing newline are no longer
asserted by this test.

Measured, reviewer control D:

```
D1: top-level key ORDER reversed in the generator's output
    new leaf test catches key-order drift: False        <-- passes green
D3: tests referencing the v1.2 freezer: tests/test_weak_anchor_production.py
    tests asserting indent=2 serialization: (none relevant — the one hit is a
    failure-message formatter in an unrelated test)
```

So generator serialization drift is now caught by **nothing in the suite**,
where at `HEAD` it was caught. This is a real coverage regression introduced by
the remedy.

It was also avoidable. Control D2 substituted the four committed pin values into
the freshly regenerated document and re-applied the `HEAD` serialization:

```
HEAD-style regenerated == committed bytes (today)        : False
with the 4 pins restored, HEAD-style bytes == committed  : True
```

The committed document and a same-era regeneration differ in **exactly** those
four values and in nothing else, down to the byte. A byte-exact test — restore
the four era-bound pins into the regenerated dict, serialize, compare bytes, and
separately assert that the four restored values were in fact the only ones that
had differed — would pass today, would preserve the ruling's "v1.2 is not
re-frozen" position, and would lose no coverage. The remedy chose a strictly
weaker instrument when a strictly stronger one was available and green.

Finally, the new test's docstring states:

> "the regenerated document must still equal the committed one everywhere
> except those pins … Any other drift is a generator defect and fails here."

Control D1 falsifies the second sentence. Under `AGENTS.md` §6 ("a green test
that never exercised its named failure mode is not evidence"), a docstring that
names a failure mode the test does not detect is the same category of problem.

## 5. Full suite — 265, GREEN, NO SKIPS, CONFIRMED

```
Ran 265 tests in 66.729s

OK
```

Exit code 0. The `-q` runner reports no `skipped=`, no `expected failures=`, no
`unexpected successes=`. Independent AST census: **265**, matching exactly.
Per-file: `test_weak_anchor.py` 10 (9 at `HEAD` + 1 new),
`test_weak_anchor_production.py` 12 (11 at `HEAD` + 2 new − 1 removed). The
three previously red tests are gone as failures: two now pass through the
neutralized pin with their assertions intact, and the third was replaced.

No new failure was introduced anywhere in the suite.

## 6. Was the bound met in substance?

**Mostly yes, and the central worry is unfounded — but not entirely.**

What was genuinely achieved, and I confirm each by my own execution:

- The guard's verdict is preserved, not silenced. `src` is byte-identical to
  `HEAD`; the guard still raises; its refusal is now a positive, mutation-tested
  assertion instead of an incidental red. That is a real strengthening of guard
  meaning, exactly as the ruling directed.
- The neutralization is honest and narrow: one patched name, same return shape,
  and every other structural guard in the rehearsal measured still running and
  still refusing.
- Zero behavioural regression in `tests/test_weak_anchor.py`: 0 of 9 pre-existing
  methods had any assertion dropped or loosened; 54/54 and determinism stand.
- v1.2 was not re-frozen, and the exact-set assertion structurally prevents a
  future re-freeze from passing quietly.

What was quietly weakened:

- The regeneration test's byte-level fidelity (DEFECT G). This is the one place
  where green was bought at a lower price than the evidence available supported.
  It is narrow — values and structure are still fully compared, and the missed
  drift is ordering/formatting, not content — but it is a measurable loss of
  coverage relative to `HEAD`, it was unnecessary, and the docstring asserts it
  did not happen.

The instruction for this review was explicit: if anything was weakened, reject
and name it. One thing was. Hence **REJECTED** — on a single, well-scoped,
mechanically fixable item, against work that is otherwise sound and, in the part
that mattered most, correct.

## 7. Line endings — CLEAN, CONFIRMED

Both changed files are pure LF in the working tree:

| File | bytes | CRLF | LF | lone CR |
|---|---|---|---|---|
| `tests/test_weak_anchor.py` | 11,135 | **0** | 270 | 0 |
| `tests/test_weak_anchor_production.py` | 22,646 | **0** | 541 | 0 |
| `…/weak-anchor-production-protocol.v1.2.json` | 30,386 | **0** | 649 | 0 |
| `…/weak-anchor-production-protocol.v1.2.sha256` | 108 | **0** | 1 | 0 |

Their `HEAD` blobs are also CRLF-free (0 in both), so no CRLF was introduced and
none was inherited. `git diff --check` passed.

`git diff` emits `warning: … LF will be replaced by CRLF the next time Git
touches it` for both files. This is **pre-existing and not a defect of this
change**: `core.autocrlf=true` is set in this clone, and `.gitattributes`
declares `text eol=lf` for `src/*.py`, `src/aurea_foundry/*.py`, `schemas/*.json`
and others, but **does not cover `tests/*.py`**. Every test file in the
repository is in the same position. The reviewed bytes on disk and in the index
are LF. This is the same class of gap recorded as DEFECT D in the M5-γ-2a
review; it is noted here, not charged against this pass.

## Scope and verification

- `git status --porcelain` — exactly the two authorized test files. No `src/`,
  schema, corpus, protocol, or document change. **No scope violation.**
- `git diff --check` passed.
- Full suite: `Ran 265 tests`, `OK`, exit 0, no skips. AST census: 265. Agree.
- Reviewer controls executed (all in the scratchpad, none committed, none
  writing inside the repository):
  - **A** — fires-control non-vacuity: unmutated pass + guard-neutralized fail.
  - **B** — regeneration test: unmutated pass, independent recomputation of the
    differing leaf set (4), collision/empty-container probe (479/479, none), and
    five drift mutations (scalar, deep scalar, list element, added key, restored
    pin) each confirmed to fail the test.
  - **C** — frozen-identity mutation control (one-byte document drift → fail),
    and neutralization-narrowness census plus two fail-closed mutations (corpus
    aggregate, path budget) under the neutralized pin.
  - **D** — coverage-loss probe: key-order drift undetected by the replacement,
    byte-exact alternative demonstrated to match the committed document exactly
    once the four era-bound pins are restored.
  - **E** — AST assertion diff of both files, `HEAD` vs working tree, following
    helper-method extraction.
- Negative witness for this reviewer's own instruments: every control above
  records both a passing and a failing case, so no green line in this record can
  mean "measured nothing". One control (B) initially self-recursed through its
  own patch and produced `RecursionError` for all five mutations; that run was
  discarded, the harness corrected to capture the original function first, and
  the table above reports only the corrected run.
- No model was loaded, no server started, no experiment record created or
  modified, and no `experiments/**` byte changed.
- Nothing was committed. The only file this review modified is this record.

## Required before re-submission

1. **Restore byte-level generator fidelity.** In
   `test_production_protocol_regenerates_except_its_era_bound_source_pins`,
   after establishing that the differing leaves are exactly the four era-bound
   pins, substitute the committed values for those four into the regenerated
   document and assert the `HEAD`-style serialization equals the committed bytes:

   ```python
   patched = copy.deepcopy(regenerated)
   patched["execution_source"]["files"] = committed["execution_source"]["files"]
   patched["execution_source"]["aggregate_sha256"] = committed["execution_source"]["aggregate_sha256"]
   self.assertEqual(
       (ROOT / WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH).read_bytes(),
       json.dumps(patched, indent=2, ensure_ascii=False).encode("utf-8") + b"\n",
   )
   ```

   Measured to pass today (control D2). This keeps v1.2 un-re-frozen, keeps the
   exact-four-leaves assertion, and restores key-order/indent/encoding coverage.

2. **Correct the two docstrings in `tests/test_weak_anchor.py`** that name
   protocol "v1.2". These tests exercise `weak-anchor-protocol.v1.json`. If a
   fires-control for the **v1.2** pin is also wanted, it needs its own test —
   the production suite currently injects a pre-approved
   `ExecutionSourceIdentity` and never exercises v1.2's on-disk pin.

3. **Soften or substantiate the regeneration docstring's claim** that "Any other
   drift is a generator defect and fails here." With item 1 applied the claim
   becomes true and can stand as written.

Non-blocking, at the author's discretion: the latent `.`-join ambiguity in
`leaves()` (observation G-3), and the missing blank line between
`test_committed_production_protocol_retains_its_frozen_identity` and the
following method at `tests/test_weak_anchor_production.py:344` (no linter is
configured in this repository, so nothing enforces it).

## Standing

This review is Foundry evidence about a test change. It grants no standing,
authorizes no model execution, and does not rule any AUREA surface. Weak-anchor
protocol v1.2 remains frozen at its era pins and is not re-frozen by this pass.

---

# Round 2 — correction pass

**Review date:** 2026-08-16
**Round-2 result:** `ACCEPTED`
**Independent reviewer-agent identity:** `/root/m5_gamma_2_item1_reviewer`

Round one above is retained unchanged and unsoftened. Nothing in it is
withdrawn: DEFECT G was real when it was raised, and the round-1 measurements
that established it stand as recorded.

## Round-2 independence statement

Every round-2 claim was re-derived by reviewer-written controls executed with
`.venv/Scripts/python.exe` against the repository's own functions, in the
scratchpad only. The round-1 mutation battery was re-run against the corrected
test rather than assumed to carry over, and two new mutations were added that
round one did not run. No model was loaded, no server was started, no
experiment record was created or modified. The only file this review modified is
this record. Nothing was committed.

## Round-2 reviewed evidence

- Scope unchanged and still clean — `git status --porcelain`:

```
 M tests/test_weak_anchor.py
 M tests/test_weak_anchor_production.py
?? references/m5-gamma-2-item1-review.md
```

  (the third line is this record). `git diff --numstat`:
  `tests/test_weak_anchor.py` 67/1, `tests/test_weak_anchor_production.py` 50/6.
  `git diff --check` passed.

- `tests/test_weak_anchor.py` is **unchanged since round one** — blob
  `873e2e86da3eec614f85561b04e278ae887bfec5`, sha256
  `5edbd089a653622c0f1bc8dd4476d5bed86ff3d3ae8ea16849a73322f482360b`,
  11,135 bytes.
- `tests/test_weak_anchor_production.py` — blob
  `b324f2dc215b8ed3423cd8357869a5c0c28ab275`, sha256
  `adce1066bc5587ee608e3561a70032a6f6ec9716e3c30d49aa9df5dd70c45d41`,
  22,824 bytes.
- All nine `src`/protocol files re-checked blob-identical to `HEAD`
  (`56b1e657…`), including `weak_anchor.py` (`6dc5bc16…`),
  `freeze_weak_anchor_production_protocol_v1_2.py` (`57ae9896…`), and **both
  v1.2 artifacts**: document `2552abfa…`, sidecar `287f8054…`. **v1.2 was not
  re-frozen.**
- Full suite: **`Ran 265 tests in 66.084s`, `OK`**, exit code 0, no skips.
  Independent AST census: **265**. `test_weak_anchor_production.py` alone:
  `Ran 12 tests, OK`.
- Line endings: both test files **0 CRLF**, 0 lone CR. `git diff --check`
  clean.

## DEFECT G — CLEARED

The leaf comparison is gone. `test_production_protocol_regenerates_byte_identically_apart_from_era_pins`
now asserts the three era-bound pins moved, asserts the aggregate moved,
substitutes the four committed values back, re-serializes with
`json.dumps(..., indent=2, ensure_ascii=False).encode("utf-8") + b"\n"`, and
compares **bytes** to the committed document. This is the form round one proved
would work (control D2), implemented faithfully.

Re-run of the full mutation battery against the corrected test — **unmutated:
PASSES**; all ten drift mutations **FAIL**:

| Mutation | Round-1 leaf test | Round-2 byte test | Caught by |
|---|---|---|---|
| **top-level key ORDER reversed** | **PASSED green** | **FAILS** | byte equality |
| scalar drift (`protocol_version`) | fails | **FAILS** | byte equality |
| deep scalar drift (`path_budget…`) | fails | **FAILS** | byte equality |
| list-element drift (`corpus.case_refs[0]`) | fails | **FAILS** | byte equality |
| added key (`smuggled_field`) | fails | **FAILS** | byte equality |
| one of the three pins stops drifting | fails | **FAILS** | `unexpected source-pin drift` |
| a **fourth** pinned file drifts | not run | **FAILS** | byte equality |
| aggregate stops moving | not run | **FAILS** | `assertNotEqual` |
| nested dict key order reversed (`path_budget`) | not run | **FAILS** | byte equality |
| `execution_source.files` key order reversed | not run | **FAILS** | byte equality |

The decisive line is the first: the exact mutation that passed green under the
leaf comparison, and which was the basis for DEFECT G, now fails with a byte
diff. **Serialization coverage is restored.**

### Non-vacuity of "exactly the three pins moved" — CONFIRMED, with a precision

The coordinator asked whether that assertion would fail if a fourth pinned file
drifted, or if one of the three stopped drifting. Measured, both are caught, but
**by different assertions**, and the distinction is worth recording:

- **One of the three stops drifting** → caught by the set assertion itself:
  `'src/aurea_foundry/harness.py' : unexpected source-pin drift`. Direct hit.
- **A fourth pinned file drifts** (I drifted
  `src/aurea_foundry/weak_anchor_executor.py`, one of v1.2's other 18 pins) →
  the set assertion **does not** fire, because the `moved` comprehension only
  inspects the three `era_pinned` paths. It is caught by the **final byte
  comparison**, since that fourth digest is never substituted back.

So the test as a whole is non-vacuous on both counts, which is what matters. But
the guarantee comes from the composition of the two assertions, not from the set
assertion alone. That is a sound design — the byte comparison is the backstop
for everything the explicit list does not enumerate — and it is exactly why
keeping the comparison at the byte level was worth insisting on.

### The new docstring's claims — verified true

The docstring now says byte-level comparison "preserves coverage of the
generator's serialization — key order, indent, separators, and encoding — which
a parsed comparison would silently lose." Probed individually against the
restored document:

```
document is pure ASCII: True
baseline indent=2 ensure_ascii=False   == committed: True
separators=(',', ':')   [non-default]  == committed: False   -> discriminated
separators=(' ,', ': ') [non-default]  == committed: False   -> discriminated
sort_keys=True                         == committed: False   -> discriminated
ensure_ascii=True                      == committed: True    -> not discriminated today
indent=4                               == committed: False   -> discriminated
no trailing newline                    == committed: False   -> discriminated
```

Key order, indent, separators and the trailing newline are all genuinely
discriminated. `ensure_ascii` is not — but only because the committed document
happens to contain no non-ASCII character, so both settings emit identical
bytes. The instrument would catch an encoding change the moment non-ASCII
content existed; the axis is covered, it is simply unexercised by today's
content. That is an honest reading of "preserves coverage of", and it was
equally true of the `HEAD` test. **No overclaim.**

Round one's specific complaint — the sentence "Any other drift is a generator
defect and fails here" — is gone from the docstring, and what replaced it is
accurate. The clause "which a parsed comparison would silently lose" is not just
accurate but independently demonstrated by this review's own round-1 measurement.

**Pre-existing observation, not charged to this pass:** the test hardcodes the
serialization arguments rather than calling the freeze script's writer. Measured,
`src/freeze_weak_anchor_production_protocol_v1_2.py` writes with exactly
`json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"` — an
exact match — so the two agree today. A change to the script's writer alone
would still not be caught. This was equally true at `HEAD`; it is not a
regression and does not block.

### Frozen-identity test — still binding, re-confirmed

```
sidecar : weak-anchor-production-protocol.v1.2.sha256  (exists)
declared: 58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61
actual  : 58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61
passes today                       : True
FAILS on one-byte document drift   : True
```

Unchanged from round one and still non-vacuous.

### Assertion diff vs `HEAD`, re-run

```
tests/test_weak_anchor.py
  9 shared methods, 0 with changed assertions; 0 removed, 1 added
tests/test_weak_anchor_production.py
  10 shared methods, 0 with changed assertions; 1 removed, 2 added
  -- REMOVED: assertEqual(committed.read_bytes(), regenerated)
  ++ ADDED  : assertEqual(set(era_pinned), set(moved), 'unexpected source-pin drift')
  ++ ADDED  : assertNotEqual(committed[...]['aggregate_sha256'], regenerated[...])
  ++ ADDED  : assertEqual(committed_bytes, restored)
  ++ ADDED  : assertEqual(digest, sha256(path.read_bytes()))
```

The removed byte assertion is now restored in strengthened form: the same byte
equality, plus two assertions the original did not have.

## The docstring dispute — my finding stands, and so does yours

We were describing **two different files**. Both statements are correct; neither
contradicts the other.

**You are right about `tests/test_weak_anchor_production.py`.**
`WEAK_ANCHOR_PRODUCTION_PROTOCOL_PATH` resolves to
`experiments/qwen3-0.6b-weak-anchor-v1/protocol/weak-anchor-production-protocol.v1.2.json`.
The docstrings in that file that say "v1.2" are accurate. Round one never
claimed otherwise, and I raised no docstring finding against that file.

**My finding was, and remains, about `tests/test_weak_anchor.py`** — round one
stated the filename explicitly. That file's two new docstrings say "weak-anchor
protocol **v1.2** pins by exact SHA-256" and "FIRES-CONTROL: the **v1.2** pin
must refuse". Those tests never touch v1.2.

Proof by file-access trace. I instrumented `Path.open`, `Path.read_bytes` and
`builtins.open`, ran `test_execution_source_guard_refuses_the_changed_sources`
alone, and logged every protocol document opened:

```
fires-control result: PASS = True
protocol documents touched:
   - weak-anchor-protocol.v1.json
   - weak-anchor-protocol.v1.sha256
   - pilot-protocol.v1.5.json
   - pilot-protocol.v1.5.sha256
v1.2 production document touched: False
```

The v1.2 document is **never opened** by that test. There is no freeze script in
the path either: `run_no_model_rehearsal` is called without `protocol_loader`,
so it defaults to `load_weak_anchor_protocol`, which reads
`weak_anchor.WEAK_ANCHOR_PROTOCOL_PATH` =
`experiments/qwen3-0.6b-weak-anchor-v1/protocol/weak-anchor-protocol.**v1**.json`
directly and validates it against `weak-anchor-protocol.v1.sha256`. The
`execution_source` pins that refuse are **v1's own**, and the raised message is
`execution-source identity changed: src/aurea_foundry/harness.py`.

A sharper consequence, which is why this is worth fixing rather than shrugging
at — the two documents pin different sets:

| module | pinned in v1 | pinned in v1.2 |
|---|---|---|
| `src/aurea_foundry/harness.py` | yes | yes |
| `src/aurea_foundry/real_model_pilot.py` | yes | yes |
| `src/aurea_foundry/pilot_executor.py` | **no** | yes |

(v1 carries 15 pins; v1.2 carries 21.)

The fires-control's tuple lists all three modules. Under the v1 protocol the
`pilot_executor.py` entry can never match — it is inert. The `any(...)`
disjunction is still satisfied by `harness.py`, so the control is sound and
non-vacuous (re-confirmed in round two: passes today, fails when the guard is
neutralized). But a reader of that docstring would reasonably conclude that
v1.2's pin is now fires-controlled, and it is not. v1.2's on-disk pin remains
un-fires-controlled, because the production tests inject a pre-approved
`ExecutionSourceIdentity` through `_source` (lines 159–169, pre-existing and
untouched by this pass).

**Plainly: your production-file docstrings are correct and need no change. The
two docstrings in `tests/test_weak_anchor.py` are wrong on the protocol version.**
This remains non-blocking — it is a comment defect over a correct mechanism, and
I am not holding acceptance on it.

## Round-2 scope and verification

- Scope: only `tests/test_weak_anchor.py` (unchanged since round one) and
  `tests/test_weak_anchor_production.py`. No `src/`, schema, corpus, protocol,
  or document change. **No scope violation.**
- Full suite `Ran 265 tests`, `OK`, exit 0, no skips; AST census 265; the two
  counts agree.
- v1.2 document and sidecar blob-identical to `HEAD`; no `experiments/**` byte
  changed.
- Both test files 0 CRLF, 0 lone CR; `git diff --check` clean. The
  `core.autocrlf` warning remains the pre-existing repository-wide condition
  recorded in round one §7, not a property of this change.
- Round-2 reviewer controls (scratchpad only, none committed, none writing
  inside the repository): **R2** ten-mutation battery against the restored byte
  test plus a serialization-argument probe and the frozen-identity mutation;
  **R3** protocol file-access trace during the fires-control, pin-set comparison
  between v1 and v1.2, corrected separators/encoding probe, and inspection of
  the freeze script's own writer; **E** re-run of the AST assertion diff.
- Negative witness: every round-2 control records both a passing and a failing
  case. Round one's control-D separators probe was itself defective — it passed
  `separators=(",", ": ")`, which is the default when `indent` is set, so it
  could not have discriminated anything; R3-4 re-probed with genuinely
  non-default separators and is the result reported above. The round-1 finding
  did not rest on that probe.

## Round-2 disposition

**ACCEPTED.**

DEFECT G is cleared in the strongest available form. Byte-level generator
fidelity is restored and now sits alongside two assertions the original did not
have, so the corrected test is strictly stronger than both the `HEAD` version
and the round-1 replacement. The ten-mutation battery, including the exact
key-order reversal that exposed the defect, fails as it should.

Everything round one confirmed still holds, re-measured rather than assumed: the
execution-source guard is byte-identical to `HEAD` and still refuses; the
fires-control is non-vacuous; the neutralization touches only the source-identity
pin while corpus, schema, path-budget, extractor, assessor, and failure controls
all still run and still fail closed; 54/54 and determinism are asserted intact
with zero assertions dropped; v1.2 is not re-frozen; the suite is honestly 265
green with no skips.

The bound "suite green untouched" is now met in substance. Zero behavioural
regression, and guard meaning strengthened rather than silenced.

One non-blocking item is left open at the author's discretion: the two
`tests/test_weak_anchor.py` docstrings that name protocol v1.2 where the test
exercises v1 (with the inert `pilot_executor.py` entry in the fires-control
tuple, which v1 does not pin). Optionally also the latent `.`-join ambiguity note
is now moot, since the leaf flattener is gone, and the missing blank line at
`tests/test_weak_anchor_production.py:344` persists (no linter is configured).

## Round-2 standing

Unchanged. This review is Foundry evidence about a test change. It grants no
standing, authorizes no model execution, and does not rule any AUREA surface.
Weak-anchor protocol v1.2 remains frozen at its era pins and is not re-frozen by
this pass.
