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
import drawing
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
GEAR_SIGNS, N = {"Ready", "Neutral"}, {"StandingInNeutral"}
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

    def test_no_needle_has_its_shadow_cut_off(self):
        """What is nearly transparent at the edge of the picture cannot be seen in the car."""
        for name in test_look.SCREENS:
            for caption, part in parts(test_look.screen(self.ours, name)).items():
                if caption.removesuffix("Night") not in NEEDLES or caption.startswith("LitStop"):
                    continue
                with Image.open(self.ours / part["pointerPic"]) as drawn:
                    seen, (width, height) = drawn.convert("RGBA").getchannel("A"), drawn.size
                    edges = [seen.crop(box).getextrema()[1] for box in ((0, 0, 1, height), (width - 1, 0, width, height), (0, 0, width, 1), (0, height - 1, width, height))]
                self.assertLess(max(edges), 13, (name, caption, edges))

    def test_the_clamp_of_the_stop_is_not_cut_off(self):
        for name in test_look.SCREENS:
            stop = parts(test_look.screen(self.ours, name)).get("LimitStop")
            if not stop:
                continue
            with Image.open(self.ours / stop["pointerPic"]) as drawn:
                left, _, right, _ = drawn.getchannel("A").point(lambda seen: 255 * (seen > 128)).getbbox()
                self.assertTrue(left > 0 and right < drawn.width, (name, left, right, drawn.width))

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

    def test_ready_and_neutral_share_one_place_and_wait_for_the_gear(self):
        for name in test_look.SCREENS:
            everything, signs = test_look.screen(self.ours, name), self.added[name] & GEAR_SIGNS
            self.assertIn(signs, (set(), GEAR_SIGNS), name)
            self.assertLessEqual(len({place_on_screen(everything, sign) for sign in signs}), 1, name)
            self.assertEqual(set(), {sign for sign in signs | self.added[name] & N if parts(everything)[sign]["visible"]}, name)

    def test_the_n_stands_where_the_speed_does(self):
        for name in test_look.SCREENS:
            if N <= self.added[name]:
                everything = test_look.screen(self.ours, name)
                self.assertEqual(place_on_screen(everything, "Speed"), place_on_screen(everything, "StandingInNeutral"), name)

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
            wanted |= self.added[name] & {"Ready"}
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
        """Only the shadow of its hand may end a little outside."""
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            left, top, width, height = place_on_screen(everything, "Distance")
            for caption in self.added[name] & IN_THE_WINDOW:
                x, y, wide, high = place_on_screen(everything, f"{caption}Window" if caption in test_look.SLIDERS else caption)
                room = 3 if caption == "DistanceNeedle" else 0
                self.assertTrue(left - room <= x and top - room <= y and x + wide <= left + width + room and y + high <= top + height + room, (name, caption))

    limit_within = 62

    def test_the_limit_stands_right_beside_the_speed_with_its_number_in_the_middle(self):
        for name in test_look.SCREENS:
            everything = test_look.screen(self.ours, name)
            limit, number, speed = (place_on_screen(everything, caption) for caption in ("TextView_LimitSpeed", "SpeedLimit", "Speed"))
            self.assertLess(max(max(limit[side] - speed[side] - speed[side + 2], speed[side] - limit[side] - limit[side + 2]) for side in (0, 1)), max(self.limit_within, speed[3] * .4), name)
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
        """Looks without a needle for the speed have none, and neither has one whose dial has a lamp for that."""
        for name in test_look.SCREENS:
            self.assertEqual("SpeedNeedle" in self.added[name] and "TooFastSign1" not in self.added[name], "LimitStop" in self.added[name])
            if "LimitStop" not in self.added[name]:
                continue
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
    # The counters that turn nevertheless, because they stand on drums.
    turning = frozenset()

    def test_every_number_fades(self):
        for name, captions in self.added.items():
            found = parts(test_look.screen(self.ours, name))
            for counter in captions & test_look.COUNTERS.keys():
                self.assertEqual(counter not in self.turning, any(caption.endswith("Second") for caption in parts(found[counter])), (name, counter))

    def test_the_red_numbers_have_the_shape_of_the_usual_ones(self):
        opaque = lambda path: {at for at, strength in enumerate(Image.open(path).convert("RGBA").getchannel("A").getdata()) if strength > 250}
        for name in test_look.SCREENS if "Speed" not in self.turning else ():
            found = parts(screen(self.ours, name))
            usual, red = (next(part["backgroundPic"] for caption, part in parts(found[counter]).items() if "0123" in part.get("backgroundPic", "")) for counter in ("Speed", "LitSpeed"))
            usual, red = opaque(self.ours / usual), opaque(self.ours / red)
            self.assertLessEqual(len(usual - red), .05 * len(usual), name)


class CarOverTheSpeed:
    """A look whose car takes the place of the speed while something is open."""
    def test_nothing_covers_anything_else(self):
        """The car covers the speed on purpose, so it is left out here."""
        everywhere = self.added
        self.added = {name: captions - {"DoorCar"} - ({"Distance"} if "DistanceOverTheSpeed" in captions else set()) for name, captions in everywhere.items()}
        super().test_nothing_covers_anything_else()

    def test_the_distance_hides_the_speed_as_an_open_door_does(self):
        for name in test_look.SCREENS:
            everything = screen(self.ours, name)
            if "DistanceOverTheSpeed" not in self.added[name]:
                continue
            order = list(parts(everything))
            self.assertEqual(place_on_screen(everything, "DoorCar"), place_on_screen(everything, "Distance"), name)
            self.assertLess(max(order.index(below) for below in ("Speed", "LitSpeed", "TooFastSign1", "StandingInNeutral")), order.index("Distance"), name)
            self.assertLess(max(order.index(part) for part in {"Distance", "DistanceNumber", *MARKS}), order.index("DoorCar"), name)
            with Image.open(self.ours / parts(everything)["Distance"]["backgroundPic"]) as drawn:
                self.assertEqual(255, drawn.convert("RGBA").getchannel("A").getextrema()[0], name)

    def test_an_open_door_hides_the_speed_and_nothing_else(self):
        """The car comes with its own piece of the background, so that nothing of the speed shows through."""
        for name in test_look.SCREENS:
            everything = screen(self.ours, name)
            order = list(parts(everything))
            car = place_on_screen(everything, "DoorCar")
            for below in {"Speed", "LitSpeed", "TooFastSign1"} & set(order):
                left, top, width, height = place_on_screen(everything, below)
                self.assertTrue(car[0] <= left and car[1] <= top and left + width <= car[0] + car[2] and top + height <= car[1] + car[3], (name, below))
                self.assertGreater(order.index("DoorCar"), order.index(below), (name, below))
            for door in OWN_DOOR_PARTS.keys() - {"DoorCar"}:
                self.assertGreater(order.index(door), order.index("DoorCar"), (name, door))
            for beside in {"TextView_LimitSpeed", "TripCounter", "Clock", "Odometer"} & self.added[name] | {"TextView_LimitSpeed"}:
                self.assertTrue(apart(car, place_on_screen(everything, beside)), (name, beside))
            with Image.open(self.ours / parts(everything)["DoorCar"]["backgroundPic"]) as drawn:
                self.assertEqual(255, drawn.convert("RGBA").getchannel("A").getextrema()[0], name)


# Above 140 km/h two bars of the helper share a column, and only the second of them is there.
SHARED_COLUMNS = {f"SpeedBar{number}" for number in range(29, 49, 2)}


class LongSpeedScale(unittest.TestCase):
    def test_every_column_has_one_bar_and_above_140_each_stands_for_twice_as_much(self):
        columns = drawing.speed_columns(48)
        self.assertEqual(list(range(drawing.SPEED_COLUMNS)), [column for column in columns if column is not None])
        self.assertEqual([*range(28), None, 28, None, 29], columns[:32])
        self.assertEqual([28, 28.5, 29, 38], [drawing.column_at(speed) for speed in (140, 145, 150, 240)])


SPEED_AND_STOPS = {"SpeedNeedle", "Dials"} | STOPS
SMALL_DIALS, HANDS = ("PowerNeedle", "BatteryNeedle", "TemperatureNeedle"), ("HourHand", "MinuteHand")
WHEELS = "PowerWheel1", "PowerWheel2", "SpeedWheel1", "SpeedWheel2", *test_look.DISTANCE_WHEELS
BRIDGES = "WheelBridge1", "WheelBridge2"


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
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle", "BatteryPictures"}, MARKS, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle"))


class Jukebox(Instruments, unittest.TestCase):
    layer_at = (1372, 357)
    ours = ROOT / "build/jukebox/ui"
    added = added(SPEED_AND_STOPS | {"UsingColumn", "RisingCharge", "BatteryColumn", "Neon1", "Neon2"}, MARKS, full=CLOCK | GEAR_SIGNS, beside_the_phone=at_night("SpeedNeedle", "LimitStop"))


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
    layer_at = (1156, 0)
    ours = ROOT / "build/digital/ui"
    added = added(N | test_look.BARS.keys() - SHARED_COLUMNS | LIMIT_LINES, MARKS, full={"Clock", "BrakeLight"})

    test_only_our_own_needle_shows_the_speed = None
    # The distance is a scale among others here, much taller than the block of the doors.
    test_the_doors_stand_beside_the_distance = None


class Amber(Fading, Instruments, unittest.TestCase):
    layer_at = (1274, 337)
    ours = ROOT / "build/amber/ui"
    added = added(N | GEAR_SIGNS | test_look.BARS.keys() - SHARED_COLUMNS | LIMIT_LINES, MARKS)

    test_only_our_own_needle_shows_the_speed = None
    test_the_doors_stand_beside_the_distance = None


class Tourer(Fading, Instruments, unittest.TestCase):
    layer_at = (922, 0)
    ours = ROOT / "build/tourer/ui"
    added = added(N | SPEED_AND_STOPS | {"PowerNeedle"} | {bar for bar in test_look.BARS if bar.startswith(("TemperatureBar", "BatteryBar"))}, MARKS, full=CLOCK | {"BrakeLight"}, without={"PowerCounter"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "LimitStop"))


class Bronze(CarOverTheSpeed, Fading, Instruments, unittest.TestCase):
    # The limit has a plate of its own below the screen, under the total and the trip.
    limit_within = 95
    layer_at = (1376, 358)
    ours = ROOT / "build/bronze/ui"
    added = added(N | SPEED_AND_STOPS | {*SMALL_DIALS, "RangeNeedle", "PowerWheel1", "SpeedWheel1", "DoorsOverTheSpeed"}, {"DistanceNeedle"}, without={"DoorsStay", "PowerCounter", "Battery", "Outside", "RangeCounter"},
                  beside_the_phone=at_night("SpeedNeedle", *SMALL_DIALS, "RangeNeedle", "LimitStop", "DistanceNeedle", "PowerWheel1", "SpeedWheel1"))

    test_the_doors_stand_beside_the_distance = None

    def test_nothing_crosses_the_openings_of_the_small_wheels(self):
        for name in ("daymode", "nightmode"):
            screen = test_look.screen(self.ours, name)
            with Image.open(self.ours / screen["backgroundPic"]) as picture:
                background = picture.convert("L")
            for wheel in ("PowerWheel1", "SpeedWheel1"):
                place = parts(screen)[wheel]["position"]
                rim = place["width"] // 5
                opening = place["left"] + rim, place["top"] + rim, place["left"] + place["width"] - rim, place["top"] + place["height"] - rim
                self.assertLess(background.crop(opening).getextrema()[1], 90, f"{name}: {wheel}")


class Turbine(Fading, Instruments, unittest.TestCase):
    layer_at = (1372, 0)
    ours = ROOT / "build/turbine/ui"
    added = added(N | GEAR_SIGNS | SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"} | {bar for bar in test_look.BARS if bar.startswith("SpeedBar")}, MARKS, full={"Clock", "BrakeLight"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Floating(Fading, Instruments, unittest.TestCase):
    layer_at = (1003, 379)
    ours = ROOT / "build/floating/ui"
    added = added(N | SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS, "RangeNeedle", "LightNeedle"}, {"DistanceNeedle"}, full=frozenset(), without={"PowerCounter", "Outside", "RangeCounter"}, full_without={"Battery"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, "RangeNeedle", "LightNeedle", "LimitStop", "DistanceNeedle"))

    test_the_doors_stand_beside_the_distance = None


class Steel(Fading, Instruments, unittest.TestCase):
    layer_at = (941, 207)
    ours = ROOT / "build/steel/ui"
    added = added(N | SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, {"DistanceNeedle"}, without={"PowerCounter", "Battery"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop", "DistanceNeedle"))

    test_the_doors_stand_beside_the_distance = None

    def test_the_hands_on_the_right_turn_to_the_left(self):
        for name in test_look.SCREENS:
            words = parts(test_look.screen(self.ours, name))["Dials"]["text"].split()
            degrees = {words[at]: float(words[at + 3]) for at in range(0, len(words), 4)}
            self.assertTrue(degrees["speed"] < 0 < degrees["power"] and degrees["distance"] < 0 < degrees["battery"], name)


class Submarine(Instruments, unittest.TestCase):
    layer_at = (1376, 332)
    ours = ROOT / "build/submarine/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, ECHOES | {"RadarBeam"}, full=frozenset(), beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop", "RadarBeam"))


class Bullet(Instruments, unittest.TestCase):
    layer_at = (1196, 300)
    ours = ROOT / "build/bullet/ui"
    added = added({f"SpeedBar{number}" for number in range(1, 49)} - SHARED_COLUMNS | {"PowerNeedle", "BatteryNeedle", "Dials"} | LIMIT_LINES, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("PowerNeedle", "BatteryNeedle"))

    test_only_our_own_needle_shows_the_speed = None


class Stealth(CarOverTheSpeed, Fading, Instruments, unittest.TestCase):
    layer_at = (1135, 0)
    ours = ROOT / "build/stealth/ui"
    added = added(set(test_look.LINES) | {"BatteryNeedle", "RangeNeedle", "TemperatureNeedle", "LightNeedle", "LightCounter", "Dials", "PowerTape", "TooFastSign1", "Clock", "Time", "DoorsOverTheSpeed", "DistanceOverTheSpeed", "DistanceOnlyWhileSet"} | GEAR_SIGNS | N,
                  MARKS | {"DistanceNumber"}, full={"BrakeLight"}, without={"DoorsStay"}, full_without={"Odometer"}, beside_the_phone=at_night("BatteryNeedle", "RangeNeedle", "TemperatureNeedle", "LightNeedle"))

    test_only_our_own_needle_shows_the_speed = None
    test_the_doors_stand_beside_the_distance = None

    def test_the_windows_of_the_lamps_run_on_under_the_one_of_the_speed(self):
        """Where they end beside it, a gap shows between two edges that are not parallel."""
        for screen_name, lamps in (("full", stealth.WIDE_LAMPS), ("panel", stealth.PANEL_LAMPS)):
            speed = stealth.MIDDLE[screen_name]
            for x, y in lamps[2:]:
                with self.subTest(screen=screen_name, corner=(x, y)):
                    self.assertTrue(all((bx - ax) * (y - ay) - (by - ay) * (x - ax) > 0 for (ax, ay), (bx, by) in zip(speed, speed[1:] + speed[:1])))

    def test_the_lines_pass_behind_the_gears_and_the_ring(self):
        for name, gears in (("daymode", ["TextViewGear"]), ("nightmode", ["TextViewGear"]), ("phonelink", ["TextView_gearDay", "TextView_gear"])):
            order = {caption: at for at, caption in enumerate(parts(screen(self.ours, name)))}
            for above in (*gears, "PowerTapeWindow"):
                self.assertGreater(order[above], max(order[line] for line in test_look.LINES), (name, above))

    def test_the_towers_of_speed_and_power_mirror_each_other(self):
        for width, form in ((1600, "full"), (576, "panel")):
            speed, power = stealth.SPEED_TOWERS[form], stealth.POWER_TOWERS[form]
            self.assertEqual((width - speed.middle, speed.foot, speed.top, speed.wide, speed.narrow), (power.middle, power.foot, power.top, power.wide, power.narrow))

    def test_the_line_and_the_numbers_of_the_power_show_the_same(self):
        """At the highest number the strip lies at its beginning, so half a window above that number has to be there. The lines go as far as the scale."""
        for name in test_look.SCREENS:
            found = parts(screen(self.ours, name))
            window, tape = found["PowerTapeWindow"]["position"], parts(found["PowerTapeWindow"])["PowerTape"]["position"]
            self.assertEqual((window["width"], 2 * window["height"]), (tape["width"], tape["height"]), name)
            middles = [found[f"PowerLine{number}"]["position"]["top"] + found[f"PowerLine{number}"]["position"]["height"] / 2 for number in (1, 17, 33)]
            self.assertEqual([window["top"] + window["height"], window["top"] + window["height"] / 2, window["top"]], middles, name)


class Carbon(Fading, Instruments, unittest.TestCase):
    layer_at = (1209, 0)
    ours = ROOT / "build/carbon/ui"
    added = added(N | {"SpeedNeedle", "Dials", "TooFastSign1", *SMALL_DIALS, "LightNeedle", "MoreBrakeLight1", "MoreBrakeLight2", "BatteryLow", "Frost", "MuchPower", "DistanceOnlyWhileSet", "Clock"}, MARKS, full={"BrakeLight"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, "LightNeedle"))
    added["phonelink"] -= {"Outside", "Battery"}


class Steam(Instruments, unittest.TestCase):
    layer_at = (1297, 305)
    ours = ROOT / "build/steam/ui"
    added = added(SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS}, {"DistanceNeedle"}, full={"BatteryColumn"}, beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, "LimitStop", "DistanceNeedle"))


class Boulevard(Instruments, unittest.TestCase):
    layer_at = (943, 350)
    ours = ROOT / "build/boulevard/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, {"DistanceNeedle"}, full={"TemperatureNeedle", *HANDS}, full_without={"Outside"},
                  beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop", "DistanceNeedle"))


class Dome(Instruments, unittest.TestCase):
    layer_at = (1072, 354)
    ours = ROOT / "build/dome/ui"
    added = added({"SpeedNeedle", "Dials", "TooFastSign1", "PowerNeedle", "BatteryNeedle"} | LIMIT_LINES, MARKS, full={"TemperatureNeedle", *HANDS}, full_without={"Outside"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle"))


class Drum(Instruments, unittest.TestCase):
    layer_at = (950, 0)
    ours = ROOT / "build/drum/ui"
    added = added({"SpeedTape", "PowerTape", "BatteryTape", "TooFastSign1"}, MARKS, full=CLOCK | {"BrakeLight"})

    test_only_our_own_needle_shows_the_speed = None


class HiFi(Fading, Instruments, unittest.TestCase):
    layer_at = (1106, 319)
    ours = ROOT / "build/hifi/ui"
    turning = {"Odometer", "TripCounter"}
    added = added({"SpeedNeedle", "Dials", "TooFastSign1", "PowerNeedle", "BatteryNeedle"} | LIMIT_LINES, MARKS, full={"TemperatureNeedle", *HANDS}, full_without={"Outside"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle"))


class Control(Instruments, unittest.TestCase):
    # The limit is a round sign of its own beside the speed, as large as the dial of the power.
    limit_within = 176
    layer_at = (1369, 323)
    ours = ROOT / "build/control/ui"
    added = added(GEAR_SIGNS | {"SpeedNeedle", "PowerNeedle", "Dials", "TooFastSign1", "Running", "Reverse", "RollingWheel"} | LIMIT_LINES | {bar for bar in test_look.BARS if bar.startswith("BatteryBar")} | {f"PowerBar{number}" for number in range(7, 11)}, set(), full=CLOCK | {"DistanceTape", "DistanceNumber", "BatteryColumn", "RangeColumn", "TemperatureColumn", "PowerBar6", "PowerBar11"},
                  beside_the_phone={"DistancePulse"} | at_night("SpeedNeedle", "PowerNeedle"))

    # The distance is a tall meter among others.
    test_the_doors_stand_beside_the_distance = None

    # Each state has a lit sign of its own here.
    test_ready_and_neutral_share_one_place_and_wait_for_the_gear = None

    def test_every_state_waits_for_the_gear(self):
        for name in test_look.SCREENS:
            everything = test_look.parts(test_look.screen(self.ours, name))
            self.assertEqual({sign: False for sign in ("Ready", "Running", "Neutral", "Reverse")}, {sign: everything[sign]["visible"] for sign in ("Ready", "Running", "Neutral", "Reverse")}, name)


class Airship(Instruments, unittest.TestCase):
    limit_within = 115
    layer_at = (899, 160)
    ours = ROOT / "build/airship/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle"} | {bar for bar in test_look.BARS if bar.startswith("BatteryBar")}, MARKS, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "LimitStop"))


class Tram(Instruments, unittest.TestCase):
    # The limit is a sign of its own above the crank.
    limit_within = 200
    layer_at = (1089, 292)
    ours = ROOT / "build/tram/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, full={"TemperatureNeedle", *HANDS}, full_without={"Outside"}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Speedboat(Instruments, unittest.TestCase):
    layer_at = (1111, 345)
    ours = ROOT / "build/speedboat/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Rally(Instruments, unittest.TestCase):
    # The limit stands between the dial of the battery and the warnings.
    limit_within = 200
    layer_at = (1006, 338)
    ours = ROOT / "build/rally/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))

    # The lamps for the distance are a row, and every door has a switch below its lamp.
    test_the_doors_stand_beside_the_distance = None

    def test_every_light_has_its_switch_below_it(self):
        """Lamp and switch are one picture, so that both change together."""
        for name in test_look.SCREENS:
            found = parts(screen(self.ours, name))
            for light in ("TextView_nearLight", "TextView_sideLight", "TextView_farLight", "TextView_rearFogLight"):
                place = found[light]["position"]
                self.assertGreater(place["height"], 1.5 * place["width"], (name, light))


class Bead(Instruments, unittest.TestCase):
    layer_at = (1058, 360)
    ours = ROOT / "build/bead/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Cupola(Instruments, unittest.TestCase):
    layer_at = (1042, 350)
    ours = ROOT / "build/cupola/ui"
    added = added({"Dials", "SpeedNeedle", "PowerNeedle", "BatteryNeedle", "TooFastSign1"} | LIMIT_LINES, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle"), full_without={"Outside"})


class RoseGold(Instruments, unittest.TestCase):
    layer_at = (968, 346)
    ours = ROOT / "build/rosegold/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"}, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))


class Column(Instruments, unittest.TestCase):
    layer_at = (1074, 356)
    ours = ROOT / "build/column/ui"
    added = added({"Dials", "SpeedColumn", "UsingColumn", "ChargingColumn", "BatteryColumn", "TooFastSign1"} | LIMIT_LINES, MARKS, full={"RangeColumn", "DistanceNumber", "TemperatureNeedle", "Ready", "Neutral", *HANDS}, full_without={"Outside"})

    # The distance is a tall column on one screen and a row of bars on the other.
    test_the_doors_stand_beside_the_distance = None
    test_only_our_own_needle_shows_the_speed = None


class Redline(Fading, Instruments, unittest.TestCase):
    # The limit stands above the hub, and the speed in the display below it.
    limit_within = 150
    layer_at = (978, 339)
    ours = ROOT / "build/redline/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle"} | N, MARKS, full={"TemperatureNeedle", *HANDS}, beside_the_phone=CLOCK | {"Time"} | at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "LimitStop"))

    # The distance is a row of bars in the display.
    test_the_doors_stand_beside_the_distance = None


class Glass(Fading, Instruments, unittest.TestCase):
    layer_at = (1035, 361)
    ours = ROOT / "build/glass/ui"

    # The distance is a scale in the foot of the dome.
    test_the_doors_stand_beside_the_distance = None

    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryNeedle", "TemperatureNeedle"} | {bar for bar in test_look.BARS if bar.startswith("BatteryBar") or bar in {f"TemperatureBar{at}" for at in range(5, 17)}} | N, MARKS, beside_the_phone=CLOCK | {"Time"} | at_night("SpeedNeedle", "PowerNeedle", "BatteryNeedle", "TemperatureNeedle", "LimitStop"))


class Lights(Fading, Instruments, unittest.TestCase):
    layer_at = (1103, 338)
    ours = ROOT / "build/lights/ui"
    added = added(N | {bar for bar in test_look.BARS if not bar.startswith("TemperatureBar")} - SHARED_COLUMNS | LIMIT_LINES, MARKS)

    test_only_our_own_needle_shows_the_speed = None


class Road(Fading, Instruments, unittest.TestCase):
    turning = frozenset({"TripCounter", "Odometer"})
    layer_at = (1136, 344)
    ours = ROOT / "build/road/ui"
    added = added({bar for bar in test_look.BARS if bar.startswith(("PowerBar", "BatteryBar"))} | {"TooFastSign1"} | N, MARKS, beside_the_phone=CLOCK | {"Time"})

    # The distance lies on the road ahead of the car whose doors open.
    test_the_doors_stand_beside_the_distance = None

    test_only_our_own_needle_shows_the_speed = None


class Jet(Fading, Instruments, unittest.TestCase):
    turning = frozenset({"TripCounter", "Odometer"})
    layer_at = (1368, 0)
    ours = ROOT / "build/jet/ui"
    added = added({"SpeedColumn", "UsingColumn", "ChargingColumn", "TooFastSign1"} | {bar for bar in test_look.BARS if bar.startswith("BatteryBar")} | LIMIT_LINES | N, MARKS, full=CLOCK | {"BrakeLight"})

    # The distance is a row of keys, and the car whose doors open stands on the screen.
    test_the_doors_stand_beside_the_distance = None

    test_only_our_own_needle_shows_the_speed = None


class PictureTubes(Fading, Instruments, unittest.TestCase):
    turning = frozenset({"Odometer"})
    layer_at = (1187, 350)
    ours = ROOT / "build/crt/ui"
    added = added({bar for bar in test_look.BARS if not bar.startswith("TemperatureBar")} | LIMIT_LINES | {"TooFastSign1"} | N, MARKS, beside_the_phone=CLOCK | {"Time"})

    test_only_our_own_needle_shows_the_speed = None


class RedGlass(Fading, Instruments, unittest.TestCase):
    layer_at = (1134, 338)
    ours = ROOT / "build/diodes/ui"
    added = added({bar for bar in test_look.BARS if not bar.startswith("TemperatureBar")} | LIMIT_LINES | {"TooFastSign1"} | N, MARKS, full=CLOCK | {"DistanceNumber", "Ready", "Neutral"} | {bar for bar in test_look.BARS if bar.startswith("TemperatureBar")})

    # The distance stands in a row of the glass, and the doors in another one.
    test_the_doors_stand_beside_the_distance = None

    test_only_our_own_needle_shows_the_speed = None


class Grid(Fading, Instruments, unittest.TestCase):
    layer_at = (1027, 297)
    ours = ROOT / "build/grid/ui"
    added = added({bar for bar in test_look.BARS if not bar.startswith("TemperatureBar")} - SHARED_COLUMNS | LIMIT_LINES | N, MARKS, full=CLOCK | {"Ready", "Neutral"}, beside_the_phone=CLOCK | {"Time"})

    test_only_our_own_needle_shows_the_speed = None


class Lacquer(Fading, Instruments, unittest.TestCase):
    layer_at = (1095, 347)
    ours = ROOT / "build/lacquer/ui"
    added = added({bar for bar in test_look.BARS if not bar.startswith("TemperatureBar")} | LIMIT_LINES | N, MARKS, beside_the_phone=CLOCK | {"Time"})

    # The distance is a row of geese, and the doors are a blossom.
    test_the_doors_stand_beside_the_distance = None

    test_only_our_own_needle_shows_the_speed = None


class Capsule(Instruments, unittest.TestCase):
    layer_at = (1150, 323)
    ours = ROOT / "build/capsule/ui"
    added = added(SPEED_AND_STOPS | {"PowerNeedle", "BatteryPictures"}, MARKS, full={"TemperatureNeedle", "Ready", "Neutral", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "PowerNeedle", "LimitStop"), full_without={"Outside"})

    # Both are lit windows on boards of their own.
    test_the_doors_stand_beside_the_distance = None


class Buggy(Instruments, unittest.TestCase):
    layer_at = (1339, 175)
    ours = ROOT / "build/buggy/ui"
    added = added(SPEED_AND_STOPS | {"PowerBall", "BatteryColumn", "RangeColumn", "DistanceTape"}, set(), full={"DistanceNumber", "TemperatureNeedle", *HANDS}, beside_the_phone=at_night("SpeedNeedle", "LimitStop"), full_without={"Outside"})

    # The distance is one scale of a pair of meters, and the doors are a row of breakers.
    test_the_doors_stand_beside_the_distance = None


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

    def test_the_colour_of_what_nobody_sees_does_not_count(self):
        with tempfile.TemporaryDirectory() as folder:
            pictures = [pathlib.Path(folder, f"{name}.png") for name in "ab"]
            for picture, colour in zip(pictures, ((255, 40, 0, 2), (0, 0, 0, 4))):
                Image.new("RGBA", (4, 4), colour).save(picture)
            self.assertTrue(assembly.look_alike(*pictures))


class Skeleton(Instruments, unittest.TestCase):
    layer_at = (1090, 366)
    ours = ROOT / "build/skeleton/ui"
    added = added(N | SPEED_AND_STOPS | {*SMALL_DIALS, *HANDS, *WHEELS, *BRIDGES}, {"DistanceNeedle"}, full=frozenset(), without={"PowerCounter"},
                  beside_the_phone={"Time"} | at_night("SpeedNeedle", *SMALL_DIALS, *HANDS, *WHEELS, "LimitStop", "DistanceNeedle"))


class Station(Instruments, unittest.TestCase):
    layer_at = (1088, 302)
    ours = ROOT / "build/station/ui"
    added = added(SPEED_AND_STOPS, MARKS, full=CLOCK | {bar for bar in test_look.BARS if bar.startswith(("PowerBar", "BatteryBar"))}, beside_the_phone=at_night("SpeedNeedle", "LimitStop"))


for look in Deco, Cockpit, Tubes, Atlas, Jukebox, Chronograph, Bridge, Digital, Amber, Tourer, Bronze, Turbine, Floating, Steel, Submarine, Bullet, Stealth, Carbon, Steam, Skeleton, Station, Boulevard, Dome, Drum, HiFi, Control, Airship, Tram, Speedboat, Rally, Bead, RoseGold, Column, Redline, Glass, Lights, Road, Lacquer, Capsule, Buggy:
    name = f"{look.__name__}Sidebar"
    globals()[name] = type(name, (test_look.Sidebar, unittest.TestCase), {"ours": look.ours, "__module__": __name__})
del look


if __name__ == "__main__":
    unittest.main()
