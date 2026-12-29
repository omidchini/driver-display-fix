import ctypes
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from changes import ABOUT, PIECE, SHORTEST_COPY, changes, write_own_part
from layout import PACKED_FROM, SIZES, START, pack, text_of
from tests.test_look import MAKER

LIBRARY = ROOT / "build" / "screens.dll"
PACKER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ubyte), ctypes.c_ulong)
LINKER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p)
FOLDER_MAKER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p)
LINKED = []


def setUpModule():
    LIBRARY.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-o", str(LIBRARY), str(ROOT / "helper" / "screens.c")], check=True)


class Platform(ctypes.Structure):
    _fields_ = [("unpack", PACKER), ("pack", PACKER), ("link", LINKER), ("make_folder", FOLDER_MAKER)]


def with_zlib(work):
    def call(to, size, given, given_size):
        try:
            done = work(ctypes.string_at(given, given_size))
        except zlib.error:
            return -3
        if len(done) > size[0]:
            return -5
        ctypes.memmove(to, done, len(done))
        size[0] = len(done)
        return 0
    return PACKER(call)


def copy_as_link(file, name):
    """Windows allows links only to administrators, so a copy stands in."""
    LINKED.append(name.decode())
    (shutil.copytree if pathlib.Path(file.decode()).is_dir() else shutil.copyfile)(file.decode(), name.decode())
    return 0


def make_folder(name):
    pathlib.Path(name.decode()).mkdir(parents=True, exist_ok=True)
    return 0


PLATFORM = Platform(with_zlib(zlib.decompress), with_zlib(zlib.compress), LINKER(copy_as_link), FOLDER_MAKER(make_folder))


def with_longer_header(screen, more=24):
    """The maker's own screens hold some more bytes before the packed text, a different number in each."""
    file = pack(screen)
    before, text, packed = SIZES.unpack_from(file, len(START))
    return START + SIZES.pack(before + more, text, packed) + bytes(range(more)) + file[PACKED_FROM:]


def own_pieces(written):
    at = ABOUT.size
    while at < len(written):
        _, _, size = PIECE.unpack_from(written, at)
        at += PIECE.size + size
        yield written[at - size:at]


def files_in(folder):
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


class Gather(unittest.TestCase):
    """The display puts its own files and ours together again."""
    makers_screen = {"id": 0, "Speed__7": {"id": 5, "caption": "Speed", "backgroundPic": "speed/makers.png", "position": {"left": 1, "top": 2, "width": 3, "height": 4}}}
    our_screen = {**makers_screen, "Speed__7": {**makers_screen["Speed__7"], "backgroundPic": "plain/ours.png"}, "Own__101": {"id": 50101, "caption": "Trip"}}

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.maker, self.look, self.stick, self.gathered = (pathlib.Path(folder.name, name) for name in ("maker", "look", "stick", "gathered"))
        self.library = ctypes.CDLL(str(LIBRARY))
        self.library.gather_screens.restype = ctypes.c_bool
        for target, screen, picture in ((self.maker, self.makers_screen, b"maker's"), (self.look, self.our_screen, b"ours")):
            (target / "speed").mkdir(parents=True)
            (target / "daymode.ftu").write_bytes(pack(screen))
            (target / "speed/same.png").write_bytes(b"the same")
            (target / "speed/drawn.png").write_bytes(picture)
        (self.look / "plain").mkdir()
        (self.look / "plain/ours.png").write_bytes(b"new")
        write_own_part(self.maker, self.look, self.stick)

    def gather(self, ours=True):
        return self.library.gather_screens(ctypes.byref(PLATFORM), str(self.maker).encode(), str(self.stick).encode() if ours else None, str(self.gathered).encode())

    def texts(self, folder):
        return {name: text_of(data) if name.endswith(".ftu") else data for name, data in files_in(folder).items()}

    def test_the_stick_holds_nothing_that_is_only_the_makers(self):
        self.assertEqual({"daymode.changes", "speed/drawn.png", "plain/ours.png"}, files_in(self.stick).keys())

    def test_the_display_gets_the_look_as_it_was_built(self):
        self.assertTrue(self.gather())
        self.assertEqual(self.texts(self.look), self.texts(self.gathered))

    def test_reads_the_makers_longer_header(self):
        (self.maker / "daymode.ftu").write_bytes(with_longer_header(self.makers_screen))
        self.assertTrue(self.gather())
        self.assertEqual(self.texts(self.look), self.texts(self.gathered))

    def test_a_header_longer_than_the_file_leaves_the_makers_look(self):
        file = (self.maker / "daymode.ftu").read_bytes()
        for before in (0, len(file), 0xFFFFFFFF):
            (self.maker / "daymode.ftu").write_bytes(START + before.to_bytes(4, "little") + file[len(START) + 4:])
            self.assertFalse(self.gather())

    def test_gathering_again_changes_nothing(self):
        self.assertTrue(self.gather() and self.gather())
        self.assertEqual(self.texts(self.look), self.texts(self.gathered))

    def test_an_earlier_look_leaves_nothing_behind(self):
        """The display's memory is small, and every look puts hundreds of links there."""
        (self.gathered / "earlier/Day").mkdir(parents=True)
        for name in ("earlier/Day/dial.png", "earlier/dial.png", "dial.png"):
            (self.gathered / name).write_bytes(b"earlier")
        self.assertTrue(self.gather())
        self.assertEqual(self.texts(self.look), self.texts(self.gathered))

    def test_a_folder_that_only_one_side_has_takes_one_link(self):
        for folder in (self.maker, self.look):
            (folder / "setting/more").mkdir(parents=True)
            for name in ("setting/one.png", "setting/more/two.png"):
                (folder / name).write_bytes(b"the maker's")
        LINKED.clear()
        self.assertTrue(self.gather())
        self.assertEqual(self.texts(self.look), self.texts(self.gathered))
        self.assertEqual({"setting", "plain", "daymode.ftu", "speed/same.png", "speed/drawn.png"}, {pathlib.Path(name).relative_to(self.gathered).as_posix() for name in LINKED})

    def test_an_unknown_screen_leaves_the_makers_look_as_a_whole(self):
        (self.maker / "daymode.ftu").write_bytes(pack({**self.makers_screen, "id": 1}))
        self.assertFalse(self.gather())
        shown = {name: data for name, data in self.texts(self.gathered).items() if not name.endswith(".changed")}
        self.assertEqual(self.texts(self.maker), shown)

    def test_one_unknown_screen_among_several_changes_none(self):
        for folder, screen in ((self.maker, {"id": 9}), (self.look, {"id": 9, "more": 1})):
            (folder / "nightmode.ftu").write_bytes(pack(screen))
        write_own_part(self.maker, self.look, self.stick)
        (self.maker / "nightmode.ftu").write_bytes(pack({"id": 8}))
        self.assertFalse(self.gather())
        self.assertEqual(text_of((self.maker / "daymode.ftu").read_bytes()), text_of((self.gathered / "daymode.ftu").read_bytes()))

    def test_broken_files_leave_the_makers_look(self):
        whole = (self.stick / "daymode.changes").read_bytes()
        for broken in (b"", whole[:10], whole[:-3], whole[:16] + b"\xff" * 12 + whole[28:]):
            (self.stick / "daymode.changes").write_bytes(broken)
            self.assertFalse(self.gather())
            self.assertEqual(text_of((self.maker / "daymode.ftu").read_bytes()), text_of((self.gathered / "daymode.ftu").read_bytes()))

    def test_without_a_look_of_ours_everything_is_the_makers(self):
        self.assertFalse(self.gather(ours=False))
        self.assertEqual(self.texts(self.maker), self.texts(self.gathered))

    def test_a_missing_look_leaves_the_makers(self):
        shutil.rmtree(self.stick)
        self.assertFalse(self.gather())
        self.assertEqual(self.texts(self.maker), self.texts(self.gathered))

    def test_knows_a_file_by_its_size_and_checksum(self):
        size, total = ctypes.c_uint32(), ctypes.c_uint32()
        self.library.checksum_of.restype = ctypes.c_bool
        file = self.maker / "large"
        file.write_bytes(bytes(range(256)) * 40)
        self.assertTrue(self.library.checksum_of(str(file).encode(), ctypes.byref(size), ctypes.byref(total)))
        self.assertEqual((10240, zlib.crc32(file.read_bytes())), (size.value, total.value))
        self.assertFalse(self.library.checksum_of(b"nothing here", ctypes.byref(size), ctypes.byref(total)))


@unittest.skipUnless(MAKER.exists(), "needs the copy of the display")
class KnownInterface(unittest.TestCase):
    def test_the_starter_knows_the_interface_it_was_made_for(self):
        file = (MAKER.parent / "lib" / "libzkgui.so").read_bytes()
        source = (ROOT / "helper" / "starter.c").read_text(encoding="utf-8")
        self.assertIn(f"KNOWN_INTERFACE_SIZE = {len(file)} ", source)
        self.assertIn(f"KNOWN_INTERFACE_SUM = 0x{zlib.crc32(file):08X};", source)


class Changes(unittest.TestCase):
    def test_no_piece_repeats_the_makers_text(self):
        before = json.dumps(Gather.makers_screen, separators=(",", ":")).encode()
        for own in own_pieces(changes(before, json.dumps(Gather.our_screen, separators=(",", ":")).encode())):
            for start in range(len(own) - SHORTEST_COPY + 1):
                self.assertNotIn(own[start:start + SHORTEST_COPY], before)


@unittest.skipUnless(MAKER.exists() and any((ROOT / "build").glob("*/ui")), "needs the copy of the display and a built look")
class BuiltLooks(unittest.TestCase):
    def test_every_look_comes_out_as_it_was_built_and_holds_nothing_of_the_maker(self):
        library = ctypes.CDLL(str(LIBRARY))
        library.gather_screens.restype = ctypes.c_bool
        makers = set(files_in(MAKER).values())
        texts = [text_of(file.read_bytes()) for file in MAKER.glob("*.ftu")]
        for look in sorted((ROOT / "build").glob("*/ui")):
            with self.subTest(look.parent.name), tempfile.TemporaryDirectory() as folder:
                stick, gathered = pathlib.Path(folder, "stick"), pathlib.Path(folder, "gathered")
                write_own_part(MAKER, look, stick)
                for name, data in files_in(stick).items():
                    self.assertNotIn(data, makers, name)
                    self.assertFalse(name.endswith(".ftu"), name)
                    if name.endswith(".changes"):
                        self.assertFalse([own for own in own_pieces(data) if len(own) >= 40 and any(own in text for text in texts)], name)
                self.assertTrue(library.gather_screens(ctypes.byref(PLATFORM), str(MAKER).encode(), str(stick).encode(), str(gathered).encode()))
                as_shown = lambda files: {name: text_of(data) if name.endswith(".ftu") else data for name, data in files.items()}
                self.assertEqual(as_shown(files_in(look)), as_shown(files_in(gathered)))


if __name__ == "__main__":
    unittest.main()
