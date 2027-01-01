"""Builds the moon buggy look, after the electric car that drove on the moon in 1971, into build/buggy/ui: grey panels in crumpled golden foil, meters in pairs, a handle that stands at the gear, and switches that flip with the doors.

The board is calculated twice, once with the switches up, and those that stand up are cut out of the second."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, MOST_SPEED, POWERS, SPEEDS, Dial, Meter, SwitchedBench
from drawing import circle, path, rect, shining
from drawn_look import Column, Layout, moved
from forge import Forge, hand, kind, shown, stops, v2
from number_drums import drum_behind, turned_away
from round_window import Number, Scene, Strip

WHEELS = Wheels("buggy", {"speed": (35, 57), "panel_speed": (27, 43), "small": (20, 32), "total": (24, 38), "limit": (14, 27), "panel": (16, 27), "panel_limit": (11, 22)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
ORANGE, AMBER, STEPS, HIGH = "#ff5a1f", "#ffb640", 7, 26
THEMES = {
    "Day": dict(paper="#0c0d0e", ink="#f2f2ec", label="#15181a", digit="#f4f2e8", digit_tenth="#8a1d10", drum="#1c1d1f", drum_tenth="#f2f2ec", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#7b8488", lamp_off="#676e72", panel="#8f979a", hollow="#2a0c08", paper_glows=0, shines=False),
    "Night": dict(paper="#0c0d0e", ink="#f2efd8", label="#f0efe4", digit="#f4ecc8", digit_tenth="#8a1d10", drum="#17181a", drum_tenth="#e6dcc0", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#6d7377", lamp_off="#596064", panel="#6a7174", hollow="#2a0c08", paper_glows=0, shines=True),
}
# Thin foil that was crushed and smoothed again: sharp creases in four sizes, one over the other.
CRUSHED = "(q+vec2(cloud(q*.013),cloud(q*.013+40.))*60.)"
CREASES = "min(" + "+".join(f"abs(noise(mat2({a},{b},-{b},{a})*{CRUSHED}*{size}+{at}.)-.5)*{high}." for a, b, size, at, high in ((.8, .6, .010, 3, 26), (.5, .87, .027, 9, 12), (.94, .34, .061, 17, 5), (.7, .71, .15, 5, 2))) + "-18.,2.)"
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]
GAPS = [(at / 6, at + 1) for at in range(0, 7, 2)]
RANGES = [(value / 400, value) for value in range(0, 401, 100)]


@dataclass
class Half(Meter):
    """One scale of a pair: the numbers stand on the outer side, and the mark points to them from the bar in the middle."""
    side: int = 1
    red: float = 0

    def strip(self):
        width, height = self.box[2:]
        foot, near, far = height - self.margin, width * .05, width * .34
        points = ((far, foot), (near, foot - 7), (near, foot + 7))
        place = lambda x: x if self.side > 0 else width - x
        return (width, height + self.way()), path("M" + "L".join(f"{place(x):.1f} {y:.1f}" for x, y in points) + "Z", fill=ORANGE, stroke="#7a2408", stroke_width=.8)

    def drawn(self, write, ink):
        x, y, width, height = self.box
        place = lambda at, wide: x + at if self.side > 0 else x + width - at - wide
        lines = "".join(rect(place(width * .34, 7), self.at(at / self.minor) - 1, 7, 2, fill=ink) for at in range(self.minor + 1))
        lines += "".join(rect(place(width * .34, 12), self.at(share) - 1.4, 12, 2.8, fill=ink) for share, _ in self.marks)
        if self.red:
            lines += rect(place(width * .34 - 2, 4), self.at(self.red), 4, self.at(0) - self.at(self.red), fill="#ff3b24")
        return lines + "".join(write(text, (x + width / 2 + self.side * width * .25, self.at(share)), self.size, ink) for share, text in self.marks)


@dataclass
class Console:
    """The panels as (left, top, width, height), the dials, the pairs of meters by the strip each has, the switches of the doors as (x of each, height), the lamps and signs below them, the size of a switch, the box of the gears' plate, and how far a light and its switch stand from their middle."""
    panels: list
    dials: list
    rim: int
    meters: dict
    switches: tuple
    bulb: int
    signs: int
    scale: float
    plate: tuple
    light: tuple


def pair(x, y, half, high, names, size):
    """Two scales in one window, around the point (x, y)."""
    (left, marks, minor, red), (right, other, count, warned) = names
    title = ""
    return {left: Half(title, (x - half, y - high, half, 2 * high), marks, minor, size, 14, -1, red), right: Half(title, (x, y - high, half, 2 * high), other, count, size, 14, 1, warned)}


CONSOLES = {
    "full": Console([(36, 26, 470, 548), (524, 12, 552, 576), (1094, 26, 470, 548)],
                    [Dial((800, 222), 184, SPEEDS, 48, size=27, written_at=.72, title=("SPEED  KM/H", -.32)), Dial((386, 158), 84, HOURS, 60, sweep=180, size=22, written_at=.68), Dial((1214, 158), 84, DEGREES, 12, size=18, written_at=.66)], 13,
                    pair(156, 158, 78, 78, (("PowerBall", POWERS[::2], 16, 0), ("gap", GAPS, 6, 0)), 20) | pair(1444, 158, 78, 78, (("BatteryColumn", CHARGES, 20, .15), ("RangeColumn", RANGES, 16, 0)), 17), ([88 + at * 73 for at in range(6)], 466), 10, 548, 1, (596, 446, 408, 118), (-19, 26)),
    "panel": Console([(4, 4, 568, 292), (4, 304, 568, 292)], [Dial((288, 148), 126, SPEEDS, 48, size=19, written_at=.71, title=("KM/H", -.32))], 10,
                     pair(90, 382, 70, 46, (("PowerBall", [POWERS[at] for at in (0, 4, 8)], 16, 0), ("gap", GAPS, 6, 0)), 17) | pair(486, 382, 70, 46, (("BatteryColumn", CHARGES[::2], 20, .15), ("RangeColumn", RANGES[::2], 16, 0)), 15), ([196 + at * 36.8 for at in range(6)], 430), 6.5, 479, .60, (186, 318, 204, 84), (-12.5, 22)),
}
LOW, HIGH_BEAM = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class Buggy(SwitchedBench):
    name, title, fonts, themes, wheels = "buggy", "MOON BUGGY", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 1 temperature -20 40 260 range 0 400 1"
    front, quiet, mark, behind_chosen = "#15181a", "#2b3033", "#b3330a", "#10181c30"
    sidebar_trim, tile_view, sidebar_board = "alloy", (560, 20, 480), "panel"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 298), "speed"), SpeedLimit=((800, 365), "limit"), PowerCounter=((114, 276), "small"), Battery=((1402, 276), "small"), RangeCounter=((1486, 276), "small"), Odometer=((1228, 472), "total"), TripCounter=((1450, 472), "total")),
                  {name: (first + at * 106, 366) for first, names in ((112, LOW), (1170, HIGH_BEAM)) for at, name in enumerate(names)}, 20, {"left": (574, 70), "right": (1026, 70)}, 24, (772, 337, 56, 56), (624, 456, 88, 100), ((156, 180), 100), (270, 504),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 222), -130)), "TemperatureNeedle": ((1214, 158), -130), "HourHand": ((386, 158), 0), "MinuteHand": ((386, 158), 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 196), "panel_speed"), SpeedLimit=((288, 249), "panel_limit"), PowerCounter=((55, 459), "panel"), Battery=((451, 459), "panel"), RangeCounter=((521, 459), "panel"), TripCounter=((496, 180), "panel"), Outside=((80, 180), "panel")),
                   {name: (first + at * step, 540) for first, step, names in ((54, 82, LOW), (370, 53, HIGH_BEAM)) for at, name in enumerate(names)}, 18, {"left": (40, 40), "right": (536, 40)}, 19, (267, 228, 42, 42), (196, 324, 46, 72), ((90, 382), 100), (288, 453),
                   dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 148), -130)))

    def materials(self, theme):
        return {"foil": kind("#d8922a", 1, .18, more="float w=cloud(p.xy*.018); m.colour=mix(vec3(.46,.18,.022),vec3(.90,.52,.10),smoothstep(.2,.75,w));"), "panel": kind(theme["panel"], 0, .60, .08, painted=True), "black": kind("#151618", 0, .55), "alloy": kind("#c3c7ca", 1, .32, grain=4, amount=.05), "lever": kind("#d4d7d9", 1, .24, more="m.shine=vec3(.035,.036,.04);" if theme["shines"] else "")}

    def forged(self, theme, layout, all_lit=False):
        """With everything lit, all switches stand up."""
        full, console, z = layout.name == "full", CONSOLES[layout.name], HIGH
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.25))
        s.board("foil", CREASES)
        for x, y, wide, tall in console.panels:
            s.box(x, y, wide, tall, 0, z, "panel", 10, 4)
            edge = 16 if full else 12
            for a in (edge, wide - edge):
                for b in (edge, tall - edge):
                    s.screw(x + a, y + b, 6 if full else 4.5, z, "alloy", (x + a * 3 + b) % 180)
        for dial in console.dials:
            s.sink(dial, theme, self.write, "black", console.rim, 11, 8, z)
        meters = list(console.meters.values())
        for left, right in zip(meters[::2], meters[1::2]):
            self.pair(s, theme, left, right)
        self.counter_windows(s, layout, "black", 3, lambda name: z - (5 if name == "Speed" else 0))
        for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for name, (x, y) in places.items():
                s.round_hole(x + (console.light[0] if name in LOW else 0), y, radius, "black", 5 if full else 4, z)
        xs, y = console.switches
        for at in [(x, y) for x in xs] + [(layout.lamps[name][0] + console.light[1], layout.lamps[name][1]) for name in LOW]:
            s.lever(*at, all_lit, console.scale, z)
        for x in xs:
            s.round_hole(x, layout.doors[1] + (20 if full else 6), console.bulb, "black", 4 if full else 2.5, z)
        plate = console.plate
        s.parts.append(("gears", "box", plate))
        s.box(*plate, z - 8, z + 8, "black", 14, 4)
        left, top, wide, tall = layout.gears
        s.box(left + wide * .35, top + tall * .72, 3.3 * wide, tall * .08, z, z + 11, "alloy", 3, 2)
        if full:
            x, y, wide, tall = self.gap_window()
            s.drum_window((x, y, wide, tall), "black", 3, z)
        s.over += "".join(self.labels(theme, layout, console, full))
        return s

    def pair(self, s, theme, left, right):
        x, y, half, tall = left.box
        s.slot((x, y, 2 * half, tall), "black", 13 if half > 75 else 9, HIGH + 11, 7, "paper", 7)
        s.print(rect(x - 2, y - 2, 2 * half + 4, tall + 4, fill=theme["paper"]))
        s.print(left.drawn(self.write, theme["ink"]) + right.drawn(self.write, theme["ink"]), shines=True)
        s.box(x + half - 1.5, y, 3, tall, HIGH - 5, HIGH + 8, "alloy", 1, .5)

    def standing_up(self, layout, theme, at, around):
        """A switch that stands up, drawn around another point."""
        k = CONSOLES[layout.name].scale
        return self.lit(layout, theme, [(at[0] + across * k, at[1] + down * k) for across, down in ((-21, -36), (21, -36), (21, 36), (-21, 36))], around, 2 * k)

    def size_of_lamp(self, name, radius):
        if name not in LOW:
            return super().size_of_lamp(name, radius)
        console = CONSOLES[self.layout_of(radius).name]
        return 2 * math.ceil(max(radius + 4 - console.light[0], console.light[1] + 22 * console.scale)), 2 * math.ceil(max(radius + 4, 37 * console.scale))

    def lamp(self, name, radius, theme, on):
        """A light shines beside its switch, which stands up while it is on."""
        drawn = super().lamp(name, radius, theme, on)
        if name not in LOW:
            return drawn
        layout = self.layout_of(radius)
        (x, y), (lamp, switch) = layout.lamps[name], CONSOLES[layout.name].light
        return moved(drawn, (lamp, 0)) + (self.standing_up(layout, theme, (x + switch, y), (x, y)) if on else "")

    def labels(self, theme, layout, console, full):
        colour = theme["label"]
        meters = [meter.box for meter in console.meters.values()]
        for (x, y, wide, _), text in zip(meters, ("POWER", "GAP", "BATT %", "RANGE")):
            yield self.label(text, (x + wide / 2, y - (31 if full else 20)), colour, 14 if full else 12)
        names = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM"} if full else {"TripCounter": "TRIP KM", "Outside": "OUTSIDE \u00b0C"}
        for name, text in names.items():
            x, y, wide, high = layout.counters[name][1]
            yield self.label(text, (x + wide / 2, y + high + (18 if full else 14)), colour, 14 if full else 12)
        xs, _ = console.switches
        yield "".join(self.write(text, (x, console.signs), 19 if full else 15, colour, 700) for x, text in zip(xs, DOORS.values()))
        if full:
            yield self.label("TIME", (386, 47), colour, 14) + self.label("OUTSIDE \u00b0C", (1214, 47), colour, 14) + self.label("LIGHTS", (271, 318), colour, 14) + self.label("WARNINGS", (1329, 318), colour, 14) + self.label("DOORS", (271, 417), colour, 14)

    def gap_window(self):
        x, y, wide, high = self.full.counters["PowerCounter"][1]
        own = WHEELS.sizes["small"][0]
        return 198 - own // 2, y, own, high

    def columns(self, layout, theme):
        return {name: Column(meter.box, *meter.strip()) for name, meter in CONSOLES[layout.name].meters.items() if name != "gap"}

    def gear(self, letter, width, height, theme, chosen):
        sign = self.write(letter, (0, -height * .18), height * .42, AMBER if chosen else theme["quiet"], 700)
        if not chosen:
            return sign
        wide, high = round(width * .84), round(height * .40)
        s = Forge((wide, high), dict(self.light(theme), eye="500."), {"strap": kind("#e2ddcf", 0, .7), "alloy": kind("#c3c7ca", 1, .3)}, exposure=1.2)
        s.box(wide / 2 - wide * .09, 3, wide * .18, high - 6, 0, 16, "alloy", 3, 2)
        s.box(4, high * .30, wide - 8, high * .42, 8, 34, "strap", high * .17, 6)
        picture = s.picture(f"buggy-handle-{wide}-{'Night' if theme['shines'] else 'Day'}", 60, cut=True)
        return shining(sign) + shown(picture, -wide / 2, height * .26 - high / 2, wide, high)

    def hands(self, layout, theme):
        light, night, name = self.light(theme), theme["shines"], layout.name
        speed, *small = (dial.radius for dial in CONSOLES[name].dials)
        orange = lambda part, length, wide, hub, tail=.18: hand(f"buggy-{name}-{part}-{night}", length, wide, hub, light, ORANGE, "black", .85 if night else .08, tail, .4)
        found = stops(speed, light, "#c8281a", "steel") | {"SpeedNeedle": orange("speed", speed * .88, speed * .045, speed * .10)}
        if small:
            found |= {"HourHand": orange("hour", 46, 7, 9, .14), "MinuteHand": orange("minute", 70, 5, 9, .14), "TemperatureNeedle": orange("outside", 72, 5, 9)}
        return found

    def scene_for(self, layout, theme):
        """The distance has one scale of a pair. An open door lights its lamp and flips its switch up."""
        full, console = layout.name == "full", CONSOLES[layout.name]
        meter, (x, y), at = console.meters["gap"], layout.window[0], layout.doors
        left, top, wide, tall = meter.box
        box = left - x, top - y, wide, tall
        size, drawn = meter.strip()
        strip = Strip(box, size, f'<g transform="translate({box[0]} {box[1]})">{drawn}</g>')
        xs, height = console.switches
        k, lamps = console.scale, at[1] + (20 if full else 6)
        bulb = lambda a, colour: circle(a - at[0], lamps - at[1], console.bulb - .5, fill=colour)
        doors = {name: self.standing_up(layout, theme, (a, height), at) + shining(bulb(a, "#ff3018")) for name, a in zip(DOORS, xs)}
        half = math.ceil((xs[-1] - xs[0]) / 2 + 23 * k)
        first, last = height - 38 * k - at[1], lamps - at[1] + console.bulb + 6
        more = {}
        if full:
            a, b, w, h = self.gap_window()
            turned = lambda sign: f'<g transform="translate({-w / 2} {-h / 2})">{drum_behind(w, h, theme["drum"])}</g>' + self.number(sign, w, h, theme, "")
            more = dict(number=Number((a + w / 2 - x, b + h / 2 - y), (w, h), turned, False, turned_away))
        area = (box[0], box[1], wide, b + h + 2 - top) if full else box
        return Scene(self.shapes(theme), "", "".join(bulb(a, theme["hollow"]) for a in xs), doors, strips={"DistanceTape": strip}, area=area, doors_area=(-half, first, 2 * half, last - first), **more)


if __name__ == "__main__":
    Buggy().main(*sys.argv[1:])
