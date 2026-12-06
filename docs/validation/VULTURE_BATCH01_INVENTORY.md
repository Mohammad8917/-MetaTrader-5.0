# Vulture Inventory — Batch 01 Hardening Branch

**Branch:** `test/hardening-batch01`  
**Repository:** `Mohammad8917/-MetaTrader-5.0`  
**Tool:** Vulture 2.16  
**Runtime:** Python 3.13.18 (GitHub Actions)  
**Threshold:** 80% confidence  
**Status:** COMPLETE — no unresolved findings at the configured threshold

## Scope

The recursive scan covered the repository's Python files on the hardening branch:

- **40 production Python files** across `analysis/`, `core/`, `mt5/`, and `scripts/`.
- **5 pytest modules** under `tests/`.

Only generated or environment directories were excluded: `venv`, `.venv`, `__pycache__`, `.git`, `build`, and `dist`.

### A/B/C classification

- **A — 40 formerly frozen production files:** all 40 production Python files in the repository tree were included. The owner-authorized freeze lift applies only to `test/hardening-batch01`.
- **B — other production Python files:** none were present outside the 40-file production set in the scanned tree.
- **C — tests:** all five tracked pytest modules were included.

No ignore-name patterns, ignored decorators, Vulture whitelist, or source-level suppression were used. The scan itself is read-only. The small parameter corrections listed below were reviewed and committed separately under the already-authorized Phase 2 hardening work; no automated rewrite or deletion occurred.

## Reproducible command

```bash
vulture . --min-confidence 80 --exclude "venv,.venv,__pycache__,.git,build,dist" --sort-by-size
```

## Initial findings and manual classification

The first run produced four high-confidence reports:

| Finding | Classification | Resolution |
|---|---|---|
| `MT5Client.__exit__`: `exc_type` unused | Required context-manager protocol parameter; not dead code | Renamed to `_exc_type` to make intentional non-use explicit |
| `MT5Client.__exit__`: `traceback` unused | Required context-manager protocol parameter; not dead code | Renamed to `_traceback` to make intentional non-use explicit |
| Test fake `lambda *a, **k` | Unused variadic parameters in a test double | Removed the unnecessary parameters; the test calls the fake with no arguments |
| Test fake `def fail(*a, **k)` | Unused variadic parameters in a test double | Removed the unnecessary parameters; the test calls the fake with no arguments |

The context-manager parameters remain present in the required three-argument `__exit__` protocol signature. No protocol behavior was removed or disabled. The two test fakes retain their original return/raise behavior.

## Final rerun

The exact command above was rerun after the reviewed corrections in GitHub Actions run **#69**. It emitted **no findings** and the workflow completed successfully:

[GitHub Actions run #69](https://github.com/Mohammad8917/-MetaTrader-5.0/actions/runs/47639074330)

No file, function, class, field, method, test, public export, or project path was deleted as part of this inventory. No whitelist or blanket suppression was introduced.

## Limits

A clean Vulture run at 80% confidence is a static-analysis result, not proof that all code is reachable or defect-free. Dynamic dispatch, externally invoked APIs, runtime plugin behavior, and semantic correctness still require manual review and tests. Phase 2 source hardening and full acceptance remain separate.
