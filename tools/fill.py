"""Draws a screen of the display on this PC as the helper would fill it, with the car's values given.

It runs the helper itself on the screen's real parts. What the maker's program shows by itself, such as the lamps, comes from shown.

Usage: python tools/fill.py <ui folder> <screen name> <font file> <picture to write> [speed=87 power=24 battery=72 time=17:42 shown=TextView_nearLight,TextView_turnRight hidden=WindowSafeInterval light=night distance_set_to=5 tires=230,290,290,290 driven=125 ...]
"""
import ctypes
import functools
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from layout import parts, unpack
from preview import Preview
from tests.test_extras import Helper, LIBRARY, MakerString, Place, TIME, build

EXAMPLE = {"speed": 87, "power": 24, "trip": 12_340, "temperature": -12, "battery": 72, "left": 148, "odometer": 48_199_500, "limit": 130, "gear": 4, "doors": 0, "distance": 3, "brightness": 55, "tires": (290, 300, 290, 310)}
LIMIT_SIGN = "TextView_LimitSpeed"
MAKERS_NIGHT = {"Window_driving": ("DayMode/P3.png", "NightMode/P3.png"), "TextView_Road": ("DayMode/adas/adas_road.png", "NightMode/adas/road.png"),
                "TextView_remainMileageIcon": ("DayMode/remain_iconicon.png", "NightMode/remainmileage_icon.png")}
GEAR_BY_DAY, GEAR_AT_NIGHT = "TextView_gearDay", "TextView_gear"


@functools.cache
def prepare():
    """The library cannot be built again while it is in use."""
    build(LIBRARY)


class Screen(Helper):
    def __init__(self, ui, name):
        prepare()
        self.setUp()
        self.screen = unpack((pathlib.Path(ui) / f"{name}.ftu").read_bytes())
        self.parts = {part["id"]: part for part in parts(self.screen).values() if "id" in part}
        self.places = {number: Place(*(part["position"][side] for side, _ in Place._fields_)) for number, part in self.parts.items()}

    def fill(self, time, shown, hidden=(), seconds=5, **car):
        self.texts = {number: part.get("text") or "" for number, part in self.parts.items()} | {TIME: time}
        self.open(*self.parts)
        self.visible.update({number: (part["visible"] or part["caption"] in shown) and part["caption"] not in hidden for number, part in self.parts.items()})
        held = {}

        def text(part):
            written = self.texts[part].encode()
            held[part] = MakerString(written, len(written))
            return ctypes.addressof(held[part])

        self.maker.get_text = type(self.maker.get_text)(text)
        if not self.library.find_extras(self.at, ctypes.byref(self.maker), ctypes.c_void_p(1)):
            return {}
        return self.drive(seconds, **car)

    def light(self, night):
        """The maker's program changes the screen beside the phone, then the helper follows."""
        for number, part in self.parts.items():
            if part["caption"] in MAKERS_NIGHT:
                self.picture[number] = f"theme_classic/{MAKERS_NIGHT[part['caption']][night]}"
            elif part["caption"] in (GEAR_BY_DAY, GEAR_AT_NIGHT):
                self.visible[number] = (part["caption"] == GEAR_AT_NIGHT) == night
        super().light(night)

    def let_hours_pass(self, minutes, **car):
        for _ in range(minutes):
            self.car(after=60, **car)

    def drive(self, seconds, **car):
        """Lets the time pass, and says how every part looks then."""
        for _ in range(round(seconds / 0.02)):
            self.car(after=0.02, **car)
        return {part["caption"]: {"visible": self.visible[number], "position": {side: getattr(self.places[number], side) for side, _ in Place._fields_},
                                  "alpha": self.alpha.get(number, 255), "angle": self.angle.get(number, 0),
                                  **({"picture": self.picture[number]} if number in self.picture else {})} for number, part in self.parts.items()}


def main(ui, name, font, output, *given):
    values = dict(value.split("=", 1) for value in given)
    night = values.pop("light", "day") == "night" and name == "phonelink"
    time, shown = values.pop("time", "17:42"), values.pop("shown", "TextView_nearLight,TextView_seatBelts,TextView_turnRight," + LIMIT_SIGN).split(",")
    just_set, driven = values.pop("distance_set_to", None), int(values.pop("driven", 0))
    tires = {"tires": tuple(map(int, values.pop("tires").split(",")))} if "tires" in values else {}
    hidden = values.pop("hidden", "WindowSafeInterval,TextView_Breaklight").split(",")
    gear = "xPRND"[int(values.get("gear", EXAMPLE["gear"]))]
    screen = Screen(ui, name)
    car = {**EXAMPLE, **{key: int(value) for key, value in values.items()}, **tires}
    filled = screen.fill(time, shown, hidden, **car)
    if driven:
        screen.let_hours_pass(driven, **car)
        filled = screen.drive(1, **car)
    if night:
        screen.light(True)
        filled = screen.drive(1, **car)
    if just_set:
        filled = screen.drive(2, **car | {"distance": int(just_set)})
    for caption in ("TextViewGear", GEAR_AT_NIGHT if night else GEAR_BY_DAY):
        filled.setdefault(caption, {"visible": True})["text"] = gear
    Preview(ui, font, filled).draw(screen.screen).save(output)


if __name__ == "__main__":
    main(*sys.argv[1:])
