import ctypes
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tests.test_extras import DRIVE, Maker, NEUTRAL, PARK, REVERSE

LIBRARY = ROOT / "build" / "themes.dll"
THEME_BUTTON = 20003


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY),
                    *(str(ROOT / "helper" / source) for source in ("themes.c", "extras.c", "wheels.c"))], check=True)


class NextTheme(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        (self.folder / "looks").mkdir()

    def settings(self, name):
        return json.dumps({"rotateScreen": 270, "resPath": f"{(self.folder / name).as_posix()}/ui/"}, indent=1)

    def offer(self, *names, screens=True):
        for name in names:
            (self.folder / "looks" / f"{name}.cfg").write_text(self.settings(name))
            if screens:
                (self.folder / name / "ui").mkdir(parents=True)

    def after(self, name):
        (self.folder / "EasyUI.cfg").write_text(self.settings(name))
        found = ctypes.create_string_buffer(512)
        library = ctypes.CDLL(str(LIBRARY))
        library.next_theme.restype = ctypes.c_bool
        chosen = library.next_theme(str(self.folder).encode(), found, ctypes.c_size_t(len(found)))
        return pathlib.Path(found.value.decode()).stem if chosen else None

    def test_goes_through_all_looks_by_name_and_starts_again(self):
        self.offer("vintage", "original", "plain")
        self.assertEqual(["plain", "vintage", "original"], [self.after(name) for name in ("original", "plain", "vintage")])

    def test_a_look_without_its_screens_is_left_out(self):
        self.offer("original", "vintage")
        self.offer("plain", screens=False)
        self.assertEqual("vintage", self.after("original"))

    def test_there_is_no_next_look_with_only_one(self):
        self.offer("plain")
        self.assertIsNone(self.after("plain"))

    def test_an_unknown_look_in_use_leads_to_the_first(self):
        self.offer("plain", "vintage")
        self.assertEqual("plain", self.after("unknown"))

    def test_other_files_are_not_offered(self):
        self.offer("plain")
        for name in ("._vintage.cfg", "vintage.txt"):
            (self.folder / "looks" / name).write_text(self.settings("vintage"))
        (self.folder / "vintage" / "ui").mkdir(parents=True)
        (self.folder / "looks" / "broken.cfg").write_text('{"resPath"')
        self.assertIsNone(self.after("plain"))

    def test_nothing_is_offered_without_the_folder(self):
        (self.folder / "looks").rmdir()
        self.assertIsNone(self.after("plain"))


class ThemeButton(unittest.TestCase):
    def open(self, others=True, parts=(THEME_BUTTON,)):
        self.shown = []
        kinds = dict(Maker._fields_)
        self.maker = Maker(find_part=kinds["find_part"](lambda screen, part: part if part in parts else None),
                           set_visible=kinds["set_visible"](lambda part, visible: self.shown.append((part, visible))))
        self.library = ctypes.CDLL(str(LIBRARY))
        self.button = ctypes.create_string_buffer(64)
        self.library.find_theme_button(self.button, ctypes.byref(self.maker), ctypes.c_void_p(1), ctypes.c_bool(others))

    def car(self, gear):
        car = bytearray(128)
        car[0x1C] = gear
        self.library.show_theme_button(self.button, ctypes.byref(self.maker), bytes(car))

    def test_shows_while_there_is_another_look(self):
        self.open()
        self.assertEqual([(THEME_BUTTON, True)], self.shown)

    def test_stays_hidden_without_another_look(self):
        self.open(others=False)
        self.car(PARK)
        self.assertEqual([], self.shown)

    def test_hides_in_every_gear_but_park(self):
        for gear in (REVERSE, NEUTRAL, DRIVE):
            self.open()
            for now in (PARK, gear, gear, PARK):
                self.car(now)
            self.assertEqual([True, False, True], [visible for _, visible in self.shown], gear)

    def test_a_sidebar_without_the_button_is_left_alone(self):
        self.open(parts=())
        self.car(DRIVE)
        self.assertEqual([], self.shown)


if __name__ == "__main__":
    unittest.main()
