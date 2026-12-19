---
id: RELEASE-v0.31.0
title: "Релиз v0.31.0: Фаза 33"
version: "0.31.0"
phase: 33
status: completed
date: 2026-12-19
git_tag: "v0.31.0"
github_release_url: "https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.31.0"
mode: "github"
artifacts:
  - name: "install.py"
    path: "dist/install.py"
    size: "200.8 KB"
    sha256: "2577fd6f737f657370d368503a7af285a0e239c098a9b9f36777b5d9e692a562"
tags:
  - release
  - changelog
  - v0.31.0
kanban: "[[../Kanban|Канбан-доска]]"
roadmap: "[[../Roadmap|Дорожная карта]]"
---

# 🚀 Релиз v0.31.0: Фаза 33

> **Версия:** v0.31.0  
> **Фаза:** 33  
> **Дата:** 2026-12-19  
> **Режим публикации:** GitHub Release  
> **Git Tag:** `v0.31.0`  
> **Дорожная карта:** [[../Roadmap|Дорожная карта]]  

---

## 📋 Обзор релиза (Executive Summary)
Официальный релиз v0.31.0 по завершении Фазы 33.

---

## 🚀 Что нового (Release Notes)

### ✨ Новые возможности (Features)
- [[../Specs/33_Wave2Completion/TASK-120-scenario-test-traceability-and-kb017|TASK-120]]: Матрица трассировки «сценарий → тест» (KB-017).
- [[../Specs/33_Wave2Completion/TASK-121-review-and-convergence-gate-kb018|TASK-121]]: Двухстадийная приёмка и Convergence Gate (KB-018).
- [[../Specs/33_Wave2Completion/TASK-122-delta-specs-and-kb019|TASK-122]]: Delta-спеки для brownfield (KB-019).
- [[../Specs/33_Wave2Completion/TASK-123-skills-rules-living-spec-and-e2e|TASK-123]]: Синхронизация скиллов, правил, Living Spec и E2E-тесты доставки (Финал Фазы 33).

### 🐛 Исправленные дефекты (Bug Fixes)
- Критических дефектов и регрессий за период фазы не зафиксировано.

### 🏛️ Архитектурные решения (ADR)
- [[../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]: Архитектура Zero Dependencies на стандартной библиотеке Python 3.
- [[../../03_Decisions_ADR/ADR-0029-fine-grained-task-symbol-contracts-and-line-drift-rejection|ADR-0029]]: Символьные контракты скоупа задач (Symbolic Scope) и отказ от фиксации номеров строк (Line Drift Prevention).
- [[../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]: Архитектурный стандарт Волны 2: Quality & Evidence (Right-Sizing, Spec Quality Gate, трассировка сценариев, двухстадийное ревью и дельта-спецификации).

---

## 📦 Релизные артефакты и контрольные суммы (SHA-256)

| Файл | Размер | Контрольная сумма (SHA-256) | Расположение |
| :--- | :--- | :--- | :--- |
| `install.py` | 200.8 KB | `2577fd6f737f657370d368503a7af285a0e239c098a9b9f36777b5d9e692a562` | `dist/install.py` |

---

## 🔍 Инструкция по проверке целостности артефактов

```bash
# Проверка в PowerShell (Windows)
Get-FileHash -Path dist/install.py -Algorithm SHA256

# Проверка в Bash / macOS / Linux
sha256sum dist/install.py
# или
shasum -a 256 dist/install.py
```

---

## 📋 Чеклист верификации и приемки релиза
- [x] Все задачи фазы 33 завершены и проверены в `Roadmap.md`.
- [x] Все приемочные тесты (`05_Testing/`) успешно пройдены.
- [x] Целостность базы знаний подтверждена (`python scripts/kb_lint.py --path docs`).
- [x] Все артефакты в `dist/` собраны и контрольные суммы SHA-256 рассчитаны.
- [x] Релизный документ зафиксирован в `docs/02_Tasks/Releases/RELEASE-v0.31.0.md`.
