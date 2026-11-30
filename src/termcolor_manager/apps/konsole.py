import glob
import os
import re

from .. import backup, banner, system
from . import textconfig
from .base import AppHandler

SCHEME_NAME = "TermColorManager"

SCHEME_TEMPLATE = """[Background]
Color=0,0,0

[BackgroundIntense]
Color=0,0,0

[Foreground]
Color=RGB_VALUE

[ForegroundIntense]
Color=RGB_VALUE

[General]
Description=TermColor Manager
Opacity=1
Wallpaper=
"""


class KonsoleHandler(AppHandler):
    name = "konsole"
    display_name = "Konsole"
    binary_names = ["konsole"]
    config_paths = ["~/.local/share/konsole"]

    def is_installed(self):
        profiles = glob.glob(os.path.expanduser("~/.local/share/konsole/*.profile"))
        return bool(profiles) or system.is_installed("konsole")

    def restore_default(self):
        directory = os.path.expanduser("~/.local/share/konsole")
        restored = False
        pattern = re.compile(r"^\s*ColorScheme=TermColorManager\s*$", re.MULTILINE)
        for profile_path in glob.glob(os.path.join(directory, "*.profile")):
            if backup.restore_file(profile_path, self.name):
                restored = True
                continue
            with open(profile_path, "r", encoding="utf-8") as handle:
                content = handle.read()
            updated = pattern.sub("", content)
            if updated != content:
                with open(profile_path, "w", encoding="utf-8") as handle:
                    handle.write(updated)
                restored = True

        scheme_path = os.path.join(directory, f"{SCHEME_NAME}.colorscheme")
        if backup.restore_file(scheme_path, self.name):
            restored = True
        elif os.path.isfile(scheme_path):
            os.remove(scheme_path)
            restored = True
        return restored

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        directory = os.path.expanduser("~/.local/share/konsole")
        os.makedirs(directory, exist_ok=True)
        scheme_path = os.path.join(directory, f"{SCHEME_NAME}.colorscheme")
        backup.backup_file(scheme_path, self.name)
        with open(scheme_path, "w", encoding="utf-8") as handle:
            handle.write(SCHEME_TEMPLATE.replace("RGB_VALUE", f"{r},{g},{b}"))

        pattern = re.compile(r"^\s*ColorScheme=.*$")
        for profile_path in glob.glob(os.path.join(directory, "*.profile")):
            backup.backup_file(profile_path, self.name)
            with open(profile_path, "r", encoding="utf-8") as handle:
                content = handle.read()
            content = textconfig.replace_or_append_line(
                content, pattern, f"ColorScheme={SCHEME_NAME}", section_header="[Appearance]"
            )
            with open(profile_path, "w", encoding="utf-8") as handle:
                handle.write(content)
        return True
