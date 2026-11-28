<div align="center">

# TermColor Manager

Change the colors of your terminal tools with a single hex code.

[![CI](https://img.shields.io/github/actions/workflow/status/Zaqv/TermColor-Manager/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/Zaqv/TermColor-Manager/actions)
![Version](https://img.shields.io/badge/version-1.0.0-5aaaff?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![Platform](https://img.shields.io/badge/platform-Linux-black?style=for-the-badge&logo=linux&logoColor=white)
![KDE neon](https://img.shields.io/badge/KDE%20neon-supported-1d99f3?style=for-the-badge&logo=kde&logoColor=white)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)

</div>

## Install on KDE neon

One command:

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/install.sh | bash
```

Or manually:

```bash
sudo apt update
sudo apt install -y python3 python3-pip git
git clone https://github.com/Zaqv/TermColor-Manager.git
cd termcolor-manager
chmod +x install.sh
./install.sh
```

Reload your shell and run:

```bash
source ~/.bashrc
termcolor
```

## Update

```bash
termcolor update
```

## Commands

| Command | Description |
| --- | --- |
| `termcolor` | Open the interactive menu |
| `termcolor history` | Show recent changes |
| `termcolor profiles list` | List saved color profiles |
| `termcolor profiles apply NAME` | Apply a saved profile |
| `termcolor reset` | Reset TermColor Manager settings |
| `termcolor update` | Update to the latest version |
| `termcolor version` | Show the installed version |

## Supported tools

Fastfetch, Hyfetch, Neofetch, Cava, tty-clock, Btop, Pokemon Colorscripts, Pipes.sh, Lolcat, Figlet, Starship, Oh My Zsh, Oh My Bash, Powerlevel10k, Fish, Bash, Zsh, Tmux, Yazi, Bat, Glow, cpufetch, onefetch, macchina, pokego, Kitty, Alacritty, Foot, Konsole, Ghostty and WezTerm.

## Adding a new tool

Create a class that extends `AppHandler` with `name`, `display_name`, `binary_names`, `config_paths` and `apply_color(hex_color)`.

- Built in: register it in `src/termcolor_manager/apps/registry.py`.
- Plugin: drop the `.py` file in `~/.config/termcolor-manager/plugins/`. See `plugins_example/`.

## License

MIT
