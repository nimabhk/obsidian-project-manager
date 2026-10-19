"""Zero Data Loss Law: Layer-1 Backup Discipline for OPM."""

import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional


def backup_file(file_path: Path, vault_root: Optional[Path] = None) -> Optional[Path]:
    """
    Enforces Layer-1 Backup Discipline before any file mutation.
    Creates a timestamped snapshot of file_path under _system/backups/<YYYY-MM-DD>/

    Args:
        file_path: File about to be modified.
        vault_root: Optional vault root. If omitted, infers based on file_path.

    Returns:
        Path of the created backup, or None if source file does not exist.

    Raises:
        RuntimeError: If backup copy fails or size check doesn't match.
    """
    if not file_path.exists():
        return None

    today = datetime.now().strftime("%Y-%m-%d")
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    if vault_root:
        backup_dir = vault_root / "_system" / "backups" / today
    else:
        # Fallback: backup inside a .backups directory next to the file
        backup_dir = file_path.parent / ".backups" / today

    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"{file_path.name}.{timestamp}.bak.md"

    shutil.copy2(file_path, backup_path)

    if not backup_path.exists() or backup_path.stat().st_size != file_path.stat().st_size:
        raise RuntimeError(f"Backup failed for {file_path} -> aborting mutation!")

    return backup_path
