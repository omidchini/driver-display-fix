"""The place and the size of the phone's picture, as the starter hands them to the interface."""
import ctypes
import math
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "build" / "phone_window.dll"
MAKERS = (0, 0, 1024, 600)
MAKERS_MILLIMETRES = 68, 40


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY), str(ROOT / "helper" / "phone_window.c")], check=True)


class Window(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint16) for name in ("left", "top", "width", "height")]


class Link(ctypes.Structure):
    _fields_ = [("other", ctypes.c_uint32), *((name, ctypes.c_uint16) for name in ("width", "height", "millimetres_wide", "millimetres_high")), ("more", ctypes.c_uint32 * 7),
                *((name, ctypes.c_uint16) for name in ("left", "top")), ("behind", ctypes.c_uint32)]


class PhoneWindow(unittest.TestCase):
    def setUp(self):
        self.library = ctypes.CDLL(str(LIBRARY))
        self.library.read_phone_window.restype = ctypes.c_bool

    def read(self, text):
        window = Window()
        return tuple(getattr(window, name) for name, _ in Window._fields_) if self.library.read_phone_window(text.encode(), ctypes.byref(window)) else None

    def placed(self, *window):
        link = Link(other=7, more=(1, 2, 3, 4, 5, 6, 7), behind=9)
        self.library.place_phone_link(ctypes.byref(link), ctypes.byref(Window(*window)))
        return link

    def size_of_writing(self, link):
        """Points on the screen for each of the phone's units, by the formula of the program for the phone."""
        picture = 1280 if link.width >= 1000 and link.height >= 600 else 800
        density = 15 * math.hypot(link.width, link.height) / math.hypot(link.millimetres_wide, link.millimetres_high)
        return density / 160 * link.width / picture

    def test_a_window_is_read_from_the_settings(self):
        self.assertEqual(self.read("400 60 800 480"), (400, 60, 800, 480))

    def test_a_window_that_does_not_fit_is_left_out(self):
        for text in ("", "400 60 800", "left top 800 480", "900 0 800 480", "0 200 800 480", "0 0 100 60", "-4 0 800 480"):
            self.assertIsNone(self.read(text), text)

    def test_the_makers_window_stays_as_it_is(self):
        link = self.placed(*MAKERS)
        self.assertEqual((link.left, link.top, link.width, link.height), MAKERS)
        self.assertEqual((link.millimetres_wide, link.millimetres_high), MAKERS_MILLIMETRES)

    def test_only_place_and_size_change(self):
        link = self.placed(440, 34, 720, 432)
        self.assertEqual((link.left, link.top, link.width, link.height), (440, 34, 720, 432))
        self.assertEqual((link.other, list(link.more), link.behind), (7, [1, 2, 3, 4, 5, 6, 7], 9))

    def test_the_writing_is_as_large_in_every_window(self):
        makers = self.size_of_writing(self.placed(*MAKERS))
        for size in ((640, 384), (720, 432), (800, 480), (450, 600), (400, 600), (340, 600)):
            self.assertAlmostEqual(self.size_of_writing(self.placed(0, 0, *size)), makers, delta=.03 * makers, msg=size)

    def test_the_phone_learns_the_shape_of_the_window(self):
        """The program for the phone works out from the millimetres how much its picture is stretched."""
        for width, height in ((1024, 600), (640, 384), (450, 600), (400, 600), (340, 600)):
            link = self.placed(0, 0, width, height)
            self.assertAlmostEqual(link.millimetres_wide / link.millimetres_high, width / height, delta=.03 * width / height, msg=(width, height))


if __name__ == "__main__":
    unittest.main()
