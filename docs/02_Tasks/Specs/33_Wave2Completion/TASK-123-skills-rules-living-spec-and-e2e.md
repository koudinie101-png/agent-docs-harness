---
id: TASK-123
title: "Синхронизация скиллов, правил, Living Spec и E2E-тесты доставки (Финал Фазы 33)"
status: done # planned | in-progress | done | cancelled
type: task
phase: 33
track: deep # micro | standard | deep
component:
  - skills
  - rules
  - docs
  - installer
  - tests
parent_plan: "[[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]]"
depends_on:
  - TASK-120
  - TASK-121
  - TASK-122
created: 2026-12-19
updated: 2026-12-19
tags:
  - task/spec
  - phase33
  - wave-2
  - skills
  - rules
  - living-spec
  - installer
  - e2e
review:
  status: passed
  reviewer: independent
  verdict: PASS
  evidence:
    - "Independent review subagent (fb88695d) verified Stage 1 & Stage 2: VERDICT PASS after P1 fix in test_41 CLI flags"
    - "python scripts/gen_rules.py --check: OK; test_rules_consistency + test_rules_golden + test_16 + test_37 + test_41: 20/20 OK"
    - "scripts/run_tests_sandbox.py: 270/271 passed before test_41 CLI flag fix (only failure was test_41 itself)"
    - "scripts/kb_lint.py --path docs: 0 errors, 0 broken links"
  deviations:
    - "P1 finding (wrong CLI flags in test_41_phase33_wave2_completion_delivery) fixed before close"
    - "P3 finding (TEMPLATE_ONBOARDING.md missing KB-017..KB-019 mention) logged as DEBT-008 in docs/02_Tasks/TechDebt.md"
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-123 — Синхронизация скиллов, правил, Living Spec и E2E-тесты доставки

> **ID:** TASK-123 | **Статус:** Выполнено | **Трек:** `deep`  
> **План:** [[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Зависимости:** `TASK-120` (`done`), `TASK-121` (`done`), `TASK-122` (`done`)  
> **Стандарт:** [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Завершить Фазу 33 (`PLAN-030`) и полностью синхронизировать документацию, скиллы, корпус правил и дистрибутив с новыми проверками `KB-017` (`check_scenario_traceability`), `KB-018` (`check_review_contract`) и `KB-019` (`check_delta_specs`): обучить скиллы `/kb-task`, `/kb-implement`, `/kb-complete` (включая живую сверку `git diff --name-status` и предложения по обновлению `SPEC.md`/`README.md` на основе дельт), обновить `rules/AGENTS_CORE.md` (с регенерацией `AGENTS.md` и golden-фикстур при необходимости), `docs/Onboarding.md`, `SPEC.md` и `README.md`, пересобрать `install.py` / `dist/install.py` и подтвердить доставку E2E-тестом.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `.agents/skills/kb-task/SKILL.md`:
  - `Constraints` / `Procedure > Draft Specification` — перевести упоминание контрактов на канонические `[ADDED]`/`[MODIFIED]`/`[REMOVED]` (`KB-019`, алиасы `[NEW]`/`[MODIFY]`/`[DELETE]` совместимы), добавить требование заполнения таблицы сценариев (`KB-017`) и блока `review: pending` (`KB-018`).
* `[MODIFIED]` `.agents/skills/kb-implement/SKILL.md`:
  - `Procedure > Verify` — требовать заполнение матрицы сценариев (`KB-017`) и сверку `git diff --name-status` со скоупом ТЗ перед завершением (`KB-018`, для `deep` — `reviewer: human | independent`).
* `[MODIFIED]` `.agents/skills/kb-complete/SKILL.md`:
  - `Procedure > Update Target Status` — проверять закрытие `[x]` в матрице сценариев (`KB-017`) и заполнение блока `review:` (`KB-018`) с фиксацией `deviations` по итогам сверки `git diff --name-status`.
  - `Procedure > Living Spec Sync` — формировать точечные предложения по обновлению `SPEC.md`/`README.md` на основе дельт `[ADDED]`/`[MODIFIED]`/`[REMOVED]` (`KB-019`).
* `[MODIFIED]` `rules/AGENTS_CORE.md`:
  - `client-agents` / `harness-agents` — краткие (High-SNR) пункты о `KB-017`, `KB-018`, `KB-019` без нарушения существующих нумераций и лимитов.
* `[MODIFIED]` `AGENTS.md`:
  - Регенерация через `python scripts/gen_rules.py` (`--check` Exit code 0).
* `[MODIFIED]` `tests/test_rules_consistency.py` и golden-фикстуры в `tests/fixtures/` (если задеты пины правил):
  - Синхронизация пинов/фикстур с обновлённым `rules/AGENTS_CORE.md`.
* `[MODIFIED]` `docs/Onboarding.md`:
  - Раздел Волны 2 — краткая документация `KB-017` (матрица сценариев), `KB-018` (двухстадийное ревью и `git diff`), `KB-019` (дельта-теги).
* `[MODIFIED]` `SPEC.md`:
  - Обновить список активных правил `KB-001…KB-020` (убрать пометку, что `KB-017…KB-019` зарезервированы), описать режимы 2–3 и добавить Фазу 33 в историю/разделы.
* `[MODIFIED]` `README.md`:
  - Обновить описание команд (`/kb-task`, `/kb-implement`, `/kb-complete`), секцию линта (`KB-001`…`KB-020` все активны) и описание Волны 2 (`KB-017`–`KB-019`).
* `[MODIFIED]` `tests/test_installer.py`:
  - `TestAgentDocsHarness.test_41_phase33_wave2_completion_delivery` — E2E-проверка установленной копии (`TEMPLATE_TASK.md`, `kb_lint.py` с `KB-017`/`KB-018`/`KB-019`, обновлённые скиллы `kb-task`/`kb-implement`/`kb-complete`, `AGENTS.md`).
* `[MODIFIED]` `install.py`, `dist/install.py`:
  - Пересборка монолита через `python scripts/build_installer.py` (в рамках бюджета `<= 210 000` байт).

## 3. Детали реализации

### 3.1. High-SNR правки скиллов (бюджет `<= 33 000` байт)
- Правки в `kb-task`, `kb-implement`, `kb-complete` формулировать предельно компактно, чтобы суммарный объём 12 скиллов остался строго `<= 33 000` байт (`test_16_high_snr_static_corpus_benchmarks`).
- В `kb-complete` явно закрепить шаг сверки `git diff --name-status` ↔ секция `## 2.` задачи (при расхождении — убрать лишнее или записать в `review.deviations`).

### 3.2. Корпус правил `rules/AGENTS_CORE.md` и Living Spec
- В `rules/AGENTS_CORE.md` обновить существующие/связанные инварианты максимально кратко (или добавить пункты про `KB-017`, `KB-018`, `KB-019` в единый компактный блок, соблюдая правила `test_rules_consistency.py` и `test_rules_golden.py`).
- Перегенерировать `AGENTS.md` командой `python scripts/gen_rules.py` и подтвердить `python scripts/gen_rules.py --check`.
- В `SPEC.md` и `README.md` убрать все устаревшие упоминания «`KB-017`–`KB-019` reserved / not yet active» — все правила `KB-001…KB-020` теперь активны.

### 3.3. E2E-тест доставки `test_41_phase33_wave2_completion_delivery`
- Устанавливает свежий проект через `install.py` во временный каталог (`tempfile.TemporaryDirectory`).
- Проверяет, что в развёрнутой копии:
  - `docs/00_Templates/TEMPLATE_TASK.md` содержит `Матрица трассировки`, `review:` и `[ADDED]`/`[MODIFIED]`/`[REMOVED]`;
  - `scripts/kb_lint.py` содержит `def check_scenario_traceability`, `def check_review_contract`, `def check_delta_specs`;
  - `.agents/skills/kb-task/SKILL.md`, `kb-implement/SKILL.md`, `kb-complete/SKILL.md` содержат `KB-017`, `KB-018`, `KB-019` / `git diff --name-status`;
  - `AGENTS.md` содержит ссылки на `KB-017`, `KB-018`, `KB-019`.
- *Примечание:* не повышать бюджеты в `test_16_high_snr_static_corpus_benchmarks` без явной необходимости (держать `skills <= 33000`, `templates <= 35000`, `install.py <= 210000`).

## 4. План верификации (Verification Plan)
- [x] Регенерация правил: `python scripts/gen_rules.py --check` (Exit code 0)
- [x] Пересборка бандла: `python scripts/build_installer.py` (Exit code 0, `205620` байт `<= 210000`)
- [x] Автотесты: `test_rules_consistency`, `test_rules_golden`, `test_16`, `test_37`, `test_41` (20/20 OK; полный `run_tests_sandbox.py` 270/271 до правки флагов в `test_41`)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Сгенерированный `AGENTS.md` строго совпадает с `rules/AGENTS_CORE.md` | `python scripts/gen_rules.py --check` | [x] |
| Пины инвентаря и golden-фикстуры корпуса правил зелёные | `tests/test_rules_consistency.py` и `tests/test_rules_golden.py` | [x] |
| Установленная копия доставляет `TEMPLATE_TASK.md`, `KB-017..KB-019`, обновлённые скиллы и `AGENTS.md` | `TestAgentDocsHarness.test_41_phase33_wave2_completion_delivery` | [x] |
| Скиллы, шаблоны и `install.py` укладываются в High-SNR бюджеты | `TestAgentDocsHarness.test_16_high_snr_static_corpus_benchmarks` | [x] |
| Встроенный в `install.py` линтер совпадает с `scripts/kb_lint.py` | `TestAgentDocsHarness.test_37_bug_013_bundle_ships_current_linter` | [x] |
| `SPEC.md` и `README.md` не содержат устаревших пометок «KB-017–019 reserved» | `python scripts/kb_lint.py --path docs` + review check | [x] |

## 5. Критерии готовности (DoD)
- [x] Все скиллы, правила, онбординг, `SPEC.md` и `README.md` синхронизированы.
- [x] Бандл `install.py` / `dist/install.py` пересобран и проходит все тесты.
- [x] Получено независимое (`independent`) или человеческое (`human`) ревью для `TASK-123` (`track: deep`).
- [x] Статус обновлен в ТЗ (`Выполнено`), `PLAN-030` (завершён), Канбане (`Done`), Дорожной карте (`[x]`, Фаза 33 завершена) и `Devlog.md`.
