---
id: TASK-124
title: "Сбор погашенного техдолга (DEBT-XXX) и колонка «Назначение» для артефактов"
status: done
type: task
phase: 34
track: standard
component:
  - kb-release
parent_plan: "[[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]]"
depends_on: []
created: 2026-12-19
updated: 2026-12-19
tags:
  - task/spec
  - phase34
  - wave-2
  - release-notes
  - kb-release
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile scripts/kb_release.py -> Exit 0"
    - "python -m unittest tests/test_kb_release.py -v -> 30/30 OK"
    - "python scripts/run_tests_sandbox.py -> 274/274 OK"
    - "git diff --name-status matches TASK-124 scope: scripts/kb_release.py, tests/test_kb_release.py"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-124 — Сбор погашенного техдолга (`DEBT-XXX`) и колонка «Назначение» для артефактов

> **ID:** TASK-124 | **Статус:** Выполнено | **Трек:** `standard`  
> **План:** [[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], [[../../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Подготовить данные в `scripts/kb_release.py` для перехода на двухуровневый шаблон `TEMPLATE_RELEASE.md` ([[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]]):
1. Извлекать погашенный технический долг (`DEBT-XXX`) из `docs/02_Tasks/TechDebt.md` по задачам текущего релиза.
2. Добавить понятную пользователю колонку **«Назначение»** в таблицу артефактов и поле `purpose` в YAML frontmatter артефактов (автоопределение по имени файла + CLI-переопределение `--artifact-purpose`).

Двухуровневая перестройка самих шаблонов генерации (`<details>`, очистка открытой части от сырых ID) вынесена в следующую задачу `TASK-125`.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `scripts/kb_release.py`:
  - `infer_artifact_purpose(filename: str, purpose_map: Optional[Dict[str, str]] = None) -> str` — новая функция: возвращает пользовательское назначение файла (приоритет у `purpose_map`, затем эвристика по имени/расширению, fallback `"Артефакт релиза"`).
  - `parse_artifact_purpose_args(raw_values: Optional[List[str]]) -> Dict[str, str]` — новая функция: парсит повторяемый CLI-аргумент `name=description`, выбрасывает `ValueError` при отсутствии `=` или пустом имени/описании.
  - `inspect_release_artifacts(dist_dir: Path, excluded_names: Optional[Iterable[str]] = None, purpose_map: Optional[Dict[str, str]] = None) -> List[Dict[str, str]]` — добавить ключ `"purpose"` в каждый элемент результата (обратная совместимость при `purpose_map=None`).
  - `format_artifacts_markdown_table(artifacts: List[Dict[str, str]]) -> str` — перевести таблицу на 4 колонки `| Файл | Назначение | Размер | Контрольная сумма (SHA-256) |` (убрать колонку `Расположение`, использовать `art.get("purpose") or infer_artifact_purpose(art["name"])`).
  - `collect_resolved_debt(techdebt_path: Path, task_ids: Iterable[str]) -> List[Dict[str, str]]` — новая функция: читает секцию `Resolved Debt` / `Погашенный технический долг` в `TechDebt.md`, корректно разделяет ячейки по неэкранированному `|` (`\|` внутри викиссылок не рвёт колонки) и отбирает строки, где в колонке `Задача погашения` встречается любой ID из `task_ids`.
  - `find_phase_artifacts(docs_dir: Path, phase_num: int, phases: Optional[List[int]] = None, target_version: Optional[str] = None) -> Dict[str, List[Dict[str, str]]]` — добавить ключ `"debt"` в возвращаемый словарь на основе `result["tasks"]`.
  - `generate_release_markdown(...)` — добавить `purpose: "..."` в YAML-список `artifacts:` (структура тела документа пока не меняется — это скоуп `TASK-125`).
  - `main()` — зарегистрировать повторяемый флаг `--artifact-purpose`, распарсить через `parse_artifact_purpose_args()` (ошибка → stderr + exit code 1) и передать `purpose_map` в `inspect_release_artifacts()`.
* `[MODIFIED]` `tests/test_kb_release.py`:
  - `TestKbRelease.test_format_artifacts_markdown_table` — обновить ожидание под новый формат 4 колонок с «Назначение».
  - `TestKbRelease.test_artifact_purpose_inference_and_cli_override` — новый тест эвристики `infer_artifact_purpose()`, `parse_artifact_purpose_args()` и `inspect_release_artifacts(..., purpose_map=...)`.
  - `TestKbRelease.test_collect_resolved_debt_and_escaped_pipes` — новый тест `collect_resolved_debt()` (включая `\|` внутри викиссылки, фильтрацию по `task_ids`, отсутствие файла и пустой список задач).
  - `TestKbRelease.test_find_phase_artifacts_includes_debt` — новый тест, что `find_phase_artifacts()` возвращает ключ `"debt"` со строками погашенного долга текущей фазы.
  - `TestKbRelease.test_generate_release_markdown` — проверить наличие `purpose:` в frontmatter артефактов.

## 3. Детали реализации

### 3.1. Эвристика назначений `infer_artifact_purpose()`
1. Если `purpose_map` передан и `filename` есть в словаре (точное совпадение или без учёта регистра) → вернуть значение.
2. Базовые встроенные правила (Zero-Deps):
   - `install.py` → `"Автономный установщик Docs-as-Code (Python 3 stdlib)"`
   - `.zip`, `.tar.gz`, `.tgz`, `.7z` → `"Архив релиза"`
   - `.exe`, `.msi` → `"Установщик Windows"`
   - `.dmg`, `.pkg` → `"Установщик macOS"`
   - `.apk` → `"Клиент Android"`
   - `.appimage`, `.deb`, `.rpm` → `"Пакет Linux"`
3. Fallback: `"Артефакт релиза"`.

### 3.2. Парсинг `parse_artifact_purpose_args()`
- Формат каждого элемента: `<имя_файла>=<описание>`.
- Разделять по первому `=` (`split("=", 1)`).
- При отсутствии `=`, пустом имени или пустом описании выбрасывать `ValueError("Expected format NAME=PURPOSE")`.
- Экранировать двойные кавычки при записи `purpose:` в YAML frontmatter (`replace('"', '\\"')`).

### 3.3. Формат таблицы `format_artifacts_markdown_table()`
```markdown
| Файл | Назначение | Размер | Контрольная сумма (SHA-256) |
| :--- | :--- | :--- | :--- |
| `install.py` | Автономный установщик Docs-as-Code (Python 3 stdlib) | 200.8 KB | `<sha256>` |
```
Для пустого списка `artifacts` сохранить строку:
`*В каталоге `dist/` не обнаружено скомпилированных артефактов (Source Release).*`

### 3.4. Парсинг `collect_resolved_debt(techdebt_path, task_ids)`
1. Если `not techdebt_path.is_file()` или набор нормализованных `task_ids` пуст → вернуть `[]`.
2. Найти секцию заголовка уровня 2, содержащую `Resolved Debt` или `Погашенный технический долг` (регистронезависимо).
3. Читать строки таблицы до следующего заголовка `^##\s+` или разделителя `^---\s*$`.
4. Для каждой строки, начинающейся с `|`:
   - разрезать по неэкранированному пайпу: `re.split(r"(?<!\\)\|", line.strip().strip("|"))`;
   - пропустить заголовок (`ID` / `:---`) и строки с `< 5` ячейками;
   - очистить ячейки (включая замену `\|` на `|` только для отображения/анализа, не теряя ссылку);
   - проверить, что колонка `Задача погашения` (индекс 4) содержит любой `task_id` из `task_ids` как целое слово (`\b{re.escape(tid)}\b`, `re.IGNORECASE`).
5. Вернуть список словарей с ключами `id`, `priority`, `module`, `description`, `resolved_by`, `date` (если 6-я колонка есть).

## 4. План верификации (Verification Plan)
- [x] Сборка: `python -m py_compile scripts/kb_release.py` (Exit code 0)
- [x] Автотесты: `python -m unittest tests/test_kb_release.py` (30/30 OK)
- [x] Регрессия: `python scripts/run_tests_sandbox.py` (274/274 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Таблица артефактов содержит 4 колонки с «Назначение» (и empty-fallback сохранён) | `TestKbRelease.test_format_artifacts_markdown_table` | [x] |
| Автоопределение назначения для `install.py`/архивов и переопределение через `--artifact-purpose` | `TestKbRelease.test_artifact_purpose_inference_and_cli_override` | [x] |
| `collect_resolved_debt()` парсит `Resolved Debt` с экранированными `\|`, фильтрует по `task_ids` и безопасно обрабатывает отсутствие файла | `TestKbRelease.test_collect_resolved_debt_and_escaped_pipes` | [x] |
| `find_phase_artifacts()` возвращает ключ `debt` с погашенным техдолгом текущей фазы | `TestKbRelease.test_find_phase_artifacts_includes_debt` | [x] |
| `generate_release_markdown()` пишет `purpose:` в YAML frontmatter артефактов | `TestKbRelease.test_generate_release_markdown` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код написан строго по ТЗ без заглушек и без изменения раскладки `generate_release_markdown()` / `generate_public_release_notes()` (скоуп `TASK-125`).
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
