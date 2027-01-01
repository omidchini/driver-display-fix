"""Builds the jet look, after a sports car of 1990 whose dashboard came from a fighter jet, into build/jet/ui: one screen of amber light with fine lines among rows of square keys, and a car whose doors open."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, MOST_SPEED, POWERS, LitBench
from drawing import circle, light, path, rect, shining
from drawn_look import Bars, Column, Layout
from forge import kind
from jet_car import TurnedCamera, drawn, opened
from number_drums import drum_behind, turned_away
from round_window import Scene
from too_fast import LIMIT_LINES

WHEELS = Wheels("jet", {"speed": (74, 112), "panel_speed": (50, 76), "power": (26, 44), "panel_power": (20, 34), "value": (17, 30), "panel_value": (15, 26), "window": (25, 42), "limit": (16, 30), "panel_limit": (13, 24), "drum": (23, 37), "panel_drum": (18, 29)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}, "TripCounter": {at: "tenth" if at == 4 else "drum" for at in range(5)}},
                {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True, turning=("Odometer", "TripCounter"))
RED, GREEN, STEPS, CELLS = "#ff3d22", "#35d067", 7, 15
THEMES = {
    "Day": dict(main="#ffa51f", screen="#2a1703", dim="#6b4210", label="#c9ccc6", quiet="#8a7a5c", lamp_off="#74664c", drum="#17181a", drum_ink="#efece2", tenth="#efece2", paper="#0a0705", sign_paper="#2a1703", sign_ink="#ffa51f", panel="#34373a", paper_glows=0, shines=False),
    "Night": dict(main="#f0922a", screen="#1f1002", dim="#563409", label="#b9b3a2", quiet="#75674e", lamp_off="#64583f", drum="#131416", drum_ink="#e2d8c0", tenth="#e2d8c0", paper="#0a0705", sign_paper="#1f1002", sign_ink="#f0922a", panel="#3a3e42", paper_glows=0, shines=True),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
CAMERAS = {"full": TurnedCamera(35, 30, 11, 58), "panel": TurnedCamera(35, 30, 11, 49)}


@dataclass
class Tape:
    """A column of light on the screen: its middle, top, foot and width, and the side its numbers stand on."""
    x: int
    top: int
    foot: int
    wide: int
    side: int

    def at(self, share):
        return self.foot - (self.foot - self.top) * share

    def box(self, lower=0, upper=1):
        return self.x - self.wide // 2, round(self.at(upper)), self.wide, round(self.at(lower)) - round(self.at(upper))


@dataclass
class Cockpit:
    """Everything of one form that is no part of its own: the screen and its tapes, the cells of the battery, the keys of the distance as their first middle, step, width and height, and the key of a lamp and of an indicator."""
    screen: tuple
    speed: Tape
    power: Tape
    cells: tuple
    gaps: tuple
    lamp: tuple
    turn: tuple
    writing: float


COCKPITS = {"full": Cockpit((478, 64, 644, 408), Tape(534, 112, 424, 26, 1), Tape(1066, 112, 424, 26, -1), (62, 252, 288, 116), (1268, 42, 30, 116), (62, 56), (82, 60), 17),
            "panel": Cockpit((28, 26, 520, 338), Tape(62, 64, 292, 22, 1), Tape(514, 64, 292, 22, -1), (26, 509, 184, 52), (378, 27, 18, 52), (54, 46), (76, 44), 14)}


class Jet(LitBench):
    name, title, fonts, themes, wheels = "jet", "AFTERBURNER", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, label_size, lamps_reach = "main", 14, 1.35
    front, quiet, mark, behind_chosen, sidebar_board = "#e4e6e0", "#a9aca6", "#ffa51f", "#ffa51f20", "panel"
    sidebar_trim, tile_view = "rim", (452, 30, 696)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 136), "speed"), SpeedLimit=((638, 136), "limit"), PowerCounter=((964, 126), "power"), Battery=((694, 446), "value"), RangeCounter=((918, 446), "value"), Odometer=((206, 172), "drum"), TripCounter=((1394, 172), "drum"), Clock=((120, 480), "window"), Outside=((1480, 480), "window")),
                  {name: (first + at * 85, 86) for first, names in ((78, LOW), (1267, HIGH)) for at, name in enumerate(names)}, 25, {"left": (304, 480), "right": (1296, 480)}, 24, (605, 103, 66, 66), (616, 508, 92, 54), ((1394, 310), 100), (800, 298))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 82), "panel_speed"), SpeedLimit=((174, 82), "panel_limit"), PowerCounter=((408, 76), "panel_power"), Battery=((106, 340), "panel_value"), RangeCounter=((280, 340), "panel_value"), Outside=((456, 340), "panel_value"), TripCounter=((288, 530), "panel_drum")),
                   {name: (57 + 66 * at, 468) for at, name in enumerate(LOW + HIGH)}, 20, {"left": (74, 411), "right": (502, 411)}, 19, (149, 57, 50, 50), (152, 389, 68, 44), ((459, 535), 60), (288, 211))

    def shapes(self, theme):
        return super().shapes(theme) + light("fine", 1.3)

    def materials(self, theme):
        return {"panel": kind(theme["panel"], 0, .55, .2, painted=True), "rim": kind("#1c1e20", 0, .42, .3), "key": kind("#101113", 0, .35, .4), "screen": kind(theme["screen"], 0, .30, .5, painted=True)}

    def forged(self, theme, layout):
        full, place = layout.name == "full", COCKPITS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.3))
        s.board("panel", "noise(q*.6)*.35")
        x, y, w, h = place.screen
        if full:
            for left, wide in ((20, 372), (408, 784), (1208, 372)):
                s.box(left, 18, wide, 564, -4, 10, "panel", 10, 3)
                for a in (left + 18, left + wide - 18):
                    for b in (36, 564):
                        s.screw(a, b, 8, 10, "steel", (a + b) % 180)
        rim, corner = (26, 18) if full else (14, 16)
        s.box(x - rim, y - rim * .85, w + 2 * rim, h + 1.7 * rim, 0, 26, "rim", corner, 8)
        s.box(x, y, w, h, 0, 16, "screen", 8, 1)
        s.code.append(f"h.x=max(h.x,-ext(box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2:.1f},{h / 2:.1f}),8.),p.z,12.,90.,1.));")
        self.keys(s, layout, place)
        for name in ("Odometer", "TripCounter"):
            if name in layout.counters:
                s.drum_window(layout.counters[name][1], "rim", 4, 8)
        for name in ("Clock", "Outside") if full else ():
            a, b, c, d = layout.counters[name][1]
            s.key(a + c / 2, b + d / 2, c + 26, d + 14, "rim", 20)
        s.over += self.on_the_screen(theme, layout, place, full) + self.beside_it(theme, layout, place, full)
        return s

    def keys(self, s, layout, place):
        for places, (wide, high) in ((layout.lamps, place.lamp), (layout.turns, place.turn)):
            for x, y in places.values():
                s.key(x, y, wide, high, "rim", 22, "key")
        left, top, wide, high = layout.gears
        for at in range(4):
            s.key(left + (at + .5) * wide, top + high / 2, wide - 12, high - 4, "rim", 22, "key")
        x, y, w, h = place.cells
        s.key(x + w / 2, y + h / 2, w, h, "rim", 20, "cell")
        for at in range(STEPS):
            x, y, w, h = self.gap_key(layout, place, at)
            s.key(x + w / 2, y + h / 2, w, h, "rim", 22, "key")

    def gap_key(self, layout, place, at):
        first, step, wide, high = place.gaps
        return first + at * step - wide / 2, layout.window[0][1] - high / 2, wide, high

    def gap_bar(self, layout, place, at, colour):
        """Drawn in the window of the distance, around its middle."""
        x, y, w, h = self.gap_key(layout, place, at)
        (u, v), k = layout.window[0], layout.window[1] / 100
        tall = h * (.26 + .10 * at)
        return rect((x + w * .22 - u) / k, (y + h * .92 - tall - v) / k, w * .56 / k, tall / k, fill=colour, rx=2)

    def cell(self, place, at):
        x, y, w, h = place.cells
        step = (w - 12) / CELLS
        return round(x + 6 + at * step) + 1, y + 8, round(x + 6 + (at + 1) * step) - round(x + 6 + at * step) - 3, h - 16

    def on_the_screen(self, theme, layout, place, full):
        amber, size = theme["main"], place.writing
        x, y, w, h = place.screen
        lit = rect(x, y, w, h, fill=theme["screen"], opacity=.86, rx=8) + "".join(rect(x, line, w, 1, fill="#000", opacity=".30") for line in range(y, y + h, 4))
        drawn = ""
        for tape, name, labels in ((place.speed, "KM/H", [(speed / MOST_SPEED, speed) for speed in range(0, MOST_SPEED + 1, 40)]), (place.power, "KW", POWERS)):
            left, top, wide, high = tape.box()
            edge, inner = tape.x + tape.side * (wide / 2 + 5), 12 if full else 9
            drawn += rect(left - 4, top - 4, wide + 8, high + 8, fill="none", stroke=amber, stroke_width=2)
            fine = [speed / MOST_SPEED for speed in range(0, MOST_SPEED + 1, 20)] if name == "KM/H" else [at / 16 for at in range(17)]
            drawn += "".join(rect(min(edge, edge + tape.side * inner * .55), tape.at(share) - .8, inner * .55, 1.6, fill=amber) for share in fine)
            drawn += "".join(rect(min(edge, edge + tape.side * inner), tape.at(share) - 1.2, inner, 2.4, fill=amber) + self.write(text, (edge + tape.side * (inner + 4), tape.at(share)), size, amber, anchor="start" if tape.side > 0 else "end") for share, text in labels)
            drawn += self.write(name, (tape.x, top - (20 if full else 16)), size - 2, amber)
        (a, b, c, d), (e, f, g, i) = (layout.counters[name][1] for name in ("Speed", "PowerCounter"))
        drawn += self.write("km/h", (a + c / 2, b + d + (10 if full else 5)), size + 1, amber) + self.write("kW", (e + g / 2, f + i + (8 if full else 5)), size, amber)
        names = {"Battery": ("BATTERY", "%"), "RangeCounter": ("RANGE", "km")} if full else {"Battery": ("BATTERY", "%"), "RangeCounter": ("RANGE", "km"), "Outside": ("OUTSIDE", "\u00b0C")}
        for name, (text, unit) in names.items():
            a, b, c, d = layout.counters[name][1]
            drawn += self.write(unit, (a + c + 4, b + d / 2 + 2), size, amber, anchor="start")
            drawn += self.write(text, (a - 8, b + d / 2 + 1), size - 1, amber, anchor="end") if full else self.write(text, (a + c / 2 + 6, b - 7), size - 2, amber)
        return lit + shining(drawn, "fine")

    def beside_it(self, theme, layout, place, full):
        label = lambda text, at: self.label(text, at, theme["label"], 14 if full else 12.5)
        x, y, w, h = place.cells
        (u, v), below = layout.window[0], 24 if full else 21
        found = label("BATTERY", (x + w / 2, y + h + below)) + label("GAP AHEAD", (u, v + place.gaps[3] / 2 + below))
        found += "".join(rect(a, b, c, d, fill=theme["dim"], opacity=.55) for a, b, c, d in (self.cell(place, at) for at in range(CELLS)))
        for name, text in {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "Clock": "TIME", "Outside": "OUTSIDE \u00b0C"}.items():
            if name in layout.counters and (full or name == "TripCounter"):
                a, b, c, d = layout.counters[name][1]
                found += label(text, (a + c / 2, b + d + (28 if name in ("Clock", "Outside") else 21)))
        return found

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return self.write(sign, (0, height * .03), height * .80, theme["drum_ink"], 600, 92)
        sign = "\u2212" if sign == "-" else sign
        return shining(self.write(sign, (0, height * .02), height * (1.14 if height > 60 else .98), theme["main"], 500 if height > 60 else 600, 92))

    def wheel(self, width, height, theme, face):
        return drum_behind(width, height, theme["drum"]) if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return self.write(sign, (0, height * .03), height * .80, theme["drum_ink"], 600, 92) if sign == "." else shining(self.write(sign, (0, -height * .03), height * .98, theme["main"], 600, 92))

    def roundness(self, width, height):
        return turned_away(width, height)

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width / 2 - 5, fill="none", stroke=RED, stroke_width=round(width * .085, 1), opacity=1 if known else .22)
        return shining(ring) if known else ring

    def lamp(self, name, radius, theme, on):
        return super().lamp(name, radius * (1.15 if name in ("left", "right") else 1), theme, on)

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 1), height * .68, theme["main"] if chosen else theme["quiet"], 700, 100)
        return shining(drawn) if chosen else drawn

    def columns(self, layout, theme):
        place, found = COCKPITS[layout.name], {}
        for name, tape, lower, upper in (("SpeedColumn", place.speed, 0, 1), ("UsingColumn", place.power, .5, 1)):
            left, top, wide, high = tape.box(lower, upper)
            found[name] = Column((left, top, wide, high), 2 * high, rect(0, high, wide, high, fill=theme["main"]))
        left, top, wide, high = place.power.box(0, .5)
        found["ChargingColumn"] = Column((left, top, wide, high), 2 * high, rect(0, 0, wide, high, fill=GREEN))
        return found

    def bars(self, layout, theme):
        """The battery fills its cells. A red arrow stands at the tape where the car is too fast, and four red corners close in on the numbers once it is."""
        place, tape = COCKPITS[layout.name], COCKPITS[layout.name].speed
        cells = [(self.cell(place, at), "low_cell" if at < 2 else "cell") for at in range(CELLS)]
        sizes = {name: box[2:] for box, name in cells}
        cells = [((*box[:2], *sizes[name]), name) for box, name in cells]
        drawn = {name: rect(0, 0, *sizes[name], fill=RED if name == "low_cell" else theme["main"]) for name in sizes}
        out, half = 22, tape.wide // 2
        marks = [((tape.x - half - out, round(tape.at(value / MOST_SPEED)) - 10, out + tape.wide + 4, 20), "limit_mark") for value in LIMIT_LINES]
        mark = path(f"M{out - 5} 10L5 2V18Z", fill=RED) + rect(out - 4, 8, tape.wide + 6, 4, fill=RED)
        x, y, w, h = layout.counters["Speed"][1]
        k = 1 if layout.name == "full" else .7
        room, arm, near = 6, 14 * k, 16 * k
        corners = "".join(path(f"M{a} {b + d * arm}V{b}H{a + c * arm}", fill="none", stroke=RED, stroke_width=5 * k) for a, c in ((room, 1), (w + 8, -1)) for b, d in ((room + near * .6, 1), (h + 8 - near * .9, -1)))
        return {"BatteryBar": Bars(cells, drawn), "LimitLine": Bars(marks, {"limit_mark": shining(mark)}), "TooFastSign": Bars([((x - 8, y - 8, w + 16, h + 16), "too_fast")], {"too_fast": shining(corners)})}

    def scene_for(self, layout, theme):
        place, camera, k = COCKPITS[layout.name], CAMERAS[layout.name], layout.window[1] / 100
        line = 1.9 if layout.name == "full" else 1.6
        scaled = lambda content: f'<g transform="scale({1 / k:.4f})">{content}</g>'
        doors = {name: scaled(leaf) for name, leaf in opened(camera, RED, line).items()}
        bar = lambda at, colour: self.gap_bar(layout, place, at, colour)
        wide, high = place.gaps[1] * STEPS, place.gaps[3]
        room = (-176, -92, 352, 196) if layout.name == "full" else (-150, -78, 300, 166)
        return Scene(self.shapes(theme), "".join(bar(at, theme["quiet"]) for at in range(STEPS)), scaled(drawn(camera, theme["main"], theme["screen"], line)), doors, [shining(bar(at, theme["main"])) for at in range(STEPS)],
                     area=(-wide / 2 / k, -high / 2 / k, wide / k, high / k), doors_area=tuple(size / k for size in room))


if __name__ == "__main__":
    Jet().main(*sys.argv[1:])
