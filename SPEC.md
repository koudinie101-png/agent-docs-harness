---
id: SPEC
title: "Мастер-спецификация: agent-docs-harness"
status: active
type: specification
created: 2026-09-30
updated: 2026-12-15
tags:
  - spec
  - master
  - agent-docs-harness
  - living-spec
---

# 🚀 Мастер-спецификация: agent-docs-harness

> **Проект:** `agent-docs-harness`  
> **Тип:** Автономный CLI-инструмент и фреймворк дисциплин AI-агентов  
> **Лицензия:** MIT  
> **Связанные документы:** [[docs/00_Index|00_Index]], [[docs/Onboarding|Онбординг]], [[docs/02_Tasks/Kanban|Канбан]], [[docs/02_Tasks/Roadmap|Дорожная карта]].

---

## 1. Концепция и цель проекта

### Проблема
При разработке с AI-агентами (Google Antigravity, Cline, Roo Code, Claude Code, Cursor, Copilot, Windsurf) разработчики неизбежно сталкиваются с четырьмя критическими проблемами:
1. **«Амнезия контекста»:** агент забывает договоренности, архитектурные ограничения и решения, принятые 20 сообщений назад.
2. **«Самовольная ломка кода»:** агент бросается писать код без предварительного согласования архитектуры, ломая существующие контракты и плодя скрытые баги.
3. **«Расползание архитектуры и дрифт (Link Rot & Rotten Spec)»:** проект обрастает устаревшими markdown-файлами с битыми ссылками, а мастер-спецификация отстает от реального кода.
4. **«Шумовое загрязнение контекста (Token Bloat)»:** агент повторяет чужой код в чате (эхо-ответы), расходуя контекстное окно и увеличивая затраты токенов.

### Решение
`agent-docs-harness` — это автономный кроссплатформенный установщик (Zero Dependencies, Python 3 stdlib), который разворачивает в любом проекте профессиональную инфраструктуру **Docs-as-Code**, сквозной **4-этапный жизненный цикл (Double Diamond: Discovery + Delivery)** и High-SNR токеномику:

```bash
curl -sSL https://raw.githubusercontent.com/koudinie101-png/agent-docs-harness/main/install.py | python3
```

---

## 2. Ключевые компоненты харнесса

### 2.1. База знаний Docs-as-Code (`docs/`)
Структурированное хранилище (Obsidian Vault) внутри репозитория:
* `00_Templates/` — 16 эталонных шаблонов (ADR, Research, Task, Micro-Task Fast-Track, Plan, Bug, Test, Onboarding, Index, Kanban, Roadmap, Devlog, Architecture, Release, Feedback, Incident) с поддержкой YAML frontmatter.
* `01_Architecture/` — схемы, архитектурные контракты и протоколы.
* `02_Tasks/` — Канбан-доска (`Kanban.md`), Дорожная карта (`Roadmap.md`), Реестр техдолга (`TechDebt.md`), планы (`Plans/`), спецификации задач (`Specs/`), баг-трекер (`Bugs/`), релизы (`Releases/`) и буфер входящей обратной связи (`Inbox/` с `.inbox_state.json`).
* `03_Decisions_ADR/` — Архитектурные решения (`ADR-XXXX`) с фиксацией контекста и отклоненных альтернатив.
* `04_Research/` — Исследования платформенных ограничений, памяти и гипотез (`RESEARCH-XXX`).
* `05_Testing/` — Сценарии приемочного тестирования (E2E UX) с интерактивными чек-боксами и чеклистом GUI («UI не лжёт»).
* `06_Memory/` — Процедурная память агента: High-SNR компактный индекс систематических ошибок `patterns.md` ($\le 15$ активных записей, лимит ~350 токенов) и архив детальных отчетов об инцидентах `Incidents/` (`INC-XXX`).
* `assets/` — Хранилище визуальных ассетов (`mockups/`, `screenshots/<target>/`, `diagrams/`, `design/UI_Design_System.md`).
* `Devlog.md` — Хронологический журнал сессий разработки.
* `Onboarding.md` — Единое руководство разработчика и агента.
* `Zero_To_Hero_Guide.md` — Интерактивное руководство для начинающих разработчиков и вайбкодеров.
* `00_Index.md` — Карта заметок (Map of Content).

### 2.2. Настройки Obsidian и граф связей (`.obsidian/`)
* **Цветовая дифференциация графа (`.obsidian/graph.json`):** 7 цветовых групп для визуализации архитектурных связей (Белый — хабы, Фиолетовый — архитектура, Циан — ADR, Янтарный — исследования, Оранжевый — задачи, Красный — баги, Зеленый — тестирование).
* **Obsidian DX и вставка ассетов (`.obsidian/app.json`):** автоматическая конфигурация `attachmentFolderPath: "assets/screenshots"`, позволяющая пользователям вставлять скриншоты по Ctrl+V прямо в репозиторий без ручного перекладывания файлов.

### 2.3. Автономные утилиты скриптов (`scripts/`)
* **`scripts/kb_lint.py`:**
  * Zero dependencies (только Python 3 stdlib: `pathlib`, `re`, `argparse`).
  * Валидация всех вики-ссылок `[[...]]`, регистра имен и структуры путей.
  * Аудит целостности реестра техдолга (`check_tech_debt_integrity`): проверка наличия `docs/02_Tasks/TechDebt.md`, формата идентификаторов `DEBT-XXX`, валидности викиссылок в строках открытого и закрытого долга и семантический кросс-чек планов/спецификаций с тегом `#techdebt` (неблокирующее `WARN:` при отсутствии привязки к `DEBT-XXX` или пустом реестре).
  * Неблокирующий контроль отложенных доработок (`check_untracked_todos`): аудит комментариев `TODO`/`FIXME` на обязательное наличие привязки к элементу бэклога `// ROADMAP-<ID>` или `// DEBT-XXX`.
  * Индексация и валидация медиа-ассетов (изображения `![[...]]`, markdown `![...](...)`): поддержка параметров размера/отображения (`![[img.png|300]]`), проверка физического существования файлов и аудит весового лимита ($\le 2\text{ MB}$).
  * Механический контроль топологии визуальных ассетов (`check_asset_layout`): неблокирующий аудит корневых каталогов `docs/assets/` (`VALID_ASSET_ROOTS = {"mockups", "screenshots", "diagrams", "design"}`), отсутствия неразмеченных файлов в корне и контроль пространств имен `docs/assets/mockups/<target>/TASK-XXX/` и `docs/assets/mockups/flows/TASK-XXX/` с запретом невалидного fallback'а по `file_map` для относительных медиа-путей.
  * Проверка наличия и валидности YAML frontmatter в задачах, багах, планах, ADR, элементах обратной связи (`FB-XXX`) и отчетах об инцидентах (`INC-XXX`).
  * Механический Tier 1 контроль лимита процедурной памяти (`check_memory_limits`): строгая проверка лимита активных записей ($\le 15$) в `docs/06_Memory/patterns.md` с блокировкой сборки (Exit code 1).
  * Контроль целостности процедурной памяти (`check_memory_consistency`): ссылки `patterns.md` → `Incidents/`, совпадение `id` с именем файла, наличие `target_pattern` в индексе (неблокирующие `WARN`).
  * Неблокирующий контроль доказательной базы плана (`check_research_basis`): `research_basis: none` без `basis_note` → `WARN:` (Exit code 0); при отсутствии поля предупреждение не выдаётся.
  * Неблокирующий контроль символьного скоупа задач (`check_symbolic_scope`): для активных задач (`planned`/`in-progress`) кодовые `[MODIFIED]`/`[ADDED]` (и алиасы `[MODIFY]`/`[NEW]`) без вложенного символа и маркеры `:L10-L20` дают `WARN:` (Exit code 0); `done`-спеки и fast-track не аудируются (ADR-0029).
  * Silent-on-Success CLI и кроссплатформенный UTF-8 вывод.
  * Эвристический контроль дрифта спецификации (`check_spec_drift`) с неблокирующими предупреждениями при $\ge 2$ завершенных фазах.
  * Семантический аудит журнала разработки (`check_devlog_semantic_guard`) с неблокирующими предупреждениями при обнаружении триггеров авто-чейнинга без защитного маркера ожидания пользователя.
  * Семантический контроль структуры фаз (`check_phase_consistency`): сопоставление номера фазы в frontmatter (`phase: N`) с папкой размещения (`Specs/NN_<Slug>/`) и тегами (`phaseN`).
  * Единая модель находки (`Finding`: `rule_id`, `severity`, `file`, `message`, `fixable`) и реестр стабильных правил `KB-001…KB-020` (все правила `KB-001…KB-020` активны) — SSOT для машинно-читаемых отчётов и будущих ignore-политик (ADR-0032, ADR-0035, ADR-0036, ADR-0037).
  * Контроль качества спецификаций и маркеров уточнения (`check_spec_quality_markers`, `KB-016`): сканирует `docs/02_Tasks/Specs/**/*.md` и `Bugs/**/*.md` (кроме `TEMPLATE_*`); ищет `[NEEDS CLARIFICATION...]` в теле файла (frontmatter маскируется, исключены inline-код в бэктиках, тройные блоки кода и HTML-комментарии); для `in-progress`/`done`/`fixed` выдаёт блокирующий `ERROR` (Exit code 1), для `planned`/`draft`/`proposed`/отсутствующего статуса — `WARN`, а `cancelled`/`rejected` игнорируются.
  * Матрица трассировки «сценарий → тест» (`check_scenario_traceability`, `KB-017`): для задач `phase >= 33` (и старых задач при наличии таблицы; `micro` игнорируются) проверяет наличие таблицы сценариев в `in-progress`/`done` и покрытие `[x]` с непустым тестом/командой в `done` (`ERROR` для `deep`, `WARN` для `standard`).
  * Двухстадийная приёмка и Convergence Gate (`check_review_contract`, `KB-018`): Zero-Deps парсер `_parse_review_block()` и валидация блока `review:` (`status`, `reviewer`, `verdict`, `evidence`, `deviations`). Задачи `phase < 33` без блока `review:` и `micro` игнорируются; закрытие с `failed`/`FAIL` запрещено (`ERROR`); для `deep` при `status: passed` запрещены `reviewer: self`, пустой или отсутствующий `reviewer:` (`ERROR`); `waived` без причины даёт `WARN`.
  * Delta-спеки для brownfield (`check_delta_specs`, `KB-019`): канонические метки `[ADDED]`/`[MODIFIED]`/`[REMOVED]` (однородные алиасы `[NEW]`/`[MODIFY]`/`[DELETE]` совместимы, расширены `FILE_CONTRACT_RE`, `KB-012` и `KB-014`); предупреждает при смешивании стилей, неизвестных метках и отсутствии контрактов в секции `## 2.` для `phase >= 33`.
  * Контроль тегов глубокого риска (`check_deep_risk_tags`, `KB-020`): проверяет deep-теги (`architecture`, `security`, `migration`, `public-api`) во frontmatter `tags` — для задач `Specs/` без `parent_plan` (включая `none`/`null`/`[]`) и для планов `Plans/` (`phase >= 24`) без `research_basis` (или с `research_basis: none` без `basis_note`) выдаёт неблокирующий `WARN` (Exit code 0).
  * CLI-контракт диагностики: `--format {text,json,sarif}` (text — байт-в-байт прежний человекочитаемый вывод), `--version` (версия набора правил, `kb_lint 1`) и неизменные exit-коды `0/1` во всех форматах; SARIF 2.1.0 без `region.startLine` и без метаданных происхождения проекта; локации публикуются путями от корня репозитория (`location`), поле `file` остаётся путём относительно хранилища (`DEBT-004`, BUG-013).
  * Безопасный детерминированный автофикс (`--fix`, `--write`, `--dry-run`, `--allow-dirty`): протокол Zero Data Loss, цветной unified diff предпросмотра по умолчанию (`--dry-run`), атомарная перезапись на диск при подтверждении (`--write`), страж чистой рабочей копии Git (`git_check_clean`), детерминированное устранение 5 правил (`KB-004`, `KB-005`, `KB-006`, `KB-007` и безопасная инъекция `depends_on: []`), расширение машиночитаемых отчётов (счётчик `fixable` и массив `fixes` в JSON; объекты `fixes` в SARIF 2.1.0) (ADR-0036).
* **`scripts/kb_release.py`:**
  * Zero dependencies (хэширование SHA-256, парсинг артефактов, сбор погашенного техдолга из `TechDebt.md`).
  * Двухуровневый Dual-Export (`ADR-0034` + `ADR-0017`): открытая часть понятна пользователю (резюме, главные новшества, исправления без сырых ID через необязательные `user_summary`/`release_note` у задач и `user_impact` у багов + автоочистка префиксов/викиссылок), 4-колоночная таблица артефактов с колонкой **«Назначение»** (автоопределение + повторяемый флаг `--artifact-purpose NAME=PURPOSE` и `purpose:` в frontmatter) и сворачиваемый технический журнал `<details>` (`TASK-XXX`, `BUG-XXX`, погашенный `DEBT-XXX` через `collect_resolved_debt()`, команды проверки SHA-256). Фазово-изолированные `ADR-XXXX` (`is_adr_for_phase`) и чеклист DoD публикуются только во внутреннем `RELEASE-vX.Y.Z.md`, а `dist/RELEASE_NOTES.md` строго исключает блок ADR.
  * Совместимость `extract_release_meta_from_doc()` (`BUG-001`) со старыми отчётами и новым двухуровневым форматом без отдельного заголовка `Executive Summary`.
  * Конвертер медиа-вставок в чистый Markdown: преобразование синтаксиса `![[image.png]]` в стандартные Markdown-изображения `![image.png](...)` в публичных заметках `dist/RELEASE_NOTES.md`.
  * Релизный таргетинг дефектов (`collect_fixed_bugs`): включение в чейнджлог только устраненных багов целевой версии (`fixed_in` или `target_release`).
  * Префлайт-контроль релиз-блокеров (`check_release_blockers`): аварийная остановка сборки релиза (Exit code 1) при наличии открытых багов с флагом `release_blocker: true`.
  * Адаптивный блок установки (Adaptive Quick Install): контекстная генерация инструкций в `dist/RELEASE_NOTES.md` (Docs-as-Code инсталлятор только для репозитория самого harness-а, скачивание скомпилированных артефактов `dist/` для сторонних проектов, либо кастомные команды через аргумент `--quick-install`).
  * Ссылки на полный диф изменений (Full Changelog Compare URL): автоопределение предшествующего релиза через Git-теги или файлы `docs/02_Tasks/Releases/` с формированием ссылки сравнения (`compare/{prev_tag}...{tag}`) без циклического зацикливания на саму себя, с поддержкой ручного переопределения `--prev-tag`.
  * Протокол No Silent Fallback и детекция окружения публикации: явные предупреждения с инструкциями установки (`winget install GitHub.cli` / `brew install gh`) и поддержка REST API токена (`GITHUB_TOKEN`), флаг принудительной валидации `--require-github` и управление режимом через `--mode {auto,github,local}`.
* **`scripts/kb_ingest.py`:**
  * Zero dependencies (только стандартные модули `urllib`, `email`, `hashlib`, `pathlib`, `argparse`, `subprocess`).
  * Инжест внешних сигналов обратной связи из трех каналов: GitHub Issues API, Email/EML/Mbox и ручного буфера вставки (Raw Clipboard Paste).
  * Zero-deps автоопределение GitHub репозитория (`detect_github_repo`) из `git config --get remote.origin.url` (HTTPS, SSH, token auth) с приоритетом переменной `GITHUB_REPOSITORY`.
  * Инвариант прозрачности каналов (Channel Transparency Invariant): запрет немых пропусков (предупреждения о пропущенных источниках, подсказка по лимитам API 60 req/h -> 5000 req/h).
  * Гибкие фильтры инжеста (`--label <NAME>`, `--all-open`) и диагностический дашборд статуса источников (`--status`).
  * Автоматическая дедупликация сигналов на основе персистентного состояния `docs/02_Tasks/Inbox/.inbox_state.json`.
  * Нормализация сигналов в компактные атомарные артефакты `FB-XXX-<slug>.md` по каноническому шаблону `TEMPLATE_FEEDBACK.md`.
* **`scripts/kb_state.py`:**
  * Zero dependencies (стандартная библиотека Python: `sys`, `re`, `json`, `argparse`, `pathlib`).
  * 5-уровневый алгоритм детерминированной резолюции следующего шага (`resolve_next_action`): задача `in-progress` (с опциональным `next_action` из frontmatter или секции `## Current State` / `## Текущее состояние`) -> критический дефект `release_blocker: true` -> первая готовая плановая задача со всеми закрытыми `depends_on` -> рекомендация к релизу (`/kb-release`) -> детекция взаимной блокировки (deadlock).
  * Режимы вызова: `next` (единственное следующее действие), `status` (агрегированная сводка прогресса по фазам, задачам и дефектам), `context <TASK-XXX>` (детерминированный контекстный манифест по 4 сигналам: `direct-link +10`, `shared-path +6`, `shared-symbol +4`, `shared-tag +2` со стоп-листом мета-тегов, явным полем `reasons` и лимитом `--max-items`, без embeddings; `ADR-0038`).
  * Форматы вывода: структурированный текст для разработчика и строгий JSON (`--json` / `--format json`) для AI-агентов ([[03_Decisions_ADR/ADR-0035-wave-1-deterministic-navigation-and-task-graph-standard|ADR-0035]], [[03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]]).

### 2.4. Дисциплина 4 этапов (Modes 0–3) и конфигурация агентов
* Единый канонический файл правил **`AGENTS.md`** и адаптеры (`GEMINI.md`, `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`).
* **Структурированные режимы:**
  * **Режим 0: Исследование и валидация гипотез (`/kb-research`)** — стресс-тестирование рисков, матрица компромиссов, Prior-Art Gate и 3-путевая воронка по полю `verdict` (`go` → Icebox/ADR, `clarify` → `in-progress` + открытые вопросы/spike, `kill` → отказной ADR; [[03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]]).
  * **Режим 1: Планирование (Planning / RFC, `/kb-plan`)** — только концептуальное обсуждение, критика, архитектурный план с обязательным барьером Prior-Art Gate, Evidence Status (`🔬`/`🧪`/`⏸`) с неблокирующим Evidence Nudge (A/B/C) при промоушене из Icebox и фиксация `research_basis`/`basis_note` в `PLAN-XXX`. Запрет на редактирование кода!
  * **Режим 2: Формирование ТЗ (Task Spec, `/kb-task`)** — трёхтрековая матрица Right-Sizing (`track: micro | standard | deep`, с контролем `KB-020`), встроенный чек-лист качества ТЗ в `TEMPLATE_TASK.md`, таблица трассировки «сценарий → тест» (`KB-017`), блок `review: pending` (`KB-018`), точные контракты `[ADDED]`/`[MODIFIED]`/`[REMOVED]` (`KB-019`, алиасы `[NEW]`/`[MODIFY]`/`[DELETE]` совместимы) с иерархическим символьным скоупом (`Class.method()`, без номеров строк, ADR-0029), сигнатуры, DoD и план верификации (Benchmark Persistence). Запрет домыслов (Zero Speculation Invariant): неясные развилки фиксируются маркером `[NEEDS CLARIFICATION: <вопрос>]` (правило `KB-016` блокирует реализацию и завершение задачи до снятия маркеров). Запрет на редактирование кода!
  * **Режим 2B: Заведение и триаж дефектов (`/kb-bug`)** — изолированная фиксация дефекта, RCA, назначение `target_release`, `target_phase`, `release_blocker` и падающего теста `regression_test`. Запрет на правку кода! Терминальный шаг Stop & Yield.
  * **Режим 2C: Триаж и маршрутизация обратной связи (`/kb-triage`)** — изоляция внешних сигналов в буфере `docs/02_Tasks/Inbox/`, двухэтапный скрининг, интерактивная маршрутизация в `/kb-bug`, Дорожную карту (Icebox) или FAQ. Запрет на правку кода! Терминальный шаг Stop & Yield.
  * **Режим 3: Реализация (Implementation, `/kb-implement` & `/kb-complete`)** — написание кода задач (`TASK-XXX`) строго по ТЗ с локализацией по именам символов (не по номерам строк), исправление багов (`BUG-XXX`) строго по циклу TDD (**RED** failing test -> **GREEN** fix -> **REFACTOR** full test suite), Living Spec Sync, автоматическое закрытие карточки в Канбане, Дорожной карте и Devlog; state-aware next step: `/kb-implement TASK-YYY` только при существующей спеке, иначе `/kb-task TASK-YYY`.
* **Tech Debt Governance & End-to-End Lifecycle (P1/P2 vs P3):** строгий триаж находок ревью на критические дефекты (P1/P2 — правятся немедленно) и отложенный долг (P3 — запрещено исправлять на лету во избежание срыва скоупа). `docs/02_Tasks/TechDebt.md` — обязательный первичный реестр (SSOT) для любого долга `P3` (находки ревью и плановый рефакторинг `#techdebt` в Режимах 1–2 и триаже 2C); при планировании/постановке задачи запись `DEBT-XXX` создаётся в `Active P3 Debt`, при завершении переносится в `Resolved Debt` со ссылкой на `TASK-XXX`.
* **Prior-Art Gate Invariant:** обязательный аудит существующего кода и стандартных библиотек платформы перед созданием новых модулей во избежание «изобретения велосипедов».
* **Traceable Backlog Tags (`// ROADMAP-<ID>` и `// DEBT-XXX`):** запрет висячих комментариев `TODO`/`FIXME` без явной привязки к бэклогу или реестру техдолга.
* **Benchmark Persistence («Замер = артефакт»):** валидация производительности сериями $\ge 3$ прогонов с отсечением холодного старта.
* **Чеклист приемочного тестирования GUI («UI не лжёт»):** интерактивная верификация матрицы 4 состояний, кликабельности, верстки без обрезания и незаблокированности UI-потока.
* **Протокол Living Spec (Anti-Drift):** обязательная синхронизация `SPEC.md` и `README.md` при изменении публичных контрактов и префлайт-проверка перед релизом.
* **Spec Genesis Protocol & Zero-State Guardrails (Anti-Hallucination):** трехстадийная модель зрелости спецификации (`Missing` -> `Discovery` -> `Active`). Категорический запрет на директивное выдумывание требований агентом в Zero-State; кристаллизация через диалог, Режим 0 (`/kb-research`) и `ADR-0001`. Префлайт Soft Nudge в `/kb-plan` и `/kb-task`.
* **Human Guardrails Protocol («Направляй, а не блокируй»):** запрет на грубые роботизированные ошибки в read-only режимах; вежливое партнерское объяснение сути этапа, 1–2 направляющих вопроса и подсказка точной команды для продолжения.
* **Plain-Language Contract («Пользователь — не разработчик»):** ответ строится как «что произошло или произойдёт -> что это значит для пользователя -> одно следующее действие (или 1–2 варианта с практическими последствиями)»; неизбежный технический термин объясняется в 5–10 простых слов или убирается, ошибки переводятся как «причина -> последствие -> исправление», а глубокие детали доступны только в опциональном блоке «Technical details». Требование распространяется на чат-объяснения, но не на код, коммиты и `docs/`.
* **Fast-Track Protocol (Micro-Task Bypass):** обход этапа планирования для микро-задач ($\le 30$ LOC, $\le 2$ файлов, без рисков) через `/kb-task --fast <описание>` с использованием компактного шаблона `TEMPLATE_TASK_MICRO.md`.
* **Anti-Echo Protocol:** запрет на вывод полных листингов файлов в чат — только кликабельные ссылки `[File](file:///...)` и 3–5 пунктов резюме.
* **Zero Round-Trip Dispatch & Hot Invariants Protocol:** прямая авторизация агентов на исполнение стандартных жизненных циклов (Режимы 0, 1, 2, 2B, 2C, 3) из Always-On префикса без предварительного раунда чтения `SKILL.md`; параллельное чтение контекста (Pipelined Co-fetching) в первом же раунде вызова инструментов.
* **Single-Task Execution Barrier (Stop & Yield):** команда `/kb-implement <TASK-XXX | BUG-XXX>` авторизует работу строго над одной задачей или багом; после завершения коммита агент обязан прекратить вызовы инструментов (Tool Calls) и передать управление разработчику, предотвращая неконтролируемый авто-чейнинг задач при сжатии контекста.
* **Feedback Ingestion & Triage Buffer Invariant:** внешние сигналы никогда не попадают в код или ТЗ в обход буфера `Inbox/`; триаж выполняется исключительно через `/kb-triage` с соблюдением принципа пермалинков (in-place обновление frontmatter `FB-XXX`).
* **Permalinks Principle:** файлы ТЗ, багов и обратной связи не перемещаются в архивы при закрытии.
* **Regression-First:** баги закрываются только после создания падающего воспроизводящего автотеста и успешного прохождения TDD-цикла через `/kb-implement BUG-XXX`.
* **The 4-State UI & Visual Verification Invariant:** обязательное проектирование матрицы 4 состояний (`Empty`, `Loading`, `Error`, `Populated`) в планах (`TEMPLATE_PLAN.md`) и спецификациях (`TEMPLATE_TASK.md`) для графических (GUI) и терминальных (TUI) интерфейсов; фиксация макетов в изолированных пространствах имен задач `docs/assets/mockups/<target>/TASK-XXX/` (`asis.svg`, `tobe.svg`, `<surface>_tobe.svg`) и сквозных сценариев `docs/assets/mockups/flows/TASK-XXX/` (ADR-0027); подтверждение завершения задач постоянным скриншотом в `docs/assets/screenshots/<target>/TASK-XXX.png` ($\le 2\text{ MB}$) или ASCII/SVG превью в Headless окружении; механический контроль топологии `check_asset_layout()` и строгая резолюция относительных путей медиа-ссылок в `scripts/kb_lint.py`; изоляция временных тестовых снапшотов в `tmp/ui_snapshots/` с запретом коммита в Git.

---

### 2.5. Компилятор правил агента (`rules/AGENTS_CORE.md`)
Единый рукописный источник правил поведения агента ([ADR-0030](docs/03_Decisions_ADR/ADR-0030-single-source-rule-compiler.md)): три документа корпуса (`client-agents`, `adapters`, `harness-agents`) с семантическими маркерами `RULE` (устойчивые ключи `UPPER-KEBAB-CASE`) и плейсхолдерами стека (`{{project}}`, `{{build_cmd}}`, `{{lang_instruction}}` и др.).
* Рендерер `install.py` (`_load_rules_corpus`, `_render_rules_document`) собирает `AGENTS.md` клиентского проекта и 6 тонких адаптеров; корпус упаковывается в `EMBEDDED_ASSETS` и **не** разворачивается в `docs/` целевого проекта.
* Источник разрешается каскадом: локальный `rules/AGENTS_CORE.md` (разработка) → бандл (развёрнутый дистрибутив) → `RuntimeError` с actionable-подсказкой; тихий fallback отсутствует.
* Контроль дрейфа: golden-фикстуры (`tests/test_rules_golden.py`), генерация корневого `AGENTS.md` через `scripts/gen_rules.py --check` (TASK-086) и Tier 1 тесты структуры (TASK-087).

## 3. Архитектура инсталлятора `install.py`

### 3.1. Требования к рантайму
* Только стандартная библиотека Python 3 (Python 3.8+).
* Никаких внешних пакетов (`no requests`, `no pyyaml`, `no rich`).
* Полная автономность (Self-Contained) — скрипт содержит упакованные base64-ресурсы (шаблоны, скиллы, утилиты, issue templates).
* Кроссплатформенная работа (macOS, Linux, Windows).

### 3.2. Режимы запуска и флаги
1. **Интерактивный мастер (Interactive Wizard):**
   * Определение имени проекта (дефолт — имя текущей папки).
   * Выбор технологического стека (Swift/iOS, Web/TS, Python, .NET, Generic, Undecided / Idea-First).
   * Выбор целевого агента / редактора (All, Cline, Claude Code, Cursor, Copilot, Antigravity/Gemini, Generic).
   * Выбор языка документации (`ru` / `en`).
   * Выбор стратегии Git (GitHub, Local-Only, Skip).
2. **Неинтерактивный CLI (Flags / Automation):**
   * `--name <str>` — название проекта.
   * `--stack {swift,ts,python,dotnet,generic,undecided}` — предустановка стека.
   * `--idea "<текст>"` — вербальное описание идеи для старта с чистого листа (пресет `undecided`).
   * `--agent {all,cline,claude,cursor,copilot,generic}` — конфигурации агентов.
   * `--lang {ru,en}` — язык документации.
   * `--git {github,local,none}` — стратегия контроля версий.
   * `--update` — бережное обновление шаблонов, скиллов, утилит, реестра техдолга и создание буфера Inbox без перезаписи пользовательских заметок.
   * `--report` — генерация анонимизированного диагностического Markdown-отчета окружения (ОС, Python, Git, статус kb_lint, найденные конфиги агентов).
   * `--ui {auto,none,web,mobile,desktop,tui,<comma-separated>}` — выбор UI-платформ и инициализация каталогов визуальных ассетов (`docs/assets/`).
   * `-y`, `--yes`, `--non-interactive` — авто-подтверждение дефолтов.
   * `--target-dir <path>` — путь назначения (по умолчанию `.`).

---

## 4. Дорожная карта и эволюция проекта

* **Фаза 1: Автономный инсталлятор (MVP)** — `install.py`, шаблоны, CLI-мастер, E2E тесты.
* **Фаза 2: Расширения и экосистема** — 11 скиллов `.agents/skills/`, мультиязычность, канонические правила агентов.
* **Фаза 3: Зрелость инсталлятора** — Brownfield Adoption, Clean Slate, механизм обновления (`--update`), GitHub Actions CI.
* **Фаза 4: Релиз-менеджмент и автоматизация** — скилл `/kb-release`, `scripts/kb_release.py`, SHA-256, пайплайн релизов.
* **Фаза 5: Оптимизация токенов и High-SNR архитектура** — Anti-Echo протокол, Silent-on-Success CLI, сжатие шаблонов и скиллов (-60% контекста).
* **Фаза 6: Интеграция этапа исследования (Режим 0: Discovery)** — Double Diamond цикл, воронка `/kb-research`, префлайты `/kb-plan`.
* **Фаза 7: Стандарт оформления публичных релизов на GitHub** — Dual-Export в `kb_release.py`, очистка викиссылок, автоматизация GitHub Releases.
* **Фаза 8: Greenfield-инициализация от идеи (Idea-First) и Living Spec** — пресет `undecided`, флаг `--idea`, протокол Living Spec и эвристический аудит дрифта в `kb_lint.py`.
* **Фаза 9: Барьер единичной задачи и протокол гарантированной остановки (Single-Task Execution Barrier & Stop-on-Complete)** — трехуровневая защита от Eager Task Chaining: норматив в `AGENTS.md`, терминальный шаг `Stop & Yield` в скиллах, семантический маркер в `Devlog.md` и аудит в `kb_lint.py`.
* **Фаза 10: Рождение Мастер-Спецификации (Spec Genesis) и High-SNR релизные заметки** — протокол кристаллизации спецификации из идеи (`Missing` -> `Discovery` -> `Active`), префлайт-чеки в `kb-init`/`kb-plan`/`kb-task`, исключение кумулятивных ADR из публичных релизов (`dist/RELEASE_NOTES.md`) и фазовая изоляция ADR в `scripts/kb_release.py`.
* **Фаза 11: Жизненный цикл дефектов, прозрачный триаж и релизный таргетинг (Bug Lifecycle & Release Targeting)** — изоляция триажа дефектов (Режим 2B `kb-bug` со Stop & Yield) от их устранения, унификация исполнения дефектов в Режиме 3 (`kb-implement BUG-XXX` по циклу TDD), строгий релизный контракт дефектов (`target_release`, `target_phase`, `release_blocker`, `fixed_in`) и префлайт-фильтрация блокеров в `scripts/kb_release.py`.
* **Фаза 12: Инжест внешней обратной связи, буфер триажа и оффлайн-диагностика (Feedback Ingestion, Triage Buffer & Diagnostic Diagnostics)** — канонический шаблон `TEMPLATE_FEEDBACK.md`, утилита инжеста `scripts/kb_ingest.py` (GitHub/Email/Paste с дедупликацией), буфер `docs/02_Tasks/Inbox/` с состоянием `.inbox_state.json`, Режим 2C (`/kb-triage` со Stop & Yield), формы GitHub Issue Forms (`bug_report.yml`, `feature_request.yml`), диагностический отчет `install.py --report` и E2E верификация.
* **Фаза 13: Слоистая архитектура правил (Thin Forwarders), декуплинг графа Obsidian и таксономия базы знаний** — переход адаптеров IDE на паттерн Thin Forwarders ($\le 25$ строк, -80% контекста) со ссылкой на `AGENTS.md` как SSOT, декуплинг таблицы цветов Obsidian Graph в `.obsidian/graph.json` (-150 токенов на шаг), консолидация навигации и онбординга (`docs-as-code` $\to$ `kb-onboard`, 12 скиллов), двухуровневая таксономия шаблонов (Core Essentials [4] vs Advanced Governance [10]), сборка автономного инсталлятора `dist/install.py` и сквозные E2E тесты.
* **Фаза 14: Продуктовый DX, протокол Fast-Track и адаптация для вайбкодеров (Agile Docs-as-Code & Chat-First DX)** — протокол Fast-Track для микро-задач (пропуск Режима 1, компактная Micro-Spec `TEMPLATE_TASK_MICRO.md`, экономия 70% токенов), принцип «Направляй, а не блокируй» (Human Guardrails) в правилах агентов, Chat-First Bootstrapping в README (запуск без терминала), практическое руководство `Zero_To_Hero_Guide.md` («Вайбкодинг со страховкой»), понятные чейнджлоги в `kb_release.py` и аудит лимитов в `kb_lint.py`.
* **Фаза 15: Устранение задержек отклика и прозрачность каналов (Response Latency Elimination & Channel Transparency)** — архитектура Zero Round-Trip Dispatch (Hot Invariants в Always-On префиксе без предварительного чтения `SKILL.md`), User-Centric Ingestion & Channel Transparency в `scripts/kb_ingest.py` (Zero-Deps автодетект репозитория из `git remote origin`, флаг `--status`, гибкая фильтрация `--label` / `--all-open`, запрет немых пропусков), актуализация скилла `/kb-triage`, семантический контроль фаз в `scripts/kb_lint.py` (`check_phase_consistency`), монолитный дистрибутив `install.py` и сквозные E2E тесты.
* **Фаза 16: Самообучающийся харнесс и память дефектов (Self-Improving Harness & Defect Memory)** — ликвидация амнезии процедурных ошибок агента через двухуровневый контур памяти (архив инцидентов `docs/06_Memory/Incidents/` и High-SNR агрегированный индекс `patterns.md` с лимитом $\le 15$ записей), контрольные точки Memory-First в Режиме 3 (`kb-implement`) и `/kb-complete`, протокол двухосевого промоушена, матрица слоев надежности Quality Gates (Tier 1–3), аудит лимитов в `scripts/kb_lint.py`, бандлинг инсталлятора `install.py` и сквозные E2E тесты.
* **Фаза 17: Стабилизация ядра, синхронизация SSOT и защита краевых сценариев (Core Hardening & SSOT Sync)** — устранение рассинхронизации между корневым `AGENTS.md` и генераторами `install.py`, исправление краевых дефектов линтера/инжестора/релизера (`BUG-005`–`BUG-009`), обеспечение 100% совместимости с Python 3.8+, защита анонимизатора и синхронизация всех 16 шаблонов.
* **Фаза 18: Контур UI/UX, управление визуальными ассетами и гетерогенные multi-target системы (Heterogeneous UI/UX & Visual Asset Harness)** — изолированное хранилище ассетов с Obsidian DX (`docs/assets/`, `docs/.obsidian/app.json`), композитный CLI-флаг `--ui <targets>`, механический контроль медиа-ассетов в `scripts/kb_lint.py` и `scripts/kb_release.py` (лимит $\le 2\text{ MB}$, очистка размеров, конвертация в Markdown), норматив матрицы 4 состояний (The 4-State UI Matrix) и визуальный DoD в `AGENTS.md`, шаблонах и руководствах.
* **Фаза 19: Инженерные барьеры качества и контроль техдолга (Engineering Gates & Tech Debt Governance)** — реестр технического долга `docs/02_Tasks/TechDebt.md` с разделением на $P1/P2$ (исправляются немедленно) vs $P3$ (фиксируются без срыва скоупа текущей задачи), Prior-Art Gate в планировании (`TEMPLATE_PLAN.md`, `TEMPLATE_RESEARCH.md`) для исключения дублирования готовых решений, сквозная трассировка отложенных доработок `// ROADMAP-<ID>` с запретом висячих `TODO`/`FIXME`, фиксация серийных замеров Benchmark Persistence («Замер = артефакт» на $\ge 3$ прогонах), чеклист приемочного тестирования GUI («UI не лжёт») в `TEMPLATE_TEST.md` и механический аудит в `scripts/kb_lint.py`.
* **Фаза 20: Стандартизация хранилища визуальных ассетов, пространства имен TASK-XXX и валидация топологии (Asset Storage Hardening & Layout Linting)** — ликвидация «дрифта редизайнов» (To-Be Drift) за счет введения пространств имен задач `docs/assets/mockups/<target>/TASK-XXX/` и каталога сквозных кросс-девайсных сценариев `docs/assets/mockups/flows/TASK-XXX/`, закрепление жизненного цикла макетов `As-Is / To-Be` (`asis.svg`, `tobe.svg`, `<surface>_tobe.svg`), устранение дефекта ложноположительного разрешения путей одноименных медиафайлов в `scripts/kb_lint.py`, внедрение механического контроля топологии `check_asset_layout()`, обновление `UI_Design_System.md` и сборка монолитного установщика `install.py`.
* **Фаза 21: Сквозной жизненный цикл технического долга и кросс-режимная синхронизация (Tech Debt Lifecycle & Cross-Mode Sync)** — замкнутый цикл `DEBT-XXX` (`Active P3 Debt` → Plan/Task → `Resolved Debt`) во всех режимах (`/kb-plan`, `/kb-task`, `/kb-triage`, `/kb-complete`), разрешение кодовых тегов `// DEBT-XXX` наравне с `// ROADMAP-<ID>`, унификация канонического тега `#techdebt` (правила агентов и цветовая группа `.obsidian/graph.json`), семантический кросс-чек `TechDebt.md` с планами/задачами `#techdebt` в `scripts/kb_lint.py` и пересборка монолитного установщика `install.py` с E2E-тестами.
* **Фаза 22: Компилятор правил единого источника и защита от дрейфа SSOT (Single-Source Rule Compiler)** — утилита `scripts/gen_rules.py` с флагом `--check`, генерация адаптеров IDE из единого ядра `rules/AGENTS_CORE.md`.
* **Фаза 23: Целостность процедурной памяти и защита от дрейфа ссылок (Memory Integrity Guard)** — правила линтера `KB-013` для синхронизации `patterns.md` и архива `Incidents/`.
* **Фаза 24: Research-Evidence Gate при промоушене из Icebox (Research-Evidence Gate & Plan Provenance)** — поле `research_basis` в планах и валидация обоснований в линтере (`KB-007`).
* **Фаза 25: Символьные контракты скоупа задач и защита от дрейфа строк (Symbolic Scope & Line Drift Prevention)** — символьные скоупы вместо номеров строк в спецификациях задач (`KB-014`).
* **Фаза 26: Технический долг после v0.25.0 (Tech Debt Hardening)** — стабилизация и закрытие отложенного долга P3.
* **Фаза 27: Продуктизация линтера — машинно-читаемая диагностика (Docs Integrity Gate, P0)** — стабильный реестр `KB-001…KB-015`, форматы вывода `json` и `sarif` 2.1.0 для GitHub Code Scanning.
* **Фаза 28: Гигиена инженерных гейтов: воспроизводимость тестов и CI-доставка линта (Engineering Gate Hygiene)** — изоляция тестов, composite GitHub Action `action.yml` и хуки `.pre-commit-hooks.yaml`.
* **Фаза 29: Контракт простого языка и свежесть бандла (Plain-Language Contract & Bundle Freshness)** — норматив Plain-Language Contract для объяснений агента и автотест свежести бандла `test_37`.
* **Фаза 30: Детерминированная навигация и граф зависимостей задач (Deterministic Navigation & Task Graph, P0)** — утилита `scripts/kb_state.py` (`next`, `status`), граф `depends_on` в спецификациях и правило линтера `KB-010`.
* **Фаза 31: Безопасный автофикс kb_lint --fix (Safe Auto-Fix, P0)** — детерминированный хирургический автофикс 5 правил (`KB-004`, `KB-005`, `KB-006`, `KB-007`, `KB-010`), Zero Data Loss (безопасный `diff` предпросмотра, атомарная запись `--write`, Git-Clean Guard), расширение `JSON`/`SARIF` отчётов, интеграция в скиллы и pre-commit.
* **Фаза 32: Right-Sizing процесса и Spec Quality Gate (P1)** — трёхтрековая матрица (`track: micro | standard | deep`), паритетное обновление шаблонов `TEMPLATE_TASK.md`, `TEMPLATE_TASK_MICRO.md`, `TEMPLATE_PLAN.md` и `TEMPLATE_ONBOARDING.md`, чек-лист качества ТЗ и синтаксический маркер `[NEEDS CLARIFICATION]`, блокирующее правило `KB-016` и неблокирующее предупреждение `KB-020` в `scripts/kb_lint.py`, актуализация скиллов, корпуса правил `rules/AGENTS_CORE.md`, пересборка бандла и E2E-тесты доставки ([[docs/03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]).
* **Фаза 33: Завершение Волны 2 — трассировка сценариев, двухстадийное ревью и Delta-спеки (P1)** — матрица «Сценарий → Тест» (`KB-017`), двухстадийная приёмка и блок `review:` со сверкой `git diff --name-status` (`KB-018`, запрет самопроверки для `deep`), канонические Delta-спеки `[ADDED]`/`[MODIFIED]`/`[REMOVED]` (`KB-019` с совместимостью `KB-012`/`KB-014`), синхронизация скиллов `/kb-task`/`/kb-implement`/`/kb-complete`, корпуса правил `rules/AGENTS_CORE.md`, `Onboarding.md`, Living Spec, пересборка `install.py` и E2E-тесты доставки ([[docs/03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]).
* **Фаза 34: Автоматизация двухуровневых релизных записок (`kb_release.py`, P1)** — сбор погашенного техдолга (`DEBT-XXX`) из `TechDebt.md` с экранированными `\|`, колонка «Назначение» в таблице артефактов (`--artifact-purpose`), двухуровневые генераторы со спойлером `<details>` и очисткой открытой части (`user_summary`/`user_impact` + автоочистка), сохранение исключения ADR из `dist/RELEASE_NOTES.md` (`ADR-0017`), совместимость `extract_release_meta_from_doc()`, регрессионный тест валидации викиссылок внутри `<details>` (`RESEARCH-028` H1), синхронизация `/kb-release`/Living Spec, пересборка `install.py` и E2E-тесты доставки ([[docs/03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]]).
* **Фаза 35: Контекстный манифест, opt-in resumable state и assess `go/clarify/kill` (P2)** — команда `kb_state.py context TASK-XXX` (4 сигнала скоринга, стоп-лист мета-тегов, `reasons`, `--max-items`, `--json`), опциональный `next_action` / `## Current State` в `kb_state.py next` (без нового обязательного `KB-XXX`), поле `verdict: go | clarify | kill` в обеих копиях `TEMPLATE_RESEARCH.md` и 3-путевая маршрутизация в `/kb-research`, интеграция в `/kb-implement` и `Onboarding.md`, пересборка `install.py` и E2E-тесты доставки ([[docs/03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]]).




