import pathlib
import stat
import sys
import tempfile
import unittest

from PIL import Image

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / folder) for folder in ("", "tools", "designs")]

import looks
from assembly import FLAPS
from layout import parts, unpack
from sidebar import GROUPS
from tests import test_extras, test_themes, test_wheels

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAKER = ROOT / "captures/2026-12-26_first/res/ui"
SCREENS = ("phonelink", "daymode", "nightmode")
COUNTERS = {"Odometer": (test_wheels.ODOMETER, 7), "TripCounter": (test_wheels.TRIP, 5), "RangeCounter": (test_wheels.RANGE, 3), "Clock": (test_wheels.CLOCK, 4),
            "Speed": (test_wheels.SPEED, 3), "Battery": (test_wheels.BATTERY, 3), "Outside": (test_wheels.OUTSIDE, 3), "SpeedLimit": (test_wheels.LIMIT, 3),
            "PowerCounter": (test_wheels.POWER, 3), "DistanceNumber": (test_extras.DISTANCE_NUMBER, 1), "LitSpeed": (test_wheels.LIT_SPEED, 3), "LightCounter": (test_extras.LIGHT_COUNTER[0], 3),
            "LitBattery": (test_extras.LIT_BATTERY[0], 3), "LitOutside": (test_extras.LIT_OUTSIDE[0], 3), "TireCounter": (test_extras.TIRE_COUNTER[0], 2), "LitPower": (test_extras.LIT_POWER[0], 3)}
SLIDERS = {"HorizonBall": "HORIZON_BALL", "UsingColumn": "USING_COLUMN", "ChargingColumn": "CHARGING_COLUMN", "BatteryColumn": "BATTERY_COLUMN",
           "DistanceTape": "DISTANCE_TAPE", "DistancePulse": "DISTANCE_PULSE", "Phosphor": "PHOSPHOR", "BatteryPictures": "BATTERY_PICTURES",
           "PowerBall": "POWER_BALL", "RisingCharge": "RISING_CHARGE", "PowerTape": "POWER_TAPE", "SpeedTape": "SPEED_TAPE", "BatteryTape": "BATTERY_TAPE",
           "TemperatureColumn": "TEMPERATURE_COLUMN", "RangeColumn": "RANGE_COLUMN", "SpeedColumn": "SPEED_COLUMN", "TireColumn": "TIRE_COLUMN", "LowBatteryColumn": "LOW_BATTERY_COLUMN", "FrostColumn": "FROST_COLUMN"}
NEEDLES = {"SpeedNeedle": "SPEED_NEEDLE", "PowerNeedle": "POWER_NEEDLE", "BatteryNeedle": "BATTERY_NEEDLE", "TemperatureNeedle": "TEMPERATURE_NEEDLE",
           "HourHand": "HOUR_HAND", "MinuteHand": "MINUTE_HAND", "RadarBeam": "RADAR_BEAM", "LimitStop": "LIMIT_STOP", "LitStop": "LIT_STOP", "DistanceNeedle": "DISTANCE_NEEDLE",
           "PowerWheel1": "FIRST_POWER_WHEEL", "PowerWheel2": "SECOND_POWER_WHEEL", "SpeedWheel1": "FIRST_SPEED_WHEEL", "SpeedWheel2": "SECOND_SPEED_WHEEL", "RangeNeedle": "RANGE_NEEDLE", "LightNeedle": "LIGHT_NEEDLE", "RollingWheel": "ROLLING_WHEEL", "TireNeedle": "TIRE_NEEDLE"}
PANEL_CAR = {"DoorLeftFront": "OWN_LEFT_FRONT", "DoorRightFront": "OWN_RIGHT_FRONT", "DoorLeftBack": "OWN_LEFT_BACK", "DoorRightBack": "OWN_RIGHT_BACK",
             "DoorTrunk": "OWN_TRUNK", "DoorHood": "OWN_HOOD", "Distance": "DISTANCE", "NightPictures": "NIGHT_PICTURES", "DoorsStay": "DOORS_STAY", "DoorsOverTheSpeed": "DOORS_OVER_THE_SPEED", "BrakeLight": "BRAKE_LIGHT", "Neon1": "SECOND_COLOUR", "Neon2": "THIRD_COLOUR",
             "MoreBrakeLight1": "SECOND_BRAKE_LIGHT", "MoreBrakeLight2": "THIRD_BRAKE_LIGHT", "DistanceOnlyWhileSet": "DISTANCE_ONLY_WHILE_SET", "WheelBridge1": "WHEEL_BRIDGE", "WheelBridge2": "SMALL_DIAL_BRIDGE", "TooFastSign1": "TOO_FAST",
             "Ready": "READY", "BatteryLow": "BATTERY_LOW", "Frost": "FROST", "MuchPower": "MUCH_POWER", "Neutral": "NEUTRAL_SIGN", "StandingInNeutral": "STANDING_IN_NEUTRAL", "Running": "RUNNING", "Reverse": "REVERSING", "LowTire": "LOW_TIRE", "LowTireLamp": "LOW_TIRE_LAMP", "FlatTire": "FLAT_TIRE", "FlatTireLamp": "FLAT_TIRE_LAMP", "TakeABreak": "TAKE_A_BREAK", "PowerFlag": "POWER_FLAG", "PowerRail": "POWER_RAIL", "LimitToTheEnd": "LIMIT_TO_THE_END", "LimitToTheSpeed": "LIMIT_TO_THE_SPEED", "DistanceOverTheSpeed": "DISTANCE_OVER_THE_SPEED"}
numbered = lambda **rows: {f"{name}{number}": part for name, row in rows.items() for number, part in enumerate(row, 1)}
DISTANCE_WHEELS = numbered(DistanceWheel=test_extras.DISTANCE_WHEELS)
DISTANCE_MARKS, DISTANCE_ECHOES = numbered(DistanceMark=test_extras.DISTANCE_MARKS), numbered(DistanceEcho=test_extras.DISTANCE_ECHOES)
BARS = numbered(SpeedBar=test_extras.SPEED_BARS, PowerBar=test_extras.POWER_BARS, BatteryBar=test_extras.BATTERY_BARS, TemperatureBar=test_extras.TEMPERATURE_BARS,
                PowerStep=test_extras.POWER_STEPS, LowBatteryBar=test_extras.LOW_BATTERY_BARS, FrostBar=test_extras.FROST_BARS, TireBar=test_extras.TIRE_BARS)
LINES = numbered(SpeedLine=test_extras.SPEED_LINES, LimitLine=test_extras.LIMIT_LINES, PowerLine=test_extras.POWER_LINES)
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


class Numbers(unittest.TestCase):
    def test_no_two_parts_of_our_own_share_a_number(self):
        """The interface and the helper find parts by it, so the second one would never show."""
        taken = [*((number, name) for table in (looks.FILLED_BY_THE_HELPER, looks.SLIDERS, looks.NEEDLES) for name, number in table.items()),
                 *((number + looks.FRONTS, f"{name}Still") for name, number in looks.SLIDERS.items()),
                 *((first + at, f"{name}{at + 1}") for name, (first, wheels) in looks.COUNTERS.items() for at in range(len(wheels)))]
        owners = {}
        for number, name in taken:
            owners.setdefault(number, []).append(name)
        self.assertEqual({}, {number: names for number, names in owners.items() if len(names) > 1})


class Building(unittest.TestCase):
    def test_nothing_stays_from_the_build_before(self):
        """Folders copied from the display can be write-protected."""
        with tempfile.TemporaryDirectory() as folder:
            maker, look = pathlib.Path(folder, "maker"), looks.Look("any")
            look.folder = pathlib.Path(folder, "look")
            (maker / "protected").mkdir(parents=True)
            (maker / "protected").chmod(stat.S_IREAD)
            for name in ("old.png", "new.png"):
                look.build(maker, lambda: look.save(Image.new("RGBA", (1, 1)), name), {}, font=False)
            self.assertEqual({"protected", "new.png"}, {file.name for file in look.folder.iterdir()})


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
            ours = {caption: number for caption, number in ours.items() if not caption.endswith("Second")}
            windows = {caption for caption, part in parts(screen(self.ours, name)).items() if part["id"] // 10000 == 11}
            ours = {caption: number for caption, number in ours.items() if caption not in windows and "Still" not in caption}
            wheels = {f"{caption}{number + 1}": first + number for caption, (first, count) in COUNTERS.items() if caption in added for number in range(count)}
            marks = {caption: number for caption, number in (DISTANCE_MARKS | DISTANCE_ECHOES | BARS | LINES | DISTANCE_WHEELS).items() if caption in added}
            needles = {f"{caption}Night": number + test_extras.NIGHT_NEEDLES for caption, number in ({caption: getattr(test_extras, constant) for caption, constant in NEEDLES.items()} | DISTANCE_WHEELS).items() if f"{caption}Night" in added}
            self.assertEqual(wheels | marks | needles | {caption: getattr(test_extras, constant) for caption, constant in (
                ("Trip", "TRIP"), ("Time", "TIME"), ("Temperature", "TEMPERATURE"), ("Power", "POWER"), ("Charging", "CHARGING"),
                ("Road", "ROAD"), ("Horizon", "HORIZON"), ("DoorCar", "DOOR_CAR"),
                ("Dials", "DIALS"), *NEEDLES.items(), *PANEL_CAR.items(), *SLIDERS.items()) if caption in added}, ours, name)

    def test_every_part_lies_on_whole_points(self):
        """The interface reads whole numbers only."""
        for name in SCREENS:
            for caption, part in parts(screen(self.ours, name)).items():
                for place in ("position", "pointerSize", "fixedPoint", "rotationPoint"):
                    self.assertTrue(all(isinstance(value, int) for value in part.get(place, {}).values()), (name, caption, part.get(place)))

    def test_no_two_parts_share_an_id(self):
        for name in SCREENS:
            ids = [part["id"] for part in parts(screen(self.ours, name)).values() if "id" in part]
            self.assertEqual([], [number for number in set(ids) if ids.count(number) > 1], name)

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
            self.assertGreaterEqual(min(fixed["position"]["left"], fixed["position"]["top"]), 0, "no layer begins outside the screen")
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
                    numbers, rest = divmod(strip["height"], window["position"]["height"] * test_wheels.CELLS.get(first + number, 11))
                    self.assertTrue(rest == 0 and numbers in (1, FLAPS), (name, counter, number))

    def test_numbers_that_fade_have_a_second_strip_in_the_same_place(self):
        for name, added in self.added.items():
            found = parts(screen(self.ours, name))
            for counter in added & COUNTERS.keys():
                window, (first, count) = parts(found[counter]), COUNTERS[counter]
                self.assertIn(sum(caption.endswith("Second") for caption in window), (0, count))
                for number in range(count):
                    strip, second = window[f"{counter}{number + 1}"], window.get(f"{counter}{number + 1}Second")
                    if second:
                        self.assertEqual((first + number + test_wheels.FADING, strip["position"], strip["backgroundPic"]), (second["id"], second["position"], second["backgroundPic"].replace("/down_", "/")))

    def test_every_strip_that_slides_is_longer_than_its_window(self):
        for name, added in self.added.items():
            found = parts(screen(self.ours, name))
            for slider in added & SLIDERS.keys():
                window = found[f"{slider}Window"]
                self.assertEqual(test_extras.FIRST_SLIDER_WINDOW + getattr(test_extras, SLIDERS[slider]) - test_extras.HORIZON_BALL, window["id"], (name, slider))
                self.assertIn(slider, parts(window))
                strip, room = found[slider]["position"], window["position"]
                self.assertEqual({True, False}, {strip[side] > room[side] for side in ("width", "height")}, (name, slider))
                if slider == "BatteryPictures":
                    self.assertEqual(0, strip["height"] % room["height"], "every picture is as high as the window")

    def test_nothing_we_place_reaches_over_the_edge(self):
        for name in SCREENS:
            everything, maker = screen(self.ours, name), parts(screen(MAKER, name))
            for group in (everything, *parts(everything).values()):
                for part in group.values():
                    if isinstance(part, dict) and "caption" in part and part["visible"] and part["caption"] not in SLIDERS and part["position"] != maker.get(part["caption"], {}).get("position"):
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
        self.assertEqual(ids(MAKER) | {f"Look{number + 1}": tile for number, tile in enumerate(test_themes.TILES)}, ids(self.ours))

    def test_the_tiles_wait_until_theme_is_pressed(self):
        found = parts(screen(self.ours, "navibar"))
        tiles = [part for caption, part in found.items() if caption.startswith("Look")]
        self.assertEqual({(False, "")}, {(part["visible"], part["backgroundPic"]) for part in tiles})
        self.assertLessEqual({part["id"] for part in tiles}, {part["id"] for part in parts(found["Window1"]).values()})

    def test_it_ends_in_a_round_edge(self):
        """Without one it looks like a piece of the board behind it."""
        picture = parts(screen(self.ours, "navibar"))["Window1"]["backgroundPic"]
        with Image.open(self.ours / picture) as sidebar:
            strength = sidebar.convert("RGBA").getchannel("A")
        for corner in ((2, 2), (2, strength.height - 3)):
            self.assertLess(strength.getpixel(corner), 128, corner)
        self.assertEqual(255, strength.getpixel((strength.width // 2, strength.height // 2)))

    def test_the_look_brings_its_tile(self):
        for name in ("theme.png", "theme_in_use.png"):
            with Image.open(self.ours / name) as tile:
                self.assertEqual({tile.size}, {(part["position"]["width"], part["position"]["height"]) for caption, part in parts(screen(self.ours, "navibar")).items()
                                               if caption.startswith("Look")})

    def test_the_button_theme_waits_until_the_helper_shows_it(self):
        found = parts(screen(self.ours, "navibar"))
        self.assertEqual({"Button_SelMeter": True, "Button_SelPhone": True, "Button_SelSetting": True, "Button_SelCamera": False},
                         {caption: part["visible"] for caption, part in found.items() if caption.startswith("Button")})
        self.assertEqual(20003, found["Button_SelCamera"]["id"])

    def test_settings_is_the_lowest_button(self):
        """That is where the maker has it, and where the hand expects it."""
        buttons = {caption: part["position"]["top"] for caption, part in parts(screen(self.ours, "navibar")).items() if caption.startswith("Button")}
        self.assertEqual("Button_SelSetting", max(buttons, key=buttons.get))

    def test_the_tiles_that_lead_to_other_looks_are_there(self):
        for name in ("more", "back", *(f"{group}{state}" for group in (*GROUPS, "random", "all") for state in ("", "_in_use"))):
            with Image.open(self.ours / f"{name}.png") as leading, Image.open(self.ours / "theme.png") as tile:
                self.assertEqual(tile.size, leading.size, name)

    def test_the_buttons_fit_and_do_not_overlap(self):
        everything = screen(self.ours, "navibar")
        window = parts(everything)["Window1"]["position"]
        for shown_together in ("Button", "Look"):
            places = [part["position"] for caption, part in parts(everything).items() if caption.startswith(shown_together)]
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
