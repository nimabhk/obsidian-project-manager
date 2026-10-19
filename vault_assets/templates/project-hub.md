---
type: project
subtype: {{SUBTYPE}}
title: "{{TITLE}}"
category: {{CATEGORY}}
status: active
priority: {{PRIORITY}}
deadline: {{DEADLINE}}
created: {{DATE}}
color: "{{COLOR}}"
version_current: "0.1.0"
version_prod: "0.0.0"
prod_deployed: false
local_paths:
  - "{{LOCAL_PATH}}"
external_links: []
tags:
  - project
  - {{SUBTYPE}}
people: []
---

# {{TITLE}}

> [!info] Project Status & Telemetry
> ```dataviewjs
> const boardPath = dv.current().file.folder + "/board.md";
> const boardPage = dv.page(boardPath);
> if (boardPage && boardPage.file.tasks) {
>   const total = boardPage.file.tasks.length;
>   const done = boardPage.file.tasks.where(t => t.completed).length;
>   const pct = total > 0 ? Math.round((done / total) * 100) : 0;
>   const deployedBadge = dv.current().prod_deployed ? "🟢 Live" : "🟠 Staging/WIP";
>   dv.paragraph(`**Progress:** <progress value="${pct}" max="100"></progress> **${pct}%** (${done}/${total} tasks) | **Current:** \`${dv.current().version_current || "0.1.0"}\` | **Prod:** \`${dv.current().version_prod || "—"}\` (${deployedBadge})`);
> } else {
>   dv.paragraph("⚠️ Kanban board not found or no tasks registered yet.");
> }
> ```

## Quick Access & Resources
- **Task Board (Kanban):** [[board|Open Kanban Board]]
- **Local Path:** `$= dv.current().local_paths && dv.current().local_paths[0] ? dv.current().local_paths[0] : "Not set"`
- **GitHub Repository:** `$= dv.current().github_repo ? dv.current().github_repo : "—"`

## Technical Documentation & Notes
- 

---
