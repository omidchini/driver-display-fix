"""Says what differs between the maker's screens and ours, so that a finished look can be passed on without anything of the maker.
The display puts both together again (helper/screens.c), from the maker's files it holds itself."""
import filecmp
import pathlib
import shutil
import struct
import zlib

from layout import text_of

ABOUT = struct.Struct("<4I")
PIECE = struct.Struct("<3I")
SHORTEST_COPY = 12
PLACES_TRIED = 24


def longest_copy(before, after, at, places):
    """The place in the maker's text that goes on for longest like ours from here."""
    best = 0, 0
    for start in places.get(after[at:at + SHORTEST_COPY], ()):
        length = SHORTEST_COPY
        while at + length < len(after) and start + length < len(before) and after[at + length] == before[start + length]:
            length += 1
        best = max(best, (length, start))
    return best


def changes(before, after):
    """No piece of ours holds SHORTEST_COPY bytes in a row that the maker's text holds too."""
    places = {}
    for start in range(len(before) - SHORTEST_COPY + 1):
        found = places.setdefault(before[start:start + SHORTEST_COPY], [])
        if len(found) < PLACES_TRIED:
            found.append(start)
    pieces, own, copied, at = [], bytearray(), (0, 0), 0
    while at < len(after):
        length, start = longest_copy(before, after, at, places)
        if not length:
            own.append(after[at])
            at += 1
            continue
        pieces.append((*copied, bytes(own)))
        own, copied, at = bytearray(), (start, length), at + length
    pieces.append((*copied, bytes(own)))
    about = ABOUT.pack(len(before), zlib.crc32(before), len(after), zlib.crc32(after))
    return about + b"".join(PIECE.pack(start, length, len(own)) + own for start, length, own in pieces)


def write_own_part(maker, look, target):
    """Pictures of ours, and what changes in each screen. What is the maker's and unchanged stays out."""
    shutil.rmtree(target, ignore_errors=True)
    for file in sorted(path for path in pathlib.Path(look).rglob("*") if path.is_file()):
        name = file.relative_to(look)
        makers, place = maker / name, target / name
        if makers.exists() and filecmp.cmp(makers, file, shallow=False):
            continue
        place.parent.mkdir(parents=True, exist_ok=True)
        if file.suffix == ".ftu":
            place.with_suffix(".changes").write_bytes(changes(text_of(makers.read_bytes()), text_of(file.read_bytes())))
        else:
            shutil.copyfile(file, place)
