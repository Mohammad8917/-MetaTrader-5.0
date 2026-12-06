# Ruff decisions — Batch 01

**Branch:** `test/hardening-batch01`  
**Policy owner:** repository owner  
**Scope:** the targeted Ruff rule set used by `.github/workflows/batch01-tests.yml`.

## Decision record

### TRY004 — retained as a documented exception

**Disposition:** selected by Ruff and centrally ignored; no inline `noqa` comments are used.

The 33 existing TRY004 findings recommend replacing `ValueError` with `TypeError` for invalid input types. Batch 01 deliberately preserves the established `ValueError` validation contract across the core contracts, MT5 adapters, and analysis entry points. Changing exception classes can break callers and existing exception handling even when the rejected input is invalid.

The exception is narrowly scoped to TRY004 in the root `pyproject.toml`. It is not a blanket Ruff bypass: every other selected rule remains an error, and Ruff still reports failures for the other selected rules.

**Risk:** a caller may reasonably expect Python's conventional `TypeError` distinction. The current repository contract and regression suite instead establish `ValueError`; this decision preserves compatibility rather than silently changing that contract.

**Review trigger:** revisit during an explicitly approved public-API/exception-contract review before a later batch changes validation semantics. Any change must include an API decision, compatibility assessment, and regression tests. Until then, keep the exception centralized and exact.

### RUF022 — fixed, not ignored

**Disposition:** all six affected public `__all__` lists are alphabetically ordered.

The six affected modules are:

- `analysis/__init__.py`
- `analysis/common/__init__.py`
- `analysis/levels/__init__.py`
- `analysis/liquidity/__init__.py`
- `analysis/structure/__init__.py`
- `mt5/symbol_metadata/__init__.py`

Only ordering changed. Every exported name is retained; no module, symbol, function, class, or public export was removed. The test suite pins the exact export lists and their order. The order is now an explicit, deterministic convention rather than an accidental sequence.

**Risk:** code that introspects the iteration order of `__all__` will observe the alphabetized order. The names and importability of the public exports remain unchanged. The owner-approved Batch 01 decision is to adopt alphabetical order and protect it with a regression test.

## Automated contract

`tests/analysis/test_ruff_contract.py` verifies that:

1. the selected Ruff rule set is explicit;
2. `TRY004` is the only configured ignore;
3. `RUF022` is not ignored;
4. the six public export lists retain their exact members and are alphabetically ordered.

The CI workflow runs this test. Ruff findings are not hidden with `noqa`, `--exit-zero`, `|| true`, or a weakened exit status.
