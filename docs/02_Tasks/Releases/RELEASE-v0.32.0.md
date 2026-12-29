---
id: RELEASE-v0.32.0
title: "Релиз v0.32.0: Фаза 34"
version: "0.32.0"
phase: 34
status: completed
date: 2026-12-29
git_tag: "v0.32.0"
github_release_url: "https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.32.0"
mode: "github"
artifacts:
  - name: "install.py"
    purpose: "Автономный установщик Docs-as-Code (Python 3 stdlib)"
    path: "dist/install.py"
    size: "204.3 KB"
    sha256: "554b09c096ef38df49080e20bd3d0928ce2d3b10535ef636e4ec9adfea941abb"
tags:
  - release
  - changelog
  - v0.32.0
kanban: "[[../Kanban|Канбан-доска]]"
roadmap: "[[../Roadmap|Дорожная карта]]"
---

# 🚀 Релиз v0.32.0: Фаза 34

> **Версия:** v0.32.0  
> **Фаза:** 34  
> **Дата:** 2026-12-29  
> **Режим публикации:** GitHub Release  
> **Git Tag:** `v0.32.0`  
> **Дорожная карта:** [[../Roadmap|Дорожная карта]] | **GitHub Notes:** `dist/RELEASE_NOTES.md`  

Двухуровневые заметки о релизах по стандарту ADR-0034: понятная пользователю открытая часть без сырых технических номеров, колонка назначения файлов и сворачиваемый технический журнал.

---

### ✨ Главные новшества
* 🌟 Сбор погашенного техдолга (DEBT-XXX) и колонка «Назначение» для артефактов.
* 🌟 Двухуровневые генераторы generate_release_markdown() и generate_public_release_notes().
* 🌟 Контрактные тесты двухуровневых заметок и регрессия викиссылок внутри `<details>`.
* 🌟 Синхронизация /kb-release, Living Spec, пересборка install.py и E2E-тесты.

---

### 🛠️ Исправления и повышение стабильности
* Критических дефектов и регрессий за период фазы не зафиксировано.

---

### 📦 Загрузки и контрольные суммы (SHA-256)

| Файл | Назначение | Размер | Контрольная сумма (SHA-256) |
| :--- | :--- | :--- | :--- |
| `install.py` | Автономный установщик Docs-as-Code (Python 3 stdlib) | 204.3 KB | `554b09c096ef38df49080e20bd3d0928ce2d3b10535ef636e4ec9adfea941abb` |

---

<details>
<summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>

#### 📋 Спецификации и задачи
- [[../Specs/34_TwoTierReleaseNotes/TASK-124-debt-collector-and-artifact-purpose|TASK-124]]: Сбор погашенного техдолга (DEBT-XXX) и колонка «Назначение» для артефактов.
- [[../Specs/34_TwoTierReleaseNotes/TASK-125-two-tier-release-generators-and-details|TASK-125]]: Двухуровневые генераторы generate_release_markdown() и generate_public_release_notes().
- [[../Specs/34_TwoTierReleaseNotes/TASK-126-two-tier-contract-tests-and-details-lint|TASK-126]]: Контрактные тесты двухуровневых заметок и регрессия викиссылок внутри <details>.
- [[../Specs/34_TwoTierReleaseNotes/TASK-127-skill-living-spec-bundle-and-e2e|TASK-127]]: Синхронизация /kb-release, Living Spec, пересборка install.py и E2E-тесты.

#### 🐛 Исправленные дефекты
- Критических дефектов и регрессий за период фазы не зафиксировано.

#### 🏛️ Архитектурные решения (ADR)
- [[../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]: Архитектура Zero Dependencies на стандартной библиотеке Python 3.
- [[../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]]: Исключение секции архитектурных решений (ADR) из публичных релизных заметок в пользу чистого сигнала (High-SNR Release Notes).
- [[../../03_Decisions_ADR/ADR-0029-fine-grained-task-symbol-contracts-and-line-drift-rejection|ADR-0029]]: Символьные контракты скоупа задач (Symbolic Scope) и отказ от фиксации номеров строк (Line Drift Prevention).
- [[../../03_Decisions_ADR/ADR-0033-plain-language-contract|ADR-0033]]: Контракт простого языка: пользователь — не разработчик.
- [[../../03_Decisions_ADR/ADR-0034-user-centric-release-notes-and-collapsible-audit-standard|ADR-0034]]: Стандарт двухуровневых релизных записок: ориентация на пользователя и сворачиваемый технический аудит.

#### 💳 Погашенный технический долг
- Погашенного технического долга в рамках фазы не зафиксировано.

#### 🔍 Проверка целостности артефактов
```bash
# Проверка в PowerShell (Windows)
Get-FileHash -Path dist/install.py -Algorithm SHA256

# Проверка в Bash / macOS / Linux
sha256sum dist/install.py
# или
shasum -a 256 dist/install.py
```

#### 📋 Чеклист верификации и приемки релиза (DoD)
- [x] Все задачи фазы 34 завершены и проверены в `Roadmap.md`.
- [x] Все приемочные тесты (`05_Testing/`) успешно пройдены.
- [x] Целостность базы знаний подтверждена (`python scripts/kb_lint.py --path docs`).
- [x] Все артефакты в `dist/` собраны и контрольные суммы SHA-256 рассчитаны.
- [x] Релизный документ зафиксирован в `docs/02_Tasks/Releases/RELEASE-v0.32.0.md`.

</details>
