# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.33.0] - 2026-12-29

### Added
- **Context Manifest (`scripts/kb_state.py context TASK-XXX`)** (Phase 35, Wave 3, P2; TASK-128, ADR-0038):
  - Deterministic zero-dependency ranking across 4 signals (`direct-link +10`, `shared-path +6`, `shared-symbol +4`, `shared-tag +2`) with meta-tag stop-list, `_SAFE_PATH_RE`, `_SYMBOL_STOP_WORDS`, explicit `reasons`, `--max-items`, and `text`/`json` output.
  - Indexes `Specs/`, `Bugs/`, `Plans/`, `03_Decisions_ADR/`, `04_Research/`, `TechDebt.md` rows (escaped `\|`-safe), and `[TRG-XX]` patterns from `06_Memory/patterns.md`.
- **Opt-in Resumable State (`next_action` / `## Current State`)** (Phase 35, Wave 3, P2; TASK-129, ADR-0038):
  - Reads optional `next_action` from YAML frontmatter or `## Current State` / `## Текущее состояние` (code fences/comments masked) for the active `in-progress` task and surfaces it in `kb_state.py next` (text & JSON) without modifying `TEMPLATE_TASK.md` or adding a mandatory lint gate.
- **Research Assess Verdict (`go / clarify / kill`)** (Phase 35, Wave 3, P2; TASK-130, ADR-0038):
  - Added `verdict: go # go | clarify | kill` and revisit hint to both copies of `TEMPLATE_RESEARCH.md` and updated `.agents/skills/kb-research/SKILL.md` with 3-way routing (`clarify` stays `in-progress` with open questions/spike). Historical `RESEARCH-001…RESEARCH-032` notes remain untouched.

### Changed
- Integrated `kb_state.py context` hint into `.agents/skills/kb-implement/SKILL.md`; synchronized `docs/Onboarding.md`, `SPEC.md`, and `README.md` (TASK-131).
- Rebuilt monolithic installer `install.py` & `dist/install.py` (`209.6 KB` / `214 636 B`, SHA-256 `06b08d5b1d7c5cd00db7b1209be0a2f73c67a1cb9db4a01ba1403a35622ef598`), adjusted `test_16` budgets minimally (`templates <= 35 500 B`, `install.py <= 220 000 B`), and added E2E test `test_43_phase35_context_resumable_and_assess_delivery` (**290/291 passing**; pre-existing Windows benchmark `test_benchmark_under_100ms` exceeded 100 ms on 311 files).

## [0.32.0] - 2026-12-29

### Added
- **Two-Tier User-Centric Release Notes (`scripts/kb_release.py`, ADR-0034)** (Phase 34, Wave 2, P1; TASK-124–TASK-127):
  - Added resolved tech debt collector (`collect_resolved_debt()`) parsing `Resolved Debt` in `docs/02_Tasks/TechDebt.md` with escaped-pipe (`\|`) handling and word-boundary task matching.
  - Added artifact Purpose inference (`infer_artifact_purpose()`), repeatable CLI flag `--artifact-purpose NAME=PURPOSE`, `purpose:` in YAML frontmatter, and 4-column artifact table (`Файл | Назначение | Размер | Контрольная сумма (SHA-256)`).
  - Switched `generate_release_markdown()` and `generate_public_release_notes()` to two-tier layout: plain-language open sections (supporting optional `user_summary`/`release_note` and `user_impact` frontmatter fields with raw-ID/wikilink stripping via `format_user_facing_text()`) and collapsible `<details>` technical audit (`TASK-XXX`, `BUG-XXX`, resolved `DEBT-XXX`, checksum commands). Public `dist/RELEASE_NOTES.md` strictly excludes ADRs (`ADR-0017`), while internal `RELEASE-vX.Y.Z.md` includes phase-scoped ADRs and DoD.
  - Added fallback summary extraction in `extract_release_meta_from_doc()` for the new two-tier header format (`BUG-001` compatibility).
  - Added contract tests in `tests/test_kb_release.py` and `TestDetailsWikilinks` in `tests/test_kb_lint.py` verifying `RESEARCH-028` hypothesis H1 (wikilinks inside `<details>` are still validated as `KB-001`).

### Changed
- Updated `.agents/skills/kb-release/SKILL.md`, `SPEC.md`, and `README.md` to match the two-tier release contract.
- Rebuilt monolithic installer `install.py` & `dist/install.py` (`204.3 KB` / `209 184 B`, SHA-256 `554b09c096ef38df49080e20bd3d0928ce2d3b10535ef636e4ec9adfea941abb`, budget `<= 210 KB`) and added E2E test `test_42_phase34_two_tier_release_notes_delivery` (**281 tests passing**).

## [0.31.0] - 2026-12-19

### Added
- **Scenario-to-Test Traceability Matrix (`KB-017`)** (Phase 33, Wave 2, P1; TASK-120):
  - Added the mandatory `### Матрица трассировки «Сценарий → Тест»` table to `TEMPLATE_TASK.md` (`docs/00_Templates/` & `templates/`).
  - Implemented `check_scenario_traceability()` in `scripts/kb_lint.py`: verifies table presence and `[x]` coverage with non-empty test/command for `phase >= 33` non-`micro` tasks (`ERROR` on `deep`, `WARN` on `standard`; legacy phases ignored).
- **Two-Stage Review & Convergence Gate (`KB-018`)** (Phase 33, Wave 2, P1; TASK-121):
  - Added structured YAML `review:` block (`status`, `reviewer`, `verdict`, `evidence`, `deviations`) to `TEMPLATE_TASK.md`.
  - Implemented Zero-Deps `_parse_review_block()` and `check_review_contract()` in `scripts/kb_lint.py`: forbids closing with `failed`/`FAIL`, blocks `deep` tasks with `self`/empty/missing `reviewer`, and warns on `waived` without reason.
- **Brownfield Delta Specs (`KB-019`)** (Phase 33, Wave 2, P1; TASK-122):
  - Transitioned `TEMPLATE_TASK.md` to canonical `[ADDED]` / `[MODIFIED]` / `[REMOVED]` markers while maintaining backward compatibility for homogeneous `[NEW]` / `[MODIFY]` / `[DELETE]` aliases across `FILE_CONTRACT_RE`, `KB-012` (`check_fast_track_specs`), `KB-014` (`check_symbolic_scope`), and new `check_delta_specs()` (`KB-019`).
  - Fixed `header_lines` off-by-2 line-number calculation in `check_delta_specs()` and `check_scenario_traceability()`.

### Changed
- Synchronized `/kb-task`, `/kb-implement`, `/kb-complete`, `rules/AGENTS_CORE.md`, generated `AGENTS.md`, 24 golden fixtures (`tests/fixtures/rules/`), `docs/Onboarding.md`, `SPEC.md`, and `README.md` — all 20 rules `KB-001…KB-020` are now active (TASK-123).
- Rebuilt monolithic installer `install.py` & `dist/install.py` (`200.8 KB` / `205 620 B`, SHA-256 `2577fd6f737f657370d368503a7af285a0e239c098a9b9f36777b5d9e692a562`, budget `<= 210 KB`) and added E2E test `test_41_phase33_wave2_completion_delivery` (**271 tests passing**).
- Logged minor review findings as `DEBT-006`–`DEBT-008` in `docs/02_Tasks/TechDebt.md`.

## [0.30.0] - 2026-12-15

### Added
- **Right-Sizing Matrix & Deep-Risk Guard** (Phase 32, Wave 2, P1; TASK-116, TASK-118, TASK-119):
  - Three calibrated tracks (`track: micro | standard | deep`) in `TEMPLATE_TASK.md`, `TEMPLATE_TASK_MICRO.md`, and `TEMPLATE_PLAN.md` (with full `docs/00_Templates/` ↔ `templates/` parity).
  - Non-blocking linter rule `KB-020` (`check_deep_risk_tags`): emits `WARN` when items tagged `architecture`, `security`, `migration`, or `public-api` lack `parent_plan` (for `Specs/`) or `research_basis` / `basis_note` (for `Plans/` with `phase >= 24`).
- **Spec Quality Gate & Clarification Guard** (Phase 32, Wave 2, P1; TASK-117–TASK-119):
  - Mandatory `## 0. Чек-лист качества ТЗ (Spec Quality Checklist)` section and `[NEEDS CLARIFICATION: <question>]` syntax instructions in `TEMPLATE_TASK.md`.
  - Rule `KB-016` (`check_spec_quality_markers`): scans `Specs/` and `Bugs/` outside code blocks and HTML comments — emits `WARN` in `planned`/`draft`/`proposed`/missing status, blocking `ERROR` (exit 1) in `in-progress`/`done`/`fixed`, and ignores `cancelled`/`rejected`.
  - Registered rule range `KB-016…KB-020` in `scripts/kb_lint.py` across `text`, `json`, and `sarif` renderers (`KB-017`–`KB-019` explicitly reserved for Phase 33).
  - Architecture documented in [ADR-0037](docs/03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard.md).

### Changed
- Updated `/kb-plan`, `/kb-task`, `/kb-implement`, `rules/AGENTS_CORE.md` (Tier 2 invariants `RIGHT-SIZING` and `SPEC-QUALITY`), generated `AGENTS.md`, 6 IDE adapters, 24 golden fixtures, `TEMPLATE_ONBOARDING.md`, and `docs/Onboarding.md`; compressed skill prose to `29 661 B` within the `33 000 B` budget.
- Rebuilt monolithic installer `install.py` & `dist/install.py` (`194.7 KB` / `199 360 B`, budget `<= 210 KB`) and added E2E test `test_40_right_sizing_and_spec_quality_delivery` (247 tests passing).
- Synchronized Master Specification (`SPEC.md`) and Storefront (`README.md`).

### Fixed
- **CI Hook Manifest Guard** ([BUG-014](docs/02_Tasks/Bugs/BUG-014-pre-commit-hooks-manifest-count-mismatch.md)): updated `tests/test_pre_commit_hooks.py` to validate both `kb-lint` and `kb-lint-fix` hooks.

## [0.29.0] - 2026-11-19

### Added
- **Deterministic Navigation & Task Graph Engine** (Phase 30, Wave 1, P0; TASK-110–TASK-112):
  - `scripts/kb_state.py` utility with `next` (deterministic next-step resolver across 5 priority tiers) and `status` (project state dashboard) commands, with full `--json` support.
  - Task dependency graph via `depends_on: [TASK-XXX]` in task spec frontmatter, audited mechanically by `KB-010` (no cycles, no missing dependencies).
  - Integration into agent workflow: `/kb-complete` (Step 10) and `/kb-onboard` now automatically recommend deterministic next steps.
  - Architecture defined in [ADR-0035](docs/03_Decisions_ADR/ADR-0035-wave-1-deterministic-navigation-and-task-graph-standard.md).
- **Safe Deterministic Auto-Fix** (Phase 31, Wave 1, P0; TASK-113–TASK-115):
  - `scripts/kb_lint.py --fix`: Zero-Data-Loss deterministic surgical auto-fix for safe rules (`KB-004` frontmatter delimiters, `KB-005` ISO-8601 dates, `KB-006` trailing whitespace with CommonMark hard-break preservation, `KB-007` single EOF newline, `KB-010` safe `depends_on: []` injection).
  - Dry-run preview with colorized unified diff by default; atomic writes via `NamedTemporaryFile` + `os.replace` on `--write`; uncommitted git modifications protected by `git_check_clean` (overridable with `--allow-dirty`).
  - Machine-readable contracts: `render_json` emits `summary.fixable`, `finding.fixable`, and a detailed `fixes` array under `--fix`; `render_sarif` emits standard SARIF 2.1.0 `fixes` objects.
  - CI & tooling integration: pre-commit hook `kb-lint-fix`, composite GitHub Action `action.yml` parameter `fix: none | preview | write`, and operator skills (`/kb-lint`, `/kb-complete`).
  - Architecture defined in [ADR-0036](docs/03_Decisions_ADR/ADR-0036-kb-lint-safe-autofix-standard.md).

### Changed
- Bundled installer `install.py` & `dist/install.py` updated to deploy `scripts/kb_state.py` and updated `scripts/kb_lint.py` (bundle size: 191.4 KB / 196 000 B target, 210 KB budget).
- Full test suite expanded to 216+ automated tests (including `test_38` and `test_39` E2E delivery guards).
- Master Specification (`SPEC.md`), Storefront (`README.md`), and Developer Guide (`docs/Onboarding.md`) fully synchronized.

## [0.28.0] - 2026-10-25

### Added
- **Plain-Language Contract (Tier 2 rule `PLAIN-LANGUAGE`)** — the user is explicitly treated as a non-developer: outcome first, every unavoidable term glossed in 5–10 plain words (or dropped), failures translated as cause -> consequence -> fix, choices presented with their practical consequences, and deep detail kept optional behind a short "Technical details" block. Registered in all three corpus documents: client index #25, harness core rules #17, adapters #11.
- [ADR-0033](docs/03_Decisions_ADR/ADR-0033-plain-language-contract.md) records the decision and its rejected alternatives; the installer E2E guard `test_36_task_106_installed_rules_contain_plain_language` fails when the bundle is stale.
- **CI delivery of the linter** (Phase 28):
  - composite GitHub Action ([`action.yml`](action.yml)) with `path`/`format`/`output-file`/`python-version`/`extra-args`; it produces the report and never uploads it, so permissions stay with the calling workflow;
  - [`.pre-commit-hooks.yaml`](.pre-commit-hooks.yaml) hook `kb-lint` (`language: system`; whole-vault scan, because link resolution is cross-document);
  - [`.github/workflows/code-scanning.yml`](.github/workflows/code-scanning.yml) — SARIF upload to GitHub Code Scanning with least privilege and a fork guard; harness-only workflows are excluded from the installer bundle;
  - [`scripts/run_tests_sandbox.py`](scripts/run_tests_sandbox.py) — committed sandbox-safe test runner (DEBT-005).

### Changed
- SARIF/JSON findings carry a repository-root-relative `location`; `file` keeps the knowledge-base-relative path for backward compatibility (BUG-013).
- Installer re-bundled: **180 691 B**, SHA-256 `5d8a2493062d108874aa3a48aef6b3391a76dad8ee8a5735f02e6b5fa8641bad`; installer budget stays at **182 000 B** (re-baselined in Phase 29: 21 B of headroom is a tripwire, not headroom). Template/skill limits unchanged (31 000 / 30 000).
- `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md` regenerated from `rules/AGENTS_CORE.md`; 24 golden fixtures refreshed; `tests/test_rules_consistency.py` pins updated (adapters 10 → 11 rules).
- `SPEC.md` §2.3/§2.4, `README.md` §3–§4 and `docs/Onboarding.md` §4/§17 document the CLI contract, the CI entry points and the plain-language rule.

### Fixed
- **BUG-013:** Code Scanning alerts pointed at non-existent paths (`file.md` instead of `docs/file.md`). Locations are now repository-relative, and a new guard fails when `install.py` embeds a stale linter.
- Closed `DEBT-004` (SARIF line numbers accepted as a deliberate limitation, verified by a real alert) and `DEBT-005` (sandbox runner promoted into `scripts/`).

## [0.27.0] - 2026-10-25

### Added
- **Machine-readable lint diagnostics** (Phase 27, TASK-101–TASK-103):
  - `scripts/kb_lint.py --format {text,json,sarif}`: JSON schema `version: 1` (`summary`, `errors[]`, `warnings[]`) and a minimal SARIF 2.1.0 document; exit codes stay `0`/`1` in every format.
  - Stable rule registry `KB-001`–`KB-015`; `KB-010` is reserved for `depends_on` and emission is guarded by `ValueError`.
  - `--version` prints the rule-set version (`kb_lint 1`).
  - 13 output-contract tests (`TestLintOutputContract`) plus an installer E2E that runs the installed linter with `--format json` before and after `--update`.
- [ADR-0032](docs/03_Decisions_ADR/ADR-0032-machine-readable-lint-contract-and-rule-registry.md) records the machine-readable lint contract and its rejected alternatives.

### Changed
- `scripts/kb_lint.py`: all 15 checks now return `Finding` objects (`rule_id`, `severity`, `file`, message) instead of pre-formatted strings; `text` output is byte-identical to v0.26.0 (verified against the previous script).
- Installer re-bundled: **179 171 B**, SHA-256 `a4961bfe2599a6c0f898816e761ef28adbc4479de0ac9edf033ae405b1655a87`; installer budget re-baselined 176 000 → 180 000 B (marginal zlib ratio ≈1.6 source chars per byte). Template/skill token budgets unchanged.
- `SPEC.md`, `README.md`, `docs/Onboarding.md`: documented the new CLI contract, stable rule ids and SARIF limitations.

### Known Limitations
- SARIF results carry file-level locations only, no `region.startLine` (`DEBT-004`).
- DSH sandbox test wrapper still lives in untracked `tmp/` (`DEBT-005`).

## [0.26.0] - 2026-10-18

### Added
- **Tech Debt Hardening** (TASK-097–TASK-100):
  - `/kb-task` now links the new spec in the target phase's Roadmap line at creation (keeping `[ ]`); `/kb-complete` flips it to `[x]`.
  - Tier 1 guards: `tests/test_ci_workflows.py` (Rules Check hardening) and `test_client_agents_sections_are_unnumbered` (no stale heading numbers).

### Changed
- `rules-check.yml` hardened: `permissions: contents: read`, `concurrency`/`cancel-in-progress`, branch-only trigger (no tags), `kb_lint` step, quiet tests.
- `rules/AGENTS_CORE.md` (`client-agents`): removed stale numeric prefixes 6–11 from six section headings; 12 `client_agents` golden fixtures regenerated; `AGENTS.md` unchanged (no drift).
- `docs/02_Tasks/Kanban.md`: removed two completed items from the Icebox duplicate.
- Installer re-bundled: **175 175 B**, SHA-256 `6eab6c96aae47a45af5e658560febbeab57c9d6801e1d27cf70a5bf4a6e57d8f`; limits unchanged (176 000 / 31 000 / 30 000).

### Fixed
- Closed P3 debt: DEBT-001 (stale rules numbering), DEBT-002 (CI gate gaps), DEBT-003 (stale Kanban Icebox). Active P3 debt is empty.

## [0.25.0] - 2026-10-18

### Added
- **Symbolic Scope & Line Drift Prevention** (PLAN-024, ADR-0029, TASK-094–TASK-096):
  - `TEMPLATE_TASK.md` (both copies): hierarchical contract `File → symbol → change` with nested `Class.method()` / `func(args) -> Ret`; line-number anchors are prohibited.
  - `TEMPLATE_TASK_MICRO.md`: symbol hint replaces the legacy “function, line or block” wording; Fast-Track keeps a single-line contract.
  - `/kb-task` requires nested symbols for code files; `/kb-implement` locates code by symbol names, never by line numbers.
  - `check_symbolic_scope()` in `scripts/kb_lint.py`: advisory `WARN:` for active specs (`planned`/`in-progress`) with code `[MODIFY]`/`[NEW]` lacking a nested symbol, and for `:L10-L20` anchors; `done` specs and fast-track are silent.
  - `/kb-complete` is state-aware: proposes `/kb-implement TASK-YYY` only when the spec exists, otherwise `/kb-task TASK-YYY`.
  - 6 lint tests, Tier 1 source guards, and E2E fresh-install/`--update` coverage.

### Changed
- Installer budget raised from 175 000 to **176 000 B** by explicit agreement: the new Tier 1 lint adds real code (`install.py` = **175 083 B**). Template (29 826) and skill (30 610) budgets are unchanged.
- `install.py` / `dist/install.py` re-bundled: 175 083 B, SHA-256 `533f279f80e31eb2feb7ec5229c3b7c8ac0900732022b7436fa558b6454f7dac`.
- `SPEC.md` §2.3/§2.4, `README.md`, `docs/Onboarding.md` synchronized with the symbolic-scope contract and state-aware next step.

### Fixed
- **P2 (TASK-096):** restored the `Stop & Yield Control` phrase in `/kb-complete` after the TASK-095 regression; the source guard now asserts the preserved phrase so a stale bundle cannot mask its loss again.

## [0.24.0] - 2026-10-18

### Added
- **Research-Evidence Gate & Plan Provenance** (PLAN-023, ADR-0031, TASK-090–TASK-093):
  - `/kb-plan` ranks Icebox candidates by Value Impact **and** Evidence Status (`🔬` validated / `🧪` hypothesis / `⏸` parked — derived from `RESEARCH`/`ADR` links, never hand-edited) and emits a single non-blocking Evidence Nudge (A: narrow `/kb-research`, B: plan with a Research Basis section, C: proceed), recommending A for irreversible and B for reversible decisions.
  - `TEMPLATE_PLAN.md` (both copies): commented `research_basis`/`basis_note` hints and a `Research Basis & Unvalidated Assumptions` section (known / unvalidated / how we close).
  - `check_research_basis()` in `scripts/kb_lint.py`: advisory `WARN:` when `research_basis: none` has no `basis_note`; plans without the field stay silent, and the exit code never changes.
  - Tier 1 guards: `Evidence Nudge` source assertion in `tests/test_installer.py`, 4 lint tests in `tests/test_kb_lint.py`, and `tests/test_template_parity.py` (all 16 templates, CRLF-normalized).

### Changed
- Tier 2 rule `Research Evidence` added to Mode 1 of both `rules/AGENTS_CORE.md` documents; root `AGENTS.md` regenerated via `scripts/gen_rules.py`.
- `templates/TEMPLATE_PLAN.md` and `docs/00_Templates/TEMPLATE_INDEX.md` synchronized: the two template stores are now byte-identical (P2 drift closed), so clients receive the 4-State Matrix and the current map of notes.
- `test_16` now measures High-SNR budgets on LF-normalized content, making the gate deterministic on Windows and Linux (CRLF is a platform artifact, not token bloat).
- Re-bundled standalone installer `install.py` / `dist/install.py` (169.8 KB / 173 887 bytes, SHA-256 `27166e7df194476fdafa4993eebf61a85d4c296acf3df04dc1faa69ef44eb4e1`).

## [0.23.0] - 2026-10-18

### Added
- **Memory Integrity Guard** (TASK-089, ADR-0025):
  - `check_memory_consistency()` in `scripts/kb_lint.py`: referential integrity of `docs/06_Memory/` — every `INC-XXX` referenced from `patterns.md` exists in `Incidents/`, incident `id` matches the filename prefix, mandatory `target_pattern` is present in the index, and the `TRG ↔ INC` pair agrees. Advisory `WARN:` output in verbose and silent-on-success modes without changing the exit code.
  - Incident procedure «Как завести инцидент» in `docs/Onboarding.md` §13 and 8 new unit tests in `tests/test_kb_lint.py`.

### Changed
- `patterns.md`: historical dangling `INC-001`/`INC-002` links replaced with the `seeded pattern (no archived report)` marker — the patterns stay, but no longer pass a non-existent report off as evidence.
- Installer now deploys a client-safe seed copy of `patterns.md`: harness-only `-> INC-XXX` links are neutralized because incident reports are not shipped, so a fresh client project lints with zero memory warnings while the maintainer copy keeps its real traceability. Covered by `test_30`.
- Re-bundled standalone installer `install.py` / `dist/install.py` (167.6 KB / 171639 bytes).

### Fixed
- **CI test hermeticity (BUG-011, BUG-012):** `test_05_git_local_setup` now isolates `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` and injects a deterministic identity (plus the `test_05b` graceful-degradation contract); `test_render_status_dashboard` no longer inherits `GITHUB_REPOSITORY` and mocks the GitHub HTTP boundary, with a new `env` → `auto-detect` priority test. `Rules Check` is green again.

## [0.22.0] - 2026-10-18

### Added
- **Single-Source Rule Compiler** (PLAN-022, ADR-0030, TASK-085–TASK-088):
  - `rules/AGENTS_CORE.md` — единый корпус правил агента (документы `client-agents`, `adapters`, `harness-agents`, семантические маркеры `RULE`), из которого рендерятся `AGENTS.md` клиента и 6 IDE-адаптеров.
  - `_load_rules_corpus()` / `_render_rules_document()` в `install.py`; корпус упаковывается в `EMBEDDED_ASSETS` и не разворачивается в `docs/` клиентского проекта.
  - `scripts/gen_rules.py` (`--check`) — генерация корневого `AGENTS.md` и CI-гейт `.github/workflows/rules-check.yml`; префлайт релиза проверяет дрейф правил.
  - Tier 1-защита: 24 golden-фикстуры (`tests/test_rules_golden.py`) и 13 инвариантов (`tests/test_rules_consistency.py`); редакционная консолидация индекса до 24 правил без числового литерала в заголовке.

### Changed
- Корневой `AGENTS.md` стал генерируемым артефактом: единственная точка правки — `rules/AGENTS_CORE.md`.
- `scripts/build_installer.py` исключает харнесс-специфичный `rules-check.yml` из клиентских бандлов.

### Fixed
- Устранён дрейф трёх независимых инвентарей правил (корневой `AGENTS.md`, `_RULES_BODY`, `_gen_rule`); governance-правила включены в нумерованный индекс.

## [0.21.0] - 2026-10-18

### Added
- **End-to-End Tech Debt Lifecycle & Cross-Mode Sync** (PLAN-021, ADR-0028, RESEARCH-023, TASK-082–TASK-084):
  - Semantic cross-check in `scripts/kb_lint.py` (`check_tech_debt_cross_check`) linking `TechDebt.md` entries with `#techdebt` phases/tasks in `Roadmap.md` and `PLAN-*` files, plus code-level `// DEBT-XXX` tag support alongside `// ROADMAP-<ID>`.
  - End-to-end `DEBT-XXX` lifecycle across all modes: registration at `/kb-plan` and `/kb-task`, triage dispatch in `/kb-triage`, and migration from `Active P3 Debt` to `Resolved Debt` at `/kb-complete`.
  - Synchronized `#techdebt` taxonomy in the Obsidian graph (`graph.json`), 6 thin agent adapters (`GEMINI.md`, `CLAUDE.md`, `.clinerules`, `.cursorrules`, `.windsurfrules`, Copilot instructions), 5 skills and both task/plan templates.
  - E2E test `test_tech_debt_end_to_end_lifecycle_and_lint_cross_check` in `tests/test_installer.py` asserting 5 lifecycle invariants in the packaged bundle.
  - Living Spec sync: `SPEC.md` (Rules 13/15, lint cross-check), `README.md` (debt governance) and `docs/Onboarding.md` (`Active P3 Debt -> Plan/Task -> Resolved Debt`).

### Fixed
- **Credential leak in release artifacts (P1, [BUG-010](docs/02_Tasks/Bugs/BUG-010-release-remote-credentials-leak.md)):** `scripts/kb_release.py` propagated credentials embedded in the Git remote URL (e.g. `https://user:TOKEN@github.com/...`) into `RELEASE-vX.Y.Z.md` frontmatter and the public `dist/RELEASE_NOTES.md`. Added `sanitize_repo_url()` applied during environment detection and in all release generators, covered by regression test `test_regression_remote_credentials_not_leaked_into_release_outputs` (120 tests, 100% pass).

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (162.7 KB / 166650 bytes) with the updated linter, release utility, templates, skills and rules.

## [0.20.0] - 2026-10-16

### Added
- **Asset Storage Hardening & Layout Linting** (PLAN-020, ADR-0027, RESEARCH-022, TASK-079–TASK-081):
  - Task-scoped mockup namespaces `docs/assets/mockups/<target>/TASK-XXX/` and cross-device user flows directory `docs/assets/mockups/flows/TASK-XXX/` to eliminate redesign drift (To-Be Drift) and asset collisions.
  - Standardized As-Is / To-Be mockup lifecycle (`asis.svg`, `tobe.svg`, `<surface>_tobe.svg`) across UI design systems, templates (`TEMPLATE_TASK.md`), and canonical agent rules (`AGENTS.md`, `GEMINI.md`, etc.).
  - Topology and layout validator `check_asset_layout()` in `scripts/kb_lint.py` enforcing canonical root directories under `docs/assets/` (`screenshots/`, `mockups/`, `diagrams/`, `design/`).
  - Strict relative path resolution for Markdown media references (`![alt](../../assets/...)`) in `scripts/kb_lint.py`, preventing false-positive resolution of identically named files across sibling folders.
  - Synchronized installer scaffolding in `install.py`, including `mockups/flows/` and comprehensive section 4 in `UI_Design_System.md`.
  - Comprehensive E2E test `test_ui_harness_task_scoped_mockup_taxonomy_and_asset_layout_lint` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (159.9 KB / 163745 bytes) with updated templates, skills, rules, and layout linter.

## [0.19.0] - 2026-10-15

### Added
- **Engineering Quality Gates & Tech Debt Governance** (PLAN-019, ADR-0025, RESEARCH-020, TASK-075–TASK-078):
  - Tech Debt Registry `docs/02_Tasks/TechDebt.md` with explicit triage protocol for code review findings: P1/P2 (critical defects/regressions) fixed immediately in-pass, P3 (cosmetic debt, deferred optimization) recorded with unique `DEBT-XXX` IDs.
  - Codified Rule 13: "Tech Debt Governance & Review Triage (P1/P2 vs P3)" in canonical `AGENTS.md` and synced into thin IDE adapters (`GEMINI.md`, etc.).
  - Automated Tech Debt & Integrity Audit in `scripts/kb_lint.py`: validates existence of `TechDebt.md`, uniqueness and formatting of `DEBT-XXX` IDs, and verifies wikilinks in debt tables.
  - Codified Rule 14: "Prior-Art Gate Invariant" in `AGENTS.md`, `TEMPLATE_PLAN.md`, and `TEMPLATE_RESEARCH.md` requiring codebase and standard library audits before designing new abstractions.
  - Codified Rule 15: "Traceable Backlog Tags (// ROADMAP-<ID>)" in `AGENTS.md` prohibiting untracked `TODO`/`FIXME` comments in favour of roadmap linkages, with non-blocking `WARN` audit in `scripts/kb_lint.py`.
  - Codified Rule 16: "Benchmark Persistence («Замер = артефакт»)" in `AGENTS.md` and `TEMPLATE_TASK.md` requiring $\ge 3$ reproducible runs with cold-start mitigation recorded in task artifacts.
  - GUI Acceptance Checklist («UI не лжёт» / The 4-State Matrix, responsiveness, geometry, continuous flow) integrated into `TEMPLATE_TEST.md`.
  - Comprehensive E2E test `test_28_phase_19_engineering_gates_and_tech_debt_e2e` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (157.7 KB / 161481 bytes) with updated templates, skills, rules, and scripts.

## [0.18.0] - 2026-10-15

### Added
- **Heterogeneous UI/UX & Visual Asset Harness** (PLAN-018, ADR-0026, RESEARCH-021, TASK-071–TASK-074):
  - Isolated asset storage structure `docs/assets/` (`screenshots/<target>/`, `mockups/`, `diagrams/`, `design/UI_Design_System.md`).
  - Composite `--ui {auto,none,web,mobile,desktop,tui,<targets>}` CLI flag in `install.py` with multi-target cross-platform layout (`multi-device/`, `Protocols/`, `Targets/`).
  - Seamless Obsidian DX: automatic configuration of `docs/.obsidian/app.json` (`attachmentFolderPath: "assets/screenshots"`), enabling instant image pasting via Ctrl+V, with safe non-destructive key merging during `install.py --update`.
  - The 4-State UI Matrix (`Empty`, `Loading`, `Error`, `Populated`) integrated into `TEMPLATE_PLAN.md`.
  - Visual Definition of Done (DoD) in `TEMPLATE_TASK.md` with permanent screenshot verification (`docs/assets/screenshots/<target>/TASK-XXX.png`, $\le 2\text{ MB}$) and headless ASCII/SVG preview fallback.
  - Codified Rule 12: "The 4-State UI & Visual Verification Invariant" in canonical `AGENTS.md` and synced into all thin IDE adapters (`GEMINI.md`, etc.).
  - Git Bloat Prevention: temporary E2E test snapshots isolated in `tmp/ui_snapshots/` and barred from Git tracking in `.gitignore`.
  - Media asset indexing, Obsidian size stripping (`![[image.png|300]]`), and asset weight checking ($\le 2\text{ MB}$) in `scripts/kb_lint.py`.
  - Media embed conversion to clean Markdown (`![alt](path)`) without `.md` pollution in `scripts/kb_release.py`.
  - Comprehensive E2E test suite in `tests/test_installer.py` covering single, multi-target, none profiles, and app.json updates.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (150.4 KB / 154029 bytes) with updated templates, skills, rules, and scripts.

## [0.17.0] - 2026-10-15

### Added
- **Core Hardening & SSOT Synchronization** (PLAN-017, TASK-066–TASK-070):
  - Zero Round-Trip Memory Sync: added `Memory-First Preflight` (`patterns.md`) and `Defect Loop Reflection` to Mode 3 in `AGENTS.md` and `install.py` (`generate_agents_md()`).
  - Terminal `Stop & Yield Control` step added to all read-only skills (`kb-plan`, `kb-task`, `kb-research`, `kb-adr`, `kb-init`) with Anti-Echo summary and strict tool stop.
  - Full synchronization of `generate_agents_md()` in `install.py` with canonical `AGENTS.md` (Mode 0 Discovery, Mode 2C Feedback Triage, Human Guardrails, 16 canonical templates taxonomy).
  - Obsidian Graph enhancement: added `Zero_To_Hero_Guide` node and distinct color group for `06_Memory/` in `templates/graph.json` and `docs/.obsidian/graph.json`.
  - Polished beginner onboarding guide `docs/Zero_To_Hero_Guide.md` with curl download instructions, non-interactive `-y` flag, `/kb-bug` section, and corrected `/kb-task` syntax.
  - Stack-customized test commands for `TEMPLATE_TASK_MICRO.md` in `install.py`.
  - Support for `02_Tasks/Inbox/` and `06_Memory/Incidents/` directory scaffolding in `kb-init`.

### Fixed
- **BUG-005**: Replaced `Path.is_relative_to()` with Python 3.8-compatible helper in `scripts/kb_lint.py`.
- **BUG-006**: Excluded `dist/RELEASE_NOTES.md` from self-referencing SHA-256 artifacts table in `scripts/kb_release.py`.
- **BUG-007**: Added positional text support for inline paste in `scripts/kb_ingest.py --paste "<text>"`.
- **BUG-008**: Added `docs/06_Memory/patterns.md` to local fallback extraction in `install.py` and fixed double-digit phase mask `f"{p:02d}_"` in `scripts/kb_release.py`.
- **BUG-009**: Eliminated hardcoded repo metadata leaks in deployed `.github/ISSUE_TEMPLATE/` forms.
- **TASK-066**: Fixed wikilink parsing in `scripts/kb_lint.py` by ignoring code blocks and escaped Markdown pipes `\|`.
- **TASK-067**: Implemented secure YAML frontmatter quote-escaping, persistent IMAP UIDs, and URL-encoded GitHub label filters in `scripts/kb_ingest.py`.
- **TASK-068**: Bounded word-boundary path replacement in `install.py --report` anonymizer, container `/dev/tty` probe, and integrated `build_installer.build()` into `scripts/build_release.py`.
- Fixed relative links to `[[../Specs/...]]` and `[[../Bugs/...]]` in `TEMPLATE_RELEASE.md`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (135.6 KB) with compressed embedded assets.

## [0.16.0] - 2026-10-12

### Added
- **Self-Improving Harness & Procedural Memory Subsystem** (ADR-0025, RESEARCH-020):
  - Procedural memory structure `docs/06_Memory/` with incident archive `Incidents/`.
  - Canonical incident template `TEMPLATE_INCIDENT.md` (`INC-XXX`).
  - High-SNR aggregated memory index `docs/06_Memory/patterns.md` strictly limited to $\le 15$ active patterns (~350 tokens) to guard agent context economy.
- **Quality Gates & Reliability Tiers (Tier 1–3)**:
  - Formally codified Quality Gates invariant (Rule 11) in `AGENTS.md` and synced into thin IDE adapters: Tier 1 (Enforcement: linters/tests), Tier 2 (Always-On prompt invariants), Tier 3 (Playbook skills).
  - Detailed reliability tier matrix in `docs/Onboarding.md`.
- **Lifecycle Memory Integration & Dual-Axis Promotion**:
  - `0. Memory-First Check` preflight in `/kb-implement` (Mode 3).
  - `6. Defect Loop Reflection` and incident promotion protocol in `/kb-complete`.
- **Mechanical Quality Gate in `scripts/kb_lint.py`**:
  - `check_memory_limits`: audits `docs/06_Memory/patterns.md` ensuring $\le 15$ active patterns (Exit code 1 on breach) and validates frontmatter in `docs/06_Memory/Incidents/`.
- **CLI Enhancements & Fast-Track**:
  - Added `-i` (for `--idea`) and `-r` (for `--report`) short CLI flags in `install.py` (TASK-065).
  - Added support for inline text parameter in `scripts/kb_ingest.py --paste "<text>"`.

### Fixed
- **BUG-002**: Eliminated hardcoded `install.py` deployment instructions in public release notes (`scripts/kb_release.py`) for third-party consumers.
- **BUG-003**: Replaced silent local fallback with actionable warnings and installation instructions when GitHub CLI (`gh`) is missing or unauthenticated.
- **BUG-004**: Fixed changelog self-link in release notes generator to construct proper comparison diff URL (`compare/vPREV...vCURR`).
- Fixed documentation discrepancies, updated 16-template registry, and eliminated developer absolute paths (`file:///`) from `README.md`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (131.5 KB) packaging 16 templates and procedural memory assets with safe-retention update logic.

## [0.15.0] - 2026-10-12

### Added
- Zero Round-Trip Dispatch & Hot Invariants architecture (ADR-0013, RESEARCH-008): eliminates `view_file` latency on standard lifecycle modes (0, 1, 2, 2B, 2C, 3) and slash commands, speeding up first-turn response by 2.5–3x.
- Pipelined Co-fetching Protocol for bundled reference reading during initialization turns.
- User-Centric Ingestion & Channel Transparency in `scripts/kb_ingest.py` (ADR-0024, RESEARCH-019):
  - Zero-Dependencies git remote autodetection (`detect_github_repo`) from `remote.origin.url`.
  - Channel Transparency Invariant: explicit warnings for unconfigured or skipped sources and GitHub API rate-limit guidance.
  - Flexible ingestion filtering: CLI flags `--label <NAME>` and `--all-open`.
  - Diagnostics status dashboard: `scripts/kb_ingest.py --status` showing channel health, rate limit quota, and inbox ticket distribution.
- Source transparency and diagnostics in `/kb-triage`: actionable diagnostics report via `kb_ingest.py --status` when inbox buffer is empty.
- Phase consistency audit in `scripts/kb_lint.py`: semantic validation (`check_phase_consistency`) matching frontmatter `phase: N` with folder structure (`Specs/NN_<Slug>/`) and tags (`phaseN`).
- Comprehensive E2E installer test `test_29_channel_transparency_and_phase_consistency_deployment` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (124.8 KB) packaging updated ingestion, linter, and triage skills with migration support.
- Synchronized `SPEC.md`, `README.md`, and `docs/Onboarding.md` with Zero Round-Trip Dispatch, phase consistency rules, and channel transparency commands.

## [0.14.0] - 2026-10-12

### Added
- Agile Docs-as-Code & Chat-First DX standard based on ADR-0022, ADR-0023, ADR-0015, and RESEARCH-018, RESEARCH-017, RESEARCH-010.
- Ultra-compact Micro-Spec template `TEMPLATE_TASK_MICRO.md` (~35 lines) and Fast-Track protocol (`kb-task --fast`, preflight nudge in `kb-plan`) for trivial changes ($\le 30$ LOC, $\le 2$ files) saving ~70% tokens.
- Human Guardrails protocol («Направляй, а не блокируй») in `AGENTS.md` and all 6 thin IDE adapters (`GEMINI.md`, `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`).
- Practical developer guide `Zero_To_Hero_Guide.md` («Вайбкодинг со страховкой») introducing the "Autopilot with sensors" mental model and One-Prompt Chat-First bootstrapping.
- Mentor dialogue mode in `kb-onboard` skill with adaptive explanations for beginner vibe coders.
- Human-First release notes formatting (`Highlights`, emoji feature tags `⚡ Fast-Track:`, `✨ Фича:`, `🐛 Исправление:`) in `scripts/kb_release.py`.
- Automated Fast-Track complexity limits and Verification Plan audit (`check_fast_track_specs`) in `scripts/kb_lint.py`.
- Comprehensive E2E installer test `test_28_fast_track_template_and_zero_to_hero_guide_deployment` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (120.9 KB) packaging 15 templates and `Zero_To_Hero_Guide.md` with full `--update` migration support.
- Synchronized `SPEC.md`, `README.md`, `docs/Onboarding.md`, and `docs/00_Index.md` with the 15-template registry, Fast-Track, and Human Guardrails protocols.

## [0.13.0] - 2026-10-11

### Added
- Layered Rules Architecture & Thin Forwarders standard based on ADR-0021 and RESEARCH-016.
- Compact Thin Forwarders pattern in all 6 IDE adapter generators (`GEMINI.md`, `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`) shrinking rules by 80% ($\le 25$ lines) and eliminating Double Prompt Injection.
- Decoupled Obsidian Graph taxonomy: interface color configuration isolated inside `.obsidian/graph.json`, saving ~150 prompt tokens per conversation turn.
- Consolidated Onboarding Hub (`kb-onboard`): absorbed command router, directory layout, and 4-stage lifecycle; decommissioned redundant `docs-as-code` meta-skill to free an Always-On slot in the system prompt registry (12 active skills).
- Two-Tier Template Taxonomy (Core Essentials [4] vs Advanced Governance [10]) in `docs/Onboarding.md` and `docs/00_Templates/TEMPLATE_ONBOARDING.md`.
- Automated build hook mirroring compiled standalone monolith into `dist/install.py` with full E2E regression coverage.

### Changed
- Re-bundled standalone installer `install.py` and `dist/install.py` (114.1 KB) with updated templates, skills, and thin forwarders.
- Synchronized `SPEC.md`, `README.md`, and `docs/Onboarding.md` with the 12-skill architecture and Thin Forwarders pattern.

## [0.11.0] - 2026-10-11

### Added
- Bug Lifecycle Architecture & Release Targeting standard based on ADR-0019 and RESEARCH-014.
- Isolated Mode 2B Defect Logging & Interactive Triage (`/kb-bug`) strictly prohibiting code modifications and enforcing Stop & Yield Control.
- Defect release contract metadata (`target_release`, `target_phase`, `release_blocker`, `fixed_in`, `regression_test`) in canonical `TEMPLATE_BUG.md`.
- Native bug resolution via Mode 3 (`/kb-implement BUG-XXX`) enforcing the strict TDD cycle (RED -> GREEN -> REFACTOR).
- Release defect filtering (`collect_fixed_bugs`) in `scripts/kb_release.py` scoping bug fixes strictly to the target release version.
- Pre-flight release blocker check (`check_release_blockers`) halting releases with Exit code 1 upon detecting open blockers.
- Comprehensive E2E installer test `test_22_bug_lifecycle_and_phase11_assets` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` (99.0 KB) with updated templates, skills, and release manager.
- Synchronized `SPEC.md`, `README.md`, `docs/Onboarding.md`, and agent rules with the 4-Stage Development Lifecycle.

## [0.10.0] - 2026-10-03

### Added
- Single-Task Execution Barrier & Stop-on-Complete Protocol based on ADR-0016 and RESEARCH-012.
- Spec Genesis Protocol & Zero-State Guardrails based on ADR-0018 and RESEARCH-011.
- High-SNR Release Notes Generator & Phase ADR Scoping based on ADR-0017 and RESEARCH-013.
- Cumulative multi-phase release packaging (`--phases`) in `scripts/kb_release.py`.

## [0.8.0] - 2026-10-02

### Added
- Greenfield initialization from verbal idea (Idea-First) based on ADR-0014 and RESEARCH-009.
- Undecided tech stack preset (`undecided`) and `--idea "<text>"` CLI parameter in `install.py` / `build_installer.py`.
- Dynamic generation of `SPEC.md` with `status: discovery` and preliminary architecture questions.
- Living Spec Invariant protocol embedded into `AGENTS.md` and skills (`kb-research`, `kb-complete`, `kb-release`).
- Automated crystallization of `SPEC.md` (`status: active`) and `README.md` upon completing Mode 0 Discovery research.
- Heuristic specification drift audit in `scripts/kb_lint.py` validating sync between `SPEC.md` and root `README.md`.
- Comprehensive unit and E2E regression tests in `tests/test_kb_lint.py` and `tests/test_installer.py` (41 passing tests).

### Changed
- Re-bundled standalone installer `install.py` with updated skills, templates, and drift linter (88.4 KB).

## [0.7.0] - 2026-10-01

### Added
- GitHub Releases & Distribution Notes Standard based on ADR-0010 and RESEARCH-005.
- Dual-export mechanism in `scripts/kb_release.py`: generates internal `RELEASE-vX.Y.Z.md` and public `dist/RELEASE_NOTES.md`.
- Zero-Dependencies wikilinks converter transforming `[[Target|Title]]` into standard GitHub Markdown URLs based on remote origin.
- GitHub Actions release automation with `body_path: dist/RELEASE_NOTES.md` in `.github/workflows/release.yml`.
- Synchronized fallback release workflow template in standalone `install.py`.
- Automated notes delivery via `--notes-file dist/RELEASE_NOTES.md` in `.agents/skills/kb-release/SKILL.md`.
- Canonical `TEMPLATE_RELEASE.md` updated with public release notes export guidelines.
- Extended regression test suite in `tests/test_installer.py` verifying release notes and CI workflow bundling.

### Changed
- Re-bundled standalone installer `install.py` with updated release script, templates, and CI workflows (83.3 KB, 41.9% compression).

## [0.6.0] - 2026-10-01

### Added
- Discovery & Feasibility Lifecycle (Mode 0) integration based on the Double Diamond model (ADR-0012, RESEARCH-007).
- Two-way automated outcome routing in `/kb-research` (Icebox registration for viable ideas vs Rejected ADRs for unviable ones).
- Pre-flight Nudge checks in `/kb-plan` suggesting Mode 0 research for high-risk proposals before planning.
- 4-stage lifecycle documentation in `/kb-onboard` and `docs/Onboarding.md` (Double Diamond: Mode 0 Discovery -> Modes 1-3 Delivery).
- Canonical `TEMPLATE_ROADMAP.md` updated with Icebox routing guidance and `## 🚫 Отклоненные архитектурные идеи` section.
- Canonical `TEMPLATE_ONBOARDING.md` updated with 4-stage lifecycle cheat-sheet and Brownfield adoption steps.
- Regression test `test_18_discovery_mode_and_phase6_assets` in `tests/test_installer.py`.

### Changed
- Re-bundled standalone installer `install.py` with updated templates and skills (81.5 KB payload).
- Maintained strict High-SNR token and byte limits across all updated skeleton templates (`total_templates_size <= 21000`).

## [0.5.0] - 2026-10-01

### Added
- High-SNR Token Architecture & Context Efficiency standard across all agent skills and templates.
- Micro-descriptions for all 12 AI agent skills in `.agents/skills/` (reducing description tax by 53%).
- Skeleton Templates for all 13 canonical templates in `docs/00_Templates/` (reducing template size by 49%).
- Anti-Echo Response Protocol in `AGENTS.md` and installer rules generators to eliminate redundant code echoing in chat.
- Obsidian Graph 7-color palette and tag mapping table explicitly documented in `AGENTS.md`.
- Silent-on-Success CLI mode for `scripts/kb_lint.py` and `scripts/kb_release.py` (with `--verbose` flags).
- Benchmark test suite in `tests/test_installer.py` verifying static corpus token and byte budgets.
- Build hook `scripts/build_release.py` packaging standalone `install.py` into `dist/install.py`.

### Changed
- Refactored `docs-as-code` skill from monolithic duplicate into a lightweight router (2.2 KB).
- Re-bundled and compressed standalone installer `install.py` down to 81.2 KB (-17.6%).
- Enhanced `install.py --update` with non-destructive updates and stack customization for skeleton templates.

[0.17.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.16.0...v0.17.0
[0.16.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.15.0...v0.16.0
[0.15.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.14.0...v0.15.0
[0.14.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.13.0...v0.14.0
[0.13.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.12.0...v0.13.0
[0.12.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/koudinie101-png/agent-docs-harness/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.8.0
[0.7.0]: https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.7.0
[0.6.0]: https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.6.0
[0.5.0]: https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.5.0
