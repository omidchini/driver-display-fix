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

# The rim around the window of the distance, as a share of its radius.
RIM = 1.12


class Vintage(test_instruments.Instruments, unittest.TestCase):
    layer_at = (632, 84)
    ours = ROOT / "build/vintage/ui"
    added = test_instruments.added({"BatteryNeedle", "SpeedNeedle", "PowerNeedle", "Dials"} | test_instruments.STOPS, {"DistanceTape"}, full=test_instruments.CLOCK | {"TemperatureNeedle"}, beside_the_phone=test_instruments.at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))

    # The doors are a plate of lamps, the distance is a round window.
    test_the_doors_stand_beside_the_distance = None

    def test_the_needle_never_covers_the_speed(self):
        """It rests at 120 degrees to the left and ends 120 degrees to the right, so below the hub there is room."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            dial, digits = found["SpeedNeedle"]["position"], found["Speed"]["position"]
            self.assertGreater(digits["top"], dial["top"] + dial["height"] / 2, name)

    def test_the_brake_light_and_the_limit_stand_in_line(self):
        """The brake light with the same gap to the doors above as to the rim of the distance below, the limit at the height of the gears and below the middle of its dial."""
        for name in ("daymode", "nightmode"):
            everything = test_look.screen(self.ours, name)
            middle = lambda caption: [at + size / 2 for at, size in itertools.batched((test_instruments.place_on_screen(everything, caption)[index] for index in (0, 2, 1, 3)), 2)]
            doors, brake, distance = map(middle, ("DoorCar", "TextView_Breaklight", "Distance"))
            for part in doors, distance:
                self.assertAlmostEqual(brake[0], part[0], delta=.5, msg=name)
            edges = lambda caption: (lambda place: (place[1], place[1] + place[3]))(test_instruments.place_on_screen(everything, caption))
            above = edges("TextView_Breaklight")[0] - edges("DoorCar")[1]
            below = vintage.FULL_WINDOW[0][1] - vintage.FULL_WINDOW[1] * RIM - edges("TextView_Breaklight")[1]
            self.assertAlmostEqual(above, below, delta=1.5, msg=name)
            limit, gears, needle = map(middle, ("TextView_LimitSpeed", "TextViewGear", "SpeedNeedle"))
            for wanted, found in zip((needle[0], gears[1]), limit):
                self.assertAlmostEqual(wanted, found, delta=.5, msg=name)

    def test_the_ring_of_the_limit_lies_around_its_number_below_the_hub_of_the_speed(self):
        for name, background, form, ((x, y), radius) in (("daymode", "vintage/Day/background.png", "full", vintage.FULL_LIMIT), ("phonelink", "theme_classic/DayMode/P3.png", "panel", vintage.PANEL_LIMIT)):
            left, top, width, height = test_instruments.place_on_screen(test_look.screen(self.ours, name), "SpeedLimit")
            with Image.open(self.ours / background) as drawn:
                offset = 1600 - drawn.width
                ring = drawn.convert("RGB").crop((x - radius, y - radius, x + radius, y + radius))
            self.assertEqual(vintage.AT[form]["speed"][0][0], x, name)
            for middle, start, size in ((x + offset, left, width), (y, top, height)):
                self.assertAlmostEqual(middle, start + size / 2, delta=3, msg=name)
            red = [(at % ring.width, at // ring.width) for at, (r, g, b) in enumerate(ring.get_flattened_data()) if r > 100 and g < r / 4]
            self.assertTrue(red, name)
            for edge in zip(*red):
                self.assertLessEqual(abs(min(edge) + max(edge) + 1 - 2 * radius), 3, name)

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
