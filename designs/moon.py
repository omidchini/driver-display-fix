"""The real moon in every phase, lit from the side as in the sky. Its colour and heights come from NASA's CGI Moon Kit, already turned into the side we see."""
import array
import functools
import math
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CALCULATED = HERE.parent / "build" / "light"
MOON_IN_METRES, HALF_METRES = 1_737_400, 2
STEEPER, EARTHSHINE, FINER = 2.6, .030, 2


@functools.cache
def ground(size):
    """For every point of the disc: where it lies, which way it leans, and how bright it is."""
    colour = Image.open(HERE / "moon_colour.jpg").resize((size, size), Image.LANCZOS).load()
    heights = Image.open(HERE / "moon_heights.png").convert("F").resize((size, size), Image.BILINEAR).load()
    slope = STEEPER / HALF_METRES / MOON_IN_METRES * size / 4
    found = []
    for down in range(size):
        for across in range(size):
            x, y = (across + .5) / size * 2 - 1, 1 - (down + .5) / size * 2
            if x * x + y * y >= 1:
                continue
            z = math.sqrt(1 - x * x - y * y)
            left, right, over, under = heights[max(across - 1, 0), down], heights[min(across + 1, size - 1), down], heights[across, max(down - 1, 0)], heights[across, min(down + 1, size - 1)]
            sharp = min(1, z * 4)
            lean_x, lean_y = x - (right - left) * slope * sharp, y - (over - under) * slope * sharp
            length = math.sqrt(lean_x * lean_x + lean_y * lean_y + z * z)
            found.append((down * size + across, x, z, lean_x / length, lean_y / length, z / length, tuple((shade / 255) ** 2.2 for shade in colour[across, down])))
    return found


def phase(size, share):
    """The moon with this share of its disc lit. The dark comes from the right, as on a waning moon north of the equator, because a battery empties while driving. Dust scatters light so that a full moon is as bright at its edge as in the middle."""
    where = CALCULATED / f"waning-{size}-{round(share * 1000)}-{STEEPER}.png"
    if where.exists():
        return where
    fine = size * FINER
    turned = math.acos(1 - 2 * share)
    sun_x, sun_z = -math.sin(turned), -math.cos(turned)
    found = array.array("B", bytes(4 * fine * fine))
    for at, x, z, lean_x, lean_y, lean_z, colour in ground(fine):
        reaches = max(0, x * sun_x + z * sun_z + .015)
        falls = max(0, lean_x * sun_x + lean_z * sun_z)
        light = 2 * falls / (falls + lean_z + .02) * min(1, reaches * 14) if share else 0
        for part, shade in enumerate(colour):
            seen = shade * (light * 1.75 + EARTHSHINE * (.8, .95, 1.25)[part])
            found[at * 4 + part] = round(255 * min(1, seen / (1 + .18 * seen)) ** (1 / 2.2))
        found[at * 4 + 3] = 255
    where.parent.mkdir(parents=True, exist_ok=True)
    Image.frombytes("RGBA", (fine, fine), found.tobytes()).resize((size, size), Image.LANCZOS).save(where)
    return where
