#!/usr/bin/env bash

# ==============================================================================
# âš¡ DMLink Discord Bot - Universal Installer for Linux, Ubuntu & macOS
# ==============================================================================

set -e

# ANSI Color Codes
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
CYAN="\033[0;36m"
RESET="\033[0m"

echo -e "${CYAN}======================================================${RESET}"
echo -e "${CYAN}        âš¡ DMLink Discord Bot - Universal Setup âš¡${RESET}"
echo -e "${CYAN}======================================================${RESET}\n"

# 1. Detect Operating System & Package Manager
OS_TYPE="$(uname -s)"
echo -e "${BLUE}[*] Operating System detected:${RESET} $OS_TYPE"

install_python_packages() {
    if [ "$OS_TYPE" = "Linux" ]; then
        if command -v apt-get >/dev/null 2>&1; then
            echo -e "${YELLOW}[*] Updating apt package lists and installing Python packages...${RESET}"
            sudo apt-get update -y
            sudo apt-get install -y python3 python3-pip python3-venv python3-full
        elif command -v dnf >/dev/null 2>&1; then
            echo -e "${YELLOW}[*] Installing Python via dnf...${RESET}"
            sudo dnf install -y python3 python3-pip
        elif command -v pacman >/dev/null 2>&1; then
            echo -e "${YELLOW}[*] Installing Python via pacman...${RESET}"
            sudo pacman -Sy --noconfirm python python-pip
        fi
    elif [ "$OS_TYPE" = "Darwin" ]; then
        if command -v brew >/dev/null 2>&1; then
            echo -e "${YELLOW}[*] Installing Python via Homebrew...${RESET}"
            brew install python
        else
            echo -e "${RED}[!] Homebrew not found. Please install Python 3 manually or install Homebrew from https://brew.sh/${RESET}"
        fi
    fi
}

# 2. Check for Python 3
if ! command -v python3 >/dev/null 2>&1; then
    echo -e "${YELLOW}[!] Python 3 not found. Attempting automatic installation...${RESET}"
    install_python_packages
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo -e "${RED}[X] Python 3 could not be installed automatically.${RESET}"
    echo -e "${YELLOW}[>] Please install Python 3.9+ manually.${RESET}"
    exit 1
fi

echo -e "${GREEN}[âœ“] Python 3 detected:${RESET} $(python3 --version)"

# 3. Setup Virtual Environment (venv)
if [ ! -d "venv" ]; then
    echo -e "${BLUE}[*] Creating Python virtual environment (venv)...${RESET}"
    python3 -m venv venv || {
        echo -e "${YELLOW}[!] venv creation failed. Retrying after package install...${RESET}"
        install_python_packages
        python3 -m venv venv
    }
fi

if [ -f "venv/bin/activate" ]; then
    echo -e "${BLUE}[*] Activating virtual environment...${RESET}"
    # shellcheck disable=SC1091
    source venv/bin/activate
    PY_BIN="python"
else
    PY_BIN="python3"
fi

# 4. Install Dependencies
echo -e "${BLUE}[*] Installing / Updating dependencies from requirements.txt...${RESET}"
$PY_BIN -m pip install --upgrade pip --quiet
$PY_BIN -m pip install -r requirements.txt

# 5. Check .env configuration
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo -e "${YELLOW}[*] Creating .env file from .env.example template...${RESET}"
        cp .env.example .env
        echo -e "${YELLOW}[!] Please configure DISCORD_BOT_TOKEN and ALLOWED_GUILD_ID in .env${RESET}"
    fi
fi

echo -e "\n${GREEN}======================================================${RESET}"
echo -e "${GREEN}        âœ… Setup Complete! Launching DMLink...${RESET}"
echo -e "${GREEN}======================================================${RESET}\n"

$PY_BIN bot.py
