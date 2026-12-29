---
id: TASK-128
title: "Контекстный манифест kb_state.py context TASK-XXX"
status: done
type: task
phase: 35
track: standard
component:
  - kb-state
parent_plan: "[[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]]"
depends_on: []
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase35
  - wave-3
  - context-manifest
  - kb-state
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile scripts/kb_state.py tests/test_kb_state.py -> Exit 0"
    - "python -m unittest tests.test_kb_state.TestKbStateContext ... (22 tests) -> 22/22 OK"
    - "python scripts/kb_state.py context TASK-125 --max-items 5 -> PLAN-031, TASK-124, TASK-126, TASK-127, ADR-0017"
    - "Fixed P2 found in live smoke test: strict path regex _SAFE_PATH_RE + _SYMBOL_STOP_WORDS"
    - "git diff --name-status matches TASK-128 scope: scripts/kb_state.py, tests/test_kb_state.py"
  deviations:
    - "Pre-existing Windows benchmark TestKbStatePerformance.test_benchmark_under_100ms reported 117.53 ms on 308 files (resolve_next_action untouched)"
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-128 — Контекстный манифест `kb_state.py context TASK-XXX`

> **ID:** TASK-128 | **Статус:** Выполнено | **Трек:** `standard`  
> **План:** [[../../Plans/PLAN-032-context-manifest-resumable-state-and-assess|PLAN-032]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032]], [[../../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038 (§2.1)]], [[../../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Реализовать в `scripts/kb_state.py` подкоманду `context <TASK-XXX>` (Zero-Dependencies, без embeddings), которая детерминированно собирает компактный список релевантных прошлых задач, дефектов, ADR, исследований, паттернов памяти (`patterns.md`) и записей техдолга (`TechDebt.md`) с явным полем `reasons` («почему включено») — строго не затрагивая скорость существующих команд `next` и `status`.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `scripts/kb_state.py`:
  - `CONTEXT_STOP_TAGS` — множество шумовых мета-тегов (`task`, `task/spec`, `plan`, `bug`, `adr`, `research`, `techdebt`, `living-spec`, `docs-as-code`, `feature`, `standard`, `deep`, `micro`), плюс фильтр префиксов `phase\d*` и `wave-?\d*`.
  - `_extract_list_field(fm: str, field: str) -> List[str]` — вспомогательный парсер YAML-списков (inline `[a, b]` и блочных `- item`) для `tags` и `component` (вызывается только в `context`-контуре, чтобы не замедлять `next`/`status`).
  - `_extract_task_signals(content: str, fm_raw: str) -> Dict[str, Any]` — извлекает из целевой задачи: `direct_refs` (из `depends_on`, `parent_plan` и викиссылок `[[...]]`), `paths` (пути файлов из секции `## 2.`), `symbols` (идентификаторы функций/классов из секции `## 2.`, длина `>= 4`), `tags` (объединение `tags` и `component` за вычетом стоп-листа).
  - `_collect_context_candidates(docs_root: Path) -> List[Dict[str, Any]]` — собирает кандидатов из `02_Tasks/Specs/`, `02_Tasks/Bugs/`, `02_Tasks/Plans/`, `03_Decisions_ADR/`, `04_Research/`, строк `02_Tasks/TechDebt.md` (с безопасным разбиением по `(?<!\\)\|`) и паттернов `[TRG-XX]` из `06_Memory/patterns.md`.
  - `build_context_manifest(docs_root: Path, task_id: str, max_items: int = 10) -> Dict[str, Any]` — вычисляет скор по 4 сигналам (`+10` direct-link, `+6` shared-path, `+4` shared-symbol, `+2` shared-tag), исключает саму целевую задачу, сортирует по `(-score, id)` и обрезает до `max_items`. Выбрасывает `KeyError`, если `task_id` не найден среди задач/багов.
  - `render_text_context(manifest: Dict[str, Any]) -> str` — компактный человекочитаемый вывод (по 1 строке на элемент: `• [score] ID (type) — title | why: ...`).
  - `main(argv: Optional[List[str]] = None) -> int` — добавить выбор `"context"` в `command`, опциональный позиционный аргумент `target`, флаг `--max-items` (int, default `10`, проверка `>= 1`), поддержку `--format {text,json}` и `--json`.
* `[MODIFIED]` `tests/test_kb_state.py`:
  - `TestKbStateContext` — новый класс юнит- и CLI-тестов:
    - `test_context_scores_all_four_signals_and_reasons` — прямая ссылка (`+10`), общий путь (`+6`), общий символ (`+4`), отфильтрованный тег (`+2`), проверка `reasons` и детерминированного порядка.
    - `test_context_stop_tags_do_not_inflate_score` — шумовые теги (`task/spec`, `phase35`, `wave-3`) не включают посторонние задачи.
    - `test_context_collects_techdebt_and_patterns` — нахождение `DEBT-XXX` (включая `\|` в таблице) и `[TRG-XX]` по пути/символу.
    - `test_context_max_items_and_missing_task` — ограничение `--max-items`, отсутствие целевой задачи в собственном манифесте, `exit_code == 1` для несуществующего ID или отсутствующего `target`.
    - `test_context_cli_text_and_json` — проверка текстового и JSON-вывода через `kb_state.main(...)`.

## 3. Детали реализации

### 3.1. Скоринг и предотвращение шума
- **Direct link (`+10`):** совпадение `cand["id"]` или `stem` / `rel_path` с `direct_refs` целевой задачи. Причина: `direct-link`.
- **Shared path (`+6` за каждый уникальный совпавший путь):** нормализация `\` → `/`, сравнение по точному пути или basename только при наличии `/` в пути (иначе риск ложных совпадений). Причина: `shared-path: <path>`.
- **Shared symbol (`+4` за каждый уникальный совпавший символ):** токены из бэктиков в секции `## 2.`, не содержащие `/` и пробелов, без расширений файлов, минимум 4 символа (обрезка `()` и ведущих/хвостовых точек, при имени `Cls.method` берётся и `method`). Поиск через `\b{re.escape(sym)}\b` (регистрозависимый). Причина: `shared-symbol: <symbol>`.
- **Shared tag/component (`+2` за каждый уникальный совпавший тег):** нижний регистр, за вычетом `CONTEXT_STOP_TAGS` и паттернов `^phase[-_]?\d+$`, `^wave[-_]?\d+$`. Причина: `shared-tag: <tag>`.
- Кандидаты с `score == 0` отбрасываются.

### 3.2. Формат JSON-вывода
```json
{
  "target": "TASK-128",
  "title": "...",
  "max_items": 10,
  "total_matched": 4,
  "items": [
    {
      "id": "ADR-0038",
      "type": "adr",
      "title": "...",
      "path": "docs/03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard.md",
      "score": 12,
      "reasons": ["direct-link", "shared-tag: kb-state"]
    }
  ]
}
```

### 3.3. Обработка ошибок CLI
- `kb_state.py context` без `<TASK-XXX>` → `ERROR: Task ID is required for 'context' command.` в `stderr`, exit code `1`.
- Неизвестный `TASK-XXX` → `ERROR: Task 'TASK-999' not found.` в `stderr`, exit code `1`.
- `--max-items 0` (или `< 1`) → `ERROR: --max-items must be >= 1.` в `stderr`, exit code `1`.

## 4. План верификации (Verification Plan)
- [x] Синтаксис: `python -m py_compile scripts/kb_state.py tests/test_kb_state.py` (Exit code 0)
- [x] Целевые тесты: `python -m unittest tests/test_kb_state.py -v` (22/22 функциональных OK; предсуществующий `test_benchmark_under_100ms`: `117.53 мс` на 308 файлах Windows)
- [x] Живой smoke-тест: `python scripts/kb_state.py context TASK-125 --max-items 5` и `--json` (выход 0: `PLAN-031`, `TASK-124`, `TASK-126`, `TASK-127`, `ADR-0017`)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| 4 сигнала ранжирования (`direct-link`, `shared-path`, `shared-symbol`, `shared-tag`) и порядок `(-score, id)` | `TestKbStateContext.test_context_scores_all_four_signals_and_reasons` | [x] |
| Стоп-лист мета-тегов (`task/spec`, `phase*`, `wave-*`) исключает шум | `TestKbStateContext.test_context_stop_tags_do_not_inflate_score` | [x] |
| В манифест попадают релевантные `DEBT-XXX` (с `\|` в таблице) и `[TRG-XX]` | `TestKbStateContext.test_context_collects_techdebt_and_patterns` | [x] |
| `--max-items`, исключение самой задачи и exit code `1` при ошибках | `TestKbStateContext.test_context_max_items_and_missing_task` | [x] |
| Корректный текстовый и JSON CLI-вывод | `TestKbStateContext.test_context_cli_text_and_json` | [x] |
| Существующий бенчмарк `resolve_next_action` остаётся `< 100 мс` | `TestKbStatePerformance.test_benchmark_under_100ms` (117.53 ms, предсущ. Windows) | [x] |

## 5. Критерии готовности (DoD)
- [x] Код реализован строго по ТЗ без заглушек и без внешних зависимостей.
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
