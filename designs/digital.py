"""Builds the digital look, after the green fluorescent dashboards of sports cars of the 1980s, into build/digital/ui from the maker's own screens.

Usage: python designs/digital.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from drawing import icon, light, path, rect, SPEED_COLUMNS, column_at, share_at, shining, speed_columns, speeds_written, type_
from drawn_look import GEARS, Bars, DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind
from round_window import Scene
from segments import DIGIT, arrow, digit, door_panes, door_places, dots, drums
from too_fast import LIMIT_LINES

THEMES = {
    "Day": dict(shines=False, main="#4dffb4", ghost=.10, amber="#ff9a2a", red="#ff3a2c", curve="#ff6a3a", blue="#6aa8ff", ink="#e8ece9", grid="#5a676b", line="#dfe6e2", dark="#04140d"),
    "Night": dict(shines=True, main="#2cbd84", ghost=.06, amber="#d17b20", red="#e03324", curve="#c24d28", blue="#4a7fcc", ink="#8fa39a", grid="#26302f", line="#a9b6b0", dark="#020a06"),
}
LAMPS = {"low": "main", "side": "main", "hold": "main", "left": "main", "right": "main", "high": "blue", "wheel": "blue", "fog": "amber", "belt": "red", "brake": "red"}
SPEED_BARS, FAST = 48, 130
ROOM = 6  # Around a bar, for its light.
WHEELS = Wheels("digital", {"speed": (69, 114), "panel_speed": (52, 85), "power": (32, 52), "clock": (30, 50), "small": (22, 36), "limit": (23, 38), "panel_limit": (19, 32), "drum": (30, 40), "panel_power": (24, 40), "battery": (19, 31)},
                {"Outside": dict.fromkeys(range(3), "amber"), "PowerCounter": dict.fromkeys(range(3), "bright"), "Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}},
                {"Clock": (2, "colon", .36), "TripCounter": (4, "dot", .36)}, fades=True)


@dataclass
class Scale:
    """Cells above each other, counted from below: the upper left corner of all, the size of one, how many, and what is written beside it, from the lowest to the highest."""
    left: int
    top: int
    width: int
    height: int
    count: int
    marks: tuple

    def box(self, number):
        return self.left - ROOM, self.top + (self.count - 1 - number) * self.height - ROOM, self.width + 2 * ROOM, self.height + 2 * ROOM

    def cell(self, colour):
        return rect(ROOM, ROOM + 1.5, self.width, self.height - 3, fill=colour)


@dataclass
class Glass:
    """Where the windows of one screen are: the outline of the board, the windows, the graph as (left, width, foot, height), the scales, the size of a door's cell, and the windows that are divided, as (window, columns, rows)."""
    outline: list
    windows: list
    graph: tuple
    scales: dict
    gap: Scale
    door: tuple
    divided: list

    def every_window(self):
        return self.windows + [window for window, _, _ in self.divided]


GLASSES = {
    "full": Glass([(236, 34), (1364, 34), (1572, 330), (1572, 566), (28, 566), (28, 330)],
                  [(560, 58, 420, 122), (420, 224, 760, 230), (446, 206, 118, 58), (120, 262, 200, 190), (1226, 262, 262, 190), (96, 494, 214, 46), (600, 494, 400, 46), (1060, 494, 200, 46), (1290, 494, 214, 46)], (430, 740, 446, 193),
                  {"BatteryBar": Scale(144, 275, 60, 11, 15, ("E", "\u00bd", "F")), "TemperatureBar": Scale(1328, 277, 26, 10, 16, ("40", "0", "40")), "PowerBar": Scale(1414, 277, 26, 10, 16, ("80", "0", "80"))}, Scale(1244, 280, 26, 22, 7, ("1", "7")), (47, 23), [((259, 46, 240, 42), 4, 1), ((1101, 46, 240, 42), 4, 1), ((401, 494, 142, 46), 3, 2)]),
    "panel": Glass([(44, 10), (532, 10), (566, 60), (566, 590), (10, 590), (10, 60)],
                   [(158, 62, 262, 92), (24, 170, 528, 136), (54, 88, 90, 48), (24, 352, 158, 126), (196, 352, 356, 126), (186, 492, 366, 40), (24, 544, 250, 38), (302, 544, 250, 38)], (31, 514, 299, 110),
                   {"BatteryBar": Scale(38, 362, 46, 7, 15, ("E", "\u00bd", "F")), "TemperatureBar": Scale(328, 359, 28, 7, 16, ("40", "0", "40")), "PowerBar": Scale(448, 359, 28, 7, 16, ("80", "0", "80"))}, Scale(216, 361, 28, 15, 7, ("1", "7")), (50, 20), [((112, 22, 352, 30), 8, 1), ((24, 492, 150, 40), 3, 2)]),
}
WORDS = {"full": [("KM/H", (626, 148), 24, "main"), ("kW", (584, 246), 16, "ink"), ("BATTERY", (190, 238), 18, "ink"), ("GAP", (1262, 238), 15, "ink"), ("OUTSIDE", (1346, 238), 15, "ink"), ("USE", (1440, 238), 15, "ink"), ("KM", (336, 518), 16, "ink"),
                  ("TRIP", (1228, 519), 15, "main"), ("RANGE KM", (1436, 519), 15, "main"), ("%", (284, 386), 17, "main"), ("\u00b0C", (1428, 142), 18, "amber")],
         "panel": [("KM/H", (208, 134), 18, "main"), ("kW", (99, 78), 13, "ink"), ("BATTERY", (103, 339), 14, "ink"), ("GAP", (243, 339), 14, "ink"), ("OUTSIDE \u00b0C", (358, 339), 14, "ink"), ("USE", (474, 339), 14, "ink"), ("TRIP KM", (229, 564), 13, "main"), ("RANGE KM", (500, 564), 13, "main"), ("%", (150, 443), 14, "main")]}
SPEED_SCALE = {"full": (27, 19, 20), "panel": (18, 14, 40)}  # How far below the graph, how large, and the step between two numbers.
DAY = dict(light1="-.45,-.72,.60", size1=".55,.18", colour1="2.6,2.6,2.5", light2=".94,-.05,.55", size2=".09,.6", colour2="1.5,1.6,1.8", room=".030,.032,.037", ceiling=".40,.42,.46", eye="900.", soft="true")
NIGHT = brighter(DAY, .45)
HOOD, BOARD, HOLLOW, EDGE = "hood", "board", "hollow", "edge"
KINDS = {HOOD: kind("#3a3633", 0, .66, .12, more="m.colour*=.85+.3*cloud(p.xy*.02);"), BOARD: kind("#0b0d0e", 0, .30, .55, painted=True), HOLLOW: kind("#030504", 0, .10, .9, painted=True), EDGE: kind("#4a4b4e", 0, .25, .6)}


def word(text, at, size, colour, anchor="middle"):
    return type_(text, at, size, colour, 600, 118, anchor=anchor)


def grid(width, height, colour):
    return path("".join(f"M{x} 0V{height}" for x in range(20, width, 26)) + "".join(f"M0 {y}H{width}" for y in range(40, height, 26)), stroke=colour, stroke_width=1.2, fill="none")


def climb(share):
    """How high the graph stands at this share of the scale."""
    return .24 + .76 * math.exp(-((share - .80) / .42) ** 2)


def speed_bar(graph, column):
    """The box of a bar and the cells it is made of."""
    left, width, foot, height = graph
    step = width / SPEED_COLUMNS
    high = height * climb((column + .5) / SPEED_COLUMNS)
    cells = max(1, round(high / 12))
    return left + column * step, foot - high, step * .74, high, cells


def bar_picture(graph, number, colour, left=0, top=0):
    x, y, wide, high, cells = speed_bar(graph, number)
    return "".join(rect(x - left, y - top + cell * high / cells, wide, high / cells - 2.2, fill=colour) for cell in range(cells))


class Digital(Real, DrawnLook):
    name, title, fonts, themes, wheels = "digital", "1980s DIGITAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    room_for_light = 3
    full = Layout("full", FULL, WHEELS.places(Speed=((848, 119), "speed"), PowerCounter=((505, 235), "power"), Clock=((262, 142), "clock"), Outside=((1360, 142), "clock"), Battery=((284, 357), "battery"), Odometer=((203, 517), "drum"),
                                              TripCounter=((1138, 517), "small"), RangeCounter=((1348, 517), "small"), SpeedLimit=((1052, 138), "limit")),
                  {**{name: (289 + 60 * at, 67) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1131 + 60 * at, 67) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 27, {"left": (408, 126), "right": (1192, 126)}, 24, (1004, 90, 96, 96),
                  (604, 496, 98, 42), ((1257, 357), 100), (472, 517))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((332, 108), "panel_speed"), PowerCounter=((99, 112), "panel_power"), Outside=((397, 440), "battery"), Battery=((150, 418), "battery"), TripCounter=((108, 563), "small"), RangeCounter=((410, 563), "small"), SpeedLimit=((468, 108), "panel_limit")),
                   {name: (134 + 44 * at, 37) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 19, {"left": (86, 37), "right": (490, 37)}, 18, (428, 68, 80, 80), (189, 493, 90, 38), ((230, 413), 100), (100, 512))

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return SHADE + light("weak", 2.4)

    def lamp_size(self, radius):
        return 2 * (radius + self.room_for_light), 2 * (round(radius * .8) + self.room_for_light)

    def forged(self, theme, layout):
        glass, shines = GLASSES[layout.name], theme["shines"]
        s = Forge(layout.size, self.light(theme), KINDS, glows=.22 if shines else 0, exposure=.9)
        s.board(HOOD, "noise(q*.9)*.9+cloud(q*.06)*1.2")
        s.frame(glass.outline, EDGE, *((14, 26, 14) if layout is self.full else (9, 19.2, 9)), BOARD)
        s.print(grid(*layout.size, theme["grid"]), shines=shines)
        for x, y, w, h in glass.every_window():
            s.box(x - 5, y - 5, w + 10, h + 10, -10, 6, EDGE, 6, 2)
            s.box(x, y, w, h, -10, 6.6, HOLLOW, 3, .4)
            s.print(rect(x - 1.5, y - 1.5, w + 3, h + 3, fill="#030504", stroke=theme["line"], stroke_width=2.4), shines=shines)
        s.print(self.dividers(theme, glass), shines=shines)
        return s

    def dividers(self, theme, glass):
        lines = "".join("".join(f"M{x + w * at / columns:.1f} {y}v{h}" for at in range(1, columns)) + "".join(f"M{x} {y + h * at / rows:.1f}h{w}" for at in range(1, rows)) for (x, y, w, h), columns, rows in glass.divided)
        return path(lines, fill="none", stroke=theme["line"], stroke_width=1.4, opacity=.45)

    def off(self, theme, content):
        """A sign that is off stays faintly visible, like the dark bars of a number."""
        return f'<g opacity="{theme["ghost"] * 3.4:.2f}">{content}</g>'

    def background(self, theme, layout):
        """The dark cells and the writing lie flat behind the glass."""
        glass, main, ghost = GLASSES[layout.name], theme["main"], theme["ghost"]
        left, width, foot, height = glass.graph
        below, size, step = SPEED_SCALE[layout.name]
        drawn = f'<g opacity="{ghost}">' + "".join(bar_picture(glass.graph, number, main) for number in range(SPEED_COLUMNS)) + "</g>"
        drawn += shining(path("M" + "L".join(f"{left + width * at / 60:.1f} {foot - height * climb(at / 60) - 9:.1f}" for at in range(61)), fill="none", stroke=theme["curve"], stroke_width=3.2))
        drawn += "".join(word(value, (left + width * share_at(value), foot + below), size, theme["ink"] if value < FAST + 5 else theme["curve"]) for value in speeds_written(step))
        for name, scale in (*glass.scales.items(), ("Gap", glass.gap)):
            colour = theme[self.colour_of(name)]
            drawn += f'<g opacity="{ghost}">' + "".join(moved(scale.cell(colour), scale.box(number)[:2]) for number in range(scale.count)) + "</g>"
            high, last = scale.count * scale.height, len(scale.marks) - 1
            for at, mark in enumerate(scale.marks):
                y = scale.top + high - 5 - (high - 10) * at / last
                drawn += rect(scale.left + scale.width + 6, y - 1.2, 9, 2.4, fill=main) + word(mark, (scale.left + scale.width + 19, y + .5), 16 if layout is self.full else 14, main, "start")
        drawn += self.off(theme, "".join(moved(content, layout.doors) for content in door_panes(door_places(*glass.door), glass.door, "none", theme["main"]).values()))
        return super().background(theme, layout) + drawn + "".join(word(text, at, size, theme[colour]) for text, at, size, colour in WORDS[layout.name])

    def colour_of(self, scale):
        return "amber" if scale == "PowerBar" else "main"

    def lamp(self, name, radius, theme, on):
        colour = theme[LAMPS[name]]
        if name in ("left", "right"):
            return shining(arrow(name, radius, fill=colour)) if on else arrow(name, radius, fill="none", stroke=theme["line"], stroke_width=2.6)
        return shining(icon(name, (0, 0), radius * 1.12, colour)) if on else self.off(theme, icon(name, (0, 0), radius * 1.12, theme["main"]))

    def gear(self, letter, width, height, theme, chosen):
        wide, high = width * .84, height * .86
        sign = lambda colour: type_(letter, (0, 1), height * .66, colour, 600, 118)
        return shining(rect(-wide / 2, -high / 2, wide, high, fill=theme["main"], rx=3)) + sign(theme["dark"]) if chosen else f'<g opacity=".5">{sign(theme["main"])}</g>'

    def limit(self, width, height, theme, known):
        ring = f'<circle r="{width * .4375}" fill="#030504" stroke="{theme["red"]}" stroke-width="{width * .07}"/>'
        return shining(ring) if known else f'<g opacity="{theme["ghost"] * 3}">{ring}</g>'

    speed_ink = "main"

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return type_(sign, (0, 1), height * .73, "#141414" if face == "tenth" else theme["ink"], 600, 100)
        return digit(sign, height * DIGIT, theme["amber" if face == "amber" else "main"], theme["ghost"])

    def wheel(self, width, height, theme, face):
        """The mileage stands on drums, and the last one is white."""
        return drums(width, height, self.wheels.sizes["drum"][1], "#1d1f20" if face == "drum" else theme["ink"]) if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["main"])

    def bars(self, layout, theme):
        glass, found = GLASSES[layout.name], {}
        for name, numbers, colour in (("SpeedBar", speed_columns(SPEED_BARS), "main"), ("LimitLine", [int(column_at(value)) for value in LIMIT_LINES], "red")):
            places, drawn = [], {}
            for number in numbers:
                if number is None:
                    places.append(None)
                    continue
                x, y, wide, high, _ = speed_bar(glass.graph, number)
                left, top = int(x) - ROOM, int(y) - ROOM
                places.append(((left, top, int(x + wide) + 1 + ROOM - left, glass.graph[2] + ROOM - top), f"{name}{number}"))
                drawn[f"{name}{number}"] = shining(bar_picture(glass.graph, number, theme[colour], left, top))
            found[name] = Bars(places, drawn)
        for name, scale in glass.scales.items():
            found[name] = Bars([(scale.box(number), name) for number in range(scale.count)], {name: shining(scale.cell(theme[self.colour_of(name)]))})
        return found

    def scene_for(self, layout, theme):
        glass = GLASSES[layout.name]
        gap, (x, y) = glass.gap, layout.window[0]
        marks = [shining(moved(gap.cell(theme["main"]), (left - x, top - y))) for left, top, _, _ in map(gap.box, range(gap.count))]
        doors = {name: shining(pane) for name, pane in door_panes(door_places(*glass.door), glass.door, theme["red"], theme["dark"]).items()}
        wide, high = gap.width + 2 * ROOM, gap.count * gap.height + 2 * ROOM
        across, down = 3 * glass.door[0] + 20, 2 * glass.door[1] + 15
        return Scene(self.shapes(theme), "", "", doors, marks, area=(gap.left - ROOM - x, gap.top - ROOM - y, wide, high), doors_area=(-across / 2, -down / 2, across, down))

    def tile(self, theme):
        glass = GLASSES["full"]
        lit = "".join(bar_picture(glass.graph, number, theme["main"]) for number in range(27))
        speed = "".join(moved(digit(sign, 96, theme["main"], theme["ghost"]), (779 + 69 * at, 119)) for at, sign in enumerate("088"))
        return f'<svg width="106" height="60" viewBox="414 40 770 436">{self.background(theme, self.full)}{lit}{speed}</svg>'

    front, quiet, mark, behind_chosen, sidebar_board = "#4dffb4", "#b9c4bf", "#ff9a2a", "#4dffb41a", BOARD

    def finish_sidebar(self, board, width, height):
        board.print(grid(width, height, THEMES["Day"]["grid"]))


if __name__ == "__main__":
    Digital().main(*sys.argv[1:])
