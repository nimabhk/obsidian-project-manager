---
type: moc
title: "Projects Command Center & Telemetry Dashboard"
tags:
  - moc
  - dashboard
  - projects
---

# 📊 Projects Command Center

> [!tip] Live telemetry across all projects: status, Kanban progress, versions, and urgent tasks.

## 1. Active Projects Portfolio

```dataviewjs
// Query all active project hubs across the vault regardless of folder structure
const projects = dv.pages()
  .where(p => p.type === "project" && p.file.name === "index" && p.status === "active")
  .sort(p => p.priority === "high" ? 0 : (p.priority === "medium" ? 1 : 2), 'asc');

const rows = projects.map(p => {
  const board = dv.page(p.file.folder + "/board.md");
  let pct = 0, done = 0, total = 0;
  if (board && board.file.tasks) {
    total = board.file.tasks.length;
    done = board.file.tasks.where(t => t.completed).length;
    pct = total > 0 ? Math.round((done / total) * 100) : 0;
  }
  if (p.subtype === "book" && p.total_pages > 0) {
    pct = Math.round(((p.current_page || 0) / p.total_pages) * 100);
  }

  const badgeColor = p.color || (p.priority === "high" ? "#EF4444" : (p.priority === "medium" ? "#F59E0B" : "#3B82F6"));
  const titleLink = `<span style="border-left: 4px solid ${badgeColor}; padding-left: 8px;">[[${p.file.path}|${p.title || p.file.folder}]]</span>`;
  const kanbanLink = `[[${p.file.folder}/board.md|📋 Board]]`;
  const verInfo = `\`${p.version_current || "0.1.0"}\` → \`${p.version_prod || "—"}\` ${p.prod_deployed ? "🟢" : "⚪"}`;
  const progBar = `<progress value="${pct}" max="100" style="width:90px"></progress> **${pct}%**`;
  const contextMeta = p.github_repo ? `[GitHub](${p.github_repo})` : (p.author ? `📖 ${p.author}` : (p.category || "—"));

  return [titleLink, p.subtype || "general", p.priority, progBar, verInfo, contextMeta, kanbanLink];
});

dv.table(
  ["Project", "Subtype", "Priority", "Progress", "Version (Dev → Prod)", "Context", "Kanban"],
  rows
);
```

## 2. Urgent & Due Tasks

```dataviewjs
const tasks = dv.pages()
  .where(p => p.file.name === "board")
  .file.tasks
  .where(t => !t.completed && (t.text.includes("⏫") || t.text.includes("🔺") || t.text.includes("📅") || t.text.includes("⏰")));

if (tasks && tasks.length > 0) {
  dv.taskList(tasks, true);
} else {
  dv.paragraph("✅ All urgent tasks completed! No pending deadlines.");
}
```

## 3. Paused & Archived Projects

```dataviewjs
const inactiveProjects = dv.pages()
  .where(p => p.type === "project" && p.file.name === "index" && (p.status === "paused" || p.status === "archived"))
  .sort(p => p.file.mtime, 'desc');

const inactiveRows = inactiveProjects.map(p => {
  return [
    `[[${p.file.path}|${p.title || p.file.folder}]]`,
    p.subtype || "general",
    p.status === "paused" ? "⏸️ Paused" : "📦 Archived",
    p.version_current || "0.1.0"
  ];
});

if (inactiveRows.length > 0) {
  dv.table(["Project", "Subtype", "Status", "Version"], inactiveRows);
} else {
  dv.paragraph("No paused or archived projects.");
}
```
