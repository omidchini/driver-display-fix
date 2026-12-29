import pathlib
import sys
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "designs")]

from tests import test_look
from tests.test_look import parts

import test_instruments


class Vintage(test_instruments.Instruments, unittest.TestCase):
    layer_at = (632, 84)
    ours = ROOT / "build/vintage/ui"
    added = test_instruments.added({"BatteryNeedle", "SpeedNeedle", "PowerNeedle"}, {"DistanceTape"}, full=test_instruments.CLOCK | {"TemperatureNeedle"})

    def test_the_needle_never_covers_the_speed(self):
        """It rests at 120 degrees to the left and ends 120 degrees to the right, so below the hub there is room."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            dial, digits = found["SpeedNeedle"]["position"], found["Speed"]["position"]
            self.assertGreater(digits["top"], dial["top"] + dial["height"] / 2, name)

    def test_the_speed_limit_and_its_wheels_have_one_colour(self):
        own = self.ours / "vintage"
        for sign, wheel in (("limit_large.png", "drum"), ("limit_small.png", "sign")):
            face, strip = (Image.open(own / picture).convert("RGB") for picture in (sign, f"Night/enamel_{wheel}_01234567890.png"))
            self.assertEqual(face.getpixel((face.width // 2, round(face.height * .72))), strip.getpixel((2, 1)), sign)

    def test_both_large_dials_look_alike(self):
        for name in ("daymode", "nightmode"):
            found = parts(test_look.screen(self.ours, name))
            for left, right in (("Odometer", "TripCounter"), ("Speed", "PowerCounter")):
                boxes = [found[counter]["position"] for counter in (left, right)]
                self.assertEqual(*((box["top"], box["height"]) for box in boxes), name)


class VintageSidebar(test_look.Sidebar, unittest.TestCase):
    ours = ROOT / "build/vintage/ui"


if __name__ == "__main__":
    unittest.main()
