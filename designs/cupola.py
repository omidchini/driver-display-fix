"""Builds the cupola look, after an American car of 1949, into build/cupola/ui: half a ring of large numbers and of lit blocks around a dome of polished chrome that holds the speed, in dark red lacquer."""
import itertools
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, FREEZING, MOST_SPEED, POWERS, SPEEDS, Bench, Dial
from drawing import circle, path, rect, shining, ticks
from drawn_look import Bars, Layout
from forge import far_hand, hand, kind, v2
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point

WHEELS = Wheels("cupola", {"speed": (44, 74), "panel_speed": (30, 50), "value": (23, 37), "small": (19, 31), "mini": (14, 23), "limit": (18, 34), "panel_limit": (15, 31)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
AMBER, SWEEP = "#ffb640", 90
STEPS, BEAD = 7, 26
DOOR_PLACES = {name: ((at % 3 - 1) * 52, (at // 3 - .5) * 30) for at, name in enumerate(DOORS)}
# The blocks between the numbers and the dome, one for every 5 km/h: their edges, seen from the hub, and the gap between two of them in degrees.
BLOCKS, GAP = (201, 237), .30
THEMES = {
    "Day": dict(paper="#efe6cc", ink="#1a1612", label="#f6ead0", light="#f6ecd2", block="#f1ead6", digit="#f2ead6", digit_tenth="#8a1d10", drum="#17181a", drum_tenth="#efe6cc", sign_paper="#f6f0df", sign_ink="#1b1712", quiet="#a39a88", lamp_off="#7d7464", bead_off="#3a342b", lacquer="#6d1f22", paper_glows=0, shines=False),
    "Night": dict(paper="#e0b868", ink="#150e06", label="#ecd9ae", light="#ffdc96", block="#ffcf7a", digit="#f2dcae", digit_tenth="#8a1d10", drum="#141212", drum_tenth="#e6d2a4", sign_paper="#eadcb8", sign_ink="#1b1712", quiet="#98886a", lamp_off="#6d6351", bead_off="#332b20", lacquer="#4a1316", paper_glows=.42, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


@dataclass
class Arch:
    """The half dial of the speed: its hub, its radius, how far its foot lies below the hub, and the dome in it as its middle, its radius and its height. Then how wide the chrome around the speed is."""
    hub: tuple
    radius: int
    foot: int
    dome: tuple
    dome_radius: int
    dome_high: int
    plate: tuple

    def angle(self, speed):
        return -SWEEP + 2 * SWEEP * speed / MOST_SPEED

    def dome_at(self, away):
        """How high the dome stands so far from its middle, and the ball it is a piece of."""
        ball = (self.dome_radius ** 2 + self.dome_high ** 2) / (2 * self.dome_high)
        return ball, self.dome_high - ball + math.sqrt(ball ** 2 - away ** 2)


ARCHES = {"full": Arch((800, 402), 362, 34, (800, 418), 168, 84, (222, 94)), "panel": Arch((288, 268), 238, 24, (288, 280), 120, 60, (148, 62))}
SIDES = {"full": ((258, 248), 134), "panel": ((98, 402), 77)}
CLOCK, THERMOMETER, SMALL = (82, 90), (1518, 90), 56
STRIPS = {"full": (28, 500, 1544, 84, 41), "panel": (10, 490, 556, 102, 26)}


class Cupola(Bench):
    name, title, fonts, themes, wheels = "cupola", "CHROME DOME", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, label_size = "Josefin", 700, 14
    dials = f"speed 0 {MOST_SPEED} {2 * SWEEP} power -80 80 260 battery 0 100 260 temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#f6ead0", "#dcc8a0", AMBER, "#00000058"
    sidebar_trim, tile_view, limit_to_the_end = "chrome", (420, 10, 760), True
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 378), "speed"), SpeedLimit=((800, 292), "limit"), PowerCounter=((258, 321), "value"), Battery=((1342, 321), "value"), TripCounter=((88, 400), "small"), RangeCounter=((1512, 400), "small"), Odometer=((800, 466), "small")),
                  {name: (800 + side * (190 + at * 62), 542) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 23, {"left": (466, 82), "right": (1134, 82)}, 26, (762, 254, 76, 76), (688, 510, 56, 64), ((1452, 542), 100), (148, 542),
                  {"SpeedNeedle": (ARCHES["full"].hub, -SWEEP), "PowerNeedle": ((258, 248), -130), "BatteryNeedle": ((1342, 248), -130), "TemperatureNeedle": (THERMOMETER, -130), "HourHand": (CLOCK, 0), "MinuteHand": (CLOCK, 0)},
                  warnings={"cup": (288, 542), "battery": (346, 542), "snow": (1254, 542), "tire": (1312, 542)}, warning_radius=23)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 258), "panel_speed"), SpeedLimit=((288, 193), "panel_limit"), PowerCounter=((98, 454), "mini"), Battery=((478, 454), "mini"), TripCounter=((288, 334), "small"), Outside=((50, 36), "small"), RangeCounter=((526, 36), "small")),
                   {name: (204 + at * 56, y) for y, names in ((519, LOW), (563, HIGH)) for at, name in enumerate(names)}, 18, {"left": (188, 462), "right": (388, 462)}, 17, (257, 162, 62, 62), (200, 383, 44, 50), ((479, 541), 80), (97, 541),
                   {"SpeedNeedle": (ARCHES["panel"].hub, -SWEEP), "PowerNeedle": ((98, 402), -130), "BatteryNeedle": ((478, 402), -130)},
                   warnings={"cup": (228, 462), "battery": (268, 462), "snow": (308, 462), "tire": (348, 462)}, warning_radius=17)

    def materials(self, theme):
        return {"lacquer": kind(theme["lacquer"], 0, .12, 1, painted=True), "band": kind("#141416" if theme["shines"] else "#17181a", 0, .22, .6, painted=True), "dome": kind("#e6e8ea", 1, .21)}

    def forged(self, theme, layout):
        full, arch = layout.name == "full", ARCHES[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.3))
        s.board("lacquer", "cloud(q*.01)*2.")
        if full:
            # A round bar of chrome with grooves runs into the counter for all kilometres.
            s.box(-40, 453, 1680, 26, 0, 16, "chrome", 12, 10)
            for side, at in itertools.product((-1, 1), range(6)):
                s.box(800 + side * (176 + at * 24) - 1.5, 451, 3, 30, 0, 17, "band", 1, .5)
        self.half_dial(s, theme, arch, layout)
        (x, y), r = SIDES[layout.name]
        for hub, title, labels, minor, red in (((x, y), "POWER KW", POWERS, 32, ()), ((layout.size[0] - x, y), "BATTERY %", CHARGES, 20, (0, .15))):
            s.sink(Dial(hub, r, labels, minor, size=26 if full else 17, written_at=.70, title=(title if full else title.split()[-1], -.30), red=red), theme, self.write, "chrome", 16 if full else 9, 26 if full else 20)
        if full:
            s.sink(Dial(CLOCK, SMALL, HOURS, 60, sweep=180, size=18, written_at=.66), theme, self.write, "chrome", 10, 18)
            s.sink(Dial(THERMOMETER, SMALL, DEGREES[::2], 12, size=17, written_at=.60, title=("\u00b0C", .46), blue=FREEZING), theme, self.write, "chrome", 10, 18)
            s.box(648, 444, 304, 44, 0, 22, "chrome", 12, 5)
            s.box(655, 451, 290, 30, 0, 23, "band", 7, 1)
        for places, radius in layout.lamp_groups():
            for x, y in places.values():
                if places is layout.turns or not full and places is layout.warnings:
                    s.round_hole(x, y, radius, "chrome", 4 if full else 3)
        on_dome = arch.dome_high + 8
        self.counter_windows(s, layout, "chrome", 3 if full else 2.4, lambda name: on_dome - 3 if name == "Speed" else 20 if name == "Odometer" else 0)
        left, top, wide, high, corner = STRIPS[layout.name]
        s.box(left, top, wide, high, 0, 20, "chrome", corner, 7)
        s.box(left + 9, top + 9, wide - 18, high - 18, 0, 22, "band", corner - 9, 1)
        if not full:
            left, top, wide, high = layout.gears
            s.box(left - 9, top - 3, 4 * wide + 18, high + 6, 0, 15, "chrome", 12, 5)
            s.box(left - 4, top + 2, 4 * wide + 8, high - 4, 0, 16, "band", 8, 1)
        self.writing(s, theme, layout, full)
        return s

    def half_dial(self, s, theme, arch, layout):
        """A black band with the numbers, a ring of light blocks inside them, light paper in it, and the dome that stands on its foot."""
        (x, y), r, foot, k = arch.hub, arch.radius, arch.hub[1] + arch.foot, arch.radius / ARCHES["full"].radius
        half = lambda size: f"smax(length(q-{v2(x, y)})-{size:.1f},q.y-{foot:.1f},2.)"
        s.code.append(f"h=U(h,vec2(ext({half(r + 20 * k)},p.z,0.,34.,9.),{s.of('chrome')}.));")
        s.code.append(f"h.x=max(h.x,-ext({half(r)},p.z,4.,200.,1.));")
        s.code.append(f"h=U(h,vec2(ext({half(r + 1)},p.z,-4.,6.,.5),{s.of('paper')}.));")
        across = lambda size, **more: path(f"M{x - size:.1f} {foot}V{y}A{size:.1f} {size:.1f} 0 0 1 {x + size:.1f} {y}V{foot}Z", **more)
        s.print(across(r, fill="#131316"))
        s.lit_paper(across((BLOCKS[0] - 4) * k, fill=theme["paper"]), theme)
        s.print("".join(self.block(arch, speed, theme["block"]) for speed in range(0, MOST_SPEED, 5)), shines=True)
        s.print("".join(self.write(speed, point(arch.hub, 292 * k, arch.angle(speed)), max(40 * k, 25), theme["light"], stretch=78) for _, speed in SPEEDS), shines=True)
        s.print(ticks(arch.hub, r - 7 * k, r - 19 * k, [arch.angle(speed) for speed in range(0, MOST_SPEED + 1, 5)], max(1.8 * k, 1.5), theme["light"]) + ticks(arch.hub, r - 7 * k, r - 26 * k, [arch.angle(speed) for speed in range(0, MOST_SPEED + 1, 20)], max(3.6 * k, 2.6), theme["light"]), shines=True)
        ball, _ = arch.dome_at(0)
        s.code.append(f"h=U(h,vec2(smax(length(vec3(q-{v2(*arch.dome)},p.z-({arch.dome_high - ball:.2f})))-{ball:.2f},max(-p.z,q.y-{foot:.1f}),2.)*.9,{s.of('dome', arch.dome)}.));")
        u, v, w, h = layout.counters["Speed"][1]
        wide, high = arch.plate
        s.box(u + w / 2 - wide / 2, v + h / 2 - high / 2, wide, high, 0, arch.dome_high + 8, "chrome", 20 * k, 7 * k)
        left, top, size, _ = layout.limit
        at = left + size / 2, top + size / 2
        s.round_hole(*at, size / 2 - 1, "chrome", 5 * k, arch.dome_at(math.dist(at, arch.dome) - size * .35)[1])

    def block(self, arch, speed, colour, hub=None):
        k, turns = arch.radius / ARCHES["full"].radius, (arch.angle(speed) + GAP, arch.angle(speed + 5) - GAP)
        corners = [point(hub or arch.hub, reach * k, turn) for reach, order in zip(BLOCKS, (1, -1)) for turn in turns[::order]]
        return path("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z", fill=colour)

    def writing(self, s, theme, layout, full):
        label = lambda text, at, size=0: self.label(text, at, theme["label"], size)
        arch = ARCHES[layout.name]
        s.over += self.write("KM / H", (arch.hub[0], arch.dome[1] - arch.dome_radius - (15 if full else 9)), 19 if full else 13, theme["ink"])
        for name, text in {"TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C"}.items():
            if name in layout.counters:
                x, y, w, h = layout.counters[name][1]
                middle = {"Outside": 56, "RangeCounter": 520}.get(name, x + w / 2) if not full else x + w / 2
                s.over += label(text, (middle, y + h + (17 if full else 15)), 14 if full else 12.5)
        if full:
            s.over += label("TOTAL", (694, 467)) + label("KM", (906, 467))

    def bars(self, layout, theme):
        """From where the car is too fast the blocks are red, and a ruby shines there in the chrome of the ring. The chrome around the speed gets a red light once it is too fast."""
        arch = ARCHES[layout.name]
        k = arch.radius / ARCHES["full"].radius
        places, drawn = [], {}
        for value in LIMIT_LINES:
            # The highest one takes along everything above it.
            red = range(value, MOST_SPEED if value == LIMIT_LINES[-1] else value + 5, 5)
            seen = [point(arch.hub, reach * k, arch.angle(speed)) for reach in (BLOCKS[0] - 6, BLOCKS[1] + 6) for speed in (*red, red[-1] + 5)]
            left, top = (math.floor(min(side)) - 2 for side in zip(*seen))
            right, foot = (math.ceil(max(side)) + 2 for side in zip(*seen))
            places.append(((left, top, right - left, foot - top), f"limit_{value}"))
            drawn[f"limit_{value}"] = shining("".join(self.block(arch, speed, "#e3260f", (arch.hub[0] - left, arch.hub[1] - top)) for speed in red))
        x, y, w, h = layout.counters["Speed"][1]
        edge = round(13 * k)
        rim = rect(edge * .55, edge * .55, w + .9 * edge, h + .9 * edge, fill="none", stroke="#ff2a18", stroke_width=round(4.4 * k, 1), rx=8 * k)
        return {"LimitLine": Bars(places, drawn), "TooFastSign": Bars([((x - edge, y - edge, w + 2 * edge, h + 2 * edge), "too_fast")], {"too_fast": shining(rim)})}

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, height * .04), min(width, height) * (.84 if chosen else .70), AMBER if chosen else theme["quiet"])
        return shining(drawn) if chosen else drawn

    def hands(self, layout, theme):
        light, night, arch, name = self.light(theme), theme["shines"], ARCHES[layout.name], layout.name
        k, r = arch.radius / ARCHES["full"].radius, SIDES[layout.name][1]
        enamel = kind("#f03a1e", 0, .35, .4, more="m.shine=vec3(1.0,.07,.025);" if night else "")
        red = lambda part, length, wide, hub, tail=.15: hand(f"cupola-{name}-{part}-{night}", length, wide, hub, light, "#d8351c" if night else "#c22a16", "chrome", .8 if night else None, tail, .35)
        found = {"SpeedNeedle": far_hand(f"cupola-{name}-speed-{night}", arch.dome_radius - 4, arch.radius - 24 * k, max(2.8, 4.2 * k), light, enamel)}
        found |= dict.fromkeys(("PowerNeedle", "BatteryNeedle"), red("side", r * .90, r * .062, r * .11))
        if name == "full":
            found |= {"HourHand": red("hour", 31, 5.6, 6.5, .12), "MinuteHand": red("minute", 47, 4.4, 6.5, .12), "TemperatureNeedle": red("outside", 47, 4.4, 6.5)}
        return found

    def scene(self, theme):
        sign = lambda name, colour: self.write(DOORS[name], (DOOR_PLACES[name][0], DOOR_PLACES[name][1] + 2), 26, colour)
        bead = lambda step, colour: circle((step - 3) * BEAD, 0, 10.5, fill=colour)
        spot = lambda step: circle((step - 3) * BEAD - 3, -3.5, 3, fill="#fff3d0", opacity=.75)
        return Scene(self.shapes(theme), "".join(bead(step, theme["bead_off"]) for step in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in DOORS), {name: shining(sign(name, "#ff5a3c")) for name in DOORS},
                     [shining(bead(step, AMBER) + spot(step)) for step in range(STEPS)], area=(-94, -34, 188, 68))


if __name__ == "__main__":
    Cupola().main(*sys.argv[1:])
