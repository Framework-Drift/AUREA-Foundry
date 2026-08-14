# AGENTS.md — AUREA Foundry Operating Instructions

This file is the canonical session workflow for AI-assisted work in **AUREA Foundry**.

Foundry is an external capability evaluation environment. It is not AUREA Core.

The repository, not chat history, carries the durable operating state.

## 1. Governing order

Before substantive work, read in this order:

1. `AGENTS.md`
2. the role-specific file for the current job (`REVIEWER.md` or `BUILDER.md`)
3. `FOUNDRY_BUILD_CONTRACT.md`
4. `REPOSITORY_POLICY.md`
5. `DEPENDENCIES.md`
6. `FOUNDRY_STATUS.md`
7. `FOUNDRY_BUILD_PATH.md`
8. `AUREA_DIRECTION_REFERENCE.md`
9. any task-specific schema, corpus, experiment, dossier, or reference material
10. the applicable current ruled AUREA record when the task touches an AUREA boundary, interface, consumer, proposed role, or evaluation case

`AUREA_DIRECTION_REFERENCE.md` is a non-ruling cross-repo synchronization surface. It records the current AUREA direction relevant to Foundry and known stale cross-repo descriptions, but it never outranks the current ruled AUREA record or the Foundry contract.

If conversation assumptions conflict with the governed repository or ruled AUREA record, the governed record wins.

## 2. Foundry lifecycle

`acquire → exercise → evaluate → dossier → future ruling`

Operationally:

`Vault → Work → Foundry evaluation → capability dossier → ruling`

Measurement is not standing. A dossier records evidence; it does not grant authority.

## 3. Session lane

Every substantive pass must identify its lane before editing:

- `GOVERNANCE`
- `INFRASTRUCTURE`
- `SCHEMA_FOUNDATION`
- `CORPUS_AUTHORING`
- `CAPABILITY_ACQUISITION`
- `EXPERIMENT`
- `DOSSIER`
- `AUREA_EVALUATION_CASE`
- `INTEGRATION_PROPOSAL`

Do not drift into another lane merely because an adjacent change would be convenient. Record the adjacent issue as unresolved or proposed work instead.

## 4. Start-of-session workflow

Before changing files:

1. inspect repository status, branch, recent commits, and relevant files;
2. read the required governing documents;
3. identify the session lane and exact authorized scope;
4. inspect `AUREA_DIRECTION_REFERENCE.md` and the applicable current AUREA rulings if the task touches AUREA, a proposed AUREA consumer/role, or AUREA evaluation cases;
5. inspect current dependency declarations and verify any proposed additions from authoritative sources;
6. run the current baseline guards/tests appropriate to the repository state;
7. distinguish what is observed from what is inferred or proposed.

Do not begin by repairing what merely looks incomplete.

## 5. Working method

Use these labels mentally and in reports where useful:

- **OBSERVED / MEASURED FACT** — directly inspected or measured;
- **SOURCE-DERIVED FACT** — stated by an authoritative source or ruled record;
- **INFERENCE** — conclusion drawn from facts;
- **PROPOSAL** — candidate design or next step;
- **ARCHITECTURAL DECISION** — requires explicit authority/ruling when applicable.

Rules:

- Inspect before changing.
- Prefer mechanisms over reminders.
- Make prohibited paths unexecutable where practical.
- Write fires-controls or negative witnesses for structural guards so a green test cannot mean "measured nothing."
- Preserve derivation chains through generative, interpretive, and deterministic stages.
- Permit honest `ABSENT`, `UNKNOWN`, `AMBIGUOUS`, `NOT_DETERMINABLE_FROM_RECORD`, and abstention states.
- Never invent missing values to satisfy a schema.
- Do not turn benchmark results into trust, arbitration, corroboration, collapse pressure, truth standing, goal authority, or architectural standing.
- Keep capability identity distinct from execution-profile-specific measurements and from a later proposed consumer/role.
- Treat candidate models/tools/solvers as capability workers for bounded roles, never as authorities merely because they perform well.
- Do not add project dependencies implicitly. Keep `DEPENDENCIES.md` and the requirements files synchronized with actual repository needs.
- Keep capability-specific runtimes and evaluated stacks in manifests/experiment records rather than silently promoting them to global project dependencies.
- Do not modify AUREA Core unless a separately explicit governed Core task authorizes it.
- Do not opportunistically repair adjacent ruled or unruled AUREA seams from Foundry.
- Do not infer current AUREA behavior from a historical Foundry compatibility artifact when the live AUREA record has advanced.

The wrong path should be structurally blocked where feasible, not merely discouraged in prose.

## 6. Test discipline

Before a substantive implementation, establish the relevant baseline.

After implementation:

1. run targeted tests;
2. run the full Foundry test suite that exists at that time;
3. verify the Core-boundary guard remains green;
4. verify any new structural guard with a deliberate fires-control;
5. inspect the final diff and working tree;
6. verify declared dependencies match the code/tools actually required;
7. verify no forbidden artifacts, credentials, Core code, Core data, or accidental experiment output entered Git.

A green test that never exercised its named failure mode is not evidence.

## 7. Builder → reviewer loop

A builder report is **not** accepted as the source of truth.

After every builder pass, before another builder handoff is issued, the reviewer/orchestrator must independently inspect the repository:

1. fetch the current remote `main` HEAD;
2. inspect the builder's reported commit and actual diff;
3. compare it with the previously accepted/reviewed state;
4. inspect every materially changed file relevant to the task;
5. check the builder's verification claims against the repository evidence available;
6. check dependency changes or undeclared imports/tools;
7. identify unexpected changes, omissions, scope drift, stale status, stale AUREA-direction assumptions, or new unresolved seams;
8. only then accept the pass or issue a corrective/next handoff.

Do not rely on pasted change summaries when the repository can be inspected directly.

## 8. Durable memory rule

Anything a fresh session must know to work safely belongs in the repository.

Keep these surfaces synchronized with reality:

- `AGENTS.md` — shared operating workflow;
- `REVIEWER.md` — reviewer/orchestrator role;
- `BUILDER.md` — builder role;
- `FOUNDRY_BUILD_CONTRACT.md` — normative Foundry boundary and architecture contract;
- `AUREA_DIRECTION_REFERENCE.md` — non-ruling current AUREA direction relevant to Foundry and known cross-repo freshness corrections;
- `REPOSITORY_POLICY.md` — repository/artifact/provenance policy;
- `DEPENDENCIES.md` — environment and dependency contract;
- `requirements.txt` / `requirements-dev.txt` — installable project dependency declarations;
- `FOUNDRY_STATUS.md` — concise live state and next justified phase;
- `FOUNDRY_BUILD_PATH.md` — longer gated operational roadmap and current position within it.

`FOUNDRY_STATUS.md` is not a speculative roadmap. It records what exists, what was measured, what remains unresolved, and what is next justified. `FOUNDRY_BUILD_PATH.md` carries the longer sequence and gates; it must not be mistaken for authority to bypass a future ruling.

When AUREA advances after a Foundry snapshot was written, do not silently keep calling the old snapshot "live." Record the cross-repo freshness correction and revalidate any compatibility surface before using it.

## 9. Prompt discipline

Builder prompts should normally carry **the task**, not restate the repository's entire governance.

A normal handoff may be short because the builder is required to read this repository first. Repeat governing constraints in a prompt only when the task creates an unusual risk, exception, or temporary authorization.

## 10. End-of-session report

Report concisely:

- lane;
- observed starting state;
- files changed;
- dependency changes, if any;
- tests/measurements performed and results;
- commit SHA / branch state if committed;
- unresolved findings;
- next justified pass.

Do not claim completion of work not actually built or measured.