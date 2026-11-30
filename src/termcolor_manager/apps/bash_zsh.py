import os

from .. import banner
from . import textconfig
from .base import AppHandler

SHELL_PROMPT_START = "# >>> termcolor-manager shell prompt start >>>"
SHELL_PROMPT_END = "# <<< termcolor-manager shell prompt end <<<"
BASH_COLOR_PATH = "~/.config/termcolor-manager/shell-prompt.bash.color"
ZSH_COLOR_PATH = "~/.config/termcolor-manager/shell-prompt.zsh.color"


class BashHandler(AppHandler):
    name = "bash"
    display_name = "Bash"
    binary_names = ["bash"]
    config_paths = ["~/.bashrc"]

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        color_path = os.path.expanduser(BASH_COLOR_PATH)
        os.makedirs(os.path.dirname(color_path), exist_ok=True)
        with open(color_path, "w", encoding="utf-8") as handle:
            handle.write(f"{r} {g} {b}\n")

        block = (
            "_termcolor_manager_prompt() {\n"
            f'    local color_file="${{HOME}}/.config/termcolor-manager/shell-prompt.bash.color"\n'
            "    local r g b\n"
            '    if IFS=" " read -r r g b < "$color_file" && '
            '[[ "$r" =~ ^[0-9]{1,3}$ && "$g" =~ ^[0-9]{1,3}$ && "$b" =~ ^[0-9]{1,3}$ ]] && '
            "(( 10#$r <= 255 && 10#$g <= 255 && 10#$b <= 255 )); then\n"
            '        PS1="\\\\[\\\\033[38;2;${r};${g};${b}m\\\\]\\\\u@\\\\h \\\\w \\\\$\\\\[\\\\033[0m\\\\] "\n'
            "    else\n"
            '        PS1="${_termcolor_manager_original_ps1}"\n'
            "    fi\n"
            "}\n"
            "_termcolor_manager_original_ps1=${PS1-}\n"
            "if declare -F _omb_util_add_prompt_command >/dev/null 2>&1; then\n"
            "    _omb_util_add_prompt_command _termcolor_manager_prompt\n"
            "else\n"
            '    case " ${PROMPT_COMMAND[*]-} " in\n'
            '        *" _termcolor_manager_prompt "*) ;;\n'
            '        *)\n'
            '            if [[ $(declare -p PROMPT_COMMAND 2>/dev/null) == "declare -a"* ]]; then\n'
            "                PROMPT_COMMAND+=( _termcolor_manager_prompt )\n"
            "            else\n"
            '                PROMPT_COMMAND="${PROMPT_COMMAND:+${PROMPT_COMMAND};}_termcolor_manager_prompt"\n'
            "            fi\n"
            "            ;;\n"
            "    esac\n"
            "fi"
        )
        textconfig.inject_block(
            self.config_paths[0], block, SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        return True

    def restore_default(self):
        restored = textconfig.remove_block(
            self.config_paths[0], SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        color_path = os.path.expanduser(BASH_COLOR_PATH)
        if os.path.isfile(color_path):
            os.remove(color_path)
            restored = True
        return restored


class ZshHandler(AppHandler):
    name = "zsh"
    display_name = "Zsh"
    binary_names = ["zsh"]
    config_paths = ["~/.zshrc"]

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        color_path = os.path.expanduser(ZSH_COLOR_PATH)
        os.makedirs(os.path.dirname(color_path), exist_ok=True)
        with open(color_path, "w", encoding="utf-8") as handle:
            handle.write(f"{r} {g} {b}\n")

        block = (
            "_termcolor_manager_prompt() {\n"
            '    local color_file="${HOME}/.config/termcolor-manager/shell-prompt.zsh.color"\n'
            "    local r g b\n"
            '    if IFS=" " read -r r g b < "$color_file" && '
            '[[ "$r" =~ \'^[0-9]{1,3}$\' && "$g" =~ \'^[0-9]{1,3}$\' && "$b" =~ \'^[0-9]{1,3}$\' ]] && '
            "(( 10#$r <= 255 && 10#$g <= 255 && 10#$b <= 255 )); then\n"
            "        PROMPT=$'%{\\\\e[38;2;'${r}';'${g}';'${b}'m%}%n@%m %~ %#%{\\\\e[0m%} '\n"
            "    else\n"
            "        PROMPT=$_termcolor_manager_original_prompt\n"
            "    fi\n"
            "}\n"
            "typeset -g _termcolor_manager_original_prompt=$PROMPT\n"
            "(( ${precmd_functions[(Ie)_termcolor_manager_prompt]} )) || "
            "precmd_functions+=(_termcolor_manager_prompt)"
        )
        textconfig.inject_block(
            self.config_paths[0], block, SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        return True

    def restore_default(self):
        restored = textconfig.remove_block(
            self.config_paths[0], SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        color_path = os.path.expanduser(ZSH_COLOR_PATH)
        if os.path.isfile(color_path):
            os.remove(color_path)
            restored = True
        return restored
