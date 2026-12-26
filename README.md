<div align="center">

```
  ___  ____  __  __ 
 / _ \|  _ \|  \/  |
| | | | |_) | |\/| |
| |_| |  __/| |  | |
 \___/|_|   |_|  |_|
```

# Obsidian Project Manager (OPM)

**The Offline-First, Agent-Native Project & Task Management Engine for Obsidian.**

[![CI](https://github.com/nimabhk/obsidian-project-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/nimabhk/obsidian-project-manager/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/nimabhk/obsidian-project-manager?color=10B981&label=Release)](https://github.com/nimabhk/obsidian-project-manager/releases)
[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm%20Noncommercial-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Obsidian](https://img.shields.io/badge/Obsidian-v1.4%2B-7C3AED.svg)](https://obsidian.md)

[English](README.md) • [فارسی](README_FA.md)

</div>

---

## 🌟 Why Obsidian Project Manager?

Modern knowledge workers and engineers manage dozens of active repositories, research projects, books, and goals. Existing project management tools either require bloated proprietary clouds, or turn Obsidian into a fragile web of unmaintainable plugins.

**OPM** solves this with a clean, Unix-philosophy architecture:
- 📁 **Pure Markdown:** Every project is stored directly inside your Obsidian vault as human-readable markdown.
- ⚡ **Two-File Architecture:** Clean separation of project metadata (`index.md`) and visual task boards (`board.md`).
- 🤖 **Agent-Native from Day One:** Built for AI coding assistants (Claude Code, Cursor, OpenClaw, Terminal LLMs) with machine-readable `--json` output and dedicated agent skill manuals.
- ⏰ **OS-Level Reminders:** Native desktop alerts (macOS `launchd`, Linux `systemd`, Windows) even when Obsidian is completely closed.
- 🛡️ **Zero Data Loss Law:** Automated, timestamped backups (`_system/backups/`) before any file modification.
- 🗂️ **Smart Multi-Vault Detection:** Automatically detects your vault from your current directory, or seamlessly switches between multiple work/personal vaults.

---

## ⚡ 1-Minute Quickstart

### Automated One-Line Install (macOS & Linux)

Run the interactive installer in your terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/nimabhk/obsidian-project-manager/main/install.sh | bash
```

The installer will:
1. Detect or prompt for your Obsidian vault path.
2. Install `obs-pm` into an isolated virtual environment (`~/.local/share/obs-pm/venv`).
3. Symlink the executable to `~/.local/bin/obs-pm`.
4. Optionally bootstrap standard templates, snippets, and the central dashboard into your vault.
5. Optionally register the background reminder daemon (`launchd` on macOS, `systemd` on Linux).

---

### Manual Installation (via pip or pipx)

You can install OPM using `pipx` (recommended) or `pip`:

```bash
pipx install git+https://github.com/nimabhk/obsidian-project-manager.git
# or
pip install git+https://github.com/nimabhk/obsidian-project-manager.git
```

Bootstrap OPM assets into your vault:

```bash
obs-pm init --vault /path/to/your/vault
```

---

## 🏗️ The Two-File Architecture

Every project is an isolated folder inside your vault's `Projects/` (or `10-Projects/` PARA) directory containing strictly two files:

```text
MyVault/
├── Projects/
│   └── my-awesome-app/
│       ├── index.md    <-- Metadata, DataviewJS live telemetry, tech specs
│       └── board.md    <-- Visual Kanban board, tasks, priorities & dates
```

### 1. `index.md` (Information & Telemetry Hub)
Contains polymorphic YAML frontmatter and an instant DataviewJS telemetry bar:
- Automatically calculates progress percentage from `board.md`.
- Displays development and production deployment versions (`0.2.0` → `0.1.0` 🟢 Live).
- Links directly to local directory paths, git repos, and external resources.

### 2. `board.md` (Kanban Board)
A visual Kanban board conforming to `obsidian-kanban` and `obsidian-tasks`:
- Standard columns: `Backlog`, `Todo`, `In Progress`, `Review / Testing`, `Done`.
- Full priority icon support: `🔺` (High), `⏫` (Medium), `⏬` (Low).
- Due dates (`📅 YYYY-MM-DD`) and times (`⏰ HH:MM`) for scheduled desktop notifications.

---

## 💻 CLI Reference

### 1. List Projects (`list`)
Inspect all projects, task completion, and active versions:

```bash
# Pretty human-readable table
obs-pm list --status active

# Machine-readable JSON (optimized for AI agents and scripts)
obs-pm list --status active --json
```

**JSON Output Example:**
```json
[
  {
    "slug": "auth-service",
    "title": "Authentication Service",
    "subtype": "coding",
    "status": "active",
    "priority": "high",
    "category": "work",
    "deadline": "2026-11-30",
    "version_current": "0.3.0",
    "version_prod": "0.2.0",
    "prod_deployed": true,
    "color": "#10B981",
    "github_repo": "https://github.com/org/auth-service",
    "tasks_total": 10,
    "tasks_done": 7,
    "progress_percentage": 70
  }
]
```

### 2. Create Project Workspace (`create`)
Scaffold a complete two-file project structure in seconds:

```bash
obs-pm create \
  --slug "auth-service" \
  --title "Authentication Service" \
  --subtype coding \
  --priority high \
  --category work \
  --color "#3B82F6" \
  --repo "https://github.com/org/auth-service" \
  --local-path "~/workspace/auth-service" \
  --deadline "2026-11-30"
```

**Supported Subtypes:**
- `coding`: Software engineering, git repository, deployment URLs.
- `ai_exp`: Machine learning experiments, benchmark evaluations, datasets.
- `book`: Reading lists, page tracking, authors.
- `general_task`: General operations, goals, multi-step tasks.

### 3. Add Task (`task-add`)
Append a task to any Kanban column with priority and due date:

```bash
obs-pm task-add \
  --project "auth-service" \
  --column "In Progress" \
  --text "Implement JWT refresh token rotation" \
  --priority high \
  --due "2026-10-25" \
  --time "15:00" \
  --tags "auth,security"
```

### 4. Move Task (`task-move`)
Transition tasks across Kanban columns by matching description text:

```bash
# Move to Review
obs-pm task-move --project "auth-service" --match "JWT refresh" --to "Review / Testing"

# Mark as completed and move to Done
obs-pm task-move --project "auth-service" --match "JWT refresh" --to "Done" --complete
```

### 5. Bump Version & Telemetry (`bump-version`)
Update release versions and live deployment status:

```bash
obs-pm bump-version \
  --project "auth-service" \
  --current "0.4.0" \
  --prod "0.3.0" \
  --deployed true
```

### 6. Desktop Reminders (`reminder`)
Scan due tasks and dispatch native OS alerts:

```bash
# Send test notification
obs-pm reminder --test

# Scan all board tasks and dispatch due alerts
obs-pm reminder --scan
```

### 7. Multi-Vault Configuration (`config`)
Manage multiple vaults and default settings:

```bash
# View configuration
obs-pm config --show

# Set default vault
obs-pm config --set-default-vault /path/to/MyMain

# Register named vault aliases
obs-pm config --add-vault work /path/to/WorkVault
obs-pm config --add-vault personal /path/to/PersonalVault

# Use specific vault alias on any command
obs-pm list --vault work
```

---

## 🤖 AI Agent Integration (Claude Code, Cursor, OpenClaw)

OPM includes a first-class AI Agent Skill at `skills/obsidian-project-manager/SKILL.md`.

You can instruct your LLM agent:
> *"Use the `obs-pm` CLI to check my active projects and add a task to 'auth-service' for implementing password reset."*

The agent will:
1. Run `obs-pm list --status active --json`.
2. Inspect the project details.
3. Call `obs-pm task-add --project auth-service --column Todo --text "Implement password reset flow"`.
4. Output results with zero manual friction.

---

## 🎨 Recommended Obsidian Setup

For the ultimate visual experience, install these three popular community plugins in Obsidian:

1. **[Dataview](https://github.com/blacksmithgu/obsidian-dataview):** Renders the central `Projects-Dashboard.md` and live progress bars in project hubs.
2. **[Kanban](https://github.com/mgmeyers/obsidian-kanban):** Visual drag-and-drop board for `board.md`.
3. **[Metadata Menu](https://github.com/mdelobelle/metadatamenu):** Manage project subtypes, statuses, and priorities from the fileClass schemas in `_Meta/fileClasses/`.

**CSS Snippet:**  
Enable `opm_theme` in Obsidian **Settings** → **Appearance** → **CSS snippets** to activate progress bar gradients and priority color badges.

---

## 🛡️ Zero Data Loss Law

OPM enforces strict non-destructive safety. Before any modification to `index.md` or `board.md`, OPM automatically snapshots the exact file to:

```text
<vault_root>/_system/backups/<YYYY-MM-DD>/<filename>.<YYYYMMDD-HHMMSS>.bak.md
```

If the backup copy fails or its file size does not match the source, the mutation is immediately aborted.

---

## 📜 Licensing & Commercial Use

This project is licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE)**.

### Free Use
- **Personal, educational, academic, and non-commercial open-source research use is 100% FREE.**
- Individuals may use, study, and customize OPM without any fees or restrictions.

### Commercial & Enterprise Licensing
- Organizations, businesses, and commercial entities using OPM within commercial workflows require a commercial license.
- To acquire a commercial license or sponsor ongoing development:
  - **Author:** Nima Behkar
  - **Commercial Licensing:** [nimabehkar.ir](https://nimabehkar.ir)
  - **GitHub:** [@nimabhk](https://github.com/nimabhk)
  - **Sponsorship:** [GitHub Sponsors](https://github.com/sponsors/nimabhk)

Required Notice: Copyright (c) 2026 Nima Behkar (https://nimabehkar.ir)

---

<div align="center">
Made with ❤️ by <a href="https://nimabehkar.ir">Nima Behkar</a>
</div>
