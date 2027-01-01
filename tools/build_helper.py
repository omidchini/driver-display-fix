"""Builds the helper for the display into build/, and what belongs on the USB stick into build/stick/.
The settings in the folder looks also show a look of our own, one file for every look built, such as tools/plain.py's.

Usage: python tools/build_helper.py <folder with the maker's screens>
"""
import json
import pathlib
import shutil
import subprocess
import sys

from changes import write_own_part
from sidebar import GROUPS, RESTING

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
WARNINGS = ["-O2", "-Wall", "-Wextra", "-Werror", "-Wno-unused-result", "-mcpu=cortex_a7"]
ON_ITS_OWN = ["-target", "arm-linux-musleabihf", "-static", "-s"]
INSIDE_THE_INTERFACE = ["-target", "arm-linux-gnueabihf.2.28"]
PROGRAMS = {"relay": ["relay.c", "correct.c", "message.c"], "demo": ["-DDEMO", "relay.c", "correct.c", "message.c", "demo.c"], "relay_test": ["relay_test.c"], "trial": ["trial.c", "interface.c"],
            "restart": ["restart.c", "interface.c"]}
LIBRARY = "starter", "extras", "wheels", "night", "themes", "screens", "phone_window"
LOOKS, SCREENS = "looks", "screens"
AT_RANDOM = "random"
TILE = "theme.png"
PHONE_WINDOW = "phone_window.txt"
OWN_NUMBERS = "colours.txt", "battery.txt"
INTERFACE = "libzkgui.so"
STICK, MEMORY = "/mnt/usb1", "/tmp"
TRIAL = f"{STICK}/trial"
SETTINGS = {"baud": "115200", "rotateTouch": 270, "rotateScreen": 270, "languageCode": "zh_CN", "defBrightness": -2, "screensaverTimeOut": -1, "touchDev": "/dev/input/event0",
            "languagePath": "/res/tr/", "uart": "ttyS1", "startupTouchCalib": False, "zkdebug": False, "resPath": "/res/ui/"}


def compile_c(output, *arguments):
    subprocess.run([sys.executable, "-m", "ziglang", "cc", *WARNINGS, "-o", str(output), *map(str, arguments)], check=True)
    print(output.relative_to(ROOT).as_posix())


def built_looks(build):
    """Those with a tile, because without one the sidebar does not offer a look, and without those that rest."""
    return sorted({tile.parent.parent.name for tile in build.glob(f"*/ui/{TILE}")} - {*RESTING})


def own_screens_of(look, folder):
    """Memory is too small for the pictures. A trial has its own, so that a restart finds the stick as it was."""
    return f"{STICK if folder == STICK else TRIAL}/{SCREENS}/{look}/"


def group_of(look):
    return next((group for group, (_, looks) in GROUPS.items() if look in looks), None)


def settings_starting_from(folder, look=None, group=None, build=BUILD):
    """The interface reads its settings from a stick or from memory before it reads its own.
    The starter fills the folder in memory before the interface opens a screen."""
    screens = {"resPath": f"{MEMORY}/{SCREENS}/", "ownScreens": own_screens_of(look, folder)} if look else {}
    group = group or group_of(look)
    if group:
        screens["group"] = group
    window = build / (look or "") / PHONE_WINDOW
    if look and window.exists():
        screens["phoneWindow"] = window.read_text(encoding="ascii").strip()
    return json.dumps({**SETTINGS, "startupLibPath": f"{folder}/starter.so", **screens}, indent=1)


def settings_of(looks, folder):
    """The name and the settings of every entry the sidebar offers. RANDOM is there once more for each group."""
    for look in looks:
        yield look, settings_starting_from(folder, look)
    for group in GROUPS if AT_RANDOM in looks else ():
        yield f"{AT_RANDOM}_{group}", settings_starting_from(folder, AT_RANDOM, group)


def main(maker):
    stick = BUILD / "stick"
    stick.mkdir(parents=True, exist_ok=True)
    for program, sources in PROGRAMS.items():
        compile_c(BUILD / program, *ON_ITS_OWN, *(source if source.startswith("-") else ROOT / "helper" / source for source in sources))

    stand_in = BUILD / INTERFACE
    empty = BUILD / "empty.c"
    empty.write_text("extern int nothing;\n")
    compile_c(stand_in, *INSIDE_THE_INTERFACE, "-shared", f"-Wl,-soname,{INTERFACE}", empty)
    pieces = [BUILD / f"{piece}.o" for piece in LIBRARY]
    for piece in pieces:
        compile_c(piece, *INSIDE_THE_INTERFACE, "-fPIC", "-c", ROOT / "helper" / f"{piece.stem}.c")
    compile_c(BUILD / "starter.so", *INSIDE_THE_INTERFACE, "-shared", "-s", *pieces, "-Wl,--no-as-needed", stand_in, "-ldl", "-lpthread")

    compile_c(BUILD / "colours", *INSIDE_THE_INTERFACE, "-s", *(ROOT / "helper" / source for source in ("colours.c", "colour_numbers.c")), "-ldl")

    shutil.rmtree(stick / SCREENS, ignore_errors=True)
    for look in built_looks(BUILD):
        write_own_part(pathlib.Path(maker), BUILD / look / "ui", stick / SCREENS / look)
    for target, folder in ((BUILD, MEMORY), (stick, STICK)):
        (target / "EasyUI.cfg").write_text(settings_starting_from(folder), newline="\n")
        shutil.rmtree(target / LOOKS, ignore_errors=True)
        (target / LOOKS).mkdir()
        for name, settings in settings_of(built_looks(BUILD), folder):
            (target / LOOKS / f"{name}.cfg").write_text(settings, newline="\n")
    for name in ("starter.so", "relay", "colours"):
        shutil.copy(BUILD / name, stick / name)
    for numbers in (ROOT / "local" / name for name in OWN_NUMBERS):
        for target in (BUILD, stick) if numbers.exists() else ():
            shutil.copy(numbers, target / numbers.name)


if __name__ == "__main__":
    main(*sys.argv[1:])
