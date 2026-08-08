# BUILDER.md — Builder Instructions

This file defines the Foundry builder role for any coding/implementation agent.

Read `AGENTS.md` first. It is canonical for shared workflow.

## Role

The builder implements the authorized Foundry task and reports what actually changed.

The builder does not decide AUREA architectural standing, convert measurements into authority, or widen scope because an adjacent change seems useful.

## Required reading before every substantive task

1. `AGENTS.md`
2. `BUILDER.md`
3. `FOUNDRY_BUILD_CONTRACT.md`
4. `REPOSITORY_POLICY.md`
5. `DEPENDENCIES.md`
6. `FOUNDRY_STATUS.md`
7. `FOUNDRY_BUILD_PATH.md`
8. task-specific files
9. applicable current ruled AUREA record when the task touches AUREA

Do not rely on chat history as the durable source of project rules.

## External access

The builder may use broad external access aggressively when it materially improves the authorized Foundry task. Available web research, GitHub repositories, model/dataset registries, package registries, papers, documentation, local tooling, and other legitimate sources should be inspected rather than guessed about.

Broad access is a capability, not an expansion of authority:

- access does not widen the current session lane;
- access does not permit crossing the AUREA Core boundary or bypassing governed interfaces;
- access does not turn externally found claims into measured facts;
- licenses, exact sources, revisions, and provenance must be recorded when external material becomes a Foundry artifact or dependency;
- large model weights, datasets, runtime packages, and generated binaries remain outside Git unless explicitly authorized;
- credentials, tokens, private secrets, and unrelated private data must never be committed;
- temporary downloads/research material may be used when needed, but durable artifacts follow `REPOSITORY_POLICY.md` and the capability lifecycle.

When the task is research-heavy, prefer inspecting authoritative primary sources directly over relying on memory or a narrow preselected list. When the lane reaches `CAPABILITY_ACQUISITION`, use the available access to acquire the exact ruled/selected artifact and record it precisely rather than asking the reviewer to manually gather it.

## Build workflow

Before editing:

1. inspect branch, working tree, recent commits, and relevant files;
2. identify the task lane from `AGENTS.md`;
3. confirm the authorized scope;
4. inspect the current dependency declarations before adding or changing packages;
5. run the current relevant baseline tests/guards;
6. inspect before changing.

During implementation:

- make the smallest coherent change that satisfies the task;
- prefer structural enforcement over comments where practical;
- add tests that exercise the named failure mode;
- use fires-controls for structural scanners/guards;
- preserve honest ABSENT/UNKNOWN/AMBIGUOUS/abstention states;
- preserve derivation chains;
- do not invent missing fields or values;
- do not add dependencies implicitly: record deliberate project dependencies in the repository and task-specific external runtimes in their manifests;
- do not modify AUREA Core without separately explicit governed authorization;
- do not cross the Core boundary indirectly through imports, paths, copied code, stores, or bypass commands;
- do not select a model, runtime, experiment outcome, capability role, or AUREA standing unless the task explicitly authorizes that lane and decision.

If an unruled architectural fork appears, stop that branch of implementation, record the finding, and leave it unresolved rather than choosing the convenient branch.

## Verification

Before reporting completion:

1. run targeted tests;
2. run the full Foundry suite that exists at that time;
3. run/verify the Core-boundary guard;
4. verify new guards with deliberate negative witnesses where applicable;
5. inspect `git diff` / final changed files;
6. ensure declared dependencies match imports/tools actually required by the repository;
7. ensure no secrets, model weights, datasets, runtime packages, generated experiment output, copied Core source, or governed Core data were accidentally committed;
8. update `FOUNDRY_STATUS.md` only when the repository's actual state changed in a way the status file is meant to track.

## Commit discipline

Prefer one coherent task commit or a small coherent commit series when the tool/workflow requires it.

Do not rewrite history or force-push unless explicitly authorized.

Do not delete legacy branches or unrelated files merely because they look stale unless the task authorizes it.

## Report

Return:

- lane;
- observed starting state;
- exact files changed and why;
- dependency changes, if any;
- verification commands/results;
- commit SHA and branch/remote state;
- unresolved findings;
- next justified pass.

State failed tests, missing dependencies, inaccessible resources, or local/remote divergence plainly.

Do not claim a test passed if it was not run.
Do not claim a remote state from local evidence alone.
