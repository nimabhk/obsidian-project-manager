#!/usr/bin/env bash
# ==============================================================================
# Obsidian Project Manager (OPM) - Universal Interactive Installer
# https://github.com/nimabhk/obsidian-project-manager
# ==============================================================================

set -e

# ANSI Color codes
BOLD="\033[1m"
GREEN="\033[32m"
BLUE="\033[34m"
YELLOW="\033[33m"
RED="\033[31m"
CYAN="\033[36m"
RESET="\033[0m"

echo -e "${CYAN}${BOLD}"
echo "  ___  ____  __  __ "
echo " / _ \|  _ \|  \/  |"
echo "| | | | |_) | |\/| |"
echo "| |_| |  __/| |  | |"
echo " \___/|_|   |_|  |_|"
echo -e "${RESET}"
echo -e "${BOLD}Obsidian Project Manager (OPM) Installer${RESET}"
echo -e "The Offline-First, Agent-Native Project & Task Engine for Obsidian\n"

# 1. System & Python Check
OS_TYPE="$(uname -s)"
echo -e "${BLUE}==>${RESET} Detecting environment..."
echo -e "    Operating System: ${BOLD}${OS_TYPE}${RESET}"

PYTHON_BIN=""
for cand in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$cand" >/dev/null 2>&1; then
        VER=$("$cand" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
        MAJOR=$(echo "$VER" | cut -d. -f1)
        MINOR=$(echo "$VER" | cut -d. -f2)
        if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 10 ]; then
            PYTHON_BIN="$cand"
            break
        fi
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}[ERROR] Python 3.10 or higher is required but was not found on your system.${RESET}"
    echo "Please install Python 3.10+ and re-run this script."
    exit 1
fi

echo -e "    Python binary:    ${BOLD}$PYTHON_BIN ($($PYTHON_BIN --version))${RESET}"

# 2. Virtual Environment Setup
INSTALL_DIR="${HOME}/.local/share/obs-pm"
BIN_DIR="${HOME}/.local/bin"
VENV_DIR="${INSTALL_DIR}/venv"

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

echo -e "\n${BLUE}==>${RESET} Setting up isolated Python virtual environment at ${VENV_DIR}..."
"$PYTHON_BIN" -m venv "$VENV_DIR"
"${VENV_DIR}/bin/pip" install --upgrade pip setuptools wheel >/dev/null 2>&1

# 3. Installing Package
echo -e "${BLUE}==>${RESET} Installing obsidian-project-manager..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
if [ -f "${SCRIPT_DIR}/pyproject.toml" ]; then
    "${VENV_DIR}/bin/pip" install -e "${SCRIPT_DIR}" >/dev/null
else
    # Remote install via git/pip
    "${VENV_DIR}/bin/pip" install "git+https://github.com/nimabhk/obsidian-project-manager.git" >/dev/null
fi

# Symlink obs-pm into ~/.local/bin
ln -sf "${VENV_DIR}/bin/obs-pm" "${BIN_DIR}/obs-pm"
chmod +x "${BIN_DIR}/obs-pm"
echo -e "    Binary linked:    ${GREEN}${BIN_DIR}/obs-pm${RESET}"

# 4. Interactive Configuration
DETECTED_VAULT=""
if [ -d "./.obsidian" ]; then
    DETECTED_VAULT="$(pwd)"
elif [ -n "$OBSIDIAN_VAULT_ROOT" ] && [ -d "$OBSIDIAN_VAULT_ROOT" ]; then
    DETECTED_VAULT="$OBSIDIAN_VAULT_ROOT"
fi

VAULT_TARGET=""
if [ -t 0 ]; then
    if [ -n "$DETECTED_VAULT" ]; then
        read -r -p "$(echo -e "${BOLD}Detected Obsidian vault at [${DETECTED_VAULT}]. Use this? (Y/n): ${RESET}")" CONFIRM_VAULT
        CONFIRM_VAULT=${CONFIRM_VAULT:-Y}
        if [[ "$CONFIRM_VAULT" =~ ^[Yy]$ ]]; then
            VAULT_TARGET="$DETECTED_VAULT"
        fi
    fi

    if [ -z "$VAULT_TARGET" ]; then
        read -r -p "$(echo -e "${BOLD}Enter full path to your Obsidian vault (or leave blank to skip): ${RESET}")" INPUT_VAULT
        if [ -n "$INPUT_VAULT" ]; then
            VAULT_TARGET="${INPUT_VAULT/#\~/$HOME}"
        fi
    fi
else
    VAULT_TARGET="$DETECTED_VAULT"
fi

# Save default vault if provided
if [ -n "$VAULT_TARGET" ] && [ -d "$VAULT_TARGET" ]; then
    "${BIN_DIR}/obs-pm" config --set-default-vault "$VAULT_TARGET" >/dev/null
    echo -e "${GREEN}✓${RESET} Configured default vault: ${BOLD}${VAULT_TARGET}${RESET}"

    # Ask to bootstrap assets into vault
    BOOTSTRAP="y"
    if [ -t 0 ]; then
        read -r -p "$(echo -e "${BOLD}Bootstrap OPM templates, snippets, and dashboard into your vault? (Y/n): ${RESET}")" CONFIRM_ASSETS
        CONFIRM_ASSETS=${CONFIRM_ASSETS:-Y}
        if [[ ! "$CONFIRM_ASSETS" =~ ^[Yy]$ ]]; then
            BOOTSTRAP="n"
        fi
    fi

    if [ "$BOOTSTRAP" = "y" ]; then
        echo -e "${BLUE}==>${RESET} Copying OPM templates and assets to vault..."
        "${BIN_DIR}/obs-pm" init --vault "$VAULT_TARGET"
    fi
fi

# 5. Background Reminder Daemon Setup
SETUP_DAEMON="y"
if [ -t 0 ]; then
    read -r -p "$(echo -e "${BOLD}Install background reminder service for OS-level task notifications? (Y/n): ${RESET}")" CONFIRM_DAEMON
    CONFIRM_DAEMON=${CONFIRM_DAEMON:-Y}
    if [[ ! "$CONFIRM_DAEMON" =~ ^[Yy]$ ]]; then
        SETUP_DAEMON="n"
    fi
fi

if [ "$SETUP_DAEMON" = "y" ]; then
    if [ "$OS_TYPE" = "Darwin" ]; then
        echo -e "${BLUE}==>${RESET} Configuring macOS launchd daemon..."
        PLIST_DIR="${HOME}/Library/LaunchAgents"
        PLIST_FILE="${PLIST_DIR}/com.nimabhk.obsidian.pm.reminders.plist"
        mkdir -p "$PLIST_DIR"

        cat <<EOF > "$PLIST_FILE"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.nimabhk.obsidian.pm.reminders</string>
    <key>ProgramArguments</key>
    <array>
        <string>${BIN_DIR}/obs-pm</string>
        <string>reminder</string>
        <string>--scan</string>
    </array>
    <key>StartInterval</key>
    <integer>1800</integer>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>${HOME}/.cache/obs-pm/launchd.log</string>
    <key>StandardErrorPath</key>
    <string>${HOME}/.cache/obs-pm/launchd_err.log</string>
</dict>
</plist>
EOF
        mkdir -p "${HOME}/.cache/obs-pm"
        launchctl unload "$PLIST_FILE" 2>/dev/null || true
        launchctl load "$PLIST_FILE"
        echo -e "${GREEN}✓${RESET} macOS LaunchAgent loaded successfully (checks every 30 minutes)."

    elif [ "$OS_TYPE" = "Linux" ]; then
        if command -v systemctl >/dev/null 2>&1; then
            echo -e "${BLUE}==>${RESET} Configuring Linux systemd user service..."
            SYSTEMD_DIR="${HOME}/.config/systemd/user"
            mkdir -p "$SYSTEMD_DIR"

            cat <<EOF > "${SYSTEMD_DIR}/obs-pm-reminder.service"
[Unit]
Description=Obsidian Project Manager Reminder Service

[Service]
Type=oneshot
ExecStart=${BIN_DIR}/obs-pm reminder --scan
EOF

            cat <<EOF > "${SYSTEMD_DIR}/obs-pm-reminder.timer"
[Unit]
Description=Run OPM Reminder every 30 minutes

[Timer]
OnBootSec=5min
OnUnitActiveSec=30min

[Install]
WantedBy=timers.target
EOF
            systemctl --user daemon-reload
            systemctl --user enable --now obs-pm-reminder.timer >/dev/null 2>&1 || true
            echo -e "${GREEN}✓${RESET} systemd user timer enabled (checks every 30 minutes)."
        fi
    fi
fi

# 6. Verify PATH
echo -e "\n${GREEN}${BOLD}═════════════════════════════════════════════════════════════════${RESET}"
echo -e "${GREEN}${BOLD}🎉 Obsidian Project Manager installed successfully!${RESET}"
echo -e "${GREEN}${BOLD}═════════════════════════════════════════════════════════════════${RESET}"

if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo -e "\n${YELLOW}[Notice] ${BIN_DIR} is not in your current PATH.${RESET}"
    echo -e "Add it to your shell profile (~/.bashrc or ~/.zshrc):"
    echo -e "  ${BOLD}export PATH=\"\$HOME/.local/bin:\$PATH\"${RESET}"
fi

echo -e "\nQuick test command:"
echo -e "  ${CYAN}obs-pm --version${RESET}"
echo -e "  ${CYAN}obs-pm list${RESET}"
echo -e "  ${CYAN}obs-pm reminder --test${RESET}\n"
