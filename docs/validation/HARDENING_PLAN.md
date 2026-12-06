# Hardening Plan — Batch 01

**Working branch:** `test/hardening-batch01`  
**Base:** `main` at `8503fb56b4e96c336a0cd0f708dffc60d5372470`  
**Policy:** documentation and hardening work stays on this branch unless separately approved. No merge to `main` is implied.

## Progress

| Phase | Subject | Status |
|---|---|---|
| 0 | Historical commit / merge / frozen-file audit | **PASS** |
| 1 | Vulture and dead-code inventory | PENDING |
| 2 | To be defined and approved before execution | PENDING |
| 3 | To be defined and approved before execution | PENDING |
| 4 | To be defined and approved before execution | PENDING |
| 5 | To be defined and approved before execution | PENDING |

Only Phase 0 has been completed. The subjects and acceptance criteria for Phases 2–5 must be recorded before those phases begin; this plan intentionally does not invent their scope.

## Phase 1 — Vulture / dead-code inventory

**Status:** PENDING — not yet executed.

### Scan scope

Scan Python files across the repository, not only a presumed `src/` directory. Classify every finding into these three report sections:

**A. The 40 frozen files**
- Inspection and reporting only.
- No edits, formatting, refactoring, deletion, or automated rewriting.
- Even a high-confidence dead-code finding remains report-only.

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
- Do not create a whitelist merely to silence output. If a whitelist is needed, each entry must have a concise reason and supporting evidence (for example, a confirmed dynamically accessed MT5 API attribute). Keep whitelist additions reviewable and separate from the frozen files.
- Keep raw tool output and the manually classified findings so the inventory can be reproduced.

### Phase 1 acceptance criteria

1. Repository-wide Python scan completed with tool version and exact command recorded.
2. Findings separated into A (40 frozen files), B (other production code), and C (tests).
3. Every proposed dead-code finding manually reviewed for dynamic or indirect use.
4. No source or test file changed during inventory.
5. Findings and recommendations documented; any implementation deferred for separate approval.

## Change-control rules

- Do not modify the 40 frozen files.
- Do not change project tree structure or approved paths.
- Do not delete old branches `phase2-analysis-batch02` or `backup/2026-12-05` during hardening.
- Do not add this branch to the existing CI workflow at this stage. Revisit CI only if a later approved phase adds executable tests or code changes.
- Do not merge this branch into `main` without explicit approval.
- A phase becomes PASS only after its evidence and acceptance criteria are documented; planned or partially completed work remains PENDING.
