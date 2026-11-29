import re
import subprocess
import unittest
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from unittest.mock import patch

from termcolor_manager import banner, colors, updates
from termcolor_manager.apps.cava import CavaHandler
from termcolor_manager.apps.termcolor import TermColorHandler
from termcolor_manager.apps.wrappers import LolcatHandler, _rainbow_wrapper
from termcolor_manager.cli import main
from termcolor_manager.menu import apply_to_handlers, handle_color_flow, read_color_input


class ColorTests(unittest.TestCase):
    def test_preset_count_and_unique_colors(self):
        self.assertEqual(len(colors.PRESETS), 40)
        self.assertEqual(len({colors.preset_hex(index) for index in range(40)}), 40)

    def test_hex_and_rgb_inputs_normalize(self):
        self.assertEqual(colors.normalize_color("#FF0080", "hex"), "ff0080")
        self.assertEqual(colors.normalize_color("255, 0, 128", "rgb"), "ff0080")
        self.assertEqual(colors.normalize_color("rgb(0, 0, 255)", "rgb"), "0000ff")

    def test_invalid_rgb_inputs_are_rejected(self):
        for value in ("256, 0, 0", "rgb(0, 0, 1", "1, 2", "red"):
            with self.subTest(value=value):
                self.assertIsNone(colors.normalize_color(value, "rgb"))

    def test_banner_rainbow_uses_multiple_colors(self):
        rendered = banner.render_banner(rainbow=True)
        used_colors = {banner.ansi_color(color) for color in banner.RAINBOW_COLORS}
        self.assertTrue(used_colors.issubset(set(re.findall(r"\033\[38;2;\d+;\d+;\d+m", rendered))))
        self.assertIn(banner.RESET, rendered)

    def test_banner_rainbow_animates_through_multiple_frames(self):
        output = StringIO()
        with patch("termcolor_manager.banner.time.sleep"), redirect_stdout(output):
            banner.animate_banner(frame_count=3)
        frames = output.getvalue().split("\033[H\033[2J")[1:]
        self.assertEqual(len(frames), 3)
        self.assertEqual(len(set(frames)), 3)


class RainbowMenuTests(unittest.TestCase):
    def test_rainbow_option_is_hidden_without_supported_selection(self):
        output = StringIO()
        with patch("termcolor_manager.menu.prompt", return_value="4"), redirect_stdout(output):
            selection = read_color_input(rainbow_supported=False)
        self.assertIsNone(selection)
        self.assertNotIn("Rainbow", output.getvalue())

    def test_rainbow_option_is_shown_for_supported_selection(self):
        output = StringIO()
        with patch("termcolor_manager.menu.prompt", return_value="4"), redirect_stdout(output):
            selection = read_color_input(rainbow_supported=True)
        self.assertEqual(selection, "rainbow")
        self.assertIn("Animated rainbow", output.getvalue())

    def test_supported_shell_wrapper_animates_only_in_interactive_terminal(self):
        wrapper = _rainbow_wrapper("figlet")
        self.assertIn('if [ ! -t 1 ]', wrapper)
        self.assertIn('for frame in 0 1 2 3 4 5', wrapper)
        self.assertIn('awk -v shift="$frame"', wrapper)
        result = subprocess.run(
            ["bash", "-n"],
            input=wrapper,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_lolcat_uses_its_native_animation_mode(self):
        with patch("termcolor_manager.apps.wrappers._inject_all") as inject:
            LolcatHandler().apply_rainbow()
        self.assertIn("--animate", inject.call_args.args[0])

    def test_termcolor_is_a_selectable_rainbow_app(self):
        handler = TermColorHandler()
        self.assertTrue(handler.is_installed())
        self.assertTrue(handler.supports_rainbow)

    def test_manual_cava_selection_hides_rainbow(self):
        with patch("termcolor_manager.menu.read_color_input", return_value=None) as read_input, patch(
            "termcolor_manager.menu.clear_screen"
        ), patch("termcolor_manager.menu.logger.error"):
            handle_color_flow([CavaHandler()], {})
        read_input.assert_called_once_with(False)

    def test_manual_termcolor_selection_shows_rainbow(self):
        with patch("termcolor_manager.menu.read_color_input", return_value=None) as read_input, patch(
            "termcolor_manager.menu.clear_screen"
        ), patch("termcolor_manager.menu.logger.error"):
            handle_color_flow([TermColorHandler()], {})
        read_input.assert_called_once_with(True)

    def test_rainbow_applies_to_termcolor_banner(self):
        handler = TermColorHandler()
        cfg = {"confirm_before_apply": False, "banner_rainbow": False}
        output = StringIO()
        with patch.object(handler, "apply_rainbow"), patch(
            "termcolor_manager.menu.config.save"
        ), patch("termcolor_manager.menu.history.add_entry"), patch(
            "termcolor_manager.menu.progress.render"
        ), redirect_stdout(output):
            apply_to_handlers([handler], "rainbow", cfg)
        self.assertTrue(cfg["banner_rainbow"])

    def test_coloring_other_app_does_not_change_termcolor_banner(self):
        handler = CavaHandler()
        cfg = {"confirm_before_apply": False, "banner_rainbow": True, "last_color": "123456"}
        output = StringIO()
        with patch.object(handler, "is_installed", return_value=True), patch.object(
            handler, "apply_color"
        ), patch(
            "termcolor_manager.menu.config.save"
        ) as save_config, patch(
            "termcolor_manager.menu.history.add_entry"
        ), patch("termcolor_manager.menu.progress.render"), redirect_stdout(output):
            apply_to_handlers([handler], "abcdef", cfg)
        self.assertTrue(cfg["banner_rainbow"])
        self.assertEqual(cfg["last_color"], "123456")
        save_config.assert_not_called()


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
    @patch("termcolor_manager.updates.latest_tag", return_value="v1.1.5")
    def test_auto_update_reports_when_it_installs_new_version(self, latest_tag, update_to_tag):
        self.assertTrue(updates.check_for_updates())
        update_to_tag.assert_called_once_with("v1.1.5")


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
