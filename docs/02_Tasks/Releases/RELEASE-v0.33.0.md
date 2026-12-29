---
id: RELEASE-v0.33.0
title: "Релиз v0.33.0: Фаза 35"
version: "0.33.0"
phase: 35
status: completed
date: 2026-12-29
git_tag: "v0.33.0"
github_release_url: "https://github.com/koudinie101-png/agent-docs-harness/releases/tag/v0.33.0"
mode: "github"
artifacts:
  - name: "install.py"
    purpose: "Автономный установщик Docs-as-Code (Python 3 stdlib)"
    path: "dist/install.py"
    size: "209.6 KB"
    sha256: "06b08d5b1d7c5cd00db7b1209be0a2f73c67a1cb9db4a01ba1403a35622ef598"
tags:
  - release
  - changelog
  - v0.33.0
kanban: "[[../Kanban|Канбан-доска]]"
roadmap: "[[../Roadmap|Дорожная карта]]"
---

# 🚀 Релиз v0.33.0: Фаза 35

> **Версия:** v0.33.0  
> **Фаза:** 35  
> **Дата:** 2026-12-29  
> **Режим публикации:** GitHub Release  
> **Git Tag:** `v0.33.0`  
> **Дорожная карта:** [[../Roadmap|Дорожная карта]] | **GitHub Notes:** `dist/RELEASE_NOTES.md`  

Первая фаза Волны 3 (Context & Ops): подбор связанного контекста для задач без внешних сервисов (kb_state context), необязательное сохранение следующего шага для длинных задач и явный вердикт go/clarify/kill в исследованиях.

---

### ✨ Главные новшества
* 🌟 Контекстный манифест kb_state.py context TASK-XXX.
* 🌟 Opt-in Resumable State (next_action / ## Current State) в scripts/kb_state.py.
* 🌟 Assess go/clarify/kill в TEMPLATE_RESEARCH.md и /kb-research.
* 🌟 Интеграция в /kb-implement и Onboarding.md, Living Spec, бандл install.py и E2E-тест test_43.

---

### 🛠️ Исправления и повышение стабильности
* Критических дефектов и регрессий за период фазы не зафиксировано.

---

### 📦 Загрузки и контрольные суммы (SHA-256)

| Файл | Назначение | Размер | Контрольная сумма (SHA-256) |
| :--- | :--- | :--- | :--- |
| `install.py` | Автономный установщик Docs-as-Code (Python 3 stdlib) | 209.6 KB | `06b08d5b1d7c5cd00db7b1209be0a2f73c67a1cb9db4a01ba1403a35622ef598` |

---

<details>
<summary>🛠️ <b>Полный технический журнал изменений (для разработчиков и аудита)</b></summary>

#### 📋 Спецификации и задачи
- [[../Specs/35_ContextAndAssess/TASK-128-kb-state-context-manifest|TASK-128]]: Контекстный манифест kb_state.py context TASK-XXX.
- [[../Specs/35_ContextAndAssess/TASK-129-opt-in-resumable-state|TASK-129]]: Opt-in Resumable State (next_action / ## Current State) в scripts/kb_state.py.
- [[../Specs/35_ContextAndAssess/TASK-130-research-assess-go-clarify-kill|TASK-130]]: Assess go/clarify/kill в TEMPLATE_RESEARCH.md и /kb-research.
- [[../Specs/35_ContextAndAssess/TASK-131-integration-living-spec-bundle-and-e2e|TASK-131]]: Интеграция в /kb-implement и Onboarding.md, Living Spec, бандл install.py и E2E-тест test_43.

#### 🐛 Исправленные дефекты
- Критических дефектов и регрессий за период фазы не зафиксировано.

#### 🏛️ Архитектурные решения (ADR)
- [[../../03_Decisions_ADR/ADR-0001-zero-dependencies-python-stdlib|ADR-0001]]: Архитектура Zero Dependencies на стандартной библиотеке Python 3.
- [[../../03_Decisions_ADR/ADR-0009-high-snr-token-architecture-and-context-efficiency|ADR-0009]]: Архитектура оптимизации токенов и контекстной эффективности (High-SNR Token Architecture).
- [[../../03_Decisions_ADR/ADR-0017-release-notes-adr-exclusion-and-high-snr-standard|ADR-0017]]: Исключение секции архитектурных решений (ADR) из публичных релизных заметок в пользу чистого сигнала (High-SNR Release Notes).
- [[../../03_Decisions_ADR/ADR-0029-fine-grained-task-symbol-contracts-and-line-drift-rejection|ADR-0029]]: Символьные контракты скоупа задач (Symbolic Scope) и отказ от фиксации номеров строк (Line Drift Prevention).
- [[../../03_Decisions_ADR/ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]]: Архитектурный стандарт Волны 2: Quality & Evidence (Right-Sizing, Spec Quality Gate, трассировка сценариев, двухстадийное ревью и дельта-спецификации).
- [[../../03_Decisions_ADR/ADR-0038-wave-3-context-and-ops-standard|ADR-0038]]: Архитектурный стандарт Волны 3: Context & Ops (контекстный манифест, doctor/upgrade diff, opt-in resumable state и assess go/clarify/kill).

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
- [x] Все задачи фазы 35 завершены и проверены в `Roadmap.md`.
- [x] Все приемочные тесты (`05_Testing/`) успешно пройдены.
- [x] Целостность базы знаний подтверждена (`python scripts/kb_lint.py --path docs`).
- [x] Все артефакты в `dist/` собраны и контрольные суммы SHA-256 рассчитаны.
- [x] Релизный документ зафиксирован в `docs/02_Tasks/Releases/RELEASE-v0.33.0.md`.

</details>
