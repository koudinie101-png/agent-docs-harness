---
id: PLAN-032
title: "Контекстный манифест, opt-in resumable state и assess go/clarify/kill (Фаза 35)"
status: completed
type: plan
phase: 35
track: standard
research_basis: "[[../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]]"
created: 2026-12-29
updated: 2026-12-29
tags:
  - plan
  - feature
  - phase35
  - wave-3
  - context-manifest
  - resumable-state
  - kb-research
parent_spec: "[[../../SPEC|SPEC.md]]"
kanban: "[[../Kanban|Канбан-доска]]"
---

# 📋 План: PLAN-032 — Контекстный манифест, opt-in resumable state и assess `go/clarify/kill`

> **ID:** PLAN-032 | **Статус:** Завершено | **Фаза:** 35 | **Трек:** `standard`  
> **Спецификация:** [[../../SPEC|SPEC.md]] | **Канбан:** [[../Kanban|Канбан-доска]] | **Дорожная карта:** [[../Roadmap|Дорожная карта]]  
> **Нормативная база:** [[../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]], [[../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]], [[../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]], [[../../03_Decisions_ADR/ADR-0009-high-snr-token-architecture-and-context-efficiency|ADR-0009]]

---

## 1. Контекст и цели (Problem & Goals)

По итогам исследования [[../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]] Волна 3 разбита на две связные фазы. **Фаза 35** закрывает три из четырёх инициатив Волны 3 (P2), не требующих перестройки `install.py`:
1. **Контекстный манифест (`kb_state.py context TASK-XXX`):** детерминированный, объяснимый (`reasons`) подбор релевантных прошлых задач, багов, ADR, исследований, паттернов памяти и техдолга без embeddings и внешних библиотек.
2. **Opt-in Resumable State (`next_action` / `## Current State`):** сохранение следующего шага для длинных многосессионных задач и вывод в `kb_state.py next` без нового обязательного гейта `KB-XXX`.
3. **Assess `go / clarify / kill` в `/kb-research`:** типизированный вердикт исследования в обеих копиях `TEMPLATE_RESEARCH.md` и 3-путевая маршрутизация в `.agents/skills/kb-research/SKILL.md`.

Четвёртая инициатива (`install.py --doctor`, `HARNESS_VERSION`/manifest, `--update --dry-run`) выделена в следующую Фазу 36.

## 2. Обсуждение и решения (Q&A)

* **Q1:** Добавлять ли поля `next_action` / `## Current State` в `TEMPLATE_TASK.md`?
  * **Решение:** Нет — у `docs/00_Templates/` практически нет запаса по бюджету `test_16` (`35 041` LF-байт). Опциональный контракт описывается в `docs/Onboarding.md` и `SPEC.md`, а `kb_state.py` читает его, если он присутствует в задаче.
* **Q2:** Как поступить с лимитом размера `install.py` (`209 184 / 210 000` байт, запас `816` байт)?
  * **Решение:** Поднимать потолок в `test_16` минимально по фактическому замеру в `TASK-131` (с небольшим запасом), не закладывая избыточный буфер заранее.
* **Q3:** Нужен ли новый блокирующий гейт `KB-XXX` для `Resumable State` или `verdict`?
  * **Решение:** Нет — сохраняем 100% обратную совместимость с историческими задачами и `RESEARCH-001…RESEARCH-031` и соблюдаем Right-Sizing (`ADR-0037`).

### Research Basis & Unvalidated Assumptions
* **Известно (проверено):**
  - `RESEARCH-032` и `ADR-0038` утверждены (`verdict: go`, `status: completed`).
  - Текущие бюджеты измерены напрямую: `install.py` — `209 184 / 210 000 B`, `.agents/skills/*/SKILL.md` — `30 706 / 33 000 B`, `docs/00_Templates/*.md` — `35 041 B` (LF).
* **Не проверено (гипотезы):**
  - Точность детерминированного скоринга `context` (гипотеза H1 из `RESEARCH-032`) на реальных задачах текущего репозитория.
  - Фактический прирост сжатого бандла `install.py` после расширения `kb_state.py` и `TEMPLATE_RESEARCH.md`.
* **Как закрываем:**
  - Покрываем скоринг, стоп-лист тегов и `--max-items` unit-тестами в `TASK-128` + проверяем живым вызовом `kb_state.py context` на задаче репозитория.
  - Измеряем фактический размер бандла при пересборке в `TASK-131` и обновляем бюджет `test_16` только при реальном превышении.

## 3. Архитектурное влияние и риски

* **Затрагиваемые компоненты:**
  - `scripts/kb_state.py` — новая подкоманда `context` (4 сигнала + стоп-лист тегов + `reasons` + `--max-items` + `--format text|json`) и чтение opt-in `next_action` в `next`.
  - `docs/00_Templates/TEMPLATE_RESEARCH.md` и `templates/TEMPLATE_RESEARCH.md` — синхронное добавление `verdict: go # go | clarify | kill` и компактной секции критериев пересмотра.
  - `.agents/skills/kb-research/SKILL.md` — 3-путевая маршрутизация (`go` / `clarify` / `kill`).
  - `.agents/skills/kb-implement/SKILL.md` и `docs/Onboarding.md` — краткая интеграция `kb_state.py context` и описание opt-in `Resumable State`.
  - `SPEC.md`, `README.md`, `install.py`, `dist/install.py` — синхронизация Living Spec и пересборка бандла.
  - `tests/test_kb_state.py`, `tests/test_template_parity.py`, `tests/test_installer.py` — unit- и E2E-покрытие.
* **Риски:**
  - *Шум в контекстном манифесте:* компенсируется жёстким стоп-листом мета-тегов и лимитом `--max-items 10`.
  - *Превышение лимита `test_16` для `install.py` / `templates/`:* правки в `TEMPLATE_RESEARCH.md` и скиллах держим минимальными; фактический размер `install.py` фиксируется в `TASK-131`.

### Prior-Art Gate (Существующие решения и платформенные аналоги):
* **Внутренний аудит:** переиспользуем `parse_frontmatter()`, `_find_docs_root()`, `resolve_next_action()`, `--format {text,json}` в `scripts/kb_state.py` и существующую проверку паритета `tests/test_template_parity.py`.
* **Внешний аудит:** чистый Python 3 stdlib (`re`, `json`, `pathlib`, `argparse`) без embeddings и сторонних библиотек (`ADR-0001`).

### The 4-State UI Matrix
Неприменимо — задача затрагивает CLI-утилиту и шаблоны Markdown без GUI/TUI.

## 4. Декомпозиция задач (Task Breakdown)
- [x] [[../Specs/35_ContextAndAssess/TASK-128-kb-state-context-manifest|TASK-128]]: Контекстный манифест `kb_state.py context TASK-XXX` (4 сигнала скоринга, стоп-лист тегов, `reasons`, `--max-items`, `--format text|json`) и unit-тесты в `tests/test_kb_state.py`.
- [x] [[../Specs/35_ContextAndAssess/TASK-129-opt-in-resumable-state|TASK-129]]: Opt-in Resumable State в `scripts/kb_state.py` (чтение `next_action` из frontmatter или `## Current State` для `in-progress` задач, вывод в `next` text/JSON) и unit-тесты в `tests/test_kb_state.py`.
- [x] [[../Specs/35_ContextAndAssess/TASK-130-research-assess-go-clarify-kill|TASK-130]]: `Assess: go / clarify / kill` в обеих копиях `TEMPLATE_RESEARCH.md` и 3-путевая маршрутизация в `.agents/skills/kb-research/SKILL.md` (с проверкой паритета).
- [x] [[../Specs/35_ContextAndAssess/TASK-131-integration-living-spec-bundle-and-e2e|TASK-131]]: Интеграция в `/kb-implement` и `docs/Onboarding.md`, синхронизация `SPEC.md`/`README.md`, пересборка `install.py`/`dist/install.py` (контроль/корректировка `test_16`) и E2E-тест доставки `test_43` в `tests/test_installer.py`.

## 5. Критерии приемки плана (DoD Режима 1)
- [x] Концепция согласована с пользователем (READ-ONLY, без кода).
- [x] Дорожная карта `Roadmap.md` обновлена.
- [x] Карточки добавлены в `Kanban.md` в `📥 Бэклог`.
- [x] Целостность подтверждена через `scripts/kb_lint.py`.
