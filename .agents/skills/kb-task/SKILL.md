---
name: kb-task
description: "Mode 2: Engineering specification TASK-XXX with file contracts and DoD. Prohibits code changes."
---

# /kb-task — Mode 2: Task Specification

Use on `/kb-task <name>` or when starting Mode 2.

## 🚨 Constraints
* **READ-ONLY:** Modifying/creating code is STRICTLY PROHIBITED.
* **Exact Contracts:** Mark `[ADDED]`, `[MODIFIED]`, `[REMOVED]` (`KB-019`; aliases `[NEW]`/`[MODIFY]`/`[DELETE]` compatible); use nested symbols (`Class.method()`), never line numbers (ADR-0029).
* **Zero Speculation:** Never guess unclear requirements; insert `[NEEDS CLARIFICATION: <question>]`.

## Procedure
1. **Zero-State Guard:** Verify `SPEC.md` is not in `status: discovery`; otherwise issue a Soft Nudge before proceeding.
2. **Calculate Task ID:** Scan `docs/02_Tasks/Specs/` for next `TASK-XXX`.
3. **Identify Phase & Track:**
   - Locate/create `docs/02_Tasks/Specs/<Phase_Folder>/`.
   - Select Right-Sizing `track`: `micro` (Fast-Track), `standard` (default), or `deep` (tags `architecture`/`security`/`migration`/`public-api` with `parent_plan` for `KB-020`).
4. **Draft Specification:**
   - **Fast-Track (`--fast` / ≤ 30 LOC):** Use `docs/00_Templates/TEMPLATE_TASK_MICRO.md` (`track: micro`); fallback to standard if > 30 LOC or > 2 files.
   - **Standard:** Use `docs/00_Templates/TEMPLATE_TASK.md` (`track: standard` or `deep`).
   - Validate `## 0. Чек-лист качества ТЗ`: unambiguous requirements, localized scope, `[NEEDS CLARIFICATION: ...]` for gaps.
   - For `standard`/`deep` (`phase >= 33`): include scenario-to-test matrix (`KB-017`) and `review: pending` block (`KB-018`).
   - Define file contracts, signatures, error handling, **Verification Plan**, and **DoD**.
   - If `#techdebt`: link `DEBT-XXX` from `docs/02_Tasks/TechDebt.md` (register first if missing).
5. **Update Kanban & Roadmap:**
   - Move/add card in `docs/02_Tasks/Kanban.md` to `## ⏳ В работе (In Progress)`.
   - In `docs/02_Tasks/Roadmap.md`, replace plain `TASK-XXX` with `[[Specs/<Phase_Folder>/TASK-XXX-<slug>|TASK-XXX]]` (`[ ]`); `/kb-complete` flips to `[x]`. Do not invent missing phases.
6. **Git Sync (Conditional):**
   - `git add docs/02_Tasks/Specs/ docs/02_Tasks/Kanban.md docs/02_Tasks/Roadmap.md`, commit `"docs(spec): add TASK-XXX <slug> and set in-progress"`, push if remote exists.
7. **Terminal Step (Stop & Yield Control):** Output Anti-Echo summary, suggest `/kb-implement TASK-XXX`, STOP all tool calls.
