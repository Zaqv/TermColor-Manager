from .. import banner, config
from .base import AppHandler


class TermColorHandler(AppHandler):
    name = "termcolor-manager"
    display_name = "TermColor Manager (banner)"

    def is_installed(self):
        return True

    def apply_color(self, hex_color):
        cfg = config.load()
        cfg["last_color"] = banner.normalize_hex(hex_color)
        config.save(cfg)
        return True

    def restore_default(self):
        cfg = config.load()
        cfg["last_color"] = None
        config.save(cfg)
        return True
