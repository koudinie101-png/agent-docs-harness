---
id: RELEASE-v0.30.0
title: "Релиз v0.30.0: Фаза 32"
version: "0.30.0"
phase: 32
status: completed
date: 2026-12-15
git_tag: "v0.30.0"
github_release_url: "https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.30.0"
mode: "github"
artifacts:
  - name: "install.py"
    path: "dist/install.py"
    size: "194.7 KB"
    sha256: "a4984b87b66c774ffeaecdc0baf0fd51a2bed143ae4b1f231461646a9f89b017"
tags:
  - release
  - changelog
  - v0.30.0
kanban: "[[../Kanban|Канбан-доска]]"
roadmap: "[[../Roadmap|Дорожная карта]]"
---

# 🚀 Релиз v0.30.0: Фаза 32

> **Версия:** v0.30.0  
> **Фаза:** 32  
> **Дата:** 2026-12-15  
> **Режим публикации:** GitHub Release  
> **Git Tag:** `v0.30.0`  
> **Дорожная карта:** [[../Roadmap|Дорожная карта]]  

---

## 📋 Обзор релиза (Executive Summary)
Фаза 32: трехтрековая матрица Right-Sizing (micro/standard/deep, правило KB-020), Spec Quality Gate (чек-лист ТЗ, маркеры [NEEDS CLARIFICATION] и блокирующее правило KB-016), синхронизация скиллов, корпуса правил, шаблонов и Living Spec.

---

## 🚀 Что нового (Release Notes)

### ✨ Новые возможности (Features)
- [[../Specs/32_RightSizing/TASK-116-right-sizing-matrix-and-kb020|TASK-116]]: Матрица Right-Sizing, поле track и правило линтера KB-020 (Deep-Risk Guard).
- [[../Specs/32_RightSizing/TASK-117-spec-quality-gate-and-kb016|TASK-117]]: Spec Quality Gate: маркеры [NEEDS CLARIFICATION], чек-лист ТЗ и правило KB-016.
- [[../Specs/32_RightSizing/TASK-118-skills-behavior-and-rules-corpus|TASK-118]]: Поведение скиллов, онбординг и корпус правил rules/AGENTS_CORE.md.
- [[../Specs/32_RightSizing/TASK-119-bundle-e2e-and-living-spec|TASK-119]]: Сборка монолита install.py, E2E тесты доставки и актуализация Living Spec.

### 🐛 Исправленные дефекты (Bug Fixes)
- [[../Bugs/BUG-014-pre-commit-hooks-manifest-count-mismatch|BUG-014]]: Несоответствие количества хуков в test_pre_commit_hooks после добавления kb-lint-fix.

### 🏛️ Архитектурные решения (ADR)
- [[../../03_Decisions_ADR/ADR-0022-chat-first-vibe-coder-dx-and-human-guardrails|ADR-0022]]: Архитектура Chat-First DX и адаптация Docs-as-Code для вайбкодеров без потери инженерных гарантий.
- [[../../03_Decisions_ADR/ADR-0029-fine-grained-task-symbol-contracts-and-line-drift-rejection|ADR-0029]]: Символьные контракты скоупа задач (Symbolic Scope) и отказ от фиксации номеров строк (Line Drift Prevention).
- [[../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]: Архитектурный стандарт Волны 2: Quality & Evidence (Right-Sizing, Spec Quality Gate, трассировка сценариев, двухстадийное ревью и дельта-спецификации).

---

## 📦 Релизные артефакты и контрольные суммы (SHA-256)

| Файл | Размер | Контрольная сумма (SHA-256) | Расположение |
| :--- | :--- | :--- | :--- |
| `install.py` | 194.7 KB | `a4984b87b66c774ffeaecdc0baf0fd51a2bed143ae4b1f231461646a9f89b017` | `dist/install.py` |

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
- [x] Все задачи фазы 32 завершены и проверены в `Roadmap.md`.
- [x] Все приемочные тесты (`05_Testing/`) успешно пройдены.
- [x] Целостность базы знаний подтверждена (`python scripts/kb_lint.py --path docs`).
- [x] Все артефакты в `dist/` собраны и контрольные суммы SHA-256 рассчитаны.
- [x] Релизный документ зафиксирован в `docs/02_Tasks/Releases/RELEASE-v0.30.0.md`.
