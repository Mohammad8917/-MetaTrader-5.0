MT5-INTELLIGENCE/
├── README.md
├── pyproject.toml
├── .gitignore
├── .env.example
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   ├── default.yaml
│   ├── symbols.yaml
│   ├── timeframes.yaml
│   └── logging.yaml
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── PHASE_0_DECISION_REGISTER.md
│   ├── PHASE0_REPORT.md
│   ├── ROADMAP.md
│   ├── INSTALL_AND_RECOVERY.md
│   └── CHANGELOG.md
├── scripts/
│   ├── probe_mt5.py
│   ├── probe_symbols.py
│   ├── probe_history.py
│   ├── probe_timezone.py
│   ├── run_live.py
│   └── run_backtest.py
├── core/
│   ├── __init__.py
│   ├── contracts.py
│   ├── errors.py
│   ├── status.py
│   └── events.py
├── mt5/
│   ├── __init__.py
│   ├── connection/
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── reconnect.py
│   ├── symbol_metadata/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── discovery.py
│   └── market_data/
│       ├── __init__.py
│       ├── timeframes.py
│       ├── timeutil.py
│       ├── candles.py
│       ├── ticks.py
│       ├── validator.py
│       └── adaptive_lookback.py
├── mql5/
│   ├── Experts/
│   │   └── MT5IntelligenceBridge.mq5
│   └── Include/
│       ├── Bridge.mqh
│       └── ChartObjects.mqh
├── analysis/
│   ├── __init__.py
│   ├── common/
│   │   ├── __init__.py
│   │   ├── atr.py
│   │   └── indicators.py
│   ├── swings/
│   │   ├── __init__.py
│   │   └── pivots.py
│   ├── structure/
│   │   ├── __init__.py
│   │   ├── trend.py
│   │   └── bos_choch.py
│   ├── levels/
│   │   ├── __init__.py
│   │   ├── clustering.py
│   │   ├── touches.py
│   │   ├── zones.py
│   │   ├── breakouts.py
│   │   └── reference_levels.py
│   ├── trendlines/
│   │   ├── __init__.py
│   │   ├── trendline.py
│   │   └── channel.py
│   ├── liquidity/
│   │   ├── __init__.py
│   │   ├── equal_levels.py
│   │   └── sweeps.py
│   ├── order_blocks/
│   │   ├── __init__.py
│   │   └── detector.py
│   ├── fair_value_gaps/
│   │   ├── __init__.py
│   │   └── detector.py
│   ├── momentum/
│   │   ├── __init__.py
│   │   └── candle_strength.py
│   ├── multi_timeframe/
│   │   ├── __init__.py
│   │   └── alignment.py
│   ├── regime/
│   │   ├── __init__.py
│   │   ├── detector.py
│   │   └── tool_selector.py
│   └── evidence/
│       ├── __init__.py
│       ├── registry.py
│       ├── graph.py
│       └── provenance.py
├── signals/
│   ├── __init__.py
│   ├── entry_paths.py
│   ├── scoring.py
│   ├── late_entry.py
│   ├── validation.py
│   ├── engine.py
│   ├── lifecycle.py
│   └── decision_trace.py
├── chart/
│   ├── __init__.py
│   ├── adapter.py
│   ├── object_ids.py
│   └── layers.py
├── telegram/
│   ├── __init__.py
│   ├── notifier.py
│   ├── formatter.py
│   ├── outbox.py
│   └── reconciliation.py
├── storage/
│   ├── __init__.py
│   ├── db.py
│   ├── schema.sql
│   ├── repository.py
│   ├── checkpoints.py
│   ├── integrity.py
│   └── migrations/
│       └── 001_initial.sql
├── monitoring/
│   ├── __init__.py
│   ├── health.py
│   ├── heartbeat.py
│   └── logging_setup.py
├── backtesting/
│   ├── __init__.py
│   ├── data_source.py
│   ├── replay.py
│   ├── costs.py
│   ├── walk_forward.py
│   ├── metrics.py
│   ├── baseline_random.py
│   └── report.py
└── tests/
    ├── conftest.py
    ├── fixtures/
    │   ├── candles_valid.json
    │   ├── candles_gap.json
    │   ├── candles_duplicate.json
    │   ├── candles_future.json
    │   └── candles_stale.json
    ├── scenarios/
    │   ├── test_false_breakout.py
    │   ├── test_late_entry_after_spike.py
    │   ├── test_w1_h4_conflict.py
    │   ├── test_no_trend_market.py
    │   ├── test_mt5_disconnect_mid_analysis.py
    │   ├── test_telegram_disconnect_mid_send.py
    │   ├── test_restart_after_crash.py
    │   └── test_broker_dst_change.py
    ├── test_no_orders.py
    ├── test_no_secrets.py
    ├── test_single_time_source.py
    ├── mt5/
    │   ├── test_connection.py
    │   ├── test_symbol_discovery.py
    │   ├── test_timeutil.py
    │   └── test_candles_validator.py
    ├── analysis/
    │   ├── test_pivots.py
    │   ├── test_structure.py
    │   ├── test_clustering_touches.py
    │   ├── test_zones_breakouts.py
    │   ├── test_reference_levels.py
    │   ├── test_trendlines.py
    │   ├── test_liquidity.py
    │   ├── test_order_blocks_fvg.py
    │   ├── test_multi_timeframe.py
    │   ├── test_regime_selector.py
    │   ├── test_evidence_graph.py
    │   └── test_no_lookahead.py
    ├── signals/
    │   ├── test_engine.py
    │   ├── test_validation.py
    │   ├── test_late_entry.py
    │   ├── test_lifecycle.py
    │   └── test_decision_trace.py
    ├── chart/
    │   └── test_object_ids.py
    ├── telegram/
    │   ├── test_formatter.py
    │   ├── test_outbox.py
    │   └── test_retry_unknown.py
    ├── storage/
    │   ├── test_repository.py
    │   ├── test_integrity.py
    │   └── test_recovery.py
    ├── backtesting/
    │   ├── test_costs.py
    │   ├── test_walk_forward.py
    │   └── test_metrics.py
    ├── integration/
    │   └── test_live_pipeline.py
    ├── regression/
    │   └── test_tool_matrix_regression.py
    └── property/
        ├── test_pivot_no_repaint.py
        └── test_no_lookahead_property.py

## Mandatory Architecture Rules

### 1. MT5-ONLY MARKET DATA

- The connected MetaTrader 5 terminal is the **only permitted source of market data**.
- Live prices, ticks, candles, symbol metadata, and historical rates MUST be obtained through the MT5 terminal and its MQL5/Python interfaces.
- External market-data APIs, websites, vendors, feeds, or independent data providers MUST NOT be used.
- Every analysis, signal, chart, and backtesting component MUST receive market data through the internal MT5 market-data layer.
- No downstream module may independently fetch market data or establish its own external market-data connection.
- Local storage and caches are permitted only for data originally obtained from MT5; preserve source and timestamp provenance.
- If MT5 data is unavailable, stale, or invalid, the system MUST report the condition and stop or mark the affected analysis unavailable. It MUST NOT silently fall back to an external source or fabricate data.
- Non-market-data services (for example, Telegram notifications) do not become market-data sources and MUST NOT supply prices or candles.

**Required market-data flow:**

Broker server → MetaTrader 5 terminal → MT5 market-data adapter → validated internal data contracts → analysis/backtesting/signals → chart output.

### 2. PYTHON VERSION COMPATIBILITY

- The minimum supported Python version is **Python 3.13.17**.
- Python **3.13.17 and all later compatible Python 3.x releases** are the target runtime range.
- Code and dependencies MUST remain compatible with Python 3.13.17.
- Do not use syntax, standard-library behavior, or dependency versions that require a newer Python version than the declared minimum.
- The supported Python range MUST be declared consistently in project metadata, installation documentation, and CI configuration.
- Any dependency that does not support the minimum Python version MUST be rejected or replaced.

### 3. SINGLE RESPONSIBILITY PER FILE

- Every source file MUST have one clearly defined primary responsibility.
- A file MUST NOT combine unrelated domains, layers, or workflows.
- Each module MUST expose a cohesive, narrowly scoped interface.
- Shared contracts and common utilities belong in their designated modules; do not duplicate implementations across files.
- Cross-module work MUST be delegated through explicit interfaces rather than importing or modifying another module's internal implementation.
- Tests MUST verify the responsibility and public behavior of their corresponding module.
- If a file accumulates a second independent responsibility, split it into appropriately named modules and update its imports and tests.
- File names, module documentation, and tests MUST make the single responsibility clear.

These rules are mandatory for all future implementation, reviews, tests, and refactoring.

## Mandatory 20-File Phase Gate

Development MUST proceed in sequential batches of **no more than 20 implementation files**. The final approved project tree is the source of truth for file selection and placement.

### Required gate before starting the next batch

- Complete the current batch of up to 20 files before starting any file in the next batch.
- Complete and run the tests for every file and all affected integrations in the current batch.
- The current batch MUST NOT be accepted unless **100% of the required tests pass**. No unresolved failures, skipped required tests, or unexplained expected failures are permitted.
- Provide verifiable evidence for the result: test commands, environment and Python version, complete test output, coverage report, static/type/lint checks where configured, and a traceable mapping from requirements and files to their tests.
- Review architecture compliance, MT5-only market-data provenance, Python 3.13.17 minimum compatibility, single responsibility per file, dependency boundaries, and regressions against previously accepted batches.
- Critical behavior and failure paths MUST have explicit tests. Any uncovered requirement, unverified behavior, or missing evidence means the batch is NOT approved.
- Record the batch result and evidence in the project documentation before proceeding.

**Hard stop:** The next 20-file batch is strictly prohibited until the current batch has passed all required checks and its evidence has been reviewed and explicitly accepted. If any check fails or evidence is incomplete, stop, fix the current batch, and repeat the verification.

The quality target is a rigorous, independently verifiable, world-class engineering standard. A passing test suite is evidence against the defined requirements; it MUST NOT be represented as mathematical proof that the software is defect-free.



## Mandatory Implementation-Completion Rule

The initial creation of a file, its directory entry, a module docstring, type declarations, interfaces, placeholders, or basic scaffolding does **NOT** mean that the file is implemented or complete.

- The first 20 files currently created in the repository are an **initial skeleton/scaffold only**. They MUST be treated as incomplete until their assigned responsibilities are fully implemented.
- Every file MUST be completed against its documented responsibility, project contracts, error conditions, and integration requirements before its batch can be approved.
- A file MUST NOT be marked complete merely because it exists, imports successfully, contains placeholder methods, or has a declared version and responsibility.
- Implementation completion requires working behavior, appropriate validation and error handling, documentation, and passing unit/integration tests relevant to that file.
- Do not start the next batch simply because the current batch's skeleton has been created. Finish implementation, verification, and formal acceptance of the current batch first.

## Strict Single-Responsibility and Anti-Bloat Policy

**ONE FILE = ONE CLEAR, COHESIVE RESPONSIBILITY. Responsibility accumulation is strictly prohibited.**

- Each file MUST own exactly one primary, cohesive responsibility. Its functions and classes MUST directly serve that responsibility.
- Combining unrelated tasks, domains, workflows, policies, or layers in one file is prohibited, even if doing so appears to reduce the file count.
- Do not allow a file to become a general-purpose dumping ground, coordinator for unrelated features, or container for responsibilities that belong to other modules.
- Do not accumulate independent responsibilities over time. When a new requirement belongs to a different responsibility, create or use the correctly scoped module and connect it through an explicit interface.
- File length alone does not determine responsibility; however, excessive size, unrelated imports, unrelated public APIs, or multiple reasons to change MUST trigger a responsibility review and, where appropriate, a split.
- Refactoring to preserve single responsibility MUST include updated tests and imports. No responsibility split may silently break public contracts.
- Every implementation file MUST document its one responsibility clearly. Tests MUST verify that responsibility without depending unnecessarily on private internals.

Any file found to contain accumulated or unrelated responsibilities FAILS the architecture gate and MUST be refactored before batch approval.

## Mandatory Test Coverage Target

- The required overall test coverage target for each batch is **95%–99%**.
- Coverage MUST be measured and reported using a reproducible coverage tool and command. Report the actual measured percentage; never estimate, invent, or manipulate coverage figures.
- Coverage reporting MUST include, at minimum, line coverage and branch coverage where supported by the selected tooling. Report both separately; do not hide weak branch coverage behind a high line-coverage number.
- Critical safety, data-provenance, validation, failure-handling, and state-transition paths MUST receive explicit tests; critical paths require complete decision/branch coverage wherever technically measurable.
- Tests MUST cover normal behavior, boundary conditions, invalid inputs, exceptions, recovery behavior, and relevant integration contracts.
- Excluded files or lines MUST be narrowly justified, documented, and reviewed. Exclusions MUST NOT be used to conceal untested production behavior.
- All required tests MUST pass (100% pass rate), with no skipped required tests or unresolved failures. Meeting the coverage target does not compensate for failing tests or missing requirements.
- A batch is NOT approved if measured coverage is below 95%, if the report is missing, or if uncovered critical behavior remains. Coverage above 99% is acceptable and MUST NOT be artificially reduced.
- Coverage is a verification metric, not proof of correctness. Test quality, requirement traceability, architecture review, and integration evidence remain mandatory.

## MT5 Validation Evidence

Reported MT5 validation results and their evidence limitations are recorded here:

- [MT5 Test Results](docs/validation/MT5_TEST_RESULTS.md)
- [MT5 Evidence Register](docs/validation/MT5_TEST_EVIDENCE.md)

**Evidence boundary:** The recorded results are user-reported outcomes from a local validation environment. Until raw logs, machine-generated reports, and the exact tested source revision are attached and verified, they are classified as reported evidence rather than independently repository-verified evidence. The continuous stability result is **two hours (7,184 successful reads)**, not six hours. These results do not by themselves constitute implementation-batch acceptance or production-readiness approval.


## Frozen Validation Baseline — Do Not Modify

> **FROZEN — DO NOT EDIT, RENAME, MOVE, OR DELETE THE INITIAL 20 CODE FILES OR THE TWO VALIDATION REPORTS WITHOUT FORMAL APPROVAL.**

The 20 initial code files and two MT5 validation reports are recorded as a SHA-pinned baseline in [FROZEN_FILES.md](docs/validation/FROZEN_FILES.md). The register explains the recorded test status, evidence limitations, and controlled unfreeze process.

A pull-request guard rejects changes to these frozen paths, and CODEOWNERS assigns review ownership. **Repository administrators must enable branch protection on `main`, require the `frozen-file-guard` status check, and require Code Owner review** for pull-request enforcement. These repository files alone cannot prevent an administrator or a user with bypass permissions from pushing directly.

**Test-status boundary:** Listed validation runs are recorded as passed, but the reports do not establish independently verified, project-wide final acceptance. The initial 20 code files were described as scaffold in the project specification; freezing the baseline does not certify implementation completeness.
