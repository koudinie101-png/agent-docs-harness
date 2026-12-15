---
name: kb-plan
description: "Mode 1: Conceptual analysis, RFC, and PLAN-XXX creation. Prohibits code changes."
---

# /kb-plan — Mode 1: Planning / RFC

Use on `/kb-plan <name>`, feature planning, or architecture design.

## 🚨 Constraints
* **READ-ONLY:** Modifying/creating code is STRICTLY PROHIBITED.
* **Constructive Partner:** Critique flaws and offer 1–2 alternatives.

## Procedure
1. **Source Discovery & Intent Routing:**
   - **Zero-State Guard:** If `SPEC.md` is missing or `status: discovery`, issue a Soft Nudge to run `/kb-research` (Mode 0) first or confirm proceeding.
   - **Explicit Idea:** Classify Right-Sizing `track`:
     - *Track Micro:* If ≤ 30 LOC and 1–2 files (typo, config), Soft Nudge to run `/kb-task --fast` directly.
     - *Track Deep (`KB-020` Pre-flight Nudge):* If tags include `architecture`, `security`, `migration`, `public-api`, or new external deps (ADR-0001), suggest `/kb-research <idea>` first. On direct planning, populate `research_basis` (or `basis_note` if `none`) to satisfy `KB-020`.
     - *Track Standard:* Default path for multi-file features/refactorings.
   - **No Argument (`/kb-plan`):** Rank Icebox (`docs/02_Tasks/Roadmap.md`) by value AND **Evidence Status** (`🔬` validated via `RESEARCH`/`ADR`, `🧪` hypothesis, `⏸` parked; never hand-edit badges), 1-line rationale each, and a top pick.
   - *Evidence Nudge (once/session for `🧪` top pick):* offer **(A)** narrow `/kb-research <topic>`, **(B)** plan with "Research Basis & Unvalidated Assumptions", **(C)** plan now (recommend **A** for irreversible changes, **B** otherwise).
   - **TechDebt Check:** Read `docs/02_Tasks/TechDebt.md` for relevant `DEBT-XXX`.
2. **Clarify & Challenge:** Review requirements, edge cases, and risks.
3. **Draft Plan:** Break down tasks, modules, and risks.
4. **User Approval (Mandatory):** Present summary and get explicit confirmation.
5. **Record Plan:**
   - Next `PLAN-XXX` in `docs/02_Tasks/Plans/` using `TEMPLATE_PLAN.md` (`track: standard | deep`).
   - Add card to `## 📥 Бэклог (Backlog)` in `docs/02_Tasks/Kanban.md`.
   - From Icebox: promote to sequential Phase in `Roadmap.md` with ADR/Research links.
   - `#techdebt` plan: register `DEBT-XXX` in `docs/02_Tasks/TechDebt.md` (`Active P3 Debt`) and link from `PLAN-XXX`.
6. **Git Sync (Conditional):**
   - `git add docs/02_Tasks/Plans/ docs/02_Tasks/Kanban.md docs/02_Tasks/Roadmap.md`, commit `"docs(plan): record PLAN-XXX <slug> and update backlog"`, push if remote exists.
7. **Terminal Step (Stop & Yield Control):** Output Anti-Echo summary, suggest `/kb-task <name>`, STOP all tool calls.
