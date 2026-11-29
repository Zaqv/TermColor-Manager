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

    def bat_binary(self):
        for binary in ("batcat", "bat"):
            if not system.is_installed(binary):
                continue
            result = system.run_command([binary, "--version"])
            if result is None or result.returncode != 0:
                continue
            version_output = (result.stdout or "") + (result.stderr or "")
            if re.search(r"\bbat(?:cat)?\s+v?\d+\.\d+(?:\.\d+)?\b", version_output, re.IGNORECASE):
                return binary
        return None

    def is_installed(self):
        return self.bat_binary() is not None or self.existing_config_path() is not None

    def apply_color(self, hex_color):
        binary = self.bat_binary()
        if binary is None:
            raise RuntimeError(
                "The installed 'bat' command is not sharkdp/bat; install batcat or sharkdp/bat first"
            )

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

        system.run_command([binary, "cache", "--build"])
        return True
