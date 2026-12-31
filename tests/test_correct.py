import ctypes
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from read_values import from_adb, messages, values

LIBRARY = ROOT / "build" / "correct.dll"
RECORDING = ROOT / "captures" / "2026-12-26_first" / "serial2_rolling.raw"
STEP = 0.1


def message(command, payload):
    body = bytes([0x55, 0xAA, 0xFF, command, 0, len(payload)]) + payload
    return body + bytes([(sum(body) + 1) & 0xFF])


def range_message(miles):
    return message(0x11, bytes(8) + miles.to_bytes(2, "big"))


def odometer_message(metres):
    return message(0x11, metres.to_bytes(4, "big") + bytes(4) + (153).to_bytes(2, "big"))


def battery_message(percent):
    return message(0x12, bytes([0, 0, 0, percent]))


def tire_message(*kilopascals):
    return message(0x15, b"".join(value.to_bytes(2, "big") for value in kilopascals))


def power_message(power, kmh):
    """The chip sends the speed twice: as the angle of the maker's needle, 1.2 degrees for each km/h, and in digits."""
    return message(0x18, (power * 100).to_bytes(4, "big", signed=True) + (kmh * 120).to_bytes(4, "big") + bytes([kmh]))


class FullRange(unittest.TestCase):
    """The owner writes down what the car shows, percent and distance together. Whatever cannot be right counts as nothing."""

    def full_range(self, text):
        library = ctypes.CDLL(str(LIBRARY))
        library.full_range_from.restype = ctypes.c_double
        return library.full_range_from(text)

    def test_reads_percent_and_distance_in_any_order_and_unit(self):
        for text in (b"72 % 388 km", b"388km 72%", b"battery 72 %\r\nrange 388 KM\r\n", b"72,0 % 388,0 km", b"\xef\xbb\xbf72 % 388 km", b"72 % 241.1 miles", b"241.1 mi, 72 %"):
            self.assertAlmostEqual(337, self.full_range(text), delta=0.3, msg=text)

    def test_the_range_at_100_percent_is_the_full_range(self):
        self.assertAlmostEqual(336.2, self.full_range(b"100 % 541 km"), delta=0.1)

    def test_nonsense_counts_as_nothing(self):
        for text in (b"", b"km %", b"72 %", b"388 km", b"72 388", b"5 % 30 km", b"72 % 3 km", b"72 % 4000 km", b"130 % 388 km", b"72 % 388", b"-72 % 388 km", b"nan % inf km"):
            self.assertEqual(0, self.full_range(text), text)


def setUpModule():
    """Windows does not let a library be written again while an earlier test still holds it."""
    if LIBRARY.exists() and LIBRARY.stat().st_mtime > max(source.stat().st_mtime for source in (ROOT / "helper").iterdir()):
        return
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared",
                    "-o", str(LIBRARY), *(str(ROOT / "helper" / source) for source in ("correct.c", "message.c"))], check=True)


class Remembered(ctypes.Structure):
    _fields_ = [("odometer_metres", ctypes.c_uint32), ("tires", ctypes.c_uint16 * 4)]


class Correct(unittest.TestCase):
    def setUp(self):
        self.library = ctypes.CDLL(str(LIBRARY))
        self.library.correct.restype = ctypes.c_size_t
        self.library.corrector_size.restype = ctypes.c_size_t
        self.state = ctypes.create_string_buffer(self.library.corrector_size())
        self.seconds = 0.0

    def correct(self, data):
        self.seconds += STEP
        out = ctypes.create_string_buffer(len(data) + 1024)
        size = self.library.correct(self.state, data, ctypes.c_size_t(len(data)), out, ctypes.c_double(self.seconds))
        return out.raw[:size]

    def drive(self, speeds, shown=84):
        return [value for kmh in speeds for name, value in values(self.correct(power_message(shown, kmh))) if name == "power"]

    def remember(self, metres, tires=(0, 0, 0, 0)):
        self.library.remember(self.state, ctypes.byref(Remembered(metres, tires)))

    def test_battery_follows_the_range(self):
        """What the car's own app said at each range, in miles."""
        for miles, percent in ((115, 35), (148, 45), (153, 46), (195, 59), (241, 72), (267, 80)):
            self.correct(range_message(miles))
            self.assertEqual([("battery_percent", percent)], list(values(self.correct(battery_message(100)))), miles)

    def test_battery_follows_the_full_range_of_this_car(self):
        self.library.expect_full_range(self.state, ctypes.c_double(250))
        for miles, percent in ((250, 100), (125, 51), (0, 2)):
            self.correct(range_message(miles or 1))
            self.assertEqual([("battery_percent", percent)], list(values(self.correct(battery_message(100)))), miles)

    def test_battery_stays_at_100_on_a_range_above_the_expected_full_range(self):
        self.correct(range_message(340))
        self.assertEqual([("battery_percent", 100)], list(values(self.correct(battery_message(100)))))

    def test_battery_is_left_alone_until_a_range_arrives(self):
        self.assertEqual(battery_message(100), self.correct(battery_message(100)))

    def odometer(self, metres):
        return next(value for name, value in values(self.correct(odometer_message(metres))) if name == "odometer_km")

    def test_odometer_keeps_the_value_from_the_drive_when_the_chip_falls_back(self):
        for metres in (12649913, 12649914, 12649915, 12649928):
            self.odometer(metres)
        self.assertEqual(12649.928, self.odometer(11875457))
        self.assertEqual(12649.928, self.odometer(11875457))

    def test_odometer_counts_on_after_the_fallback(self):
        for metres in (12649913, 12649914, 12649915, 11875457, 12650100, 12650101):
            self.odometer(metres)
        self.assertEqual(12650.102, self.odometer(12650102))

    def test_a_remembered_odometer_replaces_the_old_one_after_a_restart(self):
        self.remember(12649000)
        self.assertEqual(12649.0, self.odometer(11875457))

    def test_one_wild_odometer_value_is_not_remembered(self):
        for metres in (12649913, 12649914, 12649915, 4000000000, 12649916, 12649917, 12649918):
            self.odometer(metres)
        self.assertEqual(12649.918, self.odometer(11875457))

    def test_the_old_stored_odometer_alone_is_shown_as_it_is(self):
        self.assertEqual([11875.457] * 5, [self.odometer(11875457) for _ in range(5)])

    def test_remembered_tires_fill_in_until_the_car_sends_them(self):
        self.remember(0, (290, 291, 292, 293))
        self.assertEqual(tire_message(290, 291, 292, 307), self.correct(tire_message(0, 0, 0, 307)))

    def test_a_tire_that_was_never_sent_stays_empty(self):
        self.assertEqual(tire_message(0, 0, 0, 307), self.correct(tire_message(0, 0, 0, 307)))

    def test_a_new_tire_value_replaces_the_remembered_one(self):
        self.remember(0, (290, 291, 292, 293))
        self.correct(tire_message(210, 0, 0, 0))
        self.assertEqual(tire_message(210, 291, 292, 293), self.correct(tire_message(0, 0, 0, 0)))

    def test_only_clear_changes_are_worth_storing(self):
        stored = Remembered(12649000, (290, 291, 292, 293))
        for metres, tires, worth in ((12649999, (293, 291, 292, 290), 0), (12650000, stored.tires, 1),
                                     (12649000, (285, 291, 292, 293), 1), (12649000, (290, 291, 292, 298), 1)):
            now = Remembered(metres, tuple(tires))
            self.assertEqual(worth, self.library.worth_storing(ctypes.byref(now), ctypes.byref(stored)), (metres, tuple(tires)))

    def test_power_is_zero_at_a_standstill(self):
        self.assertEqual([0.0] * 20, self.drive([0] * 20, shown=-84))

    def test_a_switched_off_car_stands_still(self):
        """Recorded in P with the drive system off: 237 km/h, and 255 as the speed in digits."""
        off = message(0x18, bytes.fromhex("0000000000005c94ff"))
        for _ in range(20):
            corrected = self.correct(off)
        self.assertEqual(message(0x18, bytes(9)), corrected)

    def test_the_needle_stands_at_the_speed_in_digits(self):
        for kmh in (1, 30, 50, 130, 200, 255):
            (_, payload), = messages(self.correct(power_message(0, kmh)))
            self.assertEqual((kmh * 100, kmh), (int.from_bytes(payload[4:8], "big"), payload[8]))

    def test_power_moves_smoothly_although_the_speed_comes_in_whole_numbers(self):
        for change in (0.35, -0.35):
            with self.subTest(change):
                shown = self.drive([int(60 + change * i) for i in range(120)])[60:]
                self.assertLessEqual(max(abs(after - before) for before, after in zip(shown, shown[1:])), 2)

    def test_steady_motorway_speed_needs_moderate_power(self):
        self.assertTrue(5 <= self.drive([120] * 100)[-1] <= 20)

    def test_speeding_up_is_positive_and_braking_is_negative(self):
        self.assertGreater(self.drive([30 + i for i in range(40)])[-1], 25)
        self.assertLess(self.drive([70 - i for i in range(40)])[-1], -25)

    def test_power_never_leaves_the_dial(self):
        self.assertEqual(84.0, max(self.drive([i * 5 for i in range(50)])))
        self.assertEqual(-84.0, min(self.drive([250 - i * 5 for i in range(50)])))

    def test_other_messages_pass_unchanged(self):
        other = message(0x14, bytes.fromhex("040060901e03080000")) + message(0x10, b"V0.3.25")
        self.assertEqual(other, self.correct(other))

    def test_damaged_messages_pass_unchanged(self):
        self.correct(range_message(153))
        damaged = battery_message(100)[:-1] + b"\x00"
        self.assertEqual(damaged, self.correct(damaged))

    def test_a_message_cut_in_two_is_corrected(self):
        self.correct(range_message(153))
        cut = battery_message(100)
        self.assertEqual([("battery_percent", 46)], list(values(self.correct(cut[:4]) + self.correct(cut[4:]))))

    def test_noise_is_never_lost_or_overrun(self):
        import random
        noise = random.Random(7)
        data = bytes(noise.choice((0x55, 0xAA, 0xFF, 0x00, noise.randrange(256))) for _ in range(20000))
        out = b"".join(self.correct(data[i:i + 300]) for i in range(0, len(data), 300))
        self.assertTrue(len(data) - 400 <= len(out) <= len(data))

    @unittest.skipUnless(RECORDING.exists(), "the recording is not in the repository")
    def test_the_recorded_drive_comes_out_right(self):
        recording = from_adb(RECORDING.read_bytes())
        out = b"".join(self.correct(recording[i:i + 30]) for i in range(0, len(recording), 30))
        self.assertEqual(len(list(messages(recording))), len(list(messages(out))))
        shown = {}
        for name, value in values(out):
            shown.setdefault(name, []).append(value)
        after_first_range = shown["battery_percent"][1:]
        self.assertLessEqual(set(after_first_range), {46})
        self.assertLess(max(map(abs, shown["power"])), 15)


if __name__ == "__main__":
    unittest.main()
