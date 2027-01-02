"""What looks share whose instruments sink into a board: dials, windows with number drums, square keys, edgewise meters and lamps, all with real light."""
import functools
import math
from dataclasses import dataclass

from drawing import circle, icon, kilowatts_at, light, path, placed, rect, shining, ticks
from drawn_look import LAMP_COLOURS, Bars, DrawnLook
from forge import SHADE, Forge, Real, brighter, kind, shown, v2
from number_drums import NumberDrums
from rays import STUDIO
from too_fast import LIMIT_LINES
from vintage_pictures import GREEN, ICE, point

RED, AMBER = "#ff3b24", "#ffb640"
MOST_SPEED = 240
DOORS = dict(zip(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"), ("FL", "F", "FR", "RL", "T", "RR")))
# The same lamp on both sides, so that no half is brighter or colder than the other.
BOTH_SIDES = dict(light1="-.56,-.62,.62", light2=".56,-.62,.62", soft="true")
DAY = STUDIO | BOTH_SIDES | dict(size1=".40,.20", colour1="3.8,3.75,3.65", size2=".40,.20", colour2="3.8,3.75,3.65")
NIGHT = brighter(BOTH_SIDES | dict(size1=".40,.12", colour1=".62,.68,.84", size2=".40,.12", colour2=".62,.68,.84", room=".010,.011,.015", ceiling=".05,.055,.07", eye="900."), 2.4)
ARROW = "M-15 0L2 -13V-5H15V5H2V13Z"
SPEEDS = [(value / MOST_SPEED, value) for value in range(0, MOST_SPEED + 1, 20)]
POWERS = [(at / 8, kilowatts_at(at * 20 - 80)) for at in range(9)]
CHARGES = [(value / 100, value) for value in range(0, 101, 25)]
DEGREES = [((value + 20) / 60, str(value).replace("-", "\u2212")) for value in range(-20, 41, 10)]
FREEZING = 0, 23 / 60
# For a dial that sweeps 180 degrees to both sides.
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in range(12)]
CHARGE, USE = "#35d45a", "#ff8a1c"
# The pressure of a tire in bar, and where it is too low.
SOFTEST, HEALTHY, HARDEST = 2, 3, 4
BARS = [((value / 2 - SOFTEST) / (HARDEST - SOFTEST), f"{value / 2:g}") for value in range(4, 9)]
TOO_SOFT = 0, (2.3 - SOFTEST) / (HARDEST - SOFTEST)
# The edge of a counter's window, as far as it stands out of the board.
DEEP = 5


@dataclass
class Dial:
    """marks are the written ones, as (share of the scale, text), and minor counts the steps between all lines. red and blue name a part of the scale that warns. title stands so far below the hub, as a share of the radius."""
    at: tuple
    radius: float
    marks: list
    minor: int
    sweep: float = 130
    size: float = 0
    written_at: float = .72
    title: tuple = ()
    red: tuple = ()
    blue: tuple = ()
    edge: float = .95
    turned: bool = False

    def angle(self, share):
        return self.sweep * (2 * share - 1)


def bent(at, radius, first, last, wide, colour, **more):
    """A band that follows a circle around a point, from one angle to the other."""
    (x1, y1), (x2, y2) = point(at, radius, first), point(at, radius, last)
    return path(f"M{x1:.1f} {y1:.1f}A{radius:.1f} {radius:.1f} 0 {int(last - first > 180)} 1 {x2:.1f} {y2:.1f}", fill="none", stroke=colour, stroke_width=round(wide, 2), **more)


def sector(at, reaches, turns):
    """The corners of a piece of a ring, from one radius to the other and from one angle to the other."""
    steps = math.ceil((turns[1] - turns[0]) / 3)
    along = [turns[0] + (turns[1] - turns[0]) * step / steps for step in range(steps + 1)]
    return [point(at, reach, turn) for reach, order in zip(reaches, (1, -1)) for turn in along[::order]]


def sectors(at, reaches, turns, colours, name, room=5):
    """Bars that are pieces of one ring: turns gives the two angles of each, colours its colour."""
    places, drawn = [], {}
    for number, (both, colour) in enumerate(zip(turns, colours)):
        corners = sector(at, reaches, both)
        left, top = (math.floor(min(side)) - room for side in zip(*corners))
        right, foot = (math.ceil(max(side)) + room for side in zip(*corners))
        places.append(((left, top, right - left, foot - top), f"{name}_{number}"))
        drawn[f"{name}_{number}"] = shining(path("M" + "L".join(f"{x - left:.2f} {y - top:.2f}" for x, y in corners) + "Z", fill=colour))
    return Bars(places, drawn)


def door_places(across, down):
    """The middle of each sign for a door, around the middle of all six."""
    return {name: ((at % 3 - 1) * across, (at // 3 - .5) * down) for at, name in enumerate(DOORS)}


def pointer(shadow, shape):
    return path(shadow, fill="none", stroke="#000", stroke_width=7, opacity=".28", transform="translate(2 3)") + path(shape, fill="#d0281a", stroke="#7d130a", stroke_width=.8)


@dataclass
class Meter:
    """An edgewise meter: the window, and how far the mark keeps away from both ends. A wide one runs from left to right."""
    title: str
    box: tuple
    marks: list
    minor: int
    size: int = 17
    margin: int = 12
    # A part of the scale that warns: its first and last share, and its colour.
    zone: tuple = ()

    def lies(self):
        return self.box[2] > self.box[3]

    def way(self):
        return max(self.box[2:]) - 2 * self.margin

    def at(self, share):
        left, top, width, height = self.box
        return left + self.margin + share * self.way() if self.lies() else top + height - self.margin - share * self.way()

    def strip(self):
        """The mark stands once on a strip that is longer than the window by the way it runs: in a tall one at its foot, in a lying one at its right end."""
        width, height = self.box[2:]
        if self.lies():
            x = width - self.margin
            return (width + self.way(), height), pointer(f"M{x} {height * .96:.1f}V{height * .58:.1f}", f"M{x - 6} {height}H{x + 6}L{x} {height * .60:.1f}Z")
        y = height - self.margin
        return (width, height + self.way()), pointer(f"M{width * .96:.1f} {y}H{width * .58:.1f}", f"M{width} {y - 7}V{y + 7}L{width * .56:.1f} {y}Z")


class Board(Forge):
    """over is drawn on the finished picture, so it stays sharp."""
    over = ""

    def sink(self, dial, theme, write, rim, wide=12, up=12, deep=8, z=0):
        """A dial in the board, without its needle. z is the height of what it sinks into."""
        (x, y), r = dial.at, dial.radius
        self.holes.append((x, y, r))
        self.parts.append((f"dial at {round(x)},{round(y)}", "circle", (x, y, r + wide)))
        if z:
            self.code.append(f"h.x=max(h.x,-ext(disc(q-{v2(x, y)},{r:.1f}),p.z,{z - deep - 4:.1f},200.,.5));")
        self.ring(x, y, r - 1, r + wide, z - 30, z + up, rim, wide * .36)
        self.disc(x, y, r, z - 30, z - deep, "paper", .3)
        self.lit_paper(circle(x, y, r + 1, fill=theme["paper"]), theme)
        self.scale_of(dial, theme, write)

    def scale_of(self, dial, theme, write):
        """What is printed on a dial. One dial can carry two of them."""
        (x, y), r, ink, line = dial.at, dial.radius, theme["ink"], theme.get("line", theme["ink"])
        drawn = ticks(dial.at, r * dial.edge, r * (dial.edge - .055), [dial.angle(at / dial.minor) for at in range(dial.minor + 1) if dial.minor], max(1.3, r * .009), line)
        drawn += ticks(dial.at, r * dial.edge, r * (dial.edge - .10), [dial.angle(share) for share, _ in dial.marks], max(2.4, r * .020), line)
        drawn += "".join(write(text, point(dial.at, r * dial.written_at, dial.angle(share)), dial.size or r * .155, ink, turned=dial.angle(share) if dial.turned else 0) for share, text in dial.marks)
        for part, colour in ((dial.red, "#d9321c"), (dial.blue, ICE)):
            if part:
                drawn += bent(dial.at, r * (dial.edge - .02), *sorted(map(dial.angle, part)), r * .04, colour)
        if dial.title:
            drawn += write(dial.title[0], (x, y + dial.title[1] * r), max(11, r * .075), ink)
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

    def lever(self, x, y, up, k, z=0):
        """A switch on a black plate, whose lever gets thicker towards its tip and comes forward."""
        way = -19 * k if up else 19 * k
        with self.near(x - 17 * k, y - 31 * k, 34 * k, 62 * k):
            self.box(x - 17 * k, y - 31 * k, 34 * k, 62 * k, z - 2, z + 4, "black", 5 * k, 1.5)
            self.poly([point((x, y), 11.5 * k, turn) for turn in range(0, 360, 60)], z, z + 9 * k, "lever", 1, 1.5)
            self.ring(x, y, 4 * k, 8 * k, z, z + 13 * k, "lever", 1.5)
            self.code.append(f"{{ float t=clamp((q.y-{y:.2f})/({way:.2f}),0.,1.); h=U(h,vec2((length(vec3(q-vec2({x:.2f},{y:.2f}+{way:.2f}*t),p.z-({z + 10 * k:.2f}+{14 * k:.2f}*t)))-{3.4 * k:.2f}-{3.2 * k:.2f}*t)*.8,{self.of('lever')}.)); }}")

    def round_hole(self, x, y, r, rim, edge=5, z=0):
        self.holes.append((x, y, r))
        self.parts.append((f"lamp at {round(x)},{round(y)}", "circle", (x, y, r + edge)))
        self.ring(x, y, r - .5, r + edge, -20, z + 8, rim, edge * .4)
        self.disc(x, y, r, -20, z + (1 if z else -2), "cell", .4)


class RedScale:
    """For a look whose dial of the speed turns red from the limit on. It needs scale_number, which writes a number of the scale."""
    def scale_line(self, ends, wide, colour):
        """A line of the scale, from its outer end to its inner one."""
        return path("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in ends), stroke=colour, stroke_width=wide)

    def red_scale(self, dial, ticks_at, long, size, colour, room=5, band=()):
        """The scale from the limit to its end, line by line: each lies over its white twin, the last one takes along what lies above it. Needs the hidden part LimitToTheEnd.
        With band, as (share of the radius, width), the edge of the dial turns red too."""
        places, drawn, last = [], {}, max(LIMIT_LINES)
        for value in LIMIT_LINES:
            values = range(value, MOST_SPEED + 1, 5) if value == last else (value,)
            content, corners = "", []
            for at in values:
                angle, high = dial.angle(at / MOST_SPEED), at % 20 == 0
                ends = [point(dial.at, dial.radius * share, angle) for share in (ticks_at[0], long if high else ticks_at[1])]
                content += self.scale_line(ends, size[high] + 1.2, colour)
                corners += ends
                if band and at < MOST_SPEED:
                    until = dial.angle((at + 5) / MOST_SPEED)
                    content += bent(dial.at, round(dial.radius * band[0], 1), angle, until, band[1], colour)
                    corners += [point(dial.at, dial.radius * band[0] + side * band[1] / 2, turn) for side in (-1, 1) for turn in (angle, until)]
                if high:
                    (x, y), half = point(dial.at, dial.radius * dial.written_at, angle), dial.size
                    content += placed(f'<g stroke="{colour}" stroke-width="1.2">{self.scale_number(at, (0, 0), dial.size, colour)}</g>', x, y, 1, angle if dial.turned else 0)
                    high_as = half * (1 if dial.turned else .5)
                    corners += [(x - half, y - high_as), (x + half, y + high_as)]
            left, top = (math.floor(min(side)) - room for side in zip(*corners))
            right, foot = (math.ceil(max(side)) + room for side in zip(*corners))
            places.append(((left, top, right - left, foot - top), f"limit_{value}"))
            drawn[f"limit_{value}"] = placed(content, -left, -top)
        return Bars(places, drawn)

    def limit_marks(self, dial, half=9):
        """A small red mark at the edge of the dial stands where the car is too fast."""
        places, drawn = [], {}
        for value in LIMIT_LINES:
            angle = dial.angle(value / MOST_SPEED)
            x, y = point(dial.at, dial.radius * dial.edge - 1, angle)
            places.append(((round(x) - half, round(y) - half, 2 * half, 2 * half), f"limit_{value}"))
            drawn[f"limit_{value}"] = placed(path("M0 1L-6.5 -8H6.5Z", fill=RED), half + x - round(x), half + y - round(y), half / 9, angle)
        return Bars(places, drawn)


class Bench(RedScale, NumberDrums, Real, DrawnLook):
    """Says for each look: family and its stretch, and the colours of each theme: ink and paper of the dials, label for the writing on the board, digit, digit_tenth, drum, drum_tenth and lamp_off.
    The numbers of the speed limit are printed flat on its sign, in sign_ink on sign_paper."""
    family, stretch, weight, digits_grow = "Saira", 84, 600, 1
    limit_is_flat = True
    lamps_reach, label_size = 1.2, 11.5
    DARK = {"cell": kind("#0b0c0e", 0, .20, .7)}

    def write(self, text, at, size, colour, weight=0, stretch=0, turned=0, anchor="middle"):
        """Without a stretch of its own, text is as narrow as the numbers of the look."""
        return placed(f'<text font-family="{self.family}" font-size="{size:.1f}" font-weight="{weight or self.weight}" style="font-stretch:{stretch or self.stretch}%;font-variant-numeric:lining-nums" fill="{colour}" text-anchor="{anchor}" dominant-baseline="central">{text}</text>', *at, 1, turned)

    def scale_number(self, text, at, size, colour):
        """A number on the scale of the speed."""
        return self.write(text, at, size, colour)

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

    def alarm(self, text, at, size, colour="#f0220f"):
        """The sign of an open door: a red block with its letters, because it matters more than anything else."""
        (x, y), (wide, high) = at, size
        return shining(rect(x - wide / 2, y - high / 2, wide, high, fill=colour, rx=5)) + self.write(text, (x, y + high * .03), min(high * .72, wide * .60), "#ffffff", 700, 96)

    def counter_windows(self, s, layout, rim, edge=3, z=lambda name: 0, without=("SpeedLimit",)):
        for name, (_, box) in layout.counters.items():
            if name not in without and not name.startswith("Lit"):
                s.drum_window(box, rim, edge + (name == "Speed"), z(name))

    def lamp_holes(self, s, layout, rim, edge=5, z=0):
        for places, radius in layout.lamp_groups():
            for x, y in places.values():
                s.round_hole(x, y, radius, rim, edge, z)

    def layout_of(self, radius):
        return self.full if radius in (self.full.lamp_radius, self.full.turn_radius) else self.panel

    def lamp(self, name, radius, theme, on):
        colour = LAMP_COLOURS[name] if on else theme["lamp_off"]
        drawn = placed(path(ARROW, fill=GREEN if on else colour), 0, 0, radius / 24) if name in ("left", "right") else icon(name, (0, 0), radius * self.lamps_reach, colour)
        if name == "right":
            drawn = f'<g transform="scale(-1 1)">{drawn}</g>'
        return shining(drawn) if on else drawn

    def number(self, sign, width, height, theme, face):
        colour, size = (theme["sign_ink"], .98) if face == "sign" else (theme.get(f"digit_{face}", theme["digit"]), .84 * self.digits_grow)
        return self.write("\u2212" if sign == "-" else sign, (0, height * .03), height * size, colour, 600, 88)

    def between(self, sign, kind, width, height, theme):
        return self.number(sign, width, height, theme, "")

    def wheel(self, width, height, theme, face):
        """The numbers of the sign have nothing behind them, because the sign is round and they stand close to its ring."""
        return "" if face == "sign" else super().wheel(width, height, theme, face)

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


@dataclass
class TurnedDial(Dial):
    """Its scale is turned to one side, as on a dial that stands partly behind another."""
    turned_by: float = 0

    def angle(self, share):
        return super().angle(share) + self.turned_by


class SwitchedBench(Bench):
    """A bench whose board is calculated twice: forged(..., all_lit=True) shows it with everything lit or switched on, and what is lit is cut out of that one."""
    def lit(self, layout, theme, points, around, soft=0):
        """The piece of the lit board within these points, drawn around another point. With soft it fades out at its edge, so that no edge shows where the light differs."""
        whole = self.forged(theme, layout, all_lit=True).picture(f"{self.name}-{layout.name}-{'Night' if theme['shines'] else 'Day'}-lit", self.passes, tuple(self.fonts.values()))
        name = "piece" + "".join(f"{round(number * 10)}".replace("-", "m") for place in points[:2] for number in place)
        outline = path("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + "Z")
        cut = f'<mask id="{name}"><g fill="#fff" style="filter:blur({soft}px)">{outline}</g></mask>' if soft else f'<clipPath id="{name}">{outline}</clipPath>'
        return f'<g transform="translate({-around[0]} {-around[1]})">{cut}<g {"mask" if soft else "clip-path"}="url(#{name})">{shown(whole, 0, 0, *layout.size)}</g></g>'

    def piece(self, layout, theme, points):
        """Such a piece as a bar: its box, and what it shows."""
        left, top = (math.floor(min(place[axis] for place in points)) for axis in (0, 1))
        right, bottom = (math.ceil(max(place[axis] for place in points)) for axis in (0, 1))
        return (left, top, right - left, bottom - top), self.lit(layout, theme, points, (left, top))


class LitBench(Bench):
    """A bench whose numbers shine out of a display. They fade into each other, without drums behind them."""
    speed_ink = "digit"

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def number(self, sign, width, height, theme, face):
        drawn = super().number(sign, width, height, theme, face)
        return shining(drawn) if theme["shines"] and face != "sign" else drawn


def numbered(places, drawn, count, first=1):
    """Bars for the numbers from first on, out of as many as there are."""
    return Bars([None] * (first - 1) + places + [None] * (count - first + 1 - len(places)), drawn)
