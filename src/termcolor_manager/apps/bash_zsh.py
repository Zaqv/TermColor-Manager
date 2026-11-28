from .. import banner
from . import textconfig
from .base import AppHandler


class BashHandler(AppHandler):
    name = "bash"
    display_name = "Bash"
    binary_names = ["bash"]
    config_paths = ["~/.bashrc"]

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        block = f'export PS1="\\[\\033[38;2;{r};{g};{b}m\\]\\u@\\h \\w \\$\\[\\033[0m\\] "'
        textconfig.inject_block(self.config_paths[0], block)
        return True


class ZshHandler(AppHandler):
    name = "zsh"
    display_name = "Zsh"
    binary_names = ["zsh"]
    config_paths = ["~/.zshrc"]

    def apply_color(self, hex_color):
        block = f'PROMPT="%F{{#{banner.normalize_hex(hex_color)}}}%n@%m %~ %#%f "'
        textconfig.inject_block(self.config_paths[0], block)
        return True
