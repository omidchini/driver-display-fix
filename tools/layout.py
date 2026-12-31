"""Reads and writes the display's screen files (.ftu): a header, the packed parts of the screen and an end marker."""
import json
import struct
import zlib

START = b"ZKSW\xaa\x55"
END = b"\x55\xaaZKSW"
SIZES = struct.Struct("<3I")
PACKED_FROM = len(START) + SIZES.size


def pack(screen):
    text = json.dumps(screen, ensure_ascii=False, separators=(",", ":")).encode()
    packed = zlib.compress(text, 9)
    return START + SIZES.pack(PACKED_FROM - 8, len(text) + 8, len(packed) + 16) + packed + END


def text_of(file):
    skipped, _, packed = SIZES.unpack_from(file, len(START))
    return zlib.decompress(file[skipped + 8:skipped + 8 + packed - 16])


def unpack(file):
    return json.loads(text_of(file))


def parts(screen):
    found = {}
    for part in screen.values():
        if isinstance(part, dict) and "position" in part:
            found[part["caption"]] = part
            found.update(parts(part))
    return found


def number_of(key):
    return int(key.rsplit("__")[1])


def in_drawing_order(group):
    """The display draws parts as they come in the file, so they stand there by the number at the end of their key."""
    children = [key for key, part in group.items() if isinstance(part, dict) and "caption" in part]
    sorted_children = iter(sorted(children, key=number_of))
    return {(name := next(sorted_children) if key in children else key): in_drawing_order(group[name]) if key in children else group[name] for key in group}


def place(part, left, top, width, height):
    part["position"] = {"left": left, "top": top, "width": width, "height": height}
    if "textPosition" in part:
        part["textPosition"] = {"left": 0, "top": 0, "width": width, "height": height}
