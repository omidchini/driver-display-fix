import pathlib
import sys
import unittest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / folder) for folder in ("", "tools")]

from layout import parts, unpack
from tests import test_extras, test_wheels

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAKER = ROOT / "captures/2026-12-26_first/res/ui"
SCREENS = ("phonelink", "daymode", "nightmode")
COUNTERS = {"Odometer": (test_wheels.ODOMETER, 7), "TripCounter": (test_wheels.TRIP, 5), "RangeCounter": (test_wheels.RANGE, 3), "Clock": (test_wheels.CLOCK, 4),
            "Speed": (test_wheels.SPEED, 3), "Battery": (test_wheels.BATTERY, 3), "Outside": (test_wheels.OUTSIDE, 3), "SpeedLimit": (test_wheels.LIMIT, 3),
            "PowerCounter": (test_wheels.POWER, 3)}
PAGES = ("Windowads", "WindowDoorStatus", "WindowTirpre", "WindowSafeInterval")


def screen(folder, name):
    return unpack((folder / f"{name}.ftu").read_bytes())


def pictures(part):
    for name, value in part.items():
        if name in ("backgroundPic", "progressPic", "pointerPic") and value:
            yield value
        elif name == "charsetTab":
            yield from (sign["pic"] for sign in value)
        elif name == "picTab":
            yield from filter(None, value.values())


class Look:
    """What must hold for every look."""
    layer_at = None

    @classmethod
    def setUpClass(cls):
        if not (MAKER.exists() and cls.ours.exists()):
            raise unittest.SkipTest("needs the copy of the display and the built look")

    def test_the_interface_still_finds_every_part(self):
        for name in SCREENS:
            names = lambda folder: {part["id"]: caption for caption, part in parts(screen(folder, name)).items()}
            self.assertEqual(names(MAKER).items(), names(self.ours).items() & names(MAKER).items(), name)

    def test_the_helper_finds_the_parts_we_added(self):
        for name, added in self.added.items():
            ids = lambda folder: {caption: part["id"] for caption, part in parts(screen(folder, name)).items()}
            ours = {caption: number for caption, number in ids(self.ours).items() if number not in ids(MAKER).values() and caption != "FixedLayer"}
            windows = {caption for caption, part in parts(screen(self.ours, name)).items() if part["id"] // 10000 == 11}
            ours = {caption: number for caption, number in ours.items() if caption not in windows and "Still" not in caption}
            wheels = {f"{caption}{number + 1}": first + number for caption, (first, count) in COUNTERS.items() if caption in added for number in range(count)}
            self.assertEqual(wheels | {caption: getattr(test_extras, constant) for caption, constant in (
                ("Trip", "TRIP"), ("Time", "TIME"), ("Temperature", "TEMPERATURE"), ("Power", "POWER"), ("Charging", "CHARGING"),
                ("Road", "ROAD"), ("Horizon", "HORIZON"), ("DoorCar", "DOOR_CAR"),
                ("SpeedNeedle", "SPEED_NEEDLE"), ("PowerNeedle", "POWER_NEEDLE"),
                ("BatteryNeedle", "BATTERY_NEEDLE"), ("TemperatureNeedle", "TEMPERATURE_NEEDLE")) if caption in added}, ours, name)

    def test_only_the_pictures_the_maker_forgot_are_missing(self):
        def missing(folder, name):
            everything = screen(folder, name)
            return {picture for part in (everything, *parts(everything).values()) for picture in pictures(part)
                    if not (folder / picture).is_file()}

        for name in SCREENS:
            self.assertEqual(set(), missing(self.ours, name) - missing(MAKER, name), name)

    def test_nothing_of_the_maker_is_missing(self):
        files = lambda folder: {file.relative_to(folder) for file in folder.rglob("*") if file.is_file()}
        self.assertEqual(set(), files(MAKER) - files(self.ours))

    def test_the_swipe_pages_keep_their_place(self):
        for name in ("daymode", "nightmode"):
            for page in PAGES:
                self.assertEqual(parts(screen(MAKER, name))[page]["position"], parts(screen(self.ours, name))[page]["position"])

    def test_the_brake_sign_is_where_the_maker_puts_it(self):
        """The interface moves it there itself, whatever the screen file says."""
        for name in ("daymode", "nightmode"):
            place = parts(screen(self.ours, name))["TextView_Breaklight"]["position"]
            self.assertEqual((125, 167), (place["left"], place["top"]), name)

    def test_no_swipe_moves_the_brake_lights_or_the_road(self):
        for name in ("daymode", "nightmode"):
            found = parts(screen(self.ours, name))
            for page in PAGES:
                self.assertFalse({"TextView_Breaklight", "TextView_Car", "Road"} & parts(found[page]).keys(), (name, page))
            fixed = found["FixedLayer"]
            self.assertIn("TextView_Breaklight", parts(fixed))
            self.assertEqual(self.layer_at or tuple(found["Windowads"]["position"][side] for side in ("left", "top")), (fixed["position"]["left"], fixed["position"]["top"]))
            self.assertLess(list(parts(screen(self.ours, name))).index("FixedLayer"), min(map(list(found).index, PAGES)))

    def test_the_swipe_pages_vanish_behind_covers(self):
        for name in ("daymode", "nightmode"):
            for cover in ("TextView1", "TextView3"):
                part = parts(screen(self.ours, name))[cover]
                self.assertTrue(part["visible"] and part["backgroundPic"], (name, cover))
                self.assertEqual(parts(screen(MAKER, name))[cover]["position"], part["position"])

    def test_every_wheel_stands_in_a_window_as_high_as_one_number(self):
        """The interface cuts a part off at the edge of its window, and the helper knows how many numbers a strip has."""
        for name, added in self.added.items():
            found = parts(screen(self.ours, name))
            for counter in added & COUNTERS.keys():
                window, (first, count) = found[counter], COUNTERS[counter]
                for number in range(count):
                    strip = parts(window)[f"{counter}{number + 1}"]["position"]
                    self.assertEqual(window["position"]["height"] * test_wheels.CELLS.get(first + number, 11), strip["height"], (name, counter, number))

    def test_nothing_we_place_reaches_over_the_edge(self):
        for name in SCREENS:
            everything, maker = screen(self.ours, name), parts(screen(MAKER, name))
            for group in (everything, *parts(everything).values()):
                for part in group.values():
                    if isinstance(part, dict) and "caption" in part and part["visible"] and part["position"] != maker.get(part["caption"], {}).get("position"):
                        place, room = part["position"], group["position"]
                        self.assertGreaterEqual(min(place["left"], place["top"]), 0, part["caption"])
                        self.assertLessEqual(place["left"] + place["width"], room["width"], part["caption"])


class Sidebar:
    """What must hold for the sidebar of every look."""

    @classmethod
    def setUpClass(cls):
        if not (MAKER.exists() and cls.ours.exists()):
            raise unittest.SkipTest("needs the copy of the display and the built look")

    def test_every_button_of_the_maker_is_still_there(self):
        ids = lambda folder: {caption: part["id"] for caption, part in parts(screen(folder, "navibar")).items()}
        self.assertEqual(ids(MAKER), ids(self.ours))

    def test_the_button_for_the_next_look_waits_until_the_helper_shows_it(self):
        found = parts(screen(self.ours, "navibar"))
        self.assertEqual({"Button_SelMeter": True, "Button_SelPhone": True, "Button_SelSetting": True, "Button_SelCamera": False},
                         {caption: part["visible"] for caption, part in found.items() if caption.startswith("Button")})
        self.assertEqual(20003, found["Button_SelCamera"]["id"])

    def test_the_buttons_fit_and_do_not_overlap(self):
        everything = screen(self.ours, "navibar")
        window = parts(everything)["Window1"]["position"]
        places = [part["position"] for caption, part in parts(everything).items() if caption.startswith("Button")]
        rows = sorted((place["top"], place["top"] + place["height"]) for place in places)
        self.assertTrue(all(above[1] <= below[0] for above, below in zip(rows, rows[1:])), rows)
        self.assertLessEqual(rows[-1][1], window["height"])
        for place in places:
            self.assertGreaterEqual(place["left"], 0)
            self.assertLessEqual(window["left"] + place["left"] + place["width"], everything["position"]["width"])

    def test_every_picture_is_there(self):
        self.assertEqual([], [picture for part in parts(screen(self.ours, "navibar")).values() for picture in pictures(part)
                              if not (self.ours / picture).is_file()])


class OriginalSidebar(Sidebar, unittest.TestCase):
    ours = ROOT / "build/original/ui"

    def test_only_the_sidebar_differs_from_the_maker(self):
        changed = {file.name for file in MAKER.rglob("*") if file.is_file() and file.read_bytes() != (self.ours / file.relative_to(MAKER)).read_bytes()}
        self.assertEqual({"navibar.ftu"}, changed)


class PlainSidebar(Sidebar, unittest.TestCase):
    ours = ROOT / "build/plain/ui"


class Plain(Look, unittest.TestCase):
    ours = ROOT / "build/plain/ui"
    added = {"phonelink": set(), "daymode": {"Power", "Charging"}, "nightmode": {"Power", "Charging"}}

    def test_every_digit_gear_and_unit_has_a_picture(self):
        for name in ("daymode", "nightmode"):
            found = parts(screen(self.ours, name))
            for caption, written in {"TextViewSpeed1": "0123456789", "TextViewGear": "PRND", "TextViewSpeedUnit": "km"}.items():
                self.assertEqual(set(written.encode()), {sign["char"] for sign in found[caption]["charsetTab"]}, (name, caption))


if __name__ == "__main__":
    unittest.main()
