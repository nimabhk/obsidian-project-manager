---
name: obsidian-project-manager
description: Autonomous project & task management engine for Obsidian vaults using obs-pm CLI.
---

# Obsidian Project Manager (OPM) - Autonomous Agent Skill Manual

This manual provides the operational contract and interaction protocols for autonomous AI agents (Claude Code, Cursor, OpenClaw, Codex, Terminal LLMs) interacting with Obsidian vaults via the `obs-pm` CLI engine.

---

## 1. Vault Laws for Autonomous Agents

1. **No File Deletion (Non-Destructive Principle):**  
   Never delete projects, hubs, or boards with filesystem commands (`rm`). If a project is cancelled or completed, transition its metadata status to `status: archived` or `status: done`.

2. **Zero Data Loss Law (Layer-1 Backup Discipline):**  
   The `obs-pm` CLI automatically generates timestamped backups under `<vault>/_system/backups/<YYYY-MM-DD>/` before mutating `index.md` or `board.md`. If an agent modifies files directly, it MUST maintain this backup discipline.

3. **Two-File Architecture:**  
   Every project folder strictly contains two core files:
   - `index.md`: Central information hub, polymorphic YAML frontmatter, and DataviewJS telemetry widget.
   - `board.md`: Visual Kanban board markdown conforming to `obsidian-kanban` and `obsidian-tasks`.

---

## 2. CLI Interface Reference

The CLI command is `obs-pm`. When running inside an Obsidian vault folder, vault detection is automatic. For explicit multi-vault targeting, pass `-v /path/to/vault` or configure a default vault using `obs-pm config --set-default-vault <path>`.

### 1. List Projects (`list`)
Inspect all projects and compute real-time task completion:
```bash
# Formatted table
obs-pm list --status active

# Machine-readable JSON for agents (Mandatory for programmatic inspection)
obs-pm list --status active --json
obs-pm list --status all --json
```

**JSON Output Schema:**
```json
[
  {
    "slug": "ai-agent-engine",
    "title": "Autonomous Agent Engine",
    "subtype": "coding",
    "status": "active",
    "priority": "high",
    "category": "work",
    "deadline": "2026-11-15",
    "version_current": "0.2.0",
    "version_prod": "0.1.0",
    "prod_deployed": true,
    "color": "#10B981",
    "local_paths": ["/Users/user/workspace/agent-engine"],
    "github_repo": "https://github.com/org/repo",
    "tasks_total": 12,
    "tasks_done": 8,
    "progress_percentage": 67,
    "path": "/path/to/vault/Projects/ai-agent-engine"
  }
]
```

### 2. Create Project Workspace (`create`)
Scaffolds a new project folder with both `index.md` and `board.md`:
```bash
obs-pm create \
  --slug "auth-service" \
  --title "Authentication Microservice" \
  --subtype coding \
  --priority high \
  --category work \
  --color "#3B82F6" \
  --repo "https://github.com/org/auth-service" \
  --local-path "/Users/user/workspace/auth-service" \
  --deadline "2026-12-01"
```

**Subtypes:**
- `coding`: Software projects, repositories, deployment pipelines.
- `ai_exp`: AI research, fine-tuning benchmarks, knowledge bases.
- `book`: Reading, research papers, literature analysis.
- `general_task`: Operational and multi-step tasks.

### 3. Add Task to Kanban (`task-add`)
Appends a task item to a designated Kanban column:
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
*Priority flags:* `high` (`🔺`), `medium` (`⏫`), `low` (`⏬`).

### 4. Move Task Between Columns (`task-move`)
Locates a task by substring match and transitions it across Kanban columns:
```bash
# Move to Review
obs-pm task-move --project "auth-service" --match "JWT refresh" --to "Review / Testing"

# Mark as completed and move to Done
obs-pm task-move --project "auth-service" --match "JWT refresh" --to "Done" --complete
```

### 5. Bump Version & Telemetry (`bump-version`)
Updates project lifecycle versions and live deployment indicators:
```bash
obs-pm bump-version \
  --project "auth-service" \
  --current "0.2.0" \
  --prod "0.1.0" \
  --deployed true
```

### 6. Background Reminders (`reminder`)
Dispatches OS-native notifications for due tasks:
```bash
# Test notification delivery
obs-pm reminder --test

# Scan all board tasks and dispatch alerts
obs-pm reminder --scan
```

---

## 3. Recommended Autonomous Agent Workflows

### Session Start Routine:
1. Run `obs-pm list --status active --json`.
2. Inspect `progress_percentage`, `deadline`, and active tasks.
3. Identify current focus areas and confirm with the user if needed.

### Feature Lifecycle Routine:
1. When starting a feature: `obs-pm task-add --project <slug> --column "In Progress" --text "..."`.
2. When testing passes: `obs-pm task-move --project <slug> --match "..." --to "Review / Testing"`.
3. When code is merged / shipped: `obs-pm task-move --project <slug> --match "..." --to "Done" --complete`.
4. Bump version: `obs-pm bump-version --project <slug> --current "X.Y.Z"`.
