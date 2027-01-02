import ctypes
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from sidebar import GROUPS
from tests.test_extras import DRIVE, Maker, NEUTRAL, PARK, REVERSE

LIBRARY = ROOT / "build" / "themes.dll"
THEME_BUTTON = 20003
MAKERS_BUTTONS = [20001, 20002, 20004]
TILES = list(range(20011, 20017))
MOST_THEMES = 64
NO_GROUP = -1
FULL = 255


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY),
                    *(str(ROOT / "helper" / source) for source in ("themes.c", "extras.c", "wheels.c", "night.c"))], check=True)


class Theme(ctypes.Structure):
    _fields_ = [("settings", ctypes.c_char * 512), ("picture", ctypes.c_char * 512), ("group", ctypes.c_int), ("in_use", ctypes.c_bool), ("at_random", ctypes.c_bool)]


class Folder(unittest.TestCase):
    """A stick with looks. The helper reads it as it is on the display."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        (self.folder / "looks").mkdir()
        self.library = ctypes.CDLL(str(LIBRARY))

    def settings(self, name, group=""):
        return json.dumps({"rotateScreen": 270, "resPath": "/tmp/screens/", "ownScreens": f"{(self.folder / name).as_posix()}/{'' if name == 'random' else 'ui/'}", **({"group": group} if group else {})}, indent=1)

    def offer(self, *names, tile=True, group=""):
        for name in names:
            (self.folder / "looks" / f"{name}.cfg").write_text(self.settings(name, group))
            screens = self.folder / name / ("" if name == "random" else "ui")
            screens.mkdir(parents=True)
            for picture in ("theme.png", "theme_in_use.png") if tile else ():
                (screens / picture).touch()

    def offer_random(self, group):
        """All of them share the folder of the entry random."""
        (self.folder / "looks" / f"random_{group}.cfg").write_text(self.settings("random", group))

    def use(self, name, group=""):
        (self.folder / "EasyUI.cfg").write_text(self.settings(name, group))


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

    def test_a_group_nobody_knows_does_not_hide_a_look(self):
        self.offer("plain", group="tractors")
        themes = (Theme * MOST_THEMES)()
        self.assertEqual(1, self.library.find_themes(str(self.folder).encode(), themes))
        self.assertEqual(NO_GROUP, themes[0].group)

    def test_only_the_entry_random_of_the_same_group_is_in_use(self):
        self.offer("random")
        self.offer_random("modern")
        self.offer_random("fantasy")
        for group, name in (("", "random"), ("modern", "random_modern")):
            self.use("random", group)
            self.assertEqual([name], [found for found, _, in_use in self.found() if in_use])

    def test_a_look_chosen_before_there_were_groups_is_still_in_use(self):
        self.offer("vintage", group="modern")
        self.use("vintage")
        self.assertEqual([("vintage", "theme_in_use.png", True)], self.found())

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


class AtRandom(Folder):
    def setUp(self):
        super().setUp()
        self.last = self.folder / "last_look"
        self.offer("random", "original")

    def offer_dials(self, *names, group=""):
        self.offer(*names, group=group)
        for name in names:
            (self.folder / name / "ui" / "daymode.changes").touch()

    def start(self, chance=0):
        """The look the display starts with, as the starter picks it."""
        screens = ctypes.create_string_buffer(512)
        self.library.pick_at_random.restype = ctypes.c_bool
        if not self.library.pick_at_random(str(self.folder).encode(), str(self.last).encode(), ctypes.c_uint32(chance), screens, ctypes.c_size_t(512)):
            return None
        return pathlib.Path(screens.value.decode()).parent.name

    def test_only_the_entry_random_asks_for_it(self):
        self.library.asks_for_random.restype = ctypes.c_bool
        for screens, asks in ((b"/mnt/usb1/screens/random/", True), (b"/mnt/usb1/trial/screens/random/", True), (b"/mnt/usb1/screens/vintage/", False), (b"/mnt/usb1/screens/my_random/", False), (b"", False)):
            self.assertEqual(asks, self.library.asks_for_random(screens), screens)

    def test_every_start_shows_another_look_even_if_chance_is_always_the_same(self):
        """Right after a start the display may have nothing by chance to offer yet."""
        self.offer_dials(*"abcdefghi")
        shown = [self.start() for _ in range(200)]
        self.assertFalse([look for look, after in zip(shown, shown[1:]) if look == after])
        self.assertEqual(set("abcdefghi"), set(shown))
        self.assertGreater(min(map(shown.count, "abcdefghi")), 8)

    def test_every_look_is_shown_once_before_any_comes_back(self):
        self.offer_dials(*"abcdefghi")
        shown = [self.start(chance) for chance in range(90)]
        rounds = ["".join(shown[at:at + 9]) for at in range(0, 90, 9)]
        self.assertEqual(["abcdefghi"] * 10, ["".join(sorted(once)) for once in rounds])
        self.assertGreater(len(set(rounds)), 1)
        self.assertFalse([look for look, after in zip(shown, shown[1:]) if look == after])

    def test_a_new_look_comes_within_the_running_round_and_a_missing_one_does_no_harm(self):
        self.offer_dials(*"abcd")
        before = {self.start(), self.start()}
        gone = min(set("abcd") - before)
        (self.folder / "looks" / f"{gone}.cfg").unlink()
        self.offer_dials("e")
        self.assertEqual(set("abcde") - before - {gone}, {self.start(), self.start()})

    def test_the_rounds_of_the_groups_do_not_disturb_each_other(self):
        self.offer_dials(*"abc", group="modern")
        self.offer_dials(*"de", group="fantasy")
        self.use("random", "modern")
        first = self.start()
        self.use("random", "fantasy")
        self.assertEqual({"d", "e"}, {self.start(), self.start()})
        self.use("random", "modern")
        self.assertEqual(set("abc") - {first}, {self.start(), self.start()})

    def test_the_file_of_an_earlier_version_can_be_read(self):
        self.offer_dials("a", "b")
        self.last.write_text(f"12345 {(self.folder / 'a').as_posix()}/ui/\n")
        self.assertEqual("b", self.start())

    def test_chance_decides_too(self):
        self.offer_dials(*"abcdefghi")
        first = set()
        for chance in range(50):
            self.last.unlink(missing_ok=True)
            first.add(self.start(chance))
        self.assertGreater(len(first), 5)

    def test_neither_the_makers_look_nor_random_itself_takes_part(self):
        self.offer_dials("a", "b")
        self.assertEqual({"a", "b"}, {self.start() for _ in range(20)})

    def test_the_entry_random_of_a_group_stays_inside_it(self):
        self.offer_dials("a", "b", "c", group="modern")
        self.offer_dials("d", "e", group="fantasy")
        self.offer_dials("f")
        self.offer_random("fantasy")
        for group, expected in (("modern", "abc"), ("fantasy", "de"), ("", "abcdef")):
            self.use("random", group)
            self.assertEqual(set(expected), {self.start() for _ in range(60)}, group)

    def test_after_a_change_of_the_group_the_last_look_does_no_harm(self):
        self.offer_dials("a", group="modern")
        self.offer_dials("d", group="fantasy")
        self.use("random", "modern")
        self.assertEqual("a", self.start())
        self.use("random", "fantasy")
        self.assertEqual("d", self.start())

    def test_a_single_look_is_shown_every_time(self):
        self.offer_dials("a")
        self.assertEqual(["a"] * 3, [self.start() for _ in range(3)])

    def test_without_any_dials_there_is_nothing_to_pick(self):
        self.assertIsNone(self.start())

    def test_a_broken_memory_of_the_last_look_does_no_harm(self):
        self.offer_dials("a", "b")
        for text in ("", "nonsense", "1", "9" * 600):
            self.last.write_text(text)
            self.assertIn(self.start(), "ab")

    def test_it_works_where_nothing_can_be_remembered(self):
        self.offer_dials("a", "b")
        self.last = self.folder / "no such folder" / "last_look"
        self.assertIn(self.start(), "ab")

    def test_random_is_offered_and_marked_like_a_look(self):
        self.offer_dials("a")
        self.use("random")
        themes = (Theme * MOST_THEMES)()
        found = {pathlib.Path(theme.settings.decode()).stem: theme.in_use for theme in themes[:self.library.find_themes(str(self.folder).encode(), themes)]}
        self.assertEqual({"a": False, "original": False, "random": True}, found)


class ThemePicker(Folder):
    def open(self, *looks, use=None, without=()):
        self.offer(*looks)
        self.use(use or looks[0])
        self.visible = {part: part in MAKERS_BUTTONS for part in (THEME_BUTTON, *MAKERS_BUTTONS, *TILES) if part not in without}
        self.pictures, self.strength = {}, {}
        kinds = dict(Maker._fields_)
        self.maker = Maker(find_part=kinds["find_part"](lambda screen, part: part if part in self.visible else None),
                           set_visible=kinds["set_visible"](self.visible.__setitem__),
                           set_alpha=kinds["set_alpha"](self.strength.__setitem__),
                           set_picture=kinds["set_picture"](self.show_picture))
        self.picker = ctypes.create_string_buffer(2048 * MOST_THEMES)
        self.library.find_theme_picker(self.picker, ctypes.byref(self.maker), ctypes.c_void_p(1), str(self.folder).encode())

    def show_picture(self, part, path):
        path = pathlib.Path(path.decode())
        self.pictures[part] = path.parent.parent.name if path.name.startswith("theme") and path.parent.name == "ui" else "random" if path.name.startswith("theme") else path.stem.upper()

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

    def open_groups(self, use="a", group="modern"):
        self.offer("a", "b", group="modern")
        self.offer(*"uvwxyz", group="fantasy")
        self.offer("original")
        for name in ("modern", "vehicles", "fantasy"):
            self.offer_random(name)
        self.open("random")
        self.use(use, group)
        self.library.find_theme_picker(self.picker, ctypes.byref(self.maker), ctypes.c_void_p(1), str(self.folder).encode())
        self.press(THEME_BUTTON)

    def test_the_groups_come_first_and_one_without_looks_stays_away(self):
        self.open_groups(use="original", group="")
        self.assertEqual(["MODERN", "FANTASY", "RANDOM", "original"], self.offered())

    def test_every_group_fits_on_the_first_page_and_is_known_to_the_helper(self):
        for group in GROUPS:
            self.offer(f"one_of_{group}", group=group)
        self.offer_random("fantasy")
        self.open("random")
        self.press(THEME_BUTTON)
        self.assertEqual([*(group.upper() for group in GROUPS), "RANDOM_IN_USE"], self.offered())

    def test_the_group_of_the_look_in_use_is_marked(self):
        self.open_groups()
        self.assertEqual(["MODERN_IN_USE", "FANTASY", "RANDOM", "original"], self.offered())

    def test_random_is_marked_and_not_the_group_it_picks_from(self):
        for group in ("", "modern"):
            with self.subTest(group=group):
                self.setUp()
                self.open_groups(use="random", group=group)
                self.assertEqual(["MODERN", "FANTASY", "RANDOM_IN_USE", "original"], self.offered())

    def test_a_group_holds_its_looks_and_ends_with_the_way_back(self):
        self.open_groups()
        self.assertEqual((True, None), self.press(TILES[0]))
        self.assertEqual(["a", "b", "BACK"], self.offered())
        self.assertEqual((True, None), self.press(TILES[5]))
        self.assertEqual(["MODERN_IN_USE", "FANTASY", "RANDOM", "original"], self.offered())

    def test_random_offers_all_looks_and_every_group_that_has_some(self):
        self.open_groups(use="random", group="fantasy")
        self.assertEqual((True, None), self.press(TILES[2]))
        self.assertEqual(["ALL", "MODERN", "FANTASY_IN_USE", "BACK"], self.offered())
        self.press(TILES[5])
        self.assertEqual(["MODERN", "FANTASY", "RANDOM_IN_USE", "original"], self.offered())

    def test_random_for_all_is_marked_on_its_page(self):
        self.open_groups(use="random", group="")
        self.press(TILES[2])
        self.assertEqual(["ALL_IN_USE", "MODERN", "FANTASY", "BACK"], self.offered())

    def test_random_keeps_the_order_of_the_groups(self):
        for group in GROUPS:
            self.offer(f"one_of_{group}", group=group)
            self.offer_random(group)
        self.open("random")
        self.press(THEME_BUTTON)
        self.press(TILES[5])
        first = self.offered()
        self.press(TILES[5])
        self.assertEqual(["ALL_IN_USE", *(group.upper() for group in GROUPS)], [name for name in first + self.offered() if name not in ("MORE", "BACK")])

    def test_ten_looks_fill_two_pages(self):
        self.offer(*"abcdefghij", group="modern")
        self.open("random")
        self.press(THEME_BUTTON)
        self.press(TILES[0])
        self.assertEqual([*"abcde", "MORE"], self.offered())
        self.press(TILES[5])
        self.assertEqual([*"fghij", "BACK"], self.offered())

    def test_a_long_group_has_pages_and_the_last_one_leads_back(self):
        self.open_groups()
        self.press(TILES[1])
        self.assertEqual([*"uvwxy", "MORE"], self.offered())
        self.press(TILES[5])
        self.assertEqual(["z", "BACK"], self.offered())
        self.press(TILES[5])
        self.assertEqual(["MODERN_IN_USE", "FANTASY", "RANDOM", "original"], self.offered())

    def test_a_tile_in_a_group_chooses_its_look(self):
        self.open_groups()
        self.press(TILES[1])
        self.press(TILES[5])
        self.assertEqual((True, "z"), self.press(TILES[0]))

    def test_a_tile_under_random_chooses_from_what_it_says(self):
        for tile, chosen in ((TILES[0], "random"), (TILES[1], "random_modern"), (TILES[2], "random_fantasy")):
            with self.subTest(chosen=chosen):
                self.setUp()
                self.open_groups()
                self.press(TILES[2])
                self.assertEqual((True, chosen), self.press(tile))

    def test_the_choice_opens_with_the_groups_again(self):
        self.open_groups()
        self.press(TILES[1])
        self.car(sidebar=False)
        self.press(THEME_BUTTON)
        self.assertEqual(["MODERN_IN_USE", "FANTASY", "RANDOM", "original"], self.offered())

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

    def is_grey(self):
        return self.strength.get(THEME_BUTTON, FULL) < FULL / 2

    def test_in_gear_the_button_turns_grey_and_stays_where_it_is(self):
        for gear in (REVERSE, NEUTRAL, DRIVE):
            with self.subTest(gear=gear):
                self.setUp()
                self.open("cockpit", "plain")
                self.car(PARK)
                self.assertFalse(self.is_grey())
                self.car(gear)
                self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())
                self.assertTrue(self.is_grey())
                self.car(PARK)
                self.assertFalse(self.is_grey())

    def test_a_grey_button_does_nothing_and_the_maker_never_hears_of_it(self):
        self.open("cockpit", "plain")
        self.car(DRIVE)
        self.assertEqual((True, None), self.press(THEME_BUTTON))
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())
        self.car(PARK)
        self.press(THEME_BUTTON)
        self.assertEqual(set(TILES[:2]), self.seen())

    def test_the_choice_closes_when_the_car_is_put_in_gear(self):
        self.open("cockpit", "plain")
        self.press(THEME_BUTTON)
        self.car(DRIVE)
        self.assertEqual({THEME_BUTTON, *MAKERS_BUTTONS}, self.seen())
        self.assertTrue(self.is_grey())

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
