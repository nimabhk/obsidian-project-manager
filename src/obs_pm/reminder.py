"""Cross-platform background reminder engine for OPM.
Dispatches native OS notifications when tasks are due or overdue.
Runs independently of Obsidian.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def get_cache_dir() -> Path:
    """Returns platform-specific cache directory."""
    if sys.platform == "win32":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / "obs-pm"
        return Path.home() / "AppData" / "Local" / "obs-pm"

    xdg_cache = os.environ.get("XDG_CACHE_HOME")
    if xdg_cache:
        return Path(xdg_cache) / "obs-pm"
    return Path.home() / ".cache" / "obs-pm"


def get_cache_file() -> Path:
    return get_cache_dir() / "notified_tasks.json"


def load_notified_cache() -> Dict[str, Any]:
    cache_file = get_cache_file()
    if not cache_file.exists():
        return {}
    try:
        with open(cache_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_notified_cache(data: Dict[str, Any]) -> None:
    cache_dir = get_cache_dir()
    cache_dir.mkdir(parents=True, exist_ok=True)
    with open(get_cache_file(), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def send_notification(title: str, text: str, subtitle: str = "OPM Task Reminder") -> bool:
    """
    Dispatches a native desktop notification across macOS, Linux, and Windows.
    """
    clean_title = title.replace('"', '\\"').replace("'", "'")
    clean_text = text.replace('"', '\\"').replace("'", "'")
    clean_subtitle = subtitle.replace('"', '\\"').replace("'", "'")

    try:
        if sys.platform == "darwin":
            # macOS: osascript notification with Glass chime
            script = (
                f'display notification "{clean_text}" '
                f'with title "{clean_title}" '
                f'subtitle "{clean_subtitle}" '
                f'sound name "Glass"'
            )
            subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
            return True

        elif sys.platform.startswith("linux"):
            # Linux: notify-send
            cmd = ["notify-send", f"{clean_title} - {clean_subtitle}", clean_text]
            subprocess.run(cmd, check=True, capture_output=True)
            return True

        elif sys.platform == "win32":
            # Windows: PowerShell toast / balloon tooltip fallback
            ps_script = f"""
            [reflection.assembly]::loadwithpartialname('System.Windows.Forms') | Out-Null
            $notify = New-Object System.Windows.Forms.NotifyIcon
            $notify.Icon = [System.Drawing.SystemIcons]::Information
            $notify.Visible = $True
            $notify.ShowBalloonTip(5000, '{clean_title}', '{clean_text}', [System.Windows.Forms.ToolTipIcon]::Info)
            Start-Sleep -Seconds 2
            $notify.Dispose()
            """
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True, capture_output=True)
            return True

        else:
            print(f"[OPM Reminder] {title} ({subtitle}): {text}")
            return True

    except Exception as e:
        print(f"Failed to dispatch desktop notification: {e}", file=sys.stderr)
        return False


def scan_vault_reminders(projects_dir: Path) -> List[Tuple[str, str, str, str, str, str]]:
    """
    Scans board.md files in the projects directory for due tasks.
    Returns list of tuples: (project_name, clean_desc, due_date, due_time, task_sig, raw_line)
    """
    if not projects_dir.exists():
        return []

    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    now_hm = now.strftime("%H:%M")

    # Regex: uncompleted task with calendar icon and optional clock icon
    task_regex = re.compile(
        r"^\s*-\s*\[ \]\s*(.*?)(?:📅\s*(\d{4}-\d{2}-\d{2}))(?:\s*⏰\s*(\d{2}:\d{2}))?.*$"
    )

    due_tasks = []

    for project_dir in sorted(projects_dir.iterdir()):
        if not project_dir.is_dir():
            continue
        board_file = project_dir / "board.md"
        if not board_file.exists():
            continue

        project_name = project_dir.name
        content = board_file.read_text(encoding="utf-8")

        for line in content.splitlines():
            if "📅" not in line:
                continue

            match = task_regex.match(line)
            if not match:
                continue

            raw_desc = match.group(1).strip()
            # Clean emojis and tags for cleaner notification display
            clean_desc = re.sub(r"[⏫🔺⏬#\w]+", "", raw_desc).strip()
            if not clean_desc:
                clean_desc = raw_desc

            due_date = match.group(2)
            due_time = match.group(3) if match.group(3) else "09:00"

            # Check if task is due or overdue
            is_due = False
            if due_date < today_str:
                is_due = True
            elif due_date == today_str and due_time <= now_hm:
                is_due = True

            if not is_due:
                continue

            sig_raw = f"{project_name}:{due_date}:{due_time}:{raw_desc}"
            task_sig = hashlib.sha256(sig_raw.encode("utf-8")).hexdigest()

            due_tasks.append((project_name, clean_desc, due_date, due_time, task_sig, line))

    return due_tasks


def scan_and_notify(projects_dir: Path) -> int:
    """
    Scans for due tasks and sends notifications for ones not yet notified today.
    """
    notified = load_notified_cache()
    due_tasks = scan_vault_reminders(projects_dir)
    sent_count = 0
    updated = False

    now = datetime.now()

    for project_name, clean_desc, due_date, due_time, task_sig, _ in due_tasks:
        if task_sig in notified:
            continue

        title = f"Project Reminder: {project_name}"
        msg = f"{clean_desc} (Due: {due_date} {due_time})"
        subtitle = "Due Task"

        if send_notification(title, msg, subtitle):
            notified[task_sig] = {
                "project": project_name,
                "task": clean_desc,
                "due_date": due_date,
                "due_time": due_time,
                "notified_at": now.isoformat(),
            }
            sent_count += 1
            updated = True
            print(f"Notification sent for [{project_name}]: {clean_desc}")

    if updated:
        save_notified_cache(notified)

    return sent_count
