"""Draws a screen of the display on this PC from its real layout and pictures, with example values.

Usage: python tools/preview.py <ui folder> <screen name> <font file> <values.json> <picture to write>
"""
import functools
import json
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

from layout import unpack

CENTRE, RIGHT, MIDDLE = 1, 2, 4


def number_of(key):
    """The display draws parts in the order of the number at the end of their key."""
    return int(key.rsplit("__")[1])


class Preview:
    def __init__(self, ui, font, values):
        self.ui, self.font, self.values = pathlib.Path(ui), str(font), values
        self.picture = functools.cache(self.picture)

    def draw(self, screen):
        size = screen["resolution"]
        canvas = Image.new("RGBA", (size["width"], size["height"]), "black")
        self.part(canvas, screen, 0, 0)
        return canvas.convert("RGB")

    def picture(self, name, size):
        picture = Image.open(self.ui / name).convert("RGBA")
        return picture if picture.size == size else picture.resize(size)

    def part(self, canvas, part, left, top):
        value = self.values.get(part.get("caption"), {})
        if not value.get("visible", part.get("visible", True)):
            return
        position = part["position"] | value.get("position", {})
        left, top = left + position["left"], top + position["top"]
        size = position["width"], position["height"]
        own = Image.new("RGBA", size)
        for name in (value.get("picture", part.get("backgroundPic")), (part.get("picTab") or {}).get("pic0")):
            if name:
                own.alpha_composite(self.picture(name, size))
        if "progressPic" in part:
            self.progress(own, part, value.get("progress", part.get("defProgress", 0)))
        if "pointerPic" in part:
            self.needle(own, part, value.get("angle", 0))
        if value.get("text", part.get("text")):
            self.text(own, part, str(value.get("text", part.get("text"))), value.get("colour"))
        for key in sorted((key for key, child in part.items() if isinstance(child, dict) and "caption" in child), key=number_of):
            self.part(own, part[key], 0, 0)
        if value.get("alpha", 255) < 255:
            own.putalpha(own.getchannel("A").point(lambda strength: strength * value["alpha"] // 255))
        canvas.paste(Image.alpha_composite(canvas.crop((left, top, left + own.width, top + own.height)), own), (left, top))

    def progress(self, own, part, progress):
        picture, share = self.picture(part["progressPic"], own.size).copy(), progress / part["max"]
        if "maxAngle" in part:
            reached = share * part["maxAngle"] * (1 if part["clockwise"] else -1)
            first, last = sorted((part["startAngle"] - 90, part["startAngle"] - 90 + reached))
            wedge, reach = Image.new("L", own.size), own.width
            ImageDraw.Draw(wedge).pieslice((-reach, -reach, own.width + reach, own.height + reach), first, last, fill=255)
            picture.putalpha(ImageChops.multiply(picture.getchannel("A"), wedge))
        else:
            picture = picture.crop((0, 0, round(picture.width * share), picture.height))
        own.alpha_composite(picture)

    def needle(self, own, part, angle):
        size, held, turned = part["pointerSize"], part["fixedPoint"], part["rotationPoint"]
        picture = self.picture(part["pointerPic"], (size["width"], size["height"]))
        room = max(size.values()) + max(own.size)
        upright = Image.new("RGBA", (own.width + 2 * room, own.height + 2 * room))
        upright.alpha_composite(picture, (room + turned["x"] - held["x"], room + turned["y"] - held["y"]))
        whole = part["startAngle"] + (angle if part["clockwise"] else -angle)
        there = upright.rotate(-whole, Image.Resampling.BICUBIC, center=(room + turned["x"], room + turned["y"]))
        own.alpha_composite(there.crop((room, room, room + own.width, room + own.height)))

    def text(self, own, part, text, colour):
        pictures = {sign["char"]: sign for sign in part.get("charsetTab", [])}
        if pictures:
            start = part.get("textPosition", {"left": 0, "top": 0})
            left = start["left"]
            for sign in filter(None, map(pictures.get, text.encode())):
                width, height = sign["size"]["width"], sign["size"]["height"]
                own.alpha_composite(self.picture(sign["pic"], (width, height)), (left, start["top"]))
                left += width
            return
        font, how = ImageFont.truetype(self.font, part["fontSize"]), part["alignment"]
        width = font.getlength(text)
        across = "m" if how & CENTRE else "r" if how & RIGHT else "l"
        at = (own.width / 2 if across == "m" else own.width if across == "r" else 0, own.height / 2 if how & MIDDLE else 0)
        ImageDraw.Draw(own).text(at, text, font=font, fill=f"#{colour if colour is not None else part['colorTab']['color0']:06x}",
                                 anchor=across + ("m" if how & MIDDLE else "a"),
                                 stroke_width=part.get("bold", False) * part["fontSize"] / 40)


def main(ui, name, font, values, output):
    screen = unpack((pathlib.Path(ui) / f"{name}.ftu").read_bytes())
    Preview(ui, font, json.loads(pathlib.Path(values).read_text(encoding="utf-8"))).draw(screen).save(output)


if __name__ == "__main__":
    main(*sys.argv[1:])
