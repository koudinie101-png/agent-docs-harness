---
id: TASK-131
title: "Интеграция в /kb-implement и Onboarding.md, Living Spec, бандл install.py и E2E-тест test_43"
status: planned
type: task
phase: 35
track: standard
component:
  - skills
  - installer
  - living-spec
  - tests
parent_plan: "[[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]]"
depends_on:
  - TASK-129
  - TASK-130
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase35
  - wave-3
  - installer
  - living-spec
  - skills
  - e2e
review:
  status: pending
  reviewer: self
  verdict: PENDING
  evidence: []
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-131 — Интеграция, Living Spec, пересборка `install.py` и E2E-тест `test_43`

> **ID:** TASK-131 | **Статус:** К реализации | **Трек:** `standard` | **Зависит от:** [[TASK-129-opt-in-resumable-state|TASK-129]], [[TASK-130-research-assess-go-clarify-kill|TASK-130]]  
> **План:** [[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]], [[../../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Завершить Фазу 35 и доставить функциональность `TASK-128`…`TASK-130` конечным пользователям автономного инсталлятора:
1. Коротко интегрировать `kb_state.py context TASK-XXX` в `.agents/skills/kb-implement/SKILL.md` (Preflight) и описать `context`, opt-in `Resumable State` и `verdict: go | clarify | kill` в `docs/Onboarding.md`.
2. Синхронизировать Living Spec (`SPEC.md` и `README.md`) с фактическим контрактом Фазы 35.
3. Пересобрать `install.py` и `dist/install.py` через `scripts/build_installer.py`; при фактическом превышении текущего потолка `210 000` байт в `test_16` — минимально и обоснованно поднять лимит по замеру (решение Q2 из `PLAN-032`).
4. Добавить сквозной E2E-тест доставки `test_43_phase35_context_resumable_and_assess_delivery` в `tests/test_installer.py` (свежая установка, живой запуск `kb_state.py context` и `next` с `next_action`, проверка `TEMPLATE_RESEARCH.md` / `kb-research`, восстановление через `--update`).

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `.agents/skills/kb-implement/SKILL.md`:
  - `## Procedure` (шаг 1 `Sync & Context`) — добавить компактную подсказку вызова `python scripts/kb_state.py context TASK-XXX` для подбора релевантных ADR/долгов/паттернов (в пределах бюджета скиллов `<= 33 000` байт).
* `[MODIFIED]` `docs/Onboarding.md`:
  - Раздел 18 (`Детерминированная навигация и граф задач`) — добавить описание `kb_state.py context TASK-XXX [--max-items N] [--json]` и opt-in `Resumable State` (`next_action` / `## Current State` без нового обязательного гейта).
  - Упоминание `verdict: go | clarify | kill` рядом с `/kb-research`.
* `[MODIFIED]` `SPEC.md`:
  - Раздел `scripts/kb_state.py` — отразить `context` (4 сигнала, `reasons`, `--max-items`, `--json`) и opt-in `next_action`.
  - Раздел Режима 0 (`/kb-research`) — отразить 3-путевую воронку `go / clarify / kill`.
  - История фаз — добавить строку о Фазе 35 (`PLAN-032`).
* `[MODIFIED]` `README.md`:
  - Блок `Deterministic Navigation Engine (scripts/kb_state.py)` — добавить пример `python3 scripts/kb_state.py context TASK-001`.
* `[MODIFIED]` `install.py` и `dist/install.py`:
  - Пересобранные монолитные артефакты (`python scripts/build_installer.py`).
* `[MODIFIED]` `tests/test_installer.py`:
  - `TestAgentDocsHarness.test_43_phase35_context_resumable_and_assess_delivery` — новый E2E-тест доставки Фазы 35 (свежая установка, живые вызовы `context` и `next`, проверка `verdict:` и `--update`).
  - `TestAgentDocsHarness.test_16_high_snr_static_corpus_benchmarks` — скорректировать порог `install.py` (сейчас `<= 210 000`) **только** при фактическом превышении сборки (минимально с небольшим запасом, например округление вверх к ближайшим `5 000` байт).

## 3. Детали реализации

### 3.1. Сценарий E2E-теста `test_43_phase35_context_resumable_and_assess_delivery`
1. Свежая установка через `install.py` во временный каталог (`--stack python --agent all --doc-lang ru --git none`).
2. Проверить наличие `verdict: go # go | clarify | kill` в развёрнутом `docs/00_Templates/TEMPLATE_RESEARCH.md`, `verdict: clarify` в `.agents/skills/kb-research/SKILL.md` и `kb_state.py context` в `.agents/skills/kb-implement/SKILL.md`.
3. Создать минимальные:
   - `PLAN-001.md`;
   - `ADR-0001-core.md`;
   - `TASK-001-wip.md` (`status: in-progress`, `next_action: "Проверить ответ API"`, ссылка на `ADR-0001`, путь `scripts/core.py`);
   - `TechDebt.md` с валидным frontmatter и записью `DEBT-001`, упоминающей `scripts/core.py`.
4. Запустить установленный `scripts/kb_state.py next --json` → проверить `target.next_action == "Проверить ответ API"`.
5. Запустить установленный `scripts/kb_state.py context TASK-001 --json` → проверить наличие `ADR-0001` и `DEBT-001` с полем `reasons`.
6. Подменить `scripts/kb_state.py`, `docs/00_Templates/TEMPLATE_RESEARCH.md` и `.agents/skills/kb-research/SKILL.md` устаревшими заглушками, выполнить `install.py --update --target-dir <target>` и подтвердить восстановление (`build_context_manifest`, `verdict: go`, `verdict: clarify`).
7. Прогнать установленный `scripts/kb_lint.py --path docs` (Exit code 0).

## 4. План верификации (Verification Plan)
- [ ] Сборка бандла: `python scripts/build_installer.py` (Exit code 0, фиксация фактического размера)
- [ ] Компиляция: `python -m py_compile install.py scripts/kb_state.py tests/test_installer.py`
- [ ] Целевые E2E: `python -m unittest tests.test_installer.TestAgentDocsHarness.test_16_high_snr_static_corpus_benchmarks tests.test_installer.TestAgentDocsHarness.test_43_phase35_context_resumable_and_assess_delivery tests.test_template_parity -v`
- [ ] Полная регрессия: `python scripts/run_tests_sandbox.py` (зафиксировать результат; известный предсуществующий Windows-бенчмарк `test_benchmark_under_100ms` отмечать честно при срабатывании)
- [ ] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Свежая установка разворачивает `kb_state.py` (`context` + `next_action`), обновлённые `TEMPLATE_RESEARCH.md`, `kb-research` и `kb-implement` | `test_43_phase35_context_resumable_and_assess_delivery` | [ ] |
| Живые вызовы установленных `kb_state.py next --json` и `context TASK-001 --json` возвращают `next_action`, `ADR-0001`, `DEBT-001` и `reasons` | `test_43_phase35_context_resumable_and_assess_delivery` | [ ] |
| `install.py --update` восстанавливает обновлённые артефакты Фазы 35 | `test_43_phase35_context_resumable_and_assess_delivery` | [ ] |
| Бюджеты размера бандла `install.py`, скиллов и шаблонов соблюдены (или минимально обоснованно обновлены) | `test_16_high_snr_static_corpus_benchmarks` | [ ] |
| Паритет 16 шаблонов и assess-контракт соблюдены | `tests/test_template_parity.py` | [ ] |
| Целостность БЗ подтверждена линтером | `python scripts/kb_lint.py --path docs` | [ ] |

## 5. Критерии готовности (DoD)
- [ ] `kb-implement`, `Onboarding.md`, `SPEC.md`, `README.md`, `install.py` и `dist/install.py` синхронизированы.
- [ ] Все пункты Плана верификации и матрицы трассировки пройдены.
- [ ] Блок `review:` заполнен по итогам проверки; статус обновлён в ТЗ (`done`), `PLAN-032` (`completed`), Канбане (`Done`) и Дорожной карте (Фаза 35 отмечена завершённой).
- [ ] Запись добавлена в `Devlog.md`.
