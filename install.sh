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
probe_dir="$(mktemp -d)"
if ! python3 -m venv "$probe_dir/venv" >/dev/null 2>&1; then
    rm -rf "$probe_dir"
    error "Python's venv module is missing. Install the Python venv package for your distribution."
    exit 1
fi
rm -rf "$probe_dir"
success "Requirements satisfied"

info "Preparing installation directory..."
mkdir -p "$(dirname "$INSTALL_DIR")"

# When install.sh is piped from curl, BASH_SOURCE points to the shell rather
# than the downloaded file. Only treat the current directory as a local source
# checkout when it contains the files needed to install the package.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
HAS_LOCAL_SOURCE=false
if [ -n "$SCRIPT_DIR" ] \
    && [ -d "$SCRIPT_DIR/src/termcolor_manager" ] \
    && [ -f "$SCRIPT_DIR/pyproject.toml" ]; then
    HAS_LOCAL_SOURCE=true
fi

if [ -d "$INSTALL_DIR/.git" ]; then
    info "Existing installation found, updating..."
    git -C "$INSTALL_DIR" pull
elif [ "$HAS_LOCAL_SOURCE" = true ] && [ "$SCRIPT_DIR" != "$INSTALL_DIR" ]; then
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
    if [ -e "$INSTALL_DIR" ]; then
        # Clone before moving anything, so a network error never destroys an
        # existing install. Preserve stale files and virtual environments.
        clone_dir="$(mktemp -d "${INSTALL_DIR}.clone.XXXXXX")"
        if ! git clone "$REPO_URL" "$clone_dir"; then
            rm -rf "$clone_dir"
            error "Could not clone the repository; the existing installation directory was left untouched."
            exit 1
        fi

        backup_dir="$(mktemp -d "${INSTALL_DIR}.backup.XXXXXX")"
        if ! mv "$INSTALL_DIR" "$backup_dir/previous-install"; then
            rm -rf "$clone_dir" "$backup_dir"
            error "Could not move the old installation directory; it was left untouched."
            exit 1
        fi
        if ! mv "$clone_dir" "$INSTALL_DIR"; then
            mv "$backup_dir/previous-install" "$INSTALL_DIR"
            rm -rf "$clone_dir" "$backup_dir"
            error "Could not prepare the new installation; the old directory was restored."
            exit 1
        fi
        info "Previous files were preserved at $backup_dir/previous-install"
    else
        git clone "$REPO_URL" "$INSTALL_DIR"
    fi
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
