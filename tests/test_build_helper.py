import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from build_helper import built_looks, screens_of, settings_starting_from


class Settings(unittest.TestCase):
    def test_only_the_library_to_load_changes(self):
        original = '{"startupLibPath":"/res/lib/libzkgui.so","rotateScreen":270,"zkdebug":false}'
        self.assertEqual({"startupLibPath": "/mnt/usb1/starter.so", "rotateScreen": 270, "zkdebug": False},
                         json.loads(settings_starting_from("/mnt/usb1", original)))

    def test_the_look_loads_its_screens_from_the_stick(self):
        original = '{"startupLibPath":"/res/lib/libzkgui.so","resPath":"/res/ui/","zkdebug":false}'
        self.assertEqual({"startupLibPath": "/tmp/starter.so", "resPath": "/mnt/usb1/plain/ui/", "zkdebug": False},
                         json.loads(settings_starting_from("/tmp", original, screens_of("plain", "/mnt/usb1"))))

    def test_every_built_look_gets_its_own_place_on_the_stick(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("plain/ui", "another/ui", "stick"):
                pathlib.Path(folder, name).mkdir(parents=True)
            self.assertEqual(["/mnt/usb1/another/ui/", "/mnt/usb1/plain/ui/"], [screens_of(look, "/mnt/usb1") for look in built_looks(pathlib.Path(folder))])


if __name__ == "__main__":
    unittest.main()
