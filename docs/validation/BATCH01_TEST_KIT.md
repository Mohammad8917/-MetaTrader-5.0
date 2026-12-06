# Batch 01 Frozen-Code Test Kit

## Scope

This test kit adds tests only. It does not modify the frozen implementation files.
The tests cover the frozen core contracts/events/statuses, MT5 client lifecycle,
reconnect timing policy, market-data conversion and validation, symbol discovery,
and the read-only MT5 probe CLI. The existing analysis Batch 02 regression test is
included to detect cross-batch regressions.

## Test files

- `tests/core/test_batch01_core.py`
- `tests/mt5/test_batch01_market_data.py`
- `tests/mt5/test_batch01_connection.py`
- `tests/scripts/test_batch01_probe.py`
- `tests/analysis/test_batch02.py` (existing regression suite; not part of the four new Batch 01 test files)

## Local verification

Run from the repository root with the project's supported Python 3.13.17+ runtime:

```powershell
python -m pip install pytest pytest-cov
python -m pytest tests/core/test_batch01_core.py tests/mt5/test_batch01_market_data.py tests/mt5/test_batch01_connection.py tests/scripts/test_batch01_probe.py tests/analysis/test_batch02.py --strict-config --strict-markers --tb=long --cov=core --cov=mt5 --cov=analysis --cov=scripts.probe_mt5 --cov-branch --cov-report=term-missing --cov-report=xml:coverage.xml --cov-fail-under=95
```

The 95% threshold is a gate, not a claimed result. A local or CI run must pass
before this batch can be accepted. Review line and branch coverage separately,
and investigate every uncovered critical path. A passing coverage threshold is
not proof of defect-free behavior.

## MT5 isolation

All terminal-dependent behavior is tested with fake API objects. The tests do
not require a live terminal, broker login, market feed, or trading account, and
must never place or modify orders.
