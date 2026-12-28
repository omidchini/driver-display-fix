import ctypes
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "build" / "colour_numbers.dll"


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY),
                    str(ROOT / "helper" / "colour_numbers.c")], check=True)


def read(text):
    library = ctypes.CDLL(str(LIBRARY))
    library.read_colour_numbers.restype = ctypes.c_bool
    numbers = (ctypes.c_uint32 * 4)(7, 7, 7, 7)
    understood = library.read_colour_numbers(text.encode(), numbers)
    return list(numbers) if understood else None


class ColourNumbers(unittest.TestCase):
    def test_reads_brightness_contrast_hue_and_saturation(self):
        for text in ("42 50 50 100", "42 50 50 100\n", "  42\t50 50 100\r\n"):
            with self.subTest(text):
                self.assertEqual([42, 50, 50, 100], read(text))

    def test_takes_the_lowest_and_the_highest(self):
        self.assertEqual([0, 100, 0, 100], read("0 100 0 100"))

    def test_refuses_what_is_not_four_numbers_from_0_to_100(self):
        for text in ("", "42 50 50", "42 50 50 100 1", "42 50 50 101", "-1 50 50 50", "42 50 fifty 100", "42 50 50 100%",
                     "99999999999999999999 50 50 50"):
            with self.subTest(text):
                self.assertIsNone(read(text))
