---
id: RESEARCH-032
title: "Инженерная архитектура Волны 3: Context & Ops (контекстный манифест, doctor/upgrade diff, resumable state и assess go/clarify/kill)"
status: completed
verdict: go
created: 2026-12-29
updated: 2026-12-29
tags:
  - research
  - wave-3
  - context-and-ops
  - context-manifest
  - doctor
  - upgrade-diff
  - resumable-state
  - kb-research
related_tasks: []
related_adrs:
  - "[[../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001: Zero Dependencies]]"
  - "[[../03_Decisions_ADR/ADR-0009-high-snr-token-architecture-and-context-efficiency|ADR-0009: High-SNR Token Architecture]]"
  - "[[../03_Decisions_ADR/ADR-0025-self-improving-defect-loop-and-quality-gates|ADR-0025: Quality Gates Tier 1-3]]"
  - "[[../03_Decisions_ADR/ADR-0035-wave-1-deterministic-navigation-and-task-graph-standard|ADR-0035: Стандарт навигации Волны 1]]"
  - "[[../03_Decisions_ADR/ADR-0036-kb-lint-safe-autofix-standard|ADR-0036: Стандарт автофикса kb_lint]]"
  - "[[../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037: Стандарт Волны 2]]"
  - "[[../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038: Стандарт Волны 3: Context & Ops]]"
---

# 🔬 Исследование: Инженерная архитектура Волны 3 (Context & Ops)

> **Теги:** #research #wave-3 #context-and-ops #context-manifest #doctor #upgrade-diff #resumable-state #kb-research  
> **Канбан:** [[../02_Tasks/Kanban|Канбан-доска]] | **Дорожная карта:** [[../02_Tasks/Roadmap|Дорожная карта (Волна 3)]]  
> **Предшествующие исследования:** [[RESEARCH-027-competitor-best-practices-and-adoption-backlog|RESEARCH-027]], [[RESEARCH-029-wave-1-docs-integrity-and-deterministic-navigation|RESEARCH-029]], [[RESEARCH-031-wave-2-quality-and-evidence-architecture|RESEARCH-031]]

---

## 1. Проблема и гипотезы

После завершения Волны 1 (`v0.29.0`) и Волны 2 (`v0.30.0`–`v0.32.0`) харнесс закрыл целостность базы знаний и контроль качества спецификаций/ревью/релизов. В Icebox остались четыре инициативы **Волны 3 (Context & Ops, P2)**:
1. **Контекстный манифест (`kb_state.py context TASK-XXX`)** — снижение амнезии агента без embeddings и внешних библиотек.
2. **`install.py --doctor` и `--update --dry-run`** — прозрачная локальная диагностика дрейфа и предпросмотр обновлений с `diff` и inventory артефактов.
3. **Resumable State (`## Current State` / `next_action`)** — безопасное продолжение длинных многосессионных задач после сбоя или паузы.
4. **Assess `go / clarify / kill` в `/kb-research`** — явное типизированное решение исследования с промежуточным состоянием `clarify`.

### Prior-Art Gate (Фактический аудит кодовой базы)
* **`scripts/kb_state.py` (611 строк):** уже парсит YAML frontmatter (`id`, `title`, `status`, `type`, `phase`, `depends_on`), имеет `next`/`status`, `--format {text,json}` и `--json`. Новый субкоманд `context` переиспользует существующий парсер и обход `docs/` без дублирования.
* **`install.py` (1803 строки):**
  - **Критический пробел:** отсутствует константа версии (`HARNESS_VERSION`) и manifest установленных файлов с контрольными суммами `sha256` — без них невозможно отличить «новая версия бандла» от «пользовательская локальная правка».
  - **`generate_diagnostic_report()` (`--report`):** уже существует, но решает **другую** задачу — формирует **анонимизированный** отчёт для внешних баг-репортов. `--doctor` не должен его подменять или дублировать.
  - **`update_harness()` (`--update`):** перезаписывает инфраструктуру сразу на диск; нет разделения на планирование (`plan_update()`) и применение, поэтому нет `--dry-run`.
* **Фактические бюджеты `test_16` (измерено на `v0.32.0`):**
  - `install.py`: **`209 184` / `210 000` байт** (осталось всего **`816` байт**!).
  - `.agents/skills/*/SKILL.md`: **`30 738` / `33 000` байт** (запас ~`2 262` байт).
  - `docs/00_Templates/*.md`: **`35 041` байт** на Windows с CRLF (в `test_16` лимит `<= 35 000` байт на развёрнутых LF-файлах — запас минимален).
* **Ограничение из [[RESEARCH-027-competitor-best-practices-and-adoption-backlog|RESEARCH-027]]:** *«ни один новый гейт не добавляется без трека, который его пропускает»*.

### Гипотезы исследования
| # | Гипотеза | Критерий фальсификации |
| :--- | :--- | :--- |
| **H1** | Детерминированное ранжирование контекста по 4 сигналам (прямые ссылки, пути файлов, символы, отфильтрованные теги) с лимитом `--max-items` даёт точный и компактный манифест без embeddings и LLM. | Если в топ-10 регулярно попадают нерелевантные заметки из-за мета-тегов (`#task/spec`, `#wave-*`) или вывод превышает High-SNR лимит — скоринг/стоп-лист пересматривается. |
| **H2** | Manifest `.agent-docs-harness.json` с `sha256` развёрнутых файлов позволяет `--doctor` надёжно различать `ok`, `outdated`, `modified-locally` и `missing`, а единый `plan_update()` даёт безопасный `--update --dry-run`. | Если при отсутствии manifest (legacy-проекты) `--doctor` падает или `--dry-run` меняет файлы на диске — гипотеза ложна. |
| **H3** | Опциональный `Resumable State` (`next_action` + необязательная секция `## Current State`) без нового обязательного гейта `KB-XXX` снижает потери контекста на длинных `deep`-задачах без роста церемонии на `micro`/`standard`. | Если `TEMPLATE_TASK.md` раздуется выше лимита `test_16` или потребует обязательного заполнения для коротких задач — решение отклоняется. |
| **H4** | Поле `verdict: go \| clarify \| kill` в `TEMPLATE_RESEARCH.md` устраняет серую зону между Icebox и отказным ADR без поломки существующих `RESEARCH-001…RESEARCH-032`. | Если `kb_lint` выдаст ошибки на исторических исследованиях без `verdict` — нарушена обратная совместимость. |

---

## 2. Анализ механизмов и стресс-тест

### 2.1. Контекстный манифест (`kb_state.py context TASK-XXX`)
* **Ранжирование (Zero-Deps, детерминированный скор):**
  1. **Прямые связи (+10):** `depends_on`, `parent_plan`, викиссылки `[[...]]` из самой задачи на `ADR`, `RESEARCH`, `DEBT`, `TASK`, `BUG`.
  2. **Общие пути файлов (+6):** извлечение путей в бэктиках из секции `## 2.` (`[ADDED]`/`[MODIFIED]`/`[REMOVED]` и legacy-алиасы) и сравнение с `TechDebt.md` (колонка `Модуль / Файл`), закрытыми `TASK-XXX` и `BUG-XXX`.
  3. **Общие символы/идентификаторы (+4):** имена функций/классов из секции `## 2.` (минимум 4 символа, без стоп-слов) в `docs/06_Memory/patterns.md`, `TechDebt.md` и прошлых задачах.
  4. **Теги / `component:` (+2):** с жёстким стоп-листом мета-тегов (`task`, `task/spec`, `plan`, `bug`, `adr`, `research`, `phase*`, `wave-*`, `living-spec`, `docs-as-code`).
* **Контракт вывода:**
  - CLI: `python scripts/kb_state.py context TASK-XXX [--max-items 10] [--format text|json|--json]`.
  - Каждый элемент: `{id, type, path, score, reasons: [...]}` — поле `reasons` явно объясняет «почему включено» (например, `direct-link`, `shared-path: scripts/kb_release.py`, `shared-symbol: collect_resolved_debt`).
  - **Стресс-тест шума:** жёсткий cap `--max-items 10` (и не более 1 строки на пункт в `text`-режиме); если `TASK-XXX` не найден — явная ошибка в `stderr` и exit code `1`.

### 2.2. `install.py --doctor` и `--update --dry-run`
* **Разделение ролей (`--report` vs `--doctor`):**
  - `--report` (существующий) — **анонимизированный** текстовый снимок окружения для публикации в GitHub Issues / поддержки.
  - `--doctor` (новый) — **локальная** проверка состояния и дрейфа установки с exit-кодом (`0` = ок, `1` = найдены ошибки/дрейф/отсутствующие компоненты; флаг `--json` для CI).
* **Версионирование и Manifest:**
  - Добавить `HARNESS_VERSION` в `install.py` (синхронизировать в `scripts/build_installer.py` / `scripts/build_release.py`).
  - Записывать `docs/.agent-docs-harness.json` (или `.agent-docs-harness.json` в корне — **рекомендуется в корне**, рядом с `AGENTS.md`, чтобы не засорять граф Obsidian) с полями `version`, `updated`, `stack`, `doc_lang`, `files: {rel_path: sha256}`.
  - При отсутствии manifest (установки до v0.33) `--doctor` помечает `manifest: missing (legacy)` и всё равно сравнивает файлы на диске с бандлом (`ok` vs `differs`).
* **Проверки `--doctor` (read-only):**
  1. Версия установленного харнесса vs версия текущего `install.py`.
  2. Состояние шаблонов, скиллов, `scripts/kb_*.py` и CI-workflow (`ok` / `outdated` / `modified-locally` / `missing`).
  3. Наличие `AGENTS.md` и ожидаемых адаптеров IDE.
  4. Наличие базовых реестров (`TechDebt.md`, `patterns.md`, `SPEC.md`).
  5. Живой прогон `scripts/kb_lint.py --path docs` (отчёт `ok` / `warnings` / `errors`).
* **`--update --dry-run` (Upgrade Diff & Inventory):**
  - Выделить `plan_update()` внутри `install.py`, возвращающий список действий `{path, action: create|update|skip|backup_update, diff}`.
  - При `--update --dry-run`: **строго read-only**, печатает сводку inventory и компактный `unified_diff` для изменяемых текстовых файлов (паттерн аналогичен `kb_lint.py --fix`).
* **Бюджет:** неизбежный рост `install.py` поверх текущего остатка `816` байт — потребуется обоснованное увеличение потолка `test_16` (например, до `220 000`–`225 000` байт по фактическому замеру в момент реализации).

### 2.3. Resumable State (`## Current State` / `next_action`)
* **Стресс-тест против оверинжиниринга:**
  - Обязательный блок `## Current State` в каждой задаче и новый блокирующий `KB-021` **вредят**: короткие задачи закрываются за один проход, а лимит `templates/` уже на грани (`35 041` байт).
* **Минимальный opt-in дизайн:**
  - Опциональное поле `next_action: "..."` в YAML frontmatter задачи (необязательно; в `TEMPLATE_TASK.md` — максимум 1 закомментированная строка или описание только в `Onboarding.md`!).
  - Опциональная секция `## Current State` (свободный короткий чеклист `step`, `done`, `blockers`, `next_action`) для `track: deep` и длинных многосессионных задач.
  - Расширение `scripts/kb_state.py`: если у текущей `in-progress` задачи указан `next_action` (во frontmatter или в `## Current State`), выводить его отдельной строкой в `next` (и полем `next_action` в JSON). Если не указан — вывод байт-в-байт прежний.
  - Без нового блокирующего правила `KB-XXX` на первом этапе.

### 2.4. Assess `go / clarify / kill` в `/kb-research`
* **Изменения минимальны и высокоценны:**
  - В `TEMPLATE_RESEARCH.md` (обе копии `docs/00_Templates/` и `templates/`, паритет контролируется `test_template_parity.py`) добавить в YAML frontmatter:
    `verdict: go # go | clarify | kill`
    и компактную строку `### Вердикт (Assess: go / clarify / kill)` с критериями пересмотра.
  - В `.agents/skills/kb-research/SKILL.md` разделить маршрутизацию на 3 пути:
    - `go` → при необходимости `ADR-XXXX` (`accepted`) + регистрация в Icebox `Roadmap.md`;
    - `clarify` → **не** переносить в Icebox, оставить `status: in-progress`, зафиксировать вопросы/необходимый spike;
    - `kill` → `ADR-XXXX` (`rejected`) + запись в `## 🚫 Отклоненные архитектурные идеи`.
  - Обратная совместимость: исторические `RESEARCH-001…RESEARCH-031` без `verdict` остаются полностью валидными.

---

## 3. Практические замеры (фактический baseline v0.32.0)

Измерено напрямую в рабочем дереве перед планированием Волны 3:
- `install.py` / `dist/install.py`: `209 184` байт (лимит `test_16`: `210 000` байт, запас **`816` байт**).
- `.agents/skills/*/SKILL.md`: `30 738` байт (лимит `test_16`: `33 000` байт, запас **`2 262` байт**).
- `docs/00_Templates/*.md`: `35 041` байт с CRLF (лимит `test_16` на LF-копиях: `35 000` байт, запас минимален).
- `scripts/kb_state.py`: `611` строк, `21 474` байт в бандле.
- `install.py`: `1 803` строки; константа версии и manifest отсутствуют.

---

## 4. Сравнительный анализ (Trade-off Matrix)

| Инициатива | Вариант A (отклонён) | Вариант B (рекомендован) | Вердикт |
| :--- | :--- | :--- | :--- |
| **Контекстный манифест** | Embeddings / векторный поиск (ломает `ADR-0001` Zero-Deps) | `kb_state.py context TASK-XXX` по 4 детерминированным сигналам + стоп-лист тегов + `--max-items` | ✅ **GO** |
| **Doctor / upgrade diff** | Объединить с `--report` (ломает анонимизацию для Issues) | Отдельный `--doctor` (`--json`, exit `0/1`) + `HARNESS_VERSION`/manifest + `--update --dry-run` через `plan_update()` | ✅ **GO** |
| **Resumable state** | Обязательная секция `## Current State` + новый гейт `KB-021` для всех задач | Опциональный `next_action` (frontmatter или `## Current State`) + вывод в `kb_state.py next` без нового гейта | ✅ **GO (opt-in)** |
| **Assess go/clarify/kill** | Оставить бинарную развилку (Icebox vs rejected) | Поле `verdict: go \| clarify \| kill` в `TEMPLATE_RESEARCH.md` (обе копии) и 3-путевая маршрутизация в `/kb-research` | ✅ **GO** |

---

## 5. Отвергнутые варианты
* **Embeddings / локальная векторная БД для контекстного манифеста:** нарушает [[../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]] и резко усложняет установку.
* **Смешивание `--doctor` и `--report`:** `--report` обязан оставаться анонимизированным и безопасным для публикации во внешних тикетах; локальная диагностика дрейфа требует точных путей и diff.
* **Обязательный `Resumable State` для `micro`/`standard` задач:** создаёт процедурный шум и нарушает принцип Right-Sizing из [[../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]].
* **Ретроспективная правка `RESEARCH-001…RESEARCH-031` ради поля `verdict`:** не приносит ценности, увеличивает риск поломок и нарушает Permalinks/минимальность диффа.

---

## 6. Выводы, решение и порядок реализации

### Решение (Assess: `go / clarify / kill`)
**Вердикт: `go`** — все 4 направления Волны 3 технически жизнеспособны на чистой стандартной библиотеке Python 3, не противоречат ранее принятым ADR и закрывают реальные пробелы эксплуатации. Стандартизированы в [[../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]].

### Рекомендуемая декомпозиция на фазы (для последующего `/kb-plan`)
1. **Фаза 35 — Умный контекст и быстрая воронка исследований** (`scripts/kb_state.py` + `TEMPLATE_RESEARCH.md` + `/kb-research`):
   - `kb_state.py context TASK-XXX` (4 сигнала, стоп-лист тегов, `reasons`, `--max-items`, `--json`);
   - opt-in `next_action` / `## Current State` в `kb_state.py next`;
   - `verdict: go | clarify | kill` в обеих копиях `TEMPLATE_RESEARCH.md` и `/kb-research`.
2. **Фаза 36 — Операционка инсталлятора (`--doctor` и `--update --dry-run`)** (`install.py`, `build_installer.py`, `test_16`):
   - `HARNESS_VERSION` + `.agent-docs-harness.json` manifest (с graceful fallback для legacy-проектов);
   - `install.py --doctor [--json]` (отдельно от `--report`);
   - `plan_update()` и `install.py --update --dry-run` (inventory + `unified_diff`);
   - обоснованная корректировка бюджета `install.py` в `test_16` по факту сборки.
