---
id: TASK-125
title: "Двухуровневые генераторы generate_release_markdown() и generate_public_release_notes()"
status: done
type: task
phase: 34
track: standard
component:
  - kb-release
parent_plan: "[[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]]"
depends_on:
  - TASK-124
created: 2026-12-19
updated: 2026-12-19
tags:
  - task/spec
  - phase34
  - wave-2
  - release-notes
  - user-centric
  - plain-language
  - high-snr
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python -m py_compile scripts/kb_release.py -> Exit 0"
    - "python -m unittest tests/test_kb_release.py -v -> 30/30 OK"
    - "python scripts/run_tests_sandbox.py -> 274/274 OK"
    - "git diff --name-status matches TASK-125 scope: scripts/kb_release.py, tests/test_kb_release.py"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-125 — Двухуровневые генераторы релизных записок (`kb_release.py`)

> **ID:** TASK-125 | **Статус:** Выполнено | **Трек:** `standard` | **Зависит от:** [[TASK-124-debt-collector-and-artifact-purpose|TASK-124]]  
> **План:** [[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], [[../../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]], [[../../../03_Decisions_ADR/ADR-0033-plain-language-contract|ADR-0033]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Перевести оба генератора в `scripts/kb_release.py` (`generate_release_markdown()` и `generate_public_release_notes()`) на двухуровневый стандарт [[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], согласованный с [[../../../00_Templates/TEMPLATE_RELEASE|TEMPLATE_RELEASE.md]]:
1. **Открытый слой (User-Facing):** понятное резюме, `### ✨ Главные новшества`, `### 🛠️ Исправления и повышение стабильности` без сырых идентификаторов (`TASK-XXX`, `BUG-XXX`) и викиссылок, таблица загрузок с колонкой «Назначение» (из `TASK-124`) и блок быстрого старта.
2. **Свернутый слой (`<details><summary>`):** полный технический журнал (`TASK-XXX`, `BUG-XXX`, `DEBT-XXX`, команды проверки SHA-256). В **внутреннем** `RELEASE-vX.Y.Z.md` внутри спойлера дополнительно включаются фазовые `ADR-XXXX` и чеклист приёмки (DoD); в **публичном** `dist/RELEASE_NOTES.md` блок ADR строго исключён (совместимость с [[../../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]]).
3. Сохранить совместимость `extract_release_meta_from_doc()` (`BUG-001`) как со старыми релизными документами, так и с новым форматом без отдельного заголовка `Executive Summary`.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `scripts/kb_release.py`:
  - `collect_fixed_bugs(...)` — добавить необязательный ключ `"user_impact"` из frontmatter `user_impact` (если присутствует).
  - `find_phase_artifacts(...)` — добавить необязательный ключ `"user_summary"` из frontmatter `user_summary` (или `release_note`) в элементы `result["tasks"]`.
  - `format_user_facing_text(item: Dict[str, str], kind: str) -> str` — новая функция: возвращает `user_summary`/`release_note` (для `"task"`) или `user_impact` (для `"bug"`), иначе очищает `title` от викиссылок `[[...|label]]`, префиксов `TASK-\d+\s*[:—-]\s*` / `BUG-\d+\s*[:—-]\s*` / `Fast-Track\s*[:—-]\s*` и лишних пробелов.
  - `extract_release_meta_from_doc(doc_path: Path) -> Dict[str, Any]` — сохранить разбор старой секции `## ... Executive Summary` и добавить fallback для нового двухуровневого формата (первый непустой абзац после мета-блока `>` до первого `---` или `###`).
  - `generate_release_markdown(...)` — перестроить тело документа по `TEMPLATE_RELEASE.md` / `ADR-0034`: открытая часть (резюме, `### ✨ Главные новшества`, `### 🛠️ Исправления и повышение стабильности`, `### 📦 Загрузки и контрольные суммы (SHA-256)`) и `<details><summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>` с подсекциями задач, дефектов, ADR текущей фазы, погашенного техдолга (`phase_data.get("debt")`), проверки SHA-256 и чеклиста DoD.
  - `generate_public_release_notes(...)` — перестроить тело `dist/RELEASE_NOTES.md`: заголовок `# 🚀 Release {tag} — ...`, открытая часть (резюме, новшества без сырых ID, исправления без сырых ID, `### 📦 Загрузки и контрольные суммы (SHA-256)`, `### ⚡ Быстрый старт / Обновление` с сохранением логики `BUG-002`), `<details><summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>` (задачи, дефекты, `DEBT-XXX`, проверка SHA-256 — **строго без ADR**), и `**Полный список изменений (Full Changelog):** {diff_url}` внизу (`BUG-004`).
* `[MODIFIED]` `tests/test_kb_release.py`:
  - `TestKbRelease.test_generate_public_release_notes` — обновить проверки заголовков и расположения ссылок `[TASK-025]` / `[BUG-002]` под новый двухуровневый формат (внутри `<details>`), чтобы зелёный прогон сохранился уже на шаге `TASK-125`. Расширенные контрактные тесты и тест `kb_lint` (H1) остаются в `TASK-126`.

## 3. Детали реализации

### 3.1. Очистка открытой части `format_user_facing_text(item, kind)`
```python
def format_user_facing_text(item: Dict[str, str], kind: str) -> str:
    raw = ""
    if kind == "task":
        raw = (item.get("user_summary") or item.get("release_note") or "").strip()
    elif kind == "bug":
        raw = (item.get("user_impact") or "").strip()
    if not raw:
        raw = (item.get("title") or item.get("id") or "").strip()
    # [[path|label]] -> label, [[label]] -> label
    raw = re.sub(r"!?\[\[[^\|\]]+\|([^\]]+)\]\]", r"\1", raw)
    raw = re.sub(r"!?\[\[([^\]]+)\]\]", r"\1", raw)
    # Strip raw ID prefixes like 'TASK-123:', 'BUG-013 —', 'Fast-Track:'
    raw = re.sub(r"^(?:(?:TASK|BUG)-\d+\s*[:—-]\s*|Fast-Track\s*[:—-]\s*)+", "", raw, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", raw).strip().rstrip(".")
```
Для задач с `type == "fast-track"` используется иконка `⚡`, для остальных — `🌟` (в точности как в `TEMPLATE_RELEASE.md`).
Для открытой части `features` и `bugs` ID задачи/бага **не добавляются** (они живут только внутри `<details>`).

### 3.2. Структура внутреннего `RELEASE-vX.Y.Z.md`
1. YAML frontmatter — без изменений по сравнению с `TASK-124` (включая `purpose:` в `artifacts:`).
2. Заголовок `# 🚀 {title_str}` и компактный meta-блок (`Версия`, `Фаза`/`Фазы`, `Дата`, `Режим`, `Tag`, `Дорожная карта`, `GitHub Notes`).
3. Абзац резюме `doc_summary` (сразу под meta-блоком, совместим с обновлённым `extract_release_meta_from_doc()`).
4. `### ✨ Главные новшества` — очищенный список через `format_user_facing_text(t, "task")`.
5. `### 🛠️ Исправления и повышение стабильности` — очищенный список через `format_user_facing_text(b, "bug")` либо строка о том, что критических дефектов не зафиксировано.
6. `### 📦 Загрузки и контрольные суммы (SHA-256)` — `format_artifacts_markdown_table(artifacts)`.
7. `<details><summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>`:
   - `#### 📋 Спецификации и задачи` — `- [[link|id]]: title.`
   - `#### 🐛 Исправленные дефекты` — `- [[link|id]]: title.`
   - `#### 🏛️ Архитектурные решения (ADR)` — `- [[link|id]]: title.`
   - `#### 💳 Погашенный технический долг` — `- [[../TechDebt|DEBT-XXX]]: description (resolved_by).` (если `phase_data.get("debt")` не пуст, иначе `- Погашенного технического долга в рамках фазы не зафиксировано.`).
   - `#### 🔍 Проверка целостности артефактов` — `verify_snippet`.
   - `#### 📋 Чеклист верификации и приемки релиза (DoD)`.
   - `</details>`.

### 3.3. Структура публичного `dist/RELEASE_NOTES.md`
1. Без YAML frontmatter (`# 🚀 Release {tag} — ...`).
2. Абзац резюме `doc_summary` (в `> 💡 **Executive Summary:** ...` — сохраняем явную читаемость).
3. `### ✨ Главные новшества` — очищенный список (без `TASK-XXX` и ссылок).
4. `### 🛠️ Исправления и повышение стабильности` — очищенный список (без `BUG-XXX` и ссылок).
5. `### 📦 Загрузки и контрольные суммы (SHA-256)` — `format_artifacts_markdown_table(artifacts)`.
6. `### ⚡ Быстрый старт / Обновление` — прежняя адаптивная логика (`quick_install` / `is_harness_repo` / `artifacts + clean_repo_url`, `BUG-002`).
7. `<details><summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>`:
   - `#### 📋 Спецификации и задачи` — сконвертированные через `convert_wikilinks_to_github_markdown()`.
   - `#### 🐛 Исправленные дефекты` — сконвертированные через `convert_wikilinks_to_github_markdown()`.
   - `#### 💳 Погашенный технический долг` — без сырых викиссылок (если `debt` не пуст).
   - `#### 🔍 Проверка целостности артефактов` — PowerShell + Bash команды (если есть артефакты).
   - `</details>`
   - **Строго без** секции `Архитектурные решения (ADR)` и без `ADR-XXXX` (`ADR-0017`).
8. Внизу вне спойлера: `**Полный список изменений (Full Changelog):** {diff_url}` (`BUG-004`).

### 3.4. Обновление `extract_release_meta_from_doc()`
Сначала выполняется прежний поиск секции `Executive Summary`. Если не совпало — ищется первый непустой абзац после последнего blockquote `>` в шапке документа до первого разделителя `---` (игнорируя HTML-комментарии `<!-- ... -->` и заголовки `#`). Это сохраняет 100% совместимость со старыми и новыми файлами `RELEASE-v*.md` (`BUG-001`).

## 4. План верификации (Verification Plan)
- [x] Сборка: `python -m py_compile scripts/kb_release.py` (Exit code 0)
- [x] Автотесты: `python -m unittest tests/test_kb_release.py -v` (30/30 OK)
- [x] Регрессия: `python scripts/run_tests_sandbox.py` (274/274 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Открытая часть `RELEASE-vX.Y.Z.md` и `dist/RELEASE_NOTES.md` не содержит сырых ID, а `<details>` содержит полный журнал (ADR только во внутреннем документе) | `TestKbRelease.test_generate_public_release_notes` + `TestKbRelease.test_generate_release_markdown` | [x] |
| `dist/RELEASE_NOTES.md` по-прежнему строго исключает ADR (включая спойлер `<details>`) | `TestKbRelease.test_generate_public_release_notes_excludes_adrs` | [x] |
| Регрессии `BUG-001`, `BUG-002`, `BUG-004` и санитизация PAT проходят на новом формате | `TestKbRelease.test_ci_mode_infers_phase_and_summary_from_existing_release_doc`, `test_generate_public_release_notes_regression_bug_002`, `test_generate_public_release_notes_regression_bug_004`, `test_regression_remote_credentials_not_leaked_into_release_outputs` | [x] |
| Весь тестовый пакет репозитория проходит без регрессий | `python scripts/run_tests_sandbox.py` | [x] |

## 5. Критерии готовности (DoD)
- [x] Код реализован строго по ТЗ без заглушек.
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки, статус обновлён в ТЗ (`done`), Канбане (`Done`) и Дорожной карте (`[x]`).
- [x] Запись добавлена в `Devlog.md`.
