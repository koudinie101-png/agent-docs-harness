---
id: TASK-126
title: "Контрактные тесты двухуровневых заметок и регрессия викиссылок внутри <details>"
status: done
type: task
phase: 34
track: standard
component:
  - tests
  - kb-release
  - kb-lint
parent_plan: "[[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]]"
depends_on:
  - TASK-125
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase34
  - wave-2
  - tests
  - release-notes
  - kb-lint
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile tests/test_kb_release.py tests/test_kb_lint.py -> Exit 0"
    - "python -m unittest tests.test_kb_lint.TestDetailsWikilinks tests.test_kb_release -v -> 36/36 OK"
    - "python scripts/run_tests_sandbox.py -> 280/280 OK"
    - "git diff --name-status matches TASK-126 scope: tests/test_kb_lint.py, tests/test_kb_release.py"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-126 — Контрактные тесты двухуровневых заметок и регрессия викиссылок внутри `<details>`

> **ID:** TASK-126 | **Статус:** Выполнено | **Трек:** `standard` | **Зависит от:** [[TASK-125-two-tier-release-generators-and-details|TASK-125]]  
> **План:** [[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../04_Research/RESEARCH-028-user-centric-release-notes-and-audit-separation|RESEARCH-028 (§1.3 H1)]], [[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], [[../../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Закрепить тестами уровня Tier 1 все оставшиеся контракты двухуровневых релизных записок после `TASK-124` и `TASK-125`, а также механически подтвердить гипотезу **H1** из [[../../../04_Research/RESEARCH-028-user-centric-release-notes-and-audit-separation|RESEARCH-028]]: линтер `scripts/kb_lint.py` продолжает валидировать викиссылки внутри нативных HTML5-блоков `<details><summary>...</summary>...</details>` без ложных пропусков и без ложных срабатываний.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `tests/test_kb_release.py`:
  - `TestKbRelease.test_format_user_facing_text_priorities_and_cleanup` — новый тест: приоритет `user_summary` / `release_note` (для задач) и `user_impact` (для багов), очистка префиксов `TASK-XXX:` / `BUG-XXX:` / `Fast-Track:` и викиссылок `[[path|label]]` / `[[label]]`.
  - `TestKbRelease.test_generate_release_markdown_two_tier_contract` — новый тест: проверка разделения открытой части и `<details>` во внутреннем `RELEASE-vX.Y.Z.md` (открытая часть без сырых ID `TASK-XXX`/`BUG-XXX`/`ADR-XXXX`/`DEBT-XXX`, спойлер содержит все 4 подсекции и не создаёт вложенных викиссылок в строке `DEBT-XXX`).
  - `TestKbRelease.test_generate_public_release_notes_two_tier_user_fields_and_debt` — новый тест: `user_summary`/`user_impact` попадают в открытую часть `dist/RELEASE_NOTES.md`, блок погашенного техдолга появляется внутри `<details>` только при непустом `debt`, а `ADR-XXXX` отсутствует и снаружи, и внутри `<details>`.
  - `TestKbRelease.test_extract_release_meta_from_two_tier_doc` — новый тест: `extract_release_meta_from_doc()` извлекает `phase` и `summary` из нового двухуровневого `RELEASE-vX.Y.Z.md` без заголовка `Executive Summary` (защита `BUG-001`).
* `[MODIFIED]` `tests/test_kb_lint.py`:
  - `TestDetailsWikilinks` — новый тестовый класс (подтверждение гипотезы **H1**):
    - `test_valid_wikilinks_inside_details_pass` — валидная ссылка внутри `<details>` в `RELEASE-vX.Y.Z.md` проходит `run_linter(..., output_format="json")` с exit code `0` и `0` ошибок `KB-001`.
    - `test_broken_wikilink_inside_details_is_error` — битая ссылка внутри `<details>` даёт exit code `1` и находку `KB-001` с именем отсутствующей цели.

## 3. Детали реализации

### 3.1. Проверки в `tests/test_kb_release.py`
1. `test_format_user_facing_text_priorities_and_cleanup`:
   - `user_summary` перекрывает `release_note` и `title`;
   - `release_note` используется при отсутствии `user_summary`;
   - `user_impact` перекрывает `title` для бага;
   - fallback очищает `TASK-120: Fast-Track: [[Specs/x|Улучшен поиск]].` → `Улучшен поиск` и `BUG-013 — [[Bugs/y|Ошибка пути]]` → `Ошибка пути`.
2. `test_generate_release_markdown_two_tier_contract`:
   - вызывает `generate_release_markdown()` с `tasks`, `bugs`, `adrs`, `debt` (где `resolved_by` содержит `[[Specs/34/TASK-124|TASK-124]]`);
   - делит результат по `"<details>"`: проверяет отсутствие `TASK-`, `BUG-`, `ADR-`, `DEBT-` в открытой части и наличие всех 4 подсекций в спойлере, а также отсутствие вложенных `[[Specs/34/TASK-124|TASK-124]]` внутри строки `DEBT-`.
3. `test_generate_public_release_notes_two_tier_user_fields_and_debt`:
   - проверяет вывод `user_summary` и `user_impact` в открытой части;
   - проверяет наличие `#### 💳 Погашенный технический долг` внутри `<details>` при непустом `debt` и отсутствие этой подсекции при `debt=[]`;
   - проверяет строгое отсутствие `ADR-` и `Архитектурные решения` во всём документе (включая `<details>`).
4. `test_extract_release_meta_from_two_tier_doc`:
   - записывает сгенерированный через `generate_release_markdown()` документ во временный файл и проверяет, что `extract_release_meta_from_doc()` возвращает точные `phase` и `summary`.

### 3.2. Проверки в `tests/test_kb_lint.py` (`TestDetailsWikilinks`)
- Использует `tempfile.mkdtemp()` (совместимость с `scripts/run_tests_sandbox.py` по `TRG-03`) и `shutil.rmtree(..., ignore_errors=True)` в `tearDown()`.
- Создаёт минимальное дерево `docs/02_Tasks/Releases/RELEASE-v1.0.0.md` и целевую заметку `docs/02_Tasks/Specs/01_Init/TASK-001.md`.
- Запускает `kb_lint.run_linter(self.docs_dir, output_format="json")` с `redirect_stdout(io.StringIO())`, парсит JSON и проверяет `exit_code` и правило `KB-001`.

## 4. План верификации (Verification Plan)
- [x] Сборка / синтаксис: `python -m py_compile tests/test_kb_release.py tests/test_kb_lint.py` (Exit code 0)
- [x] Целевые тесты: `python -m unittest tests.test_kb_lint.TestDetailsWikilinks tests.test_kb_release -v` (36/36 OK)
- [x] Регрессия: `python scripts/run_tests_sandbox.py` (280/280 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Приоритет `user_summary`/`release_note`/`user_impact` и очистка сырых префиксов/викиссылок | `TestKbRelease.test_format_user_facing_text_priorities_and_cleanup` | [x] |
| Внутренний `RELEASE-vX.Y.Z.md` изолирует сырые ID в `<details>` без вложенных викиссылок в `DEBT-XXX` | `TestKbRelease.test_generate_release_markdown_two_tier_contract` | [x] |
| Публичный `dist/RELEASE_NOTES.md` выводит понятные поля, опциональный `debt` в `<details>` и строго исключает `ADR` | `TestKbRelease.test_generate_public_release_notes_two_tier_user_fields_and_debt` | [x] |
| `extract_release_meta_from_doc()` извлекает `phase` и `summary` из нового двухуровневого документа | `TestKbRelease.test_extract_release_meta_from_two_tier_doc` | [x] |
| Валидные викиссылки внутри `<details>` проходят `kb_lint` без ошибок (H1) | `TestDetailsWikilinks.test_valid_wikilinks_inside_details_pass` | [x] |
| Битая викиссылка внутри `<details>` ловится `kb_lint` как ошибка `KB-001` (H1) | `TestDetailsWikilinks.test_broken_wikilink_inside_details_is_error` | [x] |

## 5. Критерии готовности (DoD)
- [x] Тесты добавлены строго по ТЗ без изменения продакшн-кода (если не выявится реальный дефект — при дефекте оформить или явно зафиксировать).
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
