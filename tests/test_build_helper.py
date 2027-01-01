import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from build_helper import MEMORY, PHONE_WINDOW, SETTINGS, STICK, built_looks, own_screens_of, settings_of, settings_starting_from
from sidebar import GROUPS, RESTING

CAPTURED = pathlib.Path(__file__).resolve().parent.parent / "captures" / "2026-12-26_first" / "res" / "etc" / "EasyUI.cfg"


class Settings(unittest.TestCase):
    @unittest.skipUnless(CAPTURED.exists(), "needs the copy of the display")
    def test_only_the_library_to_load_differs_from_the_display(self):
        self.assertEqual({**json.loads(CAPTURED.read_text(encoding="utf-8")), "startupLibPath": "/mnt/usb1/starter.so"}, json.loads(settings_starting_from(STICK)))

    def test_a_look_is_read_from_memory_and_its_own_part_lies_on_the_stick(self):
        for folder, own in ((STICK, "/mnt/usb1/screens/plain/"), (MEMORY, "/mnt/usb1/trial/screens/plain/")):
            self.assertEqual({**SETTINGS, "startupLibPath": f"{folder}/starter.so", "resPath": "/tmp/screens/", "ownScreens": own}, json.loads(settings_starting_from(folder, "plain")))
            self.assertEqual(own, own_screens_of("plain", folder))

    def test_every_group_gets_an_entry_random(self):
        """They show the same tile and the same sidebar, so they share a folder."""
        files = {name: json.loads(text) for name, text in settings_of(["cockpit", "original", "random", "vintage"], STICK)}
        self.assertEqual({"cockpit": "vehicles", "original": "digital", "random": None, "vintage": "old-school", **{f"random_{group}": group for group in ("old-school", "modern", "digital", "vehicles", "fantasy")}},
                         {name: settings.get("group") for name, settings in files.items()})
        self.assertEqual({"/mnt/usb1/screens/random/"}, {settings["ownScreens"] for name, settings in files.items() if name.startswith("random")})

    def test_a_look_can_bring_its_own_window_for_the_phone(self):
        with tempfile.TemporaryDirectory() as folder:
            for look in ("plain", "other"):
                pathlib.Path(folder, look).mkdir()
            pathlib.Path(folder, "plain", PHONE_WINDOW).write_text("440 84 720 432\n", encoding="ascii")
            windows = [json.loads(settings_starting_from(STICK, look, build=pathlib.Path(folder))).get("phoneWindow") for look in ("plain", "other", None)]
            self.assertEqual(["440 84 720 432", None, None], windows)

    def test_offers_only_looks_with_a_tile(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("plain/ui", "another/ui", "unfinished/ui", "stick"):
                pathlib.Path(folder, name).mkdir(parents=True)
            for name in ("plain", "another"):
                pathlib.Path(folder, name, "ui", "theme.png").touch()
            self.assertEqual(["another", "plain"], built_looks(pathlib.Path(folder)))

    def test_a_look_that_rests_is_not_offered(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("plain", RESTING[0]):
                pathlib.Path(folder, name, "ui").mkdir(parents=True)
                pathlib.Path(folder, name, "ui", "theme.png").touch()
            self.assertEqual(["plain"], built_looks(pathlib.Path(folder)))

    def test_a_look_either_rests_or_stands_in_one_group(self):
        grouped = [look for _, looks in GROUPS.values() for look in looks]
        self.assertEqual(len({*grouped, *RESTING}), len(grouped) + len(RESTING))


if __name__ == "__main__":
    unittest.main()
