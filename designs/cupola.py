"""Builds the cupola look, after an American car of 1949, into build/cupola/ui: half a ring of large numbers around a dome of polished chrome that holds the speed, in dark red lacquer."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, MOST_SPEED, POWERS, SPEEDS, Bench, Dial
from drawing import circle, path, placed, rect, shining, ticks
from drawn_look import Bars, Layout
from forge import far_hand, hand, kind, v2
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point

WHEELS = Wheels("cupola", {"speed": (44, 74), "panel_speed": (30, 50), "value": (23, 37), "small": (19, 31), "mini": (14, 23), "limit": (12, 24), "panel_limit": (9, 18)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
AMBER, RED, SWEEP = "#ffb640", "#ff3b24", 90
STEPS, KEY, BEAD = 7, 47, 41
DOOR_PLACES = {name: ((at - 2.5) * KEY, 0) for at, name in enumerate(DOORS)}
THEMES = {
    "Day": dict(paper="#efe6cc", ink="#1a1612", label="#f6ead0", light="#f6ecd2", fast="#ff8a70", faint="#8a6a34", digit="#f2ead6", digit_tenth="#8a1d10", drum="#17181a", drum_tenth="#efe6cc", sign_paper="#f6f0df", sign_ink="#1b1712", quiet="#a39a88", lamp_off="#7d7464", bead_off="#3a342b", lacquer="#6d1f22", paper_glows=0, shines=False),
    "Night": dict(paper="#e0b868", ink="#150e06", label="#ecd9ae", light="#ffdc96", fast="#ff8a70", faint="#6d4c1c", digit="#f2dcae", digit_tenth="#8a1d10", drum="#141212", drum_tenth="#e6d2a4", sign_paper="#eadcb8", sign_ink="#1b1712", quiet="#98886a", lamp_off="#6d6351", bead_off="#332b20", lacquer="#4a1316", paper_glows=.42, shines=True),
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


ARCHES = {"full": Arch((800, 402), 362, 34, (800, 418), 168, 84, (222, 94)), "panel": Arch((288, 268), 238, 24, (288, 280), 112, 58, (148, 64))}
SIDES = {"full": ((258, 248), 134), "panel": ((98, 402), 77)}
CLOCK, THERMOMETER, SMALL = (82, 90), (1518, 90), 56
STRIPS = {"full": (28, 500, 1544, 84, 41), "panel": (10, 490, 556, 102, 26)}


class Cupola(Bench):
    name, title, fonts, themes, wheels = "cupola", "CHROME DOME", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, label_size = "Josefin", 700, 14
    dials = f"speed 0 {MOST_SPEED} {2 * SWEEP} power -80 80 260 battery 0 100 260 temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#f6ead0", "#dcc8a0", AMBER, "#00000058"
    sidebar_trim, tile_view = "chrome", (420, 10, 760)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 378), "speed"), SpeedLimit=((800, 295), "limit"), PowerCounter=((258, 321), "value"), Battery=((1342, 321), "value"), TripCounter=((88, 400), "small"), RangeCounter=((1512, 400), "small"), Odometer=((800, 466), "small")),
                  {name: (first + at * 56, 542) for first, names in ((408, LOW), (1024, HIGH)) for at, name in enumerate(names)}, 21, {"left": (646, 542), "right": (954, 542)}, 23, (772, 267, 56, 56), (688, 510, 56, 64), ((1378, 542), 100), (222, 542),
                  {"SpeedNeedle": (ARCHES["full"].hub, -SWEEP), "PowerNeedle": ((258, 248), -130), "BatteryNeedle": ((1342, 248), -130), "TemperatureNeedle": (THERMOMETER, -130), "HourHand": (CLOCK, 0), "MinuteHand": (CLOCK, 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 253), "panel_speed"), SpeedLimit=((288, 197), "panel_limit"), PowerCounter=((98, 454), "mini"), Battery=((478, 454), "mini"), TripCounter=((288, 338), "small"), Outside=((50, 36), "small"), RangeCounter=((526, 36), "small")),
                   {name: (288 + side * (34 + at * 66), 517) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 20, {"left": (212, 468), "right": (364, 468)}, 20, (268, 177, 40, 40), (200, 392, 44, 50), ((426, 565), 88), (150, 565),
                   {"SpeedNeedle": (ARCHES["panel"].hub, -SWEEP), "PowerNeedle": ((98, 402), -130), "BatteryNeedle": ((478, 402), -130)})

    def materials(self, theme):
        return {"lacquer": kind(theme["lacquer"], 0, .12, 1, painted=True), "band": kind("#141416" if theme["shines"] else "#17181a", 0, .22, .6, painted=True), "dome": kind("#e6e8ea", .92, .30)}

    def forged(self, theme, layout):
        full, arch = layout.name == "full", ARCHES[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.3))
        s.board("lacquer", "cloud(q*.01)*2.")
        if full:
            # Three lines of chrome run into the counter for all kilometres.
            for y in (454, 466, 478):
                s.box(-20, y - 2.5, 1640, 5, 0, 9, "chrome", 2, 2)
        self.half_dial(s, theme, arch, layout)
        (x, y), r = SIDES[layout.name]
        for hub, title, labels, minor, red in (((x, y), "POWER KW", POWERS, 32, ()), ((layout.size[0] - x, y), "BATTERY %", CHARGES, 20, (0, .15))):
            s.sink(Dial(hub, r, labels, minor, size=26 if full else 17, written_at=.70, title=(title if full else title.split()[-1], -.30), red=red), theme, self.write, "chrome", 16 if full else 9, 26 if full else 20)
        if full:
            s.sink(Dial(CLOCK, SMALL, HOURS, 60, sweep=180, size=18, written_at=.66), theme, self.write, "chrome", 10, 18)
            s.sink(Dial(THERMOMETER, SMALL, DEGREES[::2], 12, size=17, written_at=.60, title=("\u00b0C", .46)), theme, self.write, "chrome", 10, 18)
            s.box(648, 444, 304, 44, 0, 22, "chrome", 12, 5)
            s.box(655, 451, 290, 30, 0, 23, "band", 7, 1)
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
        """A black band with the numbers, light paper inside it, and the dome that stands on its foot."""
        (x, y), r, foot, k = arch.hub, arch.radius, arch.hub[1] + arch.foot, arch.radius / ARCHES["full"].radius
        half = lambda size: f"smax(length(q-{v2(x, y)})-{size:.1f},q.y-{foot:.1f},2.)"
        s.code.append(f"h=U(h,vec2(ext({half(r + 20 * k)},p.z,0.,34.,9.),{s.of('chrome')}.));")
        s.code.append(f"h.x=max(h.x,-ext({half(r)},p.z,4.,200.,1.));")
        s.code.append(f"h=U(h,vec2(ext({half(r + 1)},p.z,-4.,6.,.5),{s.of('paper')}.));")
        across = lambda size, **more: path(f"M{x - size:.1f} {foot}V{y}A{size:.1f} {size:.1f} 0 0 1 {x + size:.1f} {y}V{foot}Z", **more)
        inner = 238 * k
        s.print(across(r, fill="#131316"))
        s.lit_paper(across(inner, fill=theme["paper"]), theme)
        s.print("".join(self.write(speed, point(arch.hub, 295 * k, arch.angle(speed)), max(38 * k, 24), theme["light"] if speed < 140 else theme["fast"], stretch=78) for _, speed in SPEEDS), shines=True)
        s.print(ticks(arch.hub, r - 7 * k, r - 19 * k, [arch.angle(speed) for speed in range(0, MOST_SPEED + 1, 5)], max(1.8 * k, 1.5), theme["light"]) + ticks(arch.hub, r - 7 * k, r - 26 * k, [arch.angle(speed) for speed in range(0, MOST_SPEED + 1, 20)], max(3.6 * k, 2.6), theme["light"]), shines=True)
        s.print(ticks(arch.hub, inner - 5 * k, inner - 15 * k, [arch.angle(speed) for speed in range(0, MOST_SPEED + 1, 10)], max(2 * k, 1.5), theme["faint"]))
        ball, _ = arch.dome_at(0)
        s.code.append(f"h=U(h,vec2(smax(length(vec3(q-{v2(*arch.dome)},p.z-({arch.dome_high - ball:.2f})))-{ball:.2f},max(-p.z,q.y-{foot:.1f}),2.)*.9,{s.of('dome', arch.dome)}.));")
        u, v, w, h = layout.counters["Speed"][1]
        wide, high = arch.plate
        s.box(u + w / 2 - wide / 2, v + h / 2 - high / 2, wide, high, 0, arch.dome_high + 8, "chrome", 20 * k, 7 * k)
        left, top, size, _ = layout.limit
        at = left + size / 2, top + size / 2
        s.round_hole(*at, size / 2 - 1, "chrome", 5 * k, arch.dome_at(math.dist(at, arch.dome) - size * .35)[1])

    def writing(self, s, theme, layout, full):
        label = lambda text, at, size=0: self.label(text, at, theme["label"], size)
        arch = ARCHES[layout.name]
        s.over += self.write("KM / H", (arch.hub[0], arch.dome[1] - arch.dome_radius - (18 if full else 14)), 19 if full else 14, theme["ink"])
        for name, text in {"TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C"}.items():
            if name in layout.counters:
                x, y, w, h = layout.counters[name][1]
                middle = {"Outside": 56, "RangeCounter": 520}.get(name, x + w / 2) if not full else x + w / 2
                s.over += label(text, (middle, y + h + (17 if full else 15)), 14 if full else 12.5)
        if full:
            s.over += label("TOTAL", (694, 467)) + label("KM", (906, 467))

    def bars(self, layout, theme):
        """A ruby in the chrome of the ring shines where the car is too fast, and the chrome around the speed gets a red light once it is."""
        arch = ARCHES[layout.name]
        k = arch.radius / ARCHES["full"].radius
        half, places, drawn = round(15 * k + 1), [], {}
        for value in LIMIT_LINES:
            angle = arch.angle(value)
            x, y = point(arch.hub, arch.radius + 8 * k, angle)
            places.append(((round(x) - half, round(y) - half, 2 * half, 2 * half), f"limit_{value}"))
            ruby = path("M0 11L-8 -7H8Z", fill="#1a0604") + shining(path("M0 8L-5.800 -5.200H5.800Z", fill="#ff2a18")) + path("M-3.400 -3.800H3.400L0 0Z", fill="#ff9a86")
            drawn[f"limit_{value}"] = placed(ruby, half + x - round(x), half + y - round(y), k, angle)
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
        sign = lambda name, colour: self.write(DOORS[name], (DOOR_PLACES[name][0], 2), 27, colour)
        bead = lambda step, colour: circle((step - 3) * BEAD, 0, 13.5, fill=colour)
        spot = lambda step: circle((step - 3) * BEAD - 4, -4.5, 4, fill="#fff3d0", opacity=.75)
        return Scene(self.shapes(theme), "".join(bead(step, theme["bead_off"]) for step in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in DOORS), {name: shining(sign(name, "#ff5a3c")) for name in DOORS},
                     [shining(bead(step, AMBER) + spot(step)) for step in range(STEPS)], area=(-144, -24, 288, 48))


if __name__ == "__main__":
    Cupola().main(*sys.argv[1:])
