---
id: TASK-129
title: "Opt-in Resumable State (next_action / ## Current State) в scripts/kb_state.py"
status: done
type: task
phase: 35
track: standard
component:
  - kb-state
parent_plan: "[[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]]"
depends_on:
  - TASK-128
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase35
  - wave-3
  - resumable-state
  - kb-state
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile scripts/kb_state.py tests/test_kb_state.py -> Exit 0"
    - "python -m unittest tests.test_kb_state.TestKbStateResumableState ... (19 tests) -> 19/19 OK"
    - "git diff --name-status matches TASK-129 scope: scripts/kb_state.py, tests/test_kb_state.py"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-129 — Opt-in Resumable State (`next_action` / `## Current State`)

> **ID:** TASK-129 | **Статус:** Выполнено | **Трек:** `standard` | **Зависит от:** [[TASK-128-kb-state-context-manifest|TASK-128]]  
> **План:** [[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]], [[../../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038 (§2.3)]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Добавить в `scripts/kb_state.py` необязательную (opt-in) поддержку `Resumable State` для длинных многосессионных задач: если у текущей `in-progress` задачи указан `next_action` (в YAML frontmatter либо в секции `## Current State` / `## Текущее состояние`), команда `kb_state.py next` отображает его в текстовом и JSON-выводе. Без указанного поля вывод остаётся байт-в-байт прежним; `TEMPLATE_TASK.md` и новые правила `KB-XXX` не затрагиваются (`PLAN-032`, `ADR-0038`).

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `scripts/kb_state.py`:
  - `extract_next_action(file_path: Path) -> str` — новая функция: читает файл **только** выбранной `in-progress` задачи (нулевые накладные расходы на остальных задачах); сначала проверяет YAML frontmatter `next_action:` (с игнорированием пустых/`null`/`none`), затем секцию `## Current State` / `## Текущее состояние` (маскируя кодовые блоки и HTML-комментарии) на строки `next_action: ...` или `- **next_action**: ...`.
  - `resolve_next_action(docs_root: Path) -> Dict[str, Any]` — при Priority 1 (`status == "in-progress"`) вызывает `extract_next_action(top["file_path"])` и при непустом результате добавляет `target["next_action"]`.
  - `render_text_next(action_data: Dict[str, Any]) -> str` — при `status == "in-progress"` и непустом `target.get("next_action")` добавляет строку `  • Следующий шаг: <next_action>` (если поля нет — вывод идентичен прежнему).
* `[MODIFIED]` `tests/test_kb_state.py`:
  - `TestKbStateResumableState` — новый класс тестов:
    - `test_frontmatter_next_action_exposed_in_text_and_json` — `next_action:` во frontmatter появляется в `target["next_action"]` и в текстовом выводе `next`.
    - `test_current_state_section_fallback_and_priority` — извлечение из `## Current State` (и `## Текущее состояние`) при отсутствии во frontmatter, приоритет frontmatter над телом, игнорирование примера в блоке кода.
    - `test_missing_or_null_next_action_preserves_output` — при отсутствии поля или `next_action: null` ключ `"next_action"` не добавляется и строка `Следующий шаг` не выводится.

## 3. Детали реализации

### 3.1. Правила извлечения `extract_next_action(file_path)`
1. При ошибке чтения файла вернуть `""`.
2. **Приоритет 1 (YAML frontmatter):** `^next_action:\s*(.+)$` (убрать хвостовой `# ...`, пробелы и внешние кавычки `'`/`"`). Значения `""`, `"null"`, `"none"`, `"~"` игнорировать.
3. **Приоритет 2 (секция тела):** заголовок `^##\s+(?:Current State|Текущее состояние)\b.*$` до следующего `^##\s+` или EOF. Вырезать тройные блоки кода ```` ```...``` ```` и `<!-- ... -->`. Искать `^(?:-\s*)?(?:\*\*)?next_action(?:\*\*)?:\s*(.+)$` (`re.IGNORECASE`). Вернуть очищенное значение (если не `null`/`none`/`~`).
4. Никаких новых проверок в `kb_lint.py` и никаких правок `TEMPLATE_TASK.md`.

### 3.2. Вывод `kb_state.py next`
* При наличии `next_action`:
  ```text
  ⏳ ТЕКУЩАЯ ЗАДАЧА В РАБОТЕ:
    • TASK-129: ... (Фаза 35)
    • Следующий шаг: Перезапустить тест миграции
    ▶ Продолжить: /kb-implement TASK-129
  ```
* В JSON: `target.next_action` присутствует только если непустой.

## 4. План верификации (Verification Plan)
- [x] Синтаксис: `python -m py_compile scripts/kb_state.py tests/test_kb_state.py` (Exit code 0)
- [x] Целевые тесты: `python -m unittest tests.test_kb_state.TestKbStateResumableState tests.test_kb_state.TestKbStateContext tests.test_kb_state.TestKbStateCLI tests.test_kb_state.TestKbStateResolution -v` (19/19 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| `next_action:` во frontmatter `in-progress` задачи выводится в `next` (text и JSON) | `TestKbStateResumableState.test_frontmatter_next_action_exposed_in_text_and_json` | [x] |
| Извлечение из `## Current State` / `## Текущее состояние`, приоритет frontmatter и маскирование кодовых блоков | `TestKbStateResumableState.test_current_state_section_fallback_and_priority` | [x] |
| При отсутствии поля или `null` вывод остаётся прежним без ключа `next_action` | `TestKbStateResumableState.test_missing_or_null_next_action_preserves_output` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код написан строго по ТЗ без заглушек и без изменения `TEMPLATE_TASK.md`.
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
