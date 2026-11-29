import unittest

from termcolor_manager import colors


class ColorInputTests(unittest.TestCase):
    def test_hex_and_rgb_inputs(self):
        self.assertEqual(colors.resolve("#FF0080"), "ff0080")
        self.assertEqual(colors.resolve("255, 0, 128"), "ff0080")
        self.assertEqual(colors.resolve("rgb(255, 0, 128)"), "ff0080")

    def test_all_40_presets_are_defined(self):
        self.assertEqual(len(colors.PRESETS), 40)
        self.assertEqual(colors.resolve("coral"), "ff7f50")

    def test_invalid_rgb_is_rejected(self):
        with self.assertRaises(ValueError):
            colors.resolve("256,0,0")

    def test_rainbow_mode(self):
        self.assertEqual(colors.resolve("rainbow"), colors.RAINBOW)
        self.assertEqual(len(colors.RAINBOW_HEX), 7)
