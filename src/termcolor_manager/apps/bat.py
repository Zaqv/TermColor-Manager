import os
import re

from .. import backup, banner, system
from . import textconfig
from .base import AppHandler

THEME_NAME = "TermColorManager"

TMTHEME_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>name</key>
    <string>TermColorManager</string>
    <key>settings</key>
    <array>
        <dict>
            <key>settings</key>
            <dict>
                <key>background</key>
                <string>#1e1e1e</string>
                <key>foreground</key>
                <string>#cccccc</string>
                <key>caret</key>
                <string>HEX_VALUE</string>
                <key>selection</key>
                <string>HEX_VALUE55</string>
            </dict>
        </dict>
        <dict>
            <key>name</key>
            <string>Keyword</string>
            <key>scope</key>
            <string>keyword, storage.type, storage.modifier</string>
            <key>settings</key>
            <dict>
                <key>foreground</key>
                <string>HEX_VALUE</string>
            </dict>
        </dict>
    </array>
    <key>uuid</key>
    <string>a1b2c3d4-0000-0000-0000-000000000000</string>
</dict>
</plist>
"""


class BatHandler(AppHandler):
    name = "bat"
    display_name = "Bat"
    binary_names = ["bat", "batcat"]
    config_paths = ["~/.config/bat/config"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        themes_dir = os.path.expanduser("~/.config/bat/themes")
        os.makedirs(themes_dir, exist_ok=True)
        with open(os.path.join(themes_dir, f"{THEME_NAME}.tmTheme"), "w", encoding="utf-8") as handle:
            handle.write(TMTHEME_TEMPLATE.replace("HEX_VALUE", value))

        line = f'--theme="{THEME_NAME}"'
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/bat/config")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            conf = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                conf = handle.read()

        conf = textconfig.replace_or_append_line(conf, re.compile(r'^\s*--theme=".*"\s*$'), line)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(conf)

        binary = "bat" if system.is_installed("bat") else "batcat"
        if system.is_installed(binary):
            system.run_command([binary, "cache", "--build"])
        return True
