"""What must hold for every look with drawn instruments, and the looks that need nothing beyond it."""
import itertools
import math
import pathlib
import sys
import tempfile
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "designs")]

from tests import test_look, test_wheels
from tests.test_look import parts, screen

import assembly
import bulb
import stealth
import tubes
from assembly import LAMP_PARTS, MAKERS_DISTANCE
from looks import NEEDLES
from round_window import OWN_DOOR_PARTS
from too_fast import HIGHEST_STOP

OUR_NEEDLES = NEEDLES.keys()
BELOW_THE_NUMBERS = {name for name in NEEDLES if "Wheel" in name}
FULL_SCREENS = "daymode", "nightmode"
COUNTERS = {"Speed", "Battery", "Outside", "SpeedLimit", "PowerCounter", "TripCounter", "RangeCounter"}

MARKS, ECHOES = set(test_look.DISTANCE_MARKS), set(test_look.DISTANCE_ECHOES)
LIMIT_LINES = {name for name in test_look.LINES if name.startswith("LimitLine")}
STOPS = {"LimitStop", "LitStop"}
MOVING = {"DistanceTape", "DistancePulse", "Phosphor", "DistanceNumber", "RadarBeam", "DistanceNeedle"}
IN_THE_WINDOW = {"Distance"} | MARKS | ECHOES | MOVING
MAKERS_DOORS = {"TextView_car", "TextView_LF", "TextView_RF", "TextView_LB", "TextView_RB", "TextView_T", "TextView_H"}


CLOCK = {"Clock"}
ALWAYS = COUNTERS | {"LitSpeed", "Distance", "DoorsStay", *OWN_DOOR_PARTS}


def added(everywhere, window, full=frozenset(CLOCK), beside_the_phone=frozenset(), without=frozenset(), full_without=frozenset()):
    """The parts of our own on each screen, besides those every look with instruments has."""
    return {"phonelink": (ALWAYS | {"NightPictures", "BrakeLight"} | window | everywhere | beside_the_phone) - without,
            **dict.fromkeys(FULL_SCREENS, (ALWAYS | window | {"Odometer", "Time"} | everywhere | full) - without - full_without)}


def at_night(*needles):
    return {f"{name}Night" for name in needles}


def place_on_screen(everything, caption):
    """Parts lie in a window or directly on the screen."""
    for group, offset in ((everything, (0, 0)), *((group, (group["position"]["left"], group["position"]["top"])) for group in parts(everything).values() if "position" in group)):
        for part in group.values():
            if isinstance(part, dict) and part.get("caption") == caption:
                left, top, width, height = (part["position"][side] for side in ("left", "top", "width", "height"))
                return left + offset[0], top + offset[1], width, height


def apart(first, second):
    return any(first[side] + first[side + 2] <= second[side] or second[side] + second[side + 2] <= first[side] for side in (0, 1))


def apart_on_screen(first, second):
    """Round windows and lamps of one size may stand closer than the boxes around them."""
    middle = lambda place: tuple(place[side] + place[side + 2] / 2 for side in (0, 1))
    return apart(first, second) or first[2] == first[3] == second[2] == second[3] and math.dist(middle(first), middle(second)) >= first[2]


def where_it_reaches(needle, first, last):
    """The edges of everything the picture covers on its way, measured from the upper left corner of the part."""
    held, hub, size = (needle[key] for key in ("fixedPoint", "rotationPoint", "pointerSize"))
    corners = list(itertools.product((-held["x"], size["width"] - held["x"]), (-held["y"], size["height"] - held["y"])))
    reached = [(hub["x"] + x * math.cos(angle) - y * math.sin(angle), hub["y"] + x * math.sin(angle) + y * math.cos(angle))
               for angle in (math.radians(first + (last - first) * step / 90) for step in range(91)) for x, y in corners]
    return *map(min, zip(*reached)), *map(max, zip(*reached))


class Instruments(test_look.Look):
    stop_lies_low = False

    def test_the_area_of_a_needle_is_as_large_as_its_way_and_no_larger(self):
        """The display keeps a picture of the whole area in its small memory and draws it anew at every step.
        The hand for the distance stays inside its round window anyway."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            words = found["Dials"]["text"].split() if "Dials" in found else []
            self.assertEqual("SpeedNeedle" in found, "speed" in words and "SpeedNeedle" in self.added[name], name)
            for dial, lowest, highest, degrees in zip(words[::4], *(map(float, words[at::4]) for at in (1, 2, 3))):
                ways = {f"{dial.title()}Needle": degrees} | (dict.fromkeys(("LimitStop", "LitStop"), degrees * HIGHEST_STOP / highest) if dial == "speed" else {})
                for caption, way in ways.items():
                    if caption not in found or caption == "DistanceNeedle":
                        continue
                    needle = found[caption]
                    width, height = needle["position"]["width"], needle["position"]["height"]
                    left, top, right, bottom = where_it_reaches(needle, needle["startAngle"], needle["startAngle"] + way)
                    self.assertTrue(left >= 0 and top >= 0 and right <= width and bottom <= height, (name, caption))
                    self.assertLess(max(left, top, width - right, height - bottom), 5, (name, caption))

    def test_the_needle_of_the_power_turns_below_zero(self):
        """Told where its dial begins, the needle stops there. Untold, it knows the dial of the maker."""
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            words = found["Dials"]["text"].split() if "Dials" in found else []
            if "power" in words:
                self.assertLess(float(words[words.index("power") + 1]), 0, name)

    def test_the_needles_leave_the_display_enough_memory(self):
        """It has little, and keeps 4 bytes for every point of a needle's area. The twin for the night takes the place of the one for the day."""
        for name in test_look.SCREENS:
            needles = [part["position"] for caption, part in parts(test_look.screen(self.ours, name)).items() if caption in OUR_NEEDLES and not caption.endswith("Night")]
            self.assertLess(sum(4 * place["width"] * place["height"] for place in needles), (4 if name in FULL_SCREENS else 2) << 20, name)

    def test_every_needle_lies_above_the_numbers(self):
        for name in test_look.SCREENS:
            for group in (test_look.screen(self.ours, name), *parts(test_look.screen(self.ours, name)).values()):
                order = [int(key.rsplit("__")[1]) for key, part in group.items() if isinstance(part, dict) and "__" in key]
                needles = [int(key.rsplit("__")[1]) for key, part in group.items() if isinstance(part, dict) and (part.get("caption") in OUR_NEEDLES - BELOW_THE_NUMBERS)]
                texts = [number for number in order if number not in needles]
                self.assertTrue(not needles or min(needles) > max(texts), (name, needles))

    def test_the_file_holds_the_parts_in_the_order_they_lie_above_each_other(self):
        """The display draws them as they come in the file, whatever their number says."""
        for name in test_look.SCREENS:
            for group in (test_look.screen(self.ours, name), *parts(test_look.screen(self.ours, name)).values()):
                numbers = [int(key.rsplit("__")[1]) for key, part in group.items() if isinstance(part, dict) and "caption" in part]
                self.assertEqual(sorted(numbers), numbers, (name, group.get("caption")))

    def test_the_doors_are_not_swiped_in(self):
        for name in ("daymode", "nightmode"):
            found = parts(test_look.screen(self.ours, name))
            left = {caption: part["backgroundPic"] for caption, part in parts(found["WindowDoorStatus"]).items()}
            self.assertEqual({""}, set(left.values()))
            self.assertEqual(MAKERS_DOORS, set(left))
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
            wanted = self.added[name] & (test_look.COUNTERS.keys() | {"Distance", "DoorCar"}) - {"DistanceNumber"} - {"SpeedLimit", "LitSpeed"} | set(LAMP_PARTS) | {"TextView_LimitSpeed"}
            wanted |= {"TextView_gearDay"} if name == "phonelink" else {"TextViewGear", "TextView_Breaklight"}
            places = {caption: place_on_screen(everything, caption) for caption in wanted}
            for (one, first), (other, second) in itertools.combinations(sorted(places.items()), 2):
                self.assertTrue(apart_on_screen(first, second), (name, one, first, other, second))

    def test_the_covers_of_the_swipe_pages_do_not_hide_the_brake(self):
        for name, cover in itertools.product(FULL_SCREENS, ("TextView1", "TextView3")):
            everything = test_look.screen(self.ours, name)
            self.assertTrue(apart(place_on_screen(everything, "TextView_Breaklight"), place_on_screen(everything, cover)), (name, cover))

    def test_the_doors_share_one_place(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            self.assertEqual(1, len({place_on_screen(everything, caption) for caption in OWN_DOOR_PARTS}), name)

    def test_the_distance_stays_inside_its_window(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            left, top, width, height = place_on_screen(everything, "Distance")
            for caption in self.added[name] & IN_THE_WINDOW:
                x, y, wide, high = place_on_screen(everything, f"{caption}Window" if caption in test_look.SLIDERS else caption)
                self.assertTrue(left <= x and top <= y and x + wide <= left + width and y + high <= top + height, (name, caption))

    def test_the_limit_stands_right_beside_the_speed_with_its_number_in_the_middle(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            limit, number, speed = (place_on_screen(everything, caption) for caption in ("TextView_LimitSpeed", "SpeedLimit", "Speed"))
            self.assertLess(max(max(limit[side] - speed[side] - speed[side + 2], speed[side] - limit[side] - limit[side + 2]) for side in (0, 1)), max(62, speed[3] * .4), name)
            for side in (0, 1):
                self.assertLessEqual(abs(2 * limit[side] + limit[side + 2] - 2 * number[side] - number[side + 2]), 3, name)

    def test_the_red_numbers_lie_exactly_over_the_speed(self):
        for name in test_look.SCREENS:
            found = parts(test_look.screen(self.ours, name))
            speed, lit = found["Speed"], found["LitSpeed"]
            self.assertEqual((speed["position"], False), (lit["position"], lit["visible"]), name)
            for wheel in range(1, 4):
                self.assertEqual(found[f"Speed{wheel}"]["position"], found[f"LitSpeed{wheel}"]["position"], (name, wheel))
                self.assertNotEqual(found[f"Speed{wheel}"]["backgroundPic"], found[f"LitSpeed{wheel}"]["backgroundPic"], (name, wheel))

    def test_the_stop_turns_around_the_hub_of_the_needle_and_lies_on_the_right_side_of_it(self):
        """Looks without a needle for the speed have none."""
        for name in test_look.SCREENS:
            self.assertEqual("SpeedNeedle" in self.added[name], "LimitStop" in self.added[name])
            for group in (test_look.screen(self.ours, name), *parts(test_look.screen(self.ours, name)).values()):
                keys = {part["caption"]: key for key, part in group.items() if isinstance(part, dict) and "caption" in part}
                if "SpeedNeedle" not in keys:
                    continue
                number = lambda caption: int(keys[caption].rsplit("__")[1])
                hub = lambda part: tuple(part["position"][side] + part["rotationPoint"][way] for side, way in (("left", "x"), ("top", "y")))
                needles, stops = (["SpeedNeedle", "SpeedNeedleNight"], ["LimitStop", "LimitStopNight", "LitStop"])
                order = [caption for caption in (stops + needles if self.stop_lies_low else needles + stops) if caption in keys]
                self.assertEqual(sorted(order, key=number), order, name)
                for stop in ("LimitStop", "LitStop"):
                    self.assertEqual((hub(group[keys["SpeedNeedle"]]), group[keys["SpeedNeedle"]]["startAngle"], False), (hub(group[keys[stop]]), group[keys[stop]]["startAngle"], group[keys[stop]]["visible"]), (name, stop))

    def test_the_doors_stand_beside_the_distance(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            doors, distance = (place_on_screen(everything, caption) for caption in ("DoorCar", "Distance"))
            self.assertEqual(doors[3], distance[3], name)
            self.assertTrue(apart_on_screen(doors, distance), name)

    def test_the_needle_is_long_enough_to_strike_the_stop(self):
        for name in test_look.SCREENS:
            if "LimitStop" not in self.added[name]:
                continue
            found = parts(test_look.screen(self.ours, name))
            stop, needle = found["LimitStop"], found["SpeedNeedle"]
            with Image.open(self.ours / stop["pointerPic"]) as drawn:
                lowest = drawn.getchannel("A").point(lambda seen: 255 * (seen > 200)).getbbox()[3]
            self.assertGreater(needle["fixedPoint"]["y"] - (stop["fixedPoint"]["y"] - lowest), 6, name)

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
                self.assertEqual(None if assembly.look_alike(self.ours / day, self.ours / night) else day, listed.pop(part["id"], None), part["caption"])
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


SPEED_AND_STOPS = {"SpeedNeedle", "Dials"} | STOPS
SMALL_DIALS, HANDS = ("PowerNeedle", "BatteryNeedle", "TemperatureNeedle"), ("HourHand", "MinuteHand")
WHEELS = "PowerWheel1", "PowerWheel2", "SpeedWheel1", "SpeedWheel2", *test_look.TICKING_WHEELS
BRIDGES = "WheelBridge1", "WheelBridge2", "WheelBridge3"


class Deco(Instruments, unittest.TestCase):
    layer_at = (1309, 329)
    ours = ROOT / "build/deco/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Cockpit(Instruments, unittest.TestCase):
    layer_at = (734, 238)
    ours = ROOT / "build/cockpit/ui"
    added = added(SPEED_AND_STOPS | {"BatteryNeedle", "HorizonBall"}, ECHOES | {"RadarBeam"}, full=CLOCK | {"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "BatteryNeedle", "LimitStop"))
    stop_lies_low = True


class Tubes(Fading, Instruments, unittest.TestCase):
    layer_at = (1092, 311)
    ours = ROOT / "build/tubes/ui"
    added = added({"UsingColumn", "ChargingColumn", "BatteryColumn"}, {"DistancePulse", "Phosphor", "DistanceNumber"})
    test_only_our_own_needle_shows_the_speed = None

    def test_the_widest_number_fits_between_the_edges_of_its_grid(self):
        for kind, (width, height, _) in tubes.TUBES.items():
            _, thick, seen = bulb.inside_of(width, height)
            long = height * tubes.NUMBER
            with self.subTest(kind):
                self.assertLessEqual(bulb.WIDEST_SIGN * long / 100 * tubes.narrow(kind) + long * thick, seen)


class Atlas(Fading, Instruments, unittest.TestCase):
    layer_at = (1017, 333)
    ours = ROOT / "build/atlas/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle", "BatteryPictures"}, MARKS, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Jukebox(Instruments, unittest.TestCase):
    layer_at = (471, 291)
    ours = ROOT / "build/jukebox/ui"
    added = added(SPEED_AND_STOPS | {"UsingColumn", "RisingCharge", "BatteryColumn", "Neon1", "Neon2"}, MARKS, beside_the_phone=at_night("SpeedNeedle", "LimitStop"))


class Chronograph(Instruments, unittest.TestCase):
    layer_at = (994, 356)
    ours = ROOT / "build/chronograph/ui"
    added = added(SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS}, {"DistanceNeedle"}, full=frozenset(), without={"Battery", "Outside", "PowerCounter"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, "LimitStop", "DistanceNeedle"))


class Bridge(Instruments, unittest.TestCase):
    layer_at = (996, 346)
    ours = ROOT / "build/bridge/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, ECHOES | {"RadarBeam"}, full={*HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop", "RadarBeam"))


class Digital(Fading, Instruments, unittest.TestCase):
    layer_at = (1027, 295)
    ours = ROOT / "build/digital/ui"
    added = added(set(test_look.BARS) | LIMIT_LINES, MARKS)

    test_only_our_own_needle_shows_the_speed = None


class Submarine(Instruments, unittest.TestCase):
    layer_at = (1376, 332)
    ours = ROOT / "build/submarine/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, ECHOES | {"RadarBeam"}, full=frozenset(), beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop", "RadarBeam"))


class Bullet(Instruments, unittest.TestCase):
    layer_at = (1196, 300)
    ours = ROOT / "build/bullet/ui"
    added = added({f"SpeedBar{number}" for number in range(1, 49)} | {"PowerNeedle", "BatteryNeedle", "Dials"} | LIMIT_LINES, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("PowerNeedle", "BatteryNeedle"))

    test_only_our_own_needle_shows_the_speed = None


class Stealth(Instruments, unittest.TestCase):
    layer_at = (1289, 339)
    ours = ROOT / "build/stealth/ui"
    added = added(set(test_look.LINES) | {"BatteryNeedle", "TemperatureNeedle", "Dials", "PowerBall", "TooFastSign1"}, MARKS, full=frozenset(), without={"PowerCounter"}, full_without={"Odometer"}, beside_the_phone=at_night("BatteryNeedle", "TemperatureNeedle"))

    test_only_our_own_needle_shows_the_speed = None

    def test_the_lines_pass_behind_the_gears(self):
        for name, gears in (("daymode", ["TextViewGear"]), ("nightmode", ["TextViewGear"]), ("phonelink", ["TextView_gearDay", "TextView_gear"])):
            order = {caption: at for at, caption in enumerate(parts(screen(self.ours, name)))}
            for gear in gears:
                self.assertGreater(order[gear], max(order[line] for line in test_look.LINES), name)

    def test_the_roads_of_speed_and_power_mirror_each_other(self):
        for width, roads, power in ((1600, stealth.FULL_ROADS, stealth.FULL_POWER), (576, stealth.PANEL_ROADS, stealth.PANEL_POWER)):
            middle, *shape, _ = roads["SpeedBar"]
            self.assertEqual((width - middle, *shape), power[:-1], width)


class Carbon(Instruments, unittest.TestCase):
    layer_at = (1209, 0)
    ours = ROOT / "build/carbon/ui"
    added = added(SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS, "MoreBrakeLight1", "MoreBrakeLight2", "DistanceOnlyWhileSet"}, MARKS, full={"BrakeLight"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, "LimitStop"))
    added["phonelink"] -= {"Outside"}


class Steam(Instruments, unittest.TestCase):
    layer_at = (1297, 305)
    ours = ROOT / "build/steam/ui"
    added = added(SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS}, {"DistanceNeedle"}, full={"BatteryColumn"}, beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, "LimitStop", "DistanceNeedle"))


class ShadesOnThePanel(unittest.TestCase):
    FIRST_CLEARLY_VISIBLE = 13

    def test_black_stays_black(self):
        self.assertEqual(0, assembly.shade_on_the_panel(0))

    def test_dark_shades_become_visible(self):
        self.assertGreaterEqual(assembly.shade_on_the_panel(8), self.FIRST_CLEARLY_VISIBLE)

    def test_light_shades_stay(self):
        for shade in range(110, 256):
            self.assertAlmostEqual(shade, assembly.shade_on_the_panel(shade), delta=1)

    def test_no_two_shades_change_places(self):
        shades = [assembly.shade_on_the_panel(shade) for shade in range(256)]
        self.assertEqual(sorted(shades), shades)


class SecondPicturesForTheNight(unittest.TestCase):
    def test_a_few_shades_do_not_make_another_picture(self):
        with tempfile.TemporaryDirectory() as folder:
            pictures = [pathlib.Path(folder, f"{shade}.png") for shade in (100, 103, 140)]
            for picture in pictures:
                Image.new("RGBA", (4, 4), (int(picture.stem), 0, 0, 255)).save(picture)
            day, day_again, night = pictures
            self.assertEqual((True, False), (assembly.look_alike(day, day_again), assembly.look_alike(day, night)))


class Skeleton(Instruments, unittest.TestCase):
    layer_at = (1090, 366)
    ours = ROOT / "build/skeleton/ui"
    added = added(SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS, *WHEELS, *BRIDGES}, {"DistanceNeedle"}, full=frozenset(), without={"PowerCounter"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, *WHEELS, "LimitStop", "DistanceNeedle"))


class Station(Instruments, unittest.TestCase):
    layer_at = (1088, 302)
    ours = ROOT / "build/station/ui"
    added = added(SPEED_AND_STOPS, MARKS, full=CLOCK | {bar for bar in test_look.BARS if bar.startswith(("PowerBar", "BatteryBar"))}, beside_the_phone=at_night("SpeedNeedle", "LimitStop"))


for look in Deco, Cockpit, Tubes, Atlas, Jukebox, Chronograph, Bridge, Digital, Submarine, Bullet, Stealth, Carbon, Steam, Skeleton, Station:
    name = f"{look.__name__}Sidebar"
    globals()[name] = type(name, (test_look.Sidebar, unittest.TestCase), {"ours": look.ours, "__module__": __name__})
del look


if __name__ == "__main__":
    unittest.main()
