---
id: ADR-0038
title: "Архитектурный стандарт Волны 3: Context & Ops (контекстный манифест, doctor/upgrade diff, opt-in resumable state и assess go/clarify/kill)"
status: accepted
date: 2026-12-29
superseded_by: ""
tags:
  - adr
  - architecture
  - wave-3
  - context-and-ops
  - context-manifest
  - doctor
  - upgrade-diff
  - resumable-state
  - kb-research
---

# ADR-0038: Архитектурный стандарт Волны 3 (Context & Ops)

> **Статус:** Принято | **Дата:** 2026-12-29  
> **Первоисточник исследования:** [[../04_Research/RESEARCH-032-wave-3-context-and-ops-architecture|RESEARCH-032: Инженерная архитектура Волны 3]]  
> **Связанные решения:** [[ADR-0001-zero-dependencies-python-stdlib|ADR-0001: Zero Dependencies]], [[ADR-0009-high-snr-token-architecture-and-context-efficiency|ADR-0009: High-SNR Token Architecture]], [[ADR-0035-wave-1-deterministic-navigation-and-task-graph-standard|ADR-0035: Стандарт Волны 1]], [[ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037: Стандарт Волны 2]]

---

## 1. Контекст и проблема

После завершения Волн 1 и 2 (`v0.29.0`–`v0.32.0`) остаются четыре эксплуатационных пробела:
1. Агент при входе в задачу вынужден вручную искать релевантные ADR, исследования, паттерны ошибок и техдолг.
2. У `install.py` нет константы версии, manifest установленных файлов, локальной диагностики дрейфа (`--doctor`) и безопасного предпросмотра обновлений (`--update --dry-run`). Существующий `--report` решает другую задачу (анонимизированный внешний отчёт).
3. Длинные многосессионные задачи не имеют стандартизированного необязательного поля `next_action` для продолжения после сбоя.
4. Воронка `/kb-research` бинарна (`Icebox` vs `rejected`) и не поддерживает промежуточный вердикт `clarify`.

При этом бюджеты `test_16` близки к потолку (`install.py` — `209 184 / 210 000` байт, `templates/` — `~35 КБ`), что требует минималистичных решений без новых обязательных гейтов.

---

## 2. Решение

Приняты четыре согласованных контракта Волны 3 (Zero-Dependencies, Python 3 stdlib):

### 2.1. Контекстный манифест (`scripts/kb_state.py context TASK-XXX`)
* Новая подкоманда `kb_state.py context <TASK-XXX> [--max-items 10] [--format text|json|--json]`.
* Детерминированное ранжирование без embeddings по 4 сигналам:
  1. прямые ссылки / `depends_on` / `parent_plan` (**+10**);
  2. общие пути файлов из секции `## 2.` (**+6**);
  3. общие символы/идентификаторы из секции `## 2.` (**+4**);
  4. пересечение тегов / `component:` со стоп-листом мета-тегов (**+2**).
* Каждый элемент обязан содержать компактный список `reasons` («почему включено»).

### 2.2. Диагностика и предпросмотр обновлений (`install.py`)
* `--report` сохраняется неизменным как анонимизированный отчёт для внешних тикетов.
* Вводятся `HARNESS_VERSION` и корневой manifest `.agent-docs-harness.json` (версия, `sha256` развёрнутых файлов; graceful fallback при отсутствии manifest для legacy-установок).
* `install.py --doctor [--json]` выполняет read-only проверку версии, дрейфа файлов (`ok` / `outdated` / `modified-locally` / `missing`), адаптеров IDE, ключевых реестров и `kb_lint` (exit code `0` или `1`).
* `update_harness()` разделяется на планировщик `plan_update()` и применение; добавляется строго read-only режим `install.py --update --dry-run` (inventory + `unified_diff`).
* Порог размера `install.py` в `test_16` пересматривается обоснованно по фактическому замеру при реализации соответствующей фазы.

### 2.3. Opt-in Resumable State
* Поддержка необязательного поля `next_action:` во frontmatter задачи и опциональной секции `## Current State` для `track: deep` и длинных многосессионных задач.
* `kb_state.py next` показывает `next_action` для текущей `in-progress` задачи, если он задан (обратно совместимо, если не задан).
* **Без нового блокирующего правила `KB-XXX`:** короткие `micro`/`standard` задачи не получают дополнительной церемонии.

### 2.4. Типизированный вердикт в `/kb-research` (`go | clarify | kill`)
* В обеих копиях `TEMPLATE_RESEARCH.md` добавляется поле `verdict: go # go | clarify | kill` и компактная секция критериев пересмотра.
* Маршрутизация `/kb-research`: `go` → ADR (при необходимости) + Icebox; `clarify` → `status: in-progress` + открытые вопросы/spike (без засорения Icebox); `kill` → rejected ADR + «Отклоненные архитектурные идеи».
* Исторические заметки `RESEARCH-001…RESEARCH-031` не требуют ретроспективной правки.

---

## 3. Отвергнутые варианты
* **Embeddings / векторный индекс** — нарушает [[ADR-0001-zero-dependencies-python-stdlib|ADR-0001]].
* **Объединение `--doctor` с `--report`** — смешивает локальный diff с анонимизированным отчётом.
* **Обязательный `## Current State` и новый гейт `KB-021` для всех задач** — нарушает Right-Sizing из [[ADR-0037-wave-2-quality-and-evidence-standard|ADR-0037]] и раздувает `TEMPLATE_TASK.md`.
* **Ретроспективная правка всех прошлых `RESEARCH-*.md`** — избыточный дифф без пользы.

---

## 4. Последствия

### Плюсы:
* Детерминированный, объяснимый (`reasons`) подбор контекста без внешних зависимостей.
* Безопасные обновления и честная диагностика дрейфа для реальных пользователей инсталлятора.
* Отсутствие роста бюрократии для типовых задач и сохранение 100% обратной совместимости со старыми документами.

### Компромиссы:
* Потребуется обоснованное повышение бюджета `install.py` в `test_16` при реализации `--doctor` и `--update --dry-run`.
* Ручное поддержание `next_action` остаётся ответственностью агента/разработчика на длинных задачах.
