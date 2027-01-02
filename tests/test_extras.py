import copy
import ctypes
import pathlib
import struct
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "designs"))

from too_fast import HIGHEST_STOP

LIBRARY = ROOT / "build" / "extras.dll"
TRIP, TIME, TEMPERATURE, POWER, CHARGING, ROAD, HORIZON = range(50101, 50108)
DOOR_CAR, BRAKE_LIGHT, SECOND_COLOUR, THIRD_COLOUR = range(50110, 50114)
DIALS, HORIZON_BALL, USING_COLUMN, CHARGING_COLUMN, BATTERY_COLUMN, DISTANCE_TAPE, DISTANCE_PULSE, PHOSPHOR, BATTERY_PICTURES, POWER_BALL, RISING_CHARGE, POWER_TAPE = range(50121, 50133)
FIRST_SLIDER_WINDOW = 110131
SPEED_NEEDLE, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE, HOUR_HAND, MINUTE_HAND, RADAR_BEAM, LIMIT_STOP, LIT_STOP, DISTANCE_NEEDLE, FIRST_POWER_WHEEL, SECOND_POWER_WHEEL, FIRST_SPEED_WHEEL, SECOND_SPEED_WHEEL, RANGE_NEEDLE = range(90101, 90116)
WHEEL_BRIDGE, DISTANCE_ONLY_WHILE_SET, SECOND_BRAKE_LIGHT, THIRD_BRAKE_LIGHT = range(50114, 50118)
MAKERS_OWN = 50001
LEFT_FRONT_DOOR, TRUNK = 50035, 50040
OWN_LEFT_FRONT, OWN_RIGHT_FRONT, OWN_LEFT_BACK, OWN_RIGHT_BACK, OWN_TRUNK, OWN_HOOD, DISTANCE = range(50141, 50148)
DISTANCE_MARKS, DISTANCE_ECHOES = range(50151, 50158), range(50191, 50198)
SPEED_LINES, LIMIT_LINES, POWER_LINES = range(50621, 50670), range(50801, 50832), range(50861, 50894)
TOO_FAST = 50118
DISTANCE_WHEELS = range(90141, 90144)
SMALL_DIAL_BRIDGE = 50119
READY, NEUTRAL_SIGN, STANDING_IN_NEUTRAL, RUNNING, REVERSING, SPEED_WINDOW = 50120, 50149, 50150, 50158, 50159, 110115
BATTERY_LOW, FROST, MUCH_POWER = 50134, 50135, 50136
SPEED_TAPE, BATTERY_TAPE, TEMPERATURE_COLUMN, RANGE_COLUMN, SPEED_COLUMN = 50133, 50137, 50138, 50139, 50140
ROLLING_WHEEL = 90117
LIGHT_NEEDLE, LIGHT_COUNTER, LIGHT_WINDOW = 90116, range(50294, 50297), 110122
DISTANCE_OVER_THE_SPEED = 50100
FLAT_TIRE, FLAT_TIRE_LAMP, LIMIT_TO_THE_SPEED, LOW_TIRE, TAKE_A_BREAK, POWER_FLAG, POWER_RAIL, LIMIT_TO_THE_END, TIRE_COLUMN, LOW_BATTERY_COLUMN, FROST_COLUMN, LOW_TIRE_LAMP = range(50160, 50172)
TIRE_NEEDLE, TIRE_COUNTER, TIRE_WINDOW = 90118, (50297, 50298), 110125
LIT_BATTERY, LIT_OUTSIDE, LIT_BATTERY_WINDOW, LIT_OUTSIDE_WINDOW = range(50611, 50614), range(50616, 50619), 110123, 110124
POWER_COUNTER, LIT_POWER, LIT_POWER_WINDOW = range(50281, 50284), range(50604, 50607), 110126
POWER_STEPS, LOW_BATTERY_BARS, FROST_BARS, TIRE_BARS = range(50901, 50949), range(50951, 50954), range(50961, 50977), range(50981, 50991)
BATTERY, OUTSIDE, POWER_WINDOW = range(50251, 50254), range(50261, 50264), 110119
SPEED_BARS, POWER_BARS, BATTERY_BARS, TEMPERATURE_BARS = range(50501, 50549), range(50561, 50577), range(50581, 50596), range(50841, 50857)
DISTANCE_NUMBER, NUMBER_WINDOW = 50291, 110120
NIGHT_PICTURES, DOORS_STAY, DOORS_OVER_THE_SPEED, NIGHT_NEEDLES = 50108, 50109, 50148, 20
MAKERS_LIMIT_SIGN, LIMIT_WINDOW = 50038, 110118
LEFT_FRONT_IS_OPEN, TRUNK_IS_OPEN = 0x80, 0x08
BRAKING = 0x04
OTHER_LAMPS = 0xFF - BRAKING
PARK, REVERSE, NEUTRAL, DRIVE = 1, 2, 3, 4
P = ctypes.c_void_p


class Place(ctypes.Structure):
    _fields_ = [(name, ctypes.c_int) for name in ("left", "top", "width", "height")]


class MakerString(ctypes.Structure):
    _fields_ = [("text", ctypes.c_char_p), ("size", ctypes.c_size_t), ("short_text", ctypes.c_char * 16)]


SHOW = ctypes.CFUNCTYPE(None, P, P)


class Maker(ctypes.Structure):
    _fields_ = [("find_part", ctypes.CFUNCTYPE(P, P, ctypes.c_int)), ("set_visible", ctypes.CFUNCTYPE(None, P, ctypes.c_bool)),
                ("set_alpha", ctypes.CFUNCTYPE(None, P, ctypes.c_uint8)),
                ("set_place", ctypes.CFUNCTYPE(None, P, ctypes.POINTER(Place))), ("get_place", ctypes.CFUNCTYPE(P, P)),
                ("prepare_values", ctypes.CFUNCTYPE(None, P)),
                ("show_distance", ctypes.CFUNCTYPE(None, P, ctypes.POINTER(MakerString), P)),
                ("show_temperature", SHOW), ("show_time", SHOW),
                ("turn_needle", ctypes.CFUNCTYPE(None, P, ctypes.c_float)), ("set_text", ctypes.CFUNCTYPE(None, P, ctypes.c_char_p)),
                ("get_text", ctypes.CFUNCTYPE(P, P)), ("is_visible", ctypes.CFUNCTYPE(ctypes.c_bool, P)),
                ("set_picture", ctypes.CFUNCTYPE(None, P, ctypes.c_char_p))]


SHOW_TIRE = ctypes.CFUNCTYPE(ctypes.c_int, P, P, P, P)


def build(library):
    library.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared",
                    "-o", str(library), *(str(ROOT / "helper" / source) for source in ("extras.c", "wheels.c", "night.c"))], check=True)


def setUpModule():
    build(LIBRARY)


class Helper:
    """The maker's parts are stand-ins here, each known by its id."""
    built = LIBRARY

    def setUp(self):
        self.library = ctypes.CDLL(str(self.built))
        self.library.find_extras.restype = ctypes.c_bool
        self.library.extras_size.restype = ctypes.c_size_t
        self.places = {POWER: Place(200, 60, 300, 8), CHARGING: Place(20, 60, 180, 8)}
        self.seconds = 100.0
        self.moves = 0
        self.written = MakerString(b"", 0)

    def open(self, *parts):
        self.visible = dict.fromkeys(parts, False)
        self.alpha, self.shown, self.angle, self.picture, self.turned = {}, {}, {}, {}, []
        value = lambda values, offset, form: struct.unpack(form, ctypes.string_at(values + offset, struct.calcsize(form)))[0]
        self.maker = Maker(*(kind(call) for (_, kind), call in zip(Maker._fields_, (
            lambda screen, part: part if part in self.visible else None,
            self.visible.__setitem__,
            self.alpha.__setitem__,
            self.move,
            lambda part: ctypes.addressof(self.places.setdefault(part, Place())),
            lambda values: None,
            lambda values, which, part: self.shown.__setitem__(part, (which[0].text.decode(), which[0].size, value(values, 0x34, "<i"))),
            lambda values, part: self.shown.__setitem__(part, value(values, 0x28, "<b")),
            lambda values, part: self.shown.__setitem__(part, "time"),
            self.turn,
            lambda part, text: self.shown.__setitem__(part, text.decode()),
            lambda part: ctypes.addressof(self.written),
            lambda part: self.visible[part],
            lambda part, path: self.picture.__setitem__(part, path.decode()),
        ))))
        self.extras = ctypes.create_string_buffer(self.library.extras_size() + 8)
        self.at = P(ctypes.addressof(self.extras) + -ctypes.addressof(self.extras) % 8)
        return self.library.find_extras(self.at, ctypes.byref(self.maker), P(1))

    def light(self, night):
        self.library.change_light(self.at, ctypes.byref(self.maker), P(1), night)

    def move(self, part, place):
        self.moves += 1
        self.places[part] = Place(*(getattr(place[0], name) for name, _ in Place._fields_))

    def turn(self, part, angle):
        self.angle[part] = round(angle, 1)
        self.turned.append(part)

    def car(self, gear=DRIVE, power=0, trip=0, temperature=0, new=1, after=0.1, speed=0, battery=0, left=0, miles=0, doors=0, odometer=0, limit=0, distance=0, lamps=0, brightness=0, tires=(0, 0, 0, 0)):
        self.seconds += after
        car = bytearray(160)
        car[0] = new
        car[0x41] = battery
        car[0x30] = doors
        car[0x18] = lamps
        car[0x31] = brightness
        for offset, number in ((0x08, speed), (0x14, power), (0x1C, gear), (0x24, left), (0x28, trip), (0x2C, odometer), (0x3C, miles), (0x34, limit), (0x48, distance)):
            struct.pack_into("<i", car, offset, number)
        struct.pack_into("<b", car, 0x5C, temperature)
        struct.pack_into("<4i", car, 0x6C, *tires)
        self.library.show_extras(self.at, ctypes.byref(self.maker), bytes(car), ctypes.c_double(self.seconds))


class Extras(Helper, unittest.TestCase):
    def bar(self, part):
        return (self.places[part].left, self.places[part].width) if self.visible[part] else None

    def test_a_screen_without_our_parts_is_left_alone(self):
        self.assertFalse(self.open(MAKERS_OWN))

    def test_trip_temperature_and_time_are_shown_at_once(self):
        self.assertTrue(self.open(TRIP, TIME, TEMPERATURE))
        self.car(trip=12, temperature=-7)
        self.assertEqual({TRIP: ("单程", 6, 12), TEMPERATURE: -7, TIME: "time"}, self.shown)

    def test_a_tire_warning_reaches_the_interface(self):
        """The interface shows its tire page on a warning, in place of open doors."""
        self.open(TRIP)
        self.written = MakerString(b"3.0Bar", 6)
        for warning in (0, 1):
            answer = self.library.show_tire(ctypes.byref(self.maker), SHOW_TIRE(lambda *_: warning), None, None, None, P(TRIP))
            self.assertEqual((warning, "3.0 bar"), (answer, self.shown[TRIP]))

    def test_texts_follow_within_a_second(self):
        self.open(TRIP)
        self.car(trip=12)
        self.car(trip=13)
        self.assertEqual(12, self.shown[TRIP][2])
        self.car(trip=13, after=1)
        self.assertEqual(13, self.shown[TRIP][2])

    def test_power_grows_to_the_right_and_charging_to_the_left(self):
        self.open(POWER, CHARGING)
        self.car(power=13)
        self.assertEqual(((200, 150), None), (self.bar(POWER), self.bar(CHARGING)))
        self.car(power=-31)
        self.assertEqual((None, (111, 89)), (self.bar(POWER), self.bar(CHARGING)))
        self.car(power=0)
        self.assertEqual((None, None), (self.bar(POWER), self.bar(CHARGING)))
        self.car(power=84)
        self.assertEqual((200, 300), self.bar(POWER))

    def test_power_beyond_the_limit_stays_on_its_rail(self):
        self.open(POWER, CHARGING)
        self.car(power=500)
        self.assertEqual((200, 300), self.bar(POWER))
        self.car(power=-500)
        self.assertEqual((20, 180), self.bar(CHARGING))

    def test_the_road_is_gone_at_once_when_the_screen_opens_in_park(self):
        self.open(ROAD, HORIZON)
        self.car(gear=PARK)
        self.assertEqual((False, False), (self.visible[ROAD], self.visible[HORIZON]))

    def test_reverse_neutral_and_drive_show_the_road(self):
        for gear in (REVERSE, NEUTRAL, DRIVE):
            self.open(ROAD, HORIZON)
            self.car(gear=gear)
            self.assertEqual(({ROAD: 255, HORIZON: 255}, True, True), (self.alpha, self.visible[ROAD], self.visible[HORIZON]), gear)

    def test_the_road_fades_out_and_in(self):
        self.open(ROAD)
        self.car(gear=DRIVE)
        seen = []
        for gear in [PARK] * 8 + [DRIVE] * 8:
            self.car(gear=gear)
            seen.append(self.alpha[ROAD] if self.visible[ROAD] else 0)
        self.assertEqual(sorted(seen[:7], reverse=True), seen[:7])
        self.assertGreater(len(set(seen[:7])), 4)
        self.assertEqual((0, 255), (seen[7], seen[-1]))

    def test_the_car_with_its_doors_fades_in_place(self):
        self.open(DOOR_CAR, LEFT_FRONT_DOOR, TRUNK)
        self.car()
        self.assertEqual((False, 0), (self.visible[DOOR_CAR], self.alpha[LEFT_FRONT_DOOR]))
        seen = []
        for doors in [LEFT_FRONT_IS_OPEN] * 8 + [0] * 8:
            self.car(doors=doors)
            seen.append(self.alpha[DOOR_CAR] if self.visible[DOOR_CAR] else 0)
            self.assertEqual(self.alpha[DOOR_CAR], self.alpha[TRUNK])
        self.assertEqual(sorted(seen[:8]), seen[:8])
        self.assertGreater(len(set(seen[:8])), 4)
        self.assertEqual((255, 0), (seen[7], seen[-1]))
        self.assertFalse(self.visible[LEFT_FRONT_DOOR], "the maker's program shows the open door itself")

    def test_a_screen_the_maker_shows_no_doors_on_gets_its_own(self):
        own = {0x80: OWN_LEFT_FRONT, 0x20: OWN_RIGHT_FRONT, 0x40: OWN_LEFT_BACK, 0x10: OWN_RIGHT_BACK, 0x08: OWN_TRUNK, 0x04: OWN_HOOD}
        for sign, door in own.items():
            self.open(DOOR_CAR, *own.values(), LEFT_FRONT_DOOR)
            self.car(doors=sign)
            self.assertEqual({DOOR_CAR, door}, {part for part, visible in self.visible.items() if visible})
            self.assertNotIn(LEFT_FRONT_DOOR, self.alpha, "this number means something else there")

    def test_our_own_open_door_fades_out_with_the_car(self):
        self.open(DOOR_CAR, OWN_LEFT_FRONT, OWN_TRUNK)
        self.car(doors=LEFT_FRONT_IS_OPEN | TRUNK_IS_OPEN)
        self.car(doors=LEFT_FRONT_IS_OPEN)
        self.assertEqual((True, False), (self.visible[OWN_LEFT_FRONT], self.visible[OWN_TRUNK]))
        self.car(doors=0)
        self.assertEqual((True, True), (self.visible[DOOR_CAR], self.visible[OWN_LEFT_FRONT]))
        self.assertEqual(self.alpha[DOOR_CAR], self.alpha[OWN_LEFT_FRONT])
        self.car(doors=0, after=1)
        self.assertEqual((False, False), (self.visible[DOOR_CAR], self.visible[OWN_LEFT_FRONT]))

    def lit(self):
        return [self.alpha.get(step, 0) if self.visible[step] else 0 for step in DISTANCE_MARKS]

    def test_as_many_marks_shine_as_the_distance_has_steps(self):
        self.open(DISTANCE, *DISTANCE_MARKS)
        for distance, count in ((3, 3), (7, 7), (1, 1), (0, 0), (9, 0)):
            self.settle(distance=distance)
            self.assertEqual([255] * count + [0] * (7 - count), self.lit(), distance)
        self.assertTrue(self.visible[DISTANCE])

    def test_the_marks_light_up_one_after_another(self):
        self.open(*DISTANCE_MARKS)
        self.car(distance=2)
        self.assertEqual([255, 255, 0, 0, 0, 0, 0], self.lit())
        seen = []
        for _ in range(100):
            self.car(distance=5, after=0.02)
            seen.append(self.lit())
        self.assertTrue(all(sum(0 < light < 255 for light in lights) <= 1 for lights in seen), seen)
        self.assertTrue(all(before <= after for before, after in zip(seen, seen[1:])))
        self.assertGreater(len({tuple(lights) for lights in seen}), 6)
        self.assertEqual([255] * 5 + [0] * 2, seen[-1])

    def test_an_open_door_takes_the_place_of_the_distance(self):
        self.open(DOOR_CAR, OWN_LEFT_FRONT, DISTANCE, *DISTANCE_MARKS)
        self.car(distance=3, doors=LEFT_FRONT_IS_OPEN)
        self.assertEqual((True, False, [0] * 7), (self.visible[DOOR_CAR], self.visible[DISTANCE], self.lit()))
        self.settle(distance=3)
        self.assertEqual((False, True, 3), (self.visible[DOOR_CAR], self.visible[DISTANCE], self.lit().count(255)))

    def moving_parts(self):
        self.places |= {DISTANCE_NUMBER: Place(0, 0, 20, 330)}
        tape, pulse, phosphor = (self.slide_sideways(part, 100, 160) for part in (DISTANCE_TAPE, DISTANCE_PULSE, PHOSPHOR))
        return (DOOR_CAR, OWN_LEFT_FRONT, DISTANCE, RADAR_BEAM, *phosphor), (*tape, *pulse, DISTANCE_NUMBER, NUMBER_WINDOW)

    def test_everything_that_moves_makes_room_for_an_open_door_until_the_car_has_faded_out(self):
        always, known = self.moving_parts()
        self.open(*always, *known, *DISTANCE_MARKS)
        shown = lambda: {self.visible[part] for part in (DISTANCE, RADAR_BEAM, always[-1], self.window_of(DISTANCE_TAPE), self.window_of(DISTANCE_PULSE), NUMBER_WINDOW)}
        for doors, after, seen in ((0, 0.02, True), (LEFT_FRONT_IS_OPEN, 0.02, False), (LEFT_FRONT_IS_OPEN, 1, False), (0, 0.02, False), (0, 1, True)):
            self.car(distance=3, doors=doors, after=after)
            self.assertEqual({seen}, shown(), (doors, after))
        self.settle(distance=3)
        self.assertEqual(3, self.lit().count(255))

    def test_the_brake_light_burns_as_long_as_the_car_brakes(self):
        """The other lamps lie in the same byte, and the maker's program shows those by itself."""
        self.assertTrue(self.open(BRAKE_LIGHT))
        for lamps, burns in ((OTHER_LAMPS, False), (BRAKING, True), (BRAKING | OTHER_LAMPS, True), (0, False)):
            self.car(lamps=lamps)
            self.assertEqual(burns, self.visible[BRAKE_LIGHT], lamps)

    def test_every_brake_light_burns_at_once(self):
        lights = BRAKE_LIGHT, SECOND_BRAKE_LIGHT, THIRD_BRAKE_LIGHT
        self.open(*lights)
        for lamps in (BRAKING, OTHER_LAMPS):
            self.car(lamps=lamps)
            self.assertEqual([lamps == BRAKING] * 3, [self.visible[light] for light in lights])

    def test_a_look_can_show_the_distance_only_after_it_was_set(self):
        self.open(DOORS_STAY, DISTANCE, DISTANCE_ONLY_WHILE_SET, *DISTANCE_MARKS)
        self.settle(distance=3)
        self.assertEqual([], [mark for mark in DISTANCE_MARKS if self.visible[mark]], "nobody has set it")
        self.settle(distance=0)
        self.settle(distance=3)
        self.assertEqual([], [mark for mark in DISTANCE_MARKS if self.visible[mark]], "it only came back")
        for _ in range(50):
            self.car(distance=5, after=0.05)
        self.assertEqual(list(DISTANCE_MARKS[:5]), [mark for mark in DISTANCE_MARKS if self.visible[mark]])
        for _ in range(100):
            self.car(distance=5, after=0.05)
        self.assertEqual([], [mark for mark in DISTANCE_MARKS if self.visible[mark]])

    def test_the_echo_at_the_distance_fades_until_the_beam_comes_round(self):
        self.open(DOORS_STAY, DISTANCE, RADAR_BEAM, *DISTANCE_ECHOES)
        seen = []
        for _ in range(200):
            self.car(distance=4, after=0.02)
            self.assertEqual([DISTANCE_ECHOES[3]], [echo for echo in DISTANCE_ECHOES if self.visible[echo]])
            seen.append(self.alpha[DISTANCE_ECHOES[3]])
        self.assertGreater(max(seen), 240)
        self.assertLess(min(seen), 145)

    def test_doors_with_a_place_of_their_own_leave_the_distance_alone(self):
        self.open(DOORS_STAY, DOOR_CAR, OWN_LEFT_FRONT, OWN_TRUNK, DISTANCE, *DISTANCE_MARKS)
        for doors, open_ones in ((0, set()), (LEFT_FRONT_IS_OPEN, {OWN_LEFT_FRONT}), (LEFT_FRONT_IS_OPEN | TRUNK_IS_OPEN, {OWN_LEFT_FRONT, OWN_TRUNK}), (TRUNK_IS_OPEN, {OWN_TRUNK}), (0, set())):
            self.car(distance=3, doors=doors)
            self.assertEqual((True, 255, True, 3), (self.visible[DOOR_CAR], self.alpha[DOOR_CAR], self.visible[DISTANCE], self.lit().count(255)), doors)
            self.assertEqual(open_ones, {door for door in (OWN_LEFT_FRONT, OWN_TRUNK) if self.visible[door]})

    def test_doors_over_the_speed_come_and_go_and_leave_the_distance_alone(self):
        self.open(DOORS_OVER_THE_SPEED, DOOR_CAR, OWN_LEFT_FRONT, OWN_TRUNK, DISTANCE, *DISTANCE_MARKS)
        for doors, speed, open_ones in ((0, 0, set()), (LEFT_FRONT_IS_OPEN, 0, {OWN_LEFT_FRONT}), (LEFT_FRONT_IS_OPEN | TRUNK_IS_OPEN, 0, {OWN_LEFT_FRONT, OWN_TRUNK}), (0, 87, set())):
            for after in (0.02, 0.3, 1):
                self.car(distance=3, doors=doors, speed=speed, after=after)
                self.assertTrue(self.visible[DISTANCE], (doors, after))
            self.assertEqual((bool(doors), 3), (self.visible[DOOR_CAR], self.lit().count(255)), doors)
            self.assertEqual(open_ones, {door for door in (OWN_LEFT_FRONT, OWN_TRUNK) if self.visible[door]})

    def test_the_stop_waits_a_little_above_the_speed_limit(self):
        self.open(SPEED_NEEDLE, LIMIT_STOP, LIT_STOP, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.settle(limit=50)
        self.assertFalse(self.visible[LIMIT_STOP], "the maker's program shows no limit")
        self.visible[MAKERS_LIMIT_SIGN] = True
        for limit in (50, 100):
            self.settle(limit=limit, speed=limit)
            self.assertEqual((True, False, limit + 5), (self.visible[LIMIT_STOP], self.visible[LIT_STOP], self.angle[LIMIT_STOP]))
        self.car(limit=50, after=0.02)
        self.assertTrue(55 < self.angle[LIMIT_STOP] < 105, "it glides")
        self.visible[MAKERS_LIMIT_SIGN] = False
        self.car()
        self.assertFalse(self.visible[LIMIT_STOP])

    def test_a_needle_that_stands_still_is_not_drawn_again(self):
        """The interface draws the whole area of a needle anew whenever it is turned, even to where it stands already."""
        self.open(SPEED_NEEDLE, BATTERY_NEEDLE, LIMIT_STOP, HOUR_HAND, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(speed=50, battery=60, limit=100)
        self.turned.clear()
        for speed in (60, 70, 80):
            self.car(speed=speed, battery=60, limit=100, after=0.02)
        self.assertEqual([SPEED_NEEDLE] * 3, self.turned)

    def test_a_road_without_a_limit_shows_none_and_warns_of_nothing(self):
        """The car has a value of its own for that, which is higher than any limit."""
        self.open(SPEED_NEEDLE, LIMIT_STOP, LIT_STOP, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=130, speed=200)
        self.assertEqual([True, True, True], [self.visible[part] for part in (LIMIT_WINDOW, LIMIT_STOP, LIT_STOP)])
        for none in (155, 255):
            self.settle(limit=none, speed=200)
            self.assertEqual([False, False, False], [self.visible[part] for part in (LIMIT_WINDOW, LIMIT_STOP, LIT_STOP)], none)
            self.assertEqual(135, self.angle[LIMIT_STOP], "it has no room further up")

    def test_the_stop_has_room_for_the_highest_limit(self):
        self.assertIn(f"HIGHEST_LIMIT = {HIGHEST_STOP - 5};", (ROOT / "helper" / "extras.c").read_text(encoding="utf-8"))

    def test_the_stop_turns_on_the_dial_of_the_look(self):
        self.written = MakerString(b"speed 0 240 120", 15)
        self.open(DIALS, SPEED_NEEDLE, LIMIT_STOP, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=95)
        self.assertEqual(50, self.angle[LIMIT_STOP])

    def test_the_stop_shines_from_5_kilometres_per_hour_too_fast_and_does_not_flicker(self):
        self.open(SPEED_NEEDLE, LIMIT_STOP, LIT_STOP, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        for speed, limit, shines in ((104, 100, False), (105, 100, True), (104, 100, True), (105, 100, True), (103, 100, False), (104, 100, False), (140, 100, True), (140, 0, False), (140, 140, False)):
            self.car(speed=speed, limit=limit)
            self.assertEqual(shines, self.visible[LIT_STOP], (speed, limit))
        self.car(speed=200, limit=100)
        self.assertEqual(self.angle[LIMIT_STOP], self.angle[LIT_STOP])
        self.visible[MAKERS_LIMIT_SIGN] = False
        self.car(speed=200, limit=100)
        self.assertFalse(self.visible[LIT_STOP], "no warning about a limit that nobody sees")

    def test_on_a_scale_of_lines_one_shines_red_above_the_limit(self):
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, *LIMIT_LINES)
        lit = lambda: [(line - LIMIT_LINES[0] + 1) * 5 for line in LIMIT_LINES if self.visible[line]]
        self.settle(limit=50)
        self.assertEqual([], lit(), "the maker's program shows no limit")
        self.visible[MAKERS_LIMIT_SIGN] = True
        for limit in (30, 100, 150):
            self.settle(limit=limit)
            self.assertEqual([limit + 5], lit())
        self.settle(limit=155)
        self.assertEqual([], lit(), "a road without a limit")

    def test_the_red_line_glides_to_a_new_limit(self):
        self.places |= {line: Place(0, 480 - 10 * number, 200, 20) for number, line in enumerate(LIMIT_LINES)}
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, *SPEED_LINES, *LIMIT_LINES)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=50)
        tops = []
        for _ in range(200):
            self.car(limit=100, after=0.02)
            (line,) = [line for line in LIMIT_LINES if self.visible[line]]
            tops.append(self.places[line].top)
        self.assertEqual(sorted(tops, reverse=True), tops)
        self.assertLess(max(before - after for before, after in zip([380, *tops], tops)), 40, "no jump")
        self.assertEqual(280, tops[-1])

    def test_on_a_scale_of_bars_the_red_one_runs_from_bar_to_bar(self):
        places = {line: Place(0, 480 - 10 * number, 200, 20) for number, line in enumerate(LIMIT_LINES)}
        self.places |= {line: copy.copy(place) for line, place in places.items()}
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, *LIMIT_LINES)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=50)
        lit = []
        for _ in range(200):
            self.car(limit=100, after=0.02)
            lit += [line for line in LIMIT_LINES if self.visible[line] and line not in lit]
            self.assertEqual([place.top for place in places.values()], [self.places[line].top for line in LIMIT_LINES])
        self.assertEqual([*LIMIT_LINES[11:21]], lit)

    def test_what_belongs_to_the_warning_shines_with_it(self):
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, TOO_FAST)
        self.visible[MAKERS_LIMIT_SIGN] = True
        for speed, shines in ((100, False), (120, True), (100, False)):
            self.settle(speed=speed, limit=100)
            self.assertEqual(shines, self.visible[TOO_FAST], speed)

    def test_a_line_climbs_with_the_speed(self):
        """There are fewer lines than points, so the nearest one moves the rest of the way."""
        self.places |= {line: Place(0, 480 - 10 * number, 200, 20) for number, line in enumerate(SPEED_LINES)}
        self.open(*SPEED_LINES)
        for speed, line, top in ((0, 0, 480), (87, 85, 306), (88, 90, 304), (100, 100, 280), (240, 240, 0), (250, 240, 0)):
            self.settle(speed=speed)
            shown = [part for part in SPEED_LINES if self.visible[part]]
            self.assertEqual([(line, top)], [((part - SPEED_LINES[0]) * 5, self.places[part].top) for part in shown], speed)

    def test_a_mark_that_runs_around_a_dial_moves_sideways_too(self):
        self.places |= {line: Place(100 + 20 * number, 480 - 10 * number, 20, 20) for number, line in enumerate(SPEED_LINES)}
        self.open(*SPEED_LINES)
        for speed, left, top in ((0, 100, 480), (10, 140, 460), (11, 144, 458), (14, 156, 452)):
            self.settle(speed=speed)
            self.assertEqual([(left, top)], [(self.places[part].left, self.places[part].top) for part in SPEED_LINES if self.visible[part]], speed)

    def test_a_line_climbs_with_the_power_and_begins_below_zero(self):
        """The lines stand every 5 places of the uneven scale, from 80 kilowatts of charge to 80 of use. A step of the controller is 1.7 kilowatts."""
        self.places |= {line: Place(0, 480 - 10 * number, 200, 20) for number, line in enumerate(POWER_LINES)}
        self.open(*POWER_LINES)
        for steps, line, top in ((0, 0, 320), (6, 20, 279), (24, 60, 199), (47, 80, 160), (84, 80, 160), (-84, -70, 459)):
            self.settle(power=steps)
            shown = [part for part in POWER_LINES if self.visible[part]]
            self.assertEqual([(line, top)], [((part - POWER_LINES[0]) * 5 - 80, self.places[part].top) for part in shown], steps)

    def test_at_night_the_stop_gives_way_to_its_twin(self):
        twin = LIMIT_STOP + NIGHT_NEEDLES
        self.open_with_night_pictures(SPEED_NEEDLE, LIMIT_STOP, twin, MAKERS_LIMIT_SIGN, LIMIT_WINDOW)
        self.visible[MAKERS_LIMIT_SIGN] = True
        self.settle(limit=100)
        self.light(True)
        self.car(limit=100)
        self.assertEqual((False, True, 105), (self.visible[LIMIT_STOP], self.visible[twin], self.angle[twin]))

    def test_without_a_distance_only_the_empty_window_is_left(self):
        always, known = self.moving_parts()
        self.open(*always, *known)
        for distance in (0, 9):
            self.car(distance=distance)
            self.assertEqual((True, True, False, False, False),
                             tuple(self.visible[part] for part in (DISTANCE, RADAR_BEAM, self.window_of(DISTANCE_TAPE), self.window_of(DISTANCE_PULSE), NUMBER_WINDOW)))

    def test_the_tape_and_the_pulse_follow_the_distance(self):
        self.open(*self.slide_sideways(DISTANCE_TAPE, 100, 160), *self.slide_sideways(DISTANCE_PULSE, 100, 160))
        for distance, tape, pulse in ((1, 0, -60), (4, -30, -30), (7, -60, 0)):
            self.settle(distance=distance)
            self.assertEqual((tape, pulse), (self.places[DISTANCE_TAPE].left, self.places[DISTANCE_PULSE].left), distance)

    def test_a_hand_points_to_the_distance_once_the_car_has_sent_one(self):
        self.open(DISTANCE, DISTANCE_NEEDLE)
        self.car(distance=0)
        self.assertFalse(self.visible[DISTANCE_NEEDLE])
        for distance, angle in ((1, 0), (4, 120), (7, 240)):
            self.settle(distance=distance)
            self.assertEqual((True, angle), (self.visible[DISTANCE_NEEDLE], self.angle[DISTANCE_NEEDLE]))
        self.car(distance=1, after=0.02)
        self.assertTrue(0 < self.angle[DISTANCE_NEEDLE] < 240, "it glides")

    def test_at_night_the_hand_for_the_distance_gives_way_to_its_twin(self):
        twin = DISTANCE_NEEDLE + NIGHT_NEEDLES
        self.open_with_night_pictures(DISTANCE, DISTANCE_NEEDLE, twin)
        self.settle(distance=4)
        self.light(True)
        self.car(distance=4)
        self.assertEqual((False, True, 120), (self.visible[DISTANCE_NEEDLE], self.visible[twin], self.angle[twin]))

    def test_at_night_the_hand_for_the_range_gives_way_to_its_twin(self):
        twin = RANGE_NEEDLE + NIGHT_NEEDLES
        self.open_with_night_pictures(RANGE_NEEDLE, twin)
        self.visible[RANGE_NEEDLE] = True
        self.light(True)
        self.assertEqual((False, True), (self.visible[RANGE_NEEDLE], self.visible[twin]))

    def test_the_neon_goes_through_its_three_colours(self):
        """The second and the third colour lie over the first. Changing big pictures costs time, so they change in few steps."""
        self.assertTrue(self.open(SECOND_COLOUR, THIRD_COLOUR))
        strength = lambda part: self.alpha[part] if self.visible[part] else 0
        self.seconds, seen = 240.0, []
        for _ in range(1200):
            self.car(after=0.02)
            seen.append((strength(SECOND_COLOUR), strength(THIRD_COLOUR)))
        for at, colours in ((1, (0, 0)), (9, (255, 0)), (17, (0, 255))):
            self.assertEqual(colours, seen[at * 50], at)
        steps = [max(abs(after - before) for before, after in zip(first, second)) for first, second in zip(seen, seen[1:]) if first != second and (0, 255) != second]
        self.assertLessEqual(max(steps), 17, "no jump that can be seen")
        self.assertLess(len(steps), 60)

    def test_a_tape_that_is_higher_than_its_window_slides_upwards(self):
        self.open(*self.slide(DISTANCE_TAPE, 100, 160))
        self.settle(distance=4)
        self.assertEqual((0, -30), (self.places[DISTANCE_TAPE].left, self.places[DISTANCE_TAPE].top))

    def test_the_number_of_the_distance_rolls(self):
        self.places |= {DISTANCE_NUMBER: Place(0, 0, 20, 330)}
        self.open(DISTANCE_NUMBER, NUMBER_WINDOW)
        self.settle(distance=5)
        self.assertEqual(-150, self.places[DISTANCE_NUMBER].top)

    def test_the_beam_goes_round_and_the_echo_shines_as_it_passes(self):
        self.open(RADAR_BEAM, *self.slide(DISTANCE_TAPE, 100, 160))
        seen = []
        for _ in range(300):
            self.car(distance=3, after=0.02)
            seen.append((self.angle[RADAR_BEAM], self.alpha[DISTANCE_TAPE]))
        steps = [(after[0] - before[0]) % 360 for before, after in zip(seen, seen[1:])]
        self.assertAlmostEqual(720, sum(steps), delta=4)
        self.assertLess(max(steps), 4)
        self.assertGreater(min(light for angle, light in seen if angle < 10), 230)
        self.assertLess(max(light for angle, light in seen if angle > 340), 145)
        self.assertGreater(min(light for _, light in seen), 60)

    def open_with_night_pictures(self, *parts):
        text = b"mine/Day/lamp.png 50012 50016 mine/panel/Day/car.png 50110"
        self.written = MakerString(text, len(text))
        self.open(NIGHT_PICTURES, 50012, 50016, DOOR_CAR, *parts)

    def test_at_night_every_picture_gives_way_to_its_twin(self):
        self.open_with_night_pictures()
        self.light(False)
        self.assertEqual({}, self.picture, "the screen starts with the pictures of the day")
        self.light(True)
        night = {50012: "mine/Night/lamp.png", 50016: "mine/Night/lamp.png", DOOR_CAR: "mine/panel/Night/car.png"}
        self.assertEqual(night, self.picture)
        self.picture.clear()
        self.light(True)
        self.assertEqual({}, self.picture, "nothing is loaded again while the light stays")
        self.light(False)
        self.assertEqual({part: picture.replace("Night", "Day") for part, picture in night.items()}, self.picture)

    def test_at_night_a_needle_gives_way_to_its_twin(self):
        twin = SPEED_NEEDLE + NIGHT_NEEDLES
        self.open_with_night_pictures(SPEED_NEEDLE, twin, BATTERY_NEEDLE)
        self.visible[SPEED_NEEDLE] = self.visible[BATTERY_NEEDLE] = True
        self.settle(speed=100)
        self.light(True)
        self.car(speed=100, after=0.02)
        self.assertEqual((False, True, 100), (self.visible[SPEED_NEEDLE], self.visible[twin], self.angle[twin]))
        self.assertTrue(self.visible[BATTERY_NEEDLE], "a needle without a twin stays")
        self.light(False)
        self.settle(speed=50)
        self.assertEqual((True, False, 50), (self.visible[SPEED_NEEDLE], self.visible[twin], self.angle[SPEED_NEEDLE]))

    def test_a_screen_without_night_pictures_ignores_the_light(self):
        self.open(SPEED_NEEDLE)
        self.visible[SPEED_NEEDLE] = True
        self.light(True)
        self.assertEqual(({}, True), (self.picture, self.visible[SPEED_NEEDLE]))

    def test_an_echo_without_a_beam_does_not_flicker(self):
        self.open(*self.slide(DISTANCE_TAPE, 100, 160))
        self.settle(distance=3)
        self.assertEqual({}, self.alpha)

    def test_the_beam_of_the_oscilloscope_runs_to_the_right_again_and_again(self):
        self.open(*self.slide_sideways(PHOSPHOR, 100, 220))
        seen = []
        for _ in range(200):
            self.car(after=0.02)
            seen.append(self.places[PHOSPHOR].left)
        self.assertTrue(all(-120 <= left <= 0 for left in seen))
        jumps = [after - before for before, after in zip(seen, seen[1:]) if after < before]
        self.assertIn(len(jumps), (2, 3))
        self.assertLess(max(jumps), -110)

    def test_a_screen_without_the_car_keeps_its_parts_with_the_same_ids(self):
        self.open(TRIP, LEFT_FRONT_DOOR)
        self.car(doors=LEFT_FRONT_IS_OPEN)
        self.assertEqual({}, self.alpha)

    def settle(self, **car):
        for _ in range(200):
            self.car(after=0.02, **car)

    def test_the_speed_needle_turns_one_degree_per_kilometre_per_hour(self):
        self.open(SPEED_NEEDLE)
        for speed, angle in ((0, 0), (48, 48), (240, 240), (260, 240)):
            self.settle(speed=speed)
            self.assertEqual({SPEED_NEEDLE: angle}, self.angle)

    def test_small_powers_get_most_of_the_dial(self):
        """The marks stand evenly at 0, 10, 20, 40 and 80 kilowatts. A step of the controller is 1.7 of them, or 0.7 while charging."""
        self.written = MakerString(b"power -80 80 160", 0)
        self.open(POWER_NEEDLE, DIALS)
        for steps, angle in ((0, 80), (3, 80 + 10.2), (10, 80 + 34), (20, 80 + 54), (40, 80 + 74), (60, 160), (-10, 80 - 14), (-20, 80 - 28), (-50, 80 - 55), (-84, 80 - 69.4)):
            self.settle(power=steps)
            self.assertAlmostEqual(angle, self.angle[POWER_NEEDLE], delta=.15, msg=steps)

    def test_the_power_needle_turns_back_while_charging(self):
        self.open(POWER_NEEDLE)
        for power, angle in ((0, 0), (13, 85.2), (84, 170), (-31, -34.8), (-200, -70)):
            self.settle(power=power)
            self.assertEqual({POWER_NEEDLE: angle}, self.angle)

    def test_the_small_needles_turn_along_the_bottom_from_left_to_right(self):
        self.open(BATTERY_NEEDLE, TEMPERATURE_NEEDLE)
        for battery, temperature, angles in ((0, -20, (0, 0)), (50, 10, (-55, -55)), (100, 40, (-110, -110)), (100, -30, (-110, 0))):
            self.settle(battery=battery, temperature=temperature)
            self.assertEqual(angles, (self.angle[BATTERY_NEEDLE], self.angle[TEMPERATURE_NEEDLE]))

    def test_a_needle_stands_at_its_value_when_the_screen_opens(self):
        self.open(SPEED_NEEDLE)
        self.car(speed=100)
        self.assertEqual(100, self.angle[SPEED_NEEDLE])

    def test_a_needle_glides_without_overshooting(self):
        self.open(SPEED_NEEDLE)
        self.car(speed=50)
        seen = []
        for _ in range(100):
            self.car(speed=60, after=0.02)
            seen.append(self.angle[SPEED_NEEDLE])
        self.assertEqual(sorted(seen), seen)
        self.assertGreater(len(set(seen)), 10)
        self.assertLess(seen[0], 53)
        self.assertGreater(seen[24], 59)
        self.assertEqual(60, seen[-1])

    def test_the_wheels_of_a_watch_turn_with_their_needles(self):
        wheels = FIRST_POWER_WHEEL, SECOND_POWER_WHEEL, FIRST_SPEED_WHEEL, SECOND_SPEED_WHEEL
        self.written = MakerString(b"powerwheel1 -80 80 240 powerwheel2 -80 80 -160 speedwheel1 0 240 480 speedwheel2 0 240 -240", 0)
        self.open(DIALS, *wheels)
        self.settle(speed=0, power=0)
        before = [self.angle[wheel] for wheel in wheels]
        self.settle(speed=60, power=12)
        self.assertEqual([60.6, -40.4, 120, -60], [round(self.angle[wheel] - was, 1) for wheel, was in zip(wheels, before)])
        self.turned.clear()
        self.settle(speed=60, power=12)
        self.assertEqual([], self.turned, "they rest with their needles")

    def test_the_small_wheels_turn_only_while_the_hand_for_the_distance_moves(self):
        self.written = MakerString(b"distancewheel1 1 7 240 distancewheel2 1 7 -120 distancewheel3 1 7 60", 0)
        self.open(DIALS, *DISTANCE_WHEELS)
        self.settle(distance=1)
        before = [self.angle[wheel] for wheel in DISTANCE_WHEELS]
        self.settle(distance=4)
        self.assertEqual([120, -60, 30], [round(self.angle[wheel] - was, 1) for wheel, was in zip(DISTANCE_WHEELS, before)])
        self.turned.clear()
        self.settle(distance=4, speed=80, power=20)
        self.assertEqual([], self.turned)

    def test_the_small_wheels_go_on_in_their_twins_at_night(self):
        wheel = DISTANCE_WHEELS[0]
        self.open_with_night_pictures(wheel, wheel + NIGHT_NEEDLES)
        self.visible[wheel] = True
        self.car(distance=3)
        self.light(True)
        self.car(distance=3, after=1)
        self.assertEqual((False, True), (self.visible[wheel], self.visible[wheel + NIGHT_NEEDLES]))
        self.assertIn(wheel + NIGHT_NEEDLES, self.angle)

    def test_a_dial_may_turn_to_the_left(self):
        self.written = MakerString(b"speed 0 240 -120", 0)
        self.open(DIALS, SPEED_NEEDLE)
        self.settle(speed=120)
        self.assertEqual(-60, self.angle[SPEED_NEEDLE])

    def test_a_look_can_say_how_far_its_needles_turn(self):
        self.written = MakerString(b"speed 0 240 165.6 power -84 84 164.6 battery 0 100 164", 0)
        self.open(DIALS, SPEED_NEEDLE, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE)
        for values, angles in ((dict(speed=0, power=-200, battery=0, temperature=-20), (0, 0, 0, 0)), (dict(speed=120, power=0, battery=50, temperature=40), (82.8, 82.3, 82, -110)),
                               (dict(speed=300, power=99, battery=100, temperature=40), (165.6, 164.6, 164, -110))):
            self.settle(**values)
            self.assertEqual(angles, tuple(self.angle[needle] for needle in (SPEED_NEEDLE, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE)))

    def test_words_a_look_should_not_say_change_nothing(self):
        for written in (b"", b"speed", b"speed 0 240", b"speed 5 5 90", b"wheel 0 1 2"):
            self.written = MakerString(written, len(written))
            self.open(DIALS, SPEED_NEEDLE)
            self.car(speed=100)
            self.assertEqual(100, self.angle[SPEED_NEEDLE], written)

    def test_the_hands_of_the_clock_show_the_time(self):
        self.open(TIME, HOUR_HAND, MINUTE_HAND)
        for written, hour, minute in ((b"00:00", 0, 0), (b"03:30", 105, 180), (b"17:42", 171, 252)):
            self.written = MakerString(written, 5)
            self.car(after=2)
            self.settle()
            self.assertEqual((hour, minute), (self.angle[HOUR_HAND], self.angle[MINUTE_HAND]), written)

    def test_the_minute_hand_goes_on_past_the_full_hour(self):
        self.written = MakerString(b"09:59", 5)
        self.open(TIME, HOUR_HAND, MINUTE_HAND)
        self.car()
        self.written = MakerString(b"10:00", 5)
        seen = []
        for _ in range(150):
            self.car(after=0.02)
            seen.append(self.angle[MINUTE_HAND])
        self.assertTrue(all(angle >= 354 or angle < 1 for angle in seen), seen)
        self.assertEqual(0, seen[-1])

    def slide(self, part, window, strip):
        self.places[self.window_of(part)] = Place(0, 0, 40, window)
        self.places[part] = Place(0, 0, 40, strip)
        return part, self.window_of(part)

    def slide_sideways(self, part, window, strip):
        self.places[self.window_of(part)] = Place(0, 0, window, 40)
        self.places[part] = Place(0, 0, strip, 40)
        return part, self.window_of(part)

    def window_of(self, part):
        return FIRST_SLIDER_WINDOW + part - HORIZON_BALL

    def test_the_horizon_sinks_with_power_and_rises_while_charging(self):
        self.open(*self.slide(HORIZON_BALL, 200, 368))
        for power, top in ((0, -84), (24, -24), (84, 0), (99, 0), (-200, -168)):
            self.settle(power=power)
            self.assertEqual(top, self.places[HORIZON_BALL].top, power)

    def test_a_ball_shows_power_above_the_middle_and_charging_below(self):
        self.open(*self.slide(POWER_BALL, 100, 300))
        for power, top in ((84, -200), (0, -100), (-200, 0)):
            self.settle(power=power)
            self.assertEqual(top, self.places[POWER_BALL].top, power)

    def test_the_charge_can_rise_as_the_power_does(self):
        self.open(*self.slide(USING_COLUMN, 100, 200), *self.slide(RISING_CHARGE, 100, 200))
        for power, tops in ((13, (-50, 0)), (-31, (0, -50)), (0, (0, 0))):
            self.settle(power=power)
            self.assertEqual(tops, (self.places[USING_COLUMN].top, self.places[RISING_CHARGE].top), power)

    def test_the_rising_charge_covers_the_power_only_while_it_charges(self):
        """Both lie in the same tube, and the glass behind each has its own colour."""
        self.open(*self.slide(USING_COLUMN, 100, 200), *self.slide(RISING_CHARGE, 100, 200))
        for power, covers in ((42, False), (-42, True), (0, False)):
            self.settle(power=power)
            self.assertEqual(covers, self.visible[RISING_CHARGE], power)

    def test_the_columns_grow_with_their_value(self):
        """The upper half of a strip is dark and the lower half glows. While charging it is the other way round."""
        self.open(*self.slide(USING_COLUMN, 100, 200), *self.slide(CHARGING_COLUMN, 100, 200), *self.slide(BATTERY_COLUMN, 300, 600))
        for power, battery, tops in ((0, 0, (0, -100, 0)), (13, 50, (-50, -100, -150)), (-200, 100, (0, 0, -300))):
            self.settle(power=power, battery=battery)
            self.assertEqual(tops, tuple(self.places[part].top for part in (USING_COLUMN, CHARGING_COLUMN, BATTERY_COLUMN)))

    def test_a_red_column_covers_that_of_the_battery_when_it_is_low_and_a_blue_one_that_of_the_temperature_in_frost(self):
        pairs = (BATTERY_COLUMN, LOW_BATTERY_COLUMN), (TEMPERATURE_COLUMN, FROST_COLUMN)
        self.open(*(part for pair in pairs for column in pair for part in self.slide(column, 100, 200)))
        for battery, temperature, covers in ((9, 20, (True, False)), (72, -18, (False, True)), (16, 4, (False, False)), (15, 3, (True, True))):
            self.settle(battery=battery, temperature=temperature)
            self.assertEqual(covers, tuple(self.visible[above] for _, above in pairs), (battery, temperature))
            for below, above in pairs:
                self.assertEqual(self.places[below].top, self.places[above].top)

    def lights(self, bars):
        return [self.alpha.get(bar, 0) for bar in bars]

    def test_the_bars_of_the_speed_shine_one_after_another(self):
        """Each stands for 5 km/h, and the last one shines as far as it is reached."""
        self.open(*SPEED_BARS)
        for speed, count, last in ((0, 0, 0), (50, 10, 0), (52, 10, 102), (240, 48, 0), (251, 48, 0)):
            self.settle(speed=speed)
            self.assertEqual(([255] * count + [last] + [0] * 48)[:48], self.lights(SPEED_BARS), speed)
            self.assertEqual([light > 0 for light in self.lights(SPEED_BARS)], [self.visible[bar] for bar in SPEED_BARS])

    def test_the_bars_of_the_power_grow_from_the_middle(self):
        self.open(*POWER_BARS)
        for power, charging, driving in ((0, [], []), (10, [], [255, 255, 255, 61]), (84, [], [255] * 8), (-20, [170, 255, 255], []), (-200, [255] * 8, [])):
            self.settle(power=power)
            self.assertEqual([0] * (8 - len(charging)) + charging + driving + [0] * (8 - len(driving)), self.lights(POWER_BARS), power)

    def test_the_bars_of_the_battery_grow_with_it(self):
        self.open(*BATTERY_BARS)
        for battery, count in ((0, 0), (40, 6), (100, 15)):
            self.settle(battery=battery)
            self.assertEqual([255] * count + [0] * (15 - count), self.lights(BATTERY_BARS), battery)

    def test_the_bars_of_the_temperature_grow_from_zero(self):
        """Each stands for 5 degrees."""
        self.open(*TEMPERATURE_BARS)
        for temperature, cold, warm in ((0, [], []), (12, [], [255, 255, 102]), (-12, [102, 255, 255], []), (60, [], [255] * 8), (-60, [255] * 8, [])):
            self.settle(temperature=temperature)
            self.assertEqual([0] * (8 - len(cold)) + cold + warm + [0] * (8 - len(warm)), self.lights(TEMPERATURE_BARS), temperature)

    def test_the_numbers_of_the_power_run_through_their_window(self):
        """The strip is as much longer than its window as the uneven scale from -80 to 80 is long, with the highest number at the top."""
        self.open(*self.slide(POWER_TAPE, 300, 300 + 320))
        for steps, top in ((0, -160), (6, -119), (84, 0), (-84, -299)):
            self.settle(power=steps)
            self.assertEqual(top, self.places[POWER_TAPE].top, steps)

    def test_the_numbers_of_speed_and_battery_run_through_their_windows(self):
        """As on a drum, the highest number stands at the top of the strip."""
        self.open(*self.slide(SPEED_TAPE, 200, 200 + 480), *self.slide(BATTERY_TAPE, 200, 200 + 300))
        for speed, battery, tops in ((0, 0, (-480, -300)), (87, 72, (-306, -84)), (240, 100, (0, 0)), (260, 100, (0, 0))):
            self.settle(speed=speed, battery=battery)
            self.assertEqual(tops, (self.places[SPEED_TAPE].top, self.places[BATTERY_TAPE].top))

    def test_the_cover_of_the_speed_rises_out_of_its_window(self):
        """Its lower half is clear, so the coloured column behind it shows as high as the speed."""
        self.open(*self.slide(SPEED_COLUMN, 240, 480))
        for speed, top in ((0, 0), (60, -60), (240, -240), (255, -240)):
            self.settle(speed=speed)
            self.assertEqual(top, self.places[SPEED_COLUMN].top)

    def test_beside_a_hand_the_bars_of_the_temperature_fill_from_the_cold_end(self):
        self.open(TEMPERATURE_NEEDLE, *TEMPERATURE_BARS[4:])
        for temperature, lit in ((-20, []), (-12, [255, 153]), (0, [255] * 4), (7, [255] * 5 + [102]), (60, [255] * 12)):
            self.settle(temperature=temperature)
            self.assertEqual(lit + [0] * (12 - len(lit)), self.lights(TEMPERATURE_BARS[4:]), temperature)

    def test_the_marks_for_temperature_and_range_climb_their_scales(self):
        """The mark lies in the middle of a strip that rises out of its window. The look says where both scales begin and end."""
        self.written = MakerString(b"temperature -20 40 1 range 0 600 1", 0)
        self.open(DIALS, *self.slide(TEMPERATURE_COLUMN, 250, 250 + 240), *self.slide(RANGE_COLUMN, 250, 250 + 240))
        for temperature, miles, tops in ((-20, 0, (0, 0)), (10, 186, (-120, -120)), (40, 400, (-240, -240)), (-30, 0, (0, 0))):
            self.settle(temperature=temperature, left=miles)
            self.assertEqual(tops, (self.places[TEMPERATURE_COLUMN].top, self.places[RANGE_COLUMN].top))

    def test_a_hand_points_to_the_range_in_the_unit_of_the_car(self):
        self.written = MakerString(b"range 0 500 250", 0)
        self.open(DIALS, RANGE_NEEDLE)
        for miles, unit, angle in ((0, 0, 0), (148, 0, 119.1), (148, 1, 74), (400, 0, 250)):
            self.settle(left=miles, miles=unit)
            self.assertEqual(angle, self.angle[RANGE_NEEDLE], (miles, unit))

    def test_bars_follow_a_new_speed_smoothly(self):
        self.open(*SPEED_BARS)
        self.car(speed=0)
        seen = []
        for _ in range(200):
            self.car(speed=100, after=0.02)
            seen.append(sum(self.lights(SPEED_BARS)))
        self.assertEqual(sorted(seen), seen)
        self.assertGreater(len(set(seen)), 20)
        self.assertEqual(20 * 255, seen[-1])

    def test_one_picture_of_the_battery_shows_at_a_time(self):
        """The strip holds 21 pictures from empty to full, so each stands for 5 percent. It never stops between two."""
        self.open(*self.slide(BATTERY_PICTURES, 100, 2100))
        for battery, picture in ((0, 0), (2, 0), (3, 1), (50, 10), (72, 14), (97, 19), (98, 20), (100, 20)):
            self.car(battery=battery, after=0.02)
            self.assertEqual(-100 * picture, self.places[BATTERY_PICTURES].top, battery)

    def test_a_strip_without_its_window_is_left_alone(self):
        self.places[HORIZON_BALL] = Place(0, 0, 40, 368)
        self.open(HORIZON_BALL, TRIP)
        self.car(power=24)
        self.assertEqual(0, self.places[HORIZON_BALL].top)

    def test_the_tire_pressure_reads_as_in_the_car(self):
        for written, wanted in (("3.0Bar", "3.0 bar"), ("43Psi", "43 psi"), ("3.0 bar", "3.0 bar"), ("--", "--"), ("", "")):
            text = ctypes.create_string_buffer(16)
            self.library.as_the_car_writes(written.encode(), text, ctypes.c_size_t(16))
            self.assertEqual(wanted, text.value.decode())

    def test_a_long_tire_text_is_cut(self):
        text = ctypes.create_string_buffer(b"x" * 8, 8)
        self.library.as_the_car_writes(b"123456Bar", text, ctypes.c_size_t(8))
        self.assertEqual("123456 ", text.value.decode())

    def test_the_lamp_for_the_battery_shines_from_15_percent_down(self):
        self.open(BATTERY_LOW)
        for battery, wanted in ((100, False), (16, False), (15, True), (0, True), (50, False)):
            self.car(battery=battery)
            self.assertEqual(wanted, self.visible[BATTERY_LOW], battery)

    def test_the_lamp_for_frost_shines_from_3_degrees_down(self):
        self.open(FROST)
        for temperature, wanted in ((20, False), (4, False), (3, True), (0, True), (-12, True), (5, False)):
            self.car(temperature=temperature)
            self.assertEqual(wanted, self.visible[FROST], temperature)

    def test_the_lamp_for_much_power_shines_from_70_kilowatts_and_does_not_flicker(self):
        """One step of the dial is 1.7 kilowatts, and the interface keeps whole steps."""
        self.open(MUCH_POWER)
        for steps, wanted in ((0, False), (41, False), (42, True), (40, True), (38, False), (41, False), (84, True), (-84, False)):
            self.car(power=steps)
            self.assertEqual(wanted, self.visible[MUCH_POWER], steps)

    def test_ready_shines_only_while_the_car_stands_in_reverse_or_drive(self):
        self.open(READY)
        for gear, speed, wanted in ((PARK, 0, False), (REVERSE, 0, True), (NEUTRAL, 0, False), (DRIVE, 0, True), (DRIVE, 1, False), (REVERSE, 3, False)):
            self.car(gear=gear, speed=speed)
            self.assertEqual(wanted, self.visible[READY], (gear, speed))

    def test_running_shines_only_while_the_car_rolls_forward_in_drive(self):
        self.open(RUNNING)
        for gear, speed, wanted in ((PARK, 0, False), (DRIVE, 0, False), (DRIVE, 1, True), (NEUTRAL, 30, False), (REVERSE, 3, False)):
            self.car(gear=gear, speed=speed)
            self.assertEqual(wanted, self.visible[RUNNING], (gear, speed))

    def test_the_sign_for_reverse_shines_whether_the_car_rolls_or_not(self):
        self.open(REVERSING)
        for gear, speed, wanted in ((REVERSE, 0, True), (REVERSE, 3, True), (DRIVE, 3, False), (NEUTRAL, 0, False), (PARK, 0, False)):
            self.car(gear=gear, speed=speed)
            self.assertEqual(wanted, self.visible[REVERSING], (gear, speed))

    def rounds_in_a_second(self, **values):
        self.open(ROLLING_WHEEL)
        self.car(after=0.02, **values)
        seen = []
        for _ in range(51):
            self.car(after=0.02, **values)
            seen.append(self.angle.get(ROLLING_WHEEL, 0))
        return sum((after - before + 180) % 360 - 180 for before, after in zip(seen, seen[1:])) / 360

    def test_a_wheel_rolls_as_fast_as_the_car_and_backwards_in_reverse(self):
        self.assertAlmostEqual(1, self.rounds_in_a_second(gear=DRIVE, speed=100), delta=.02)
        self.assertAlmostEqual(.5, self.rounds_in_a_second(gear=DRIVE, speed=50), delta=.02)
        self.assertAlmostEqual(.3, self.rounds_in_a_second(gear=NEUTRAL, speed=30), delta=.02)
        self.assertAlmostEqual(-.1, self.rounds_in_a_second(gear=REVERSE, speed=10), delta=.02)

    def test_a_wheel_rests_while_the_car_stands(self):
        self.assertEqual(0, self.rounds_in_a_second(gear=DRIVE, speed=0))

    def test_the_sign_for_neutral_shines_whether_the_car_rolls_or_not(self):
        self.open(NEUTRAL_SIGN)
        for gear, speed, wanted in ((NEUTRAL, 0, True), (NEUTRAL, 30, True), (DRIVE, 0, False), (PARK, 0, False)):
            self.car(gear=gear, speed=speed)
            self.assertEqual(wanted, self.visible[NEUTRAL_SIGN], (gear, speed))

    def test_an_n_takes_the_place_of_the_speed_only_while_the_car_stands(self):
        self.open(STANDING_IN_NEUTRAL, SPEED_WINDOW)
        for gear, speed, n_shows in ((NEUTRAL, 0, True), (NEUTRAL, 1, False), (NEUTRAL, 0, True), (DRIVE, 0, False), (PARK, 0, False)):
            self.car(gear=gear, speed=speed)
            self.assertEqual((n_shows, not n_shows), (self.visible[STANDING_IN_NEUTRAL], self.visible[SPEED_WINDOW]), (gear, speed))

    def test_a_look_without_an_n_keeps_its_speed(self):
        self.open(SPEED_WINDOW, TRIP)
        self.visible[SPEED_WINDOW] = True
        self.car(gear=NEUTRAL)
        self.assertTrue(self.visible[SPEED_WINDOW])

    def test_the_brightness_goes_from_nothing_to_a_hundred(self):
        for light, wanted in ((0, 0), (11, 0), (34, 12), (55, 23), (200, 100), (255, 100)):
            self.open(LIGHT_NEEDLE, DIALS)
            self.written = MakerString(b"light 0 100 200", 15)
            self.car(brightness=light)
            self.assertAlmostEqual(2 * wanted, self.angle[LIGHT_NEEDLE], delta=1, msg=light)

    def test_the_brightness_is_written_in_digits(self):
        for part in LIGHT_COUNTER:
            self.places[part] = Place(0, 0, 20, 440)
        self.open(*LIGHT_COUNTER)
        self.car(brightness=55)
        self.assertEqual([0, -2 * 40, -3 * 40], [self.places[part].top for part in LIGHT_COUNTER])

    def test_the_distance_covers_the_speed_only_for_a_moment_after_it_was_set(self):
        self.open(DISTANCE_OVER_THE_SPEED, DISTANCE_ONLY_WHILE_SET, DISTANCE, DISTANCE_NUMBER, NUMBER_WINDOW, *DISTANCE_MARKS)
        shown = lambda: (self.visible[DISTANCE], self.visible[NUMBER_WINDOW])
        self.car(distance=3)
        self.assertEqual((False, False), shown())
        self.car(distance=4)
        self.assertEqual((True, True), shown())
        self.car(distance=4, after=3.5)
        self.assertEqual((True, True), shown())
        self.car(distance=4, after=1)
        self.assertEqual((False, False), shown())

    def test_an_open_door_goes_before_the_distance_over_the_speed(self):
        self.open(DOORS_OVER_THE_SPEED, DISTANCE_OVER_THE_SPEED, DISTANCE_ONLY_WHILE_SET, DOOR_CAR, OWN_TRUNK, DISTANCE, *DISTANCE_MARKS)
        self.car(distance=3)
        self.car(distance=4, doors=TRUNK_IS_OPEN)
        self.assertEqual((False, True), (self.visible[DISTANCE], self.visible[DOOR_CAR]))

    def test_an_open_door_over_the_speed_takes_turns_with_it_while_driving(self):
        """An open door on the road matters more than the speed, so it comes first, but the speed has to stay readable."""
        self.open(DOORS_OVER_THE_SPEED, DOOR_CAR, OWN_TRUNK)
        self.settle(speed=87)
        self.car(speed=87, after=1.3)
        strengths = []
        for _ in range(200):
            self.car(speed=87, doors=TRUNK_IS_OPEN, after=0.02)
            strengths.append(self.alpha[DOOR_CAR] if self.visible[DOOR_CAR] else 0)
        self.assertEqual([255, 0, 255, 0], [strengths[at] for at in (45, 95, 145, 195)])
        self.assertTrue(set(strengths) - {0, 255}, "it fades")
        self.settle(doors=TRUNK_IS_OPEN)
        for _ in range(100):
            self.car(doors=TRUNK_IS_OPEN, after=0.02)
            self.assertEqual(255, self.alpha[DOOR_CAR], "while the car stands it stays")

    def test_an_open_door_blinks_in_its_own_place_while_driving(self):
        self.open(DOORS_STAY, DOOR_CAR, OWN_LEFT_FRONT, OWN_TRUNK)
        for speed, wanted in ((0, {True}), (87, {True, False})):
            self.settle(speed=speed)
            self.car(speed=speed, after=.7)
            seen = []
            for _ in range(100):
                self.car(speed=speed, doors=TRUNK_IS_OPEN, after=0.02)
                seen.append(self.visible[OWN_TRUNK])
                self.assertEqual((True, False), (self.visible[DOOR_CAR], self.visible[OWN_LEFT_FRONT]))
            self.assertEqual((wanted, True), (set(seen), seen[0]), "it begins with the door")

    def test_the_lowest_tire_counts(self):
        self.places |= {TIRE_WINDOW: Place(0, 0, 40, 30), **{strip: Place(0, 0, 20, 330) for strip in TIRE_COUNTER}}
        self.open(TIRE_NEEDLE, TIRE_WINDOW, *TIRE_COUNTER, LOW_TIRE, DIALS)
        self.written = MakerString(b"tire 1.5 3.5 200", 16)
        self.assertTrue(self.library.find_extras(self.at, ctypes.byref(self.maker), P(1)))
        for tires, pressure, low in (((290, 300, 290, 310), 2.9, False), ((290, 300, 295, 310), 2.9, False), ((290, 280, 290, 310), 2.8, True), ((290, 300, 295, 310), 2.9, True), ((300, 300, 310, 310), 3.0, False), ((290, 0, 290, 310), 2.9, False), ((0, 0, 0, 0), 0, False)):
            self.settle(tires=tires)
            self.assertAlmostEqual(max(0, (pressure - 1.5) * 100), self.angle[TIRE_NEEDLE], delta=.2)
            self.assertEqual([-int(digit) * 30 for digit in f"{pressure:.1f}".replace(".", "")], [self.places[strip].top for strip in TIRE_COUNTER], tires)
            self.assertEqual(low, self.visible[LOW_TIRE], tires)

    def test_bars_fill_with_the_pressure_of_the_lowest_tire(self):
        self.open(*TIRE_BARS, DIALS)
        self.written = MakerString(b"tire 2 4 100", 12)
        self.assertTrue(self.library.find_extras(self.at, ctypes.byref(self.maker), P(1)))
        for pressure, lit in ((150, 0), (200, 0), (240, 2), (300, 5), (400, 10), (430, 10)):
            self.settle(tires=(pressure, *[max(pressure, 360)] * 3))
            self.assertEqual([at < lit for at in range(10)], [self.visible[bar] for bar in TIRE_BARS], pressure)

    def test_the_signs_for_the_tires_do_not_flicker(self):
        signs = LOW_TIRE, LOW_TIRE_LAMP, FLAT_TIRE, FLAT_TIRE_LAMP
        self.open(*signs)
        for pressure, amber, red in ((290, False, False), (289, True, False), (291, True, False), (294, True, False), (295, False, False), (291, False, False),
                                     (235, True, False), (234, False, True), (239, False, True), (240, True, False), (295, False, False),
                                     (374, False, False), (375, True, False), (371, True, False), (370, False, False), (374, False, False)):
            self.car(tires=(300, pressure, 300, 300))
            self.assertEqual([amber, amber, red, red], [self.visible[sign] for sign in signs], pressure)

    def test_a_flat_tire_matters_more_than_one_with_too_much_air(self):
        self.open(LOW_TIRE, FLAT_TIRE)
        for tires, amber, red in (((400, 300, 300, 300), True, False), ((400, 200, 300, 300), False, True), ((400, 0, 0, 0), True, False), ((0, 0, 0, 0), False, False)):
            self.car(tires=tires)
            self.assertEqual((amber, red), (self.visible[LOW_TIRE], self.visible[FLAT_TIRE]), tires)

    def test_the_tire_with_too_much_air_shows_unless_another_one_is_low(self):
        self.places |= {TIRE_WINDOW: Place(0, 0, 40, 30), **{strip: Place(0, 0, 20, 330) for strip in TIRE_COUNTER}}
        self.open(TIRE_WINDOW, *TIRE_COUNTER)
        for tires, shown in (((300, 310, 320, 330), "30"), ((300, 390, 320, 330), "39"), ((280, 390, 320, 330), "28"), ((300, 310, 320, 330), "30")):
            self.settle(tires=tires)
            self.assertEqual([-int(digit) * 30 for digit in shown], [self.places[strip].top for strip in TIRE_COUNTER], tires)

    def test_the_cup_comes_after_two_hours_of_driving_and_goes_after_a_rest(self):
        self.open(TAKE_A_BREAK)
        minutes = lambda count, **car: [self.car(after=1, **car) for _ in range(60 * count)][-1]
        minutes(100, gear=DRIVE, speed=90)
        minutes(5, gear=PARK)
        minutes(19, gear=DRIVE)
        self.assertFalse(self.visible[TAKE_A_BREAK])
        minutes(2, gear=DRIVE)
        self.assertTrue(self.visible[TAKE_A_BREAK])
        minutes(14, gear=PARK)
        self.assertTrue(self.visible[TAKE_A_BREAK], "a short stop is no rest")
        minutes(2, gear=PARK)
        self.assertFalse(self.visible[TAKE_A_BREAK])

    def test_another_screen_goes_on_counting_the_driving_time(self):
        for _ in range(3):
            self.open(TAKE_A_BREAK)
            for _ in range(41 * 60):
                self.car(after=1, gear=DRIVE)
        self.assertTrue(self.visible[TAKE_A_BREAK])

    def test_a_long_time_without_values_is_a_rest(self):
        self.open(TAKE_A_BREAK)
        for _ in range(121 * 60):
            self.car(after=1, gear=DRIVE)
        self.assertTrue(self.visible[TAKE_A_BREAK])
        self.car(after=3600, gear=DRIVE)
        self.assertFalse(self.visible[TAKE_A_BREAK])

    def test_numbers_take_the_colour_of_their_warning(self):
        for usual, lit, window, calm, warned in ((BATTERY, LIT_BATTERY, LIT_BATTERY_WINDOW, {"battery": 16}, {"battery": 15}), (OUTSIDE, LIT_OUTSIDE, LIT_OUTSIDE_WINDOW, {"temperature": 4}, {"temperature": 3}),
                                                 (POWER_COUNTER, LIT_POWER, LIT_POWER_WINDOW, {"power": 300}, {"power": -300})):
            second = lambda strips: [strip + 100 for strip in strips]
            parts = [*usual, *second(usual), *lit, *second(lit)]
            self.places |= {part: Place(0, 0, 20, 60 if part % 100 in (strips[0] % 100 for strips in (OUTSIDE, LIT_OUTSIDE, POWER_COUNTER, LIT_POWER)) else 330) for part in parts} | {window: Place(0, 0, 60, 30)}
            for fades in (True, False):
                self.open(window, *(parts if fades else [*usual, *lit]))
                light = lambda strip: self.alpha.get(strip, 255) if self.visible.get(strip) else 0
                strength = lambda strips: max(light(strip) for strip in (*strips, *second(strips)))
                shown = lambda strips: [self.places[max((strip, strip + 100), key=light) if fades else strip].top for strip in strips]
                self.settle(**calm)
                self.assertFalse(self.visible[window])
                if fades:
                    self.assertEqual((255, 0), (strength(usual), strength(lit)))
                numbers = shown(usual)
                self.settle(**warned)
                self.assertTrue(self.visible[window])
                self.assertNotEqual(numbers, shown(lit), "the new number, not the one before")
                if not fades:
                    self.assertEqual(shown(usual), shown(lit))
                if fades:
                    self.assertEqual((0, 255), (strength(usual), strength(lit)))

    def test_bars_take_the_colour_of_their_warning(self):
        self.open(*BATTERY_BARS, *LOW_BATTERY_BARS, *TEMPERATURE_BARS[4:], *FROST_BARS[4:])
        lit = lambda bars: [self.alpha[bar] > 0 and self.visible[bar] for bar in bars].count(True)
        for battery, temperature, wanted in ((72, 20, (11, 0, 8, 0)), (15, 3, (0, 3, 0, 5)), (4, -18, (0, 1, 0, 1)), (16, 4, (3, 0, 5, 0))):
            self.settle(battery=battery, temperature=temperature)
            self.assertEqual(wanted, tuple(map(lit, (BATTERY_BARS, LOW_BATTERY_BARS, TEMPERATURE_BARS[4:], FROST_BARS[4:]))), (battery, temperature))

    def test_fine_steps_grow_from_zero_to_both_sides(self):
        self.open(*POWER_STEPS)
        lit = lambda: [at for at, step in enumerate(POWER_STEPS) if self.visible[step] and self.alpha[step] == 255]
        self.settle(power=0)
        self.assertEqual([], lit())
        self.settle(power=100)
        self.assertEqual([*range(16, 48)], lit())
        self.settle(power=-300)
        self.assertEqual([*range(16)], lit())
        self.settle(power=6)
        self.assertEqual([*range(16, 16 + 7)], lit(), "10 kilowatts stand at a quarter of the way")

    def test_the_scale_is_red_from_the_limit_to_its_end(self):
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, LIMIT_TO_THE_END, *LIMIT_LINES)
        lit = lambda: [(line - LIMIT_LINES[0] + 1) * 5 for line in LIMIT_LINES if self.visible[line]]
        self.visible[MAKERS_LIMIT_SIGN] = True
        for limit in (130, 50):
            self.settle(limit=limit)
            self.assertEqual([*range(limit + 5, HIGHEST_STOP + 1, 5)], lit())
        self.settle(limit=155)
        self.assertEqual([], lit())

    def test_a_scale_of_light_is_red_only_as_far_as_the_car_is_too_fast(self):
        self.open(MAKERS_LIMIT_SIGN, LIMIT_WINDOW, LIMIT_TO_THE_SPEED, *LIMIT_LINES)
        lit = lambda: [(line - LIMIT_LINES[0] + 1) * 5 for line in LIMIT_LINES if self.visible[line]]
        self.visible[MAKERS_LIMIT_SIGN] = True
        for speed, red in ((0, [105]), (100, [105]), (109, [105]), (110, [105, 110]), (121, [105, 110, 115, 120]), (240, [*range(105, HIGHEST_STOP + 1, 5)])):
            self.settle(limit=100, speed=speed)
            self.assertEqual(red, lit(), speed)
        self.settle(limit=155, speed=200)
        self.assertEqual([], lit())

    def test_the_flag_climbs_with_its_number(self):
        self.places |= {POWER_RAIL: Place(0, 100, 10, 200), POWER_FLAG: Place(300, 0, 80, 40), POWER_WINDOW: Place(320, 0, 50, 20)}
        self.open(POWER_RAIL, POWER_FLAG, POWER_WINDOW)
        middle = lambda part: self.places[part].top + self.places[part].height / 2
        for power, wanted in ((0, 200), (100, 100), (-300, 300)):
            self.settle(power=power)
            self.assertEqual([wanted] * 2, [middle(part) for part in (POWER_FLAG, POWER_WINDOW)], power)

    def test_nothing_happens_without_new_values(self):
        self.open(ROAD, TRIP)
        self.car(gear=PARK, new=0)
        self.assertEqual(({}, {}), (self.alpha, self.shown))


INTERFACE = ROOT / "captures/2026-12-26_first/res/lib/libzkgui.so"
DRAWING = ROOT / "captures/2026-12-26_first/rootfs/libeasyui.so"
PHONE_LINK = ROOT / "captures/2026-12-26_first/res/lib/liblylink.so"


@unittest.skipUnless(INTERFACE.exists() and (ROOT / "build/starter.so").exists(), "needs the copy of the display and tools/build_helper.py")
class Starter(unittest.TestCase):
    def offers(self, *files):
        from elftools.elf.elffile import ELFFile
        found = set()
        for path in files:
            with open(path, "rb") as file:
                found |= {symbol.name for symbol in ELFFile(file).get_section_by_name(".dynsym").iter_symbols()
                          if symbol["st_shndx"] != "SHN_UNDEF"}
        return found

    def test_the_interface_has_every_function_the_starter_looks_for(self):
        import re
        wanted = set(re.findall(rb"_ZN?K?[0-9]\w+", (ROOT / "build/starter.so").read_bytes()))
        self.assertGreaterEqual(len(wanted), 17)
        wanted |= {b"zk_font_deinit", b"zk_font_set_truetype", b"zk_font_init"}
        self.assertEqual(set(), {name.decode() for name in wanted} - self.offers(INTERFACE, DRAWING, PHONE_LINK))

    def test_the_starter_stands_in_front_of_fourteen_functions_only(self):
        makers = {name for name in self.offers(ROOT / "build/starter.so") if name in self.offers(INTERFACE, DRAWING, PHONE_LINK)}
        self.assertEqual({"_Z22SetCarplayDayNightModeh", "_Z34registerProtocolDataUpdateListenerPFvRK13SProtocolDataE", "_Z36unregisterProtocolDataUpdateListenerPFvRK13SProtocolDataE",
                          "_ZN7navibar8onCreateEv", "_ZN7navibar7onClickEP6ZKBase", "_ZN6lylink7ILyLink11getInstanceEv", "_Z13onPhoneHitDisv",
                          "_ZN17phonelinkActivity8onCreateEv", "_ZN15daymodeActivity8onCreateEv", "_ZN17nightmodeActivity8onCreateEv",
                          "_ZThn4_N17phonelinkActivity7onTimerEi", "_ZThn4_N15daymodeActivity7onTimerEi", "_ZThn4_N17nightmodeActivity7onTimerEi",
                          "_ZN19CanDisPlayNameSpace6CanDis10TirePreDisENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEP10ZKTextViewS8_"},
                         {name for name in makers if name.startswith("_Z")})
        self.assertEqual(set(), {name for name in makers if not name.startswith("_") })

    def test_the_window_for_the_phone_is_written_where_the_interface_keeps_its_own(self):
        """The starter knows the place only as a distance from the start of the interface."""
        import re
        from elftools.elf.elffile import ELFFile
        place = int(re.search(r"PHONE_LINK = (0x[0-9a-f]+)", (ROOT / "helper/starter.c").read_text(encoding="utf-8")).group(1), 16)
        with open(INTERFACE, "rb") as file:
            kept = [(section["sh_addr"], section["sh_addr"] + section["sh_size"]) for section in map(ELFFile(file).get_section_by_name, (".data", ".bss"))]
        self.assertTrue(any(start <= place and place + 0x2c <= end for start, end in kept), kept)


if __name__ == "__main__":
    unittest.main()
