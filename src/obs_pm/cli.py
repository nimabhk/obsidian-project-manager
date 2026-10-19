"""Command-Line Interface for Obsidian Project Manager (OPM)."""

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Optional

from obs_pm import __version__
from obs_pm.backup import backup_file
from obs_pm.core import (
    bump_version,
    create_project,
    list_projects,
    parse_board_tasks,
    task_add,
    task_move,
)
from obs_pm.reminder import scan_and_notify, send_notification
from obs_pm.vault import (
    get_config_path,
    load_config,
    resolve_projects_dir,
    resolve_vault,
    save_config,
)


def get_vault_and_projects(args) -> tuple[Path, Path]:
    vault_arg = getattr(args, "vault", None)
    projects_arg = getattr(args, "projects_dir", None)
    vault_root = resolve_vault(vault_arg)
    projects_dir = resolve_projects_dir(vault_root, projects_arg)
    return vault_root, projects_dir


def cmd_list(args) -> int:
    try:
        vault_root, projects_dir = get_vault_and_projects(args)
    except Exception as e:
        if args.json:
            print(json.dumps({"error": str(e)}))
        else:
            print(f"Error: {e}", file=sys.stderr)
        return 1

    projects = list_projects(projects_dir, status_filter=args.status)

    if args.json:
        print(json.dumps(projects, ensure_ascii=False, indent=2))
        return 0

    if not projects:
        print(f"No projects found in '{projects_dir}' with status='{args.status}'.")
        return 0

    print(f"{'SLUG':<20} {'SUBTYPE':<12} {'STATUS':<10} {'PROGRESS':<12} {'VERSION':<12} {'TITLE'}")
    print("-" * 85)
    for p in projects:
        progress_str = f"{p['progress_percentage']}% ({p['tasks_done']}/{p['tasks_total']})"
        ver_str = f"{p['version_current']}"
        if p["prod_deployed"]:
            ver_str += " (Live)"
        print(
            f"{p['slug']:<20} {p['subtype']:<12} {p['status']:<10} {progress_str:<12} {ver_str:<12} {p['title']}"
        )
    return 0


def cmd_create(args) -> int:
    try:
        vault_root, projects_dir = get_vault_and_projects(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    try:
        project_path = create_project(
            projects_dir=projects_dir,
            slug=args.slug,
            title=args.title,
            subtype=args.subtype,
            priority=args.priority,
            category=args.category,
            color=args.color,
            repo=args.repo,
            local_path=args.local_path,
            deadline=args.deadline,
            base_model=getattr(args, "base_model", None),
            dataset_path=getattr(args, "dataset_path", None),
            author=getattr(args, "author", None),
            total_pages=getattr(args, "total_pages", None),
        )
        print(f"Successfully created project '{args.slug}' at {project_path}")
        return 0
    except Exception as e:
        print(f"Error creating project: {e}", file=sys.stderr)
        return 1


def cmd_task_add(args) -> int:
    try:
        vault_root, projects_dir = get_vault_and_projects(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    board_path = projects_dir / args.project / "board.md"
    try:
        task_line = task_add(
            board_path=board_path,
            vault_root=vault_root,
            column=args.column,
            text=args.text,
            priority=args.priority,
            due=args.due,
            time=args.time,
            tags=args.tags,
        )
        print(f"Task added to '{args.project}' under [{args.column}]: {task_line}")
        return 0
    except Exception as e:
        print(f"Error adding task: {e}", file=sys.stderr)
        return 1


def cmd_task_move(args) -> int:
    try:
        vault_root, projects_dir = get_vault_and_projects(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    board_path = projects_dir / args.project / "board.md"
    try:
        task_line = task_move(
            board_path=board_path,
            vault_root=vault_root,
            match=args.match,
            to_column=args.to,
            complete=args.complete,
        )
        print(f"Moved task in '{args.project}' to [{args.to}]: {task_line}")
        return 0
    except Exception as e:
        print(f"Error moving task: {e}", file=sys.stderr)
        return 1


def cmd_bump_version(args) -> int:
    try:
        vault_root, projects_dir = get_vault_and_projects(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    index_path = projects_dir / args.project / "index.md"
    deployed_val: Optional[bool] = None
    if args.deployed is not None:
        deployed_val = str(args.deployed).lower() in ["true", "1", "yes"]

    try:
        res = bump_version(
            index_path=index_path,
            vault_root=vault_root,
            current=args.current,
            prod=args.prod,
            deployed=deployed_val,
        )
        print(
            f"Updated version for '{args.project}': "
            f"current={res['version_current']} prod={res['version_prod']} deployed={res['prod_deployed']}"
        )
        return 0
    except Exception as e:
        print(f"Error updating version: {e}", file=sys.stderr)
        return 1


def cmd_reminder(args) -> int:
    if args.test:
        print("Sending test desktop notification...")
        ok = send_notification("OPM Test Reminder", "Obsidian Project Manager reminder service is working!")
        if ok:
            print("Desktop notification dispatched successfully.")
            return 0
        else:
            print("Failed to dispatch notification.", file=sys.stderr)
            return 1

    try:
        vault_root, projects_dir = get_vault_and_projects(args)
        sent = scan_and_notify(projects_dir)
        print(f"Reminder scan complete. {sent} new notification(s) sent.")
        return 0
    except Exception as e:
        print(f"Error during reminder scan: {e}", file=sys.stderr)
        return 1


def cmd_config(args) -> int:
    cfg = load_config()

    if args.show:
        print(f"Config path: {get_config_path()}")
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
        return 0

    modified = False
    if args.set_default_vault:
        p = Path(args.set_default_vault).expanduser().resolve()
        cfg["default_vault"] = str(p)
        print(f"Default vault set to: {p}")
        modified = True

    if args.add_vault:
        alias, vpath = args.add_vault
        p = Path(vpath).expanduser().resolve()
        if "vaults" not in cfg:
            cfg["vaults"] = {}
        cfg["vaults"][alias] = str(p)
        print(f"Vault alias '{alias}' set to: {p}")
        modified = True

    if args.set_projects_dir:
        cfg["projects_dir"] = args.set_projects_dir
        print(f"Default projects directory set to: {args.set_projects_dir}")
        modified = True

    if modified:
        save_config(cfg)
        print("Configuration saved successfully.")
    else:
        # Default show
        print(f"Config path: {get_config_path()}")
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
    return 0


def cmd_init(args) -> int:
    """Initializes vault assets (templates, snippets, fileClasses, dashboard) in target vault."""
    try:
        vault_root = resolve_vault(args.vault)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    print(f"Initializing OPM assets into vault: {vault_root}")

    # Discover packaged vault_assets directory
    package_root = Path(__file__).resolve().parent.parent.parent
    assets_dir = package_root / "vault_assets"

    if not assets_dir.exists():
        # Check if assets are in installed package or repo
        import importlib.resources as pkg_resources
        # Fallback to local search
        print(f"Checking assets at: {assets_dir}")

    dest_templates = vault_root / "Templates"
    dest_snippets = vault_root / ".obsidian" / "snippets"
    dest_fileclasses = vault_root / "_Meta" / "fileClasses"
    dest_mocs = vault_root / "Dashboards"

    dest_templates.mkdir(parents=True, exist_ok=True)
    dest_snippets.mkdir(parents=True, exist_ok=True)
    dest_fileclasses.mkdir(parents=True, exist_ok=True)
    dest_mocs.mkdir(parents=True, exist_ok=True)

    # Copy files
    src_templates = assets_dir / "templates"
    if src_templates.exists():
        for f in src_templates.glob("*.md"):
            shutil.copy2(f, dest_templates / f.name)
            print(f"  + Template: Templates/{f.name}")

    src_snippets = assets_dir / "snippets"
    if src_snippets.exists():
        for f in src_snippets.glob("*.css"):
            shutil.copy2(f, dest_snippets / f.name)
            print(f"  + Snippet: .obsidian/snippets/{f.name}")

    src_fileclasses = assets_dir / "fileClasses"
    if src_fileclasses.exists():
        for f in src_fileclasses.glob("*.md"):
            shutil.copy2(f, dest_fileclasses / f.name)
            print(f"  + FileClass: _Meta/fileClasses/{f.name}")

    src_mocs = assets_dir / "mocs"
    if src_mocs.exists():
        for f in src_mocs.glob("*.md"):
            shutil.copy2(f, dest_mocs / f.name)
            print(f"  + Dashboard: Dashboards/{f.name}")

    print("\nInitialization complete! To activate:")
    print("1. In Obsidian Settings -> Appearance -> CSS snippets: enable 'opm_theme'.")
    print("2. Ensure Dataview and Kanban plugins are installed and enabled.")
    print(f"3. Open Dashboards/Projects-Dashboard.md to view your live projects portfolio.")
    return 0


def main():
    parser = argparse.ArgumentParser(
        prog="obs-pm",
        description="Obsidian Project Manager (OPM) - Offline-First, Agent-Native Project & Task Engine",
    )
    parser.add_argument("--version", action="version", version=f"obs-pm {__version__}")
    parser.add_argument("-v", "--vault", help="Target Obsidian vault path or alias")
    parser.add_argument("--projects-dir", help="Custom projects directory name (e.g. Projects or 10-Projects)")

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # list
    p_list = subparsers.add_parser("list", help="List projects and calculate task progress")
    p_list.add_argument(
        "--status",
        choices=["active", "paused", "done", "archived", "all"],
        default="active",
        help="Filter by project status (default: active)",
    )
    p_list.add_argument("--json", action="store_true", help="Output machine-parseable JSON for AI agents")
    p_list.set_defaults(func=cmd_list)

    # create
    p_create = subparsers.add_parser("create", help="Create a new project workspace")
    p_create.add_argument("--slug", required=True, help="Unique folder slug under projects directory")
    p_create.add_argument("--title", required=True, help="Human-readable project title")
    p_create.add_argument(
        "--subtype",
        choices=["coding", "ai_exp", "book", "general_task"],
        default="general_task",
        help="Project subtype (default: general_task)",
    )
    p_create.add_argument("--priority", choices=["high", "medium", "low"], default="medium", help="Priority")
    p_create.add_argument("--category", choices=["work", "personal"], default="work", help="Category")
    p_create.add_argument("--color", default="#10B981", help="Hex color code (e.g. #10B981)")
    p_create.add_argument("--repo", help="GitHub repository URL")
    p_create.add_argument("--local-path", help="Local repository or document directory path")
    p_create.add_argument("--deadline", help="Target deadline (YYYY-MM-DD)")
    p_create.add_argument("--base-model", help="Base model for ai_exp subtype")
    p_create.add_argument("--dataset-path", help="Dataset path for ai_exp subtype")
    p_create.add_argument("--author", help="Author for book subtype")
    p_create.add_argument("--total-pages", type=int, help="Total pages for book subtype")
    p_create.set_defaults(func=cmd_create)

    # task-add
    p_add = subparsers.add_parser("task-add", help="Add a task to a project's Kanban board")
    p_add.add_argument("--project", required=True, help="Project slug")
    p_add.add_argument("--column", required=True, help="Kanban column name (Backlog, Todo, In Progress, etc.)")
    p_add.add_argument("--text", required=True, help="Task description")
    p_add.add_argument("--priority", choices=["high", "medium", "low"], help="Task priority")
    p_add.add_argument("--due", help="Due date (YYYY-MM-DD)")
    p_add.add_argument("--time", help="Due time (HH:MM)")
    p_add.add_argument("--tags", help="Comma-separated tags (e.g. dev,ui)")
    p_add.set_defaults(func=cmd_task_add)

    # task-move
    p_move = subparsers.add_parser("task-move", help="Move a task between Kanban columns")
    p_move.add_argument("--project", required=True, help="Project slug")
    p_move.add_argument("--match", required=True, help="Substring matching the task text")
    p_move.add_argument("--to", required=True, help="Target Kanban column (e.g. In Progress, Done)")
    p_move.add_argument("--complete", action="store_true", help="Explicitly mark task as completed [x]")
    p_move.set_defaults(func=cmd_task_move)

    # bump-version
    p_bump = subparsers.add_parser("bump-version", help="Update project version and deployment metadata")
    p_bump.add_argument("--project", required=True, help="Project slug")
    p_bump.add_argument("--current", help="Current development version (e.g. 0.2.0)")
    p_bump.add_argument("--prod", help="Production version (e.g. 0.1.0)")
    p_bump.add_argument("--deployed", help="Deployment status boolean (true/false)")
    p_bump.set_defaults(func=cmd_bump_version)

    # reminder
    p_rem = subparsers.add_parser("reminder", help="Trigger reminder scan or test notification")
    p_rem.add_argument("--test", action="store_true", help="Send an immediate test desktop notification")
    p_rem.add_argument("--scan", action="store_true", help="Scan projects and dispatch due reminders")
    p_rem.set_defaults(func=cmd_reminder)

    # config
    p_cfg = subparsers.add_parser("config", help="Manage OPM configuration")
    p_cfg.add_argument("--show", action="store_true", help="Show current configuration")
    p_cfg.add_argument("--set-default-vault", help="Set the default Obsidian vault path")
    p_cfg.add_argument("--add-vault", nargs=2, metavar=("ALIAS", "PATH"), help="Add a named vault alias")
    p_cfg.add_argument("--set-projects-dir", help="Set default projects folder name (e.g. Projects)")
    p_cfg.set_defaults(func=cmd_config)

    # init
    p_init = subparsers.add_parser("init", help="Bootstrap OPM templates, snippets, and fileClasses into a vault")
    p_init.set_defaults(func=cmd_init)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
