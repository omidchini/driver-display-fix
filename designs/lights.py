"""Builds the wall of lights look, after show cars and the signs of sports grounds, into build/lights/ui: one band of coarse lamps in polished metal, whose numbers and bars all stand on the same grid. Nothing is written on the lamps: the scales are engraved into the metal around them."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import DOORS, LitBench, door_places
from drawing import SPEED_COLUMNS, circle, column_at, kilowatts_at, shining, speed_columns
from drawn_look import Bars, Layout
from forge import kind
from round_window import Scene
from too_fast import LIMIT_LINES

# A large number is made of blocks of four lamps, the others of single ones.
WIDE, HIGH, FULL_PITCH, PANEL_PITCH = 5, 7, 14, 12
block = lambda pitch: (12 * pitch, 14 * pitch)
single = lambda pitch: (6 * pitch, 7 * pitch)
WHEELS = Wheels("lights", {"speed": block(FULL_PITCH), "panel_speed": block(PANEL_PITCH), "value": single(FULL_PITCH), "panel_value": single(PANEL_PITCH), "small": (17, 28), "panel": (15, 25), "limit": (16, 30), "panel_limit": (12, 23)},
                {"Speed": dict.fromkeys(range(3), "block"), "PowerCounter": dict.fromkeys(range(3), "power"), "Battery": dict.fromkeys(range(3), "charge"), "SpeedLimit": dict.fromkeys(range(3), "sign")},
                {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True)
AMBER, RED, WHITE, ICE, STEPS = "#ff9a2e", "#ff3a1e", "#fff4e2", "#8fd3ff", 7
THEMES = {
    "Day": dict(digit=WHITE, digit_power=AMBER, digit_charge=ICE, label="#b3a597", engraved=("#17181a", "#fffdf8"), dark="#232227", sign_paper="#08080a", sign_ink="#ffffff", quiet="#857e76", lamp_off="#5f5a55", hide="#d6d2ca", strap="#b0461a", paper="#08080a", paper_glows=0, shines=False),
    "Night": dict(digit=WHITE, digit_power=AMBER, digit_charge=ICE, label="#93877b", engraved=("#e2d6c4", "#08080a"), dark="#17161a", sign_paper="#08080a", sign_ink="#ffffff", quiet="#6d6862", lamp_off="#514d49", hide="#8f8b84", strap="#7f3210", paper="#08080a", paper_glows=0, shines=True),
}
LETTERS = {"0": "01110 10001 10001 10001 10001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "01110 10001 00001 00110 00001 10001 01110", "4": "00010 00110 01010 10010 11111 00010 00010",
           "5": "11111 10000 11110 00001 00001 10001 01110", "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
           "+": "00000 00100 00100 11111 00100 00100 00000", "-": "00000 00000 00000 11111 00000 00000 00000", "N": "10001 11001 10101 10101 10011 10001 10001",
           "%": "11001 11010 00010 00100 01000 01011 10011", "power": "00011 00110 01100 11111 00110 01100 11000"}
LOW, HIGH_BEAM = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


def lamp_dot(x, y, pitch, colour):
    """A lamp that shines, with its light around it."""
    return circle(round(x, 1), round(y, 1), round(pitch * .48, 1), fill=colour, opacity=.35) + circle(round(x, 1), round(y, 1), round(pitch * .39, 1), fill=colour)


@dataclass
class Wall:
    """The slab as (left, top, width, height, rounding), how far its rim reaches to the side and above, the grid on it, and the bars as (column, row, columns for one step, rows).
    signs are (sign, column, row, colour), in lamps of the wall. written says what else is engraved below it, as (text, x, size). pods are the windows below."""
    slab: tuple
    rim: tuple
    left: int
    top: int
    pitch: int
    columns: int
    rows: int
    speed: tuple
    speeds: range
    charge: tuple
    using: tuple
    charging: tuple
    signs: list
    written: list
    pods: list

    def centre(self, column, row):
        return self.left + (column + .5) * self.pitch, self.top + (row + .5) * self.pitch

    def box(self, bar, step):
        column, row, wide, high = bar
        return self.left + (column + step * wide) * self.pitch, self.top + row * self.pitch, wide * self.pitch, high * self.pitch

    def step(self, bar, colour):
        """The lamps of one step of a bar, in a picture of their own."""
        return "".join(lamp_dot((across + .5) * self.pitch, (down + .5) * self.pitch, self.pitch, colour) for across in range(bar[2]) for down in range(bar[3]))

    def holds(self, x, y):
        left, top, wide, high, r = self.slab
        across, down = abs(x - left - wide / 2) - wide / 2 + r, abs(y - top - high / 2) - high / 2 + r
        return math.hypot(max(across, 0), max(down, 0)) + min(max(across, down), 0) < r - self.pitch * .75


WALLS = {
    "full": Wall((60, 46, 1480, 336, 164), (34, 32), 72, 60, FULL_PITCH, 104, 22, (14, 1, 2, 2), range(0, 241, 20), (2, 15, 2, 2), (53, 19, 5, 2), (11, 19, 5, 2),
                 [("%", 23, 5, ICE), ("power", 97, 5, AMBER)], [("CHARGING", 720, 16), ("DRIVING", 880, 16)],
                 [(50, 420, 180, 62), (244, 420, 180, 62), (1176, 420, 180, 62), (1370, 420, 180, 62), (50, 498, 240, 62), (306, 498, 240, 62), (1054, 498, 240, 62), (1310, 498, 240, 62), (662, 498, 276, 62)]),
    "panel": Wall((22, 32, 532, 372, 34), (14, 26), 24, 38, PANEL_PITCH, 44, 30, (3, 1, 1, 2), range(0, 241, 40), (3, 27, 1, 2), (34, 27, 1, 2), (25, 27, 1, 2),
                  [], [("BATTERY %", 150, 15), ("POWER KW", 426, 15)],
                  [(8, 435, 560, 40), (8, 479, 180, 49), (198, 479, 180, 49), (388, 479, 180, 49), (8, 532, 180, 57), (388, 532, 180, 57)]),
}


class Lights(LitBench):
    name, title, fonts, themes, wheels = "lights", "WALL OF LIGHTS", {"Saira": "saira.ttf"}, THEMES, WHEELS
    red_face = "block"
    weight, label_size = 600, 15
    front, quiet, mark, behind_chosen, sidebar_board = WHITE, "#b3a597", AMBER, "#ffffff10", "slab"
    sidebar_trim, tile_view = "mirror", (440, 60, 720)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 214), "speed"), SpeedLimit=((1092, 150), "limit"), PowerCounter=((1290, 179), "value"), Battery=((254, 179), "value"), RangeCounter=((140, 443), "small"), Clock=((334, 443), "small"), TripCounter=((1266, 443), "small"), Outside=((1460, 443), "small"), Odometer=((1430, 521), "small")),
                  {name: (first + at * 52, 529) for first, names in ((348, LOW), (1096, HIGH_BEAM)) for at, name in enumerate(names)}, 20, {"left": (530, 451), "right": (1070, 451)}, 23, (1060, 118, 64, 64), (648, 417, 76, 68), ((800, 529), 100), (170, 529))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 170), "panel_speed"), SpeedLimit=((288, 308), "panel_limit"), PowerCounter=((432, 308), "panel_value"), Battery=((156, 308), "panel_value"), RangeCounter=((98, 494), "panel"), TripCounter=((288, 494), "panel"), Outside=((478, 494), "panel")),
                   {name: (92 + 56 * at, 455) for at, name in enumerate(LOW + HIGH_BEAM)}, 18, {"left": (40, 455), "right": (536, 455)}, 17, (264, 284, 48, 48), (196, 532, 46, 57), ((478, 561), 100), (98, 560))

    def materials(self, theme):
        return {"white hide": kind(theme["hide"], 0, .48, .25, painted=True), "strap": kind(theme["strap"], 0, .45, .3, painted=True), "mirror": kind("#eceef0", 1, .07), "silver": kind("#c5c8cb", 1, .24, grain=4, amount=.04), "slab": kind(theme["paper"], 0, .50, .06, painted=True)}

    def forged(self, theme, layout):
        full, wall, (width, height) = layout.name == "full", WALLS[layout.name], layout.size
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.3, 1.15))
        s.board("white hide", "(7.*sqrt(abs(sin(q.x*.0785398))+.02)+noise(q*.6)*.3-7.6)")
        left, top, wide, high, r = wall.slab
        beside, above = wall.rim
        s.box(left - beside, top - above, wide + 2 * beside, high + 2 * above, 0, 34, "silver", r + beside - 2, 7 if full else 5)
        s.box(left, top, wide, high, 0, 36, "slab", r, 2)
        if full:
            s.box(-20, 576, width + 40, 60, 0, 22, "strap", 10, 10)
        for x, y, w, h in wall.pods:
            s.parts.append((f"pod at {x}", "box", (x, y, w, h)))
            s.box(x, y, w, h, 0, 22, "mirror", h / 2 - 1, 7)
            s.box(x + 6, y + 6, w - 12, h - 12, 0, 23, "slab", h / 2 - 7, 1)
        if full:
            for x, y in layout.turns.values():
                s.round_hole(x, y, layout.turn_radius, "mirror", 6)
        x, y, w, h = layout.gears
        for at in range(4):
            r = min(w, h) / 2 - (3 if full else 1)
            s.disc(x + (at + .5) * w, y + h / 2, r, 0, 24, "mirror", r * .24)
            s.disc(x + (at + .5) * w, y + h / 2, r * .80, 0, 25, "slab", 2)
        s.over += self.lamps(theme, layout, wall) + "".join(self.writing(theme, layout, wall, full))
        return s

    def lamps(self, theme, layout, wall):
        """Every lamp that is off, but those behind the limit, and the signs that always shine."""
        x, y, wide, high = layout.limit
        spots = (wall.centre(column, row) for column in range(wall.columns) for row in range(wall.rows))
        dark = "".join(circle(*spot, round(wall.pitch * .37, 1)) for spot in spots if wall.holds(*spot) and math.dist(spot, (x + wide / 2, y + high / 2)) > wide / 2 + wall.pitch * .42)
        signs = (lamp_dot(*wall.centre(first + column, top + row), wall.pitch, colour) for sign, first, top, colour in wall.signs for row, line in enumerate(LETTERS[sign].split()) for column, lit in enumerate(line) if lit == "1")
        return f'<g fill="{theme["dark"]}">{dark}</g>' + "".join(signs)

    def scales(self, wall):
        """What is engraved above the wall and below it, as (text, x)."""
        column, _, wide, _ = wall.speed
        yield from (("above", value, wall.left + (column + column_at(value) * wide) * wall.pitch) for value in wall.speeds)
        if wall.using[2] > 1:
            for side, bar in ((-1, wall.charging), (1, wall.using)):
                first = bar[0] if side > 0 else bar[0] + 8 * bar[2]
                yield from (("below", kilowatts_at(at * 20), wall.left + (first + side * at * 2 * bar[2]) * wall.pitch) for at in range(1, 5))

    def writing(self, theme, layout, wall, full):
        (_, top, _, high, _), (_, above), (ink, edge) = wall.slab, wall.rim, theme["engraved"]
        rows = {"above": top - above / 2 + 2, "below": top + high + above / 2 - 1}
        cut = lambda text, x, y, size: self.write(text, (x + .8, y + 1.2), size, edge, 700, 100) + self.write(text, (x, y), size, ink, 700, 100)
        yield "".join(cut(text, x, rows[row], 20 if full else 17) for row, text, x in self.scales(wall)) + "".join(cut(text, x, rows["below"], size) for text, x, size in wall.written)
        for name, text in (("RangeCounter", "RANGE KM"), ("Clock", "TIME"), ("TripCounter", "TRIP KM"), ("Outside", "OUTSIDE \u00b0C"), ("Odometer", "TOTAL KM")):
            if name in layout.counters:
                x, y, wide, tall = layout.counters[name][1]
                yield self.write(text, (x + wide / 2, y + tall + 8), 12, theme["label"], 600, 100)

    def number(self, sign, width, height, theme, face):
        if face not in ("block", "power", "charge") or sign not in LETTERS:
            return super().number(sign, width, height, theme, face)
        big = 2 if face == "block" else 1
        pitch, colour = height / HIGH / big, theme["digit"] if face == "block" else theme[f"digit_{face}"]
        first = -width / 2 + (pitch if big == 2 else 0)
        lamps = ((column * big + across, row * big + down) for row, line in enumerate(LETTERS[sign].split()) for column, lit in enumerate(line) if lit == "1" for across in range(big) for down in range(big))
        return "".join(lamp_dot(first + (column + .5) * pitch, -height / 2 + (row + .5) * pitch, pitch, colour) for column, row in lamps)

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 2), min(width, height) * .50, AMBER if chosen else theme["quiet"], 700)
        return shining(drawn) if chosen else drawn

    def bars(self, layout, theme):
        wall, found = WALLS[layout.name], {}
        columns = speed_columns(48)
        found["SpeedBar"] = Bars([None if at is None else (wall.box(wall.speed, at), "speed_lamps" if at < 26 else "fast_lamps") for at in columns], {"speed_lamps": wall.step(wall.speed, WHITE), "fast_lamps": wall.step(wall.speed, AMBER)})
        found["LimitLine"] = Bars([(wall.box(wall.speed, min(int(column_at(value)), SPEED_COLUMNS - 1)), "limit_lamps") for value in LIMIT_LINES], {"limit_lamps": wall.step(wall.speed, RED)})
        found["BatteryBar"] = Bars([(wall.box(wall.charge, at), "charge_lamps") for at in range(15)], {"charge_lamps": wall.step(wall.charge, ICE)})
        found["PowerBar"] = Bars([(wall.box(wall.charging, at), "back_lamps") for at in range(8)] + [(wall.box(wall.using, at), "power_lamps" if at < 6 else "much_lamps") for at in range(8)],
                                 {"back_lamps": wall.step(wall.charging, "#4fe07a"), "power_lamps": wall.step(wall.using, AMBER), "much_lamps": wall.step(wall.using, RED)})
        return found

    def scene_for(self, layout, theme):
        """The distance is a row of small blocks of lamps, and the doors are letters, each in a window of their own."""
        full = layout.name == "full"
        pitch, size, top = (11, 2, -4) if full else (9.5, 1, -2)
        spacing = pitch * (size + 1)
        first = -(7 * spacing - pitch) / 2
        lamps = lambda at, draw: "".join(draw(round(first + at * spacing + (across + .5) * pitch, 1), round(top + (down + .5) * pitch, 1)) for across in range(size) for down in range(2))
        behind = "".join(lamps(at, lambda x, y: circle(x, y, 4, fill=theme["dark"])) for at in range(STEPS)) + self.write("GAP AHEAD", (0, -15), 12 if full else 13, theme["label"], 600, 100)
        places = door_places(*((60, 25) if full else (48, 24)))
        sign = lambda name, colour: self.write(DOORS[name], places[name], 21, colour, 700)
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["quiet"]) for name in places), {name: shining(sign(name, "#ff4a2e")) for name in places}, [lamps(at, lambda x, y: lamp_dot(x, y, pitch, AMBER)) for at in range(STEPS)],
                     area=(-128, -26, 256, 52) if full else (-72, -26, 144, 52), doors_area=(-92, -26, 184, 52) if full else (-78, -26, 156, 52))


if __name__ == "__main__":
    Lights().main(*sys.argv[1:])
