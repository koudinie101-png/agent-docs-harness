---
name: kb-implement
description: "Mode 3: Implement TASK-XXX or resolve BUG-XXX with verification and immediate auto-completion."
---

# /kb-implement — Mode 3: Implementation & Verification

Use on `/kb-implement <TASK-XXX | BUG-XXX>`.

## 🚨 Constraints
* **Target Adherence:** Implement strictly what is in `TASK-XXX` or fix RCA in `BUG-XXX`. No scope creep.
* **Single-Task Barrier:** Execute ONE target only. Never auto-chain without explicit user command.
* **Verification First:** Run all Verification Plan checks and test suites before completion.
* **Auto-Complete:** On verification pass, execute `/kb-complete` immediately.

## Procedure
0. **Memory-First Check:** Read `docs/06_Memory/patterns.md` (if present) before editing; follow Windows/mock/API guards.
1. **Sync & Context:**
   - If `TASK-XXX`: read `docs/02_Tasks/Specs/<Phase>/TASK-XXX-<slug>.md` (scope and Verification Plan).
     * **Context Manifest (optional):** run `python scripts/kb_state.py context TASK-XXX` to surface related ADRs, debts, patterns, and prior tasks with reasons.
     * **Spec Quality Gate (`KB-016` Preflight):** Scan for `[NEEDS CLARIFICATION: ...]`. If found, **STOP IMMEDIATELY (Stop & Yield)**: do NOT edit code; ask user to resolve markers first.
     * **Deep-Risk Check (`KB-020`):** If tags include `architecture`/`security`/`migration`/`public-api`, verify `parent_plan` is set.
   - If `BUG-XXX`: read `docs/02_Tasks/Bugs/BUG-XXX-<slug>.md` (repro & RCA).
   - Pull base branch (`git pull --rebase` if remote exists).
2. **Branching:** Trunk-Based (`main`) by default, or `feat/<target>-<slug>` for complex targets.
3. **Execute Implementation:**
   - **`TASK-XXX`:** Edit only listed files/symbols; locate code by symbol names, never line numbers (ADR-0029); keep Zero Dependencies.
   - **`BUG-XXX` (TDD Pipeline):** **RED** (failing `regression_test`) -> **GREEN** (minimal fix passes) -> **REFACTOR** (full suite passes).
4. **Verify:** Run build, tests (`python -m unittest discover -s tests`), and `python scripts/kb_lint.py --path docs` (Exit code 0). Check scenario matrix (`KB-017`) and compare `git diff --name-status` against spec scope (`KB-018`; `deep` requires `reviewer: human | independent`).
5. **Auto-Complete & Stop:** Execute `/kb-complete <TASK-XXX | BUG-XXX>`, then STOP calling tools and yield control.
