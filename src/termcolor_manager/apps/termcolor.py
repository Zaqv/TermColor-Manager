from .. import banner, config
from .base import AppHandler


class TermColorHandler(AppHandler):
    name = "termcolor-manager"
    display_name = "TermColor Manager (banner)"
    supports_rainbow = True

    def is_installed(self):
        return True

    def apply_color(self, hex_color):
        cfg = config.load()
        cfg["last_color"] = banner.normalize_hex(hex_color)
        cfg["banner_rainbow"] = False
        config.save(cfg)
        return True

    def apply_rainbow(self):
        cfg = config.load()
        cfg["banner_rainbow"] = True
        config.save(cfg)
        return True

    def restore_default(self):
        cfg = config.load()
        cfg["last_color"] = None
        cfg["banner_rainbow"] = False
        config.save(cfg)
        return True
