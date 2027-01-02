"""Builds the amber look, after the glowing displays of hot hatchbacks of the 1980s, into build/amber/ui from the maker's own screens.

Usage: python designs/amber.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import ICE
from drawing import icon, light, path, rect, SPEED_COLUMNS, column_at, share_at, shining, speed_columns, type_
from drawn_look import LAMP_COLOURS, Bars, DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind
from round_window import Scene
from segments import DIGIT, SLANT, arrow, digit, door_panes, door_places, dots, mitred
from too_fast import LIMIT_LINES
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, lit="#ffb21e", ghost="#33491c", field="#1a2a10", deep="#0d1408", pane="#22350f", writing="#d6a94a", fast="#ff6a3a", red="#ff3a1c", ice=ICE, charge="#9fc24a", dark="#140c02", lamp_off="#5d5a52", door="#2a2013", mark="#a08a58"),
    "Night": dict(shines=True, lit="#cf8d16", ghost="#1b2810", field="#0d1608", deep="#070b04", pane="#121d08", writing="#94742f", fast="#c54e28", red="#e2321a", ice=ICE, charge="#7c9a38", dark="#0c0701", lamp_off="#34322c", door="#17120a", mark="#66573a"),
}
WHEELS = Wheels("amber", {"speed": (122, 201), "panel_speed": (62, 102), "value": (15, 25), "small": (26, 42), "panel_small": (16, 26), "limit": (24, 39), "panel_limit": (16, 27)},
                {}, {"Clock": (2, "colon", .36), "Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36)}, fades=True)
SPEED_BARS, MOST_SPEED = 48, 240
ROOM = 6  # Around a bar, for its light.
ROW_HEIGHT, FOOT, LOWEST, HIGHEST = 86, 60, 8, 25


WEDGE, FROM_ZERO, BLOCKS, LINE = "wedge", "from zero", "blocks", "line"


@dataclass
class Row:
    """A scale from left to right, each in a shape of its own, so that no two are mistaken for each other. The bars of a wedge grow thicker from the left, or from zero to both sides. Blocks are all as high.
    A line is thin, and bends down at its cold end and up at its hot one. The marks stand evenly below it."""
    left: int
    top: int
    width: int
    word: str
    count: int
    marks: tuple
    shape: str = WEDGE

    def bar(self, number):
        """Its box on the screen."""
        step = (self.width - 24) / self.count
        x, wide = self.left + 12 + number * step + 1.2, step - 2.4
        if self.shape == BLOCKS:
            return x, self.top + FOOT - 20, wide, 20
        if self.shape == LINE:
            return x, self.top + FOOT - 24, wide, 22
        share = abs(2 * number + 1 - self.count) / (self.count - 1) if self.shape == FROM_ZERO else number / (self.count - 1)
        high = LOWEST + (HIGHEST - LOWEST) * share ** 1.3
        return x, self.top + FOOT - high, wide, high

    def drawn(self, number, colour, left=0, top=0):
        x, y, wide, high = self.bar(number)
        x, y = x - left, y - top
        if self.shape != LINE:
            return rect(x, y, wide, high, fill=colour)
        middle, thin = y + high / 2, 7
        start, end = middle + (high / 2 - thin / 2 if number == 0 else 0), middle - (high / 2 - thin / 2 if number == self.count - 1 else 0)
        bend = lambda y, first, last, near, far: f"{near:.1f} {first + y:.1f} {far:.1f} {last + y:.1f}"
        return path(f"M{x:.1f} {start - thin / 2:.1f}C{bend(-thin / 2, start, end, x + wide * .4, x + wide * .6)} {x + wide:.1f} {end - thin / 2:.1f}V{end + thin / 2:.1f}C{bend(thin / 2, end, start, x + wide * .6, x + wide * .4)} {x:.1f} {start + thin / 2:.1f}Z", fill=colour)

    def place(self, number):
        """The whole points its picture covers, with room for the light."""
        x, y, wide, high = self.bar(number)
        left, top = int(x) - ROOM, int(y) - ROOM
        return left, top, int(x + wide) + 1 + ROOM - left, int(y + high) + 1 + ROOM - top

    def mark(self, at):
        """Where the middle of what is written below stands."""
        if len(self.marks) == self.count:
            return self.left + 12 + (at + .5) * (self.width - 24) / self.count
        return self.left + 12 + at * (self.width - 24) / (len(self.marks) - 1)


def around(corners):
    """The whole points a picture with these corners covers, with room for its light."""
    across, down = zip(*corners)
    left, top = int(min(across)) - ROOM, int(min(down)) - ROOM
    return left, top, int(max(across)) + 1 + ROOM - left, int(max(down)) + 1 + ROOM - top


def shape(corners):
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"


@dataclass
class Arc:
    """The speed once more, as bars that grow longer along a quarter of a circle."""
    hub: tuple
    outer: float
    first: float
    last: float
    written: float
    size: int
    speeds: tuple  # those written beside it

    def turned(self, speed):
        return -88 + 86 * share_at(speed)

    def corners(self, number):
        start, end = (-88 + 86 * (number + at) / SPEED_COLUMNS for at in (.10, .90))
        inner = self.outer - self.first - (self.last - self.first) * (number / SPEED_COLUMNS) ** 1.2
        return [point(self.hub, radius, angle) for radius, angle in ((self.outer, start), (self.outer, end), (inner, end), (inner, start))]

    def drawn(self, number, colour, left=0, top=0):
        return path("M" + "L".join(f"{x - left:.2f} {y - top:.2f}" for x, y in self.corners(number)) + "Z", fill=colour)

    def rim(self, first, last):
        """A thin edge outside the bars from one speed to another, as (its box, its corners)."""
        gap, steps = self.outer * .012, range(5)
        angles = [self.turned(first) + (self.turned(last) - self.turned(first)) * at / 4 for at in steps]
        corners = [point(self.hub, self.outer + gap, angle) for angle in angles] + [point(self.hub, self.outer + gap * 3.2, angle) for angle in angles[::-1]]
        return around(corners), corners

    def place(self, number):
        return around(self.corners(number))


@dataclass
class Windows:
    glass: list
    strips: list
    fields: list
    rows: dict
    gap: Row
    arc: Arc
    door: tuple
    words: list
    rim: int


BATTERY, POWER, OUTSIDE = ("BATTERY %", 15, ("0", "25", "50", "75", "100"), BLOCKS), ("POWER kW", 16, ("80", "20", "0", "20", "80"), FROM_ZERO), ("OUTSIDE \u00b0C", 12, ("-20", "0", "20", "40"), LINE)
GAP = "GAP", 7, tuple("1234567")
PLACES = {
    "full": Windows([(60, 46, 400, 400), (540, 46, 520, 400), (1140, 46, 400, 400)], [(52, 502, 1496, 62)], [(560, 58, 480, 226), (1152, 58, 376, 376)],
                    {"BatteryBar": Row(74, 58, 372, *BATTERY), "PowerBar": Row(74, 155, 372, *POWER), "TemperatureBar": Row(74, 252, 372, *OUTSIDE)}, Row(74, 349, 372, *GAP),
                    Arc((1516, 430), 290, 28, 88, 322, 21, (40, 80, 120, 160, 240)), (56, 25), [("SPEED KM/H", 560, 58), ("LIMIT", 940, 58), ("TOTAL KM", 560, 284), ("TRIP KM", 868, 284), ("RANGE KM", 560, 356), ("TIME", 868, 356), ("SPEED KM/H", 1152, 58)], 16),
    "panel": Windows([(36, 92, 294, 178), (378, 92, 162, 178), (36, 308, 504, 190)], [(18, 16, 540, 46), (18, 534, 540, 54)], [(42, 97, 282, 119), (384, 97, 150, 167)],
                     {"BatteryBar": Row(42, 313, 243, *BATTERY), "PowerBar": Row(291, 313, 243, *POWER), "TemperatureBar": Row(42, 407, 243, *OUTSIDE)}, Row(291, 407, 243, *GAP),
                     Arc((524, 257), 114, 14, 38, 129, 13, (40, 80, 140, 240)), (46, 22), [("SPEED KM/H", 42, 97), ("LIMIT", 246, 97), ("TRIP KM", 42, 210), ("RANGE KM", 196, 210), ("SPEED KM/H", 384, 97)], 11),
}
DAY = dict(light1="-.45,-.72,.60", size1=".55,.18", colour1="3.0,3.0,2.9", light2=".94,-.05,.55", size2=".09,.6", colour2="1.8,1.9,2.1", room=".030,.032,.037", ceiling=".40,.42,.46", eye="900.", soft="true")
NIGHT = brighter(DAY, .40)
PLASTIC, TRIM, GLASS = "plastic", "trim", "glass"
KINDS = {PLASTIC: kind("#1d1e20", 0, .52, .2), TRIM: kind("#3a3c3f", 0, .34, .4), GLASS: kind("#0b0f08", 0, .10, .8, painted=True)}


def word(text, at, size, colour, anchor="middle"):
    return type_(text, at, size, colour, 600, 112, anchor=anchor)


class Amber(Real, DrawnLook):
    limit_to_the_end = True
    name, title, fonts, themes, wheels = "amber", "1980s AMBER", {"Saira": "saira.ttf"}, THEMES, WHEELS
    full = Layout("full", FULL, WHEELS.places(Speed=((754, 178), "speed"), SpeedLimit=((990, 119), "limit"), Odometer=((667, 334), "small"), TripCounter=((949, 334), "small"), RangeCounter=((611, 406), "small"), Clock=((937, 406), "small"),
                                              Battery=((410, 74), "value"), PowerCounter=((410, 171), "value"), Outside=((410, 268), "value")),
                  {name: (800 + side * (495 + 51 * at), 533) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 21, {"left": (88, 533), "right": (1512, 533)}, 25, (945, 88, 90, 62),
                  (526, 508, 56, 50), ((260, 392), 100), (966, 533), gear_sign=(938, 173, 104, 36),
                  warnings={"battery": (407, 533), "snow": (356, 533), "tire": (1193, 533), "cup": (1244, 533)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((147, 166), "panel_speed"), SpeedLimit=((287, 144), "panel_limit"), TripCounter=((97, 251), "panel_small"), RangeCounter=((232, 251), "panel_small"),
                                                 Battery=((258, 329), "value"), PowerCounter=((507, 329), "value"), Outside=((258, 423), "value")),
                   {name: (113 + 50 * at, 39) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 20, {"left": (52, 39), "right": (524, 39)}, 20, (256, 122, 62, 44),
                   (34, 538, 46, 46), ((412, 450), 100), (456, 561), gear_sign=(247, 178, 80, 26),
                   warnings={"snow": (242, 561), "battery": (281, 561), "cup": (320, 561), "tire": (359, 561)}, warning_radius=17)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return SHADE + light("weak", 2.4)

    def forged(self, theme, layout):
        places = PLACES[layout.name]
        s = Forge(layout.size, self.light(theme), KINDS, exposure=.95)
        s.board(PLASTIC, "-1.")
        for (x, y, w, h), rim in (*((box, 6 if layout.name == "full" else 4) for box in places.glass), *((box, 4) for box in places.strips)):
            s.slot((x, y, w, h), TRIM, rim, 2, 12, GLASS, 5)
        return s

    def background(self, theme, layout):
        """The display lies flat behind its glass, with everything that is dark on it."""
        places, ghost, size = PLACES[layout.name], theme["ghost"], 14 if layout is self.full else 12
        # Every label stands above its value, at the upper left.
        label = lambda text, left, top: word(text, (left + 12, top + 16), size, theme["lit"], "start")
        drawn = "".join(rect(*box, fill=theme["deep"], rx=6) for box in places.fields)
        for name, row in (*places.rows.items(), ("Gap", places.gap)):
            drawn += rect(row.left, row.top, row.width, ROW_HEIGHT, fill=theme["field"], rx=6) + "".join(row.drawn(number, ghost) for number in range(row.count)) + (self.low_zone(row, theme) if name in ("BatteryBar", "TemperatureBar") else "") + label(row.word, row.left, row.top)
            for at, text in enumerate(row.marks):
                drawn += word(text, (row.mark(at) + (8 if at == 0 else -8 if at == len(row.marks) - 1 else 0) * (len(row.marks) < row.count), row.top + 73), size, theme["writing"])
        arc = places.arc
        drawn += "".join(arc.drawn(number, ghost) for number in range(SPEED_COLUMNS))
        drawn += "".join(type_(value, point(arc.hub, arc.written, arc.turned(value)), arc.size, theme["lit"], 600, 100) for value in arc.speeds)
        left, top, width, height = layout.counters["Speed"][1]
        wide = width / 3
        drawn += "".join(f'<g transform="translate({left + (at + .5) * wide:.1f} {top + height / 2:.1f}) skewX({SLANT})">{rect(-wide * .43, -height * .44, wide * .86, height * .88, fill=theme["pane"], rx=wide * .13)}</g>' for at in range(3))
        drawn += "".join(moved(pane, layout.doors) for pane in door_panes(self.doors_of(layout), places.door, theme["door"], theme["mark"]).values())
        return super().background(theme, layout) + drawn + "".join(label(*words) for words in places.words)

    def low_zone(self, row, theme):
        """A thin line over the part of a scale that warns."""
        first, last = row.bar(0), row.bar(1 if row.shape == BLOCKS else 3)
        y = first[1] - 7 if row.shape == BLOCKS else first[1] - 2
        return rect(first[0], y, last[0] + last[2] - first[0], 3, fill=theme["red" if row.shape == BLOCKS else "ice"])

    def doors_of(self, layout):
        wide, high = PLACES[layout.name].door
        return door_places(wide + 4, high + 3)

    def lamp(self, name, radius, theme, on):
        if name in ("left", "right"):
            sign = arrow(name, radius * .7, fill=LAMP_COLOURS[name] if on else theme["lamp_off"])
            return shining(sign) if on else sign
        return super().lamp(name, radius * .98, theme, on)

    def gear(self, letter, width, height, theme, chosen):
        sign = lambda colour: type_(letter, (0, 1), height * .60, colour, 700, 100)
        return shining(rect(-width * .41, -height * .42, width * .82, height * .84, fill=theme["lit"], rx=5)) + sign(theme["dark"]) if chosen else sign(theme["mark"])

    def limit(self, width, height, theme, known):
        frame = f'<g transform="skewX({SLANT})">{rect(-width * .43, -height * .41, width * .86, height * .82, fill=theme["pane"], stroke=theme["red"], stroke_width=height * .06, rx=height * .11)}</g>'
        return shining(frame) if known else f'<g opacity=".25">{frame}</g>'

    speed_ink = "lit"

    def ready_colour(self, theme):
        return theme["lit"]

    def gear_sign(self, text, width, height, theme, colour):
        size = height * .42
        wide = size * (1 + .74 * len(text))
        return shining(rect(-wide / 2, -size * .8, wide, size * 1.6, fill=colour, rx=size * .3)) + type_(text, (0, 1), size, theme["dark"], 700, 104, size * .05)

    def number(self, sign, width, height, theme, face):
        return digit(sign, height * DIGIT, theme["lit"], 0 if height > 100 else .08, shape=mitred, thick=.165 if height > 100 else .15)

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["lit"])

    def bars(self, layout, theme):
        places = PLACES[layout.name]
        arc, columns = places.arc, speed_columns(SPEED_BARS)
        rims = {value: arc.rim(value, MOST_SPEED if value == max(LIMIT_LINES) else value + 5) for value in LIMIT_LINES}
        found = {"SpeedBar": Bars([number is not None and (arc.place(number), f"SpeedBar{number}") for number in columns], {f"SpeedBar{number}": shining(arc.drawn(number, theme["lit"], *arc.place(number)[:2])) for number in columns if number is not None}),
                 "LimitLine": Bars([(box, f"limit_{value}") for value, (box, _) in rims.items()], {f"limit_{value}": shining(path(shape((x - box[0], y - box[1]) for x, y in corners), fill=theme["red"])) for value, (box, corners) in rims.items()})}
        cells = lambda name, row, colour_of, numbers, before=0: {name: Bars([False] * before + [(row.place(number), f"{name}{number}") for number in numbers], {f"{name}{number}": self.lit_bar(row, number, theme[colour_of(number)]) for number in numbers})}
        battery, power, outside = places.rows.values()
        amber, colder = lambda _: "lit", 4
        return (found | cells("BatteryBar", battery, amber, range(battery.count)) | cells("LowBatteryBar", battery, lambda _: "red", range(3)) | cells("PowerBar", power, lambda number: "charge" if number < power.count / 2 else "lit", range(power.count))
                | cells("TemperatureBar", outside, amber, range(outside.count), colder) | cells("FrostBar", outside, lambda _: "ice", range(5), colder))

    def lit_bar(self, row, number, colour, at=None):
        """Drawn from the upper left corner of its place, or from another point."""
        return shining(row.drawn(number, colour, *(at or row.place(number)[:2])))

    def scene_for(self, layout, theme):
        places, middle = PLACES[layout.name], layout.window[0]
        row = places.gap
        across, down = 3 * places.door[0] + 20, 2 * places.door[1] + 15
        return Scene(self.shapes(theme), "", "", {name: shining(pane) for name, pane in door_panes(self.doors_of(layout), places.door, theme["red"], "#fff").items()}, [self.lit_bar(row, number, theme["lit"], middle) for number in range(row.count)],
                     area=(row.left - middle[0], row.top - middle[1], row.width, ROW_HEIGHT), doors_area=(-across / 2, -down / 2, across, down))

    def tile(self, theme):
        width, height = self.wheels.sizes["speed"]
        left, top = self.full.counters["Speed"][1][:2]
        speed = "".join(moved(self.number(sign, width, height, theme, ""), (left + (at + .5) * width, top + height / 2)) for at, sign in enumerate("088"))
        return f'<svg width="106" height="60" viewBox="520 40 560 317">{self.background(theme, self.full)}{speed}</svg>'

    front, quiet, mark, behind_chosen = "#ffb21e", "#d6a94a", "#ff3a1c", "#ffb21e1a"


if __name__ == "__main__":
    Amber().main(*sys.argv[1:])
