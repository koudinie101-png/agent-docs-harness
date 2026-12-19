---
id: TASK-120
title: "Матрица трассировки «сценарий → тест» (KB-017)"
status: done # planned | in-progress | done | cancelled
type: task
phase: 33
track: deep # micro | standard | deep
component:
  - kb-lint
  - templates
parent_plan: "[[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]]"
depends_on: []
created: 2026-12-15
updated: 2026-12-15
tags:
  - task/spec
  - phase33
  - wave-2
  - test-traceability
  - lint
  - templates
review:
  status: waived
  reviewer: human
  verdict: PENDING
  evidence:
    - "Закрыта до внедрения правила KB-018 (TASK-121)"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-120 — Матрица трассировки «сценарий → тест» (KB-017)

> **ID:** TASK-120 | **Статус:** Выполнено | **Трек:** `deep`  
> **План:** [[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Стандарт:** [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037 (§2.3)]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFY]`/`[NEW]`/`[DELETE]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Внедрить механический контроль полноты тестового покрытия в спецификациях задач (`KB-017` из [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]): добавить в шаблон `TEMPLATE_TASK.md` таблицу трассировки «Сценарий → Тест» и реализовать проверку `check_scenario_traceability()` в `scripts/kb_lint.py` с сохранением обратной совместимости для задач Фаз 1–32 (`phase < 33`).

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFY]` `docs/00_Templates/TEMPLATE_TASK.md`:
  - `## 4. План верификации (Verification Plan)` — добавить подсекцию `### Матрица трассировки «Сценарий → Тест»` со столбцами `| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |`.
* `[MODIFY]` `templates/TEMPLATE_TASK.md`:
  - `## 4. План верификации (Verification Plan)` — синхронная копия для прохождения `tests/test_template_parity.py`.
* `[MODIFY]` `scripts/kb_lint.py`:
  - `check_scenario_traceability(docs_dir: Path) -> List[Finding]` — новая функция проверки правила `KB-017`.
  - `main(...)` (диспетчер проверок в `scripts/kb_lint.py`) — подключение вызова `check_scenario_traceability(docs_dir)`.
* `[MODIFY]` `tests/test_kb_lint.py`:
  - `TestScenarioTraceability` — юнит-тесты правила `KB-017` (обратная совместимость, `micro`, `standard` vs `deep`, пустые тесты, прохождение).

## 3. Детали реализации

### 3.1. Секция в `TEMPLATE_TASK.md` (обе копии)
В `## 4. План верификации (Verification Plan)` перед `### Visual DoD` добавить:

```markdown
### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| <!-- Основной позитивный сценарий --> | `pytest tests/test_...` | [ ] |
```

### 3.2. Контракт `check_scenario_traceability(docs_dir: Path) -> List[Finding]`
1. Сканирует `.md`-файлы в `02_Tasks/Specs/` (игнорируя `TEMPLATE_*` и статусы `cancelled`, `rejected`).
2. Извлекает из YAML frontmatter `status`, `track` (по умолчанию `"standard"`) и `phase` (по умолчанию `0`).
3. Пропускает задачи с `track == "micro"`.
4. **Обратная совместимость:** если `phase < 33` и в теле файла нет заголовка матрицы (`Матрица трассировки` / `Acceptance Scenario`), файл пропускается без находок.
5. **Проверка наличия матрицы (`phase >= 33`, `status` в `("in-progress", "done")`):**
   - Если таблица со столбцами сценариев не найдена → эмитится `KB-017` (`severity="error"` для `track == "deep"`, `severity="warning"` для `track == "standard"`).
6. **Проверка строк таблицы (`status == "done"`):**
   - Для каждой строки данных таблицы (игнорируя заголовок и разделитель `| :--- |`) проверяется:
     - ячейка статуса не содержит `[ ]` (ожидается `[x]` или `pass`);
     - ячейка «Проверяющий тест / команда» не пуста и не является HTML-комментарием-заглушкой.
   - При нарушении эмитится `KB-017`: `severity="error"` для `track == "deep"`, `severity="warning"` для `track == "standard"`.
7. Маскирует блоки кода (```` ```...``` ````) перед парсингом таблицы, чтобы примеры в тексте не давали ложных срабатываний.

## 4. План верификации (Verification Plan)
- [x] Сборка: `python -m py_compile scripts/kb_lint.py` (Exit code 0)
- [x] Автотесты: `python scripts/run_tests_sandbox.py` (252/253 pass; `test_kb_lint` и `test_template_parity` 100% pass; 1 предсуществующий бенчмарк `test_benchmark_under_100ms` в `test_kb_state.py` превысил 100 мс на Windows)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Задачи `phase < 33` без таблицы сценариев не вызывают `KB-017` | `TestScenarioTraceability.test_legacy_phase_ignored` | [x] |
| Задачи `track: micro` не проверяются на `KB-017` | `TestScenarioTraceability.test_micro_track_ignored` | [x] |
| `done` + `deep` с `[ ]` в таблице или без таблицы даёт `error` `KB-017` | `TestScenarioTraceability.test_deep_done_untested_is_error` | [x] |
| `done` + `standard` с `[ ]` в таблице даёт `warning` `KB-017` | `TestScenarioTraceability.test_standard_done_untested_is_warning` | [x] |
| `done` со всеми `[x]` и непустым тестом проходит без находок | `TestScenarioTraceability.test_all_scenarios_covered_passes` | [x] |
| Обе копии `TEMPLATE_TASK.md` идентичны | `tests/test_template_parity.py` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код написан строго по ТЗ без заглушек.
- [x] Все пункты Плана верификации и таблицы сценариев пройдены.
- [x] Статус обновлен в ТЗ (`Выполнено`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
