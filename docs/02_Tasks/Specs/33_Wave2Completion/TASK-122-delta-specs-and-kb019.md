---
id: TASK-122
title: "Delta-спеки для brownfield (KB-019)"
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
  - TASK-121
created: 2026-12-19
updated: 2026-12-19
tags:
  - task/spec
  - phase33
  - wave-2
  - delta-specs
  - lint
  - templates
review:
  status: passed
  reviewer: independent
  verdict: PASS
  evidence:
    - "Independent review subagent (c1f01bf2) verified Stage 1 (Spec Compliance) & Stage 2 (Code Quality): VERDICT PASS after P2 fix"
    - "scripts/run_tests_sandbox.py: full suite passed (270/270 tests OK, Exit 0), including test_16_high_snr_static_corpus_benchmarks and test_37"
    - "scripts/kb_lint.py --path docs: 0 errors, 0 broken links"
  deviations:
    - "P2 fix (header_lines off-by-+2) applied to both check_delta_specs and identical check_scenario_traceability"
    - "Comment in TEMPLATE_TASK.md shortened to '<!-- Без строк (ADR-0029) -->' to stay within test_16 <= 35000 byte budget"
    - "Spec §2/§3.1 referred to check_fast_track_scope(); actual function updated in scripts/kb_lint.py is check_fast_track_specs()"
    - "P3 findings logged as DEBT-007 in docs/02_Tasks/TechDebt.md"
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-122 — Delta-спеки для brownfield (KB-019)

> **ID:** TASK-122 | **Статус:** Выполнено | **Трек:** `deep`  
> **План:** [[../../Plans/PLAN-030-wave-2-completion-evidence-review-and-deltas|PLAN-030]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Зависимости:** `TASK-120` (`done`), `TASK-121` (`done`)  
> **Стандарт:** [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037 (§2.5)]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Стандартизировать формат дельт изменений в спецификациях задач (`KB-019` из [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]): перевести обе копии шаблона `TEMPLATE_TASK.md` на канонические пометки `[ADDED]`, `[MODIFIED]`, `[REMOVED]`, расширить существующие регулярные выражения контрактов файлов (`FILE_CONTRACT_RE`, `KB-012`, `KB-014`) для поддержки обоих стилей (`ADDED/MODIFIED/REMOVED` и легаси-алиасов `NEW/MODIFY/DELETE`), и реализовать проверку `check_delta_specs()` (`KB-019`) в `scripts/kb_lint.py` без шума на исторических задачах.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `docs/00_Templates/TEMPLATE_TASK.md`:
  - `## 0. Чек-лист качества ТЗ` — обновить упоминание меток на `[MODIFIED]`/`[ADDED]`/`[REMOVED]`.
  - `## 2. Затрагиваемые файлы и скоуп символов` — перевести примеры на `[MODIFIED]`, `[ADDED]`, `[REMOVED]` с комментарием об обратной совместимости алиасов `[NEW]`/`[MODIFY]`/`[DELETE]`.
* `[MODIFIED]` `templates/TEMPLATE_TASK.md`:
  - `## 0.` и `## 2.` — синхронная копия для `tests/test_template_parity.py`.
* `[MODIFIED]` `scripts/kb_lint.py`:
  - `FILE_CONTRACT_RE` — расширить паттерн до `NEW|MODIFY|DELETE|ADDED|MODIFIED|REMOVED`.
  - `check_fast_track_scope()` — расширить подсчёт файловых контрактов до `(?:NEW|MODIFY|DELETE|ADDED|MODIFIED|REMOVED)`.
  - `check_symbolic_scope()` — расширить условие `marker not in ("NEW", "MODIFY", "ADDED", "MODIFIED")`.
  - `check_delta_specs(docs_dir: Path) -> List[Finding]` — новая функция проверки правила `KB-019`.
  - `run_linter()` (диспетчер проверок) — подключить `findings.extend(check_delta_specs(docs_dir))`.
* `[MODIFIED]` `tests/test_kb_lint.py`:
  - `TestDeltaSpecs` — юнит-тесты для `check_delta_specs()` (`KB-019`) и совместимости `KB-014` (`check_symbolic_scope`) с метками `[ADDED]`/`[MODIFIED]`.
* `[MODIFIED]` `install.py`, `dist/install.py`:
  - Пересборка монолита через `python scripts/build_installer.py` (защита `test_37_bug_013_bundle_ships_current_linter`).

## 3. Детали реализации

### 3.1. Канонические метки и алиасы
- `CANONICAL_DELTA_MARKERS = ("ADDED", "MODIFIED", "REMOVED")`
- `LEGACY_DELTA_MARKERS = ("NEW", "MODIFY", "DELETE")`
- `ALL_DELTA_MARKERS = CANONICAL_DELTA_MARKERS + LEGACY_DELTA_MARKERS`
- `FILE_CONTRACT_RE`:
  ```python
  FILE_CONTRACT_RE = re.compile(
      r"^\s*[\*\-]\s*`?\[(ADDED|MODIFIED|REMOVED|NEW|MODIFY|DELETE)\]`?\s*`([^`]+)`"
  )
  ```
- В `check_symbolic_scope()`: `if marker not in ("NEW", "MODIFY", "ADDED", "MODIFIED"):`.
- В `check_fast_track_scope()`: расширить regex до `(?:ADDED|MODIFIED|REMOVED|NEW|MODIFY|DELETE)`.

### 3.2. Контракт `check_delta_specs(docs_dir: Path) -> List[Finding]`
1. Сканирует `.md`-файлы в `02_Tasks/Specs/` (кроме `TEMPLATE_*`).
2. Извлекает верхнеуровневые `status` (default `"planned"`), `track` (default `"standard"`), `phase` (default `0`).
3. Пропускает `status in ("cancelled", "rejected")` и `track == "micro"`.
4. Извлекает тело секции `## 2.` (до следующего `^##\s` или конца файла) и маскирует блоки кода (```` ```...``` ````) с сохранением номеров строк.
5. Находит все строки файловых контрактов формата `^\s*[\*\-]\s*`?\[([A-Za-z_]+)\]`?\s*`([^`]+)` (исключая чекбоксы `[ ]`/`[x]`/`[X]` и `NEEDS CLARIFICATION`).
6. Классифицирует найденные маркеры (в верхнем регистре) на:
   - `canonical_used` (`ADDED`, `MODIFIED`, `REMOVED`);
   - `legacy_used` (`NEW`, `MODIFY`, `DELETE`);
   - `unknown_used` (прочие неизвестные метки вроде `ADD`, `CREATE`, `UPDATE`, `REMOVE`, `EDIT`, `CHANGE`).
7. Проверки (`KB-019`, `severity="warning"`):
   - Если найдены `unknown_used` (для любой фазы, но только при `phase >= 33` или при наличии хотя бы одного известного маркера) → предупреждение о неканонической метке с предложением использовать `[ADDED] / [MODIFIED] / [REMOVED]`.
   - Если одновременно присутствуют и `canonical_used`, и `legacy_used` → предупреждение о смешивании стилей в одной спецификации.
   - Если `phase >= 33` и в секции `## 2.` нет ни одного валидного файлового контракта (`canonical_used` и `legacy_used` пусты) → предупреждение об отсутствии дельта-контрактов.
8. **Обратная совместимость:** задачи `phase < 33` с однородными `[NEW]/[MODIFY]/[DELETE]` (или без секции `## 2.`) проходят с 0 находок. Задачи `phase >= 33` с однородными `[NEW]/[MODIFY]/[DELETE]` (например, `TASK-120`, `TASK-121`) также проходят с 0 находок.

## 4. План верификации (Verification Plan)
- [x] Сборка: `python -m py_compile scripts/kb_lint.py` (Exit code 0)
- [x] Пересборка бандла: `python scripts/build_installer.py` (Exit code 0, `204948` байт)
- [x] Автотесты: `python scripts/run_tests_sandbox.py` (270/270 OK, Exit code 0)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Задачи `phase < 33` с `[NEW]/[MODIFY]/[DELETE]` или без секции `## 2.` не вызывают `KB-019` | `TestDeltaSpecs.test_legacy_phase_passes` | [x] |
| Задачи `track: micro` не проверяются на `KB-019` | `TestDeltaSpecs.test_micro_track_ignored` | [x] |
| Канонические `[ADDED]`/`[MODIFIED]`/`[REMOVED]` проходят без находок | `TestDeltaSpecs.test_canonical_markers_pass` | [x] |
| Однородные алиасы `[NEW]`/`[MODIFY]`/`[DELETE]` на `phase >= 33` проходят без находок | `TestDeltaSpecs.test_homogeneous_legacy_aliases_pass` | [x] |
| Смешивание `[ADDED]` и `[MODIFY]` даёт `warning` `KB-019` | `TestDeltaSpecs.test_mixed_markers_warn` | [x] |
| Неизвестная метка `[UPDATE]` / `[ADD]` в секции `## 2.` даёт `warning` `KB-019` (точная строка `:L9`) | `TestDeltaSpecs.test_unknown_marker_warns` | [x] |
| Отсутствие контрактов в секции `## 2.` на `phase >= 33` даёт `warning` `KB-019` | `TestDeltaSpecs.test_missing_contracts_phase33_warns` | [x] |
| `check_symbolic_scope()` (`KB-014`) распознаёт `[ADDED]`/`[MODIFIED]` как кодовые контракты | `TestDeltaSpecs.test_symbolic_scope_supports_canonical_markers` | [x] |
| Обе копии `TEMPLATE_TASK.md` идентичны | `tests/test_template_parity.py` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код написан строго по ТЗ без заглушек.
- [x] Все пункты Плана верификации и таблицы сценариев пройдены.
- [x] Получено независимое (`independent`) или человеческое (`human`) ревью для `TASK-122` (`track: deep`).
- [x] Статус обновлен в ТЗ (`Выполнено`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
