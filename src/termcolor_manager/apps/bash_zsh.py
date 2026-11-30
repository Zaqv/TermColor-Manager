from .. import banner
from . import textconfig
from .base import AppHandler

SHELL_PROMPT_START = "# >>> termcolor-manager shell prompt start >>>"
SHELL_PROMPT_END = "# <<< termcolor-manager shell prompt end <<<"


class BashHandler(AppHandler):
    name = "bash"
    display_name = "Bash"
    binary_names = ["bash"]
    config_paths = ["~/.bashrc"]

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        block = (
            "_termcolor_manager_prompt() {\n"
            f'    PS1="\\[\\033[38;2;{r};{g};{b}m\\]\\u@\\h \\w \\$\\[\\033[0m\\] "\n'
            "}\n"
            "if declare -F _omb_util_add_prompt_command >/dev/null 2>&1; then\n"
            "    _omb_util_add_prompt_command _termcolor_manager_prompt\n"
            "else\n"
            "    _termcolor_manager_prompt\n"
            "fi"
        )
        textconfig.inject_block(
            self.config_paths[0], block, SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        return True

    def restore_default(self):
        return textconfig.remove_block(
            self.config_paths[0], SHELL_PROMPT_START, SHELL_PROMPT_END
        )


class ZshHandler(AppHandler):
    name = "zsh"
    display_name = "Zsh"
    binary_names = ["zsh"]
    config_paths = ["~/.zshrc"]

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        block = (
            f"PROMPT=$'%{{\\e[38;2;{r};{g};{b}m%}}"
            "%n@%m %~ %#%{\\e[0m%} '"
        )
        textconfig.inject_block(
            self.config_paths[0], block, SHELL_PROMPT_START, SHELL_PROMPT_END
        )
        return True

    def restore_default(self):
        return textconfig.remove_block(
            self.config_paths[0], SHELL_PROMPT_START, SHELL_PROMPT_END
        )
