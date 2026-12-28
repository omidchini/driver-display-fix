"""Films a look on this PC during a made-up trip: doors, all distances, driving, braking, day and night. The wide screen is on the left, the one beside the phone on the right.

The helper itself moves everything. What the maker's program shows by itself, such as the lamps, comes from the trip.

Usage: python tools/film.py <ui folder> <font file> <film.webp or film.gif> [width of the film, 1100 if left out]
"""
import itertools
import sys

from PIL import Image

from fill import EXAMPLE, GEAR_AT_NIGHT, GEAR_BY_DAY, LIMIT_SIGN, Screen
from preview import Preview
from tests.test_extras import TIME

STEP, FILM_STEP, SECONDS = 0.04, 0.08, 44
HEIGHT, GAP, PANEL_WIDTH = 450, 8, 576
PARK, REVERSE, NEUTRAL, DRIVE = 1, 2, 3, 4
LEFT_FRONT, RIGHT_FRONT, LEFT_BACK, RIGHT_BACK, TRUNK, HOOD = 0x80, 0x20, 0x40, 0x10, 0x08, 0x04
ALL_DOORS = LEFT_FRONT | RIGHT_FRONT | LEFT_BACK | RIGHT_BACK | TRUNK | HOOD
MAKERS_DOORS = {"TextView_LF": LEFT_FRONT, "TextView_RF": RIGHT_FRONT, "TextView_LB": LEFT_BACK, "TextView_RB": RIGHT_BACK, "TextView_T": TRUNK, "TextView_H": HOOD}

# Each value holds from its second on.
DOORS = {0: 0, 1.5: LEFT_FRONT, 2.7: LEFT_FRONT | RIGHT_FRONT, 3.9: ALL_DOORS & ~(TRUNK | HOOD), 5.1: ALL_DOORS, 7: LEFT_BACK | TRUNK, 8.2: HOOD, 9.4: 0, 38: LEFT_FRONT | TRUNK, 39.8: ALL_DOORS, 41.6: RIGHT_BACK, 42.6: 0}
GEAR = {0: PARK, 10.6: REVERSE, 11.2: NEUTRAL, 11.6: DRIVE, 37.4: PARK}
DISTANCE = {0: 3, 15: 1, 17: 2, 18.5: 3, 20: 4, 22: 5, 23.5: 6, 25: 7, 27.5: 3}
LIMIT = {0: 0, 12: 50, 16: 100, 20: 130, 31: 50}
TIMES = {0: "17:58", 12: "17:59", 24: "18:00", 36: "18:01"}
LAMPS = {"TextView_seatBelts": {0: True, 11: False, 38: True}, "TextView_nearLight": {0: False, 21: True}, "TextView_sideLight": {0: False, 19.5: True}, "TextView_farLight": {0: False, 24: True, 28: False},
         "TextView_Breaklight": {0: False, 29: True, 38: False}, "TextView_stopSign": {0: False, 36.6: True}, "TextView_autoDr": {0: False, 22: True, 29: False}}
BLINKERS = {"TextView_turnLeft": (11.6, 14.5), "TextView_turnRight": (31.5, 35.5)}
NIGHTFALL, BLINK = 21, 0.4

# Straight lines between these points.
SPEED = (0, 0), (12, 0), (15, 50), (18, 88), (22, 131), (28.8, 134), (35.5, 0), (SECONDS, 0)
POWER = (0, 0), (12, 0), (13, 58), (18, 72), (22, 60), (24, 24), (28.8, 22), (29.6, -66), (34.5, -40), (35.5, 0), (SECONDS, 0)
BATTERY = (0, 78), (12, 78), (28, 71), (36, 74), (SECONDS, 74)
OUTSIDE = (0, 3), (12, 3), (34, -4), (SECONDS, -4)


def held(values, seconds):
    return next(value for start, value in reversed(values.items()) if start <= seconds)


def between(points, seconds):
    for (first, low), (last, high) in itertools.pairwise(points):
        if seconds <= last:
            return round(low + (high - low) * (seconds - first) / (last - first))


def car_at(seconds, metres):
    return {**EXAMPLE, "speed": between(SPEED, seconds), "power": between(POWER, seconds), "battery": between(BATTERY, seconds), "temperature": between(OUTSIDE, seconds), "left": between(BATTERY, seconds) * 2,
            "trip": EXAMPLE["trip"] + round(metres), "odometer": EXAMPLE["odometer"] + round(metres), "limit": held(LIMIT, seconds), "gear": held(GEAR, seconds), "doors": held(DOORS, seconds),
            "distance": held(DISTANCE, seconds)}


class Camera:
    def __init__(self, ui, name, font):
        self.preview, self.screen = Preview(ui, font, {}), Screen(ui, name)
        self.screen.fill(held(TIMES, 0), [LIMIT_SIGN], ["WindowSafeInterval"], **car_at(0, 0))
        self.limit_sign = next(number for number, part in self.screen.parts.items() if part["caption"] == LIMIT_SIGN)

    def move(self, seconds, metres):
        """What the maker's program does by itself, then the helper."""
        self.screen.texts[TIME] = held(TIMES, seconds)
        self.screen.visible[self.limit_sign] = held(LIMIT, seconds) > 0
        seen = self.screen.drive(STEP, **car_at(seconds, metres))
        for caption in MAKERS_DOORS.keys() & seen.keys():
            seen[caption]["visible"] = bool(held(DOORS, seconds) & MAKERS_DOORS[caption])
        for caption in LAMPS.keys() & seen.keys():
            seen[caption]["visible"] = held(LAMPS[caption], seconds)
        for caption, (start, end) in BLINKERS.items():
            seen[caption]["visible"] = start <= seconds < end and int((seconds - start) / BLINK) % 2 == 0
        for caption in ("TextViewGear", GEAR_AT_NIGHT if seconds >= NIGHTFALL else GEAR_BY_DAY):
            seen[caption] = seen.get(caption, {}) | {"visible": True, "text": "PRND"[held(GEAR, seconds) - PARK]}
        self.preview.values = seen

    def picture(self):
        whole = self.preview.draw(self.screen.screen)
        return whole.resize((round(whole.width * HEIGHT / whole.height), HEIGHT), Image.Resampling.LANCZOS)


def film(ui, font, every=STEP):
    """Every picture of the trip, one after another."""
    day, night, panel = (Camera(ui, name, font) for name in ("daymode", "nightmode", "phonelink"))
    metres, beside = 0, round(PANEL_WIDTH * HEIGHT / 600)
    for number in range(round(SECONDS / STEP)):
        seconds = number * STEP
        metres += between(SPEED, seconds) / 3.6 * STEP
        if number == round(NIGHTFALL / STEP):
            panel.screen.light(True)
        for camera in (day, night, panel):
            camera.move(seconds, metres)
        if number % round(every / STEP):
            continue
        wide, narrow = (night if seconds >= NIGHTFALL else day).picture(), panel.picture()
        both = Image.new("RGB", (wide.width + GAP + beside, HEIGHT), "white")
        both.paste(wide, (0, 0))
        both.paste(narrow.crop((narrow.width - beside, 0, narrow.width, HEIGHT)), (wide.width + GAP, 0))
        yield both


def main(ui, font, output, width="1100"):
    smaller = lambda picture: picture.resize((int(width), round(picture.height * int(width) / picture.width)), Image.Resampling.LANCZOS)
    first, *others = map(smaller, film(ui, font, FILM_STEP))
    first.save(output, save_all=True, append_images=others, duration=round(FILM_STEP * 1000), loop=0, quality=60, method=4)


if __name__ == "__main__":
    main(*sys.argv[1:])
