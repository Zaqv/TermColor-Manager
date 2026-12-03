import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import call, patch

from termcolor_manager import backup, banner, colors, config, profiles, updates
from termcolor_manager.apps.bat import BatHandler
from termcolor_manager.apps.bash_zsh import (
    SHELL_PROMPT_END,
    SHELL_PROMPT_START,
    BashHandler,
    ZshHandler,
)
from termcolor_manager.apps.btop import BtopHandler
from termcolor_manager.apps.cava import CavaHandler
from termcolor_manager.apps.fastfetch import DEFAULT_MODULES, FastfetchHandler
from termcolor_manager.apps.kitty import KittyHandler
from termcolor_manager.apps.konsole import KonsoleHandler, SCHEME_NAME
from termcolor_manager.apps.shell_frameworks import (
    SHELL_FRAMEWORK_END,
    SHELL_FRAMEWORK_START,
    OhMyBashHandler,
    OhMyZshHandler,
)
from termcolor_manager.apps.termcolor import TermColorHandler
from termcolor_manager.apps.tty_clock import (
    END_MARKER as TTY_CLOCK_END_MARKER,
    START_MARKER as TTY_CLOCK_START_MARKER,
    TtyClockHandler,
)
from termcolor_manager.apps.tmux import TmuxHandler
from termcolor_manager.apps.wrappers import (
    CpufetchHandler,
    FigletHandler,
    PipesHandler,
    RC_FILES,
    remove_legacy_rainbow_wrappers,
)
from termcolor_manager.cli import build_parser, main
from termcolor_manager.menu import (
    apply_to_handlers,
    copy_to_clipboard,
    handle_color_flow,
    read_color_input,
    manual_selection,
    restore_selection,
    select_preset,
    select_option,
    show_main_menu,
    show_color_preview,
)


class ColorTests(unittest.TestCase):
    def test_preset_count_and_unique_colors(self):
        self.assertEqual(len(colors.PRESETS), 40)
        self.assertEqual(len({colors.preset_hex(index) for index in range(40)}), 40)

    def test_hex_and_rgb_inputs_normalize(self):
        self.assertEqual(colors.normalize_color("#FF0080", "hex"), "ff0080")
        self.assertEqual(colors.normalize_color("255, 0, 128", "rgb"), "ff0080")
        self.assertEqual(colors.normalize_color("rgb(0, 0, 255)", "rgb"), "0000ff")
        self.assertEqual(colors.parse_color("#FF0080"), ("ff0080", "hex"))
        self.assertEqual(colors.parse_color("rgb(0, 0, 255)"), ("0000ff", "rgb"))

    def test_invalid_rgb_inputs_are_rejected(self):
        for value in ("256, 0, 0", "rgb(0, 0, 1", "1, 2", "red"):
            with self.subTest(value=value):
                self.assertIsNone(colors.normalize_color(value, "rgb"))

    def test_color_preview_shows_swatch_hex_and_rgb(self):
        output = StringIO()
        with redirect_stdout(output):
            show_color_preview("ff0080")
        rendered = output.getvalue()
        self.assertIn("████\n████", rendered)
        self.assertIn("#ff0080", rendered)
        self.assertIn("RGB 255, 0, 128", rendered)
        self.assertIn(banner.ansi_color("ff0080"), rendered)

    def test_default_banner_uses_four_cyan_to_baby_blue_gradient_stops(self):
        rendered = banner.render_banner()
        for color in banner.BANNER_GRADIENT:
            self.assertIn(banner.ansi_color(color), rendered)
        self.assertIn("\033[38;2;0;207;213m", rendered)
        self.assertIn("\033[38;2;182;229;255m", rendered)

    def test_custom_banner_color_remains_available(self):
        rendered = banner.render_banner("ff0000")
        self.assertIn(banner.ansi_color("ff0000"), rendered)
        self.assertNotIn(banner.ansi_color(banner.BANNER_GRADIENT[0]), rendered)

    def test_preset_selector_updates_side_preview_with_arrow_keys(self):
        output = StringIO()
        with patch("termcolor_manager.menu.read_key", side_effect=("down", "enter")), patch(
            "termcolor_manager.menu.clear_screen"
        ) as clear, patch(
            "termcolor_manager.menu.shutil.get_terminal_size", return_value=(80, 24)
        ), patch("termcolor_manager.menu.sys.stdin.isatty", return_value=True), redirect_stdout(
            output
        ):
            selected = select_preset()

        self.assertEqual(selected, colors.preset_hex(1))
        rendered = output.getvalue()
        self.assertIn("Ruby", rendered)
        self.assertIn("Crimson", rendered)
        self.assertIn("\033[48;2;220;20;60m", rendered)
        self.assertGreaterEqual(clear.call_count, 3)

    def test_main_menu_uses_arrow_navigation(self):
        with patch("termcolor_manager.menu.read_key", side_effect=("down", "enter")), patch(
            "termcolor_manager.menu.clear_screen"
        ) as clear, patch("termcolor_manager.menu.banner.render_banner", return_value="banner"):
            self.assertEqual(show_main_menu(), "2")
        self.assertEqual(clear.call_count, 3)

    def test_select_option_accepts_w_and_s_as_navigation_keys(self):
        with patch(
            "termcolor_manager.menu.read_key", side_effect=("s", "w", "enter")
        ), patch("termcolor_manager.menu.clear_screen"):
            self.assertEqual(select_option("Test", ("First", "Second")), 0)

    def test_main_menu_exposes_single_preset_import_export_option(self):
        output = StringIO()
        with patch("termcolor_manager.menu.read_key", side_effect=("down", "down", "down", "enter")), patch(
            "termcolor_manager.menu.clear_screen"
        ), patch("termcolor_manager.menu.banner.render_banner", return_value="banner"), redirect_stdout(
            output
        ):
            self.assertEqual(show_main_menu(), "4")
        self.assertIn("> [4] Import / export Preset", output.getvalue())
        self.assertNotIn("Import preset from share code", output.getvalue())
        self.assertNotIn("Export preset as share code", output.getvalue())

    def test_escape_from_main_menu_exits(self):
            with patch("termcolor_manager.menu.read_key", return_value="escape"), patch(
                "termcolor_manager.menu.clear_screen"
            ):
                self.assertEqual(show_main_menu(), "0")


class ColorMenuTests(unittest.TestCase):
    def test_menu_has_no_rainbow_option(self):
        output = StringIO()
        with patch("termcolor_manager.menu.prompt", return_value="4"), redirect_stdout(output):
            selection = read_color_input()
        self.assertEqual(selection, "back")
        self.assertNotIn("rainbow", output.getvalue().lower())

    def test_escape_from_color_type_menu_returns_to_main_menu(self):
        with patch("termcolor_manager.menu.select_option", return_value=None):
            self.assertEqual(read_color_input(), "back")

    def test_escape_from_preset_list_returns_to_color_type_menu(self):
        with patch("termcolor_manager.menu.select_option", side_effect=(0, 1)), patch(
            "termcolor_manager.menu.select_preset", return_value=None
        ), patch("termcolor_manager.menu.prompt", return_value="#ff0080"):
            self.assertEqual(read_color_input(), ("ff0080", "hex"))

    def test_color_preview_is_shown_before_apply(self):
        calls = []
        with patch("termcolor_manager.menu.read_color_input", return_value=("ff0080", "hex")), patch(
            "termcolor_manager.menu.clear_screen"
        ), patch(
            "termcolor_manager.menu.show_color_preview",
            side_effect=lambda color: calls.append(("preview", color)),
        ), patch(
            "termcolor_manager.menu.apply_to_handlers",
            side_effect=lambda handlers, color, cfg: calls.append(("apply", color)) or True,
        ), patch("termcolor_manager.menu.offer_save_preset"):
            handle_color_flow([TermColorHandler()], {})
        self.assertEqual(calls, [("preview", "ff0080"), ("apply", "ff0080")])

    def test_declining_apply_returns_to_color_choices(self):
        choices = iter([("ff0080", "hex"), ("007fff", "preset")])
        applied = []
        with patch("termcolor_manager.menu.read_color_input", side_effect=lambda: next(choices)), patch(
            "termcolor_manager.menu.clear_screen"
        ), patch("termcolor_manager.menu.show_color_preview"), patch(
            "termcolor_manager.menu.apply_to_handlers",
            side_effect=lambda handlers, color, cfg: applied.append(color) or color == "007fff",
        ), patch("termcolor_manager.menu.offer_save_preset") as save_profile:
            handle_color_flow([TermColorHandler()], {})
        self.assertEqual(applied, ["ff0080", "007fff"])
        save_profile.assert_not_called()

    def test_only_manual_hex_or_rgb_can_be_saved_as_preset(self):
        for source, should_offer_preset in (("hex", True), ("rgb", True), ("preset", False)):
            with self.subTest(source=source):
                with patch(
                    "termcolor_manager.menu.read_color_input",
                    return_value=("ff0080", source),
                ), patch("termcolor_manager.menu.clear_screen"), patch(
                    "termcolor_manager.menu.show_color_preview"
                ), patch(
                    "termcolor_manager.menu.apply_to_handlers", return_value=True
                ), patch("termcolor_manager.menu.offer_save_preset") as save_preset:
                    handle_color_flow([TermColorHandler()], {})
                self.assertEqual(save_preset.called, should_offer_preset)

    def test_restore_menu_allows_manual_app_selection(self):
        handler = TermColorHandler()
        with patch("termcolor_manager.menu.select_option", return_value=1), patch(
            "termcolor_manager.menu.manual_selection", return_value=[handler]
        ), patch("termcolor_manager.menu.confirm", return_value=True), patch(
            "termcolor_manager.menu.restore_defaults"
        ) as restore:
            restore_selection([handler, CavaHandler()], {})
        restore.assert_called_once_with([handler], {})

    def test_restore_menu_can_restore_all_detected_apps(self):
        handlers = [TermColorHandler(), CavaHandler()]
        with patch("termcolor_manager.menu.select_option", return_value=0), patch(
            "termcolor_manager.menu.confirm", return_value=True
        ), patch("termcolor_manager.menu.restore_defaults") as restore:
            restore_selection(handlers, {})
        restore.assert_called_once_with(handlers, {})

    def test_manual_selection_returns_none_for_back_command(self):
        with patch("termcolor_manager.menu.prompt", return_value="0"):
            self.assertIsNone(manual_selection([TermColorHandler(), CavaHandler()]))

    def test_manual_selection_adds_multiple_handlers_and_applies_on_second_enter(self):
        handlers = [TermColorHandler(), CavaHandler()]
        with patch("termcolor_manager.menu.sys.stdin.isatty", return_value=True), patch(
            "termcolor_manager.menu.read_key",
            side_effect=("enter", "down", "enter", "enter"),
        ), patch("termcolor_manager.menu.clear_screen"):
            self.assertEqual(manual_selection(handlers), handlers)

    def test_manual_selection_space_removes_selected_handler(self):
        handlers = [TermColorHandler(), CavaHandler()]
        with patch("termcolor_manager.menu.sys.stdin.isatty", return_value=True), patch(
            "termcolor_manager.menu.read_key",
            side_effect=("enter", " ", "down", "enter", "enter"),
        ), patch("termcolor_manager.menu.clear_screen"):
            self.assertEqual(manual_selection(handlers), [handlers[1]])

    def test_apply_saved_preset_lets_menu_choose_multiple_apps(self):
        btop = BtopHandler()
        cava = CavaHandler()
        selected = [cava]
        handlers = {"btop": btop, "cava": cava}
        with patch(
            "termcolor_manager.menu.profiles.load_profile",
            return_value={"name": "Ocean", "color": "00aaff", "apps": ["btop", "cava"]},
        ), patch(
            "termcolor_manager.menu.registry.get_by_name",
            side_effect=lambda name: handlers.get(name),
        ), patch(
            "termcolor_manager.menu.registry.detect_installed",
            return_value=[btop, cava],
        ), patch.object(btop, "is_installed", return_value=True), patch.object(
            cava, "is_installed", return_value=True
        ), patch(
            "termcolor_manager.menu.manual_selection", return_value=selected
        ) as choose, patch(
            "termcolor_manager.menu.config.load", return_value={}
        ), patch(
            "termcolor_manager.menu.apply_to_handlers", return_value=True
        ) as apply:
            from termcolor_manager.menu import apply_saved_preset

            self.assertTrue(apply_saved_preset("Ocean", choose_apps=True))

        choose.assert_called_once_with([btop, cava])
        apply.assert_called_once_with(selected, "00aaff", {})

    def test_apply_saved_preset_offers_all_installed_apps(self):
        btop = BtopHandler()
        cava = CavaHandler()
        selected = [btop, cava]
        with patch(
            "termcolor_manager.menu.profiles.load_profile",
            return_value={"name": "Ocean", "color": "a89b76", "apps": ["cava"]},
        ), patch(
            "termcolor_manager.menu.registry.detect_installed",
            return_value=selected,
        ), patch(
            "termcolor_manager.menu.manual_selection", return_value=selected
        ) as choose, patch(
            "termcolor_manager.menu.config.load", return_value={}
        ), patch(
            "termcolor_manager.menu.apply_to_handlers", return_value=True
        ) as apply:
            from termcolor_manager.menu import apply_saved_preset

            self.assertTrue(apply_saved_preset("Ocean", choose_apps=True))

        choose.assert_called_once_with(selected)
        apply.assert_called_once_with(selected, "a89b76", {})

    def test_restore_manual_selection_back_returns_to_restore_scope(self):
        with patch(
            "termcolor_manager.menu.select_option", side_effect=(1, 2)
        ) as select, patch(
            "termcolor_manager.menu.manual_selection", return_value=None
        ), patch("termcolor_manager.menu.restore_defaults") as restore:
            restore_selection([TermColorHandler(), CavaHandler()], {})
        self.assertEqual(select.call_count, 2)
        restore.assert_not_called()

    def test_legacy_rainbow_wrapper_is_removed_but_solid_wrapper_is_kept(self):
        rainbow_config = (
            "# >>> termcolor-manager start >>>\n"
            "figlet() { command figlet \"$@\" | awk 'colors[0]=31; "
            "colors[1]=33; colors[2]=32; colors[3]=36; colors[4]=34; colors[5]=35;'; }\n"
            "# <<< termcolor-manager end <<<\n"
        )
        solid_config = (
            "# >>> termcolor-manager start >>>\n"
            "figlet() { command figlet \"$@\" | printf '\\033[38;2;1;2;3m'; }\n"
            "# <<< termcolor-manager end <<<\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            bashrc = Path(directory) / ".bashrc"
            zshrc = Path(directory) / ".zshrc"
            bashrc.write_text(rainbow_config, encoding="utf-8")
            zshrc.write_text(solid_config, encoding="utf-8")
            with patch(
                "termcolor_manager.apps.wrappers.RC_FILES",
                (str(bashrc), str(zshrc)),
            ):
                self.assertEqual(remove_legacy_rainbow_wrappers(), 1)
            self.assertNotIn("termcolor-manager start", bashrc.read_text(encoding="utf-8"))
            self.assertEqual(zshrc.read_text(encoding="utf-8"), solid_config)

    def test_termcolor_is_a_selectable_color_target(self):
        self.assertTrue(TermColorHandler().is_installed())

    def test_coloring_other_app_does_not_change_termcolor_banner_color(self):
        handler = CavaHandler()
        cfg = {"confirm_before_apply": False, "last_color": "123456"}
        output = StringIO()
        with patch.object(handler, "is_installed", return_value=True), patch.object(
            handler, "apply_color"
        ), patch("termcolor_manager.menu.config.save") as save_config, patch(
            "termcolor_manager.menu.history.add_entry"
        ), patch("termcolor_manager.menu.progress.render"), redirect_stdout(output):
            apply_to_handlers([handler], "abcdef", cfg)
        self.assertEqual(cfg["last_color"], "123456")
        save_config.assert_not_called()

    def test_old_rainbow_banner_setting_is_removed_from_config(self):
        with tempfile.TemporaryDirectory() as directory:
            config_file = Path(directory) / "config.json"
            config_file.write_text(
                '{"banner_rainbow": true, "last_color": "123456"}',
                encoding="utf-8",
            )
            with patch.object(config.paths, "CONFIG_FILE", str(config_file)), patch.object(
                config.paths, "ensure_directories"
            ):
                loaded = config.load()
            self.assertNotIn("banner_rainbow", loaded)
            self.assertNotIn("banner_rainbow", config_file.read_text(encoding="utf-8"))


class TtyClockTests(unittest.TestCase):
    def test_purple_color_is_written_to_bash_zsh_and_fish_configs(self):
        handler = TtyClockHandler()
        with tempfile.TemporaryDirectory() as directory:
            config_paths = {
                "bash": os.path.join(directory, ".bashrc"),
                "zsh": os.path.join(directory, ".zshrc"),
                "fish": os.path.join(directory, "fish", "config.fish"),
            }
            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.apps.tty_clock.SHELL_CONFIGS", config_paths
            ), patch(
                "termcolor_manager.apps.tty_clock.os.path.isfile", return_value=True
            ), patch(
                "termcolor_manager.apps.tty_clock.TtyClockHandler._remove_legacy_alias"
            ), patch(
                "termcolor_manager.apps.tty_clock.textconfig.inject_block"
            ) as inject_block:
                self.assertTrue(handler.apply_color("800080"))

            calls = {call.args[0]: call.args[1] for call in inject_block.call_args_list}
            for shell in ("bash", "zsh"):
                self.assertIn('command tty-clock -c -C "$color_index" "$@"', calls[config_paths[shell]])
            self.assertIn('command tty-clock -c -C "$color_index" $argv', calls[config_paths["fish"]])
            self.assertIn("tty-clock.color", calls[config_paths["bash"]])
            self.assertEqual(
                (Path(directory) / ".config/termcolor-manager/tty-clock.color").read_text(
                    encoding="utf-8"
                ),
                "5\n",
            )

    def test_installed_fish_gets_a_config_even_when_it_does_not_exist_yet(self):
        handler = TtyClockHandler()
        with tempfile.TemporaryDirectory() as directory:
            config_paths = {
                "bash": "/tmp/test-bashrc",
                "zsh": "/tmp/test-zshrc",
                "fish": "/tmp/test-fish-config",
            }
            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.apps.tty_clock.SHELL_CONFIGS", config_paths
            ), patch(
                "termcolor_manager.apps.tty_clock.os.path.isfile", return_value=False
            ), patch(
                "termcolor_manager.apps.tty_clock.system.is_installed",
                side_effect=lambda shell: shell == "fish",
            ), patch(
                "termcolor_manager.apps.tty_clock.TtyClockHandler._remove_legacy_alias"
            ), patch(
                "termcolor_manager.apps.tty_clock.textconfig.inject_block"
            ) as inject_block:
                self.assertTrue(handler.apply_color("800080"))

            inject_block.assert_called_once()
            self.assertEqual(inject_block.call_args.args[0], config_paths["fish"])
            self.assertIn("tty-clock.color", inject_block.call_args.args[1])

    def test_running_bash_shell_uses_the_most_recent_tty_clock_color(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            bin_dir = home / "bin"
            bin_dir.mkdir()
            fake_clock = bin_dir / "tty-clock"
            fake_clock.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\"\n", encoding="utf-8")
            fake_clock.chmod(0o755)
            config_paths = {
                "bash": str(home / ".bashrc"),
                "zsh": str(home / ".zshrc"),
                "fish": str(home / ".config/fish/config.fish"),
            }
            Path(config_paths["bash"]).touch()
            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.apps.tty_clock.SHELL_CONFIGS", config_paths
            ), patch(
                "termcolor_manager.apps.tty_clock.os.path.isfile",
                side_effect=lambda path: path == config_paths["bash"],
            ), patch(
                "termcolor_manager.apps.tty_clock.system.is_installed",
                return_value=False,
            ), patch(
                "termcolor_manager.apps.tty_clock.TtyClockHandler._remove_legacy_alias"
            ):
                TtyClockHandler().apply_color("800080")

            command = (
                '. "$HOME/.bashrc"; tty-clock first; '
                'printf "2\\n" > "$HOME/.config/termcolor-manager/tty-clock.color"; '
                "tty-clock second"
            )
            result = subprocess.run(
                ["bash", "--noprofile", "--norc", "-c", command],
                check=True,
                capture_output=True,
                text=True,
                env={
                    **os.environ,
                    "HOME": directory,
                    "PATH": f"{bin_dir}:{os.environ['PATH']}",
                },
            )

        self.assertEqual(
            result.stdout.splitlines(),
            ["-c -C 5 first", "-c -C 2 second"],
        )

    def test_restore_removes_only_tty_clock_owned_blocks(self):
        handler = TtyClockHandler()
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"HOME": directory}
        ), patch(
            "termcolor_manager.apps.tty_clock.SHELL_CONFIGS",
            {"bash": "~/.bashrc", "fish": "~/.config/fish/config.fish"},
        ), patch(
            "termcolor_manager.apps.tty_clock.textconfig.remove_block",
            return_value=True,
        ) as remove_block:
            self.assertTrue(handler.restore_default())

        self.assertEqual(remove_block.call_count, 2)
        self.assertTrue(
            all(
                call.args[1:] == (TTY_CLOCK_START_MARKER, TTY_CLOCK_END_MARKER)
                for call in remove_block.call_args_list
            )
        )


class ShellIntegrationTests(unittest.TestCase):
    def test_zsh_prompt_uses_valid_truecolor_prompt_escapes(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"HOME": directory}
        ), patch("termcolor_manager.apps.bash_zsh.textconfig.inject_block") as inject:
            self.assertTrue(ZshHandler().apply_color("800080"))
            prompt = inject.call_args.args[1]
            self.assertIn("read -r r g b", prompt)
            self.assertIn("precmd_functions+=(_termcolor_manager_prompt)", prompt)
            self.assertIn("%{\\\\e[38;2;'", prompt)
            self.assertEqual(
                inject.call_args.args[2:],
                (SHELL_PROMPT_START, SHELL_PROMPT_END),
            )
            self.assertEqual(
                (Path(directory) / ".config/termcolor-manager/shell-prompt.zsh.color").read_text(
                    encoding="utf-8"
                ),
                "128 0 128\n",
            )

    def test_bash_prompt_registers_after_oh_my_bash_theme_hook(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"HOME": directory}
        ), patch("termcolor_manager.apps.bash_zsh.textconfig.inject_block") as inject:
            self.assertTrue(BashHandler().apply_color("800080"))
            block = inject.call_args.args[1]
            self.assertIn("read -r r g b", block)
            self.assertIn("PROMPT_COMMAND", block)
            self.assertIn("_omb_util_add_prompt_command _termcolor_manager_prompt", block)
            self.assertEqual(
                inject.call_args.args[2:],
                (SHELL_PROMPT_START, SHELL_PROMPT_END),
            )

    def test_running_bash_prompt_reads_the_latest_color_without_resourcing(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"HOME": directory}
        ):
            BashHandler().apply_color("800080")
            command = (
                '. "$HOME/.bashrc"; _termcolor_manager_prompt; printf "%s\\n" "$PS1"; '
                'printf "1 2 3\\n" > "$HOME/.config/termcolor-manager/shell-prompt.bash.color"; '
                '_termcolor_manager_prompt; printf "%s\\n" "$PS1"'
            )
            result = subprocess.run(
                ["bash", "--noprofile", "--norc", "-c", command],
                check=True,
                capture_output=True,
                text=True,
                env={**os.environ, "HOME": directory},
            )

        self.assertIn("38;2;128;0;128m", result.stdout.splitlines()[0])
        self.assertIn("38;2;1;2;3m", result.stdout.splitlines()[1])

    def test_oh_my_zsh_uses_working_zsh_prompt_instead_of_hex_foreground(self):
        with patch.object(ZshHandler, "apply_color", return_value=True) as apply:
            self.assertTrue(OhMyZshHandler().apply_color("800080"))
        apply.assert_called_once_with("800080")

    def test_oh_my_bash_reuses_bash_handler_and_removes_legacy_prompt_block(self):
        with patch(
            "termcolor_manager.apps.shell_frameworks.textconfig.remove_block",
            return_value=True,
        ) as remove_block, patch.object(BashHandler, "apply_color", return_value=True) as apply:
            self.assertTrue(OhMyBashHandler().apply_color("800080"))
        remove_block.assert_called_once_with(
            "~/.bashrc", SHELL_FRAMEWORK_START, SHELL_FRAMEWORK_END
        )
        apply.assert_called_once_with("800080")

    def test_oh_my_bash_restore_removes_legacy_and_current_prompt_blocks(self):
        with patch(
            "termcolor_manager.apps.shell_frameworks.textconfig.remove_block",
            return_value=True,
        ) as remove_block, patch.object(BashHandler, "restore_default", return_value=False):
            self.assertTrue(OhMyBashHandler().restore_default())
        remove_block.assert_called_once_with(
            "~/.bashrc", SHELL_FRAMEWORK_START, SHELL_FRAMEWORK_END
        )

class CavaTests(unittest.TestCase):
    def test_cava_version_prefers_executable_over_installed_package_metadata(self):
        executable_result = SimpleNamespace(
            stdout="cava 1.0.0\n", stderr="", returncode=0
        )
        with patch(
            "termcolor_manager.apps.cava.system.which",
            return_value="/usr/local/bin/cava",
        ), patch(
            "termcolor_manager.apps.cava.system.run_command",
            return_value=SimpleNamespace(returncode=1, stdout="", stderr=""),
        ) as package_query, patch(
            "termcolor_manager.apps.cava.subprocess.run",
            return_value=executable_result,
        ) as run:
            from termcolor_manager.apps.cava import get_cava_version

            self.assertEqual(get_cava_version(), (1, 0, 0))

        run.assert_called_once_with(
            ["cava", "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3,
            check=False,
        )
        self.assertFalse(
            any(
                call.args[0][:2] == ["dpkg-query", "-W"]
                for call in package_query.call_args_list
            )
        )

    def test_cava_version_uses_metadata_for_package_owned_executable(self):
        package_owner = SimpleNamespace(returncode=0, stdout="cava: /usr/bin/cava\n")
        package_version = SimpleNamespace(returncode=0, stdout="0.7.4-1build2\n")
        with patch(
            "termcolor_manager.apps.cava.system.which", return_value="/usr/bin/cava"
        ), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[package_owner, package_version],
        ) as package_query, patch(
            "termcolor_manager.apps.cava.subprocess.run"
        ) as executable_query:
            from termcolor_manager.apps.cava import get_cava_version

            self.assertEqual(get_cava_version(), (0, 7, 4))

        package_query.assert_has_calls(
            [
                call(["dpkg-query", "-S", "/usr/bin/cava"]),
                call(["dpkg-query", "-W", "-f=${Version}", "cava"]),
            ]
        )
        executable_query.assert_not_called()

    def apply_with_version(self, version, reload_result):
        temporary_directory = tempfile.TemporaryDirectory()
        config_path = Path(temporary_directory.name) / "config"
        config_path.write_text("[color]\nforeground = red\n", encoding="utf-8")
        handler = CavaHandler()
        patches = (
            patch.object(handler, "existing_config_path", return_value=str(config_path)),
            patch("termcolor_manager.apps.cava.get_cava_version", return_value=version),
            patch("termcolor_manager.apps.cava.backup.backup_file"),
            patch("termcolor_manager.apps.cava.system.run_command", return_value=reload_result),
        )
        return temporary_directory, config_path, handler, patches

    def test_supported_cava_gets_exact_hex_and_live_color_reload(self):
        temp_dir, config_path, handler, patches = self.apply_with_version(
            (0, 10, 4), SimpleNamespace(returncode=0)
        )
        with temp_dir, patches[0], patches[1], patches[2], patches[3] as run:
            self.assertTrue(handler.apply_color("50c878"))

            import configparser

            parser = configparser.ConfigParser(interpolation=None)
            parser.read(config_path)
            self.assertEqual(parser["color"]["foreground"], "'#50c878'")
            self.assertEqual(parser["color"]["gradient"], "0")
            self.assertEqual(parser["output"]["method"], "noncurses")
            run.assert_called_once_with(["pkill", "-USR2", "-x", "cava"])

    def test_older_cava_uses_supported_named_color_not_hex(self):
        temp_dir, config_path, handler, patches = self.apply_with_version(
            (0, 8, 2), SimpleNamespace(returncode=1)
        )
        with temp_dir, patches[0], patches[1], patches[2], patches[3], patch(
            "termcolor_manager.apps.cava.system.can_change_terminal_colors",
            return_value=True,
        ) as can_change:
            self.assertTrue(handler.apply_color("50c878"))

            import configparser

            parser = configparser.ConfigParser(interpolation=None)
            parser.read(config_path)
            self.assertEqual(parser["color"]["foreground"], "green")
            self.assertEqual(parser["output"]["method"], "ncurses")
            can_change.assert_not_called()

    def test_old_cava_warns_when_custom_hex_is_approximated(self):
        temp_dir, config_path, handler, patches = self.apply_with_version(
            (0, 8, 2), SimpleNamespace(returncode=1)
        )
        with temp_dir, patches[0], patches[1], patches[2], patches[3], patch(
            "termcolor_manager.apps.cava.logger.warn"
        ) as warn:
            self.assertTrue(handler.apply_color("#a89b76"))

            import configparser

            parser = configparser.ConfigParser(interpolation=None)
            parser.read(config_path)
            self.assertEqual(parser["color"]["foreground"], "yellow")
            warn.assert_called_once()
            self.assertIn("closest named color 'yellow'", warn.call_args.args[0])
            self.assertIn("official source installation", warn.call_args.args[0])
            self.assertIn("Cava 1.0.0 is the latest upstream release", warn.call_args.args[0])

    def test_cava_auto_update_skips_apt_candidate_without_hex_support(self):
        from termcolor_manager.apps.cava import try_auto_update_cava

        with patch("termcolor_manager.apps.cava.system.which", return_value="/usr/bin/apt-get"), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(
                    returncode=0,
                    stdout="cava:\n  Installed: 0.4.0\n  Candidate: 0.7.4-1build2\n",
                    stderr="",
                ),
            ],
        ) as run:
            self.assertEqual(try_auto_update_cava((0, 4, 0)), (0, 4, 0))

        self.assertEqual(run.call_count, 2)
        run.assert_any_call(["sudo", "apt-get", "update"], timeout=120)
        run.assert_any_call(["apt-cache", "policy", "cava"], timeout=10)

    def test_cava_auto_update_reads_portuguese_apt_candidate(self):
        from termcolor_manager.apps.cava import try_auto_update_cava

        with patch("termcolor_manager.apps.cava.system.which", return_value="/usr/bin/apt-get"), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(
                    returncode=0,
                    stdout="cava:\n  Instalado: 0.7.4-1build2\n  Candidato: 0.7.4-1build2\n",
                    stderr="",
                ),
            ],
        ) as run, patch("termcolor_manager.apps.cava.logger.info") as info:
            self.assertEqual(try_auto_update_cava((0, 7, 4)), (0, 7, 4))

        self.assertEqual(run.call_count, 2)
        run.assert_any_call(["apt-cache", "policy", "cava"], timeout=10)
        self.assertTrue(
            any("APT candidate 0.7.4-1build2" in call.args[0] for call in info.call_args_list)
        )

    def test_cava_auto_update_offers_upstream_when_apt_candidate_is_too_old(self):
        from termcolor_manager.apps.cava import try_auto_update_cava

        with patch("termcolor_manager.apps.cava.system.which", return_value="/usr/bin/apt-get"), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(
                    returncode=0,
                    stdout="cava:\n  Candidate: 0.7.4-1build2\n",
                    stderr="",
                ),
            ],
        ), patch(
            "termcolor_manager.apps.cava.install_upstream_cava",
            return_value=(1, 0, 0),
        ) as install:
            self.assertEqual(try_auto_update_cava((0, 7, 4)), (1, 0, 0))

        install.assert_called_once_with()

    def test_upstream_cava_install_requires_confirmation(self):
        from termcolor_manager.apps.cava import install_upstream_cava

        with patch(
            "termcolor_manager.apps.cava.sys.stdin",
            SimpleNamespace(isatty=lambda: True),
        ), patch("builtins.input", return_value="n"), patch(
            "termcolor_manager.apps.cava.system.run_command"
        ) as run:
            self.assertIsNone(install_upstream_cava())

        run.assert_not_called()

    def test_upstream_cava_install_checks_commit_and_installed_version(self):
        from termcolor_manager.apps.cava import (
            UPSTREAM_CAVA_COMMIT,
            install_upstream_cava,
        )

        command_results = [
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout=UPSTREAM_CAVA_COMMIT + "\n", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="cava 1.0.0\n", stderr=""),
        ]
        with patch(
            "termcolor_manager.apps.cava._confirm_upstream_install", return_value=True
        ), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=command_results,
        ) as run, patch(
            "termcolor_manager.apps.cava.system.which",
            return_value="/usr/local/bin/cava",
        ):
            self.assertEqual(install_upstream_cava(), (1, 0, 0))

        self.assertEqual(run.call_count, 8)
        self.assertEqual(
            run.call_args_list[-1].args[0], ["/usr/local/bin/cava", "--version"]
        )

    def test_upstream_cava_install_refuses_unexpected_commit(self):
        from termcolor_manager.apps.cava import install_upstream_cava

        with patch(
            "termcolor_manager.apps.cava._confirm_upstream_install", return_value=True
        ), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout="unexpected\n", stderr=""),
            ],
        ) as run:
            self.assertIsNone(install_upstream_cava())

        self.assertEqual(run.call_count, 3)

    def test_cava_auto_update_installs_only_hex_capable_apt_candidate(self):
        from termcolor_manager.apps.cava import try_auto_update_cava

        with patch("termcolor_manager.apps.cava.system.which", return_value="/usr/bin/apt-get"), patch(
            "termcolor_manager.apps.cava.system.run_command",
            side_effect=[
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(
                    returncode=0,
                    stdout="cava:\n  Installed: 0.4.0\n  Candidate: 0.8.3-1\n",
                    stderr="",
                ),
                SimpleNamespace(returncode=0, stdout="", stderr=""),
            ],
        ) as run, patch(
            "termcolor_manager.apps.cava.get_cava_version", return_value=(1, 0, 0)
        ):
            self.assertEqual(try_auto_update_cava((0, 4, 0)), (1, 0, 0))

        run.assert_any_call(
            ["sudo", "apt-get", "install", "--only-upgrade", "-y", "cava"],
            timeout=180,
        )


class RestoreTests(unittest.TestCase):
    def test_restore_uses_original_backup_after_multiple_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "backups"
            config_path = Path(directory) / "config"
            config_path.write_text("original\n", encoding="utf-8")
            with patch.object(backup.paths, "BACKUP_DIR", str(backup_dir)):
                backup.backup_file(str(config_path), "test-app")
                config_path.write_text("first color\n", encoding="utf-8")
                backup.backup_file(str(config_path), "test-app")
                config_path.write_text("second color\n", encoding="utf-8")

                self.assertTrue(backup.restore_file(str(config_path), "test-app"))

            self.assertEqual(config_path.read_text(encoding="utf-8"), "original\n")

    def test_restore_removes_config_created_by_termcolor(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "backups"
            config_path = Path(directory) / "config"
            with patch.object(backup.paths, "BACKUP_DIR", str(backup_dir)):
                backup.backup_file(str(config_path), "test-app")
                config_path.write_text("generated color config\n", encoding="utf-8")

                self.assertTrue(backup.restore_file(str(config_path), "test-app"))

            self.assertFalse(config_path.exists())

    def test_cava_restore_reloads_the_original_config(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "backups"
            config_path = Path(directory) / "cava-config"
            config_path.write_text("[color]\nforeground = red\n", encoding="utf-8")
            handler = CavaHandler()
            with patch.object(backup.paths, "BACKUP_DIR", str(backup_dir)), patch.object(
                handler, "existing_config_path", return_value=str(config_path)
            ), patch("termcolor_manager.apps.base.system.run_command", return_value=SimpleNamespace(
                returncode=0
            )) as run_command:
                backup.backup_file(str(config_path), handler.name)
                config_path.write_text("[color]\nforeground = green\n", encoding="utf-8")

                self.assertTrue(handler.restore_default())

            self.assertIn("foreground = red", config_path.read_text(encoding="utf-8"))
            run_command.assert_called_once_with(handler.reload_command)

    def test_cava_restore_removes_config_created_by_termcolor(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "backups"
            config_path = Path(directory) / ".config/cava/config"
            handler = CavaHandler()
            with patch.object(backup.paths, "BACKUP_DIR", str(backup_dir)), patch.object(
                handler,
                "existing_config_path",
                side_effect=lambda: str(config_path) if config_path.exists() else None,
            ), patch(
                "termcolor_manager.apps.cava.os.path.expanduser",
                return_value=str(config_path),
            ), patch(
                "termcolor_manager.apps.cava.get_cava_version",
                return_value=(0, 10, 4),
            ), patch("termcolor_manager.apps.base.system.run_command", return_value=SimpleNamespace(
                returncode=1
            )):
                self.assertTrue(handler.apply_color("50c878"))
                self.assertTrue(config_path.exists())
                self.assertTrue(handler.restore_default())

            self.assertFalse(config_path.exists())

    def test_btop_restore_removes_its_theme_and_reloads(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "backups"
            config_path = Path(directory) / "btop.conf"
            config_path.write_text('color_theme = "Default"\n', encoding="utf-8")
            theme_path = Path(directory) / ".config/btop/themes/termcolor-manager.theme"
            theme_path.parent.mkdir(parents=True)
            handler = BtopHandler()
            with patch.object(backup.paths, "BACKUP_DIR", str(backup_dir)), patch.object(
                handler, "existing_config_path", return_value=str(config_path)
            ), patch(
                "termcolor_manager.apps.btop.os.path.expanduser",
                return_value=str(theme_path),
            ), patch("termcolor_manager.apps.base.system.run_command", return_value=SimpleNamespace(
                returncode=0
            )) as run_command:
                backup.backup_file(str(config_path), handler.name)
                backup.backup_file(str(theme_path), handler.name)
                theme_path.write_text("generated theme\n", encoding="utf-8")
                config_path.write_text('color_theme = "termcolor-manager"\n', encoding="utf-8")

                self.assertTrue(handler.restore_default())

            self.assertEqual(config_path.read_text(encoding="utf-8"), 'color_theme = "Default"\n')
            self.assertFalse(theme_path.exists())
            run_command.assert_called_once_with(handler.reload_command)


class IntegrationBugTests(unittest.TestCase):
    def test_reloadable_apps_use_their_safe_reload_commands(self):
        handlers = (CavaHandler(), BtopHandler(), TmuxHandler(), KittyHandler())
        for handler in handlers:
            with self.subTest(app=handler.name), patch(
                "termcolor_manager.apps.base.system.run_command",
                return_value=SimpleNamespace(returncode=0),
            ) as run_command:
                self.assertTrue(handler.try_reload())
                run_command.assert_called_once_with(handler.reload_command)

    def test_cpufetch_alias_provides_all_fifteen_rgb_components(self):
        with patch.object(CpufetchHandler, "inject_wrapper") as inject:
            CpufetchHandler().apply_color("50c878")
        alias = inject.call_args.args[0]
        self.assertIn("80,200,120:80,200,120:80,200,120:80,200,120:80,200,120", alias)

    def test_pipes_wrapper_reads_the_latest_color_without_reloading_shell(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            rc_file = home / ".zshrc"
            bin_dir = home / "bin"
            bin_dir.mkdir()
            fake_pipes = bin_dir / "pipes.sh"
            fake_pipes.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\"\n", encoding="utf-8")
            fake_pipes.chmod(0o755)
            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.apps.wrappers.RC_FILES", (str(rc_file),)
            ):
                handler = PipesHandler()
                self.assertTrue(handler.apply_color("ff0000"))
                color_file = home / ".config" / "termcolor-manager" / "pipes.sh.color"
                script = (
                    f'source "{rc_file}"\n'
                    "pipes.sh\n"
                    f'printf "2\\n" > "{color_file}"\n'
                    "pipes.sh\n"
                )
                result = subprocess.run(
                    ["bash", "-c", script],
                    check=True,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "HOME": directory, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
                )

            self.assertEqual(result.stdout.splitlines(), ["-c 1 -K", "-c 2 -K"])

    def test_shell_wrappers_use_separate_blocks(self):
        with tempfile.TemporaryDirectory() as directory:
            bashrc = Path(directory) / ".bashrc"
            zshrc = Path(directory) / ".zshrc"
            with patch("termcolor_manager.apps.wrappers.RC_FILES", (str(bashrc), str(zshrc))):
                FigletHandler().apply_color("ff0000")
                CpufetchHandler().apply_color("50c878")

            for rc_file in (bashrc, zshrc):
                content = rc_file.read_text(encoding="utf-8")
                self.assertIn("termcolor-manager wrapper figlet start", content)
                self.assertIn("termcolor-manager wrapper cpufetch start", content)

    def test_cleanup_removes_old_pipes_wrapper_block(self):
        with tempfile.TemporaryDirectory() as directory:
            rc_file = Path(directory) / ".bashrc"
            rc_file.write_text(
                "# >>> termcolor-manager wrapper pipes.sh start >>>\n"
                "pipes.sh() { command pipes.sh \"$@\" -c 1; }\n"
                "# <<< termcolor-manager wrapper pipes.sh end <<<\n",
                encoding="utf-8",
            )
            from termcolor_manager.apps.wrappers import remove_wrapper_blocks

            self.assertEqual(remove_wrapper_blocks(str(rc_file)), 1)
            self.assertEqual(rc_file.read_text(encoding="utf-8").strip(), "")

    def test_fastfetch_creates_info_modules_and_applies_color(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / ".config" / "fastfetch" / "config.jsonc"
            handler = FastfetchHandler()
            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.apps.fastfetch.backup.backup_file"
            ):
                self.assertTrue(handler.apply_color("50c878"))

            data = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(data["modules"], DEFAULT_MODULES)
            self.assertEqual(data["display"]["color"]["keys"], "#50c878")
            self.assertEqual(data["logo"]["color"], {str(index): "#50c878" for index in range(1, 10)})

    def test_fastfetch_preserves_existing_modules_and_other_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.json"
            original = {"modules": ["title", "os"], "logo": {"type": "small"}}
            config_path.write_text(json.dumps(original), encoding="utf-8")
            handler = FastfetchHandler()
            handler.config_paths = [str(config_path)]
            with patch("termcolor_manager.apps.fastfetch.backup.backup_file"):
                handler.apply_color("50c878")

            data = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(data["modules"], ["title", "os"])
            self.assertEqual(data["logo"]["type"], "small")
            self.assertEqual(
                data["logo"]["color"],
                {str(index): "#50c878" for index in range(1, 10)},
            )

    def test_fastfetch_reads_jsonc_comments_and_trailing_commas(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.jsonc"
            config_path.write_text(
                '{\n'
                '  // full-line comment\n'
                '  "$schema": "https://example.test/schema//v1",\n'
                '  "modules": ["os",], /* inline comment */\n'
                '  "logo": {"source": "auto",},\n'
                '}\n',
                encoding="utf-8",
            )
            handler = FastfetchHandler()
            handler.config_paths = [str(config_path)]
            with patch("termcolor_manager.apps.fastfetch.backup.backup_file"):
                handler.apply_color("50c878")

            data = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(data["$schema"], "https://example.test/schema//v1")
            self.assertEqual(data["modules"], ["os"])
            self.assertEqual(data["logo"]["source"], "auto")
            self.assertEqual(data["logo"]["color"]["1"], "#50c878")

    def test_fastfetch_reports_invalid_config_without_overwriting_it(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.json"
            config_path.write_text("{invalid", encoding="utf-8")
            handler = FastfetchHandler()
            handler.config_paths = [str(config_path)]
            with patch("termcolor_manager.apps.fastfetch.backup.backup_file"):
                with self.assertRaisesRegex(ValueError, "not valid JSON/JSONC"):
                    handler.apply_color("50c878")

            self.assertEqual(config_path.read_text(encoding="utf-8"), "{invalid")

    def test_konsole_restore_returns_original_profile_and_scheme(self):
        with tempfile.TemporaryDirectory() as directory:
            konsole_dir = Path(directory) / ".local" / "share" / "konsole"
            konsole_dir.mkdir(parents=True)
            profile_path = konsole_dir / "Shell.profile"
            original_profile = "[General]\nName=Shell\n[Appearance]\nColorScheme=Breeze\n"
            profile_path.write_text(original_profile, encoding="utf-8")
            scheme_path = konsole_dir / f"{SCHEME_NAME}.colorscheme"
            original_scheme = "[General]\nDescription=Existing custom scheme\n"
            scheme_path.write_text(original_scheme, encoding="utf-8")
            backup_dir = Path(directory) / ".config" / "termcolor-manager" / "backups"

            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.backup.paths.BACKUP_DIR", str(backup_dir)
            ):
                handler = KonsoleHandler()
                handler.apply_color("ffff00")
                handler.apply_color("ff0000")
                self.assertIn("ColorScheme=TermColorManager", profile_path.read_text(encoding="utf-8"))
                self.assertIn("255,0,0", scheme_path.read_text(encoding="utf-8"))

                self.assertTrue(handler.restore_default())

            self.assertEqual(profile_path.read_text(encoding="utf-8"), original_profile)
            self.assertEqual(scheme_path.read_text(encoding="utf-8"), original_scheme)

    def test_konsole_restore_without_profile_backup_removes_generated_scheme(self):
        with tempfile.TemporaryDirectory() as directory:
            konsole_dir = Path(directory) / ".local" / "share" / "konsole"
            konsole_dir.mkdir(parents=True)
            profile_path = konsole_dir / "Shell.profile"
            profile_path.write_text(
                "[General]\nName=Shell\n[Appearance]\nColorScheme=TermColorManager\n",
                encoding="utf-8",
            )
            scheme_path = konsole_dir / f"{SCHEME_NAME}.colorscheme"
            scheme_path.write_text("[General]\nDescription=TermColor Manager\n", encoding="utf-8")

            with patch.dict("os.environ", {"HOME": directory}), patch(
                "termcolor_manager.backup.restore_file", return_value=False
            ):
                self.assertTrue(KonsoleHandler().restore_default())

            profile = profile_path.read_text(encoding="utf-8")
            self.assertNotIn("ColorScheme=TermColorManager", profile)
            self.assertFalse(scheme_path.exists())

    def test_bat_handler_rejects_bacula_binary(self):
        handler = BatHandler()
        with patch("termcolor_manager.apps.bat.system.is_installed", side_effect=lambda name: name == "bat"), patch(
            "termcolor_manager.apps.bat.system.run_command",
            return_value=SimpleNamespace(returncode=0, stdout="BAT Bacula Administration Tool", stderr=""),
        ):
            self.assertIsNone(handler.bat_binary())

    def test_bat_handler_accepts_sharkdp_version_output(self):
        handler = BatHandler()
        with patch("termcolor_manager.apps.bat.system.is_installed", side_effect=lambda name: name == "batcat"), patch(
            "termcolor_manager.apps.bat.system.run_command",
            return_value=SimpleNamespace(returncode=0, stdout="bat 0.24.0", stderr=""),
        ):
            self.assertEqual(handler.bat_binary(), "batcat")

class ProfileTests(unittest.TestCase):
    def test_share_code_round_trip_and_checksum_validation(self):
        profile = {"name": "Ocean Blue", "color": "00AAFF", "apps": ["btop", "cava"]}
        code = profiles.encode_profile_code(profile)

        self.assertTrue(code.startswith("TCM1."))
        self.assertEqual(
            profiles.decode_profile_code(code),
            {"name": "Ocean Blue", "color": "00aaff", "apps": ["btop", "cava"]},
        )
        damaged_code = code[:-1] + ("0" if code[-1] != "0" else "1")
        with self.assertRaisesRegex(ValueError, "damaged or incomplete"):
            profiles.decode_profile_code(damaged_code)

    def test_share_code_rejects_invalid_and_oversized_input(self):
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            profiles.decode_profile_code("not-a-profile-code")
        with self.assertRaisesRegex(ValueError, "oversized"):
            profiles.decode_profile_code("x" * (profiles.MAX_PROFILE_CODE_LENGTH + 1))

    def test_import_export_round_trip(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            profiles.paths, "PROFILES_DIR", os.path.join(directory, "profiles")
        ), patch.object(
            profiles.paths, "CONFIG_DIR", os.path.join(directory, "config")
        ), patch.object(
            profiles.paths, "BACKUP_DIR", os.path.join(directory, "config", "backups")
        ):
            profiles.save_profile("Ocean Blue", "00aaff", ["btop", "cava"])
            exported = os.path.join(directory, "ocean.json")
            profiles.export_profile("Ocean Blue", exported)
            profiles.delete_profile("Ocean Blue")
            imported_path = profiles.import_profile(exported)

            self.assertEqual(os.path.basename(imported_path), "Ocean Blue.json")
            self.assertEqual(
                profiles.load_profile("Ocean Blue"),
                {"name": "Ocean Blue", "color": "00aaff", "apps": ["btop", "cava"]},
            )

    def test_import_rejects_overwrite_without_explicit_permission(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            profiles.paths, "PROFILES_DIR", os.path.join(directory, "profiles")
        ), patch.object(
            profiles.paths, "CONFIG_DIR", os.path.join(directory, "config")
        ), patch.object(
            profiles.paths, "BACKUP_DIR", os.path.join(directory, "config", "backups")
        ):
            profiles.save_profile("Blue", "0000ff", ["btop"])
            source = os.path.join(directory, "incoming.json")
            Path(source).write_text(
                json.dumps({"name": "Blue", "color": "ff0000", "apps": ["cava"]}),
                encoding="utf-8",
            )

            with self.assertRaises(FileExistsError):
                profiles.import_profile(source)

            profiles.import_profile(source, overwrite=True)
            self.assertEqual(profiles.load_profile("Blue")["color"], "ff0000")

    def test_profile_names_cannot_escape_profile_directory(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            profiles.paths, "PROFILES_DIR", os.path.join(directory, "profiles")
        ):
            with self.assertRaises(ValueError):
                profiles.save_profile("../outside", "0000ff", ["btop"])

    def test_import_rejects_invalid_profile_contents(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            profiles.paths, "PROFILES_DIR", os.path.join(directory, "profiles")
        ), patch.object(
            profiles.paths, "CONFIG_DIR", os.path.join(directory, "config")
        ), patch.object(
            profiles.paths, "BACKUP_DIR", os.path.join(directory, "config", "backups")
        ):
            source = os.path.join(directory, "invalid.json")
            Path(source).write_text(
                json.dumps({"name": "Bad", "color": "not-a-color", "apps": ["btop"]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "valid HEX"):
                profiles.import_profile(source)

    def test_preset_cli_accepts_commands_and_legacy_alias(self):
        parser = build_parser()
        import_args = parser.parse_args(
            ["presets", "import", "~/Ocean-Blue.json", "--overwrite"]
        )
        export_args = parser.parse_args(
            ["presets", "export", "Ocean Blue", "~/Ocean-Blue.json"]
        )
        legacy_args = parser.parse_args(["profiles", "list"])

        self.assertEqual(import_args.name, "~/Ocean-Blue.json")
        self.assertTrue(import_args.overwrite)
        self.assertEqual(export_args.name, "Ocean Blue")
        self.assertEqual(export_args.path, "~/Ocean-Blue.json")
        self.assertEqual(legacy_args.command, "profiles")

    def test_preset_cli_import_invokes_preset_importer(self):
        with patch(
            "termcolor_manager.cli.profiles.import_profile",
            return_value="/home/user/.config/termcolor-manager/profiles/Ocean.json",
        ) as import_profile, patch("termcolor_manager.cli.logger.success"):
            self.assertEqual(main(["presets", "import", "~/Ocean.json"]), 0)

        import_profile.assert_called_once_with("~/Ocean.json", overwrite=False)

    def test_menu_imports_share_code_only_after_confirmation_and_keeps_preview_visible(self):
        preset = {"name": "Ocean", "color": "00aaff", "apps": ["btop"]}
        selected = [BtopHandler()]
        output = StringIO()
        with patch("termcolor_manager.menu.prompt", return_value="share-code"), patch(
            "termcolor_manager.menu.profiles.decode_profile_code", return_value=preset
        ), patch(
            "termcolor_manager.menu.profiles.load_profile", return_value=None
        ), patch(
            "termcolor_manager.menu.registry.detect_installed", return_value=selected
        ), patch(
            "termcolor_manager.menu.manual_selection", return_value=selected
        ), patch(
            "termcolor_manager.menu.select_option",
            side_effect=lambda title, options, render_content=None: (
                render_content() if render_content else None
            ) or 0,
        ) as select_option, patch(
            "termcolor_manager.menu.profiles.save_profile", return_value="/profiles/Ocean.json"
        ) as save_profile, patch(
            "termcolor_manager.menu.logger.success"
        ), patch("termcolor_manager.menu.config.load", return_value={}), patch(
            "termcolor_manager.menu.apply_to_handlers", return_value=True
        ) as apply, redirect_stdout(output):
            from termcolor_manager.menu import import_preset_code

            import_preset_code()

        self.assertIn("Preset: Ocean", output.getvalue())
        self.assertIn("HEX: #00aaff", output.getvalue())
        self.assertIn("RGB: 0, 170, 255", output.getvalue())
        self.assertIn("████", output.getvalue())
        select_option.assert_called_once()
        self.assertEqual(select_option.call_args.args[:2], ("Import this preset?", ("Import preset", "Back")))
        save_profile.assert_called_once_with(
            "Ocean", "00aaff", ["btop"], overwrite=False
        )
        apply.assert_called_once_with(selected, "00aaff", {})

    def test_menu_does_not_import_share_code_when_back_is_selected(self):
        preset = {"name": "Ocean", "color": "00aaff", "apps": ["btop"]}
        with patch("termcolor_manager.menu.prompt", return_value="share-code"), patch(
            "termcolor_manager.menu.profiles.decode_profile_code", return_value=preset
        ), patch("termcolor_manager.menu.select_option", return_value=1) as select_option, patch(
            "termcolor_manager.menu.profiles.save_profile"
        ) as save_profile, redirect_stdout(StringIO()):
            from termcolor_manager.menu import import_preset_code

            import_preset_code()

        select_option.assert_called_once()
        self.assertEqual(select_option.call_args.args[:2], ("Import this preset?", ("Import preset", "Back")))
        self.assertIsNotNone(select_option.call_args.kwargs["render_content"])
        save_profile.assert_not_called()

    def test_menu_exports_preset_code_with_hex_rgb_and_back_option(self):
        preset = {"name": "Ocean", "color": "00aaff", "apps": ["btop"]}
        code = profiles.encode_profile_code(preset)
        output = StringIO()
        with patch("termcolor_manager.menu.profiles.list_profiles", return_value=["Ocean"]), patch(
            "termcolor_manager.menu.profiles.load_profile", return_value=preset
        ), patch("termcolor_manager.menu.select_option", return_value=0) as select_option, patch(
            "termcolor_manager.menu.prompt"
        ), redirect_stdout(output):
            from termcolor_manager.menu import export_preset_code

            export_preset_code()

        select_option.assert_called_once_with(
            "Choose a preset to export as a share code", ("Ocean", "Back")
        )
        self.assertIn("HEX: #00aaff", output.getvalue())
        self.assertIn("RGB: 0, 170, 255", output.getvalue())
        self.assertIn(code, output.getvalue())

    def test_preset_export_waits_before_returning_to_menu(self):
        preset = {"name": "Ocean", "color": "00aaff", "apps": ["btop"]}
        with patch("termcolor_manager.menu.profiles.list_profiles", return_value=["Ocean"]), patch(
            "termcolor_manager.menu.profiles.load_profile", return_value=preset
        ), patch("termcolor_manager.menu.select_option", return_value=0), patch(
            "termcolor_manager.menu.copy_to_clipboard", return_value=True
        ), patch("termcolor_manager.menu.prompt") as prompt:
            from termcolor_manager.menu import export_preset_code

            export_preset_code()

        prompt.assert_called_once_with("\nPress Enter to return to presets...")

    def test_exported_preset_code_is_copied_and_success_feedback_is_shown(self):
        preset = {"name": "Ocean", "color": "00aaff", "apps": ["btop"]}
        code = profiles.encode_profile_code(preset)
        output = StringIO()
        with patch("termcolor_manager.menu.profiles.list_profiles", return_value=["Ocean"]), patch(
            "termcolor_manager.menu.profiles.load_profile", return_value=preset
        ), patch("termcolor_manager.menu.select_option", return_value=0), patch(
            "termcolor_manager.menu.copy_to_clipboard", return_value=True
        ) as copy, patch("termcolor_manager.menu.prompt"), redirect_stdout(output):
            from termcolor_manager.menu import export_preset_code

            export_preset_code()

        copy.assert_called_once_with(code)
        self.assertIn("Copied to clipboard! :)", output.getvalue())

    def test_copy_to_clipboard_uses_available_linux_clipboard(self):
        with patch("termcolor_manager.menu.os.name", "posix"), patch(
            "termcolor_manager.menu.sys.platform", "linux"
        ), patch("termcolor_manager.menu.shutil.which", side_effect=lambda command: "/bin/" + command if command == "wl-copy" else None), patch(
            "termcolor_manager.menu.subprocess.run"
        ) as run:
            self.assertTrue(copy_to_clipboard("TCM1.code"))

        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], ["wl-copy"])
        self.assertEqual(run.call_args.kwargs["input"], "TCM1.code\n")

    def test_copy_to_clipboard_reports_missing_clipboard_tool(self):
        with patch("termcolor_manager.menu.os.name", "posix"), patch(
            "termcolor_manager.menu.sys.platform", "linux"
        ), patch("termcolor_manager.menu.shutil.which", return_value=None), patch(
            "termcolor_manager.menu.logger.warn"
        ) as warn:
            self.assertFalse(copy_to_clipboard("TCM1.code"))

        warn.assert_called_once()


class UpdateTests(unittest.TestCase):
    def test_versions_are_compared_numerically(self):
        self.assertTrue(updates.is_newer("v1.10.0", "1.9.9"))
        self.assertFalse(updates.is_newer("v1.1.0", "1.1.0"))
        self.assertIsNone(updates.parse_version("latest"))

    def test_latest_tag_uses_highest_semantic_version(self):
        response = BytesIO(b'[{"name":"v1.2.0"},{"name":"1.10.0"},{"name":"not-a-version"}]')
        with patch("termcolor_manager.updates.urlopen", return_value=response):
            self.assertEqual(updates.latest_tag(), "1.10.0")

    def test_updater_uses_venv_without_user_install_flag(self):
        with patch("termcolor_manager.updates.sys.prefix", "/home/user/app/venv"), patch(
            "termcolor_manager.updates.sys.base_prefix", "/usr"
        ), patch("termcolor_manager.updates.subprocess.run") as run:
            updates._pip_install("v1.5.1")

        args = run.call_args.args[0]
        self.assertIn("install", args)
        self.assertNotIn("--user", args)

    def test_updater_uses_user_install_for_legacy_non_venv_install(self):
        with patch("termcolor_manager.updates.sys.prefix", "/usr"), patch(
            "termcolor_manager.updates.sys.base_prefix", "/usr"
        ), patch("termcolor_manager.updates.subprocess.run") as run:
            updates._pip_install("v1.5.1")

        self.assertIn("--user", run.call_args.args[0])

    @patch("termcolor_manager.updates.latest_tag", return_value="v1.5.1")
    def test_auto_update_skips_when_no_new_tag(self, latest_tag):
        self.assertFalse(updates.check_for_updates())

    @patch("termcolor_manager.updates.update_to_tag", return_value=True)
    @patch("termcolor_manager.updates.latest_tag", return_value="v1.5.12")
    def test_auto_update_reports_when_it_installs_new_version(self, latest_tag, update_to_tag):
        self.assertTrue(updates.check_for_updates())
        update_to_tag.assert_called_once_with("v1.5.12")


class RestartTests(unittest.TestCase):
    @patch("termcolor_manager.cli.os.execv")
    @patch("termcolor_manager.cli.updates.check_for_updates", return_value=True)
    def test_main_reexecutes_updated_package_with_original_arguments(
        self, check_for_updates, execv
    ):
        with patch("termcolor_manager.cli.sys.argv", ["termcolor", "--no-banner"]):
            self.assertEqual(main(), 0)
        executable = __import__("sys").executable
        execv.assert_called_once_with(
            executable,
            [executable, "-m", "termcolor_manager", "--no-banner"],
        )

    @patch("termcolor_manager.cli.os.execv", side_effect=OSError("restart failed"))
    @patch("termcolor_manager.cli.updates.check_for_updates", return_value=True)
    @patch("termcolor_manager.cli.logger.error")
    def test_main_reports_restart_failure(
        self, log_error, check_for_updates, execv
    ):
        self.assertEqual(main([]), 1)
        log_error.assert_called_once()


if __name__ == "__main__":
    unittest.main()
