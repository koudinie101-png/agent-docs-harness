#!/usr/bin/env python3
"""
Knowledge Base State & Deterministic Navigation Utility for Docs-as-Code Vaults.
Resolves project state, task dependencies, and single next action for developers and AI agents.
Zero external dependencies (uses standard Python 3 library only).
"""

import sys
import os
import re
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _clean_id(raw: str) -> str:
    cleaned = raw.strip().strip("'\"")
    if cleaned.startswith("[[") and cleaned.endswith("]]"):
        cleaned = cleaned[2:-2].strip()
        if "|" in cleaned:
            cleaned = cleaned.split("|", 1)[0].strip()
    if "/" in cleaned or "\\" in cleaned:
        cleaned = Path(cleaned).stem
    m = re.match(r"^((?:TASK|BUG)-[0-9A-Za-z_-]+)", cleaned)
    if m:
        return m.group(1)
    return cleaned.strip()


def _normalize_status(raw: str) -> str:
    cleaned = raw.strip().lower()
    cleaned = re.sub(r"\s*#.*$", "", cleaned).strip().strip("'\"")
    if cleaned in ("done", "completed", "resolved", "fixed", "closed", "выполнено"):
        return "done"
    if cleaned in ("in-progress", "in_progress", "in progress", "wip", "в работе"):
        return "in-progress"
    if cleaned in ("planned", "todo", "backlog", "к реализации", "запланировано"):
        return "planned"
    if cleaned in ("cancelled", "canceled", "rejected", "отменено"):
        return "cancelled"
    return cleaned


def parse_frontmatter(content: str) -> Dict[str, Any]:
    """Extracts metadata dictionary from document YAML frontmatter."""
    if not content.startswith("---"):
        return {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}
    fm = parts[1]

    data: Dict[str, Any] = {}

    # id
    m_id = re.search(r"^id:\s*([^\s#]+)", fm, re.MULTILINE)
    if m_id:
        data["id"] = _clean_id(m_id.group(1))

    # title
    m_title = re.search(r"^title:\s*(.+)$", fm, re.MULTILINE)
    if m_title:
        title_raw = m_title.group(1).strip()
        title_raw = re.sub(r"\s*#.*$", "", title_raw)  # remove trailing comment
        title_raw = title_raw.strip().strip("'\"")
        data["title"] = title_raw
    else:
        data["title"] = data.get("id", "")

    # status
    m_status = re.search(r"^status:\s*(.+)$", fm, re.MULTILINE)
    if m_status:
        data["status"] = _normalize_status(m_status.group(1))
    else:
        data["status"] = "unknown"

    # type
    m_type = re.search(r"^type:\s*([^\s#]+)", fm, re.MULTILINE)
    if m_type:
        data["type"] = m_type.group(1).strip().lower()
    else:
        data["type"] = "task" if data.get("id", "").startswith("TASK-") else "bug"

    # phase / target_phase
    m_phase = re.search(r"^(?:phase|target_phase):\s*([^\s#]+)", fm, re.MULTILINE)
    if m_phase:
        val = m_phase.group(1).strip().strip("'\"")
        try:
            data["phase"] = int(val)
        except ValueError:
            data["phase"] = val
    else:
        data["phase"] = None

    # release_blocker
    m_blocker = re.search(r"^release_blocker:\s*([^\s#]+)", fm, re.MULTILINE)
    if m_blocker:
        val_blocker = m_blocker.group(1).strip().lower()
        data["release_blocker"] = val_blocker in ("true", "yes", "1")
    else:
        data["release_blocker"] = False

    # target_release
    m_rel = re.search(r"^target_release:\s*([^\s#]+)", fm, re.MULTILINE)
    if m_rel:
        data["target_release"] = m_rel.group(1).strip().strip("'\"")

    # depends_on
    deps: List[str] = []
    m_inline = re.search(r"^\s*depends_on:\s*\[(.*)\]\s*$", fm, re.MULTILINE)
    if m_inline:
        raw_items = m_inline.group(1).split(",")
        for item in raw_items:
            clean = _clean_id(item)
            if clean:
                deps.append(clean)
    else:
        m_block = re.search(r"^\s*depends_on:\s*\n((?:\s*-\s*[^\n]+\n?)+)", fm, re.MULTILINE)
        if m_block:
            for line in m_block.group(1).splitlines():
                m_item = re.match(r"^\s*-\s*(.+)$", line)
                if m_item:
                    clean = _clean_id(m_item.group(1))
                    if clean:
                        deps.append(clean)
    data["depends_on"] = deps

    return data


def _find_docs_root(specified_path: Optional[str] = None) -> Path:
    """Locates the docs root directory based on user input or auto-detection."""
    if specified_path:
        p = Path(specified_path).resolve()
        if p.is_dir():
            if (p / "02_Tasks").is_dir():
                return p
            if (p / "docs" / "02_Tasks").is_dir():
                return p / "docs"
            return p
        raise FileNotFoundError(f"Specified docs path not found: {specified_path}")

    cwd = Path.cwd().resolve()
    candidates = [
        cwd / "docs",
        cwd,
        cwd.parent / "docs",
    ]
    for c in candidates:
        if c.is_dir() and (c / "02_Tasks").is_dir():
            return c

    # Fallback to cwd / "docs"
    return cwd / "docs"


def _normalize_rel_path(p: Path, base_dir: Path) -> str:
    """Creates a normalized forward-slash path relative to repo or base dir."""
    repo_root = base_dir.parent if base_dir.name == "docs" else base_dir
    try:
        rel = p.relative_to(repo_root)
        return str(rel).replace("\\", "/")
    except ValueError:
        try:
            rel = p.relative_to(base_dir)
            return ("docs/" + str(rel)).replace("\\", "/")
        except ValueError:
            return str(p).replace("\\", "/")


def scan_tasks_and_bugs(docs_root: Path) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """
    Scans docs_root for all task specifications and defect reports.
    Returns:
        (tasks_dict, bugs_dict) mapped by canonical ID.
    """
    tasks: Dict[str, Dict[str, Any]] = {}
    bugs: Dict[str, Dict[str, Any]] = {}

    specs_dir = docs_root / "02_Tasks" / "Specs"
    if specs_dir.is_dir():
        for f in sorted(specs_dir.rglob("*.md")):
            if f.name.startswith("TEMPLATE_") or "00_Templates" in f.parts:
                continue
            try:
                content = f.read_text(encoding="utf-8")
            except Exception:
                continue
            fm = parse_frontmatter(content)
            if not fm:
                continue
            task_id = fm.get("id") or f.stem
            fm["file_path"] = f
            fm["rel_path"] = _normalize_rel_path(f, docs_root)
            tasks[task_id] = fm

    bugs_dir = docs_root / "02_Tasks" / "Bugs"
    if bugs_dir.is_dir():
        for f in sorted(bugs_dir.rglob("*.md")):
            if f.name.startswith("TEMPLATE_") or "00_Templates" in f.parts:
                continue
            try:
                content = f.read_text(encoding="utf-8")
            except Exception:
                continue
            fm = parse_frontmatter(content)
            if not fm:
                continue
            bug_id = fm.get("id") or f.stem
            fm["file_path"] = f
            fm["rel_path"] = _normalize_rel_path(f, docs_root)
            bugs[bug_id] = fm

    return tasks, bugs


def is_task_ready(
    task: Dict[str, Any],
    all_tasks: Dict[str, Dict[str, Any]],
    all_bugs: Dict[str, Dict[str, Any]],
) -> Tuple[bool, List[str]]:
    """
    Checks if a planned task has all dependencies satisfied.
    Returns:
        (is_ready, list_of_unmet_dependencies)
    """
    if task.get("status") != "planned":
        return False, []

    missing: List[str] = []
    deps = task.get("depends_on", [])
    for dep in deps:
        if dep in all_tasks:
            dep_status = all_tasks[dep].get("status")
            if dep_status != "done":
                missing.append(dep)
        elif dep in all_bugs:
            dep_status = all_bugs[dep].get("status")
            if dep_status not in ("fixed", "closed", "done"):
                missing.append(dep)
        else:
            missing.append(dep)

    return len(missing) == 0, missing


def extract_next_action(file_path: Path) -> str:
    """Extracts optional next_action from YAML frontmatter or ## Current State section."""
    try:
        content = Path(file_path).read_text(encoding="utf-8")
    except Exception:
        return ""

    # Priority 1: YAML frontmatter next_action
    fm = _extract_raw_frontmatter(content)
    if fm:
        m_fm = re.search(r"^next_action:\s*(.+)$", fm, re.MULTILINE)
        if m_fm:
            val = re.sub(r"\s+#.*$", "", m_fm.group(1)).strip().strip("'\"")
            if val.lower() not in ("", "null", "none", "~"):
                return val

    # Priority 2: ## Current State / ## Текущее состояние section
    body = content.split("---", 2)[2] if content.startswith("---") and len(content.split("---", 2)) >= 3 else content
    m_sec = re.search(r"^##\s+(?:Current State|Текущее состояние)\b.*$", body, re.MULTILINE | re.IGNORECASE)
    if not m_sec:
        return ""
    rest = body[m_sec.end():]
    m_next = re.search(r"^##\s+", rest, re.MULTILINE)
    section = rest[:m_next.start()] if m_next else rest
    section = _strip_code_fences(section)
    section = re.sub(r"<!--[\s\S]*?-->", "", section)

    for line in section.splitlines():
        m_act = re.match(r"^\s*(?:-\s*)?(?:\*\*)?next_action(?:\*\*)?:\s*(.+)$", line, re.IGNORECASE)
        if m_act:
            val = m_act.group(1).strip().strip("'\"")
            if val.lower() not in ("", "null", "none", "~"):
                return val
    return ""


def resolve_next_action(docs_root: Path) -> Dict[str, Any]:
    """
    Deterministically computes the single next action according to ADR-0035:
    Priority 1: Task with status 'in-progress'.
    Priority 2: Defect with 'release_blocker: true' and unresolved status.
    Priority 3: First planned task whose dependencies are all satisfied.
    Priority 4: Recommendation to release if all tasks are complete.
    Priority 5: Deadlock notification if remaining planned tasks are all blocked.
    Priority 6: Empty state if no tasks exist.
    """
    tasks, bugs = scan_tasks_and_bugs(docs_root)

    if not tasks and not bugs:
        return {
            "status": "empty",
            "action": "no_tasks",
            "target": None,
            "blocked_by": [],
            "message": "Задачи не найдены в каталоге Specs. Создайте первую задачу через /kb-plan или /kb-task.",
        }

    # Helper sort key: (phase or 9999, id)
    def _sort_key(item: Dict[str, Any]) -> Tuple[int, str]:
        p = item.get("phase")
        phase_num = p if isinstance(p, int) else 9999
        return phase_num, item.get("id", "")

    # Priority 1: in-progress tasks
    in_progress_tasks = [t for t in tasks.values() if t.get("status") == "in-progress"]
    if in_progress_tasks:
        in_progress_tasks.sort(key=_sort_key)
        top = in_progress_tasks[0]
        target_payload: Dict[str, Any] = {
            "id": top["id"],
            "title": top["title"],
            "path": top["rel_path"],
            "command": f"/kb-implement {top['id']}",
            "phase": top.get("phase"),
        }
        next_act = extract_next_action(top["file_path"])
        if next_act:
            target_payload["next_action"] = next_act
        return {
            "status": "in-progress",
            "action": "continue_task",
            "target": target_payload,
            "blocked_by": [],
            "message": f"Текущая задача в работе: {top['id']} — {top['title']}. Продолжите выполнение: /kb-implement {top['id']}",
        }

    # Priority 2: release blocker bugs
    open_blocker_bugs = [
        b for b in bugs.values()
        if b.get("release_blocker") is True and b.get("status") not in ("fixed", "closed", "done")
    ]
    if open_blocker_bugs:
        open_blocker_bugs.sort(key=lambda b: (b.get("phase") if isinstance(b.get("phase"), int) else 9999, b.get("id", "")))
        top_bug = open_blocker_bugs[0]
        return {
            "status": "blocked_by_bug",
            "action": "fix_blocker_bug",
            "target": {
                "id": top_bug["id"],
                "title": top_bug["title"],
                "path": top_bug["rel_path"],
                "command": f"/kb-implement {top_bug['id']}",
                "phase": top_bug.get("phase"),
            },
            "blocked_by": [],
            "message": f"Критический дефект блокирует релиз: {top_bug['id']} — {top_bug['title']}. Устраните дефект: /kb-implement {top_bug['id']}",
        }

    # Priority 3: Ready planned tasks
    planned_tasks = [t for t in tasks.values() if t.get("status") == "planned"]
    ready_tasks: List[Dict[str, Any]] = []
    blocked_tasks_info: List[Dict[str, Any]] = []

    for t in planned_tasks:
        ready, missing = is_task_ready(t, tasks, bugs)
        if ready:
            ready_tasks.append(t)
        else:
            blocked_tasks_info.append({
                "task_id": t["id"],
                "missing_dependencies": missing,
            })

    if ready_tasks:
        ready_tasks.sort(key=_sort_key)
        top_ready = ready_tasks[0]
        return {
            "status": "ready",
            "action": "start_task",
            "target": {
                "id": top_ready["id"],
                "title": top_ready["title"],
                "path": top_ready["rel_path"],
                "command": f"/kb-implement {top_ready['id']}",
                "phase": top_ready.get("phase"),
            },
            "blocked_by": [],
            "message": f"Следующая готовая задача: {top_ready['id']} — {top_ready['title']}. Запустите: /kb-implement {top_ready['id']}",
        }

    # Priority 4: All tasks completed (and no blocker bugs)
    if tasks and all(t.get("status") in ("done", "cancelled") for t in tasks.values()):
        return {
            "status": "all_done",
            "action": "release",
            "target": None,
            "blocked_by": [],
            "message": "Все плановые задачи завершены! Рекомендуется провести релиз: /kb-release",
        }

    # Priority 5: Deadlock / Blocked
    if planned_tasks and not ready_tasks:
        return {
            "status": "deadlock",
            "action": "deadlock_blocked",
            "target": None,
            "blocked_by": blocked_tasks_info,
            "message": "Все оставшиеся плановые задачи заблокированы невыполненными зависимостями.",
        }

    # Fallback default
    return {
        "status": "idle",
        "action": "none",
        "target": None,
        "blocked_by": [],
        "message": "Нет активных или готовых задач для выполнения.",
    }


def compute_status_summary(docs_root: Path) -> Dict[str, Any]:
    """Aggregates a complete overview of project tasks, phases, and health."""
    tasks, bugs = scan_tasks_and_bugs(docs_root)

    status_counts: Dict[str, int] = {"done": 0, "in-progress": 0, "planned": 0, "cancelled": 0, "other": 0}
    for t in tasks.values():
        st = t.get("status", "other")
        if st in status_counts:
            status_counts[st] += 1
        else:
            status_counts["other"] += 1

    bug_counts: Dict[str, int] = {"open": 0, "in-progress": 0, "fixed": 0, "closed": 0, "other": 0}
    blocker_bugs_open = 0
    for b in bugs.values():
        st = b.get("status", "other")
        if st in ("done", "fixed"):
            bug_counts["fixed"] += 1
        elif st in bug_counts:
            bug_counts[st] += 1
        else:
            bug_counts["other"] += 1
        if b.get("release_blocker") is True and st not in ("fixed", "closed", "done"):
            blocker_bugs_open += 1

    next_act = resolve_next_action(docs_root)

    # Detect current phase
    current_phase = None
    if next_act.get("target") and next_act["target"].get("phase") is not None:
        current_phase = next_act["target"]["phase"]
    elif tasks:
        # Find highest phase that is in-progress or planned, else highest done
        phases = [t.get("phase") for t in tasks.values() if isinstance(t.get("phase"), int)]
        if phases:
            current_phase = max(phases)

    # Collect ready and blocked lists
    ready_list: List[Dict[str, Any]] = []
    blocked_list: List[Dict[str, Any]] = []
    for t in tasks.values():
        if t.get("status") == "planned":
            ready, missing = is_task_ready(t, tasks, bugs)
            if ready:
                ready_list.append({
                    "id": t["id"],
                    "title": t["title"],
                    "phase": t.get("phase"),
                    "command": f"/kb-implement {t['id']}",
                })
            else:
                blocked_list.append({
                    "id": t["id"],
                    "title": t["title"],
                    "phase": t.get("phase"),
                    "blocked_by": missing,
                })

    ready_list.sort(key=lambda x: (x.get("phase") if isinstance(x.get("phase"), int) else 9999, x["id"]))
    blocked_list.sort(key=lambda x: (x.get("phase") if isinstance(x.get("phase"), int) else 9999, x["id"]))

    return {
        "current_phase": current_phase,
        "total_tasks": len(tasks),
        "tasks_by_status": status_counts,
        "total_bugs": len(bugs),
        "bugs_by_status": bug_counts,
        "open_blocker_bugs": blocker_bugs_open,
        "ready_tasks": ready_list,
        "blocked_tasks": blocked_list,
        "next_action": next_act,
    }


def render_text_next(action_data: Dict[str, Any]) -> str:
    """Formats single next action as human-readable text."""
    status = action_data.get("status")
    target = action_data.get("target")
    message = action_data.get("message", "")

    lines: List[str] = []
    if status == "in-progress" and target:
        lines.append("⏳ ТЕКУЩАЯ ЗАДАЧА В РАБОТЕ:")
        lines.append(f"  • {target['id']}: {target['title']}" + (f" (Фаза {target['phase']})" if target.get('phase') else ""))
        if target.get("next_action"):
            lines.append(f"  • Следующий шаг: {target['next_action']}")
        lines.append(f"  ▶ Продолжить: {target['command']}")
    elif status == "blocked_by_bug" and target:
        lines.append("🚨 КРИТИЧЕСКИЙ БЛОКЕР РЕЛИЗА:")
        lines.append(f"  • {target['id']}: {target['title']}")
        lines.append(f"  ▶ Устранить: {target['command']}")
    elif status == "ready" and target:
        lines.append("🎯 СЛЕДУЮЩАЯ ГОТОВАЯ ЗАДАЧА:")
        lines.append(f"  • {target['id']}: {target['title']}" + (f" (Фаза {target['phase']})" if target.get('phase') else ""))
        lines.append(f"  ▶ Запустить: {target['command']}")
    elif status == "all_done":
        lines.append("🎉 ВСЕ ЗАДАЧИ ВЫПОЛНЕНЫ!")
        lines.append("  ▶ Рекомендуется выпустить релиз: /kb-release")
    elif status == "deadlock":
        lines.append("⚠️ ОБНАРУЖЕНА БЛОКИРОВКА ЗАДАЧ (DEADLOCK):")
        lines.append("  Все оставшиеся плановые задачи ожидают невыполненных зависимостей:")
        for b in action_data.get("blocked_by", []):
            lines.append(f"  • {b['task_id']} ожидает: {', '.join(b['missing_dependencies'])}")
    else:
        lines.append(message)

    return "\n".join(lines)


def render_text_status(summary: Dict[str, Any]) -> str:
    """Formats full status overview as human-readable text."""
    lines: List[str] = []
    lines.append("=" * 60)
    lines.append("📊 СТАТУС ПРОЕКТА (Docs-as-Code State)")
    lines.append("=" * 60)

    cur_phase = summary.get("current_phase")
    lines.append(f"Текущая фаза: {cur_phase if cur_phase is not None else 'Не определена'}")

    ts = summary.get("tasks_by_status", {})
    lines.append(
        f"Задачи (всего {summary.get('total_tasks', 0)}): "
        f"Готово: {ts.get('done', 0)} | "
        f"В работе: {ts.get('in-progress', 0)} | "
        f"Планируется: {ts.get('planned', 0)} | "
        f"Отменено: {ts.get('cancelled', 0)}"
    )

    bs = summary.get("bugs_by_status", {})
    blockers = summary.get("open_blocker_bugs", 0)
    lines.append(
        f"Дефекты (всего {summary.get('total_bugs', 0)}): "
        f"Открыто: {bs.get('open', 0)} | "
        f"В работе: {bs.get('in-progress', 0)} | "
        f"Исправлено: {bs.get('fixed', 0)} "
        f"(Критических блокеров: {blockers})"
    )

    ready = summary.get("ready_tasks", [])
    if ready:
        lines.append("\nГотовы к реализации:")
        for r in ready[:5]:
            p_str = f" (Фаза {r['phase']})" if r.get('phase') is not None else ""
            lines.append(f"  • {r['id']}: {r['title']}{p_str}")
        if len(ready) > 5:
            lines.append(f"  ... и еще {len(ready) - 5} готовых задач")

    blocked = summary.get("blocked_tasks", [])
    if blocked:
        lines.append("\nЗаблокированы зависимостями:")
        for b in blocked[:5]:
            lines.append(f"  • {b['id']}: ожидает [{', '.join(b['blocked_by'])}]")
        if len(blocked) > 5:
            lines.append(f"  ... и еще {len(blocked) - 5} заблокированных задач")

    lines.append("\n" + "-" * 60)
    next_action = summary.get("next_action", {})
    lines.append(render_text_next(next_action))
    lines.append("=" * 60)

    return "\n".join(lines)


CONTEXT_STOP_TAGS = {
    "task", "task/spec", "plan", "bug", "adr", "research", "techdebt",
    "living-spec", "docs-as-code", "feature", "standard", "deep", "micro",
}
_PATH_EXT_RE = re.compile(r"\.(?:py|md|ts|tsx|js|jsx|swift|cs|yml|yaml|json|sh|toml|txt|svg|png)$", re.IGNORECASE)
_SAFE_PATH_RE = re.compile(r"^[A-Za-z0-9_./-]+\.[A-Za-z0-9]{1,8}$")
_STOP_TAG_PREFIX_RE = re.compile(r"^(?:phase[-_]?\d*|wave[-_]?\d*)$", re.IGNORECASE)
_SYMBOL_STOP_WORDS = {
    "task", "tasks", "bugs", "plan", "plans", "title", "status", "type", "name",
    "path", "paths", "file", "files", "text", "json", "yaml", "list", "dict",
    "none", "null", "true", "false", "done", "open", "pass", "fail", "warn",
    "error", "info", "docs", "code", "date", "tags", "note", "item", "items",
    "link", "size", "mode", "main", "self", "test", "tests", "exit", "line",
}


def _is_stop_tag(tag: str) -> bool:
    t = tag.strip().lower().lstrip("#")
    return not t or t in CONTEXT_STOP_TAGS or bool(_STOP_TAG_PREFIX_RE.match(t))


def _extract_raw_frontmatter(content: str) -> str:
    if not content.startswith("---"):
        return ""
    parts = content.split("---", 2)
    return parts[1] if len(parts) >= 3 else ""


def _extract_list_field(fm: str, field: str) -> List[str]:
    """Parses inline [a, b] or block (- item) YAML lists for context scoring."""
    items: List[str] = []
    m_inline = re.search(rf"^\s*{re.escape(field)}:\s*\[(.*)\]\s*$", fm, re.MULTILINE)
    if m_inline:
        for raw in m_inline.group(1).split(","):
            val = raw.strip().strip("'\"").lstrip("#").strip()
            if val:
                items.append(val)
        return items
    m_block = re.search(rf"^\s*{re.escape(field)}:\s*\n((?:\s*-\s*[^\n]+\n?)+)", fm, re.MULTILINE)
    if m_block:
        for line in m_block.group(1).splitlines():
            m_item = re.match(r"^\s*-\s*(.+)$", line)
            if m_item:
                val = re.sub(r"\s+#.*$", "", m_item.group(1)).strip().strip("'\"").lstrip("#").strip()
                if val:
                    items.append(val)
    return items


def _strip_code_fences(text: str) -> str:
    return re.sub(r"```[\s\S]*?```", "", text)


def _extract_section_two(content: str) -> str:
    body = content.split("---", 2)[2] if content.startswith("---") and len(content.split("---", 2)) >= 3 else content
    m = re.search(r"^##\s+2\..*$", body, re.MULTILINE)
    if not m:
        return ""
    rest = body[m.end():]
    m_next = re.search(r"^##\s+", rest, re.MULTILINE)
    return _strip_code_fences(rest[:m_next.start()] if m_next else rest)


def _extract_wikilink_refs(text: str) -> set:
    refs = set()
    for m in re.finditer(r"!?\[\[([^\|\]]+)(?:\|[^\]]+)?\]\]", _strip_code_fences(text)):
        target = m.group(1).strip().replace("\\", "/")
        if target.startswith(("http://", "https://")):
            continue
        clean = target[:-3] if target.endswith(".md") else target
        refs.add(clean.upper())
        stem = Path(clean).stem
        if stem:
            refs.add(stem.upper())
            refs.add(_clean_id(stem).upper())
    return refs


def _extract_task_signals(content: str, fm_raw: str) -> Dict[str, Any]:
    """Extracts 4 deterministic context signals from target task spec."""
    direct_refs = _extract_wikilink_refs(fm_raw) | _extract_wikilink_refs(content)
    fm = parse_frontmatter(content)
    for dep in fm.get("depends_on", []):
        direct_refs.add(dep.upper())

    sec2 = _extract_section_two(content)
    paths: set = set()
    symbols: set = set()
    for m in re.finditer(r"`([^`\n]+)`", sec2):
        tok = m.group(1).strip()
        if not tok or tok.startswith("[") or tok.startswith("#"):
            continue
        norm_tok = tok.replace("\\", "/")
        if _SAFE_PATH_RE.match(norm_tok) and _PATH_EXT_RE.search(norm_tok):
            paths.add(norm_tok.lstrip("./"))
            continue
        if " " in tok or "/" in tok or "\\" in tok:
            continue
        sym = re.sub(r"\(.*$", "", tok).strip().strip(".,:;\"'")
        if len(sym) >= 4 and sym.lower() not in _SYMBOL_STOP_WORDS and re.match(r"^[A-Za-z_][A-Za-z0-9_.]*$", sym):
            symbols.add(sym)
            if "." in sym:
                tail = sym.rsplit(".", 1)[-1]
                if len(tail) >= 4 and tail.lower() not in _SYMBOL_STOP_WORDS:
                    symbols.add(tail)

    raw_tags = _extract_list_field(fm_raw, "tags") + _extract_list_field(fm_raw, "component")
    tags = {t.lower() for t in raw_tags if not _is_stop_tag(t)}
    return {"direct_refs": direct_refs, "paths": paths, "symbols": symbols, "tags": tags}


def _collect_context_candidates(docs_root: Path) -> List[Dict[str, Any]]:
    """Collects markdown notes, TechDebt rows, and memory patterns as context candidates."""
    candidates: List[Dict[str, Any]] = []
    sources = [
        (docs_root / "02_Tasks" / "Specs", "task", True),
        (docs_root / "02_Tasks" / "Bugs", "bug", True),
        (docs_root / "02_Tasks" / "Plans", "plan", False),
        (docs_root / "03_Decisions_ADR", "adr", False),
        (docs_root / "04_Research", "research", False),
    ]
    for directory, c_type, recursive in sources:
        if not directory.is_dir():
            continue
        files = sorted(directory.rglob("*.md") if recursive else directory.glob("*.md"))
        for f in files:
            if f.name.startswith("TEMPLATE_") or "00_Templates" in f.parts:
                continue
            try:
                content = f.read_text(encoding="utf-8")
            except Exception:
                continue
            fm_raw = _extract_raw_frontmatter(content)
            fm = parse_frontmatter(content)
            cid = fm.get("id") or f.stem
            title = fm.get("title") or f.stem
            raw_tags = _extract_list_field(fm_raw, "tags") + _extract_list_field(fm_raw, "component")
            tags = {t.lower() for t in raw_tags if not _is_stop_tag(t)}
            rel_path = _normalize_rel_path(f, docs_root)
            candidates.append({
                "id": cid,
                "type": c_type,
                "title": title,
                "path": rel_path,
                "stem": f.stem,
                "tags": tags,
                "text": content.replace("\\", "/"),
                "path_text": _extract_section_two(content).replace("\\", "/") if c_type in ("task", "bug") else content.replace("\\", "/"),
            })

    # TechDebt.md rows
    techdebt_file = docs_root / "02_Tasks" / "TechDebt.md"
    if techdebt_file.is_file():
        try:
            td_rel = _normalize_rel_path(techdebt_file, docs_root)
            for line in techdebt_file.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped.startswith("|"):
                    continue
                inner = stripped[1:-1] if stripped.endswith("|") else stripped[1:]
                cells = [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", inner)]
                if len(cells) >= 4 and re.match(r"^DEBT-\d+$", cells[0], re.IGNORECASE):
                    candidates.append({
                        "id": cells[0].upper(),
                        "type": "techdebt",
                        "title": cells[3],
                        "path": td_rel,
                        "stem": cells[0].upper(),
                        "tags": {"debt"},
                        "text": stripped.replace("\\", "/"),
                        "path_text": cells[2].replace("\\", "/") + " " + cells[3].replace("\\", "/"),
                    })
        except Exception:
            pass

    # Procedural memory patterns
    patterns_file = docs_root / "06_Memory" / "patterns.md"
    if patterns_file.is_file():
        try:
            pat_rel = _normalize_rel_path(patterns_file, docs_root)
            for line in patterns_file.read_text(encoding="utf-8").splitlines():
                m = re.match(r"^-\s*\[(TRG-\d+)\]\s*(.+)$", line.strip())
                if m:
                    pat_id = m.group(1).upper()
                    body = m.group(2).strip()
                    title = body.split("|", 1)[0].strip()
                    candidates.append({
                        "id": pat_id,
                        "type": "pattern",
                        "title": title,
                        "path": pat_rel,
                        "stem": pat_id,
                        "tags": set(),
                        "text": line.replace("\\", "/"),
                        "path_text": line.replace("\\", "/"),
                    })
        except Exception:
            pass

    return candidates


def build_context_manifest(docs_root: Path, task_id: str, max_items: int = 10) -> Dict[str, Any]:
    """Builds a deterministic, ranked context manifest for a single task or bug."""
    norm_target = _clean_id(task_id).upper()
    tasks, bugs = scan_tasks_and_bugs(docs_root)
    target_entry = None
    for pool in (tasks, bugs):
        for tid, entry in pool.items():
            if tid.upper() == norm_target:
                target_entry = entry
                break
        if target_entry:
            break
    if target_entry is None:
        raise KeyError(f"Task '{task_id}' not found.")

    target_id = target_entry["id"]
    content = Path(target_entry["file_path"]).read_text(encoding="utf-8")
    fm_raw = _extract_raw_frontmatter(content)
    signals = _extract_task_signals(content, fm_raw)
    candidates = _collect_context_candidates(docs_root)

    scored: List[Dict[str, Any]] = []
    for cand in candidates:
        if cand["id"].upper() == target_id.upper():
            continue
        score = 0
        reasons: List[str] = []

        # 1. Direct link (+10)
        cand_keys = {cand["id"].upper(), cand["stem"].upper()}
        path_no_ext = cand["path"][:-3].upper() if cand["path"].endswith(".md") else cand["path"].upper()
        cand_keys.add(path_no_ext)
        if cand_keys & signals["direct_refs"]:
            score += 10
            reasons.append("direct-link")

        # 2. Shared path (+6 each)
        path_hay = cand["path_text"]
        for p in sorted(signals["paths"]):
            if "/" in p:
                matched = (p in path_hay) or (Path(p).name in path_hay and "/" not in Path(p).name and Path(p).name in cand["path_text"])
            else:
                matched = bool(re.search(rf"(?<![A-Za-z0-9_./-]){re.escape(p)}(?![A-Za-z0-9_./-])", path_hay))
            if matched:
                score += 6
                reasons.append(f"shared-path: {p}")

        # 3. Shared symbol (+4 each)
        for sym in sorted(signals["symbols"]):
            if re.search(rf"\b{re.escape(sym)}\b", cand["text"]):
                score += 4
                reasons.append(f"shared-symbol: {sym}")

        # 4. Shared filtered tag/component (+2 each)
        for t in sorted(signals["tags"] & cand["tags"]):
            score += 2
            reasons.append(f"shared-tag: {t}")

        if score > 0:
            scored.append({
                "id": cand["id"],
                "type": cand["type"],
                "title": cand["title"],
                "path": cand["path"],
                "score": score,
                "reasons": reasons,
            })

    scored.sort(key=lambda x: (-x["score"], x["id"]))
    return {
        "target": target_id,
        "title": target_entry.get("title", target_id),
        "max_items": max_items,
        "total_matched": len(scored),
        "items": scored[:max_items],
    }


def render_text_context(manifest: Dict[str, Any]) -> str:
    """Formats context manifest as compact single-line-per-item text."""
    lines = [
        f"CONTEXT: {manifest['target']} — {manifest['title']} "
        f"(showing {len(manifest['items'])} of {manifest['total_matched']})"
    ]
    if not manifest["items"]:
        lines.append("  (No related items found.)")
        return "\n".join(lines)
    for item in manifest["items"]:
        why = ", ".join(item["reasons"][:3])
        lines.append(f"  • [{item['score']}] {item['id']} ({item['type']}) — {item['title']} | why: {why}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    """CLI Entry point for kb_state."""
    parser = argparse.ArgumentParser(
        prog="kb_state",
        description="Docs-as-Code State & Deterministic Navigation Utility",
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="next",
        choices=["next", "status", "context"],
        help="Navigation command: 'next', 'status', or 'context'. Default: next",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=None,
        help="Target TASK-XXX / BUG-XXX ID (required for 'context')",
    )
    parser.add_argument(
        "--max-items",
        type=int,
        default=10,
        help="Maximum items returned by 'context' (default: 10)",
    )
    parser.add_argument(
        "--path",
        default=None,
        help="Path to docs vault (auto-detected if omitted)",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format: 'text' (default) or 'json'",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Shortcut for --format json",
    )

    args = parser.parse_args(argv)

    try:
        docs_root = _find_docs_root(args.path)
    except Exception as e:
        sys.stderr.write(f"ERROR: {e}\n")
        return 1

    output_format = "json" if args.json else args.format

    if args.command == "next":
        res = resolve_next_action(docs_root)
        if output_format == "json":
            sys.stdout.write(json.dumps(res, ensure_ascii=False, indent=2) + "\n")
        else:
            sys.stdout.write(render_text_next(res) + "\n")
        return 0

    elif args.command == "status":
        summary = compute_status_summary(docs_root)
        if output_format == "json":
            sys.stdout.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        else:
            sys.stdout.write(render_text_status(summary) + "\n")
        return 0

    elif args.command == "context":
        if not args.target:
            sys.stderr.write("ERROR: Task ID is required for 'context' command.\n")
            return 1
        if args.max_items < 1:
            sys.stderr.write("ERROR: --max-items must be >= 1.\n")
            return 1
        try:
            manifest = build_context_manifest(docs_root, args.target, max_items=args.max_items)
        except KeyError as e:
            sys.stderr.write(f"ERROR: {e.args[0]}\n")
            return 1
        if output_format == "json":
            sys.stdout.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        else:
            sys.stdout.write(render_text_context(manifest) + "\n")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
