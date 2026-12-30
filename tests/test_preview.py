import pathlib
import sys
import tempfile
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from preview import Preview


class Order(unittest.TestCase):
    def test_a_part_that_comes_later_in_the_file_lies_above_the_others(self):
        """The display goes by the place in the file, whatever the number at the end of the key. Seen on the display."""
        place = {"left": 0, "top": 0, "width": 4, "height": 4}
        with tempfile.TemporaryDirectory() as folder:
            for colour in ("red", "blue"):
                Image.new("RGB", (4, 4), colour).save(pathlib.Path(folder, f"{colour}.png"))
            screen = {"resolution": {"width": 4, "height": 4}, "position": place, "caption": "screen",
                      "textview__111": {"caption": "below", "position": place, "backgroundPic": "blue.png"},
                      "pointer__102": {"caption": "above", "position": place, "backgroundPic": "red.png"}}
            self.assertEqual((255, 0, 0), Preview(folder, ROOT / "fonts/inter_medium.ttf", {}).draw(screen).getpixel((1, 1)))


if __name__ == "__main__":
    unittest.main()
