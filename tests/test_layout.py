import pathlib
import struct
import sys
import unittest
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from layout import pack, parts, place, unpack

SCREEN = {"id": 0, "position": {"left": 0, "top": 0, "width": 1600, "height": 600},
          "window__1": {"id": 7, "caption": "Speed", "position": {"left": 5, "top": 6, "width": 7, "height": 8},
                        "textview__2": {"id": 8, "caption": "限速", "position": {"left": 1, "top": 2, "width": 3, "height": 4},
                                        "textPosition": {"left": 0, "top": 0, "width": 3, "height": 4}}}}


def what_the_display_reads(file):
    """The checks and sizes of BaseApp::create in the display's libeasyui.so."""
    assert len(file) >= 25 and file[:6] == b"ZKSW\xaa\x55" and file[-6:] == b"\x55\xaaZKSW"
    skipped, unpacked, packed = struct.unpack_from("<3I", file, 6)
    text = zlib.decompress(file[skipped + 8:skipped + 8 + packed - 16])
    assert len(text) == unpacked - 8
    return text


class Layout(unittest.TestCase):
    def test_the_display_accepts_a_packed_layout(self):
        self.assertIn("限速".encode(), what_the_display_reads(pack(SCREEN)))

    def test_unpacking_gives_the_same_layout(self):
        self.assertEqual(SCREEN, unpack(pack(SCREEN)))

    def test_all_parts_are_found_by_name(self):
        self.assertEqual({"Speed", "限速"}, set(parts(SCREEN)))

    def test_a_placed_text_fills_its_part(self):
        part = {"position": {}, "textPosition": {}}
        place(part, 10, 20, 30, 40)
        self.assertEqual({"left": 10, "top": 20, "width": 30, "height": 40}, part["position"])
        self.assertEqual({"left": 0, "top": 0, "width": 30, "height": 40}, part["textPosition"])


if __name__ == "__main__":
    unittest.main()
