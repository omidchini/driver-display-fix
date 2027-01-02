"""Packs everything for the USB stick into build/driver-display-fix.zip: unpack it onto the stick and it is ready.
It holds nothing of the display's maker, so it can be passed on. Build the looks and the helper first.

Usage: python tools/package.py
"""
import pathlib
import zipfile

import ziglang

from build_helper import BUILD, LOOKS, ROOT, SCREENS, STICK, settings_of, settings_starting_from

TARGET = BUILD / "driver-display-fix.zip"
STARTS_WITH = "cockpit"
INCLUDED = (STARTS_WITH, "airship", "amber", "arc", "atlas", "bead", "boulevard", "bridge", "bronze", "buggy", "bullet", "capsule", "carbon", "chronograph", "column", "control", "crt", "cupola", "deco", "digital", "diodes", "dome", "drum",
            "redline", "floating", "glass", "grid", "hifi", "jet", "jukebox", "lacquer", "lights", "original", "rally", "random", "road", "rosegold", "skeleton", "speedboat", "station", "stealth", "steam", "steel", "submarine",
            "pearl", "tourer", "tram", "tubes", "vintage", "wave", "yellow")
PROGRAMS = "starter.so", "relay", "colours"
RANGE_OF_THE_CAR_THIS_WAS_MADE_WITH = "100 % 541 km\r\n"
STEPS = """DRIVER DISPLAY FIX

1. Open the display's settings and look at the versions.
   This works only with interface 1.0.7 UI02. On any other one nothing changes.

2. Copy everything from this folder to the top of an empty USB stick.
   The stick has to be formatted as FAT32 and at most 32 GB large.

3. Open battery.txt on the stick with the editor and write down what your car
   shows right now, for example:   72 % 388 km     or:   72 % 241 miles
   Do this with more than half a charge. The battery value depends on it.

4. Park, plug the stick into the display and restart the display. Leave it in.

5. Compare battery, range, speed and mileage with the car's own screen.
   The car's screen is what counts. Never rely on this display.

To change the look: swipe the sidebar in from the right and press THEME (in P),
then a group and a look. RANDOM shows another look at every start,
from all of them or from one group.
To undo everything: pull out the stick and restart the display.

If nothing changes, look for the file not_changed.txt on the stick. It says why.

A hobby project without any warranty. You use it at your own risk.
Not connected with Tesla or with any maker or seller of such displays.
More help and the source: https://github.com/omidchini/driver-display-fix
"""


def licences():
    yield "driver-display-fix.txt", ROOT / "LICENSE"
    for file in sorted((ROOT / "fonts").glob("*OFL.txt")):
        yield f"font-{file.name}", file
    yield "musl.txt", pathlib.Path(ziglang.__file__).parent / "lib/libc/musl/COPYRIGHT"


def contents():
    """Every file by its name on the stick, as a path or as text."""
    stick = BUILD / "stick"
    yield "READ ME FIRST.txt", STEPS.replace("\n", "\r\n")
    yield "battery.txt", RANGE_OF_THE_CAR_THIS_WAS_MADE_WITH
    yield "EasyUI.cfg", settings_starting_from(STICK, STARTS_WITH)
    for program in PROGRAMS:
        yield program, stick / program
    for name, settings in settings_of(INCLUDED, STICK):
        yield f"{LOOKS}/{name}.cfg", settings
    for look in INCLUDED:
        folder = stick / SCREENS / look
        files = sorted(path for path in folder.rglob("*") if path.is_file())
        if not files:
            raise SystemExit(f"The look {look} is missing. Build it, then run tools/build_helper.py again.")
        for file in files:
            yield f"{SCREENS}/{look}/{file.relative_to(folder).as_posix()}", file
    for name, file in licences():
        yield f"licences/{name}", file


def main():
    with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as package:
        for name, content in contents():
            package.writestr(name, content if isinstance(content, str) else content.read_bytes())
    print(f"{TARGET.relative_to(ROOT).as_posix()}, {TARGET.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
