import ctypes
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from read_values import messages
from tests.test_correct import battery_message, message, odometer_message

LIBRARY = ROOT / "build" / "demo.dll"
PARK, DRIVE = 1, 4


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY),
                    *(str(ROOT / "helper" / source) for source in ("demo.c", "message.c"))], check=True)


def gear_message(gear):
    return message(0x14, bytes([gear, 0, 0x60, 0, 0x1E, 3, 7, 0, 0]))


def speed_message(kmh=0):
    """As the relay passes it on, in hundredths of km/h and once more in digits."""
    return message(0x18, bytes(4) + (kmh * 100).to_bytes(4, "big") + bytes([kmh]))


class Demo(unittest.TestCase):
    """The demo moves needles and numbers in a parked car, to look at them without driving."""

    def setUp(self):
        self.library = ctypes.CDLL(str(LIBRARY))
        self.library.demo_size.restype = ctypes.c_size_t
        self.state = ctypes.create_string_buffer(self.library.demo_size())
        self.seconds = 50.0

    def pass_on(self, sent, after=0.1):
        self.seconds += after
        data = ctypes.create_string_buffer(sent, len(sent))
        self.library.move_everything(self.state, data, ctypes.c_size_t(len(sent)), ctypes.c_double(self.seconds))
        return data.raw

    def speeds(self, seconds):
        for _ in range(seconds * 10):
            (_, payload), = messages(self.pass_on(speed_message()))
            yield int.from_bytes(payload[4:8], "big") / 100, payload[8], int.from_bytes(payload[:4], "big", signed=True) / 100

    def test_nothing_moves_before_the_car_says_it_is_parked(self):
        for sent in (speed_message(), battery_message(72), gear_message(DRIVE), speed_message()):
            self.assertEqual(sent, self.pass_on(sent))

    def test_speed_and_power_sweep_their_dials_in_park(self):
        self.pass_on(gear_message(PARK))
        seen = list(self.speeds(60))
        speeds, digits, power = zip(*seen)
        self.assertLess(min(speeds), 5)
        self.assertGreater(max(speeds), 135)
        self.assertLessEqual(max(speeds), 240)
        self.assertLess(min(power), -30)
        self.assertGreater(max(power), 50)
        self.assertLess(max(abs(after - before) for before, after in zip(speeds, speeds[1:])), 6)
        for speed, digit, _ in seen:
            self.assertEqual(int(speed), digit)

    def test_trip_range_and_battery_change(self):
        self.pass_on(gear_message(PARK))
        seen = set()
        for _ in range(30):
            (_, payload), = messages(self.pass_on(odometer_message(41_362_000), after=1))
            seen.add((payload[4:8], payload[8:10]))
        self.assertGreater(len({trip for trip, _ in seen}), 20)
        self.assertGreater(len({left for _, left in seen}), 5)

    def test_the_speed_limit_changes_and_the_doors_and_the_distance_stay(self):
        """So that the warning can be seen in a parked car."""
        limits = set()
        for _ in range(60):
            (_, payload), = messages(self.pass_on(gear_message(PARK), after=1))
            limits.add(payload[4])
            self.assertEqual(gear_message(PARK), message(0x14, payload[:4] + b"\x1e" + payload[5:]))
        self.assertGreater(len(limits), 1)
        self.assertLess(min(limits), 136)

    def test_the_odometer_always_stays_what_the_car_sent(self):
        self.pass_on(gear_message(PARK))
        for _ in range(100):
            (_, payload), = messages(self.pass_on(odometer_message(41_362_000), after=1))
            self.assertEqual(41_362_000, int.from_bytes(payload[:4], "big"))

    def test_leaving_park_ends_it_for_good(self):
        self.pass_on(gear_message(PARK))
        self.assertNotEqual(speed_message(), self.pass_on(speed_message(), after=5))
        self.pass_on(gear_message(DRIVE))
        self.pass_on(gear_message(PARK))
        for sent in (speed_message(), odometer_message(41_362_000)):
            self.assertEqual(sent, self.pass_on(sent, after=5))

    def test_a_moving_car_ends_it_for_good(self):
        self.pass_on(gear_message(PARK))
        for sent in (speed_message(3), speed_message(0)):
            self.assertEqual(sent, self.pass_on(sent, after=5))

    def test_works_through_several_messages_at_once(self):
        sent = gear_message(PARK) + speed_message() + battery_message(72) + b"\x00\x55" + speed_message()
        passed = self.pass_on(sent, after=5)
        self.assertEqual(len(sent), len(passed))
        self.assertEqual([0x14, 0x18, 0x12, 0x18], [command for command, _ in messages(passed)])


if __name__ == "__main__":
    unittest.main()
