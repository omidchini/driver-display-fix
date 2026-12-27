import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from read_values import from_adb, messages, values


def message(command, payload):
    body = bytes([0x55, 0xAA, 0xFF, command, 0, len(payload)]) + payload
    return body + bytes([(sum(body) + 1) & 0xFF])


class ReadValues(unittest.TestCase):
    def test_reads_a_message_recorded_from_the_display(self):
        recorded = bytes.fromhex("55aaff15000800000000000000001c")
        self.assertEqual([(0x15, bytes(8))], list(messages(recorded)))

    def test_power_keeps_its_sign(self):
        data = message(0x18, bytes.fromhex("ffffdf300000006401"))
        self.assertEqual([("power", -84.0)], list(values(data)))

    def test_odometer_and_range(self):
        data = message(0x11, bytes.fromhex("00c105b9000000000099"))
        self.assertEqual([("odometer_km", 12649.913), ("range_miles", 153)], list(values(data)))

    def test_battery(self):
        self.assertEqual([("battery_percent", 100)], list(values(message(0x12, bytes([0, 0, 0, 100])))))

    def test_a_damaged_message_is_skipped_and_the_next_one_is_read(self):
        damaged = bytearray(message(0x12, bytes([0, 0, 0, 100])))
        damaged[9] = 85
        self.assertEqual([("battery_percent", 47)], list(values(bytes(damaged) + message(0x12, bytes([0, 0, 0, 47])))))

    def test_restores_line_ends_that_adb_changed(self):
        self.assertEqual(b"\x00\x0a\x01", from_adb(b"\x00\x0d\x0d\x0a\x01"))


if __name__ == "__main__":
    unittest.main()
