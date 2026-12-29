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
MAKERS_BUTTONS = [20001, 20002, 20004]
TILES = list(range(20011, 20017))
MOST_THEMES = 24


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY),
                    *(str(ROOT / "helper" / source) for source in ("themes.c", "extras.c", "wheels.c", "night.c"))], check=True)


class Theme(ctypes.Structure):
    _fields_ = [("settings", ctypes.c_char * 512), ("picture", ctypes.c_char * 512), ("in_use", ctypes.c_bool)]


class Folder(unittest.TestCase):
    """A stick with looks. The helper reads it as it is on the display."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        (self.folder / "looks").mkdir()
        self.library = ctypes.CDLL(str(LIBRARY))

    def settings(self, name):
        return json.dumps({"rotateScreen": 270, "resPath": f"/tmp/screens/{name}/", "ownScreens": f"{(self.folder / name).as_posix()}/ui/"}, indent=1)

    def offer(self, *names, tile=True):
        for name in names:
            (self.folder / "looks" / f"{name}.cfg").write_text(self.settings(name))
            (self.folder / name / "ui").mkdir(parents=True)
            for picture in ("theme.png", "theme_in_use.png") if tile else ():
                (self.folder / name / "ui" / picture).touch()

    def use(self, name):
        (self.folder / "EasyUI.cfg").write_text(self.settings(name))


class Themes(Folder):
    def found(self):
        themes = (Theme * MOST_THEMES)()
        return [(pathlib.Path(theme.settings.decode()).stem, pathlib.Path(theme.picture.decode()).name, theme.in_use)
                for theme in themes[:self.library.find_themes(str(self.folder).encode(), themes)]]

    def names(self):
        return [name for name, _, _ in self.found()]

    def test_finds_all_looks_by_name_and_marks_the_one_in_use(self):
        self.offer("vintage", "cockpit", "plain")
        self.use("plain")
        self.assertEqual([("cockpit", "theme.png", False), ("plain", "theme_in_use.png", True), ("vintage", "theme.png", False)], self.found())

    def test_a_look_without_a_tile_is_left_out(self):
        self.offer("plain")
        self.offer("original", tile=False)
        self.assertEqual(["plain"], self.names())

    def test_there_are_never_more_than_fit(self):
        names = [f"look{number:02}" for number in range(MOST_THEMES + 3)]
        self.offer(*names)
        self.assertEqual(names[:MOST_THEMES], self.names())

    def test_other_files_are_not_offered(self):
        self.offer("plain", "vintage")
        (self.folder / "looks" / "vintage.cfg").unlink()
        for name in ("._vintage.cfg", "vintage.txt"):
            (self.folder / "looks" / name).write_text(self.settings("vintage"))
        (self.folder / "looks" / "broken.cfg").write_text('{"resPath"')
        self.assertEqual(["plain"], self.names())

    def test_nothing_is_offered_without_the_folder(self):
        (self.folder / "looks").rmdir()
        self.assertEqual([], self.names())


class ThemePicker(Folder):
    def open(self, *looks, use=None, without=()):
        self.offer(*looks)
        self.use(use or looks[0])
        self.visible = {part: part in MAKERS_BUTTONS for part in (THEME_BUTTON, *MAKERS_BUTTONS, *TILES) if part not in without}
        self.pictures = {}
        kinds = dict(Maker._fields_)
        self.maker = Maker(find_part=kinds["find_part"](lambda screen, part: part if part in self.visible else None),
                           set_visible=kinds["set_visible"](self.visible.__setitem__),
                           set_picture=kinds["set_picture"](self.show_picture))
        self.picker = ctypes.create_string_buffer(2048 * MOST_THEMES)
        self.library.find_theme_picker(self.picker, ctypes.byref(self.maker), ctypes.c_void_p(1), str(self.folder).encode())

    def show_picture(self, part, path):
        path = pathlib.Path(path.decode())
        self.pictures[part] = "MORE" if path.name == "more.png" else path.parent.parent.name

    def offered(self):
        return [self.pictures[tile] for tile in TILES if self.visible[tile]]

    def car(self, gear=PARK, sidebar=True):
        car = bytearray(128)
        car[0x1C] = gear
        self.library.show_theme_picker(self.picker, ctypes.byref(self.maker), bytes(car), ctypes.c_bool(sidebar))

    def press(self, part):
        chosen = ctypes.c_char_p()
        self.library.press_theme_picker.restype = ctypes.c_bool
        ours = self.library.press_theme_picker(self.picker, ctypes.byref(self.maker), ctypes.c_void_p(part), ctypes.byref(chosen))
        return ours, chosen.value and pathlib.Path(chosen.value.decode()).stem

    def seen(self):
        return {part for part, visible in self.visible.items() if visible}

    def test_every_look_gets_a_tile_with_its_picture(self):
        self.open("cockpit", "plain", "vintage")
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())
        self.press(THEME_BUTTON)
        self.assertEqual({TILES[0]: "cockpit", TILES[1]: "plain", TILES[2]: "vintage"}, self.pictures)

    def test_theme_puts_the_tiles_in_place_of_the_buttons(self):
        self.open("cockpit", "plain", "vintage")
        self.assertEqual((True, None), self.press(THEME_BUTTON))
        self.assertEqual(set(TILES[:3]), self.seen())

    def test_a_tile_chooses_its_look(self):
        self.open("cockpit", "plain", "vintage")
        self.press(THEME_BUTTON)
        self.assertEqual((True, "vintage"), self.press(TILES[2]))

    def test_the_look_in_use_only_closes_the_choice(self):
        self.open("cockpit", "plain", "vintage", use="plain")
        self.press(THEME_BUTTON)
        self.assertEqual((True, None), self.press(TILES[1]))
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())

    def test_six_looks_need_no_second_page(self):
        self.open(*"abcdef")
        self.press(THEME_BUTTON)
        self.assertEqual(list("abcdef"), self.offered())

    def test_with_more_looks_the_last_tile_turns_the_page(self):
        self.open(*"abcdefg")
        self.press(THEME_BUTTON)
        self.assertEqual([*"abcde", "MORE"], self.offered())
        self.assertEqual((True, None), self.press(TILES[5]))
        self.assertEqual(["f", "g", "MORE"], self.offered())
        self.assertEqual((True, None), self.press(TILES[5]))
        self.assertEqual([*"abcde", "MORE"], self.offered())

    def test_a_full_last_page_is_not_followed_by_an_empty_one(self):
        self.open(*"abcdefghij")
        self.press(THEME_BUTTON)
        self.press(TILES[5])
        self.assertEqual([*"fghij", "MORE"], self.offered())
        self.press(TILES[5])
        self.assertEqual([*"abcde", "MORE"], self.offered())

    def test_a_tile_on_the_second_page_chooses_its_look(self):
        self.open(*"abcdefgh")
        self.press(THEME_BUTTON)
        self.press(TILES[5])
        self.assertEqual((True, "g"), self.press(TILES[1]))

    def test_the_choice_opens_on_the_first_page_again(self):
        self.open(*"abcdefgh")
        self.press(THEME_BUTTON)
        self.press(TILES[5])
        self.car(sidebar=False)
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())
        self.press(THEME_BUTTON)
        self.assertEqual([*"abcde", "MORE"], self.offered())

    def test_the_makers_buttons_stay_the_makers(self):
        self.open("cockpit", "plain")
        for part in MAKERS_BUTTONS:
            self.assertEqual((False, None), self.press(part))

    def test_the_buttons_are_back_once_the_sidebar_is_gone(self):
        self.open("cockpit", "plain")
        self.press(THEME_BUTTON)
        self.car()
        self.assertEqual(set(TILES[:2]), self.seen())
        self.car(sidebar=False)
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())

    def test_there_is_no_choice_in_gear(self):
        for gear in (REVERSE, NEUTRAL, DRIVE):
            with self.subTest(gear=gear):
                self.setUp()
                self.open("cockpit", "plain")
                self.press(THEME_BUTTON)
                self.car(gear)
                self.assertEqual(set(MAKERS_BUTTONS), self.seen())
                self.car(PARK)
                self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())

    def test_stays_hidden_without_another_look(self):
        self.open("plain")
        self.car()
        self.assertEqual(set(MAKERS_BUTTONS), self.seen())

    def test_a_sidebar_without_our_buttons_is_left_alone(self):
        for without in ((THEME_BUTTON,), TILES):
            with self.subTest(without=without):
                self.setUp()
                self.open("cockpit", "plain", without=without)
                self.car(DRIVE)
                self.car(PARK)
                self.assertEqual((False, None), self.press(THEME_BUTTON))
                self.assertEqual(set(MAKERS_BUTTONS), self.seen())


if __name__ == "__main__":
    unittest.main()
