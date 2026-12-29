"""What must hold for every look with drawn instruments, and the looks that need nothing beyond it."""
import itertools
import pathlib
import sys
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "designs")]

from tests import test_look, test_wheels
from tests.test_look import parts

from assembly import LAMP_PARTS, MAKERS_DISTANCE
from looks import NEEDLES
from round_window import OWN_DOOR_PARTS

OUR_NEEDLES = NEEDLES.keys()
FULL_SCREENS = "daymode", "nightmode"
COUNTERS = {"Speed", "Battery", "Outside", "SpeedLimit", "PowerCounter", "TripCounter", "RangeCounter"}

MARKS = set(test_look.DISTANCE_MARKS)
MOVING = {"DistanceTape", "DistancePulse", "Phosphor", "DistanceNumber", "RadarBeam"}
IN_THE_WINDOW = {"Distance", "DoorCar"} | MARKS | MOVING
MAKERS_DOORS = {"TextView_car", "TextView_LF", "TextView_RF", "TextView_LB", "TextView_RB", "TextView_T", "TextView_H"}


CLOCK = {"Clock"}


def added(everywhere, window, full=frozenset(CLOCK), beside_the_phone=frozenset()):
    """The parts of our own on each screen, besides those every look with instruments has."""
    return {"phonelink": COUNTERS | {"Distance", "NightPictures"} | window | set(OWN_DOOR_PARTS) | everywhere | beside_the_phone,
            **dict.fromkeys(FULL_SCREENS, COUNTERS | {"Distance"} | window | {"Odometer", "DoorCar", "Time"} | everywhere | full)}


def place_on_screen(everything, caption):
    """Parts lie in a window or directly on the screen."""
    for group, offset in ((everything, (0, 0)), *((group, (group["position"]["left"], group["position"]["top"])) for group in parts(everything).values() if "position" in group)):
        for part in group.values():
            if isinstance(part, dict) and part.get("caption") == caption:
                left, top, width, height = (part["position"][side] for side in ("left", "top", "width", "height"))
                return left + offset[0], top + offset[1], width, height


def apart(first, second):
    return any(first[side] + first[side + 2] <= second[side] or second[side] + second[side + 2] <= first[side] for side in (0, 1))


class Instruments(test_look.Look):
    def doors_stay(self, name):
        return "DoorsStay" in self.added[name]

    def test_every_needle_lies_above_the_numbers(self):
        for name in test_look.SCREENS:
            for group in (test_look.screen(self.ours, name), *parts(test_look.screen(self.ours, name)).values()):
                order = [int(key.rsplit("__")[1]) for key, part in group.items() if isinstance(part, dict) and "__" in key]
                needles = [int(key.rsplit("__")[1]) for key, part in group.items() if isinstance(part, dict) and (part.get("caption") in OUR_NEEDLES)]
                texts = [number for number in order if number not in needles]
                self.assertTrue(not needles or min(needles) > max(texts), (name, needles))

    def test_the_doors_are_not_swiped_in(self):
        for name in ("daymode", "nightmode"):
            found = parts(test_look.screen(self.ours, name))
            left = {caption: part["backgroundPic"] for caption, part in parts(found["WindowDoorStatus"]).items()}
            self.assertEqual({""}, set(left.values()))
            self.assertEqual(MAKERS_DOORS if self.doors_stay(name) else {"TextView_car"}, set(left))
            if not self.doors_stay(name):
                self.assertLessEqual({"DoorCar", "TextView_LF", "TextView_T"}, set(parts(found["FixedLayer"])))
            self.assertFalse(found["DoorCar"]["visible"])

    def test_no_tire_pressure_is_left(self):
        for name in ("daymode", "nightmode"):
            for caption, part in parts(parts(test_look.screen(self.ours, name))["WindowTirpre"]).items():
                self.assertEqual([ord(" ")], [sign["char"] for sign in part["charsetTab"]], (name, caption))

    def test_the_makers_own_numbers_do_not_write_over_the_counters(self):
        for name, captions in {"phonelink": ["TextView_remainMileage", "TextView_BatPer", "TextView_LimitSpeed", *(f"TextViewSpeed{count}_{mode}" for count in "123" for mode in ("Day", "Night"))],
                               **dict.fromkeys(("daymode", "nightmode"), ["TextViewTrip", "TextViewRemainMileage", "TextViewTotalMileage", "TextViewTime", "TextViewBatLevel", "TextViewTemp", "TextView_LimitSpeed",
                                                                          *(f"TextViewSpeed{count}" for count in "123")])}.items():
            for caption in captions:
                self.assertEqual([ord(" ")], [sign["char"] for sign in parts(test_look.screen(self.ours, name))[caption]["charsetTab"]], (name, caption))

    def test_only_our_own_needle_shows_the_speed(self):
        """The interface turns its own in whole steps, ours glides."""
        for name in ("daymode", "nightmode"):
            found = parts(test_look.screen(self.ours, name))
            self.assertEqual((False, True), (found["Pointer_Speed"]["visible"], found["SpeedNeedle"]["visible"]))

    def test_the_wheels_of_the_speed_limit_stand_inside_the_makers_sign(self):
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            sign, wheels = found["TextView_LimitSpeed"], found["SpeedLimit"]
            self.assertEqual((test_wheels.MAKERS_LIMIT_SIGN, test_wheels.LIMIT_WINDOW), (sign["id"], wheels["id"]))
            self.assertFalse(wheels["visible"])
            for start, length in (("left", "width"), ("top", "height")):
                self.assertAlmostEqual(sign["position"][start] + sign["position"][length] / 2, wheels["position"][start] + wheels["position"][length] / 2, delta=4, msg=name)
                self.assertLess(wheels["position"][length], sign["position"][length], name)

    def test_nothing_covers_anything_else(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            wanted = self.added[name] & (test_look.COUNTERS.keys() | IN_THE_WINDOW) - {"SpeedLimit", "LitSpeed"} | set(LAMP_PARTS) | {"TextView_LimitSpeed"}
            wanted |= {"TextView_gearDay"} if name == "phonelink" else {"TextViewGear", "TextView_Breaklight"}
            places = {caption: place_on_screen(everything, caption) for caption in wanted}
            for (one, first), (other, second) in itertools.combinations(sorted(places.items()), 2):
                share = IN_THE_WINDOW - ({"DoorCar"} if self.doors_stay(name) else set())
                self.assertTrue(apart(first, second) or {one, other} <= share, (name, one, first, other, second))

    def test_the_covers_of_the_swipe_pages_hide_neither_the_brake_nor_the_doors(self):
        for name, caption, cover in itertools.product(FULL_SCREENS, ("TextView_Breaklight", "DoorCar"), ("TextView1", "TextView3")):
            if caption == "DoorCar" and self.doors_stay(name):
                continue
            everything = test_look.screen(self.ours, name)
            self.assertTrue(apart(place_on_screen(everything, caption), place_on_screen(everything, cover)), (name, caption, cover))

    def test_the_doors_share_one_place(self):
        for name, captions in {"phonelink": OWN_DOOR_PARTS, **dict.fromkeys(FULL_SCREENS, OWN_DOOR_PARTS if self.doors_stay("daymode") else MAKERS_DOORS - {"TextView_car"} | {"DoorCar"})}.items():
            everything = test_look.screen(self.ours, name)
            self.assertEqual(1, len({place_on_screen(everything, caption) for caption in captions}), name)

    def test_the_distance_stays_inside_the_window_of_the_doors(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            left, top, width, height = place_on_screen(everything, "Distance")
            for caption in self.added[name] & IN_THE_WINDOW - ({"DoorCar"} if self.doors_stay(name) else set()):
                x, y, wide, high = place_on_screen(everything, f"{caption}Window" if caption in test_look.SLIDERS else caption)
                self.assertTrue(left <= x and top <= y and x + wide <= left + width and y + high <= top + height, (name, caption))

    def test_the_makers_own_distance_shows_nothing(self):
        for mode, steps in itertools.product(("Day", "Night"), range(1, 8)):
            maker, ours = (folder / MAKERS_DISTANCE.format(mode, steps) for folder in (test_look.MAKER, self.ours))
            self.assertNotEqual(maker.read_bytes(), ours.read_bytes())
            with Image.open(ours) as picture:
                self.assertEqual(0, picture.getchannel("A").getextrema()[1], (mode, steps))

    def test_beside_the_phone_every_picture_of_the_day_has_one_for_the_night(self):
        """Pictures that look the same by day and by night stay out of the list."""
        found, name, listed = parts(test_look.screen(self.ours, "phonelink")), None, {}
        for word in found["NightPictures"]["text"].split():
            if word.isdigit():
                listed[int(word)] = name
            else:
                self.assertLess(len(word), 128, "the helper has room for no more")
                name = word
        for part in found.values():
            day = part.get("backgroundPic") or ""
            night = day.replace("/Day/", "/Night/")
            if day != night:
                self.assertEqual(Image.open(self.ours / day).size, Image.open(self.ours / night).size, day)
                self.assertEqual(day if (self.ours / day).read_bytes() != (self.ours / night).read_bytes() else None, listed.pop(part["id"], None), part["caption"])
        self.assertEqual({}, listed)

    def test_beside_the_phone_the_beside_the_phone_wait_in_the_same_place(self):
        found = parts(test_look.screen(self.ours, "phonelink"))
        for twin in self.added["phonelink"] & {f"{name}Night" for name in NEEDLES}:
            day, night = found[twin.removesuffix("Night")], found[twin]
            self.assertFalse(night["visible"])
            for same in ("position", "pointerSize", "fixedPoint", "rotationPoint", "startAngle"):
                self.assertEqual(day[same], night[same], twin)
            self.assertNotEqual(day["pointerPic"], night["pointerPic"], twin)

    def test_the_distance_does_not_show_before_the_car_has_sent_it(self):
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            for caption in self.added[name] & IN_THE_WINDOW:
                self.assertFalse(found[f"{caption}Window" if caption in test_look.SLIDERS else caption]["visible"], (name, caption))


class Fading:
    def test_every_number_fades(self):
        for name, captions in self.added.items():
            found = parts(test_look.screen(self.ours, name))
            for counter in captions & test_look.COUNTERS.keys():
                self.assertTrue(any(caption.endswith("Second") for caption in parts(found[counter])), (name, counter))


class Deco(Instruments, unittest.TestCase):
    layer_at = (1015, 22)
    ours = ROOT / "build/deco/ui"
    added = added({"SpeedNeedle", "PowerNeedle", "BatteryNeedle", "Dials"}, MARKS, beside_the_phone={"SpeedNeedleNight", "PowerNeedleNight", "BatteryNeedleNight"})


class Cockpit(Instruments, unittest.TestCase):
    layer_at = (734, 238)
    ours = ROOT / "build/cockpit/ui"
    added = added({"SpeedNeedle", "BatteryNeedle", "HorizonBall", "Dials"}, MARKS | {"DistanceTape", "RadarBeam"}, full=CLOCK | {"TemperatureNeedle", "HourHand", "MinuteHand"}, beside_the_phone={"SpeedNeedleNight", "BatteryNeedleNight", "RadarBeamNight"})


class Tubes(Fading, Instruments, unittest.TestCase):
    layer_at = (323, 323)
    ours = ROOT / "build/tubes/ui"
    added = added({"UsingColumn", "ChargingColumn", "BatteryColumn"}, {"DistancePulse", "Phosphor", "DistanceNumber"})
    test_only_our_own_needle_shows_the_speed = None


class Atlas(Fading, Instruments, unittest.TestCase):
    layer_at = (1013, 345)
    ours = ROOT / "build/atlas/ui"
    added = added({"SpeedNeedle", "PowerNeedle", "BatteryNeedle", "BatteryPictures", "Dials"}, MARKS, beside_the_phone={"SpeedNeedleNight", "PowerNeedleNight", "BatteryNeedleNight"})


class Jukebox(Instruments, unittest.TestCase):
    layer_at = (65, 175)
    ours = ROOT / "build/jukebox/ui"
    added = added({"SpeedNeedle", "UsingColumn", "ChargingColumn", "BatteryColumn", "Dials"}, MARKS | {"DistanceNumber"}, beside_the_phone={"SpeedNeedleNight"})


class Chronograph(Instruments, unittest.TestCase):
    layer_at = (321, 5)
    ours = ROOT / "build/chronograph/ui"
    added = added({"SpeedNeedle", "PowerNeedle", "BatteryNeedle", "Dials"}, MARKS | {"DistanceNumber"}, full={"HourHand", "MinuteHand"},
                  beside_the_phone={"TemperatureNeedle", "SpeedNeedleNight", "PowerNeedleNight", "BatteryNeedleNight", "TemperatureNeedleNight"})


class Bridge(Instruments, unittest.TestCase):
    layer_at = (996, 354)
    ours = ROOT / "build/bridge/ui"
    added = added({"SpeedNeedle", "PowerNeedle", "BatteryNeedle", "Dials"}, MARKS, full={"HourHand", "MinuteHand"}, beside_the_phone={"SpeedNeedleNight", "PowerNeedleNight", "BatteryNeedleNight"})


class Digital(Fading, Instruments, unittest.TestCase):
    layer_at = (1113, 310)
    ours = ROOT / "build/digital/ui"
    added = added(set(test_look.BARS), MARKS)

    test_only_our_own_needle_shows_the_speed = None


class DecoSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Deco.ours


class CockpitSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Cockpit.ours


class TubesSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Tubes.ours


class AtlasSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Atlas.ours


class JukeboxSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Jukebox.ours


class ChronographSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Chronograph.ours


class BridgeSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Bridge.ours


class DigitalSidebar(test_look.Sidebar, unittest.TestCase):
    ours = Digital.ours


if __name__ == "__main__":
    unittest.main()
