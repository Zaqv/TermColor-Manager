#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/Zaqv/TermColor-Manager.git"
INSTALL_DIR="$HOME/.local/share/termcolor-manager"
BIN_DIR="$HOME/.local/bin"

info() {
    printf "[INFO] %s\n" "$1"
}

success() {
    printf "[SUCCESS] %s\n" "$1"
}

error() {
    printf "[ERROR] %s\n" "$1"
}

require_command() {
    if ! command -v "$1" >/dev/null 2>&1; then
        error "Required command not found: $1"
        exit 1
    fi
}

install_missing_apt_packages() {
    missing=""
    command -v python3 >/dev/null 2>&1 || missing="$missing python3"
    command -v pip3 >/dev/null 2>&1 || missing="$missing python3-pip"
    command -v git >/dev/null 2>&1 || missing="$missing git"
    if [ -n "$missing" ] && command -v apt-get >/dev/null 2>&1; then
        info "Installing missing packages:$missing"
        sudo apt-get update
        sudo apt-get install -y $missing
    fi
}

info "Checking requirements..."
install_missing_apt_packages
require_command python3
require_command pip3
require_command git
success "Requirements satisfied"

info "Preparing installation directory..."
mkdir -p "$(dirname "$INSTALL_DIR")"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"

if [ -d "$INSTALL_DIR/.git" ]; then
    info "Existing installation found, updating..."
    git -C "$INSTALL_DIR" pull
elif [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/src" ] && [ "$SCRIPT_DIR" != "$INSTALL_DIR" ]; then
    info "Using local source tree..."
    rm -rf "$INSTALL_DIR"
    cp -r "$SCRIPT_DIR" "$INSTALL_DIR"
else
    info "Cloning repository..."
    rm -rf "$INSTALL_DIR"
    git clone "$REPO_URL" "$INSTALL_DIR"
fi
success "Source ready at $INSTALL_DIR"

info "Installing package..."
ERROR_LOG="$(mktemp)"
if ! pip3 install --user --upgrade "$INSTALL_DIR" 2>"$ERROR_LOG"; then
    if grep -q "externally-managed-environment" "$ERROR_LOG"; then
        info "Externally managed environment detected, retrying..."
        pip3 install --user --break-system-packages --upgrade "$INSTALL_DIR"
    else
        cat "$ERROR_LOG"
        error "Package installation failed"
        rm -f "$ERROR_LOG"
        exit 1
    fi
fi
rm -f "$ERROR_LOG"
success "Package installed"

mkdir -p "$BIN_DIR"
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    if [ -f "$rc" ] && ! grep -q "$BIN_DIR" "$rc"; then
        printf '\nexport PATH="%s:$PATH"\n' "$BIN_DIR" >> "$rc"
    fi
done

success "Installation complete"
printf "\nRestart your shell (or run 'source ~/.bashrc') and then run: termcolor\n"
