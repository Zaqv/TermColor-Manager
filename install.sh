#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/Zaqv/TermColor-Manager.git"
INSTALL_DIR="$HOME/.local/share/termcolor-manager"
BIN_DIR="$HOME/.local/bin"
VENV_DIR="$INSTALL_DIR/venv"

info() {
    printf "[INFO] %s\n" "$1"
}

success() {
    printf "[SUCCESS] %s\n" "$1"
}

error() {
    printf "[ERROR] %s\n" "$1"
}

run_as_root() {
    if [ "$(id -u)" -eq 0 ]; then
        "$@"
    elif command -v sudo >/dev/null 2>&1; then
        sudo "$@"
    else
        error "Administrator privileges are required to install system prerequisites (sudo is unavailable)."
        exit 1
    fi
}

require_command() {
    if ! command -v "$1" >/dev/null 2>&1; then
        error "Required command not found: $1"
        exit 1
    fi
}

install_missing_packages() {
    missing=""
    command -v python3 >/dev/null 2>&1 || missing="$missing python3"
    command -v git >/dev/null 2>&1 || missing="$missing git"
    if command -v python3 >/dev/null 2>&1; then
        probe_dir="$(mktemp -d)"
        if ! python3 -m venv "$probe_dir/venv" >/dev/null 2>&1; then
            missing="$missing python3-venv"
        fi
        rm -rf "$probe_dir"
    fi
    [ -n "$missing" ] || return 0

    if command -v apt-get >/dev/null 2>&1; then
        info "Installing prerequisites with apt:$missing"
        run_as_root apt-get update
        run_as_root apt-get install -y python3 python3-venv git
    elif command -v dnf >/dev/null 2>&1; then
        info "Installing prerequisites with dnf:$missing"
        run_as_root dnf install -y python3 python3-pip git
    elif command -v yum >/dev/null 2>&1; then
        info "Installing prerequisites with yum:$missing"
        run_as_root yum install -y python3 python3-pip git
    elif command -v pacman >/dev/null 2>&1; then
        info "Installing prerequisites with pacman:$missing"
        run_as_root pacman -S --needed --noconfirm python python-pip git
    elif command -v zypper >/dev/null 2>&1; then
        info "Installing prerequisites with zypper:$missing"
        run_as_root zypper --non-interactive install python3 python3-pip git
    elif command -v apk >/dev/null 2>&1; then
        info "Installing prerequisites with apk:$missing"
        run_as_root apk add python3 py3-pip git
    elif command -v emerge >/dev/null 2>&1; then
        error "Install Python 3 (with venv/pip) and Git using Gentoo's package manager, then run this installer again."
        exit 1
    else
        error "Install Python 3 (with venv/pip) and Git using your system package manager, then run this installer again."
        exit 1
    fi
}

info "Checking requirements..."
install_missing_packages
require_command python3
require_command git
if ! python3 -m venv "$INSTALL_DIR/.venv-check" >/dev/null 2>&1; then
    error "Python's venv module is missing. Install the Python venv package for your distribution."
    rm -rf "$INSTALL_DIR/.venv-check"
    exit 1
fi
rm -rf "$INSTALL_DIR/.venv-check"
success "Requirements satisfied"

info "Preparing installation directory..."
mkdir -p "$INSTALL_DIR"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"

if [ -d "$INSTALL_DIR/.git" ]; then
    info "Existing installation found, updating..."
    git -C "$INSTALL_DIR" pull
elif [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/src" ] && [ "$SCRIPT_DIR" != "$INSTALL_DIR" ]; then
    info "Using local source tree..."
    mkdir -p "$INSTALL_DIR/src"
    rm -rf "$INSTALL_DIR/src/termcolor_manager"
    cp -R "$SCRIPT_DIR/src/termcolor_manager" "$INSTALL_DIR/src/"
    cp "$SCRIPT_DIR/pyproject.toml" "$INSTALL_DIR/pyproject.toml"
    if [ -f "$SCRIPT_DIR/README.md" ]; then
        cp "$SCRIPT_DIR/README.md" "$INSTALL_DIR/README.md"
    fi
else
    info "Cloning repository..."
    if [ -e "$INSTALL_DIR" ] && [ ! -d "$INSTALL_DIR/.git" ]; then
        error "Install directory exists but is not a Git checkout: $INSTALL_DIR"
        exit 1
    fi
    git clone "$REPO_URL" "$INSTALL_DIR"
fi
success "Source ready at $INSTALL_DIR"

info "Installing package..."
if [ ! -x "$VENV_DIR/bin/python" ]; then
    python3 -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/python" -m pip install --upgrade "$INSTALL_DIR"
mkdir -p "$BIN_DIR"
ln -sfn "$VENV_DIR/bin/termcolor" "$BIN_DIR/termcolor"
success "Package installed"

for rc in "$HOME/.profile" "$HOME/.bashrc" "$HOME/.zshrc"; do
    if [ -f "$rc" ] && ! grep -q "$BIN_DIR" "$rc"; then
        printf '\n# >>> termcolor-manager PATH >>>\nexport PATH="%s:$PATH"\n# <<< termcolor-manager PATH <<<\n' "$BIN_DIR" >> "$rc"
    fi
done
FISH_CONFIG="$HOME/.config/fish/config.fish"
if [ -f "$FISH_CONFIG" ] && ! grep -q "$BIN_DIR" "$FISH_CONFIG"; then
    printf '\n# >>> termcolor-manager PATH >>>\nfish_add_path "%s"\n# <<< termcolor-manager PATH <<<\n' "$BIN_DIR" >> "$FISH_CONFIG"
fi

success "Installation complete"
printf "\nOpen a new terminal or add %s to PATH, then run: termcolor\n" "$BIN_DIR"
