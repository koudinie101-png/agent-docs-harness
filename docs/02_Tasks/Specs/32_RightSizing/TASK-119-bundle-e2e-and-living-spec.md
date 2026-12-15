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
  - skills
  - rules
  - templates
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

**Положение в плане работ:** `TASK-119` выполняет доставку Фазы 32 в рамках Фазы 32, несмотря на то что [[../../../04_Research/RESEARCH-031-wave-2-quality-and-evidence-architecture|RESEARCH-031]] §6 относит сборку бандла и E2E к Фазе 34. Это осознанное уточнение, уже поддержанное `PLAN-029` и `Roadmap`. Остальные гейты Волны 2 (`KB-017`–`KB-019`, ревью, дельта-спеки, релизные заметки) остаются в Фазах 33–34 и в эту задачу не входят.

**Границы задачи:**
- В задачу входят:
  * пересборка монолитного бандла, E2E-тесты доставки и синхронизация Living Spec;
  * редакционное сокращение текста скиллов Фазы 32 для соблюдения существующего бюджета `test_16` без изменения их поведения;
  * приведение формулировок `KB-020` в корпусе правил, скиллах и онбординге к фактическому контракту §3.3;
  * поставка обновлённого шаблона онбординга новым установкам.
- Изменение логики `scripts/kb_lint.py` и логики `install.py` (кроме пересборки встроенного payload через `scripts/build_installer.py`) запрещено. Редакционное сокращение текста и синхронизация документации разрешены.

---

## 2. Затрагиваемые файлы и скоуп символов

* `[MODIFY]` `install.py`:
  - `EMBEDDED_ASSETS_B64` — пересборка встроенной полезной нагрузки через `python scripts/build_installer.py`; встроенные копии исходников должны побайтово совпадать с репозиторием.
* `[MODIFY]` `dist/install.py`:
  - `EMBEDDED_ASSETS_B64` — зеркальная копия сборки, байт-в-байт идентичная `install.py`.
* `[MODIFY]` `tests/test_installer.py`:
  - `TestAgentDocsHarness.test_16_high_snr_static_corpus_benchmarks()` — актуализация комментария бюджета (упоминание Фазы 32, `KB-016` и `KB-020`) без изменения порогов.
  - `TestAgentDocsHarness.test_40_right_sizing_and_spec_quality_delivery()` — новый E2E-тест поставки Right-Sizing и Spec Quality Gate (установка, работа установленного линтера, обновление `--update`).
* `[MODIFY]` `.agents/skills/kb-plan/SKILL.md`:
  - только редакционное сокращение комментариев и формулировок; поведение, названия маркеров и ключевые фразы, проверяемые тестами, не меняются.
* `[MODIFY]` `.agents/skills/kb-task/SKILL.md`:
  - только редакционное сокращение комментариев и формулировок; поведение, названия маркеров и ключевые фразы, проверяемые тестами, не меняются.
* `[MODIFY]` `.agents/skills/kb-implement/SKILL.md`:
  - только редакционное сокращение комментариев и формулировок; поведение, названия маркеров и ключевые фразы, проверяемые тестами, не меняются.
* `[MODIFY]` `rules/AGENTS_CORE.md`:
  - все три блока `RIGHT-SIZING` (`client-agents`, `adapters`, `harness-agents`) — приведение к каноническому контракту `KB-020` из §3.3.
* `[MODIFY]` `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`:
  - только перегенерация через `python scripts/gen_rules.py` и рендер адаптеров из обновлённого `rules/AGENTS_CORE.md`; вручную эти файлы не правятся.
* `[MODIFY]` `tests/fixtures/rules/*.txt`:
  - синхронизация golden-фикстур с обновлёнными блоками `RIGHT-SIZING` в `rules/AGENTS_CORE.md` (чтобы `test_rules_golden.py` оставался зелёным).
* `[MODIFY]` `SPEC.md`:
  - Подраздел 2.3 (`scripts/kb_lint.py`) — описание канонических контрактов `KB-016` и `KB-020`, статус зарезервированных `KB-017`–`KB-019`.
  - Подраздел 2.4 (дисциплина Modes) — фиксация матрицы Right-Sizing и Spec Quality Gate в описании Режима 2.
  - Раздел 4 («Дорожная карта и эволюция проекта») — запись о Фазе 32.
  - Поле `updated` в YAML frontmatter — актуализация даты.
* `[MODIFY]` `README.md`:
  - Раздел «Autonomous Knowledge Base Linter…» — перечень `KB-001`…`KB-020` с явной пометкой `KB-017`–`KB-019` как зарезервированных и описанием активных `KB-016` и `KB-020` по контракту.
  - Таблица скиллов — уточнение поведения `/kb-plan`, `/kb-task`, `/kb-implement` (трек Right-Sizing и защита от открытых маркеров).
  - Компактный раздел «Right-Sizing Matrix & Spec Quality Gate».
* `[MODIFY]` `docs/Onboarding.md`:
  - описание `KB-016` и `KB-020` приведено к каноническому контракту, включая статус `fixed` и ignored-статусы.
* `[MODIFY]` `docs/00_Templates/TEMPLATE_ONBOARDING.md` и `templates/TEMPLATE_ONBOARDING.md`:
  - компактный раздел о трёх треках, поле `track`, маркере `[NEEDS CLARIFICATION]`, `KB-016` и `KB-020`; обе копии идентичны, паритет обязателен.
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

До пересборки: все 8 перечисленных ниже встроенных исходников устарели; `install.py` и `dist/install.py` идентичны и занимают по 196000 байт. После пересборки `install.py` получается примерно 195 КБ, то есть лимит 210000 байт не нарушается.

После сборки должны выполняться условия:
1. `install.py` и `dist/install.py` байт-в-байт одинаковы.
2. Размер `install.py` не превышает `210000` байт (лимит `test_16`).
3. Встроенная копия каждого исходника побайтово совпадает с файлом репозитория. Обязательный минимум для проверки (текущие STALE-позиции): `scripts/kb_lint.py`, `rules/AGENTS_CORE.md`, `.agents/skills/kb-plan/SKILL.md`, `.agents/skills/kb-task/SKILL.md`, `.agents/skills/kb-implement/SKILL.md`, `templates/TEMPLATE_TASK.md`, `templates/TEMPLATE_PLAN.md`, `templates/TEMPLATE_TASK_MICRO.md`, `templates/TEMPLATE_ONBOARDING.md`.
4. Если пересборка превышает `210000` байт, бюджет не повышается: сокращаются только комментарии/формулировки в изменённых в Фазе 32 шаблонах и скиллах без изменения поведения и с сохранением паритета `docs/00_Templates/` ↔ `templates/`.

### 3.2. Бюджеты `tests/test_installer.py`

- Пороги `test_16` не повышаются: `total_skills_size <= 33000`, `total_templates_size <= 35000`, `TEMPLATE_ONBOARDING.md <= 5000`, `kb-onboard/SKILL.md <= 3000`, `install.py <= 210000`.
- Текущая сумма всех 12 файлов скиллов в нормализованных байтах (UTF-8, LF) — 33283 байта при лимите 33000. Сейчас `test_16` проходит только из-за устаревшего бандла; после пересборки он упадёт. Поэтому в рамках задачи обязательно редакционно сократить суммарный текст скиллов Фазы 32 минимум на 283 байта (рекомендуемый запас — не менее 500 байт) так, чтобы после пересборки `test_16` проходил. Поведение скиллов не меняется.
- Текущий размер `TEMPLATE_ONBOARDING.md` — 4244 байта при лимите 5000; сумма шаблонов — 33910 при лимите 35000. Если компактный раздел в `TEMPLATE_ONBOARDING.md` не помещается в лимиты 5000/35000, сокращать формулировки в шаблоне, а не повышать лимиты.
- В `test_16` меняется только комментарий-обоснование: добавляется упоминание Фазы 32, `KB-016` и `KB-020`. Пороги не меняются.
- `test_16` должен проходить именно после пересборки `install.py`, а не на старом встроенном бандле.

### 3.3. Канонические контракты KB-016 и KB-020

**KB-016 (Spec Quality Guard):**
- Сканируются `docs/02_Tasks/Specs/**/*.md` и `docs/02_Tasks/Bugs/**/*.md`, кроме файлов `TEMPLATE_*`.
- Маркер `[NEEDS CLARIFICATION...]` ищется в теле файла (frontmatter маскируется) вне inline-кода, блоков кода в тройных обратных кавычках и HTML-комментариев.
- Для `status: in-progress`, `done`, `fixed` маркер даёт ERROR и Exit code 1.
- Для `status: planned`, а также `draft`, `proposed` и отсутствующего статуса маркер даёт WARN.
- Для `status: cancelled` и `rejected` файл не проверяется.
- ERROR правила `KB-016` блокирует `/kb-implement` и завершение задачи.

**KB-020 (Deep-Risk Tag Guard):**
- Deep-теги: `architecture`, `security`, `migration`, `public-api` во frontmatter `tags`.
- Для задачи в `Specs/`: deep-тег плюс отсутствующий или пустой `parent_plan` (включая `none`, `null`, `[]`) → WARN.
- Для плана в `Plans/`: deep-тег плюс отсутствующий/пустой `research_basis` или `research_basis: none` без `basis_note` → WARN.
- Планы с `phase < 24` не проверяются (legacy-исключение).
- `KB-020` неблокирующий: WARN, Exit code 0.
- У задачи `KB-020` не проверяет `research_basis`; у плана `KB-020` не проверяет `parent_plan`.

Этот контракт является SSOT для `SPEC.md`, `README.md`, `docs/Onboarding.md`, шаблона онбординга и `rules/AGENTS_CORE.md`.

### 3.4. E2E-тест поставки `test_40_right_sizing_and_spec_quality_delivery`

Метод `TestAgentDocsHarness.test_40_right_sizing_and_spec_quality_delivery()` строится по образцу `test_38`/`test_39` (изолированный `tempfile.TemporaryDirectory()`, проект `RightSizingApp`, `install.install_harness(...)`).

Сценарий 1 — чистая установка:
1. `install.install_harness(target_dir=target, project_name="RightSizingApp", stack_key="python", agent_choice="all", git_choice="none", force=True)`.
2. Шаблоны поставлены с полем `track`: `docs/00_Templates/TEMPLATE_TASK.md` и `TEMPLATE_PLAN.md` содержат `track: standard`, `TEMPLATE_TASK_MICRO.md` содержит `track: micro`.
3. Сгенерированный `AGENTS.md` содержит правила `Right-Sizing Matrix` и `Spec Quality Gate`.
4. Развёрнутые скиллы `.agents/skills/kb-plan/SKILL.md`, `kb-task/SKILL.md`, `kb-implement/SKILL.md` несут новое поведение: `kb-task` — `track: standard` и `NEEDS CLARIFICATION`, `kb-plan` — `Right-Sizing`/`track`, `kb-implement` — `KB-016` (блокирующий префлайт).
5. Файл `docs/Onboarding.md` нового проекта создан из шаблона и содержит компактное описание Right-Sizing и Spec Quality Gate (например, `Right-Sizing` и `NEEDS CLARIFICATION`).
6. Установленный линтер запускается как `subprocess.run([sys.executable, str(kb_lint_path), "--path", "docs", "--format", "json"], cwd=target, ...)`:
   - для `KB-016` — фикстура спецификации со статусом `done` и неразрешённым маркером вне inline-кода: Exit code 1 и находка `rule_id == "KB-016"`;
   - для `KB-020` проверяются обе ветки:
     * задача `planned` с deep-тегом без `parent_plan` → находка `KB-020`;
     * план с `phase >= 24`, deep-тегом и без `research_basis` → находка `KB-020`;
     * план с `research_basis: none` и заполненным `basis_note` → находки `KB-020` нет.
7. Фикстуры создаются и удаляются так, чтобы не влиять на соседние проверки; предпочтительно создавать их в изолированном временном проекте теста.

Сценарий 2 — обновление существующего проекта:
8. Удалить (или заменить устаревшим содержимым) развёрнутые `docs/00_Templates/TEMPLATE_TASK.md`, `.agents/skills/kb-task/SKILL.md` и `docs/00_Templates/TEMPLATE_ONBOARDING.md`.
9. Выполнить `subprocess.run([sys.executable, str(REPO_ROOT / "install.py"), "--update", "--target-dir", str(target)], ...)` и проверить Exit code 0.
10. Проверить, что после обновления восстановлен `TEMPLATE_TASK.md` (содержит `track: standard`), восстановлен `kb-task/SKILL.md` (содержит `NEEDS CLARIFICATION`) и обновлён `docs/00_Templates/TEMPLATE_ONBOARDING.md` (содержит раздел о Right-Sizing и Spec Quality Gate).
11. Зафиксировать, что существующий `docs/Onboarding.md` при `--update` не перезаписывается (это защита пользовательского документа); для новых установок используется обновлённый шаблон. Не требовать перезаписи существующего `docs/Onboarding.md`.

### 3.5. Актуализация Living Spec

* **`SPEC.md`:**
  - В описании `scripts/kb_lint.py` (подраздел 2.3) описать оба контракта `KB-016` и `KB-020` из §3.3. В перечне правил явно отметить, что `KB-017`–`KB-019` зарегистрированы, но их проверки ещё не реализованы (зарезервированы под Фазу 33), — не выдавать их за активные.
  - В разделе дисциплины режимов (2.4, Режим 2) добавить матрицу Right-Sizing (`micro / standard / deep`, поле `track`, `KB-020`) и Spec Quality Gate (запрет догадок, маркер `[NEEDS CLARIFICATION]`, блокировка `KB-016`).
  - В раздел 4 добавить строку «Фаза 32: Right-Sizing процесса и Spec Quality Gate (P1)».
  - Обновить поле `updated` в YAML frontmatter.
* **`README.md`:**
  - Заменить `KB-001`…`KB-015` на диапазон `KB-001`…`KB-020`, явно пометить `KB-017`–`KB-019` как зарезервированные; описать активные `KB-016` и `KB-020` по контракту §3.3.
  - В таблице скиллов обновить строки `/kb-plan`, `/kb-task`, `/kb-implement` (Right-Sizing, поле `track`, маркеры `[NEEDS CLARIFICATION]` и блокирующий префлайт `KB-016`).
  - Добавить компактный раздел «Right-Sizing Matrix & Spec Quality Gate»: три трека (`micro`, `standard`, `deep`), поле `track`, маркер `[NEEDS CLARIFICATION: <вопрос>]`, `KB-016` и `KB-020`.
* **`docs/Onboarding.md`:**
  - Привести формулировки `KB-020` и `KB-016` к каноническому контракту, включая статус `fixed` и ignored-статусы (`cancelled`, `rejected`).
* **`templates/TEMPLATE_ONBOARDING.md` и `docs/00_Templates/TEMPLATE_ONBOARDING.md`:**
  - Добавить компактный раздел о трёх треках, поле `track`, маркере `[NEEDS CLARIFICATION]`, `KB-016` и `KB-020`. Обе копии должны быть идентичны. Соблюдать лимиты 5000/35000.
* **`rules/AGENTS_CORE.md`:**
  - Во всех трёх блоках `RIGHT-SIZING` заменить формулировку, требующую одновременно `parent_plan` и `research_basis`, на фактический контракт: задача deep-риска должна иметь `parent_plan`; план — `research_basis` (или `basis_note`, если `research_basis: none`); `KB-020` — неблокирующий WARN.
  - После правки выполнить `python scripts/gen_rules.py` и убедиться, что `python scripts/gen_rules.py --check` возвращает 0; также синхронизировать IDE-адаптеры и 24 golden-фикстуры в `tests/fixtures/rules/*.txt` (вручную сгенерированные файлы не редактировать).

---

## 4. План верификации (Verification Plan)

- [ ] **Сборка монолита:**
  ```bash
  python scripts/build_installer.py
  ```
  *Ожидаемый результат:* Exit code 0; `install.py` и `dist/install.py` идентичны; размер `<= 210000` байт; все встроенные копии, включая `TEMPLATE_ONBOARDING`, свежие (побайтово равны исходникам репозитория).
- [ ] **Тесты инсталлятора:**
  ```bash
  python -m unittest tests/test_installer.py
  ```
  *Ожидаемый результат:* 100% pass, включая `test_16` (после пересборки) и `test_40`.
- [ ] **Паритет шаблонов:**
  ```bash
  python -m unittest tests/test_template_parity.py
  ```
  *Ожидаемый результат:* pass.
- [ ] **Согласованность правил и golden-фикстуры:**
  ```bash
  python -m unittest tests/test_rules_consistency.py
  python -m unittest tests/test_rules_golden.py
  ```
  *Ожидаемый результат:* pass.
- [ ] **Проверка генерации правил:**
  ```bash
  python scripts/gen_rules.py --check
  ```
  *Ожидаемый результат:* Exit code 0.
- [ ] **Модульные тесты линтера:**
  ```bash
  python -m unittest tests/test_kb_lint.py
  ```
  *Ожидаемый результат:* pass.
- [ ] **Аудит базы знаний:**
  ```bash
  python scripts/kb_lint.py --path docs
  ```
  *Ожидаемый результат:* Exit code 0.

**Ожидаемые результаты по бюджетам (после пересборки):** сумма скиллов `<= 33000`; сумма шаблонов `<= 35000`; `TEMPLATE_ONBOARDING.md <= 5000`; `kb-onboard/SKILL.md <= 3000`; `install.py <= 210000`.

---

## 5. Критерии готовности (DoD)

- [ ] Монолит `install.py` и `dist/install.py` пересобраны, байт-в-байт идентичны, размер `<= 210000` байт, все встроенные исходники свежие.
- [ ] `tests/test_installer.py` дополнен E2E-тестом `TestAgentDocsHarness.test_40_right_sizing_and_spec_quality_delivery` (установка, работа установленного линтера `KB-016`/`KB-020`, обновление `--update`) и все тесты инсталлятора проходят.
- [ ] Комментарий бюджета в `test_16` актуализирован, пороги не изменены.
- [ ] Суммарный размер скиллов после установки `<= 33000` байт; лимиты `test_16` не повышены; `test_16` проходит после пересборки.
- [ ] Шаблон онбординга в обеих копиях обновлён, паритет подтверждён, новый проект получает раздел в `docs/Onboarding.md`; лимиты 5000/35000 соблюдены.
- [ ] Формулировки `KB-020` в `rules/AGENTS_CORE.md`, сгенерированных адаптерах, `SPEC.md`, `README.md`, `docs/Onboarding.md` и шаблоне онбординга соответствуют каноническому контракту; `gen_rules --check` проходит.
- [ ] E2E-тест находится в `TestAgentDocsHarness`, проверяет `KB-016`, обе ветки `KB-020`, онбординг нового проекта и восстановление шаблонов при `--update`.
- [ ] `SPEC.md` и `README.md` синхронизированы с фактическим контрактом Фазы 32 (Living Spec Invariant).
- [ ] Все команды Плана верификации выполнены с Exit code 0.
- [ ] Статус задачи обновлён в ТЗ (`Выполнено`), Канбане (`Done`) и Дорожной карте (`[x]`); запись добавлена в `docs/Devlog.md`.
