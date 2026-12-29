import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import build_helper
import trial


def calls_of(step, *looks):
    with mock.patch.object(trial.subprocess, "run") as run:
        trial.main("adb", "display", step, *looks)
    return [" ".join(call.args[0]) for call in run.call_args_list]


class ADroppedConnection(unittest.TestCase):
    """The display starts from the stick every day, so a half copied file must never stand in for a whole one."""

    def test_copies_nothing_straight_over_a_file_in_use(self):
        for step in ("start", "look", "stay"):
            for call in calls_of(step, "plain", "original"):
                if " push " in call:
                    self.assertTrue(call.endswith(".new"), call)

    def test_puts_every_copy_in_place_once_it_is_whole(self):
        for step in ("start", "look", "stay"):
            calls = calls_of(step, "plain", "original")
            for at, call in enumerate(calls):
                if " push " in call:
                    copy = call.split()[-1]
                    self.assertRegex(calls[at + 1], rf"mv (-f )?{re.escape(copy)} {re.escape(copy[:-4])}$")


class Colours(unittest.TestCase):
    def pushed(self, step, wanted):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(trial, "BUILD", pathlib.Path(folder)):
            (trial.BUILD / "stick").mkdir()
            if wanted:
                for place in (trial.BUILD, trial.BUILD / "stick"):
                    (place / "colours.txt").write_text("42 50 50 100")
            return [call.split()[-1] for call in calls_of(step, "plain") if " push " in call]

    def test_the_wanted_colours_go_where_the_library_lies(self):
        for step, folder in (("start", "/tmp"), ("look", "/tmp"), ("stay", "/mnt/usb1")):
            self.assertLess({f"{folder}/colours.new", f"{folder}/colours.txt.new"}, set(self.pushed(step, wanted=True)), step)

    def test_without_wanted_colours_the_makers_stay(self):
        for step in ("start", "look", "stay"):
            self.assertFalse([copy for copy in self.pushed(step, wanted=False) if "colours.txt" in copy], step)


class Demo(unittest.TestCase):
    def test_runs_in_place_of_the_relay_and_only_from_memory(self):
        pushed = [call.split()[-2:] for call in calls_of("demo", "plain") if " push " in call]
        self.assertIn([str(trial.BUILD / "demo"), "/tmp/relay.new"], pushed)
        for step in ("start", "look", "stay"):
            self.assertNotIn(str(trial.BUILD / "demo"), " ".join(calls_of(step, "plain")), step)
        self.assertFalse([target for _, target in pushed if target.startswith("/mnt/usb1/") and not target.startswith("/mnt/usb1/trial/screens/")], pushed)


class Looks(unittest.TestCase):
    def test_copies_every_look_named(self):
        pushed = [call.split()[-1] for call in calls_of("look", "plain", "original") if " push " in call]
        self.assertIn("/mnt/usb1/trial/screens/plain.new", pushed)
        self.assertIn("/mnt/usb1/trial/screens/original.new", pushed)

    def test_a_trial_touches_nothing_the_stick_starts_from(self):
        """Screens and starter library belong together. New screens with the old library would show wrong after a restart."""
        for step in ("start", "look", "demo"):
            for call in calls_of(step, "plain", "original"):
                self.assertNotRegex(call, r"/mnt/usb1/(?!trial/)", step)

    def test_a_trial_reads_the_screens_it_copied(self):
        for folder, screens in (("/tmp", "/mnt/usb1/trial/screens/plain/"), ("/mnt/usb1", "/mnt/usb1/screens/plain/")):
            self.assertEqual(screens, build_helper.own_screens_of("plain", folder))

    def test_staying_brings_the_screens_along_before_the_settings(self):
        pushed = [call.split()[-1] for call in calls_of("stay", "plain", "original") if " push " in call]
        for look in ("plain", "original"):
            self.assertLess(pushed.index(f"/mnt/usb1/screens/{look}.new"), pushed.index("/mnt/usb1/EasyUI.cfg.new"))

    def test_starts_with_the_first(self):
        settings = [call for call in calls_of("look", "original", "plain") if " push " in call and call.endswith("/tmp/EasyUI.cfg.new")]
        self.assertTrue(settings and "original.cfg" in settings[0], settings)

    def test_a_trial_leaves_the_settings_on_the_stick_alone(self):
        self.assertFalse([call for call in calls_of("look", "plain") if "/mnt/usb1/EasyUI.cfg" in call])

    def test_colours_touch_neither_the_stick_nor_the_screens(self):
        self.assertFalse([call for call in calls_of("colours", "45", "50", "50", "60") if "/mnt/usb1" in call or "/tmp/trial" in call])


if __name__ == "__main__":
    unittest.main()
