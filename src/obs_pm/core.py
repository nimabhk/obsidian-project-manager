"""Core business logic for Obsidian Project Manager (OPM).
Handles two-file architecture (index.md & board.md), task parsing, telemetry,
and version metadata.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import frontmatter

from obs_pm.backup import backup_file

PRIORITY_MAP = {
    "high": "🔺",
    "medium": "⏫",
    "low": "⏬",
}

PRIORITY_REVERSE_MAP = {
    "🔺": "high",
    "⏫": "medium",
    "⏬": "low",
}


def parse_board_tasks(board_path: Path) -> Dict[str, Any]:
    """
    Parses tasks from Kanban board.md.
    Extracts columns, checkboxes (- [ ] and - [x]), priorities, dates, and times.
    """
    if not board_path.exists():
        return {"total": 0, "done": 0, "pct": 0, "columns": {}}

    content = board_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    columns: Dict[str, List[Dict[str, Any]]] = {}
    current_col = "General"
    columns[current_col] = []

    total = 0
    done = 0

    task_regex = re.compile(r"^\s*-\s*\[([ xX])\]\s*(.*)$")
    col_regex = re.compile(r"^##\s+(.*)$")

    for line in lines:
        col_match = col_regex.match(line)
        if col_match:
            current_col = col_match.group(1).strip()
            if current_col not in columns:
                columns[current_col] = []
            continue

        task_match = task_regex.match(line)
        if task_match:
            status_char = task_match.group(1)
            is_done = status_char in ["x", "X"]
            task_text = task_match.group(2).strip()
            total += 1
            if is_done:
                done += 1

            columns[current_col].append(
                {
                    "raw": line,
                    "text": task_text,
                    "completed": is_done,
                    "column": current_col,
                }
            )

    pct = int(round((done / total) * 100)) if total > 0 else 0
    return {"total": total, "done": done, "pct": pct, "columns": columns}


def list_projects(projects_dir: Path, status_filter: str = "active") -> List[Dict[str, Any]]:
    """
    Scans projects directory and returns telemetry and metadata for all projects.
    """
    if not projects_dir.exists():
        return []

    results = []
    for item in sorted(projects_dir.iterdir()):
        if not item.is_dir():
            continue
        index_file = item / "index.md"
        board_file = item / "board.md"
        if not index_file.exists():
            continue

        try:
            post = frontmatter.load(str(index_file))
            meta = post.metadata
        except Exception:
            continue

        status = meta.get("status", "active")
        if status_filter != "all" and status != status_filter:
            continue

        board_data = parse_board_tasks(board_file)

        project_info = {
            "slug": item.name,
            "title": meta.get("title", item.name),
            "subtype": meta.get("subtype", "general_task"),
            "status": status,
            "priority": meta.get("priority", "medium"),
            "category": meta.get("category", "work"),
            "deadline": meta.get("deadline", ""),
            "version_current": meta.get("version_current", "0.1.0"),
            "version_prod": meta.get("version_prod", "0.0.0"),
            "prod_deployed": meta.get("prod_deployed", False),
            "color": meta.get("color", "#10B981"),
            "local_paths": meta.get("local_paths", []),
            "github_repo": meta.get("github_repo", ""),
            "tasks_total": board_data["total"],
            "tasks_done": board_data["done"],
            "progress_percentage": board_data["pct"],
            "path": str(item),
        }
        results.append(project_info)

    return results


def create_project(
    projects_dir: Path,
    slug: str,
    title: str,
    subtype: str = "general_task",
    priority: str = "medium",
    category: str = "work",
    color: str = "#10B981",
    repo: Optional[str] = None,
    local_path: Optional[str] = None,
    deadline: Optional[str] = None,
    base_model: Optional[str] = None,
    dataset_path: Optional[str] = None,
    author: Optional[str] = None,
    total_pages: Optional[int] = None,
) -> Path:
    """
    Scaffolds a new project directory adhering to the two-file architecture:
    - index.md: Project hub, polymorphic frontmatter, DataviewJS telemetry widget
    - board.md: Kanban task board compatible with obsidian-kanban and obsidian-tasks
    """
    project_dir = projects_dir / slug
    if project_dir.exists():
        raise FileExistsError(f"Project directory already exists: {project_dir}")

    project_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")

    # 1. Build index.md frontmatter & content
    meta: Dict[str, Any] = {
        "type": "project",
        "subtype": subtype,
        "title": title,
        "category": category,
        "status": "active",
        "priority": priority,
        "deadline": deadline if deadline else "",
        "created": today,
        "color": color,
        "version_current": "0.1.0",
        "version_prod": "0.0.0",
        "prod_deployed": False,
        "local_paths": [local_path] if local_path else [],
        "external_links": [],
        "tags": ["project", subtype],
        "people": [],
    }

    if subtype == "coding":
        meta["github_repo"] = repo if repo else ""
        meta["branch_prod"] = "main"
        meta["tech_stack"] = []
        meta["local_repo_path"] = local_path if local_path else ""
        meta["deployment_url"] = ""
    elif subtype == "ai_exp":
        meta["base_model"] = base_model if base_model else ""
        meta["dataset_or_kb_path"] = dataset_path if dataset_path else ""
        meta["eval_score"] = 0
    elif subtype == "book":
        meta["author"] = author if author else ""
        meta["total_pages"] = total_pages if total_pages else 0
        meta["current_page"] = 0
        meta["book_file_path"] = local_path if local_path else ""

    index_body = f"""# {title}

> [!info] Project Status & Telemetry
> ```dataviewjs
> const boardPath = dv.current().file.folder + "/board.md";
> const boardPage = dv.page(boardPath);
> if (boardPage && boardPage.file.tasks) {{
>   const total = boardPage.file.tasks.length;
>   const done = boardPage.file.tasks.where(t => t.completed).length;
>   const pct = total > 0 ? Math.round((done / total) * 100) : 0;
>   const deployedBadge = dv.current().prod_deployed ? "🟢 Live" : "🟠 Staging/WIP";
>   dv.paragraph(`**Progress:** <progress value="${{pct}}" max="100"></progress> **${{pct}}%** (${{done}}/${{total}} tasks) | **Current:** \\`${{dv.current().version_current || "0.1.0"}}\\` | **Prod:** \\`${{dv.current().version_prod || "—"}}\\` (${{deployedBadge}})`);
> }} else {{
>   dv.paragraph("⚠️ Kanban board not found or no tasks registered yet.");
> }}
> ```

## Quick Access & Resources
- **Task Board (Kanban):** [[board|Open Kanban Board]]
- **Local Path:** `$= dv.current().local_paths && dv.current().local_paths[0] ? dv.current().local_paths[0] : "Not set"`
- **GitHub Repository:** `$= dv.current().github_repo ? dv.current().github_repo : "—"`

## Technical Documentation & Notes
- 
"""
    index_post = frontmatter.Post(index_body, **meta)
    index_path = project_dir / "index.md"
    index_path.write_text(frontmatter.dumps(index_post), encoding="utf-8")

    # 2. Build board.md
    board_content = f"""---
kanban-plugin: basic
type: reference
title: "Kanban Board - {title}"
tags:
  - kanban
  - project-board
---

## Backlog

- [ ] Define initial architecture and milestones #setup ⏫ 📅 {today}


## Todo



## In Progress



## Review / Testing



## Done

**Completed**


%% kanban:settings
```
{{"kanban-plugin":"basic","show-checkboxes":true,"hide-tags-in-title":false}}
```
%%
"""
    board_path = project_dir / "board.md"
    board_path.write_text(board_content, encoding="utf-8")

    return project_dir


def task_add(
    board_path: Path,
    vault_root: Path,
    column: str,
    text: str,
    priority: Optional[str] = None,
    due: Optional[str] = None,
    time: Optional[str] = None,
    tags: Optional[str] = None,
) -> str:
    """
    Appends a new task to the specified Kanban column in board.md.
    Enforces Layer-1 backup before mutation.
    """
    if not board_path.exists():
        raise FileNotFoundError(f"Board file not found: {board_path}")

    backup_file(board_path, vault_root)

    task_parts = ["- [ ]", text]
    if tags:
        tags_list = [f"#{t.strip().lstrip('#')}" for t in tags.split(",") if t.strip()]
        if tags_list:
            task_parts.append(" ".join(tags_list))
    if priority and priority in PRIORITY_MAP:
        task_parts.append(PRIORITY_MAP[priority])
    if due:
        task_parts.append(f"📅 {due}")
    if time:
        task_parts.append(f"⏰ {time}")

    new_task_line = " ".join(task_parts)

    content = board_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    target_header = f"## {column.strip()}"
    found_header = False
    insert_idx = -1

    for i, line in enumerate(lines):
        if line.strip().lower() == target_header.lower():
            found_header = True
            insert_idx = i + 1
            while insert_idx < len(lines) and lines[insert_idx].strip() == "":
                insert_idx += 1
            break

    if not found_header:
        # Insert new column before %% kanban:settings
        settings_idx = -1
        for i, line in enumerate(lines):
            if "%% kanban:settings" in line:
                settings_idx = i
                break
        if settings_idx != -1:
            lines.insert(settings_idx, "")
            lines.insert(settings_idx + 1, target_header)
            lines.insert(settings_idx + 2, "")
            lines.insert(settings_idx + 3, new_task_line)
            lines.insert(settings_idx + 4, "")
        else:
            lines.append("")
            lines.append(target_header)
            lines.append("")
            lines.append(new_task_line)
    else:
        lines.insert(insert_idx, new_task_line)

    board_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return new_task_line


def task_move(
    board_path: Path,
    vault_root: Path,
    match: str,
    to_column: str,
    complete: bool = False,
) -> str:
    """
    Moves a task matching substring to another Kanban column.
    Marks [x] completed if moved to Done or complete=True.
    Enforces Layer-1 backup before mutation.
    """
    if not board_path.exists():
        raise FileNotFoundError(f"Board file not found: {board_path}")

    backup_file(board_path, vault_root)

    content = board_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    matched_idx = -1
    matched_line = ""
    for i, line in enumerate(lines):
        if re.match(r"^\s*-\s*\[[ xX]\]", line) and match.lower() in line.lower():
            matched_idx = i
            matched_line = line
            break

    if matched_idx == -1:
        raise ValueError(f"No task matching '{match}' found in {board_path}")

    lines.pop(matched_idx)

    is_to_done = (to_column.strip().lower() == "done") or complete
    if is_to_done:
        new_task_line = re.sub(r"^\s*-\s*\[ \]", "- [x]", matched_line)
    else:
        new_task_line = re.sub(r"^\s*-\s*\[[xX]\]", "- [ ]", matched_line)

    target_header = f"## {to_column.strip()}"
    found_header = False
    insert_idx = -1
    for i, line in enumerate(lines):
        if line.strip().lower() == target_header.lower():
            found_header = True
            insert_idx = i + 1
            while insert_idx < len(lines) and lines[insert_idx].strip() == "":
                insert_idx += 1
            break

    if not found_header:
        settings_idx = -1
        for i, line in enumerate(lines):
            if "%% kanban:settings" in line:
                settings_idx = i
                break
        if settings_idx != -1:
            lines.insert(settings_idx, "")
            lines.insert(settings_idx + 1, target_header)
            lines.insert(settings_idx + 2, "")
            lines.insert(settings_idx + 3, new_task_line)
        else:
            lines.append("")
            lines.append(target_header)
            lines.append("")
            lines.append(new_task_line)
    else:
        lines.insert(insert_idx, new_task_line)

    board_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return new_task_line


def bump_version(
    index_path: Path,
    vault_root: Path,
    current: Optional[str] = None,
    prod: Optional[str] = None,
    deployed: Optional[bool] = None,
) -> Dict[str, Any]:
    """
    Updates development version, production version, and deployment status.
    Enforces Layer-1 backup before mutation.
    """
    if not index_path.exists():
        raise FileNotFoundError(f"index.md not found: {index_path}")

    backup_file(index_path, vault_root)

    post = frontmatter.load(str(index_path))
    if current is not None:
        post.metadata["version_current"] = current
    if prod is not None:
        post.metadata["version_prod"] = prod
    if deployed is not None:
        post.metadata["prod_deployed"] = deployed

    index_path.write_text(frontmatter.dumps(post), encoding="utf-8")
    return {
        "version_current": post.metadata.get("version_current"),
        "version_prod": post.metadata.get("version_prod"),
        "prod_deployed": post.metadata.get("prod_deployed"),
    }
