"""Compares a copy of another display with the one all this was made for. The answer holds nothing private and nothing of the maker, so it can go into an issue.
Reads only the copy on this PC.

Usage: adb pull /res captures/other/res
       adb pull /lib/libeasyui.so captures/other/libeasyui.so
       python tools/compare_display.py captures/other/res captures/other/libeasyui.so
"""
import json
import pathlib
import re
import sys
import zlib

from build_helper import INTERFACE, ROOT, SETTINGS
from layout import text_of

STARTER = (ROOT / "helper" / "starter.c").read_text(encoding="utf-8")
FUNCTIONS = sorted(set(re.findall(r"\b_ZN\w+", STARTER)) | set(re.findall(r"\b_Z\d\w+", STARTER)))
KNOWN_INTERFACE = int(re.search(r"KNOWN_INTERFACE_SIZE = (\d+)", STARTER)[1]), int(re.search(r"KNOWN_INTERFACE_SUM = (0x\w+)", STARTER)[1], 16)
KNOWN_SCREENS = {"daymode": (41063, 0x04F77CAA), "nightmode": (41339, 0x75AC4B3A), "phonelink": (32421, 0x66654B50), "navibar": (3312, 0x54D69C2D)}
OWN_SETTINGS = "startupLibPath", "resPath"


def size_and_sum(data):
    return len(data), zlib.crc32(data)


def compare_interface(library):
    size, total = size_and_sum(library.read_bytes())
    known = "the one all this was made for" if (size, total) == KNOWN_INTERFACE else "another version"
    return f"Interface: {size} bytes, checksum {total:08X}, {known}"


def compare_screens(folder):
    texts = {name: text_of((folder / f"{name}.ftu").read_bytes()) for name in KNOWN_SCREENS if (folder / f"{name}.ftu").exists()}
    same = [name for name, text in texts.items() if size_and_sum(text) == KNOWN_SCREENS[name]]
    for name, text in texts.items():
        place = json.loads(text)["position"]
        yield f"Screen {name}: {place['width']} x {place['height']}, {'the same' if name in same else 'another one'}"
    yield f"The same as here: {len(same)} of {len(KNOWN_SCREENS)}"
    yield f"Missing: {', '.join(KNOWN_SCREENS.keys() - texts.keys()) or 'none'}"


def compare(res, *system_libraries):
    res = pathlib.Path(res)
    library = res / "lib" / INTERFACE
    if not library.exists():
        return [f"No {INTERFACE} in {library.parent.name}. Copy the folder /res of the display first."]
    names = b"\0".join(file.read_bytes() for file in (library, *map(pathlib.Path, system_libraries)))
    missing = [name for name in FUNCTIONS if name.encode() + b"\0" not in names]
    settings = json.loads((res / "etc" / "EasyUI.cfg").read_text(encoding="utf-8"))
    differing = [name for name in SETTINGS if name not in OWN_SETTINGS and settings.get(name) != SETTINGS[name]]
    return [compare_interface(library), *compare_screens(res / "ui"), f"Settings that differ: {', '.join(differing) or 'none'}", f"Functions missing: {', '.join(missing) or 'none'}"]


if __name__ == "__main__":
    print("\n".join(compare(*sys.argv[1:])))
