# Contributing to Obsidian Project Manager (OPM)

Thank you for your interest in contributing to **Obsidian Project Manager (OPM)**! We welcome contributions, feature suggestions, bug reports, and enhancements.

---

## Code of Conduct

Please be respectful, collaborative, and considerate of all community members.

---

## Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nimabhk/obsidian-project-manager.git
   cd obsidian-project-manager
   ```

2. **Create a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install development dependencies:**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Run tests:**
   ```bash
   pytest tests/ -v
   ```

---

## Core Architecture Principles

When contributing code, please strictly uphold the following core principles:

1. **Zero Data Loss Law:**
   Any code that modifies user vault files (`index.md` or `board.md`) **must** trigger `backup_file()` before mutating the file.
2. **Two-File Architecture:**
   Do not introduce additional mandatory files per project. Every project relies on `index.md` (hub & metadata) and `board.md` (Kanban).
3. **Cross-Platform Compatibility:**
   Avoid platform-exclusive dependencies. Notification or daemon logic must gracefully handle macOS, Linux, and Windows.
4. **Machine-Readable AI Readiness:**
   All CLI commands returning data must support `--json` output formatted cleanly for AI agents.

---

## Submitting Pull Requests

1. Fork the repository and create your feature branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Write unit tests covering your changes in `tests/`.
3. Ensure all tests pass:
   ```bash
   pytest
   ```
4. Commit your changes with clear, semantic commit messages:
   ```bash
   git commit -m "feat(vault): add support for custom project sorting"
   ```
5. Push to your fork and submit a Pull Request to `main`.
