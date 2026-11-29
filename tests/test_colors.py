import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from termcolor_manager import banner, colors, config, updates
from termcolor_manager.apps.bat import BatHandler
from termcolor_manager.apps.btop import BtopHandler
from termcolor_manager.apps.cava import CavaHandler
from termcolor_manager.apps.hyfetch import HyfetchHandler
from termcolor_manager.apps.kitty import KittyHandler
from termcolor_manager.apps.termcolor import TermColorHandler
from termcolor_manager.apps.tmux import TmuxHandler
from termcolor_manager.apps.wrappers import CpufetchHandler, remove_legacy_rainbow_wrappers
from termcolor_manager.cli import main
from termcolor_manager.menu import (
    apply_to_handlers,
    handle_color_flow,
    read_color_input,
    restore_selection,
    select_preset,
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


class ColorMenuTests(unittest.TestCase):
    def test_menu_has_no_rainbow_option(self):
        output = StringIO()
        with patch("termcolor_manager.menu.prompt", return_value="4"), redirect_stdout(output):
            selection = read_color_input()
        self.assertIsNone(selection)
        self.assertNotIn("rainbow", output.getvalue().lower())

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
        ), patch("termcolor_manager.menu.offer_save_profile"):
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
        ), patch("termcolor_manager.menu.offer_save_profile") as save_profile:
            handle_color_flow([TermColorHandler()], {})
        self.assertEqual(applied, ["ff0080", "007fff"])
        save_profile.assert_not_called()

    def test_only_manual_hex_or_rgb_can_be_saved_as_profile(self):
        for source, should_offer_profile in (("hex", True), ("rgb", True), ("preset", False)):
            with self.subTest(source=source):
                with patch(
                    "termcolor_manager.menu.read_color_input",
                    return_value=("ff0080", source),
                ), patch("termcolor_manager.menu.clear_screen"), patch(
                    "termcolor_manager.menu.show_color_preview"
                ), patch(
                    "termcolor_manager.menu.apply_to_handlers", return_value=True
                ), patch("termcolor_manager.menu.offer_save_profile") as save_profile:
                    handle_color_flow([TermColorHandler()], {})
                self.assertEqual(save_profile.called, should_offer_profile)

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


class CavaTests(unittest.TestCase):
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
        with patch("termcolor_manager.apps.wrappers._inject_all") as inject:
            CpufetchHandler().apply_color("50c878")
        alias = inject.call_args.args[0]
        self.assertIn("80,200,120:80,200,120:80,200,120:80,200,120:80,200,120", alias)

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

    def test_hyfetch_1411_is_not_overwritten_with_unsupported_preset(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "hyfetch.json"
            original = '{"preset": "rainbow", "mode": "rgb"}'
            config_path.write_text(original, encoding="utf-8")
            handler = HyfetchHandler()
            with patch.object(handler, "existing_config_path", return_value=str(config_path)), patch(
                "termcolor_manager.apps.hyfetch.hyfetch_version", return_value=(1, 4, 11)
            ), patch("termcolor_manager.apps.hyfetch.backup.backup_file") as backup_file:
                with self.assertRaisesRegex(RuntimeError, "not changed"):
                    handler.apply_color("50c878")
            self.assertEqual(config_path.read_text(encoding="utf-8"), original)
            backup_file.assert_not_called()

    def test_supported_hyfetch_uses_custom_presets_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "hyfetch.json"
            config_path.write_text(
                json.dumps({"preset": "rainbow", "mode": "rgb", "colors": ["#fff"]}),
                encoding="utf-8",
            )
            handler = HyfetchHandler()
            with patch.object(handler, "existing_config_path", return_value=str(config_path)), patch(
                "termcolor_manager.apps.hyfetch.hyfetch_version", return_value=(2, 1, 1)
            ), patch("termcolor_manager.apps.hyfetch.backup.backup_file"):
                self.assertTrue(handler.apply_color("50c878"))

            data = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(data["preset"], "termcolor-manager")
            self.assertEqual(
                data["custom_presets"]["termcolor-manager"],
                ["#50c878"] * 6,
            )
            self.assertNotIn("colors", data)


class UpdateTests(unittest.TestCase):
    def test_versions_are_compared_numerically(self):
        self.assertTrue(updates.is_newer("v1.10.0", "1.9.9"))
        self.assertFalse(updates.is_newer("v1.1.0", "1.1.0"))
        self.assertIsNone(updates.parse_version("latest"))

    def test_latest_tag_uses_highest_semantic_version(self):
        response = BytesIO(b'[{"name":"v1.2.0"},{"name":"1.10.0"},{"name":"not-a-version"}]')
        with patch("termcolor_manager.updates.urlopen", return_value=response):
            self.assertEqual(updates.latest_tag(), "1.10.0")

    @patch("termcolor_manager.updates.latest_tag", return_value="v1.1.0")
    def test_auto_update_skips_when_no_new_tag(self, latest_tag):
        self.assertFalse(updates.check_for_updates())

    @patch("termcolor_manager.updates.update_to_tag", return_value=True)
    @patch("termcolor_manager.updates.latest_tag", return_value="v1.4.1")
    def test_auto_update_reports_when_it_installs_new_version(self, latest_tag, update_to_tag):
        self.assertTrue(updates.check_for_updates())
        update_to_tag.assert_called_once_with("v1.4.1")


class RestartTests(unittest.TestCase):
    @patch("termcolor_manager.cli.os.execv")
    @patch("termcolor_manager.cli.updates.check_for_updates", return_value=True)
    @patch("termcolor_manager.cli.plugin_loader.load_plugins")
    def test_main_reexecutes_updated_package_with_original_arguments(
        self, load_plugins, check_for_updates, execv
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
    @patch("termcolor_manager.cli.plugin_loader.load_plugins")
    @patch("termcolor_manager.cli.logger.error")
    def test_main_reports_restart_failure(
        self, log_error, load_plugins, check_for_updates, execv
    ):
        self.assertEqual(main([]), 1)
        log_error.assert_called_once()


if __name__ == "__main__":
    unittest.main()
