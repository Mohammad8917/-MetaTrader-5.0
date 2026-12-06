# Hardening Plan — Batch 01

**Working branch:** `test/hardening-batch01`  
**Base:** `main` at `8503fb56b4e96c336a0cd0f708dffc60d5372470`  
**Policy:** documentation and hardening work stays on this branch unless separately approved. No merge to `main` is implied.

## Progress

| Phase | Subject | Status |
|---|---|---|
| 0 | Historical commit / merge / frozen-file audit | **PASS** |
| 1 | Vulture and dead-code inventory | IN PROGRESS |
| 2 | Targeted source hardening and regression-test reinforcement | **IN PROGRESS** |
| 3 | To be defined and approved before execution | PENDING |
| 4 | To be defined and approved before execution | PENDING |
| 5 | To be defined and approved before execution | PENDING |

Phase 0 is complete. Phase 2 is now authorized and in progress on this branch. Phases 3–5 remain undefined and must have their subjects and acceptance criteria recorded before execution.

## Phase 1 — Vulture / dead-code inventory

**Status:** IN PROGRESS — Vulture 2.16 recursive scan executed; manual dead-code review and final A/B/C classification remain open.

### Scan scope

Scan Python files across the repository, not only a presumed `src/` directory. Classify every finding into these three report sections:

**A. The 40 files previously designated as frozen**
- The repository owner has explicitly lifted the modification freeze for these files on `test/hardening-batch01`.
- Inspection, correction, formatting, and refactoring are permitted when technically justified.
- Deletion of files, functions, classes, fields, methods, tests, or public exports is not authorized.
- This authorization does not permit changes to `main` or merging this branch.

**B. Other production Python files**
- Identify and manually validate suspicious unused code.
- Record evidence and propose a correction where justified.
- Do not implement any correction without separate explicit approval.

**C. Test Python files**
- Identify potentially unused, duplicated, or redundant test code.
- Do not delete or rewrite tests automatically.
- Manually verify pytest collection, imports, references, fixtures, parametrization, indirect invocation, and calls from other tests before classifying a test/helper as unused.
- A file or function not collected directly by pytest is not automatically dead; it may be imported or called by another test.

### Vulture execution configuration

**Actual execution:** Vulture 2.16 on Python 3.13.18, with an 80% confidence threshold.

```bash
vulture . --min-confidence 80 --exclude "venv,.venv,__pycache__,.git,build,dist" --sort-by-size
```

No ignore-name patterns, ignored decorators, whitelist, or source-level suppression were used. The final scan emitted no findings. The scan is static evidence only; manual dead-code review remains open. The initial four findings and their separate, reviewed Phase 2 corrections are recorded in `VULTURE_BATCH01_INVENTORY.md`.

### Phase 1 acceptance criteria

1. Repository-wide Python scan completed with tool version and exact command recorded.
2. Findings separated into A (40 formerly frozen files), B (other production code), and C (tests).
3. Every proposed dead-code finding manually reviewed for dynamic or indirect use.
4. No source or test file changed during inventory.
5. Findings and recommendations documented; any implementation deferred for separate approval.

## Change-control rules

- The owner-authorized freeze lift applies only to `test/hardening-batch01`; it does not authorize changes to `main`.
- Do not delete any source file, test, public export, branch, or approved project path.
- Preserve the repository tree structure and existing public API contracts unless a behavior correction is justified, documented, and covered by regression tests.
- Do not disable checks, add blanket ignores, use `noqa` to hide findings, or weaken tests to obtain a green report.
- Do not delete old branches `phase2-analysis-batch02` or `backup/2026-12-05` during hardening.
- The existing Batch 01 CI workflow now also runs on `test/hardening-batch01`; its test selection, coverage threshold, and strict pytest settings remain unchanged. This branch-only trigger does not alter `main`.
- Do not merge this branch into `main` without explicit approval.
- A phase becomes PASS only after its evidence and acceptance criteria are documented; planned or partially completed work remains PENDING.

## Phase 2 — Targeted source hardening and regression tests

**Status:** IN PROGRESS.

### Scope

- Correct verified defects and strengthen contracts in the analysis and MT5 adapter layers.
- Preserve all files, public exports, test cases, and project paths.
- Preserve established exception contracts where current tests explicitly define them. Ruff suggestions are reviewed as engineering guidance, not applied mechanically.
- Keep broad exception handling only where required at the third-party MT5 boundary; failures must remain observable through logging or propagated typed exceptions.

### Work completed in this phase so far

- Replaced dynamic analysis-package exports with an explicit export list while retaining the prior names and order.
- Reworked adjacent-pivot trend comparisons using `itertools.pairwise`.
- Added finite-number and sequence validation to touch detection.
- Strengthened type and reusable-sequence validation in structure-break, trend-classification, and trendline paths.
- Made stale-session reconnect failures observable through structured warning logs without changing the existing recovery continuation behavior.
- Improved context-manager cleanup so shutdown failures remain visible and do not mask an exception raised by the context body.
- Tightened typing for context-manager self return and epoch-time numeric inputs.
- Added regression coverage for logging, cleanup failures, exception chaining, subclass context-manager behavior, finite values, and one-shot iterator rejection.
- Declared the test fake's shared instance registry explicitly as a `ClassVar`.
- Hardened canonical numeric contract conversion so oversized `Real` values that raise during `float()` conversion are normalized to the documented `ValueError` contract rather than leaking `OverflowError`.
- Hardened epoch-second conversion with the same overflow-safe conversion boundary.
- Added regression cases using very large `Fraction` values for both canonical candle validation and epoch conversion; existing finite-number and epoch-range behavior remains covered.
- Hardened `AdaptiveLookback` so an oversized integer `growth_factor` cannot leak `OverflowError` from `math.isfinite`; accepted integer factors are normalized to the declared float representation. Growth arithmetic now uses the exact integer ratio of the normalized float, avoiding intermediate float overflow for very large but valid bar counts and bounds.
- Hardened UTC normalization in canonical Candle/Tick contracts and DomainEvent envelopes so valid-but-unrepresentable aware datetimes fail through the documented `ValueError` boundary instead of leaking platform datetime conversion exceptions.
- Added regression coverage for oversized adaptive growth factors, arbitrary-precision lookback growth, and aware datetimes whose UTC conversion falls outside Python's supported datetime range.
- Hardened the standalone MT5 `to_utc` utility so exceptions from timezone-offset evaluation and UTC conversion boundaries are normalized to `ValueError`; added a regression case for an aware datetime that cannot be represented in UTC.
- Hardened `ReconnectPolicy` numeric configuration by converting accepted integer/float values through an overflow-safe boundary, checking finiteness after conversion, and storing the normalized float representation; added regression cases for oversized integer delay and multiplier values.
- Hardened analysis price clustering and equal-liquidity grouping against oversized integer conversion, non-finite tolerance/price inputs, and intermediate-sum overflow; stable means preserve finite results for large same-sign prices.
- Hardened price-zone construction to validate finite padding and source bounds and reject non-finite derived boundaries.
- Hardened SMA/EMA/RSI numeric input conversion and intermediate calculations. SMA retains linear-time rolling updates; RSI normalizes its input scale before differencing to avoid overflow on large finite values.
- Hardened ATR true-range and Wilder smoothing arithmetic so unrepresentable ranges fail explicitly rather than returning infinity.
- Hardened trendline fitting and evaluation to reject non-finite coefficients and values caused by arithmetic overflow.
- Hardened the `Pivot` value object with non-negative index, strictly later confirmation-index, enum-kind, and finite-price contracts; pivot detection now rejects one-shot/non-sequence candle inputs before indexing.
- Hardened symbol metadata adapters to translate expected vendor record-access and iteration failures into domain exceptions while preserving the original exception as the cause; regression tests cover both property-access and iterator failures.
- Hardened `MT5Client` lifecycle recovery with an explicit pending-shutdown state: a failed shutdown remains retryable on a later close or before reinitialization, and failed terminal health checks mark cleanup as pending. Regression tests cover both recovery paths.
- Hardened candle/tick mapping and collection adapters to translate expected vendor record-access and iterator failures into `DataValidationError` while preserving the original cause; regression tests cover failing record accessors and failing iterators.
- Hardened breakout and rolling-reference analysis entry points with explicit sequence, element-type, and chronological-candle validation; preserved close-confirmation and prior-window exclusion semantics.
- Hardened liquidity-sweep detection with explicit level-kind/finite-price validation, chronological candle checks, and rejection of unrepresentable overshoot arithmetic.
- Hardened trend classification and BOS/CHOCH detection to require confirmation-ordered pivot histories; BOS/CHOCH additionally rejects non-chronological candles and duplicate `(pivot index, kind)` identities.
- Hardened equal-liquidity grouping against duplicate `(pivot index, kind)` inputs so a repeated object cannot inflate the touch count.
- Added invariant checks to the immutable `PriceZone` value object for finite bounds/center, ordered geometry, center containment, and a positive integer observation count.
- Executed Vulture 2.16 at 80% confidence across the 40 production Python files and five pytest modules. The initial four reports were manually classified: two were required `__exit__` protocol parameters and two were unused variadic parameters in test fakes. The test fakes were narrowed to their actual no-argument calls, and protocol parameters were explicitly underscore-prefixed; the final Vulture rerun emitted no findings. Full manual dead-code review remains open.
- Hardened candle/tick collection adapters so vendor iterator `ValueError` and `OverflowError` are normalized without rewrapping existing `DataValidationError` from individual records.
- Marked MT5 shutdown cleanup as pending after both `initialize()` exception and false-return failures; later connection attempts retry shutdown before initialization. Regression tests cover both failure modes.

### Validation status

- Historical run **#78** executed the five original tracked test modules: **135 passed**, branch-aware coverage **97.02%**. [Run #78](https://github.com/Mohammad8917/-MetaTrader-5.0/actions/runs/47668587211).
- Historical run **#81** executed six selected test files: **137 passed**, branch-aware coverage **97.02%**. [Run #81](https://github.com/Mohammad8917/-MetaTrader-5.0/actions/runs/47677881132).
- Latest run **#84** on commit `a8e04b3ae4a6285d78605359efe4bd64305501b2` executed the selected suite: **141 passed**, branch-aware coverage **97.13%**, with the 95% gate unchanged. Ruff production, Ruff tests/scripts, and Vulture 2.16 passed. [Run #84](https://github.com/Mohammad8917/-MetaTrader-5.0/actions/runs/47680037328).
- Historical baseline: Ruff 0.17.6 reported 33 `TRY004` and 6 `RUF022` findings in production paths. Commit `98bcfcb1054db3f2512268d72ec772cff1f39953` added the root `pyproject.toml`, sorted six public `__all__` lists without removing names, and recorded the exception in `RUFF_DECISIONS.md`. The only configured ignore is `TRY004`; `RUF022` remains selected and is fixed.
- Workflow #81 confirms Ruff succeeds on production paths and tests/scripts. No `noqa`, `--exit-zero`, or `|| true` was introduced; regression tests pin the ignore list and six export lists.
- Run #81 measured **1,025 mutants; 706 killed; 319 survived; score 68.88%**. Run #83 measured **1,025 mutants; 744 killed; 281 survived; score 72.59%**. Latest run #84 measured **1,025 mutants; 746 killed; 279 survived; 0 timeout; 0 no-tests; 0 suspicious; 0 segfault; 0 skipped; score 72.78%** across scoped `core/` and `mt5/` sources. The score clears the 60% review floor but remains below 80%; survivors require manual behavioral review. [Run #84](https://github.com/Mohammad8917/-MetaTrader-5.0/actions/runs/47680037328).
- Mutation evidence is uploaded on each run as `mutant-details.txt`; run #84 includes all 1,025 outcomes. The 30-mutant sample and its findings are recorded in `MUTANT_TRIAGE.md`; 10 sampled mutants were killed by the added regression tests, 7 further survivors were reviewed as equivalent, and 13 diagnostic-message survivors remain under review. The other 259 survivors outside the sample remain unreviewed. No survivor was automatically ignored or counted as killed.
- The repository tree contains **40 production Python files** in the designated code scope; the test files are additional and were not counted as production files.
- Phase 2 remains IN PROGRESS; no overall hardening PASS is claimed.

### Commit-history audit

The original history comparison for `main..test/hardening-batch01` showed **146 commits ahead, 0 behind**. The 146 subject lines contained **130 unique subjects**; repeated subjects were found in several file-scoped changes (for example, public-export updates across distinct package `__init__.py` files and ValueError-contract work across distinct modules). No subject began with an explicit `Revert` marker. This does not prove that no content-level reversal exists; the repeated-subject samples were checked against their changed paths and did not represent the same file being blindly re-applied.

**Decision:** no interactive rebase, squash, force-push, or history rewrite was performed. The commits remain auditable and the branch remains a fast-forward descendant of the recorded `main` base. A rebase is not justified by repeated titles alone.

### Diagnostics policy

- Existing `ValueError` behavior is retained where the repository's tests explicitly establish it as the public contract; related TRY004 suggestions are not mechanically applied.
- Public `__all__` names are preserved and now alphabetically ordered under the approved RUF022 decision; the exact six export lists are pinned by regression tests.
- Broad catches at the MT5 extension boundary are not hidden or suppressed; reconnect and last-error fallback failures are logged, while operation failures are wrapped and chained.
- No lint rule, test, or runtime check has been disabled to produce a green result. `TRY004` is the sole centrally documented Ruff exception; `RUF022` is fixed and remains active.
