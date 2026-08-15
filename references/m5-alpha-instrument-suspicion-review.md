# M5-alpha Instrument-Suspicion Independent Review

**Lane:** `GOVERNANCE`
**Unit:** `M5-alpha — INSTRUMENT-SUSPICION RULE`
**Review date:** 2026-08-15
**Result:** `ACCEPTED`
**Independent reviewer-agent identity:** `/root/m5_alpha_reviewer`

## Independence and authority

The reviewer agent did not author the proposed contract insertion. It inspected the actual uncommitted repository diff independently rather than relying on a builder summary. This acceptance rests on the direct architect work order supplied on 2026-08-15; it does not invent or claim repository-visible AUREA `M5_GROUNDING.md` / Ruling-79/80 provenance.

## Exact reviewed baseline and diff

- Foundry baseline: `360f640b155fb13adf04544b81db1d73aaa4da67`.
- Baseline `FOUNDRY_BUILD_CONTRACT.md` Git blob: `bca0aac8517e509f4739a3765561c80cc318e504`.
- Baseline contract SHA-256: `4357b630b63ef7f8a7643994287560c717768eb260c1245ba71fa6041c418294`.
- Reviewed proposed contract Git blob: `a1566866ed70bc6a88c9634a083459de7522c73a`.
- Reviewed proposed contract SHA-256: `a533ffc9d32d1c7afec5866580cb94c46ae6786310ea9fb1715bda7fe4910b6c`.
- Exact diff: one 32-line additive `## Instrument-suspicion rule` section immediately after `## Measurement rule` and before `## Derivation rule`; zero deleted lines.

Mechanically removing that insertion from the proposed contract bytes, then applying the repository's LF normalization, reconstructed the baseline contract exactly: 5,872 bytes and the same SHA-256 `4357b630b63ef7f8a7643994287560c717768eb260c1245ba71fa6041c418294`. No pre-existing contract prose changed.

## Acceptance findings

The insertion satisfies every required boundary:

- it is procedural only;
- it creates no authority to rescore, reinterpret, or reopen immutable experiment history;
- it creates no positive or negative standing, trust, arbitration, corroboration, or capability conclusion;
- a total floor, total ceiling, or exact instrument boundary triggers doubt about the instrument before any capability conclusion;
- an accepting review must record which applicable controls were re-run against the same instrument version, their outcomes, and why the instrument remains believed;
- the applicable-control set explicitly includes NULL, ORACLE, WRONG, wrapped, and pipeline-path controls as appropriate;
- accepting a boundary result without that record is classified as an acceptance defect rather than a capability fact.

The motivating history is accurate. `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` contains 36 measured deterministic expectation comparisons and all 36 are false. Commit `514eed407cd43569aa587d2ad9948f71c31f5ba9` records independent acceptance of that 0/36 revision-1 history as immutable evidence. Later inspection and the durable census at `experiments/qwen3-4b-pilot-v1/diagnostics/qwen-wrapper-census.v1.json` identify the exact `<think>\n\n</think>\n\n` wrapper in all 36 revision-1 primary observations and all 108 completed observations in the census. The calibration controls at `experiments/qwen3-4b-pilot-v1/calibration/instrument-controls.v1.json` preserve the strict surface while separately exercising NULL, ORACLE, WRONG, wrapped, and production pipeline-path behavior. The post-hoc diagnostic did not rewrite, rescore, supersede, or invalidate the immutable 0/36 history.

## Scope and verification

- `git diff --check` passed.
- Before this review record was added, `git diff --name-status` contained only `M FOUNDRY_BUILD_CONTRACT.md`.
- The contract diff was 32 additions and zero deletions.
- No code, schema, corpus, dependency, experiment, calibration-evidence, dossier, comparison-representation, or Phase-7 reference file changed.
- `FOUNDRY_STATUS.md` and `FOUNDRY_BUILD_PATH.md` remained untouched during the independent decision. At the reviewed baseline, Phase 7 remains blocked at `FIRST PRODUCTION PREFLIGHT BLOCKED BY REPRESENTATION SUFFICIENCY / SUCCESSOR REPRESENTATION DECISION NEXT`; this M5-alpha acceptance does not resolve either representation defect.
- No test suite was run for this independent prose review. Final unit-level documentation/repository guards remain required after the accepted status update is added.

The proposed instrument-suspicion rule is independently accepted for inclusion in the coherent M5-alpha unit.
