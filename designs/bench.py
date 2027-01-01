"""What looks share whose instruments sink into a board: dials, windows with number drums, square keys, edgewise meters and lamps, all with real light."""
import functools
from dataclasses import dataclass

from drawing import circle, icon, kilowatts_at, light, path, placed, rect, shining, ticks
from drawn_look import LAMP_COLOURS, Bars, DrawnLook
from forge import SHADE, Forge, Real, brighter, kind, v2
from number_drums import NumberDrums
from rays import STUDIO
from too_fast import LIMIT_LINES
from vintage_pictures import GREEN, point

RED, AMBER = "#ff3b24", "#ffb640"
MOST_SPEED = 240
DOORS = dict(zip(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"), ("FL", "F", "FR", "RL", "T", "RR")))
DAY = STUDIO | dict(soft="true")
NIGHT = brighter(dict(light1="-.45,-.72,.60", size1=".55,.10", colour1=".75,.85,1.05", light2=".94,-.05,.55", size2=".07,.6", colour2=".7,.8,1.1", room=".010,.011,.015", ceiling=".05,.055,.07", eye="900.", soft="true"), 2.4)
ARROW = "M-15 0L2 -13V-5H15V5H2V13Z"
SPEEDS = [(value / MOST_SPEED, value) for value in range(0, MOST_SPEED + 1, 20)]
POWERS = [(at / 8, kilowatts_at(at * 20 - 80)) for at in range(9)]
CHARGES = [(value / 100, value) for value in range(0, 101, 25)]
DEGREES = [((value + 20) / 60, str(value).replace("-", "\u2212")) for value in range(-20, 41, 10)]
# The edge of a counter's window, as far as it stands out of the board.
DEEP = 5


@dataclass
class Dial:
    """marks are the written ones, as (share of the scale, text), and minor counts the steps between all lines. red is a share of the scale too. title stands so far below the hub, as a share of the radius."""
    at: tuple
    radius: float
    marks: list
    minor: int
    sweep: float = 130
    size: float = 0
    written_at: float = .72
    title: tuple = ()
    red: tuple = ()
    edge: float = .95
    turned: bool = False

    def angle(self, share):
        return self.sweep * (2 * share - 1)


def bent(at, radius, first, last, wide, colour, **more):
    """A band that follows a circle around a point, from one angle to the other."""
    (x1, y1), (x2, y2) = point(at, radius, first), point(at, radius, last)
    return path(f"M{x1:.1f} {y1:.1f}A{radius:.1f} {radius:.1f} 0 {int(last - first > 180)} 1 {x2:.1f} {y2:.1f}", fill="none", stroke=colour, stroke_width=round(wide, 2), **more)


def door_places(across, down):
    """The middle of each sign for a door, around the middle of all six."""
    return {name: ((at % 3 - 1) * across, (at // 3 - .5) * down) for at, name in enumerate(DOORS)}


class Board(Forge):
    """over is drawn on the finished picture, so it stays sharp."""
    over = ""

    def sink(self, dial, theme, write, rim, wide=12, up=12, deep=8, z=0):
        """A dial in the board, without its needle. z is the height of what it sinks into."""
        (x, y), r, ink = dial.at, dial.radius, theme["ink"]
        self.holes.append((x, y, r))
        self.parts.append((f"dial at {round(x)},{round(y)}", "circle", (x, y, r + wide)))
        if z:
            self.code.append(f"h.x=max(h.x,-ext(disc(q-{v2(x, y)},{r:.1f}),p.z,{z - deep - 4:.1f},200.,.5));")
        self.ring(x, y, r - 1, r + wide, z - 30, z + up, rim, wide * .36)
        self.disc(x, y, r, z - 30, z - deep, "paper", .3)
        drawn = ticks(dial.at, r * dial.edge, r * (dial.edge - .055), [dial.angle(at / dial.minor) for at in range(dial.minor + 1)], max(1.3, r * .009), ink)
        drawn += ticks(dial.at, r * dial.edge, r * (dial.edge - .10), [dial.angle(share) for share, _ in dial.marks], max(2.4, r * .020), ink)
        drawn += "".join(write(text, point(dial.at, r * dial.written_at, dial.angle(share)), dial.size or r * .155, ink, turned=dial.angle(share) if dial.turned else 0) for share, text in dial.marks)
        if dial.red:
            drawn += bent(dial.at, r * (dial.edge - .02), *map(dial.angle, dial.red), r * .04, "#d9321c")
        if dial.title:
            drawn += write(dial.title[0], (x, y + dial.title[1] * r), max(11, r * .075), ink)
        self.lit_paper(circle(x, y, r + 1, fill=theme["paper"]), theme)
        self.print(drawn, shines=True)

    def lit_paper(self, shape, theme):
        """Light paper glows from behind at night, and not as strong as its writing."""
        self.print(shape)
        if theme["shines"] and theme["paper_glows"]:
            self.glow += f'<g opacity="{theme["paper_glows"]}">{shape}</g>'

    def drum_window(self, box, rim, edge=3, z=0):
        x, y, w, h = box
        self.slot((x - 2, y - 1, w + 4, h + 2), rim, edge, z + 5, 3, "cell", DEEP)

    def key(self, x, y, wide, high, rim, up=12, name="cell"):
        """A square key in a rim of its own, around its middle."""
        self.box(x - wide / 2 - 3, y - high / 2 - 3, wide + 6, high + 6, -10, up, rim, 7, 3)
        self.box(x - wide / 2, y - high / 2, wide, high, -10, up + 2, name, 5, 1)

    def round_hole(self, x, y, r, rim, edge=5, z=0):
        self.holes.append((x, y, r))
        self.parts.append((f"lamp at {round(x)},{round(y)}", "circle", (x, y, r + edge)))
        self.ring(x, y, r - .5, r + edge, -20, z + 8, rim, edge * .4)
        self.disc(x, y, r, -20, z + (1 if z else -2), "cell", .4)


class Bench(NumberDrums, Real, DrawnLook):
    """Says for each look: family and its stretch, and the colours of each theme: ink and paper of the dials, label for the writing on the board, digit, digit_tenth, drum, drum_tenth and lamp_off.
    The numbers of the speed limit are printed flat on its sign, in sign_ink on sign_paper."""
    family, stretch, weight = "Saira", 84, 600
    limit_is_flat = True
    lamps_reach, label_size = 1.2, 11.5
    DARK = {"cell": kind("#0b0c0e", 0, .20, .7)}

    def write(self, text, at, size, colour, weight=0, stretch=0, turned=0, anchor="middle"):
        """Without a stretch of its own, text is as narrow as the numbers of the look."""
        return placed(f'<text font-family="{self.family}" font-size="{size:.1f}" font-weight="{weight or self.weight}" style="font-stretch:{stretch or self.stretch}%;font-variant-numeric:lining-nums" fill="{colour}" text-anchor="{anchor}" dominant-baseline="central">{text}</text>', *at, 1, turned)

    def label(self, text, at, colour, size=0, turned=0):
        return self.write(text, at, size or self.label_size, colour, 600, 108, turned)

    def shapes(self, theme):
        return "<defs>" + light("weak", 2.4) + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def board_for(self, theme, layout, kinds, glows=.9, exposure=(1.5, 1.2)):
        night = theme["shines"]
        return Board(layout.size, self.light(theme), self.DARK | {"paper": kind(theme["paper"], 0, .3, .4, painted=True)} | kinds, glows if night else 0, exposure[night])

    def background(self, theme, layout):
        return super().background(theme, layout) + self.forged(theme, layout).over

    def counter_windows(self, s, layout, rim, edge=3, z=lambda name: 0, without=("SpeedLimit",)):
        for name, (_, box) in layout.counters.items():
            if name not in without and name != "LitSpeed":
                s.drum_window(box, rim, edge + (name == "Speed"), z(name))

    def lamp_holes(self, s, layout, rim, edge=5, z=0):
        for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for x, y in places.values():
                s.round_hole(x, y, radius, rim, edge, z)

    def lamp(self, name, radius, theme, on):
        colour = LAMP_COLOURS[name] if on else theme["lamp_off"]
        drawn = placed(path(ARROW, fill=GREEN if on else colour), 0, 0, radius / 24) if name in ("left", "right") else icon(name, (0, 0), radius * self.lamps_reach, colour)
        if name == "right":
            drawn = f'<g transform="scale(-1 1)">{drawn}</g>'
        return shining(drawn) if on else drawn

    def number(self, sign, width, height, theme, face):
        colour, size = (theme["sign_ink"], .98) if face == "sign" else (theme.get(f"digit_{face}", theme["digit"]), .84)
        return self.write("\u2212" if sign == "-" else sign, (0, height * .03), height * size, colour, 600, 88)

    def between(self, sign, kind, width, height, theme):
        return self.number(sign, width, height, theme, "")

    def wheel(self, width, height, theme, face):
        return rect(0, 0, width, height, fill=theme["sign_paper"]) if face == "sign" else super().wheel(width, height, theme, face)

    def limit(self, width, height, theme, known):
        """A round sign with a red ring, which is grey while no limit is known."""
        r = width / 2 - 2
        ring = circle(0, 0, r * .90, fill="none", stroke=RED if known else "#77706a", stroke_width=round(r * .19, 1))
        return circle(0, 0, r * .90, fill=theme["sign_paper"]) + (shining(ring) if known and theme["shines"] else ring)

    def key_signs(self, places, wide, high, size, quiet):
        """The signs of the doors on their dark keys, and each as it shines while its door is open."""
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + size * .04), size, colour, 700, 95)
        lit = lambda name: shining(rect(places[name][0] - wide / 2 + 2, places[name][1] - high / 2 + 2, wide - 4, high - 4, fill="#ff2c1c", rx=4)) + sign(name, "#ffffff")
        return "".join(sign(name, quiet) for name in places), {name: lit(name) for name in places}

    def limit_marks(self, dial, half=9):
        """A small red mark at the edge of the dial stands where the car is too fast."""
        places, drawn = [], {}
        for value in LIMIT_LINES:
            angle = dial.angle(value / MOST_SPEED)
            x, y = point(dial.at, dial.radius * dial.edge - 1, angle)
            places.append(((round(x) - half, round(y) - half, 2 * half, 2 * half), f"limit_{value}"))
            drawn[f"limit_{value}"] = placed(path("M0 1L-6.5 -8H6.5Z", fill=RED), half + x - round(x), half + y - round(y), half / 9, angle)
        return Bars(places, drawn)


def numbered(places, drawn, count, first=1):
    """Bars for the numbers from first on, out of as many as there are."""
    return Bars([None] * (first - 1) + places + [None] * (count - first + 1 - len(places)), drawn)
