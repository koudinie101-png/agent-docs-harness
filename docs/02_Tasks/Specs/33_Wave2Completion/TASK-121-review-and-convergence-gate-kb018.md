---
id: TASK-121
title: "Двухстадийная приёмка и Convergence Gate (KB-018)"
status: done # planned | in-progress | done | cancelled
type: task
phase: 33
track: deep # micro | standard | deep
component:
  - kb-lint
  - templates
parent_plan: "[[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]]"
depends_on:
  - TASK-120
created: 2026-12-19
updated: 2026-12-19
tags:
  - task/spec
  - phase33
  - wave-2
  - review-gate
  - lint
  - templates
review:
  status: passed
  reviewer: independent
  verdict: PASS
  evidence:
    - "Independent review subagent (0be2947f) verified Stage 1 (Spec Compliance) & Stage 2 (Code Quality): VERDICT PASS after P2 fix"
    - "scripts/run_tests_sandbox.py: full suite passed (262 tests OK, Exit 0) before P2 delta; post-fix delta tests TestReviewContract (9/9), TemplateParityTest (2/2), test_37 OK"
    - "scripts/kb_lint.py --path docs: 0 errors, 0 broken links"
  deviations:
    - "P2 finding (empty/missing reviewer bypassed deep gate) fixed before close in check_review_contract"
    - "P3 findings logged as DEBT-006 in docs/02_Tasks/TechDebt.md"
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-121 — Двухстадийная приёмка и Convergence Gate (KB-018)

> **ID:** TASK-121 | **Статус:** Выполнено | **Трек:** `deep`  
> **План:** [[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Зависимости:** `TASK-120` (`done`)  
> **Стандарт:** [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037 (§2.4)]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFY]`/`[NEW]`/`[DELETE]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Внедрить статическую проверку контракта двухстадийной приёмки (`KB-018` из [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]): добавить YAML-блок `review:` в шаблон задачи `TEMPLATE_TASK.md` и реализовать Zero-Deps валидацию `_parse_review_block()` + `check_review_contract()` в `scripts/kb_lint.py` с сохранением обратной совместимости для задач Фаз 1–32 (`phase < 33`). Живая сверка `git diff --name-status` со скоупом ТЗ выполняется в скиллах `/kb-implement` и `/kb-complete` (отдельная задача `TASK-123` согласно `PLAN-030` Q2).

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFY]` `docs/00_Templates/TEMPLATE_TASK.md`:
  - YAML frontmatter — добавить структурированный блок `review:` (`status`, `reviewer`, `verdict`, `evidence`, `deviations`).
* `[MODIFY]` `templates/TEMPLATE_TASK.md`:
  - YAML frontmatter — синхронная копия для прохождения `tests/test_template_parity.py`.
* `[MODIFY]` `scripts/kb_lint.py`:
  - `_parse_review_block(frontmatter_raw: str) -> Optional[Dict[str, object]]` — парсер вложенного YAML-блока `review:` на стандартной библиотеке Python.
  - `check_review_contract(docs_dir: Path) -> List[Finding]` — проверка правила `KB-018`.
  - `main(...)` (диспетчер проверок в `scripts/kb_lint.py`) — подключение вызова `check_review_contract(docs_dir)`.
* `[MODIFY]` `docs/02_Tasks/Specs/33_Wave2Completion/TASK-120-scenario-test-traceability-and-kb017.md`:
  - YAML frontmatter — добавить ретроспективный `review:` со статусом `waived` и пояснением в `evidence`, чтобы задача, закрытая до появления `KB-018`, не ломала линт.
* `[MODIFY]` `tests/test_kb_lint.py`:
  - `TestReviewContract` — юнит-тесты парсера `_parse_review_block()` и правила `KB-018`.
* `[MODIFY]` `install.py`, `dist/install.py`:
  - Пересборка монолита через `python scripts/build_installer.py` (защита `test_37_bug_013_bundle_ships_current_linter`).

## 3. Детали реализации

### 3.1. Блок `review:` в `TEMPLATE_TASK.md` (обе копии)
Добавить в YAML frontmatter перед `kanban:` (без изменения верхнеуровневых обязательных полей `check_file_frontmatter`):

```yaml
review:
  status: pending # pending | passed | failed | waived
  reviewer: self # self | independent | human
  verdict: PENDING # PASS | FAIL | PENDING
  evidence: []
  deviations: []
```

*(Дополнительно: отступ в 2 пробела гарантирует, что верхнеуровневые regex вида `^status:` не перехватывают `review.status`.)*

### 3.2. Контракт `_parse_review_block(frontmatter_raw: str) -> Optional[Dict[str, object]]`
1. Ищет верхнеуровневую строку `^review:\s*(?:#.*)?$`. Если не найдена — возвращает `None`.
2. Читает последующие строки, имеющие ненулевой ведущий отступ (` ` или `\t`), до следующей верхнеуровневой строки.
3. Извлекает скалярные ключи (`status`, `reviewer`, `verdict`), отбрасывая хвостовые комментарии (`# ...`) и кавычки (`'`, `"`).
4. Извлекает списочные ключи (`evidence`, `deviations`):
   - inline-формат: `[]` или `["item 1", "item 2"]`;
   - блочный формат: строки с дополнительным отступом `- item`.
5. Возвращает словарь `{ "status": ..., "reviewer": ..., "verdict": ..., "evidence": [...], "deviations": [...] }`.

### 3.3. Контракт `check_review_contract(docs_dir: Path) -> List[Finding]`
Константы допустимых значений:
- `VALID_REVIEW_STATUSES = ("pending", "passed", "failed", "waived")`
- `VALID_REVIEW_REVIEWERS = ("self", "independent", "human")`
- `VALID_REVIEW_VERDICTS = ("PASS", "FAIL", "PENDING")`

Логика проверки для каждого `.md`-файла в `02_Tasks/Specs/` (кроме `TEMPLATE_*`):
1. Извлекает верхнеуровневые `status` (default `"planned"`), `track` (default `"standard"`), `phase` (default `0`).
2. Пропускает `status in ("cancelled", "rejected")` и `track == "micro"`.
3. Вызывает `review = _parse_review_block(frontmatter)`.
4. **Обратная совместимость:** если `review is None` и `phase < 33` — пропуск без находок.
5. Если `review is None` и `phase >= 33` и `status == "done"`:
   - эмитит `KB-018` (`severity="error"` для `track == "deep"`, `severity="warning"` для `track == "standard"`).
6. Если `review is not None` (для любой фазы):
   - Невалидный `status` (если задан) → `KB-018` `error`.
   - Невалидный `reviewer` (если задан) → `KB-018` `error`.
   - Невалидный `verdict` (если задан, сравнение в верхнем регистре) → `KB-018` `error`.
   - При `status == "done"`:
     - `review.status == "failed"` или `review.verdict == "FAIL"` → `KB-018` `error` (запрет закрытия с проваленным ревью).
     - `review.status == "pending"` (или отсутствует) → `KB-018` (`error` для `deep`, `warning` для `standard`).
     - `review.status == "passed"` и `track == "deep"` и `review.reviewer == "self"` → `KB-018` `error` (требуется `human` или `independent`).
     - `review.status == "waived"` и пустые `evidence` и `deviations` → `KB-018` `warning` (не указана причина исключения).
     - `review.status == "waived"` с непустым `evidence` или `deviations` → без ошибок и предупреждений.

### 3.4. Совместимость с `TASK-120` и приёмка самой `TASK-121`
- В `TASK-120` (закрытой до реализации `KB-018`) при выполнении `/kb-implement TASK-121` добавляется блок `review:` с `status: waived`, `reviewer: human` (либо `self` — не блокируется при `waived`), `verdict: PENDING`, и `evidence: ["Закрыта до внедрения правила KB-018 (TASK-121)"]`.
- Закрытие самой `TASK-121` (`track: deep`) требует `reviewer: independent` или `reviewer: human` (не `self`).

## 4. План верификации (Verification Plan)
- [x] Сборка: `python -m py_compile scripts/kb_lint.py` (Exit code 0)
- [x] Пересборка бандла: `python scripts/build_installer.py` (Exit code 0, `203776` байт)
- [x] Автотесты: `python scripts/run_tests_sandbox.py` (Exit code 0 до P2-дельты) и пост-фикс `TestReviewContract`, `TemplateParityTest`, `test_37_bug_013_bundle_ships_current_linter` (100% pass)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Задачи `phase < 33` без блока `review:` не вызывают `KB-018` | `TestReviewContract.test_legacy_phase_without_review_ignored` | [x] |
| Задачи `track: micro` не проверяются на `KB-018` | `TestReviewContract.test_micro_track_ignored` | [x] |
| `done` + `phase >= 33` без блока `review:`: `error` для `deep`, `warning` для `standard` | `TestReviewContract.test_missing_review_severity_by_track` | [x] |
| `done` + `deep` с `reviewer: self` (или пустым/отсутствующим) и `status: passed` даёт `error` `KB-018` | `TestReviewContract.test_deep_self_review_is_error` | [x] |
| `done` с `status: failed` или `verdict: FAIL` даёт `error` `KB-018` | `TestReviewContract.test_failed_review_is_error` | [x] |
| `done` с `status: waived` без причины даёт `warning`, с причиной проходит чисто | `TestReviewContract.test_waived_with_and_without_reason` | [x] |
| Парсер поддерживает inline- и блочные списки `evidence` / `deviations` | `TestReviewContract.test_parse_review_block_lists` | [x] |
| `done` + `deep` с `reviewer: human` / `independent`, `status: passed`, `verdict: PASS` проходит без находок | `TestReviewContract.test_valid_deep_review_passes` | [x] |
| Невалидные enum-значения (`status`/`reviewer`/`verdict`) дают `error` `KB-018` | `TestReviewContract.test_invalid_enum_values_error` | [x] |
| Обе копии `TEMPLATE_TASK.md` идентичны | `tests/test_template_parity.py` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код написан строго по ТЗ без заглушек.
- [x] Все пункты Плана верификации и таблицы сценариев пройдены.
- [x] Получено независимое (`independent`) или человеческое (`human`) ревью для `TASK-121` (`track: deep`).
- [x] Статус обновлен в ТЗ (`Выполнено`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
