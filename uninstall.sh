#!/usr/bin/env bash
set -uo pipefail

info() {
    printf "[INFO] %s\n" "$1"
}

success() {
    printf "[SUCCESS] %s\n" "$1"
}

if command -v termcolor >/dev/null 2>&1; then
    termcolor uninstall "$@"
    exit $?
fi

info "termcolor command not found, running manual cleanup..."

for rc in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.config/fish/config.fish" "$HOME/.p10k.zsh"; do
    if [ -f "$rc" ]; then
        sed -i '/# >>> termcolor-manager start >>>/,/# <<< termcolor-manager end <<</d' "$rc"
    fi
done

pip3 uninstall -y termcolor-manager 2>/dev/null || pip3 uninstall -y --break-system-packages termcolor-manager 2>/dev/null
rm -rf "$HOME/.local/share/termcolor-manager" "$HOME/.config/termcolor-manager"

success "TermColor Manager removed. Restart your terminal to finish."
