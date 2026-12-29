import pathlib
import sys
import tempfile
import unittest

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from preview import Preview


class Order(unittest.TestCase):
    def test_a_part_with_a_higher_number_lies_above_the_others(self):
        """The display goes by the number at the end of the key, wherever the part stands in the file."""
        place = {"left": 0, "top": 0, "width": 4, "height": 4}
        with tempfile.TemporaryDirectory() as folder:
            for colour in ("red", "blue"):
                Image.new("RGB", (4, 4), colour).save(pathlib.Path(folder, f"{colour}.png"))
            screen = {"resolution": {"width": 4, "height": 4}, "position": place, "caption": "screen",
                      "pointer__102": {"caption": "above", "position": place, "backgroundPic": "red.png"}, "textview__11": {"caption": "below", "position": place, "backgroundPic": "blue.png"}}
            self.assertEqual((255, 0, 0), Preview(folder, ROOT / "fonts/inter_medium.ttf", {}).draw(screen).getpixel((1, 1)))


if __name__ == "__main__":
    unittest.main()
