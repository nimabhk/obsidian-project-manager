import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
import pytest

from obs_pm.backup import backup_file
from obs_pm.core import (
    bump_version,
    create_project,
    list_projects,
    parse_board_tasks,
    task_add,
    task_move,
)
from obs_pm.reminder import scan_vault_reminders
from obs_pm.vault import (
    find_vault_upwards,
    load_config,
    resolve_projects_dir,
    resolve_vault,
    save_config,
)


@pytest.fixture
def temp_vault():
    """Creates a temporary Obsidian vault directory structure."""
    temp_dir = Path(tempfile.mkdtemp(prefix="test_vault_")).resolve()
    (temp_dir / ".obsidian").mkdir()
    (temp_dir / "Projects").mkdir()
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_vault_resolution(temp_vault, monkeypatch):
    # Upward resolution
    inside_dir = temp_vault / "Projects" / "sub"
    inside_dir.mkdir(parents=True)
    detected = find_vault_upwards(inside_dir)
    assert detected == temp_vault

    # Explicit vault
    assert resolve_vault(str(temp_vault)) == temp_vault

    # Env var vault
    monkeypatch.setenv("OBSIDIAN_VAULT_ROOT", str(temp_vault))
    assert resolve_vault(None) == temp_vault


def test_projects_dir_resolution(temp_vault):
    projects_dir = resolve_projects_dir(temp_vault)
    assert projects_dir == temp_vault / "Projects"

    # Test PARA 10-Projects fallback
    para_dir = temp_vault / "10-Projects"
    para_dir.mkdir()
    assert resolve_projects_dir(temp_vault) == para_dir


def test_create_project_and_parse(temp_vault):
    projects_dir = temp_vault / "Projects"
    proj_dir = create_project(
        projects_dir=projects_dir,
        slug="test-proj",
        title="Test Project Title",
        subtype="coding",
        priority="high",
        category="work",
        repo="https://github.com/test/test",
    )

    assert proj_dir.exists()
    assert (proj_dir / "index.md").exists()
    assert (proj_dir / "board.md").exists()

    # Parse initial board
    board_data = parse_board_tasks(proj_dir / "board.md")
    assert board_data["total"] == 1
    assert board_data["done"] == 0
    assert board_data["pct"] == 0
    assert "Backlog" in board_data["columns"]

    # List projects
    projects = list_projects(projects_dir, status_filter="active")
    assert len(projects) == 1
    assert projects[0]["slug"] == "test-proj"
    assert projects[0]["title"] == "Test Project Title"
    assert projects[0]["subtype"] == "coding"
    assert projects[0]["priority"] == "high"


def test_task_add_and_move(temp_vault):
    projects_dir = temp_vault / "Projects"
    proj_dir = create_project(
        projects_dir=projects_dir,
        slug="task-proj",
        title="Task Project",
    )
    board_path = proj_dir / "board.md"

    # Add task
    added = task_add(
        board_path=board_path,
        vault_root=temp_vault,
        column="Todo",
        text="Write unit tests",
        priority="high",
        due="2026-10-30",
        time="14:00",
        tags="test,core",
    )
    assert "Write unit tests" in added
    assert "🔺" in added
    assert "📅 2026-10-30" in added
    assert "⏰ 14:00" in added
    assert "#test" in added

    # Move task to In Progress
    task_move(
        board_path=board_path,
        vault_root=temp_vault,
        match="unit tests",
        to_column="In Progress",
    )
    board_data = parse_board_tasks(board_path)
    assert any(t["text"].startswith("Write unit tests") for t in board_data["columns"].get("In Progress", []))

    # Move task to Done (should auto-mark completed)
    task_move(
        board_path=board_path,
        vault_root=temp_vault,
        match="unit tests",
        to_column="Done",
    )
    board_data = parse_board_tasks(board_path)
    done_tasks = board_data["columns"].get("Done", [])
    assert any(t["completed"] for t in done_tasks)


def test_backup_discipline(temp_vault):
    test_file = temp_vault / "Projects" / "dummy.md"
    test_file.write_text("initial content", encoding="utf-8")

    bak = backup_file(test_file, temp_vault)
    assert bak is not None
    assert bak.exists()
    assert bak.read_text(encoding="utf-8") == "initial content"


def test_bump_version(temp_vault):
    projects_dir = temp_vault / "Projects"
    proj_dir = create_project(
        projects_dir=projects_dir,
        slug="version-proj",
        title="Version Project",
    )
    index_path = proj_dir / "index.md"

    res = bump_version(
        index_path=index_path,
        vault_root=temp_vault,
        current="1.2.0",
        prod="1.1.0",
        deployed=True,
    )
    assert res["version_current"] == "1.2.0"
    assert res["version_prod"] == "1.1.0"
    assert res["prod_deployed"] is True


def test_reminder_scanner(temp_vault):
    projects_dir = temp_vault / "Projects"
    proj_dir = create_project(
        projects_dir=projects_dir,
        slug="reminder-proj",
        title="Reminder Project",
    )
    board_path = proj_dir / "board.md"

    # Add an overdue task
    task_add(
        board_path=board_path,
        vault_root=temp_vault,
        column="Todo",
        text="Overdue task item",
        priority="high",
        due="2020-01-01",
        time="08:00",
    )

    reminders = scan_vault_reminders(projects_dir)
    assert len(reminders) >= 1
    overdue_found = any("Overdue task item" in r[1] for r in reminders)
    assert overdue_found
