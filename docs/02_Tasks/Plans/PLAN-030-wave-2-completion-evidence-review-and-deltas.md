---
id: PLAN-030
title: "Завершение Волны 2: трассировка сценариев, двухстадийное ревью и Delta-спеки (Фаза 33, P1)"
status: completed
type: plan
phase: 33
track: deep
research_basis: "[[../../04_Research/RESEARCH-031-wave-2-quality-and-evidence-architecture|RESEARCH-031]]"
created: 2026-12-15
updated: 2026-12-19
tags:
  - plan
  - phase33
  - wave-2
  - test-traceability
  - review-gate
  - delta-specs
  - quality-gates
parent_spec: "[[../../SPEC|SPEC.md]]"
kanban: "[[../Kanban|Канбан-доска]]"
---

# 📋 План: PLAN-030 — Завершение Волны 2: трассировка сценариев, двухстадийное ревью и Delta-спеки (Фаза 33, P1)

> **ID:** PLAN-030 | **Статус:** Завершено (Completed) | **Фаза:** 33  
> **Спецификация:** [[../../SPEC|SPEC.md]] | **Канбан:** [[../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037: Стандарт Quality & Evidence]]  
> **Исследовательская база:** [[../../04_Research/RESEARCH-031-wave-2-quality-and-evidence-architecture|RESEARCH-031: Инженерная архитектура Волны 2]]  
> **Дорожная карта:** [[../Roadmap|Дорожная карта (Волна 2: Quality & Evidence)]]

---

## 1. Контекст и цели (Problem & Goals)

В Фазе 32 ([[Plans/PLAN-029-right-sizing-and-spec-quality-gate|PLAN-029]]) был заложен фундамент Волны 2 по стандарту [[../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]: матрица Right-Sizing (`micro / standard / deep`, `KB-020`) и Spec Quality Gate (`[NEEDS CLARIFICATION]`, `KB-016`). В реестре `scripts/kb_lint.py` уже зарезервированы правила `KB-017`, `KB-018` и `KB-019`, но их проверки, шаблоны и поведение скиллов ещё не реализованы.

Цель Фазы 33 — полностью закрыть стандарт `ADR-0037` единым проходом:
1. **Трассировка «сценарий → тест» (`KB-017`):** обязательная таблица приёмочных сценариев в `TEMPLATE_TASK.md` и контроль их покрытия при закрытии задачи.
2. **Двухстадийная приёмка и контроль сходимости (`KB-018`):** блок `review:` в frontmatter задач, сверка реального `git diff` со скоупом ТЗ в `/kb-complete` и валидация ревью-контракта в `kb_lint.py` (включая запрет `reviewer: self` для `deep`).
3. **Delta-спеки для brownfield (`KB-019`):** единые канонические пометки `[ADDED] / [MODIFIED] / [REMOVED]` в контрактах задач с обратной совместимостью для `[NEW] / [MODIFY] / [DELETE]` и генерацией точечных обновлений `SPEC.md` / `README.md` в `/kb-complete`.
4. **Синхронизация скиллов, корпуса правил и доставки:** обновление `/kb-task`, `/kb-implement`, `/kb-complete`, `docs/Onboarding.md`, `rules/AGENTS_CORE.md`, пересборка `install.py` и сквозные E2E-тесты.

---

## 2. Обсуждение и решения (Q&A)

* **Q1: Как обеспечить обратную совместимость `KB-017` и `KB-018` для более чем 115 уже закрытых задач?**
  * **Решение:** Проверять наличие и заполнение таблицы сценариев (`KB-017`) и блока `review:` (`KB-018`) только для задач начиная с `phase >= 33` (либо для более ранних задач, если соответствующая секция/блок уже явно добавлены в файл). Исторические задачи `phase < 33` не должны генерировать шум.
* **Q2: Как разделить ответственность между статическим линтером и живым git-состоянием в `KB-018`?**
  * **Решение:** Статический `kb_lint.py` (`KB-018`) валидирует структуру `review:` (статус, вердикт, запрет `reviewer: self` для `track: deep`, формат `deviations`), чтобы он детерминированно работал и после коммита в CI. Живую сверку `git diff --name-status` со списком файлов ТЗ выполняет скилл `/kb-complete` (и `/kb-implement` на финише) перед коммитом, фиксируя расхождения в `deviations`.
* **Q3: Как совместить текущие метки `[NEW] / [MODIFY] / [DELETE]` и канонические дельты `[ADDED] / [MODIFIED] / [REMOVED]` (`KB-019`)?**
  * **Решение:** В `TEMPLATE_TASK.md` переходим на канонический формат `[ADDED] / [MODIFIED] / [REMOVED]` согласно `ADR-0037`, а в `kb_lint.py` (`KB-019`) поддерживаем оба набора меток как валидные алиасы для обратной совместимости со старыми спеками.

### Research Basis & Unvalidated Assumptions
* **Известно (проверено в RESEARCH-031 и коде `scripts/kb_lint.py`):**
  - Коды `KB-017`, `KB-018`, `KB-019` уже зарегистрированы в `RULE_REGISTRY` в `scripts/kb_lint.py`.
  - Архитектурный контракт и трековая матрица строгости утверждены в `ADR-0037`.
* **Не проверено (гипотезы):**
  - Влияние дополнительных проверок и обновлений шаблонов/скиллов на размер бандла `install.py` и бюджетный тест.
* **Как закрываем:**
  - Пересборка монолита через `scripts/build_installer.py`, прогон полного набора тестов и проверка свежести бандла в `TASK-123`.

---

## 3. Архитектурное влияние и риски

```mermaid
flowchart LR
    Task["TASK-XXX (phase >= 33)\nСценарии + Дельты + review:"] --> Lint["kb_lint.py\nKB-017 / KB-018 / KB-019"]
    Diff["git diff --name-status"] --> Complete["/kb-complete\nСверка скоупа + SPEC.md"]
    Task --> Complete
    Lint --> Gate{"Gate: PASS?"}
    Complete --> Gate
```

### Prior-Art Gate (Существующие решения и платформенные аналоги):
* **Внутренний аудит:** `scripts/kb_lint.py` уже содержит инфраструктуру `Finding`, `RULE_REGISTRY`, парсер YAML frontmatter и проверки `KB-016`/`KB-020`. Новые правила встраиваются в тот же конвейер без дублирования парсеров.
* **Внешний аудит:** Внешние BDD/ревью-фреймворки (Cucumber, Danger) отклонены по `ADR-0001` (Zero-Dependencies) и `ADR-0037`.

### Риски и митигация:
* *Риск:* Перегруз шаблона `TEMPLATE_TASK.md` и рост расхода токенов. *Митигация:* Компактные skeleton-блоки, исключение `KB-017`/`KB-018` для `track: micro` (`TEMPLATE_TASK_MICRO.md` остаётся минимальным).

---

## 4. Декомпозиция задач (Task Breakdown)
- [x] `TASK-120`: Матрица трассировки «сценарий → тест» (`KB-017`) — таблица сценариев в `TEMPLATE_TASK.md` (`docs/00_Templates/` + `templates/`), проверка `KB-017` в `scripts/kb_lint.py` (WARN для `standard`, ERROR для `deep` при незакрытых сценариях, скоуп `phase >= 33`) и юнит-тесты.
- [x] `TASK-121`: Двухстадийная приёмка и Convergence Gate (`KB-018`) — блок `review:` в `TEMPLATE_TASK.md`, валидация `KB-018` в `scripts/kb_lint.py` (структура `review:`, запрет `reviewer: self` для `deep`) и юнит-тесты.
- [x] `TASK-122`: Delta-спеки для brownfield (`KB-019`) — переход на `[ADDED] / [MODIFIED] / [REMOVED]` в шаблонах (с поддержкой `[NEW] / [MODIFY] / [DELETE]`), правило `KB-019` в `scripts/kb_lint.py` и юнит-тесты.
- [x] `TASK-123`: Синхронизация скиллов (`/kb-task`, `/kb-implement`, `/kb-complete`), правил `rules/AGENTS_CORE.md`, `docs/Onboarding.md`, сборка `install.py`, актуализация Living Spec и E2E-тесты доставки.

---

## 5. Критерии приемки плана (DoD Режима 1)
- [x] Концепция согласована с пользователем (READ-ONLY, без кода).
- [x] Дорожная карта `Roadmap.md` обновлена.
- [x] Карточка плана добавлена в `Kanban.md` в `📥 Бэклог`.
- [x] Целостность подтверждена через `scripts/kb_lint.py`.
