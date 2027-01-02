import ctypes
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import package
from build_helper import STICK
from sidebar import GROUPS
from tests import test_correct
from tests.test_look import MAKER
from tests.test_themes import MOST_THEMES

READY = all((package.BUILD / "stick" / package.SCREENS / look).exists() for look in package.INCLUDED)
COPY_OF_THE_DISPLAY = MAKER.parent.parent


def setUpModule():
    test_correct.setUpModule()


@unittest.skipUnless(READY, "needs the built looks and tools/build_helper.py")
class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {name: content.encode() if isinstance(content, str) else content.read_bytes() for name, content in package.contents()}

    @unittest.skipUnless(MAKER.exists(), "needs the copy of the display")
    def test_holds_no_file_of_the_maker(self):
        makers = {path.read_bytes() for path in COPY_OF_THE_DISPLAY.rglob("*") if path.is_file() and path.stat().st_size}
        self.assertFalse([name for name, data in self.files.items() if data in makers or name.endswith(".ftu")])

    def test_holds_nothing_private(self):
        """Neither looks that are not meant to be shared, nor the owner's own numbers, nor folders of the PC it was built on."""
        looks = {name.split("/")[1] for name in self.files if name.startswith(f"{package.SCREENS}/")}
        self.assertEqual(set(package.INCLUDED), looks)
        self.assertNotIn("colours.txt", self.files)
        for name, data in self.files.items():
            self.assertNotRegex(data, rb"[\\/]Users[\\/]", name)

    def test_everything_the_settings_name_is_there(self):
        for name in ("EasyUI.cfg", *(name for name in self.files if name.startswith("looks/"))):
            settings = json.loads(self.files[name])
            self.assertIn(settings["startupLibPath"].removeprefix(f"{STICK}/"), self.files)
            own = settings["ownScreens"].removeprefix(f"{STICK}/")
            for needed in ("theme.png", "theme_in_use.png", "more.png", "back.png", *(f"{group}{state}.png" for group in (*GROUPS, "random", "all") for state in ("", "_in_use")), "navibar.changes"):
                self.assertIn(own + needed, self.files, name)

    def test_every_look_with_dials_belongs_to_a_group(self):
        """The first page would get too long otherwise."""
        alone = {name for name in self.files if name.startswith("looks/") and "group" not in json.loads(self.files[name])}
        self.assertEqual({"looks/random.cfg"}, alone)

    def test_the_sidebar_has_room_for_every_entry(self):
        self.assertLess(sum(name.startswith("looks/") for name in self.files), MOST_THEMES)

    def test_the_battery_file_and_the_examples_can_be_read(self):
        library = ctypes.CDLL(str(test_correct.LIBRARY))
        library.full_range_from.restype = ctypes.c_double
        examples = [self.files["battery.txt"], *(found.encode() for found in re.findall(r"72 % \d+ \w+", package.STEPS))]
        self.assertEqual(3, len(examples))
        for text in examples:
            self.assertAlmostEqual(336.5, library.full_range_from(text), delta=1, msg=text)

    def test_every_font_brings_its_licence(self):
        """Inter was the first font here, so its licence carries no name."""
        for font in (ROOT / "fonts").glob("*.ttf"):
            family = font.stem.split("_")[0]
            self.assertIn("licences/font-OFL.txt" if family == "inter" else f"licences/font-{family}-OFL.txt", self.files)

    def test_the_paths_work_on_a_fat32_stick(self):
        self.assertEqual(len(self.files), len({name.lower() for name in self.files}))
        self.assertFalse([name for name in self.files if re.search(r'[<>:"\\|?*]', name)])


if __name__ == "__main__":
    unittest.main()
