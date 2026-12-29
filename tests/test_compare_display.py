import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from build_helper import SETTINGS
from compare_display import FUNCTIONS, KNOWN_SCREENS, compare
from layout import pack
from tests.test_look import MAKER


class Compare(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.res = pathlib.Path(folder.name)
        for name in ("ui", "lib", "etc"):
            (self.res / name).mkdir()
        (self.res / "lib" / "libzkgui.so").write_bytes(b"\0".join(name.encode() for name in FUNCTIONS) + b"\0")
        (self.res / "etc" / "EasyUI.cfg").write_text(json.dumps(SETTINGS), encoding="utf-8")
        for name in KNOWN_SCREENS:
            self.draw(name, 1920, 720)

    def draw(self, name, width, height):
        (self.res / "ui" / f"{name}.ftu").write_bytes(pack({"position": {"left": 0, "top": 0, "width": width, "height": height}}))

    def test_names_the_size_of_another_display_and_says_that_its_screens_are_others(self):
        found = "\n".join(compare(self.res))
        self.assertIn("another version", found)
        self.assertIn("1920 x 720", found)
        self.assertIn(f"The same as here: 0 of {len(KNOWN_SCREENS)}", found)

    def test_names_what_is_missing(self):
        (self.res / "lib" / "libzkgui.so").write_bytes(FUNCTIONS[0].encode() + b"\0")
        (self.res / "ui" / "phonelink.ftu").unlink()
        found = "\n".join(compare(self.res))
        self.assertIn(FUNCTIONS[1], found)
        self.assertNotIn(FUNCTIONS[0], found)
        self.assertIn("Missing: phonelink", found)

    def test_names_only_the_settings_that_differ(self):
        (self.res / "etc" / "EasyUI.cfg").write_text(json.dumps({**SETTINGS, "uart": "ttyS2", "startupLibPath": "/res/lib/libzkgui.so"}), encoding="utf-8")
        settings = next(line for line in compare(self.res) if line.startswith("Settings"))
        self.assertIn("uart", settings)
        self.assertNotIn("baud", settings)
        self.assertNotIn("startupLibPath", settings)

    def test_a_folder_without_the_interface_is_refused_in_words(self):
        shutil.rmtree(self.res / "lib")
        self.assertIn("libzkgui.so", "\n".join(compare(self.res)))

    @unittest.skipUnless(MAKER.exists(), "needs the copy of the display")
    def test_the_display_all_this_was_made_for_is_the_same_in_everything(self):
        found = compare(MAKER.parent, MAKER.parent.parent / "rootfs" / "libeasyui.so")
        self.assertIn("the one all this was made for", found[0])
        self.assertIn(f"The same as here: {len(KNOWN_SCREENS)} of {len(KNOWN_SCREENS)}", "\n".join(found))
        self.assertIn("1600 x 600", "\n".join(found))
        self.assertIn("Settings that differ: none", found)
        self.assertIn("Functions missing: none", found)


if __name__ == "__main__":
    unittest.main()
