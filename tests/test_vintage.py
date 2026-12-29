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
    added = test_instruments.added({"BatteryNeedle", "SpeedNeedle", "PowerNeedle", "LimitStop", "LitStop", "LitSpeed", "DoorsStay"}, {"DistanceTape"},
                                   full=test_instruments.CLOCK | {"TemperatureNeedle"} | set(test_instruments.OWN_DOOR_PARTS), beside_the_phone={"LimitStopNight"})

    def test_the_needle_never_covers_the_speed(self):
        """It rests at 120 degrees to the left and ends 120 degrees to the right, so below the hub there is room."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            dial, digits = found["SpeedNeedle"]["position"], found["Speed"]["position"]
            self.assertGreater(digits["top"], dial["top"] + dial["height"] / 2, name)

    def test_the_red_numbers_lie_exactly_over_the_speed(self):
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            speed, lit = found["Speed"], found["LitSpeed"]
            self.assertEqual((speed["position"], False), (lit["position"], lit["visible"]), name)
            for wheel in range(1, 4):
                self.assertEqual(found[f"Speed{wheel}"]["position"], found[f"LitSpeed{wheel}"]["position"], (name, wheel))
                self.assertNotEqual(found[f"Speed{wheel}"]["backgroundPic"], found[f"LitSpeed{wheel}"]["backgroundPic"], (name, wheel))

    def test_the_stop_turns_around_the_hub_of_the_needle_and_lies_above_it(self):
        for name in test_look.SCREENS:
            for group in (test_look.screen(self.ours, name), *parts(test_look.screen(self.ours, name)).values()):
                keys = {part["caption"]: key for key, part in group.items() if isinstance(part, dict) and "caption" in part}
                if "SpeedNeedle" not in keys:
                    continue
                number = lambda caption: int(keys[caption].rsplit("__")[1])
                hub = lambda part: tuple(part["position"][side] + part["rotationPoint"][way] for side, way in (("left", "x"), ("top", "y")))
                order = ["SpeedNeedle", *(["SpeedNeedleNight"] if "SpeedNeedleNight" in keys else []), "LimitStop", *(["LimitStopNight"] if name == "phonelink" else []), "LitStop"]
                self.assertEqual(sorted(order, key=number), order, name)
                for stop in ("LimitStop", "LitStop"):
                    self.assertEqual((hub(group[keys["SpeedNeedle"]]), group[keys["SpeedNeedle"]]["startAngle"], False), (hub(group[keys[stop]]), group[keys[stop]]["startAngle"], group[keys[stop]]["visible"]), (name, stop))

    def test_the_doors_stand_beside_the_distance(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            doors, distance = (test_instruments.place_on_screen(everything, caption) for caption in ("DoorCar", "Distance"))
            self.assertEqual(doors[2:], distance[2:], name)
            self.assertTrue(test_instruments.apart(doors, distance), name)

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

    def test_the_needle_is_long_enough_to_strike_the_stop(self):
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            stop, needle = found["LimitStop"], found["SpeedNeedle"]
            with Image.open(self.ours / stop["pointerPic"]) as drawn:
                lowest = drawn.getchannel("A").point(lambda seen: 255 * (seen > 200)).getbbox()[3]
            self.assertGreater(needle["fixedPoint"]["y"] - (stop["fixedPoint"]["y"] - lowest), 6, name)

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
