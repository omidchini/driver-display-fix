import ctypes
import pathlib
import struct
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "build" / "extras.dll"
TRIP, TIME, TEMPERATURE, POWER, CHARGING, ROAD, HORIZON = range(50101, 50108)
DOOR_CAR = 50110
SPEED_NEEDLE, POWER_NEEDLE, BATTERY_NEEDLE, TEMPERATURE_NEEDLE = range(90101, 90105)
MAKERS_OWN = 50001
LEFT_FRONT_DOOR, TRUNK = 50035, 50040
LEFT_FRONT_IS_OPEN = 0x80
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
                ("get_text", ctypes.CFUNCTYPE(P, P)), ("is_visible", ctypes.CFUNCTYPE(ctypes.c_bool, P))]


SHOW_TIRE = ctypes.CFUNCTYPE(ctypes.c_int, P, P, P, P)


def build(library):
    library.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared",
                    "-o", str(library), *(str(ROOT / "helper" / source) for source in ("extras.c", "wheels.c"))], check=True)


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
        self.alpha, self.shown, self.angle = {}, {}, {}
        value = lambda values, offset, form: struct.unpack(form, ctypes.string_at(values + offset, struct.calcsize(form)))[0]
        self.maker = Maker(*(kind(call) for (_, kind), call in zip(Maker._fields_, (
            lambda screen, part: part if part in self.visible else None,
            self.visible.__setitem__,
            self.alpha.__setitem__,
            self.move,
            lambda part: ctypes.addressof(self.places[part]),
            lambda values: None,
            lambda values, which, part: self.shown.__setitem__(part, (which[0].text.decode(), which[0].size, value(values, 0x34, "<i"))),
            lambda values, part: self.shown.__setitem__(part, value(values, 0x28, "<b")),
            lambda values, part: self.shown.__setitem__(part, "time"),
            lambda part, angle: self.angle.__setitem__(part, round(angle, 1)),
            lambda part, text: self.shown.__setitem__(part, text.decode()),
            lambda part: ctypes.addressof(self.written),
            lambda part: self.visible[part],
        ))))
        self.extras = ctypes.create_string_buffer(self.library.extras_size() + 8)
        self.at = P(ctypes.addressof(self.extras) + -ctypes.addressof(self.extras) % 8)
        return self.library.find_extras(self.at, ctypes.byref(self.maker), P(1))

    def move(self, part, place):
        self.moves += 1
        self.places[part] = Place(*(getattr(place[0], name) for name, _ in Place._fields_))

    def car(self, gear=DRIVE, power=0, trip=0, temperature=0, new=1, after=0.1, speed=0, battery=0, left=0, miles=0, doors=0, odometer=0, limit=0):
        self.seconds += after
        car = bytearray(160)
        car[0] = new
        car[0x41] = battery
        car[0x30] = doors
        for offset, number in ((0x08, speed), (0x14, power), (0x1C, gear), (0x24, left), (0x28, trip), (0x2C, odometer), (0x3C, miles), (0x34, limit)):
            struct.pack_into("<i", car, offset, number)
        struct.pack_into("<b", car, 0x5C, temperature)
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
        self.car(power=42)
        self.assertEqual(((200, 150), None), (self.bar(POWER), self.bar(CHARGING)))
        self.car(power=-42)
        self.assertEqual((None, (110, 90)), (self.bar(POWER), self.bar(CHARGING)))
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

    def test_the_power_needle_turns_back_while_charging(self):
        self.open(POWER_NEEDLE)
        for power, angle in ((0, 0), (42, 85), (84, 170), (99, 170), (-42, -35), (-84, -70), (-99, -70)):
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

    def test_the_tire_pressure_reads_as_in_the_car(self):
        for written, wanted in (("3.0Bar", "3.0 bar"), ("43Psi", "43 psi"), ("3.0 bar", "3.0 bar"), ("--", "--"), ("", "")):
            text = ctypes.create_string_buffer(16)
            self.library.as_the_car_writes(written.encode(), text, ctypes.c_size_t(16))
            self.assertEqual(wanted, text.value.decode())

    def test_a_long_tire_text_is_cut(self):
        text = ctypes.create_string_buffer(b"x" * 8, 8)
        self.library.as_the_car_writes(b"123456Bar", text, ctypes.c_size_t(8))
        self.assertEqual("123456 ", text.value.decode())

    def test_nothing_happens_without_new_values(self):
        self.open(ROAD, TRIP)
        self.car(gear=PARK, new=0)
        self.assertEqual(({}, {}), (self.alpha, self.shown))


INTERFACE = ROOT / "captures/2026-12-26_first/res/lib/libzkgui.so"
DRAWING = ROOT / "captures/2026-12-26_first/rootfs/libeasyui.so"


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
        self.assertEqual(set(), {name.decode() for name in wanted} - self.offers(INTERFACE, DRAWING))

    def test_the_starter_stands_in_front_of_eleven_functions_only(self):
        makers = {name for name in self.offers(ROOT / "build/starter.so") if name in self.offers(INTERFACE, DRAWING)}
        self.assertEqual({"_Z34registerProtocolDataUpdateListenerPFvRK13SProtocolDataE", "_Z36unregisterProtocolDataUpdateListenerPFvRK13SProtocolDataE",
                          "_ZN7navibar8onCreateEv", "_ZN7navibar7onClickEP6ZKBase",
                          "_ZN17phonelinkActivity8onCreateEv", "_ZN15daymodeActivity8onCreateEv", "_ZN17nightmodeActivity8onCreateEv",
                          "_ZThn4_N17phonelinkActivity7onTimerEi", "_ZThn4_N15daymodeActivity7onTimerEi", "_ZThn4_N17nightmodeActivity7onTimerEi",
                          "_ZN19CanDisPlayNameSpace6CanDis10TirePreDisENSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEP10ZKTextViewS8_"},
                         {name for name in makers if name.startswith("_Z")})
        self.assertEqual(set(), {name for name in makers if not name.startswith("_") })


if __name__ == "__main__":
    unittest.main()
