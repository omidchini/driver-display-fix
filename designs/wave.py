"""Builds the wave look, after the liquid crystal dashboard of a sports car of 1984, into build/wave/ui: a green band climbs with the speed, and a hill of light shows the power, green up to zero and orange behind its top."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BOTH_SIDES, DOORS, MOST_SPEED, POWERS, LitBench
from drawing import light, path, placed, rect, shining
from drawn_look import Bars, Layout
from forge import brighter, kind
from number_drums import drum_behind, turned_away
from rays import STUDIO
from round_window import Scene
from segments import DIGIT, digit, dots
from too_fast import LIMIT_LINES

WHEELS = Wheels("wave", {"speed": (70, 109), "panel_speed": (41, 65), "power": (58, 92), "panel_power": (34, 54), "value": (27, 43), "small": (24, 38), "panel_value": (25, 40), "limit": (24, 38), "panel_limit": (18, 29), "drum": (18, 30)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}, "TripCounter": {at: "tenth" if at == 4 else "drum" for at in range(5)}},
                {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .40)}, fades=True, turning=("Odometer", "TripCounter"))
THEMES = {
    "Day": dict(green="#3fc062", orange="#ff9a2c", red="#ff4038", ink="#e6b893", faint="#b58e70", digit="#ffa352", line="#2b7f82", unlit="#122018", quiet="#756253", lamp_off="#525c58", window="#3a423f",
                sign_paper="#141c19", sign_ink="#ffa352", drum="#17181a", drum_ink="#e6e9e6", drum_tenth="#17181a", paper="#0a0b0b", sky=(.30, .22, .25), paper_glows=0, shines=False),
    "Night": dict(green="#62c04a", orange="#e8862a", red="#ec3a31", ink="#e9b04c", faint="#a87f38", digit="#ffa53a", line="#1c5f62", unlit="#0d1812", quiet="#5e4d40", lamp_off="#39413e", window="#080a0a",
                  sign_paper="#0c100e", sign_ink="#ffa53a", drum="#131416", drum_ink="#cfd4d2", drum_tenth="#131416", paper="#0a0b0b", sky=(.05, .03, .12), paper_glows=0, shines=True),
}
STEPS, HILL_CELLS, CHARGING, CELLS, RED_FROM = 48, 64, 16, 15, .875
ROOM = 5  # Around what shines, for its light.


@dataclass
class Band:
    """The speed: where the middle of the band stands at its foot, how far it leans over up to its top, its foot, how high one step is, and half its width below and above. It is cut off level, so its scale is even."""
    left: int
    leans: int
    foot: int
    step: int
    narrow: float
    broad: float
    size: int

    def at(self, share):
        """The left edge, the right edge and the height. It starts upright and bends over like the side of an ellipse."""
        bent = lambda part: 1 - math.sqrt(1 - (.95 * part) ** 2)
        middle, half = self.left + self.leans * bent(share) / bent(1), self.narrow + self.broad * share
        return middle - half, middle + half, self.foot - STEPS * self.step * share

    def piece(self, number, colour):
        """Two lines of light make a step."""
        found = ""
        for half in (0, 1):
            (left, right, low), (left_above, right_above, high) = (self.at((number + part) / STEPS) for part in (half / 2, (half + 1) / 2))
            found += path(f"M{left:.1f} {low - .8:.1f}H{right:.1f}L{right_above:.1f} {high + .5:.1f}H{left_above:.1f}Z", fill=colour)
        return found

    def box(self, first, last, room=ROOM):
        ends = [self.at(at / STEPS) for at in range(first, last + 1)]
        left, top = math.floor(min(end[0] for end in ends)) - room, self.foot - last * self.step - room
        return left, top, math.ceil(max(end[1] for end in ends)) + room - left, (last - first) * self.step + 2 * room


def along(points, share):
    """A smooth way through points that lie equally far apart."""
    last = len(points) - 1
    first = min(int(max(0, share) * last), last - 1)
    t, (a, b, c, d) = share * last - first, (points[max(0, min(last, first + step))] for step in (-1, 0, 1, 2))
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


@dataclass
class Hill:
    """The power: the left edge, how wide one of its upright lines is, the heights the middle of the hill runs through, half its thickness, the size of its numbers, and how far below it the thin line lies."""
    left: int
    cell: float
    heights: list
    half: int
    size: int
    below: int

    def at(self, share):
        return self.left + HILL_CELLS * self.cell * share

    def edge(self, share):
        """The upper and the lower edge: the hill is equally thick at every slope."""
        near, far = max(0, share - .05), min(1, share + .05)
        slope = (along(self.heights, far) - along(self.heights, near)) / (self.at(far) - self.at(near))
        half, middle = self.half * math.hypot(1, slope), along(self.heights, share)
        return middle - half, middle + half

    def lines(self, first, last, colour):
        found = ""
        for cell in range(first, last):
            (top, foot), (next_top, next_foot) = self.edge(cell / HILL_CELLS), self.edge((cell + 1) / HILL_CELLS)
            left, right = self.at(cell / HILL_CELLS) + .8, self.at((cell + 1) / HILL_CELLS) - .6
            found += path(f"M{left:.1f} {top:.1f}L{right:.1f} {next_top:.1f}V{next_foot:.1f}L{left:.1f} {foot:.1f}Z", fill=colour)
        return found

    def cells_of(self, step):
        """The way to zero has wider steps, because the car charges with less than it can use."""
        half = HILL_CELLS // 2
        return (2 * step, 2 * step + 2) if step < CHARGING else (half + step - CHARGING, half + step - CHARGING + 1)

    def box(self, first, last):
        edges = [self.edge(at / HILL_CELLS) for at in range(first, last + 1)]
        left, top = math.floor(self.at(first / HILL_CELLS)) - ROOM, math.floor(min(edge[0] for edge in edges)) - ROOM
        return left, top, math.ceil(self.at(last / HILL_CELLS)) + ROOM - left, math.ceil(max(edge[1] for edge in edges)) + ROOM - top


@dataclass
class Dash:
    """What one form has: the windows as (left, top, width, height, corner), those with fine rays in them, the band and the hill, the thin frames, the cells of the battery,
    half the size of a lamp's window, and the words as (text, at, size, anchor)."""
    windows: list
    rays: list
    band: Band
    hill: Hill
    frames: list
    battery: tuple
    lamp: int
    words: list


TILES = ("low", "side", "snow", "battery", "belt", "brake", "high", "fog", "tire", "cup", "hold", "wheel")
WARNINGS = "snow", "battery", "tire", "cup"


def tiles(middle, first, step, in_a_row):
    """The lamps in rows, with the warnings in their middle, as (lamps, warnings)."""
    found = {name: (round(middle + (at % in_a_row - (in_a_row - 1) / 2) * step), first + at // in_a_row * step) for at, name in enumerate(TILES)}
    return {name: at for name, at in found.items() if name not in WARNINGS}, {name: found[name] for name in WARNINGS}


DASHES = {
    "full": Dash([(30, 84, 510, 486, 22), (1060, 84, 510, 486, 22), (592, 30, 416, 250, 12), (656, 304, 288, 60, 9), (590, 304, 60, 60, 9), (950, 304, 60, 60, 9), (592, 536, 200, 46, 8), (808, 536, 200, 46, 8)], [(0, 1), (1, .62)],
                 Band(142, 322, 544, 9, 37, 13, 21), Hill(1124, 6, [520, 482, 404, 294, 200, 186, 236, 308, 368], 27, 20, 62),
                 [(604, 40, 140, 110), (604, 158, 140, 110), (752, 40, 96, 228), (856, 40, 140, 110), (856, 158, 140, 110)], (760, 47, 58, 9), 28,
                 [("KM/H", (452, 374), 20), ("LIMIT", (364, 531), 17), ("KW", (1424, 540), 18), ("OUTSIDE", (674, 110), 14.5), ("\u00b0C", (674, 131), 12), ("RANGE", (674, 228), 14.5), ("KM", (674, 249), 12), ("TIRES", (926, 110), 14.5), ("BAR", (926, 131), 12),
                  ("TIME", (926, 234), 14.5), ("BATTERY", (800, 252), 12.5), ("KM", (262, 42), 13), ("TRIP", (1342, 42), 13)]),
    "panel": Dash([(8, 8, 277, 322, 16), (291, 8, 277, 322, 16), (68, 338, 440, 48, 8), (8, 338, 54, 48, 8), (514, 338, 54, 48, 8), (8, 440, 560, 92, 9), (8, 540, 186, 50, 8), (382, 540, 186, 50, 8)], [(0, 1), (1, .62)],
                  Band(64, 170, 310, 6, 19, 7, 13), Hill(324, 3.5, [300, 272, 216, 142, 86, 76, 106, 152, 190], 16, 13, 37),
                  [(16, 447, 124, 78), (148, 447, 124, 78), (280, 447, 148, 78), (436, 447, 124, 78)], (290, 454, 34, 4), 20,
                  [("KM/H", (246, 188), 12), ("LIMIT", (158, 295), 11), ("KW", (512, 311), 12), ("OUTSIDE \u00b0C", (78, 510), 12), ("RANGE KM", (210, 510), 12), ("BATTERY", (378, 510), 12), ("TIRES BAR", (498, 510), 12), ("TRIP KM", (288, 582), 12)]),
}


class Wave(LitBench):
    name, title, fonts, themes, wheels = "wave", "GREEN WAVE", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials, lamps_reach, limit_to_the_speed = "", 1.25, True
    front, quiet, mark, behind_chosen, sidebar_board = "#e6b893", "#a98e79", "#3fc062", "#3fc06222", "hide"
    sidebar_trim, tile_view = "frame", (30, 84, 860)
    full = Layout("full", FULL, WHEELS.places(Speed=((408, 448), "speed"), SpeedLimit=((454, 531), "limit"), PowerCounter=((1424, 474), "power"), Outside=((674, 72), "value"), RangeCounter=((674, 190), "value"), TireCounter=((926, 72), "value"), Clock=((926, 196), "value"),
                                              Battery=((800, 214), "small"), Odometer=((170, 41), "drum"), TripCounter=((1430, 41), "drum")),
                  tiles(800, 418, 72, 6)[0], 22, {"left": (620, 334), "right": (980, 334)}, 23, (410, 508, 88, 46), (668, 304, 66, 60), ((908, 559), 100), (692, 559), warnings=tiles(800, 418, 72, 6)[1])
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((214, 232), "panel_speed"), SpeedLimit=((220, 295), "panel_limit"), PowerCounter=((505, 272), "panel_power"), Outside=((78, 476), "panel_value"), RangeCounter=((210, 476), "panel_value"), Battery=((378, 476), "panel_value"),
                                                 TireCounter=((498, 476), "panel_value"), TripCounter=((288, 556), "drum")),
                   tiles(288, 413, 47, 12)[0], 18, {"left": (35, 362), "right": (541, 362)}, 18, (187, 276, 66, 38), (88, 342, 100, 40), ((475, 565), 92), (101, 565), warnings=tiles(288, 413, 47, 12)[1])

    def light(self, theme):
        return brighter(STUDIO | BOTH_SIDES | dict(eye="900."), .55) if not theme["shines"] else super().light(theme)

    def materials(self, theme):
        return {"hide": kind("#1c1d1f", 0, .58, .12), "frame": kind("#101113", 0, .36, .35), "smoke": kind(theme["window"], 0, .22, .7, painted=True), "collar": kind("#55595c", 1, .34)}

    def pane(self, s, x, y, w, h, corner):
        """Dark glass behind a hole in the hood, with a soft edge that leads down to it."""
        shape = f"box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2:.1f},{h / 2:.1f}),{corner:.1f})"
        s.code += [f"h=U(h,vec2(ext({shape}-7.,p.z,-10.,12.,7.)*.7,{s.of('frame')}.));", f"h.x=max(h.x,-ext({shape},p.z,-3.,90.,2.));", f"h=U(h,vec2(ext({shape}-1.,p.z,-9.,-4.,.5)*.7,{s.of('smoke')}.));"]

    def forged(self, theme, layout):
        dash = DASHES[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.2))
        s.board("hide", "noise(q*.7)*.35+cloud(q*.03)*1.2")
        for window in dash.windows:
            self.pane(s, *window)
        rows = set()
        for places in (layout.lamps, layout.warnings):
            rows |= {y for _, y in places.values()}
        # The lamps lie behind long narrow windows, a row in each.
        for y in sorted(rows):
            across = [x for places in (layout.lamps, layout.warnings) for x, row in places.values() if row == y]
            self.pane(s, min(across) - dash.lamp, y - dash.lamp, max(across) - min(across) + 2 * dash.lamp, 2 * dash.lamp, 8)
        for name in {"Odometer", "TripCounter"} & layout.counters.keys():
            s.drum_window(layout.counters[name][1], "collar", 3)
        s.over += self.behind_the_glass(theme, layout, dash)
        return s

    def words(self, text, at, size, colour, **more):
        return self.write(text, at, size, colour, 500, 125, **more)

    def behind_the_glass(self, theme, layout, dash):
        first, second, edge = theme["sky"]
        found = f'<defs><linearGradient id="sky" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#93a49d" stop-opacity="{first}"/><stop offset=".55" stop-color="#55645c" stop-opacity="{second}"/><stop offset="1" stop-color="#0d1412" stop-opacity="{edge}"/></linearGradient></defs>'
        found += "".join(rect(x, y, w, h, fill="url(#sky)", rx=corner) for x, y, w, h, corner in dash.windows[:3 if layout.name == "full" else 2])
        for number, share in dash.rays:
            x, y, w, h, corner = dash.windows[number]
            middle, foot, far = x + w * share, y + h + 30, 2 * h
            ends = (point_at(middle, foot, far, turn) for turn in range(-88, 89, 4))
            found += f'<clipPath id="pane{number}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{corner}"/></clipPath><g clip-path="url(#pane{number})">' + path("".join(f"M{middle:.1f} {foot}L{a:.1f} {b:.1f}" for a, b in ends), stroke=theme["line"], stroke_width=1.1, opacity=".42") + "</g>"
        found += self.scale_of_the_band(theme, dash.band) + self.scale_of_the_hill(theme, dash.hill)
        found += "".join(rect(*frame, fill="none", stroke=theme["line"], stroke_width=1.6) for frame in dash.frames)
        x, y, w, high = dash.battery
        found += "".join(self.cell(x, y, w, high, at, theme["unlit"]) for at in range(CELLS))
        whole = CELLS * high
        for share, sign in ((0, "E"), (.25, ""), (.5, "\u00bd"), (.75, ""), (1, "F")):
            at = y + whole * (1 - share)
            found += rect(x + w + 4, at - 1.5, 6, 3, fill=theme["ink"]) + (self.words(sign, (x + w + 20, at + (4.5 if share == 1 else -4.5 if not share else 0)), 13, theme["ink"]) if layout.name == "full" else "")
        return found + "".join(self.words(text, at, size, theme["ink"] if size > 12.2 or layout.name == "panel" else theme["faint"]) for text, at, size in dash.words)

    def cell(self, x, y, w, high, number, colour):
        return rect(x, y + (CELLS - 1 - number) * high + .7, w, high - 1.4, fill=colour)

    def scale_of_the_band(self, theme, band):
        drawn = "".join(band.piece(number, theme["unlit"]) for number in range(STEPS))
        for speed in range(0, MOST_SPEED + 1, 20):
            left, _, y = band.at(speed / MOST_SPEED)
            shift = {0: -.30, MOST_SPEED: .30}.get(speed, 0) * band.size
            drawn += rect(left - band.size * .85, y + shift - band.size * .16, band.size * .55, band.size * .32, fill=theme["green"]) + self.words(speed, (left - band.size * 1.1, y + shift), band.size, theme["ink"], anchor="end")
        return drawn

    def scale_of_the_hill(self, theme, hill):
        """The way up to zero shines all the time, so the hill never looks half empty."""
        zero, red = HILL_CELLS // 2, round(HILL_CELLS * RED_FROM)
        drawn = shining(hill.lines(0, zero, theme["green"])) + hill.lines(zero, red, "#2c1c0b") + hill.lines(red, HILL_CELLS, "#331411")
        for first, last, colour in ((.60, RED_FROM, theme["orange"]), (RED_FROM + .01, .97, theme["red"])):
            spots = [first + (last - first) * at / 20 for at in range(21)]
            drawn += shining(path("M" + "L".join(f"{hill.at(share):.1f} {along(hill.heights, share) + hill.below:.1f}" for share in spots), fill="none", stroke=colour, stroke_width=hill.size * .17))
        for share, text in POWERS:
            (top, _), x = hill.edge(share), hill.at(share)
            rises, falls = share < .45, share > .7
            drawn += rect(x - hill.size * .065 - (hill.size * .5 if rises else 0), top - hill.size * .75, hill.size * .13, hill.size * .4, fill=theme["ink"])
            drawn += self.words(text, (x + hill.size * (-1.1 if rises else .7 if falls else 0), top - hill.size * 1.4), hill.size, theme["ink"])
        return drawn

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return self.write(sign, (0, height * .03), height * .84, theme["drum_ink"], 500, 100)
        return digit(sign, height * DIGIT, theme["digit"], .06, slant=0)

    def wheel(self, width, height, theme, face):
        return drum_behind(width, height, theme["drum"]) if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return self.write(sign, (0, height * .03), height * .84, theme["drum_ink"], 500, 100) if height == WHEELS.sizes["drum"][1] else dots(sign, height * DIGIT, theme["digit"], slant=0)

    def roundness(self, width, height):
        return turned_away(width, height)

    def limit(self, width, height, theme, known):
        frame = rect(2 - width / 2, 2 - height / 2, width - 4, height - 4, fill=theme["sign_paper"], stroke=theme["red"] if known else theme["quiet"], stroke_width=round(height * .07, 1), rx=5)
        return shining(frame) if known and theme["shines"] else frame

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.words(letter, (0, 2), height * .66, theme["digit"] if chosen else theme["quiet"])
        return shining(drawn) if chosen else drawn

    def bars(self, layout, theme):
        """At the limit, the band has a red mark, which grows with the speed."""
        dash, found = DASHES[layout.name], {}
        band, hill = dash.band, dash.hill
        slices = [(band.box(number, number + 1), f"speed_{number}") for number in range(STEPS)]
        speeds = {name: shining(placed(band.piece(number, theme["green"]), -box[0], -box[1])) for number, (box, name) in enumerate(slices)}
        limits, over = [], {}
        for value in LIMIT_LINES:
            first = value // 5
            last = STEPS if value == max(LIMIT_LINES) else first + 1
            box, name = band.box(first, last), f"limit_{value}"
            limits.append((box, name))
            over[name] = shining(placed("".join(band.piece(number, theme["red"]) for number in range(first, last)), -box[0], -box[1]))
        powers, lit = [], {}
        for step in range(STEPS):
            cells = hill.cells_of(step)
            box, name = hill.box(*cells), f"power_{step}"
            powers.append((box, name))
            lit[name] = shining(placed(hill.lines(*cells, theme["red" if cells[0] >= HILL_CELLS * RED_FROM else "orange"]), -box[0], -box[1]))
        x, y, w, high = dash.battery
        cells = lambda name, colour, count: Bars([((x - ROOM, y + (CELLS - 1 - at) * high - ROOM, w + 2 * ROOM, high + 2 * ROOM), name) for at in range(count)], {name: shining(rect(ROOM, ROOM + .7, w, high - 1.4, fill=theme[colour]))})
        return {"LimitLine": Bars(limits, over), "SpeedBar": Bars(slices, speeds), "PowerStep": Bars(powers, lit), "BatteryBar": cells("cell", "green", CELLS), "LowBatteryBar": cells("low_cell", "red", 3)}

    def scene_for(self, layout, theme):
        full, k = layout.name == "full", layout.window[1] / 100
        step = 33 if full else 30
        places = {name: ((at - 2.5) * step, 0) for at, name in enumerate(DOORS)}
        sign = lambda name, colour: self.write(DOORS[name], places[name], 19, colour, 700, 100)
        square = lambda at, colour: rect(round((at - 3) * 25 - 9, 1), -9, 18, 18, fill=colour, rx=1)
        return Scene(self.shapes(theme), "".join(square(at, "#33261b") for at in range(7)), "".join(sign(name, theme["quiet"]) for name in places), {name: self.alarm(DOORS[name], places[name], (step - 3, 34), theme["red"]) for name in places}, [shining(square(at, theme["digit"])) for at in range(7)],
                     area=(-100, -21, 200, 42), doors_area=(-100, -21, 200, 42))


def point_at(x, y, far, turn):
    return x + far * math.sin(math.radians(turn)), y - far * math.cos(math.radians(turn))


if __name__ == "__main__":
    Wave().main(*sys.argv[1:])
