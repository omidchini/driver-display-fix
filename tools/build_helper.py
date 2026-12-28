"""Builds the helper for the display into build/, and what belongs on the USB stick into build/stick/.
The settings in the folder looks also show a look of our own, one file for every look built, such as tools/plain.py's.

Usage: python tools/build_helper.py <the display's own EasyUI.cfg>
"""
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
WARNINGS = ["-O2", "-Wall", "-Wextra", "-Werror", "-Wno-unused-result", "-mcpu=cortex_a7"]
ON_ITS_OWN = ["-target", "arm-linux-musleabihf", "-static", "-s"]
INSIDE_THE_INTERFACE = ["-target", "arm-linux-gnueabihf.2.28"]
PROGRAMS = {"relay": ["relay.c", "correct.c", "message.c"], "demo": ["-DDEMO", "relay.c", "correct.c", "message.c", "demo.c"], "relay_test": ["relay_test.c"], "trial": ["trial.c", "interface.c"],
            "restart": ["restart.c", "interface.c"]}
LIBRARY = "starter", "extras", "wheels", "night", "themes"
LOOKS = "looks"
OWN_COLOURS = ROOT / "local" / "colours.txt"
INTERFACE = "libzkgui.so"
STICK, MEMORY = "/mnt/usb1", "/tmp"
TRIAL = f"{STICK}/trial"


def compile_c(output, *arguments):
    subprocess.run([sys.executable, "-m", "ziglang", "cc", *WARNINGS, "-o", str(output), *map(str, arguments)], check=True)
    print(output.relative_to(ROOT).as_posix())


def built_looks(build):
    return sorted(screens.parent.name for screens in build.glob("*/ui"))


def screens_of(look, folder):
    """Memory is too small for them. A trial has its own, so that a restart finds the stick as it was."""
    return f"{STICK}/{look}/ui/" if folder == STICK else f"{TRIAL}/{look}/ui/"


def settings_starting_from(folder, original, screens=None):
    """The interface reads its settings from a stick or from memory before it reads its own."""
    own = {"startupLibPath": f"{folder}/starter.so", **({"resPath": screens} if screens else {})}
    return json.dumps({**json.loads(original), **own}, indent=1)


def main(original_settings):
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

    original = pathlib.Path(original_settings).read_text(encoding="utf-8")
    for target, folder in ((BUILD, MEMORY), (stick, STICK)):
        (target / "EasyUI.cfg").write_text(settings_starting_from(folder, original), newline="\n")
        shutil.rmtree(target / LOOKS, ignore_errors=True)
        (target / LOOKS).mkdir()
        for look in built_looks(BUILD):
            (target / LOOKS / f"{look}.cfg").write_text(settings_starting_from(folder, original, screens_of(look, folder)), newline="\n")
    for name in ("starter.so", "relay", "colours"):
        shutil.copy(BUILD / name, stick / name)
    if OWN_COLOURS.exists():
        for target in (BUILD, stick):
            shutil.copy(OWN_COLOURS, target / OWN_COLOURS.name)


if __name__ == "__main__":
    main(*sys.argv[1:])
