---
id: PLAN-031
title: "Автоматизация двухуровневых релизных записок (kb_release.py)"
status: completed
type: plan
phase: 34
track: standard
research_basis: "[[../../04_Research/RESEARCH-028-user-centric-release-notes-and-audit-separation|RESEARCH-028]]"
created: 2026-12-19
updated: 2026-12-29
tags:
  - plan
  - feature
  - phase34
  - wave-2
  - release-notes
  - user-centric
  - plain-language
  - high-snr
parent_spec: "[[../../SPEC|SPEC.md]]"
kanban: "[[../Kanban|Канбан-доска]]"
---

# 📋 План: PLAN-031 — Автоматизация двухуровневых релизных записок (`kb_release.py`)

> **ID:** PLAN-031 | **Статус:** Завершено | **Фаза:** 34 | **Трек:** `standard`  
> **Спецификация:** [[../../SPEC|SPEC.md]] | **Канбан:** [[../Kanban|Канбан-доска]] | **Дорожная карта:** [[../Roadmap|Дорожная карта]]  
> **Нормативная база:** [[../../04_Research/RESEARCH-028-user-centric-release-notes-and-audit-separation|RESEARCH-028]], [[../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], [[../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]], [[../../03_Decisions_ADR/ADR-0033-plain-language-contract|ADR-0033]]

---

## 1. Контекст и цели (Problem & Goals)

Шаблон [[../../00_Templates/TEMPLATE_RELEASE|TEMPLATE_RELEASE.md]] (обе копии `docs/00_Templates/` и `templates/`) уже переведён на стандарт двухуровневых релизных записок [[../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], но генератор `scripts/kb_release.py` продолжает формировать устаревший монолитный формат (подтверждено на свежем [[../Releases/RELEASE-v0.31.0|RELEASE-v0.31.0]]):
- таблица артефактов не содержит обязательной колонки «Назначение»;
- открытая часть сразу показывает сырые идентификаторы (`TASK-XXX`, `BUG-XXX`) и дублирует список фич между `Highlights` и `Features`;
- отсутствует нативный сворачиваемый блок `<details><summary>` с полным техническим журналом и погашенным техдолгом (`DEBT-XXX`).

**Цель Фазы 34:** полностью закрыть оставшийся пункт Волны 2 (P1) — перевести `generate_release_markdown()` и `generate_public_release_notes()` в `scripts/kb_release.py` на двухуровневый стандарт без нарушения [[../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]] (Zero Dependencies) и [[../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]].

## 2. Обсуждение и решения (Q&A)

* **Q1:** Включать ли список `ADR-XXXX` под спойлер `<details>` в публичном `dist/RELEASE_NOTES.md`? (`ADR-0017` и 4 существующих теста запрещают ADR в публичных заметках, тогда как `ADR-0034` §2.2 описывает ADR внутри спойлера.)
  * **Решение:** Во **внутреннем** `docs/02_Tasks/Releases/RELEASE-vX.Y.Z.md` помещать под `<details>` полный аудит: `TASK-XXX`, `BUG-XXX`, фазовые `ADR-XXXX`, `DEBT-XXX`, команды проверки SHA-256 и чеклист DoD. В **публичном** `dist/RELEASE_NOTES.md` помещать под `<details>` `TASK-XXX`, `BUG-XXX`, `DEBT-XXX`, команды проверки SHA-256 и ссылку на полный внутренний `RELEASE-vX.Y.Z.md` + `Full Changelog`, **исключая блок ADR** (сохраняем совместимость с `ADR-0017` и существующими тестами).
* **Q2:** Откуда Zero-Deps скрипт возьмёт человекочитаемые формулировки для открытой части (`Plain-Language`, «Было → Стало»)?
  * **Решение:** Добавить поддержку необязательных полей YAML frontmatter (`user_summary` / `release_note` у задач и `user_impact` у багов) с детерминированным fallback: если поле не задано, в открытой части убираются сырые префиксы `TASK-XXX:` / `BUG-XXX:` / `Fast-Track:` и викиссылки, оставаясь внутри спойлера `<details>`. Агент на шаге `/kb-release` может дополнительно отполировать текст.
* **Q3:** Как заполнять колонку «Назначение» в таблице артефактов?
  * **Решение:** Детерминированный автоопределитель по имени файла (`install.py` → автономный установщик Docs-as-Code, `.zip`/`.tar.gz` → архив релиза, fallback → файл релиза) + необязательный CLI-флаг `--artifact-purpose name=desc` (повторяемый).

### Research Basis & Unvalidated Assumptions
* **Известно (проверено):**
  - `RESEARCH-028` и `ADR-0034` утверждены (`status: completed` / `status: completed`).
  - `docs/00_Templates/TEMPLATE_RELEASE.md` и `templates/TEMPLATE_RELEASE.md` идентичны и уже соответствуют `ADR-0034`.
  - В `tests/test_kb_release.py` и `tests/test_installer.py` есть действующие ассерты на отсутствие ADR в `dist/RELEASE_NOTES.md` и на старую таблицу артефактов.
* **Не проверено (гипотезы):**
  - Гипотеза H1 из `RESEARCH-028`: `kb_lint.py` валидирует викиссылки внутри `<details>` без ложных срабатываний.
  - Бюджет размера бандла `install.py` (~200.8 KB в `RELEASE-v0.31.0`) после расширения `kb_release.py`.
* **Как закрываем:**
  - H1 закрепляем unit-тестом в `tests/test_kb_lint.py` (в `TASK-126`).
  - Размер бандла контролируем при пересборке `build_installer.py` и прогоне `tests/test_installer.py` (в `TASK-127`).

## 3. Архитектурное влияние и риски

* **Затрагиваемые компоненты:**
  - `scripts/kb_release.py` — сбор `DEBT-XXX`, назначений артефактов, двухуровневые генераторы `generate_release_markdown()` и `generate_public_release_notes()`, очистка открытой части от сырых ID.
  - `tests/test_kb_release.py` — обновление контрактных тестов таблицы артефактов и обеих функций генерации, новые кейсы на `DEBT-XXX`, `user_summary`/`user_impact`, `<details>`.
  - `tests/test_kb_lint.py` — регрессионный тест валидации викиссылок внутри `<details>`.
  - `.agents/skills/kb-release/SKILL.md`, `SPEC.md`, `README.md` — синхронизация инструкции и Living Spec.
  - `install.py` / `dist/install.py` — пересборка монолита через `scripts/build_installer.py` и прогон `tests/test_installer.py`.
* **Риски:**
  - *Риск обратной совместимости тестов:* изменение заголовка таблицы артефактов в `format_artifacts_markdown_table()` потребует обновления существующего ассерта в `test_format_artifacts_markdown_table`.
  - *Риск раздувания бандла:* держать вспомогательные функции компактными, без лишних шаблонных строк и зависимостей.
  - *Риск нарушения `ADR-0017`:* не допускать утечки `ADR-XXXX` в `dist/RELEASE_NOTES.md` (покрыть отдельным тестом, включая секцию `<details>`).

### Prior-Art Gate (Существующие решения и платформенные аналоги):
* **Внутренний аудит:** переиспользуем `parse_frontmatter()`, `convert_wikilinks_to_github_markdown()`, `sanitize_repo_url()`, `find_phase_artifacts()` и уже готовый `TEMPLATE_RELEASE.md` (обе копии). Парсинг `TechDebt.md` опирается на существующую структуру таблицы `## ✅ Погашенный технический долг (Resolved Debt)` в [[../TechDebt|TechDebt.md]].
* **Внешний аудит:** нативный HTML5 `<details><summary>` поддерживается GitHub Flavored Markdown и Obsidian без плагинов и внешних библиотек (`ADR-0001`).

### The 4-State UI Matrix
Неприменимо — задача затрагивает CLI-утилиту и генератор Markdown-документов без GUI/TUI.

## 4. Декомпозиция задач (Task Breakdown)
- [x] [[../Specs/34_TwoTierReleaseNotes/TASK-124-debt-collector-and-artifact-purpose|TASK-124]]: Сбор погашенного техдолга (`collect_resolved_debt()`) из `TechDebt.md` и колонка «Назначение» для артефактов (`--artifact-purpose`, автоопределение, обновлённая таблица в `format_artifacts_markdown_table()` и `purpose:` в frontmatter).
- [x] [[../Specs/34_TwoTierReleaseNotes/TASK-125-two-tier-release-generators-and-details|TASK-125]]: Двухуровневые генераторы в `scripts/kb_release.py` (`generate_release_markdown()` и `generate_public_release_notes()`): открытый слой без сырых ID (`user_summary`/`user_impact` + автоочистка), спойлер `<details><summary>` (ADR только во внутреннем отчёте).
- [x] [[../Specs/34_TwoTierReleaseNotes/TASK-126-two-tier-contract-tests-and-details-lint|TASK-126]]: Обновление контрактных тестов в `tests/test_kb_release.py` и регрессионный тест валидации викиссылок внутри `<details>` в `tests/test_kb_lint.py` (подтверждение H1 из `RESEARCH-028`).
- [x] [[../Specs/34_TwoTierReleaseNotes/TASK-127-skill-living-spec-bundle-and-e2e|TASK-127]]: Синхронизация `.agents/skills/kb-release/SKILL.md`, `SPEC.md`, `README.md`, пересборка бандла `install.py` / `dist/install.py` и проверка E2E-тестов `tests/test_installer.py`.

## 5. Критерии приемки плана (DoD Режима 1)
- [x] Концепция согласована с пользователем (READ-ONLY, без кода).
- [x] Дорожная карта `Roadmap.md` обновлена.
- [x] Карточка добавлена в `Kanban.md` в `📥 Бэклог`.
- [x] Целостность подтверждена через `scripts/kb_lint.py`.
