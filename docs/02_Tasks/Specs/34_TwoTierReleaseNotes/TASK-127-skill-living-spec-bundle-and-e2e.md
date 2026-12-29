---
id: TASK-127
title: "Синхронизация /kb-release, Living Spec, пересборка install.py и E2E-тесты"
status: done
type: task
phase: 34
track: standard
component:
  - skills
  - installer
  - living-spec
  - tests
parent_plan: "[[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]]"
depends_on:
  - TASK-126
created: 2026-12-29
updated: 2026-12-29
tags:
  - task/spec
  - phase34
  - wave-2
  - installer
  - living-spec
  - skills
  - e2e
review:
  status: passed
  reviewer: self
  verdict: PASS
  evidence:
    - "python scripts/build_installer.py -> install.py and dist/install.py rebuilt (209184 bytes <= 210000)"
    - "python -m py_compile install.py scripts/kb_release.py tests/test_installer.py -> Exit 0"
    - "python -m unittest test_13 test_16 test_21 test_42 -v -> 4/4 OK"
    - "python scripts/run_tests_sandbox.py -> 281/281 OK"
    - "git diff --name-status matches TASK-127 scope"
  deviations: []
kanban: "[[../../Kanban|Канбан-доска]]"
---

# 🛠️ Спецификация: TASK-127 — Синхронизация `/kb-release`, Living Spec, пересборка `install.py` и E2E-тесты

> **ID:** TASK-127 | **Статус:** Выполнено | **Трек:** `standard` | **Зависит от:** [[TASK-126-two-tier-contract-tests-and-details-lint|TASK-126]]  
> **План:** [[../../Plans/PLAN-031-two-tier-user-centric-release-notes|PLAN-031]] | **Канбан:** [[../../Kanban|Канбан-доска]]  
> **Нормативная база:** [[../../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]], [[../../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]], [[../../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]

---

## 0. Чек-лист качества ТЗ (Spec Quality Checklist)
- [x] Требования однозначны и не содержат недосказанностей
- [x] Нет неразрешённых маркеров `[NEEDS CLARIFICATION: ...]`
- [x] Скоуп символов локализован (`[MODIFIED]`/`[ADDED]`/`[REMOVED]`) без номеров строк (ADR-0029)
- [x] Критерии приёмки (DoD) проверяемы автоматизированно

## 1. Цель задачи
Завершить Фазу 34 и доставить изменения `TASK-124`…`TASK-126` конечным пользователям автономного инсталлятора:
1. Актуализировать инструкцию `.agents/skills/kb-release/SKILL.md` (двухуровневый вывод `ADR-0034`, флаг `--artifact-purpose NAME=PURPOSE`, необязательные поля `user_summary` / `user_impact`, спойлер `<details>` и сохранение исключения ADR из `dist/RELEASE_NOTES.md`).
2. Синхронизировать Living Spec (`SPEC.md` и `README.md`) с фактическим контрактом `scripts/kb_release.py`.
3. Пересобрать монолитные артефакты `install.py` и `dist/install.py` через `scripts/build_installer.py`.
4. Добавить сквозной E2E-тест доставки двухуровневого `kb_release.py` и обновлённого скилла `kb-release` (включая сценарий `--update`) в `tests/test_installer.py`, проконтролировав бюджеты `test_16`.

## 2. Затрагиваемые файлы и скоуп символов
* `[MODIFIED]` `.agents/skills/kb-release/SKILL.md`:
  - `## Procedure` (шаг 4 `Generate Release Document`) — компактно описать двухуровневый вывод (`ADR-0034`), флаг `--artifact-purpose NAME=PURPOSE`, необязательные `user_summary` / `release_note` / `user_impact`, спойлер `<details>` с `DEBT-XXX` и исключение ADR в публичном `dist/RELEASE_NOTES.md` (в рамках бюджета `<= 33 000` байт для всех скиллов).
* `[MODIFIED]` `SPEC.md`:
  - Раздел `scripts/kb_release.py` — отразить двухуровневый стандарт `ADR-0034`, колонку «Назначение» (`--artifact-purpose`), сбор погашенного техдолга (`DEBT-XXX`) и `user_summary`/`user_impact`.
  - Раздел истории фаз — добавить строку о Фазе 34 (`PLAN-031`).
* `[MODIFIED]` `README.md`:
  - Раздел `Release Manager (scripts/kb_release.py)` / `High-SNR Dual-Export Standard` — актуализировать описание двухуровневого формата со спойлером `<details>`, колонки «Назначение» и флага `--artifact-purpose`.
* `[MODIFIED]` `install.py`:
  - Пересобранный автономный монолит (результат `scripts/build_installer.py`), содержащий обновлённые `scripts/kb_release.py` и `.agents/skills/kb-release/SKILL.md`.
* `[MODIFIED]` `dist/install.py`:
  - Синхронная релизная копия бандла из `scripts/build_installer.py`.
* `[MODIFIED]` `tests/test_installer.py`:
  - `TestAgentDocsHarness.test_42_phase34_two_tier_release_notes_delivery` — новый E2E-тест: свежая установка `install.py` разворачивает обновлённые `scripts/kb_release.py`, `.agents/skills/kb-release/SKILL.md` и `TEMPLATE_RELEASE.md`; запуск установленного `kb_release.py --artifact-purpose ...` создаёт `RELEASE-v0.1.0.md` и `dist/RELEASE_NOTES.md` с колонкой «Назначение», чистой открытой частью, `<details>`, закрытым `DEBT-001` и без ADR в публичных заметках; повторная проверка после `install.py --update` восстанавливает обновлённые файлы.
  - `TestAgentDocsHarness.test_16_high_snr_static_corpus_benchmarks` — проверить фактический размер `install.py` (сейчас лимит `<= 210000` байт); корректировать порог только если сборка объективно превысит текущий лимит.

## 3. Детали реализации

### 3.1. Обновление `.agents/skills/kb-release/SKILL.md`
Компактно (High-SNR) обновить шаг 4, сохранив существующую проверку `test_13_release_components_deployed_on_fresh_install` (`--notes-file dist/RELEASE_NOTES.md` и `/kb-release` остаются на месте):
- Упомянуть `--artifact-purpose NAME=PURPOSE` для колонки «Назначение».
- Описать двухуровневую структуру (`ADR-0034`): открытый слой без сырых ID (необязательные `user_summary` / `release_note` у задач, `user_impact` у багов) и сворачиваемый `<details>` с `TASK-XXX`, `BUG-XXX`, `DEBT-XXX`, проверкой SHA-256 (ADR и DoD — только в `RELEASE-vX.Y.Z.md`, `dist/RELEASE_NOTES.md` по-прежнему без ADR по `ADR-0017`).

### 3.2. Пересборка бандла
Выполнить `python scripts/build_installer.py` (убедиться, что оба артефакта `install.py` и `dist/install.py` обновлены и идентичны). Проверить размер `install.py` и суммарный размер `.agents/skills/`.

### 3.3. E2E-тест `test_42_phase34_two_tier_release_notes_delivery`
1. Установить харнесс через `REPO_ROOT / "install.py"` во временный каталог (`--stack python --agent all --doc-lang ru --git none`).
2. Создать минимальные:
   - `docs/02_Tasks/Specs/01_MVP/TASK-001-init.md` с `user_summary: "Запущен каркас проекта"`;
   - `docs/02_Tasks/Bugs/BUG-001-crash.md` (`status: fixed`, `fixed_in: v0.1.0`, `user_impact: "Устранён сбой при первом запуске"`);
   - `docs/03_Decisions_ADR/ADR-0001-core.md` (`status: accepted`, `phase: 1`);
   - `docs/02_Tasks/TechDebt.md` с закрытым `DEBT-001`, ссылающимся на `[[Specs/01_MVP/TASK-001-init\|TASK-001]]`;
   - `dist/app.bin`.
3. Запустить установленный `scripts/kb_release.py --version v0.1.0 --phase 1 --artifact-purpose "app.bin=Основной пакет"`.
4. Проверить в обоих выходных файлах:
   - наличие колонки `Назначение` и текста `Основной пакет`;
   - наличие `Запущен каркас проекта` и `Устранён сбой при первом запуске` до `<details>`;
   - отсутствие `TASK-001` и `BUG-001` до `<details>`;
   - наличие `DEBT-001` внутри `<details>`;
   - `ADR-0001` есть внутри `<details>` в `RELEASE-v0.1.0.md` и **отсутствует** во всём `dist/RELEASE_NOTES.md`.
5. Имитировать устаревшие `scripts/kb_release.py` и `.agents/skills/kb-release/SKILL.md`, выполнить `install.py --update --target-dir <target>` и убедиться, что оба файла восстановлены (содержат `collect_resolved_debt` и `ADR-0034`).
6. Запустить установленный `scripts/kb_lint.py --path docs` (Exit code 0).

## 4. План верификации (Verification Plan)
- [x] Сборка бандла: `python scripts/build_installer.py` (Exit code 0, `209 184` байт)
- [x] Компиляция: `python -m py_compile install.py scripts/kb_release.py tests/test_installer.py` (Exit code 0)
- [x] Целевые E2E: `test_13`, `test_16`, `test_21`, `test_42` (4/4 OK)
- [x] Полная регрессия: `python scripts/run_tests_sandbox.py` (281/281 OK)
- [x] Линт БЗ: `python scripts/kb_lint.py --path docs` (Exit code 0)

### Матрица трассировки «Сценарий → Тест»
| Сценарий (Acceptance Scenario) | Проверяющий тест / команда | Статус |
| :--- | :--- | :--- |
| Свежая установка разворачивает двухуровневый `kb_release.py`, обновлённый `kb-release` и `TEMPLATE_RELEASE.md` | `test_42_phase34_two_tier_release_notes_delivery` | [x] |
| Установленный `kb_release.py --artifact-purpose` генерирует `RELEASE-v0.1.0.md` и `dist/RELEASE_NOTES.md` по `ADR-0034` / `ADR-0017` | `test_42_phase34_two_tier_release_notes_delivery` | [x] |
| `install.py --update` восстанавливает обновлённые `kb_release.py` и `SKILL.md` | `test_42_phase34_two_tier_release_notes_delivery` | [x] |
| Бюджеты размера бандла `install.py` и скиллов соблюдены | `test_16_high_snr_static_corpus_benchmarks` | [x] |
| Существующий релизный контракт установки не сломан | `test_13_release_components_deployed_on_fresh_install` | [x] |
| Полный набор тестов репозитория зелёный | `python scripts/run_tests_sandbox.py` | [x] |

## 5. Критерии готовности (DoD)
- [x] Скилл `kb-release`, `SPEC.md`, `README.md`, `install.py` и `dist/install.py` синхронизированы.
- [x] Все пункты Плана верификации и матрицы трассировки пройдены.
- [x] Блок `review:` заполнен по итогам проверки; статус обновлён в ТЗ (`done`), `PLAN-031` (`completed`), Канбане (`Done`) и Дорожной карте (Фаза 34 помечена завершённой).
- [x] Запись добавлена в `Devlog.md`.
