from io import BytesIO
import unittest
from unittest.mock import patch

from termcolor_manager import colors, updates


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


class UpdateTests(unittest.TestCase):
    def test_versions_are_compared_numerically(self):
        self.assertTrue(updates.is_newer("v1.10.0", "1.9.9"))
        self.assertFalse(updates.is_newer("v1.1.0", "1.1.0"))
        self.assertIsNone(updates.parse_version("latest"))

    def test_latest_tag_uses_highest_semantic_version(self):
        response = BytesIO(b'[{"name":"v1.2.0"},{"name":"1.10.0"},{"name":"not-a-version"}]')
        with patch("termcolor_manager.updates.urlopen", return_value=response):
            self.assertEqual(updates.latest_tag(), "1.10.0")

    @patch("termcolor_manager.updates.update_to_tag")
    @patch("termcolor_manager.updates.latest_tag", return_value="v1.1.0")
    def test_auto_update_skips_when_no_new_tag(self, latest_tag, update_to_tag):
        self.assertTrue(updates.check_for_updates())
        update_to_tag.assert_not_called()


if __name__ == "__main__":
    unittest.main()
