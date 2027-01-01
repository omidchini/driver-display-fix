"""The real Earth as a ball, seen from far away, out of a flat map: by day earth_day.jpg, from NASA's Blue Marble, and by night earth_night.jpg, the lights of the cities as the satellite Suomi NPP saw them. Both come from NASA, which has to be named as the source."""
import base64
import functools
import io
import math
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent


@functools.cache
def globe(name, latitude, longitude, size, finer=2):
    """A round picture of the Earth with this place in the middle, as a link for a web page."""
    flat = Image.open(HERE / name).convert("RGB")
    (wide, high), at = flat.size, flat.load()
    up, middle, edge = math.radians(latitude), math.radians(longitude), size * finer
    ball = Image.new("RGBA", (edge, edge))
    put = ball.load()
    for row in range(edge):
        y = 1 - 2 * (row + .5) / edge
        for column in range(edge):
            x = 2 * (column + .5) / edge - 1
            ahead = 1 - x * x - y * y
            if ahead <= 0:
                continue
            z = math.sqrt(ahead)
            north = math.asin(max(-1, min(1, y * math.cos(up) + z * math.sin(up))))
            east = middle + math.atan2(x, z * math.cos(up) - y * math.sin(up))
            put[column, row] = (*at[int((.5 + east / (2 * math.pi)) % 1 * wide), min(high - 1, int((.5 - north / math.pi) * high))], 255)
    picture = io.BytesIO()
    ball.resize((size, size), Image.LANCZOS).save(picture, "PNG")
    return "data:image/png;base64," + base64.b64encode(picture.getvalue()).decode()
