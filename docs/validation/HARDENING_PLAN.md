# Hardening Plan — Batch 01

**Working branch:** `test/hardening-batch01`  
**Base:** `main` at `8503fb56b4e96c336a0cd0f708dffc60d5372470`  
**Policy:** documentation and hardening work stays on this branch unless separately approved. No merge to `main` is implied.

## Progress

| Phase | Subject | Status |
|---|---|---|
| 0 | Historical commit / merge / frozen-file audit | **PASS** |
| 1 | Vulture and dead-code inventory | PENDING |
| 2 | Targeted source hardening and regression-test reinforcement | **IN PROGRESS** |
| 3 | To be defined and approved before execution | PENDING |
| 4 | To be defined and approved before execution | PENDING |
| 5 | To be defined and approved before execution | PENDING |

Phase 0 is complete. Phase 2 is now authorized and in progress on this branch. Phases 3–5 remain undefined and must have their subjects and acceptance criteria recorded before execution.

## Phase 1 — Vulture / dead-code inventory

**Status:** PENDING — not yet executed.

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

The proposed options below are a starting configuration, not an already validated command. Before running, check the installed Vulture version and its supported CLI options, then preserve the exact version and command in the report.

```bash
vulture . \
  --min-confidence 80 \
  --exclude "venv,.venv,__pycache__,.git,build,dist" \
  --ignore-names "visit_*,from_*,to_*,__*__,setUp,tearDown" \
  --ignore-decorators "@app.*,@pytest.*,@fixture" \
  --sort-by-size
```

Interpretation safeguards:
- Confidence is a triage signal, not proof that code is unreachable.
- Ignore patterns can hide real findings; record the exact exclusions and ignored names/decorators.
- Review dynamic dispatch, reflection, plugin/entry-point use, framework discovery, and externally invoked public APIs manually.
- Do not create a whitelist merely to silence output. If a whitelist is needed, each entry must have a concise reason and supporting evidence (for example, a confirmed dynamically accessed MT5 API attribute). Keep whitelist additions reviewable and separate from source changes.
- Keep raw tool output and the manually classified findings so the inventory can be reproduced.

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
- Do not add this branch to the existing CI workflow at this stage. Revisit CI only if a later approved phase adds executable tests or code changes.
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

### Validation status

- A focused, isolated validation harness completed with **12 passed** (this harness predates the latest overflow-hardening edits and does not validate those edits).
- The latest numeric-overflow, adaptive-lookback, and UTC-boundary hardening changes and regression tests are committed, but have **not yet been executed** in the full repository test environment.
- The additional analysis-layer numeric safeguards (clustering, equal levels, zones, SMA/EMA/RSI, ATR, and trendlines), symbol-adapter exception-boundary changes, and their new regression tests are also committed but **have not yet been executed** in the repository test environment.
- The full repository pytest suite, the current KIT Ruff run, and the current KIT coverage run have **not yet been executed against this branch**.
- GitHub Actions reported no push-triggered workflow run for the reviewed head.
- Phase 2 remains IN PROGRESS; no overall hardening PASS is claimed.

### Diagnostics policy

- Existing `ValueError` behavior is retained where the repository's tests explicitly establish it as the public contract; related TRY004 suggestions are not mechanically applied.
- Public `__all__` ordering is preserved rather than reordered solely to satisfy RUF022.
- Broad catches at the MT5 extension boundary are not hidden or suppressed; reconnect and last-error fallback failures are logged, while operation failures are wrapped and chained.
- No lint rule, test, or runtime check has been disabled to produce a green result.
