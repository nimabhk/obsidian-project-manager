"""Vault resolution and multi-vault configuration manager for OPM."""

import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any


def get_config_dir() -> Path:
    """Returns the platform-appropriate configuration directory."""
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / "obs-pm"
        return Path.home() / "AppData" / "Roaming" / "obs-pm"
    
    # Unix-like (macOS / Linux): follow XDG or default ~/.config
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config:
        return Path(xdg_config) / "obs-pm"
    return Path.home() / ".config" / "obs-pm"


def get_config_path() -> Path:
    return get_config_dir() / "config.json"


def load_config() -> Dict[str, Any]:
    """Loads configuration from ~/.config/obs-pm/config.json."""
    config_file = get_config_path()
    if not config_file.exists():
        return {
            "default_vault": "",
            "vaults": {},
            "projects_dir": "Projects",
        }
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return {"default_vault": "", "vaults": {}, "projects_dir": "Projects"}
            if "vaults" not in data:
                data["vaults"] = {}
            if "projects_dir" not in data:
                data["projects_dir"] = "Projects"
            return data
    except Exception:
        return {"default_vault": "", "vaults": {}, "projects_dir": "Projects"}


def save_config(cfg: Dict[str, Any]) -> None:
    """Saves configuration to disk."""
    config_dir = get_config_dir()
    config_dir.mkdir(parents=True, exist_ok=True)
    with open(get_config_path(), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def find_vault_upwards(start_dir: Optional[Path] = None) -> Optional[Path]:
    """
    Searches upward from start_dir (defaults to current working directory)
    for a directory containing an '.obsidian' folder.
    """
    current = (start_dir or Path.cwd()).resolve()
    for parent in [current] + list(current.parents):
        if (parent / ".obsidian").is_dir():
            return parent
    return None


def resolve_vault(explicit_vault: Optional[str] = None) -> Path:
    """
    Resolves the active Obsidian vault root based on priority:
    1. Explicit CLI argument --vault <path|alias>
    2. Environment variable OBSIDIAN_VAULT_ROOT
    3. Auto-detected upward from current working directory (.obsidian folder)
    4. Default vault stored in user config (~/.config/obs-pm/config.json)

    Raises ValueError if no vault can be resolved.
    """
    cfg = load_config()

    # 1. Explicit vault
    if explicit_vault:
        # Check if it matches an alias in cfg["vaults"]
        vaults = cfg.get("vaults", {})
        if explicit_vault in vaults:
            target = Path(vaults[explicit_vault]).expanduser().resolve()
            if target.exists():
                return target
            raise ValueError(f"Vault alias '{explicit_vault}' points to non-existent path: {target}")

        target = Path(explicit_vault).expanduser().resolve()
        if target.exists():
            return target
        raise ValueError(f"Specified vault path does not exist: {target}")

    # 2. Environment variable
    env_vault = os.environ.get("OBSIDIAN_VAULT_ROOT")
    if env_vault:
        target = Path(env_vault).expanduser().resolve()
        if target.exists():
            return target
        raise ValueError(f"OBSIDIAN_VAULT_ROOT points to non-existent path: {target}")

    # 3. Upward search from cwd
    auto_detected = find_vault_upwards()
    if auto_detected is not None:
        return auto_detected

    # 4. Default vault from config
    default_vault = cfg.get("default_vault")
    if default_vault:
        target = Path(default_vault).expanduser().resolve()
        if target.exists():
            return target
        raise ValueError(f"Configured default vault does not exist: {target}")

    # Not found
    raise ValueError(
        "Could not detect an Obsidian vault.\n"
        "Please provide one via:\n"
        "  - CLI option: obs-pm --vault <path|alias>\n"
        "  - Environment variable: export OBSIDIAN_VAULT_ROOT=/path/to/vault\n"
        "  - Setting default vault: obs-pm config --set-default-vault /path/to/vault\n"
        "  - Running obs-pm from inside an Obsidian vault folder."
    )


def resolve_projects_dir(vault_root: Path, custom_projects_dir: Optional[str] = None) -> Path:
    """
    Resolves the projects directory inside the vault:
    1. Custom projects directory argument if provided
    2. If vault has '10-Projects' (standard PARA), prefer that
    3. If vault has 'Projects', use that
    4. Configured 'projects_dir' in config.json
    5. Fallback to 'Projects'
    """
    if custom_projects_dir:
        return vault_root / custom_projects_dir

    cfg = load_config()
    configured_dir = cfg.get("projects_dir")

    # Auto-detection between common folder names:
    # 1. 10-Projects (standard PARA structure)
    if (vault_root / "10-Projects").exists():
        return vault_root / "10-Projects"
    # 2. Projects (standard Obsidian flat structure)
    if (vault_root / "Projects").exists():
        return vault_root / "Projects"
    # 3. User-configured custom directory if it exists
    if configured_dir and (vault_root / configured_dir).exists():
        return vault_root / configured_dir

    # Fallback to configured or 'Projects'
    fallback = configured_dir if configured_dir else "Projects"
    return vault_root / fallback
