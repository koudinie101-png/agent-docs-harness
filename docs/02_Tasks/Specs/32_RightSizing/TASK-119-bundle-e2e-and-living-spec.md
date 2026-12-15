---
id: TASK-119
title: "Сборка монолита install.py, E2E тесты доставки и актуализация Living Spec"
status: in-progress
type: task
phase: 32
track: standard
component:
  - installer
  - tests
  - docs
parent_plan: "[[../../Plans/PLAN-029-right-sizing-and-spec-quality-gate|PLAN-029]]"
depends_on:
  - "TASK-116"
  - "TASK-117"
  - "TASK-118"
created: 2026-12-15
updated: 2026-12-15
tags:
  - task/spec
  - phase32
  - installer
  - e2e
  - living-spec
  - tests
  - right-sizing
  - spec-quality
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-119 — Сборка монолита install.py, E2E тесты доставки и актуализация Living Spec

> **ID:** TASK-119 | **Статус:** В работе (In Progress) | **Фаза:** 32 | **Трек:** Standard  
> **План:** [[../../Plans/PLAN-029-right-sizing-and-spec-quality-gate|PLAN-029: Right-Sizing процесса и Spec Quality Gate]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]] | **Исследование:** [[../../../04_Research/RESEARCH-031-wave-2-quality-and-evidence-architecture|RESEARCH-031]]  
> **Зависимости:** [[TASK-116-right-sizing-matrix-and-kb020|TASK-116]], [[TASK-117-spec-quality-gate-and-kb016|TASK-117]], [[TASK-118-skills-behavior-and-rules-corpus|TASK-118]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)

- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFY]`/`[NEW]`/`[DELETE]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

---

## 1. Цель задачи

Завершить Фазу 32 (**Right-Sizing процесса и Spec Quality Gate**): доставить реализованные в `TASK-116`–`TASK-118` изменения (поле `track`, правило `KB-020`, маркеры `[NEEDS CLARIFICATION]` и правило `KB-016`, обновлённые скиллы и корпус правил `rules/AGENTS_CORE.md`) потребителям через пересобранный монолитный инсталлятор, подтвердить поставку сквозными E2E-тестами установки и обновления и синхронизировать Living Spec (`SPEC.md`, `README.md`).

**Границы задачи:** функциональность линтера, шаблонов и скиллов уже реализована в `TASK-116`–`TASK-118` и в этой задаче не меняется. Работа ограничена пересборкой бандла, тестами поставки и актуализацией документации.

---

## 2. Затрагиваемые файлы и скоуп символов

* `[MODIFY]` `install.py`:
  - `EMBEDDED_ASSETS_B64` — пересборка встроенной полезной нагрузки через `python scripts/build_installer.py`; встроенные копии исходников должны побайтово совпадать с репозиторием.
* `[MODIFY]` `dist/install.py`:
  - `EMBEDDED_ASSETS_B64` — зеркальная копия сборки, байт-в-байт идентичная `install.py`.
* `[MODIFY]` `tests/test_installer.py`:
  - `TestInstallerBundle.test_16_high_snr_static_corpus_benchmarks()` — актуализация комментария бюджета (упоминание Фазы 32) без изменения лимита `<= 210000` байт.
  - `TestInstallerBundle.test_40_right_sizing_and_spec_quality_delivery()` — новый E2E-тест поставки Right-Sizing и Spec Quality Gate (установка, работа установленного линтера, обновление `--update`).
* `[MODIFY]` `SPEC.md`:
  - Подраздел 2.3 (`scripts/kb_lint.py`) — описание правила `KB-016` (Spec Quality Guard) и уточнение статуса `KB-020`.
  - Подраздел 2.4 (дисциплина Modes) — фиксация матрицы Right-Sizing и Spec Quality Gate в описании Режима 2.
  - Раздел 4 («Дорожная карта и эволюция проекта») — запись о Фазе 32.
  - Поле `updated` в YAML frontmatter — актуализация даты.
* `[MODIFY]` `README.md`:
  - Раздел «Autonomous Knowledge Base Linter…» — актуализация перечня правил до `KB-001`…`KB-020`, описание `KB-016` и `KB-020`.
  - Таблица скиллов — уточнение поведения `/kb-plan`, `/kb-task`, `/kb-implement` (трек Right-Sizing и защита от открытых маркеров).
  - Раздел о Right-Sizing и маркерах `[NEEDS CLARIFICATION]` (новый подраздел или дополнение существующего).
* `[MODIFY]` `docs/02_Tasks/Kanban.md`:
  - Карточка `TASK-119` — перемещение в `Done` с датой закрытия при завершении.
* `[MODIFY]` `docs/02_Tasks/Roadmap.md`:
  - Строка `TASK-119` Фазы 32 — отметка `[x]` при завершении.
* `[MODIFY]` `docs/Devlog.md`:
  - Запись о завершении `TASK-119` и Фазы 32.

---

## 3. Детали реализации

### 3.1. Пересборка монолита и контракт свежести

Команда сборки: `python scripts/build_installer.py` (Exit code 0). Скрипт пересобирает `EMBEDDED_ASSETS_B64` в `install.py` и зеркалирует результат в `dist/install.py`.

После сборки должны выполняться условия:
1. `install.py` и `dist/install.py` байт-в-байт одинаковы.
2. Размер `install.py` не превышает `210000` байт (лимит `test_16`). До сборки — `196000` байт.
3. Встроенная копия каждого исходника побайтово совпадает с файлом репозитория. Обязательный минимум для проверки (текущие STALE-позиции): `scripts/kb_lint.py`, `rules/AGENTS_CORE.md`, `.agents/skills/kb-plan/SKILL.md`, `.agents/skills/kb-task/SKILL.md`, `.agents/skills/kb-implement/SKILL.md`, `templates/TEMPLATE_TASK.md`, `templates/TEMPLATE_PLAN.md`, `templates/TEMPLATE_TASK_MICRO.md`.
4. Если пересборка превышает `210000` байт, бюджет не повышается: сокращаются только комментарии/формулировки в изменённых в Фазе 32 шаблонах и скиллах без изменения поведения и с сохранением паритета `docs/00_Templates/` ↔ `templates/`.

### 3.2. Бюджеты `tests/test_installer.py`

В `test_16_high_snr_static_corpus_benchmarks()` сохраняются все текущие пороги (`total_skills_size <= 33000`, `total_templates_size <= 35000`, `TEMPLATE_ONBOARDING.md <= 5000`, `kb-onboard/SKILL.md <= 3000`, `install.py <= 210000`). Обновляется только комментарий-обоснование бюджета: добавляется упоминание Фазы 32 (Right-Sizing, `KB-016`, `KB-020`). Фактический размер `install.py` после сборки фиксируется в отчёте верификации/Devlog.

### 3.3. E2E-тест поставки `test_40_right_sizing_and_spec_quality_delivery`

Метод `TestInstallerBundle.test_40_right_sizing_and_spec_quality_delivery()` строится по образцу `test_38`/`test_39` (изолированный `tempfile.TemporaryDirectory()`, проект `RightSizingApp`, `install.install_harness(...)`).

Сценарий 1 — чистая установка:
1. `install.install_harness(target_dir=target, project_name="RightSizingApp", stack_key="python", agent_choice="all", git_choice="none", force=True)`.
2. Шаблоны поставлены с полем `track`: `docs/00_Templates/TEMPLATE_TASK.md` и `TEMPLATE_PLAN.md` содержат `track: standard`, `TEMPLATE_TASK_MICRO.md` содержит `track: micro`.
3. Сгенерированный `AGENTS.md` содержит правила `Right-Sizing Matrix` и `Spec Quality Gate`.
4. Развёрнутые скиллы `.agents/skills/kb-plan/SKILL.md`, `kb-task/SKILL.md`, `kb-implement/SKILL.md` несут новое поведение: `kb-task` — `track: standard` и `NEEDS CLARIFICATION`, `kb-plan` — `Right-Sizing`/`track`, `kb-implement` — `KB-016` (блокирующий префлайт).
5. Установленный `scripts/kb_lint.py` исполняется в целевом каталоге:
   - фикстура спецификации со статусом `done` и неразрешённым маркером в теле (вне inline-кода) → запуск `--format json` возвращает Exit code 1 и находку `rule_id == "KB-016"`;
   - фикстура задачи со статусом `planned`, тегом `architecture` и без `parent_plan` (и без маркеров) → запуск `--format json` содержит находку `rule_id == "KB-020"`.
   Фикстуры создаются и удаляются так, чтобы не влиять на соседний прогон линтера.

Сценарий 2 — обновление существующего проекта:
6. Удалить (или заменить устаревшим содержимым) развёрнутые `docs/00_Templates/TEMPLATE_TASK.md` и `.agents/skills/kb-task/SKILL.md`.
7. Выполнить `subprocess.run([sys.executable, str(REPO_ROOT / "install.py"), "--update", "--target-dir", str(target)], ...)` и проверить Exit code 0.
8. Проверить, что после обновления `TEMPLATE_TASK.md` снова содержит `track: standard`, а `kb-task/SKILL.md` — маркер `NEEDS CLARIFICATION`.

### 3.4. Актуализация Living Spec

* **`SPEC.md`:**
  - В описании `scripts/kb_lint.py` (подраздел 2.3) зафиксировать правило `KB-016` (Spec Quality Guard): скан маркеров `[NEEDS CLARIFICATION]` в `Specs/` и `Bugs/`; статус `planned` → WARN, статусы `in-progress`/`done` → ERROR (Exit code 1); инлайн-код, блоки кода и HTML-комментарии игнорируются.
  - В разделе дисциплины режимов (2.4, Режим 2) добавить матрицу Right-Sizing (`micro / standard / deep`, поле `track`, `KB-020` для deep-рисков) и Spec Quality Gate (запрет догадок, маркер `[NEEDS CLARIFICATION]`, блокировка `KB-016`).
  - В раздел 4 добавить строку «Фаза 32: Right-Sizing процесса и Spec Quality Gate (P1)» с перечнем: матрица треков и поле `track`, `KB-020` (WARN), маркеры `[NEEDS CLARIFICATION]` и `KB-016` (WARN → ERROR), интеграция в скиллы и `rules/AGENTS_CORE.md`, поставка через монолит `install.py`.
* **`README.md`:**
  - Заменить устаревшее `KB-001`…`KB-015` на `KB-001`…`KB-020`; описать `KB-016` (Spec Quality Guard: `planned` → WARN, `in-progress`/`done` → ERROR) и `KB-020` (Deep-Risk Tag Guard: неблокирующий WARN при тегах `architecture`, `security`, `migration`, `public-api` без `parent_plan`/`research_basis`).
  - В таблице скиллов обновить строки `/kb-plan`, `/kb-task`, `/kb-implement` (Right-Sizing, поле `track`, маркеры `[NEEDS CLARIFICATION]` и блокирующий префлайт `KB-016`).
  - Добавить компактный раздел «Right-Sizing Matrix & Spec Quality Gate»: три трека (`micro`, `standard`, `deep`), поле `track`, маркер `[NEEDS CLARIFICATION: <вопрос>]` и запрет догадок при составлении ТЗ.

---

## 4. План верификации (Verification Plan)

- [ ] **Сборка монолита:**
  ```bash
  python scripts/build_installer.py
  ```
  *Ожидаемый результат:* Exit code 0; `install.py` и `dist/install.py` идентичны, размер `<= 210000` байт.
- [ ] **Свежесть встроенных исходников:** встроенные копии `scripts/kb_lint.py`, `rules/AGENTS_CORE.md`, скиллов `kb-plan`/`kb-task`/`kb-implement` и шаблонов `TEMPLATE_TASK.md`/`TEMPLATE_PLAN.md`/`TEMPLATE_TASK_MICRO.md` побайтово равны файлам репозитория (снимает все STALE-позиции).
- [ ] **Тесты инсталлятора:**
  ```bash
  python -m unittest tests/test_installer.py
  ```
  *Ожидаемый результат:* 100% pass, включая `test_16`, `test_36`, `test_37`, `test_39`, `test_40`.
- [ ] **Модульные тесты линтера:**
  ```bash
  python -m unittest tests/test_kb_lint.py
  ```
  *Ожидаемый результат:* 100% pass, включая тесты `KB-016` и `KB-020`.
- [ ] **Паритет шаблонов и правила:**
  ```bash
  python -m unittest tests/test_template_parity.py
  python -m unittest tests/test_rules_consistency.py
  python scripts/gen_rules.py --check
  ```
  *Ожидаемый результат:* Exit code 0 по всем командам.
- [ ] **Аудит базы знаний:**
  ```bash
  python scripts/kb_lint.py --path docs
  ```
  *Ожидаемый результат:* Exit code 0, 0 ошибок.
- [ ] **Навигация:**
  ```bash
  python scripts/kb_state.py status
  ```
  *Ожидаемый результат:* команда выполняется с Exit code 0 и отражает статус Фазы 32.

---

## 5. Критерии готовности (DoD)

- [ ] Монолит `install.py` и `dist/install.py` пересобраны, байт-в-байт идентичны, размер `<= 210000` байт, все встроенные исходники свежие.
- [ ] `tests/test_installer.py` дополнен E2E-тестом `test_40_right_sizing_and_spec_quality_delivery` (установка, работа установленного линтера `KB-016`/`KB-020`, обновление `--update`) и все тесты инсталлятора проходят.
- [ ] Комментарий бюджета в `test_16` актуализирован, пороги не изменены.
- [ ] `SPEC.md` и `README.md` синхронизированы с фактическим контрактом Фазы 32 (Living Spec Invariant).
- [ ] Все команды Плана верификации выполнены с Exit code 0.
- [ ] Статус задачи обновлён в ТЗ (`Выполнено`), Канбане (`Done`) и Дорожной карте (`[x]`); запись добавлена в `docs/Devlog.md`.
