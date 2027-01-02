"""Builds the yellow look, after an Italian sports car with its engine in front, into build/yellow/ui: one yellow dial deep in a black tube, between two dark screens. The chosen gear stands on a plaque in the dial, where the hand never goes."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import MOST_SPEED, SPEEDS, LitBench, TurnedDial
from drawing import circle, icon, path, placed, rect, shining, ticks
from drawn_look import Bars, Layout
from forge import kind, made_hand, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("yellow", {"speed": (66, 100), "panel_speed": (46, 72), "power": (44, 68), "panel_power": (38, 59), "battery": (25, 44), "panel_battery": (20, 34), "value": (18, 32), "limit": (20, 38), "panel_limit": (15, 29)},
                {"SpeedLimit": dict.fromkeys(range(3), "sign")}, between={"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46), "TireCounter": (1, "dot", .42)}, fades=True)
AMBER, GREEN, RED, LETTER, STEPS = "#ffc62e", "#3fdd86", "#ff3b2a", "#ff5a2a", 7
RING, MARKS, SET, TAG, LINE = "#0b0b0c", "#f2f2ee", "#e9eced", "#f2cf00", "#8d1c16"
THEMES = {
    "Day": dict(paper="#eab400", on_paper="#15130c", hot="#c8140a", ink="#f3f4f4", label="#a4aaae", digit="#f3f4f4", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#7d8286", lamp_off="#4f5459", off="#303437", paper_glows=0, shines=False),
    "Night": dict(paper="#705c0c", on_paper="#fff3cf", hot="#ff5a44", ink="#e4e6e6", label="#8d9296", digit="#e4e6e6", sign_paper="#0a0b0c", sign_ink="#ffffff", quiet="#666b6f", lamp_off="#3c4043", off="#25282b", paper_glows=0, shines=True),
}
# The scale begins at the bottom and ends at the right.
HALF, ASIDE = 136, -44
# The window of the gear, as shares of the radius and as degrees around the middle of the free part.
SHIELD, SHIELD_AT, SHIELD_HALF = (.40, .87), 134, 32
CELLS, CELLS_BELOW, POWER_STEPS, STEPS_BELOW = 64, 32, 48, 16
BATTERY_BARS, LOW_BARS, ROOM = 15, 3, 6


@dataclass
class Cockpit:
    """The dial and its tube as (radius, width of its edge), the plaque of the gear, the screens as (left, top, width, height), the bars of battery and power as (left, top, width, height), the lowest line of both screens, and the names of the values as (text, middle). Each screen has a yellow tag on top, a thin line near its foot, and the units that stand alone as (text, middle, size)."""
    dial: TurnedDial
    tube: tuple
    screens: list
    battery: tuple
    power: tuple
    line: int
    words: list
    units: list


COCKPITS = {
    "full": Cockpit(TurnedDial((800, 292), 206, SPEEDS, 48, HALF, 27, .735, turned_by=ASIDE), (280, 7), [(62, 166, 470, 354), (1068, 166, 470, 354)], (1138, 380, 196, 16), (94, 380, 406, 16), 436,
                    [("TOTAL KM", (176, 502)), ("TRIP KM", (432, 502)), ("TIRES BAR", (1162, 502)), ("RANGE KM", (1446, 502))], [("kW", (416, 246), 19), ("km/h", (1402, 232), 19)]),
    "panel": Cockpit(TurnedDial((288, 168), 118, SPEEDS, 48, HALF, 15.5, .725, turned_by=ASIDE), (163, 5), [(10, 340, 272, 250), (294, 340, 272, 250)], (332, 487, 110, 11), (26, 487, 240, 11), 524,
                     [("TRIP KM", (146, 576)), ("TIRES BAR", (362, 576)), ("RANGE KM", (498, 576))], [("kW", (208, 386), 14), ("km/h", (480, 386), 14)]),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


def power_cells(number):
    """Both halves of the scale are alike, but below zero the helper lights half as many steps, so each takes two cells there."""
    return (2 * number, 2 * number + 1) if number < STEPS_BELOW else (CELLS_BELOW + number - STEPS_BELOW,)


class Yellow(LitBench):
    name, title, fonts, themes, wheels = "yellow", "YELLOW DIAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    stretch, lamps_reach, label_size = 108, 1.35, 13
    dials = f"speed 0 {MOST_SPEED} {2 * HALF}"
    limit_to_the_end = True
    front, quiet, mark, behind_chosen = "#f3f4f4", "#a6abaf", AMBER, "#00000060"
    sidebar_trim, tile_view = "satin", (560, 52, 480)
    full = Layout("full", FULL, WHEELS.places(Speed=((1402, 300), "speed"), SpeedLimit=((1176, 300), "limit"), Battery=((1434, 388), "battery"), RangeCounter=((1446, 470), "value"), PowerCounter=((416, 300), "power"), Outside=((1464, 187), "value"), TireCounter=((1162, 470), "value"), Clock=((452, 187), "value"), Odometer=((176, 470), "value"), TripCounter=((432, 470), "value")),
                  {name: (first + at * 70, 108) for first, names in ((162, LOW), (1228, HIGH)) for at, name in enumerate(names)}, 21, {"left": (92, 108), "right": (1508, 108)}, 24, (1128, 252, 96, 96), (851, 344, 84, 80), ((226, 296), 100), (128, 296),
                  {"SpeedNeedle": ((800, 292), ASIDE - HALF)}, one_gear=True, warnings={"snow": (442, 108), "battery": (512, 108), "tire": (1088, 108), "cup": (1158, 108)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((480, 433), "panel_speed"), SpeedLimit=((350, 433), "panel_limit"), Battery=((500, 494), "panel_battery"), RangeCounter=((498, 548), "value"), Clock=((236, 357), "value"), PowerCounter=((208, 433), "panel_power"), Outside=((518, 357), "value"), TireCounter=((362, 548), "value"), TripCounter=((146, 548), "value")),
                   {name: (x, 94 + at * 42) for x, names in ((34, LOW), (542, HIGH)) for at, name in enumerate(names)}, 17, {"left": (40, 42), "right": (536, 42)}, 23, (313, 396, 74, 74), (317, 196, 48, 46), ((110, 430), 70), (52, 426),
                   {"SpeedNeedle": ((288, 168), ASIDE - HALF)}, one_gear=True, warnings={"snow": (34, 262), "battery": (34, 304), "tire": (542, 262), "cup": (542, 304)}, warning_radius=17)

    def materials(self, theme):
        return {"hide": kind("#17181a", 0, .55, .2), "garnet": kind("#4e0605", 0, .22, .5), "tube": kind("#4a4d50", 1, .34, grain=2, amount=.08), "lip": kind("#9a9ea2", 1, .22), "night blue": kind("#04050d", 0, .30, .10, painted=True), "paper": kind(theme["paper"], .35, .30, .5, painted=True)}

    def forged(self, theme, layout):
        cockpit, full = COCKPITS[layout.name], layout.name == "full"
        dial, (outer, edge) = cockpit.dial, cockpit.tube
        (x, y), r = dial.at, dial.radius
        s = self.board_for(theme, layout, self.materials(theme), glows=.5, exposure=(1.5, 1.25))
        s.board("hide", "cells(q*.13)*.9+noise(q*.5)*.3")
        for left, top, wide, high in cockpit.screens:
            s.parts.append((f"screen at {left}", "box", (left - 7, top - 7, wide + 14, high + 14)))
            s.box(left - 7, top - 7, wide + 14, high + 14, -4, 12, "lip", 20, 4)
            s.box(left, top, wide, high, -4, 13, "night blue", 14, 1)
        s.holes.append((x, y, r))
        s.ring(x, y, r, outer, -30, 54 * outer / 280, "tube", 20 * outer / 280)
        s.add(f"torus(vec3(q-{v2(x, y)},p.z-{54 * outer / 280:.1f}),{(r + outer) / 2:.1f},{edge:.1f})", "lip")
        s.ring(x, y, r - 3, r + 3, -30, -6, "lip", 2)
        s.disc(x, y, r, -30, -14, "paper", .3)
        drawn = self.scale(dial, theme)
        s.print(drawn)
        if theme["shines"]:
            s.glow += f'<g opacity=".62">{drawn}</g>'
        shield = self.shield(dial)
        s.code.append(f"h=U(h,vec2(ext({shield}-{3.5 * r / 206:.2f},p.z,-14.,-4.,2.)*.7,{s.of('lip')}.)); h=U(h,vec2(ext({shield},p.z,-14.,-3.,1.)*.7,{s.of('garnet')}.));")
        s.over += "".join(self.flat(layout, cockpit, theme, full))
        return s

    def shield(self, dial):
        """The distance to the edge of the window that follows the curve of the dial."""
        (x, y), r = dial.at, dial.radius
        (a, b), (c, d) = (point((0, 0), 1, SHIELD_AT + turn) for turn in (0, 90))
        side, near, far = math.radians(SHIELD_HALF), *(share * r for share in SHIELD)
        out, across = (f"dot(q-{v2(x, y)},vec2({one:.4f},{other:.4f}))" for one, other in ((a, b), (c, d)))
        return f"smax(abs(length(q-{v2(x, y)})-{(near + far) / 2:.1f})-{(far - near) / 2:.1f},abs({across})*{math.cos(side):.4f}-({out})*{math.sin(side):.4f},{14 * r / 206:.1f})"

    def scale(self, dial, theme):
        """The yellow face inside a black ring that holds the lines."""
        r, black = dial.radius, theme["on_paper"]
        k, angles = r / 206, lambda count: [dial.angle(at / count) for at in range(count + 1)]
        drawn = circle(*dial.at, r + 1, fill=RING) + circle(*dial.at, r * .895, fill=theme["paper"]) + "".join(circle(*dial.at, r * share, fill="none", stroke=black, stroke_width=1.5 * k) for share in (.50, .525))
        drawn += ticks(dial.at, r * .98, r * .935, angles(48), max(2 * k, 1.5), MARKS) + ticks(dial.at, r * .98, r * .905, angles(24), max(4 * k, 2.4), MARKS)
        drawn += "".join(self.write(text, point(dial.at, r * dial.written_at, dial.angle(share)), dial.size, black) for share, text in dial.marks)
        return drawn + self.write("km/h", (dial.at[0], dial.at[1] - r * .34), max(17 * k, 12), black, 600, 100)

    def flat(self, layout, cockpit, theme, full):
        """What lies behind the glass of the screens: names, units and the dark cells."""
        small, grey = 18 if full else 14, theme["label"]
        for text, at in cockpit.words:
            yield self.label(text, at, grey)
        for name, text in {"Battery": "%", "Outside": "\u00b0C"}.items():
            x, y, wide, tall = layout.counters[name][1]
            yield self.write(text, (x + wide + 4, y + tall * .58), small, grey, anchor="start")
        for text, at, size in cockpit.units:
            yield self.write(text, at, size, grey)
        for (left, top, wide, high), name in zip(cockpit.screens, ("POWER", "SPEED")):
            yield self.tag(left, top, name, 1 if full else .76)
            yield rect(left + 16, cockpit.line, wide - 32, 1.6, fill=LINE)
        yield from (self.power_cell(cockpit, number, theme["off"]) for number in range(CELLS))
        left, top, wide, high = cockpit.battery
        yield rect(left, top, wide, high, fill=theme["off"], rx=2) + icon("battery", (left - small, top + high / 2), small * 1.1, grey, 3.4)
        for share, text in ((0, "0"), (.5, "\u00bd"), (1, "1")):
            yield self.write(text, (left + wide * (.02 + .96 * share), top + high + small * .9), small * .78, grey)
        left, top, wide, high = cockpit.power
        for share, text in ((0, 80), (.25, 20), (.5, 0), (.75, 20), (1, 80)):
            yield self.write(text, (left + wide * (.02 + .96 * share), top + high + small * .9), small * .78, grey)

    def tag(self, left, top, text, k):
        """The yellow tag in the corner of a screen, with its end cut off aslant."""
        return path(f"M{left} {top + 14}a14 14 0 0 1 14 -14h{122 * k}l{-16 * k} {34 * k}H{left}Z", fill=TAG) + self.write(text, (left + 62 * k, top + 18.5 * k), 21 * k, "#15130c", 600, 112)

    def power_cell(self, cockpit, number, colour):
        left, top, wide, high = cockpit.power
        pitch = wide / CELLS
        return rect(round(left + (number + .15) * pitch, 2), top, round(pitch * .7, 2), high, fill=colour)

    def gear(self, letter, width, height, theme, chosen):
        return shining(self.write(letter, (0, height * .03), height * .74, LETTER, 600, 100)) if chosen else ""

    def number(self, sign, width, height, theme, face):
        """Only the large numbers glow, so that the small ones stay sharp."""
        drawn = self.write("\u2212" if sign == "-" else sign, (0, height * .03), height * (1.0 if face == "sign" else 1.12 if height > 40 else .96), theme["sign_ink" if face == "sign" else "digit"], 600, 88)
        return shining(drawn) if theme["shines"] and height > 40 else drawn

    def hands(self, layout, theme):
        """Black at the hub, then a white blade with a red core."""
        night, r = theme["shines"], COCKPITS[layout.name].dial.radius
        k = r / 206
        kinds = {"rod": kind("#101010", 0, .3, .4), "blade": kind("#f4f4f0", 0, .3, .5, more="m.shine=vec3(.80,.78,.70);" if night else ""), "core": kind("#d81c10", 0, .3, .5, more="m.shine=vec3(1.0,.06,.02);" if night else ""), "cap": kind("#141516", 0, .2, .6)}

        def build(s, hub):
            s.rod(hub, 0, -38 * k, 84 * k, 5.5 * k, 3, "rod")
            s.rod(hub, 0, 84 * k, 181 * k, 4.8 * k, 3, "blade")
            s.rod(hub, 0, 90 * k, 158 * k, 2.2 * k, 3 + 4 * k, "core")
            s.disc(*hub, 24 * k, -4, 16 * k, "cap", 8 * k)
        return {"SpeedNeedle": made_hand(f"yellow-{layout.name}-{night}", self.light(theme), round(24 * k) + 5, round(187 * k) + 4, round(43 * k) + 5, kinds, build)}

    def bars(self, layout, theme):
        cockpit, room = COCKPITS[layout.name], ROOM
        dial = cockpit.dial
        k = dial.radius / 206
        left, top, wide, high = cockpit.battery
        ends = [round(left + wide * at / BATTERY_BARS) for at in range(BATTERY_BARS + 1)]
        widest = max(b - a for a, b in zip(ends, ends[1:]))
        piece = lambda name, colour, count: Bars([((ends[at] - room, top - room, widest + 2 * room, high + 2 * room), name) for at in range(count)], {name: shining(rect(room, room, widest, high, fill=colour))})
        places, drawn = [], {}
        for number in range(POWER_STEPS):
            cells = power_cells(number)
            pitch, above = cockpit.power[2] / CELLS, cockpit.power[1]
            first, last = math.floor(cockpit.power[0] + cells[0] * pitch) - room, math.ceil(cockpit.power[0] + (cells[-1] + 1) * pitch) + room
            places.append(((first, above - room, last - first, cockpit.power[3] + 2 * room), f"PowerStep{number}"))
            drawn[f"PowerStep{number}"] = shining(f'<g transform="translate({-first} {room - above})">{"".join(self.power_cell(cockpit, cell, GREEN if number < STEPS_BELOW else AMBER) for cell in cells)}</g>')
        return {"BatteryBar": piece("BatteryBar", AMBER, BATTERY_BARS), "LowBatteryBar": piece("LowBatteryBar", RED, LOW_BARS), "PowerStep": Bars(places, drawn),
                "LimitLine": self.red_scale(dial, (.98, .935), .905, (max(2 * k, 1.5), max(4 * k, 2.4)), theme["hot"], band=(.893, 5 * k))}

    def limit(self, width, height, theme, known):
        r = width / 2 - 4
        ring = circle(0, 0, r - 4, fill="none", stroke=RED if known else "#5d6165", stroke_width=round(r * .16, 1))
        return circle(0, 0, r - 4, fill=theme["sign_paper"]) + (shining(ring) if known else ring)

    def scene_for(self, layout, theme):
        """Two small cars from above, as in the screens of the original: one opens its doors, and arcs stand ahead of the other one."""
        k = 1 if layout.name == "full" else .68
        arc = lambda step, colour: path(f"M{-10 - 3 * step} {-20 - 9 * step}Q0 {-26 - 10 * step} {10 + 3 * step} {-20 - 9 * step}", fill="none", stroke=colour, stroke_width=4.4)
        small = placed(small_car(theme["ink"]), 0, 26, .62)
        return Scene(self.shapes(theme), "".join(arc(step, theme["off"]) for step in range(STEPS)) + small, placed(small_car(theme["ink"]), 0, 0, k), {name: shining(placed(path(way, fill=RED), 0, 0, k)) for name, way in OPEN.items()},
                     [arc(step, SET) for step in range(STEPS)], area=(-46, -92, 92, 160), doors_area=(round(-52 * k), round(-72 * k), round(104 * k), round(144 * k)))


# What stands open on the small car: the lids as red fields, the doors swung away from its sides.
SIDE = {"front": "M{0}25 -19L{0}49 -4L{0}45 5L{0}25 -7V8H{0}15V-19Z", "back": "M{0}25 10L{0}47 25L{0}43 34L{0}25 22V35H{0}15V10Z"}
OPEN = {"left_front": SIDE["front"].format("-"), "hood": "M-20 -54Q0 -64 20 -54Q23 -46 22 -30Q0 -39 -22 -30Q-23 -46 -20 -54Z", "right_front": SIDE["front"].format(""),
        "left_back": SIDE["back"].format("-"), "trunk": "M-20 43Q0 48 20 43L22 54Q20 62 14 65Q0 69 -14 65Q-20 62 -22 54Z", "right_back": SIDE["back"].format("")}


def small_car(colour):
    """A car of no make, 50 wide and 120 long, driving up."""
    body = "M-20 -54Q0 -64 20 -54Q25 -49 25 -36V44Q25 56 18 59Q0 63 -18 59Q-25 56 -25 44V-36Q-25 -49 -20 -54Z"
    glass = "M-19 -24Q0 -33 19 -24L16 -10Q0 -15 -16 -10ZM-15 27Q0 31 15 27L18 40Q0 45 -18 40ZM-22 -15L-18 -6V23L-22 32ZM22 -15L18 -6V23L22 32Z"
    mirrors = "M-25 -19L-31 -16V-12L-25 -13ZM25 -19L31 -16V-12L25 -13Z"
    return path(body + mirrors, fill=colour) + path(glass, fill="#10141c") + path("M-14 -50Q-12 -38 -16 -28M14 -50Q12 -38 16 -28M-16 -4Q0 -8 16 -4M-16 22Q0 25 16 22", fill="none", stroke="#10141c", stroke_width=1.2, opacity=".55")


if __name__ == "__main__":
    Yellow().main(*sys.argv[1:])
