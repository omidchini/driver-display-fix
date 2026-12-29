import itertools
import pathlib
import sys
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "designs")]

from tests import test_look
from tests.test_look import parts

import test_instruments
import vintage


class Vintage(test_instruments.Instruments, unittest.TestCase):
    layer_at = (632, 84)
    ours = ROOT / "build/vintage/ui"
    added = test_instruments.added({"BatteryNeedle", "SpeedNeedle", "PowerNeedle", "Dials"} | test_instruments.STOPS, {"DistanceTape"}, full=test_instruments.CLOCK | {"TemperatureNeedle"}, beside_the_phone={"LimitStopNight"})

    def test_the_needle_never_covers_the_speed(self):
        """It rests at 120 degrees to the left and ends 120 degrees to the right, so below the hub there is room."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            dial, digits = found["SpeedNeedle"]["position"], found["Speed"]["position"]
            self.assertGreater(digits["top"], dial["top"] + dial["height"] / 2, name)

    def test_the_brake_light_and_the_limit_stand_in_line(self):
        """The brake light halfway between doors and distance, the limit at the height of the gears and below the middle of its dial."""
        for name in ("daymode", "nightmode"):
            everything = test_look.screen(self.ours, name)
            middle = lambda caption: [at + size / 2 for at, size in itertools.batched((test_instruments.place_on_screen(everything, caption)[index] for index in (0, 2, 1, 3)), 2)]
            doors, brake, distance = map(middle, ("DoorCar", "TextView_Breaklight", "Distance"))
            self.assertEqual((doors[0], distance[0]), (brake[0], brake[0]), name)
            self.assertEqual(brake[1], (doors[1] + distance[1]) / 2, name)
            limit, gears, needle = map(middle, ("TextView_LimitSpeed", "TextViewGear", "SpeedNeedle"))
            self.assertEqual((needle[0], gears[1]), tuple(limit), name)

    def test_the_rings_of_the_limit_have_one_middle_with_its_number_and_touch_the_large_dial(self):
        for name, background in (("daymode", "vintage/Day/background.png"), ("phonelink", "theme_classic/DayMode/P3.png")):
            everything = test_look.screen(self.ours, name)
            left, top, width, height = test_instruments.place_on_screen(everything, "TextView_LimitSpeed")
            x, y, wide, high = test_instruments.place_on_screen(everything, "SpeedLimit")
            self.assertLessEqual(max(abs(2 * x + wide - 2 * left - width), abs(2 * y + high - 2 * top - height)), 1, name)
            with Image.open(self.ours / background) as drawn:
                offset = 1600 - drawn.width
                dial = drawn.convert("RGB").crop((left - offset, top, left - offset + width, top + height))
            red = [(at % width, at // width) for at, (r, g, b) in enumerate(dial.get_flattened_data()) if r > 180 and g < 100]
            self.assertTrue(red, name)
            for edge in zip(*red):
                self.assertLessEqual(abs(min(edge) + max(edge) + 1 - width), 1, name)
            (hub_x, hub_y), radius = vintage.PANEL["speed"] if name == "phonelink" else vintage.FULL["speed"]
            self.assertEqual(hub_x, left - offset + width / 2, name)
            self.assertAlmostEqual(hub_y + 1.2 * radius, top + height, delta=1, msg=name)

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
