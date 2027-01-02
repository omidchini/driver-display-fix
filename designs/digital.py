"""Builds the digital look, after the green fluorescent dashboards of sports cars of the 1980s, into build/digital/ui from the maker's own screens.

Usage: python designs/digital.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BARS, HARDEST, SOFTEST
from drawing import circle, icon, kilowatts_at, light, path, rect, shining, type_
from drawn_look import LAMP_COLOURS, Bars, Column, DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind
from round_window import Scene
from segments import DIGIT, DOOR_SIGNS, arrow, digit, door_places, dots, drums
from vintage_pictures import ICE

THEMES = {
    "Day": dict(shines=False, main="#35e07c", ghost=.07, dark="#0f2c1c", use="#ff9426", dark_use="#33200c", red="#ff3a2c", ice=ICE, ink="#eef2ee", field="#201612", mark="#6a574b"),
    "Night": dict(shines=True, main="#33c07c", ghost=.05, dark="#0a2015", use="#d97b20", dark_use="#281a0a", red="#e03324", ice="#4fa8dc", ink="#a9b8b2", field="#150f0d", mark="#4a3d35"),
}
ROOM = 6  # Around what shines, for its light.
STEPS, STEPS_BELOW = 48, 16
SPEED_BOX_LINE = 2.4
BLACK = "#040505"
WHEELS = Wheels("digital", {"speed": (62, 101), "panel_speed": (54, 88), "large": (31, 50), "clock": (23, 37), "small": (22, 36), "tiny": (16, 27), "limit": (20, 34), "panel_limit": (19, 32), "drum": (30, 40)},
                {"PowerCounter": dict.fromkeys(range(3), "use"), "Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}},
                {"Clock": (2, "colon", .36), "TripCounter": (4, "dot", .36), "TireCounter": (1, "dot", .36)}, fades=True)


@dataclass
class Scale:
    """A column of cells on a black field: its middle, its foot and its top, how wide and how many, and what is written beside it, as (share, text)."""
    middle: int
    foot: int
    top: int
    width: int
    count: int
    marks: tuple

    def high(self):
        return (self.foot - self.top) / self.count

    def cell(self, number, colour):
        return rect(self.middle - self.width / 2, self.foot - (number + 1) * self.high() + 1.2, self.width, self.high() - 2.4, fill=colour)

    def box(self, number):
        """Of a cell with its light, on whole points."""
        top = math.floor(self.foot - (number + 1) * self.high()) - ROOM
        return self.middle - self.width // 2 - ROOM, top, self.width + 2 * ROOM, math.ceil(self.high()) + 1 + 2 * ROOM

    def whole(self):
        return self.middle - self.width // 2, self.top, self.width, self.foot - self.top


@dataclass
class Graph:
    """The power under its curve: the left and the right edge, the foot, and how high the curve rises above it at first and then."""
    left: int
    right: int
    foot: int
    low: int
    rise: int

    def curve(self, share):
        """Nearly level at first, steep in the middle, and a little lower at the end."""
        return self.foot - self.low - self.rise * (.5 - .5 * math.cos(math.pi * min(1, max(0, (share - .10) / .68)))) + .25 * self.rise * max(0, (share - .78) / .22) ** 1.5

    def at(self, share):
        return self.left + (self.right - self.left) * share

    def edge(self):
        return [(self.at(number / 80), self.curve(number / 80)) for number in range(81)]


@dataclass
class Glass:
    """Where the displays of one screen stand: the outline of the board, where the grid ends, the lip with the lamps, the box of the speed, the graph, the box of its number, the scales, the lines, and the words as (text, at, size, anchor)."""
    outline: str
    grid: str
    ledge: int
    lip: tuple
    speed: tuple
    graph: Graph
    number: tuple
    scales: dict
    lines: list
    boxes: list
    words: list
    signs: dict
    gap: tuple


def capped(x0, y0, x1, y1, slanted, corner):
    """The distance to a board whose upper corners are cut off, as the shader measures it."""
    middle = (x0 + x1) / 2
    return lambda grow: (f"smax(max(q.y-{y1 + grow:.1f},{y0 - grow:.1f}-q.y),max(dot(vec2(abs(q.x-{middle:.1f})-{slanted + grow:.1f},q.y-{y0:.1f}),vec2(.80,-.60)),abs(q.x-{middle:.1f})-{(x1 - x0) / 2 + grow:.1f}),{corner:.1f})")


EMPTY_TO_FULL = ((0, "E"), (.5, "\u00bd"), (1, "F"))
DEGREES, BAR, KILOMETRES = ((0, "\u221220"), (.5, "10"), (1, "40")), BARS[::2], ((0, "0"), (.5, "250"), (1, "500"))
GLASSES = {
    "full": Glass(capped(20, 64, 1580, 584, 650, 40), "M192 66H1408L1566 270V476H34V270Z", 478, (180, 8, 1240, 64, 22), (566, 82, 352, 120), Graph(556, 1080, 436, 62, 118), (570, 245, 122, 60),
                  {"BatteryBar": Scale(330, 430, 302, 46, 15, EMPTY_TO_FULL), "TemperatureBar": Scale(1222, 430, 302, 32, 12, DEGREES), "TireColumn": Scale(1322, 430, 302, 32, 12, BAR), "RangeColumn": Scale(1422, 430, 302, 32, 12, KILOMETRES)},
                  [(566, 1010, 202), (196, 400, 286), (196, 400, 448), (1190, 1492, 286), (1190, 1492, 448), (1040, 1490, 544)], [(66, 504, 254, 48), (636, 504, 328, 48)],
                  [("SPEED", (512, 186), 24), ("POWER", (494, 436), 24), ("kW", (718, 292), 19), ("km/h", (866, 146), 25), ("BATTERY", (262, 268), 20), ("RANGE", (1434, 266), 17), ("%", (283, 388), 19), ("\u00b0C", (1264, 464), 16), ("bar", (1347, 464), 16), ("km", (1436, 466), 16),
                   ("KM", (296, 529), 16), ("TIME", (1108, 561), 13), ("TRIP KM", (1262, 561), 13), ("RANGE KM", (1420, 561), 13)],
                  {"battery": (364, 266), "snow": (1236, 266), "tire": (1336, 266)}, (601, 189, 46, 8)),
    "panel": Glass(capped(8, 48, 568, 592, 258, 20), "M34 50H542L566 82V478H10V82Z", 480, (14, 6, 548, 48, 14), (112, 62, 262, 110), Graph(60, 516, 300, 40, 70), (78, 184, 112, 52),
                   {"BatteryBar": Scale(154, 462, 372, 38, 15, EMPTY_TO_FULL), "TireColumn": Scale(268, 462, 372, 28, 12, BAR), "TemperatureBar": Scale(372, 462, 372, 28, 12, DEGREES)},
                   [(112, 470, 172)], [(180, 492, 216, 42)], [("kW", (208, 224), 15), ("km/h", (336, 124), 20), ("%", (68, 456), 16), ("\u00b0C", (494, 456), 16), ("bar", (283, 352), 15), ("TRIP KM", (88, 548), 13), ("RANGE KM", (488, 548), 13)],
                   {"battery": (169, 352), "snow": (387, 352)}, (134, 161, 36, 6)),
}
DAY = dict(light1="-.45,-.72,.60", size1=".55,.18", colour1="2.6,2.6,2.5", light2=".94,-.05,.55", size2=".09,.6", colour2="1.5,1.6,1.8", room=".030,.032,.037", ceiling=".40,.42,.46", eye="900.", soft="true")
NIGHT = brighter(DAY, .45)
HOOD, BOARD, LIP, EDGE, SLOT = "hood", "board", "lip", "edge", "hollow"
KINDS = {HOOD: kind("#2c2d30", 0, .60, .12), BOARD: kind("#0c0d0e", 0, .20, .7, painted=True), LIP: kind("#1b1c1e", 0, .42, .35), EDGE: kind("#4a4b4e", 0, .25, .6), SLOT: kind("#030504", 0, .10, .9, painted=True)}
LEFT_LAMPS, RIGHT_LAMPS = ("tire", "battery", "brake", "belt", "hold", "wheel"), ("fog", "high", "side", "low", "snow", "cup")


def row_of_lamps(first, second, step, y):
    """Six fields on each side, with the warnings at both ends, as (lamps, warnings)."""
    found = {name: (left + at * step, y) for left, names in ((first, LEFT_LAMPS), (second, RIGHT_LAMPS)) for at, name in enumerate(names)}
    warnings = ("tire", "battery", "snow", "cup")
    return {name: at for name, at in found.items() if name not in warnings}, {name: found[name] for name in warnings}


def word(text, at, size, colour, anchor="middle"):
    return type_(text, at, size, colour, 600, 104, anchor=anchor)


class Digital(Real, DrawnLook):
    name, title, fonts, themes, wheels = "digital", "1980s DIGITAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"temperature -20 40 1 range 0 500 1 tire {SOFTEST} {HARDEST} 1"
    room_for_light = 4
    full = Layout("full", FULL, WHEELS.places(Speed=((722, 131), "speed"), PowerCounter=((631, 275), "large"), Clock=((1108, 522), "clock"), Outside=((1224, 464), "tiny"), TireCounter=((1310, 464), "tiny"), Battery=((222, 370), "large"), Odometer=((176, 528), "drum"),
                                              TripCounter=((1262, 522), "small"), RangeCounter=((1420, 522), "small"), SpeedLimit=((970, 138), "limit")),
                  row_of_lamps(330, 920, 70, 36)[0], 15, {"left": (444, 140), "right": (1156, 140)}, 29, (924, 92, 92, 92),
                  (640, 506, 80, 44), ((739, 189), 100), (456, 528), warnings=row_of_lamps(330, 920, 70, 36)[1])
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((211, 107), "panel_speed"), PowerCounter=((134, 210), "large"), Outside=((494, 416), "large"), Battery=((68, 416), "large"), TripCounter=((88, 514), "small"), RangeCounter=((488, 514), "small"), SpeedLimit=((434, 118), "panel_limit")),
                   row_of_lamps(40, 310, 45, 30)[0], 13, {"left": (62, 118), "right": (514, 118)}, 24, (390, 74, 88, 88), (184, 494, 52, 38), ((242, 161), 100), (288, 564), warnings=row_of_lamps(40, 310, 45, 30)[1])

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return SHADE + light("weak", 2.4)

    def field(self, name, radius):
        """Half the size of a lamp: they are wide fields, as in the cars of that time."""
        return (radius, radius) if name in ("left", "right") else ((radius * 28 / 15, radius) if radius == self.full.lamp_radius else (18, radius))

    def size_of_lamp(self, name, radius):
        return tuple(2 * (math.ceil(half) + self.room_for_light) for half in self.field(name, radius))

    def forged(self, theme, layout):
        glass, shines = GLASSES[layout.name], theme["shines"]
        s = Forge(layout.size, self.light(theme), KINDS, glows=.22 if shines else 0, exposure=.95)
        s.board(HOOD, "noise(q*.6)*.5+cloud(q*.04)*1.2")
        x, y, w, h, corner = glass.lip
        s.code += [f"h=U(h,vec2(ext({glass.outline(12)},p.z,0.,15.,8.)*.7,{s.of(LIP)}.));", f"h=U(h,vec2(ext(box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2:.1f},{h / 2:.1f}),{corner:.1f}),p.z,0.,15.,6.)*.7,{s.of(LIP)}.));",
                   f"h.x=max(h.x,-ext({glass.outline(0)},p.z,2.,90.,2.)*.7);", f"h=U(h,vec2(ext({glass.outline(1)},p.z,-4.,4.,.5)*.7,{s.of(BOARD)}.));"]
        wide = layout.size[0]
        s.box(wide * .0125, glass.ledge, wide * .975, 5, 0, 12, LIP, 2, 2)
        if "Odometer" in layout.counters:
            left, top, width, height = layout.counters["Odometer"][1]
            s.slot((left - 2, top - 1, width + 4, height + 2), LIP, 2, 7, 3, SLOT, 4)
        return s

    def background(self, theme, layout):
        """The dark cells and the writing lie flat behind the glass."""
        glass, ink, (width, height) = GLASSES[layout.name], theme["ink"], layout.size
        step = 29 if layout is self.full else 24
        drawn = f'<clipPath id="board"><path d="{glass.grid}"/></clipPath><g clip-path="url(#board)">' + path("".join(f"M{x} 0V{height}" for x in range(20, width, step)) + "".join(f"M0 {y}H{width}" for y in range(82, height, step)), stroke=ink, stroke_width=1, fill="none", opacity=".20") + "</g>"
        x, y, w, h = glass.speed
        drawn += rect(x, y, w, h, fill=BLACK, stroke=ink, stroke_width=SPEED_BOX_LINE) + "".join(rect(*box, fill="none", stroke=ink, stroke_width=2) for box in glass.boxes)
        drawn += path("".join(f"M{first} {at}H{last}" for first, last, at in glass.lines), stroke=ink, stroke_width=2)
        drawn += "".join(moved(self.gap_mark(glass, theme["dark_use"]), (glass.gap[0] + at * glass.gap[2], glass.gap[1])) for at in range(7))
        drawn += self.graph(theme, layout) + "".join(self.scale(theme, name, scale) for name, scale in glass.scales.items())
        drawn += "".join(moved(self.door_sign(name, layout, theme["mark"]), layout.doors) for name in DOOR_SIGNS)
        drawn += "".join(word(text, at, size, theme["main"] if text == "km/h" else ink) for text, at, size in glass.words) + "".join(icon(name, at, 29 if layout is self.full else 26, ink, 3.4) for name, at in glass.signs.items())
        return super().background(theme, layout) + drawn

    def step(self, layout, number, colour):
        """One column of the graph: square cells, and a wedge up to the curve."""
        graph = GLASSES[layout.name].graph
        wide, square = (graph.right - graph.left) / STEPS, 11.4 if layout is self.full else 10
        left, right = graph.left + number * wide + 1.2, graph.left + (number + 1) * wide - 1.2
        ends = [graph.curve(at / STEPS) + 9 for at in (number, number + 1)]
        squares = int((graph.foot - max(ends)) / square)
        foot = graph.foot - squares * square
        return "".join(rect(left, graph.foot - (at + 1) * square + 1.6, right - left, square - 1.6, fill=colour) for at in range(squares)) + path(f"M{left:.1f} {foot:.1f}V{ends[0]:.1f}L{right:.1f} {ends[1]:.1f}V{foot:.1f}Z", fill=colour)

    def graph(self, theme, layout):
        """What lies below zero shines all the time, so that the graph never looks half empty. Above zero the steps light up, and while the car charges they light up over the green."""
        glass, ink = GLASSES[layout.name], theme["ink"]
        graph, foot = glass.graph, glass.graph.foot + 14
        top = "L".join(f"{x:.1f} {y:.1f}" for x, y in graph.edge())
        left, right = graph.left - 8, graph.right + 8
        drawn = path(f"M{left} {foot}V{graph.curve(0):.1f}L{top}L{right} {graph.curve(1):.1f}V{foot}Z", fill=BLACK, stroke=ink, stroke_width=2.4)
        drawn += shining(path(f"M{left} {graph.curve(0):.1f}L{top}L{right} {graph.curve(1):.1f}", fill="none", stroke=theme["red"], stroke_width=4))
        drawn += shining("".join(self.step(layout, number, theme["main"]) for number in range(STEPS_BELOW))) + "".join(self.step(layout, number, theme["dark_use"]) for number in range(STEPS_BELOW, STEPS))
        size = 20 if layout is self.full else 16
        for share, place in ((0, -80), (1 / 6, -40), (1 / 3, 0), (1 / 2, 20), (2 / 3, 40), (5 / 6, 60), (1, 80)):
            drawn += word(kilowatts_at(place), (graph.at(share), foot + size * .8), size, theme["red"] if share == 1 else ink)
        x, y, w, h = glass.number
        return drawn + rect(x, y, w, h, fill=BLACK)

    def scale(self, theme, name, scale):
        (x, y, w, h), main = scale.whole(), theme["main"]
        drawn = rect(x - 8, y - 10, w + 62, h + 20, fill=BLACK)
        if name.endswith("Bar"):
            drawn += "".join(scale.cell(number, theme["dark"]) for number in range(scale.count))
        bracket = shining(path(f"M{x + w + 12} {y}h-7V{scale.foot}h7", fill="none", stroke=main, stroke_width=1.6))
        size = 17 if h > 100 else 15
        return drawn + bracket + "".join(word(text, (x + w + 16, scale.foot - h * share + (size * .4 if share == 1 else -size * .4 if not share else 0)), size, main, "start") for share, text in scale.marks)

    def gap_mark(self, glass, colour):
        half = glass.gap[3] / 2
        return rect(-half, -half, 2 * half, 2 * half, fill=colour)

    def door_sign(self, name, layout, colour):
        across, down, size = self.door_grid(layout)
        return type_(DOOR_SIGNS[name], door_places(across, down)[name], size, colour, 700, 96)

    def open_door(self, name, layout, colour):
        """The whole field shines, as those of the lamps do."""
        (across, down, size), (wide, high) = self.door_grid(layout), ((42, 27) if layout is self.full else (50, 24))
        x, y = door_places(across, down)[name]
        return shining(rect(x - wide / 2, y - high / 2, wide, high, fill=colour, rx=1.5)) + type_(DOOR_SIGNS[name], (x, y), size, "#ffffff", 700, 96)

    def door_grid(self, layout):
        return (46, 29, 24) if layout is self.full else (54, 26, 22)

    def lamp(self, name, radius, theme, on):
        if name in ("left", "right"):
            return shining(arrow(name, radius, fill=theme["main"])) if on else arrow(name, radius, fill="none", stroke=theme["ink"], stroke_width=2.4)
        wide, high = self.field(name, radius)
        pane = lambda colour: rect(-wide, -high, 2 * wide, 2 * high, fill=colour, rx=1.5)
        frame = rect(-wide - 2, -high - 2, 2 * wide + 4, 2 * high + 4, fill="#0c0c0d", rx=2.5)
        return frame + (shining(pane(LAMP_COLOURS[name])) if on else pane(theme["field"])) + icon(name, (0, 0), radius * 2.1, "#1a0502" if on else theme["mark"], 3.8)

    def gear(self, letter, width, height, theme, chosen):
        sign = lambda colour: type_(letter, (0, 1), height * .78, colour, 600, 118)
        return shining(rect(-width / 2 + 1, -height / 2 + 1, width - 2, height - 2, fill=theme["main"], rx=1)) + sign("#04150c") if chosen else sign(theme["mark"])

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width * .4375, fill=BLACK, stroke=theme["red"], stroke_width=width * .07)
        return shining(ring) if known else f'<g opacity=".3">{ring}</g>'

    speed_ink = "main"

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return type_(sign, (0, 1), height * .73, "#141414" if face == "tenth" else theme["ink"], 600, 100)
        return digit(sign, height * DIGIT, theme[face or "main"], theme["ghost"])

    def wheel(self, width, height, theme, face):
        """The mileage stands on drums, and the last one is white."""
        return drums(width, height, self.wheels.sizes["drum"][1], "#1d1f20" if face == "drum" else theme["ink"]) if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["main"])

    def bars(self, layout, theme):
        glass, found = GLASSES[layout.name], {}
        graph = glass.graph
        places, drawn = [], {}
        for number in range(STEPS):
            left, right = math.floor(graph.at(number / STEPS)) - ROOM, math.ceil(graph.at((number + 1) / STEPS)) + ROOM
            top = math.floor(min(graph.curve(at / STEPS) for at in (number, number + 1))) + 9 - ROOM
            places.append(((left, top, right - left, graph.foot + ROOM - top), f"PowerStep{number}"))
            drawn[f"PowerStep{number}"] = shining(moved(self.step(layout, number, theme["use"]), (-left, -top)))
        found["PowerStep"] = Bars(places, drawn)
        battery, outside = glass.scales["BatteryBar"], glass.scales["TemperatureBar"]
        cells = lambda scale, name, colour, count, before=0: Bars([None] * before + [(scale.box(number), name) for number in range(count)], {name: shining(rect(ROOM, ROOM + 1, scale.width, scale.high() - 2.4, fill=theme[colour]))})
        colder = 4  # Bars of five degrees below the coldest of this scale.
        return found | {"BatteryBar": cells(battery, "BatteryBar", "main", battery.count), "LowBatteryBar": cells(battery, "LowBatteryBar", "red", 3),
                        "TemperatureBar": cells(outside, "TemperatureBar", "main", outside.count, colder), "FrostBar": cells(outside, "FrostBar", "ice", 5, colder)}

    def columns(self, layout, theme):
        """Two scales whose light slides, behind lines that make cells of it."""
        found = {}
        for name, scale in GLASSES[layout.name].scales.items():
            if name.endswith("Column"):
                x, y, w, h = scale.whole()
                lines = "".join(rect(0, at * scale.high() - 1, w, 2, fill=BLACK, opacity=.8) for at in range(scale.count + 1))
                found[name] = Column((x, y, w, h), 2 * h, rect(0, 0, w, h, fill=theme["dark"]) + rect(0, h, w, h, fill=theme["main"]), lines)
        return found

    def scene_for(self, layout, theme):
        glass = GLASSES[layout.name]
        first, y, step, size = glass.gap
        middle = layout.window[0][0]
        marks = [shining(moved(self.gap_mark(glass, theme["use"]), (first + at * step - middle, 0))) for at in range(7)]
        doors = {name: self.open_door(name, layout, theme["red"]) for name in DOOR_SIGNS}
        across, down = (76, 32) if layout is self.full else (84, 28)
        return Scene(self.shapes(theme), "", "", doors, marks, area=(-3.5 * step, -size, 7 * step, 2 * size), doors_area=(-across, -down, 2 * across, 2 * down))

    def tile(self, theme):
        speed = "".join(moved(digit(sign, 85, theme["main"], theme["ghost"]), (660 + 62 * at, 131)) for at, sign in enumerate("088"))
        lit = shining("".join(self.step(self.full, number, theme["use"]) for number in range(STEPS_BELOW, 34)))
        return f'<svg width="106" height="60" viewBox="460 64 712 404">{self.background(theme, self.full)}{lit}{speed}</svg>'

    front, quiet, mark, behind_chosen, sidebar_board = "#35e07c", "#b9c4bf", "#ff9426", "#35e07c1a", BOARD

    def finish_sidebar(self, board, width, height):
        board.print(path("".join(f"M{x} 0V{height}" for x in range(20, width, 29)) + "".join(f"M0 {y}H{width}" for y in range(24, height, 29)), stroke=THEMES["Day"]["ink"], stroke_width=1, fill="none", opacity=".20"))


if __name__ == "__main__":
    Digital().main(*sys.argv[1:])
