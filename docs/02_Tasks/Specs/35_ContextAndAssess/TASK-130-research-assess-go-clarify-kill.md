---
id: TASK-130
title: "Assess go/clarify/kill в TEMPLATE_RESEARCH.md и /kb-research"
status: done
type: task
phase: 35
track: standard
component:
  - templates
  - skills
parent_plan: "[[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]]"
depends_on: []
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase35
  - wave-3
  - kb-research
  - templates
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile tests/test_template_parity.py -> Exit 0"
    - "python -m unittest tests/test_template_parity.py -v -> 3/3 OK"
    - "git diff --name-status matches TASK-130 scope: TEMPLATE_RESEARCH.md (both copies), kb-research/SKILL.md, test_template_parity.py"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-130 — `Assess: go / clarify / kill` в `TEMPLATE_RESEARCH.md` и `/kb-research`

> **ID:** TASK-130 | **Статус:** Выполнено | **Трек:** `standard`  
> **План:** [[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]], [[../../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038 (§2.4)]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Убрать серую зону в воронке Режима 0 (`/kb-research`): добавить в обе копии `TEMPLATE_RESEARCH.md` типизированное поле `verdict: go # go | clarify | kill` и компактный ориентир критериев пересмотра, а в `.agents/skills/kb-research/SKILL.md` оформить 3-путевую маршрутизацию (`go` → Icebox, `clarify` → оставить `in-progress` с вопросами/spike без засорения Icebox, `kill` → отказной ADR). Исторические `RESEARCH-001…RESEARCH-032` не изменяются.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `docs/00_Templates/TEMPLATE_RESEARCH.md`:
  - YAML frontmatter — добавить `verdict: go # go | clarify | kill`.
  - `## 6. Выводы и правила` — добавить компактную директиву по выбору `go` / `clarify` / `kill` и критерию пересмотра.
* `[MODIFIED]` `templates/TEMPLATE_RESEARCH.md`:
  - Синхронная байт-в-байт копия для сохранения паритета (`tests/test_template_parity.py`).
* `[MODIFIED]` `.agents/skills/kb-research/SKILL.md`:
  - `## Procedure` (шаг 4 `Automated Outcome Routing`) — добавить ветку `verdict: clarify` и явно связать `go` / `clarify` / `kill` с маршрутизацией в `Roadmap.md` / `ADR-XXXX`.
* `[MODIFIED]` `tests/test_template_parity.py`:
  - `TemplateParityTest.test_research_assess_contract` — новый тест: обе копии `TEMPLATE_RESEARCH.md` содержат `verdict:` с `go | clarify | kill`, а `.agents/skills/kb-research/SKILL.md` описывает все 3 исхода маршрутизации.

## 3. Детали реализации

### 3.1. Изменения в `TEMPLATE_RESEARCH.md` (обе копии, минимальный объём)
В YAML frontmatter после `status:`:
```yaml
verdict: go # go | clarify | kill
```
В `## 6. Выводы и правила`:
```markdown
<!-- Assess: go (Icebox/ADR) | clarify (in-progress + spike/вопросы) | kill (rejected ADR); критерий пересмотра -->
```

### 3.2. Изменения в `.agents/skills/kb-research/SKILL.md`
В шаге 4 (`Automated Outcome Routing`):
- **`verdict: go` (Validated & Approved):** как раньше — при архитектурном влиянии оформить `ADR-XXXX` (`accepted`) и зарегистрировать инициативу в Icebox `Roadmap.md`.
- **`verdict: clarify` (Needs Evidence / Spike):** не добавлять в Icebox; оставить `status: in-progress`, явно зафиксировать открытые вопросы (`[NEEDS CLARIFICATION: ...]`), нужный spike/замер и критерий пересмотра.
- **`verdict: kill` (Unviable / Overengineered):** оформить `ADR-XXXX` (`status: rejected`) и внести в `## 🚫 Отклоненные архитектурные идеи` в `Roadmap.md`.

### 3.3. Обратная совместимость и бюджеты
- `scripts/kb_lint.py` не изменяется: исторические `RESEARCH-001…RESEARCH-032` без `verdict` остаются валидными.
- Объём правок минимален (~150–250 байт), чтобы не превысить лимиты `test_16` (`templates/` и `skills/`).

## 4. План верификации (Verification Plan)
- [x] Синтаксис: `python -m py_compile tests/test_template_parity.py` (Exit code 0)
- [x] Паритет и контракт: `python -m unittest tests/test_template_parity.py -v` (3/3 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Все 16 шаблонов в `templates/` и `docs/00_Templates/` байт-в-байт идентичны (включая обновлённый `TEMPLATE_RESEARCH.md`) | `TemplateParityTest.test_markdown_contents_match` | [x] |
| Обе копии `TEMPLATE_RESEARCH.md` содержат `verdict:` (`go \| clarify \| kill`), а `kb-research/SKILL.md` маршрутизирует все 3 исхода | `TemplateParityTest.test_research_assess_contract` | [x] |
| База знаний (включая старые `RESEARCH-*` без `verdict`) проходит `kb_lint` без ошибок | `python scripts/kb_lint.py --path docs` | [x] |

## 5. Критерии готовности (DoD)
- [x] Правки внесены строго по ТЗ, старые `RESEARCH-*` не затронуты.
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
