"""Builds the lit glass look, after Swedish hyper cars, into build/glass/ui: a dome of black glass between two wings, with scales that are etched into the glass and lit from inside, and glowing rods for hands. The fields beside the scales for battery and temperature fill with light."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DOORS, MOST_SPEED, POWERS, SPEEDS, LitBench, door_places, numbered
from drawing import circle, path, placed, rect, shining, ticks
from drawn_look import Layout
from forge import far_hand, kind, stops, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("glass", {"speed": (42, 66), "panel_speed": (29, 45), "value": (26, 44), "small": (17, 29), "limit": (13, 25), "panel": (17, 29), "panel_limit": (9, 18)},
                between={"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True)
BLUE, LIT, PALE, ORANGE, STEPS = "#43a6ff", "#2680ff", "#d6efff", "#ff8a2a", 7
RED = "#ff3a22"
THEMES = {
    "Day": dict(ink=PALE, label="#7fb0d2", digit=PALE, digit_speed="#ffffff", sign_paper="#05090e", sign_ink="#ffffff", quiet="#4f7d9c", lamp_off="#565d64", off="#182734", paper="#03070c", paper_glows=0, shines=False),
    "Night": dict(ink=PALE, label="#6a9cc0", digit=PALE, digit_speed="#ffffff", sign_paper="#04070b", sign_ink="#ffffff", quiet="#43708e", lamp_off="#4c5359", off="#14212c", paper="#03070c", paper_glows=0, shines=True),
}
# How far speed and power turn to each side, and where the ring around the power ends.
SPEED_TURN, POWER_TURN, RING_TURN = 122, 104, 126
# A scale in a wing begins so far from its end, which points straight up.
FAN = 112
DEGREES = [((value + 20) / 60, text) for value, text in ((-20, "-20"), (0, "0"), (20, "20"), (40, "40"))]
# The fields of the temperature stand for 5 degrees each, and the first of them for -20. The helper counts them from -40.
FIELDS, COLDEST_FIELD = {"BatteryBar": 15, "TemperatureBar": 12}, 5
LOWEST_FIELDS = 2


@dataclass
class Dome:
    """The hub, the radius, the one of the ring in the middle, and how far below the hub the foot lies."""
    hub: tuple
    radius: int
    middle: int
    foot: int


@dataclass
class Fan:
    """A scale that follows a frame with one corner. side is 1 for the left wing. The frame and the outer edge of its fields lie so far from the hub."""
    at: tuple
    side: int
    line: int
    edge: int
    marks: list
    size: int

    def angle(self, share):
        return -self.side * FAN * (1 - share)

    def spot(self, share, away):
        """Where the line for a value crosses the square around the hub."""
        turned = math.radians(self.angle(share))
        return point(self.at, away / max(abs(math.sin(turned)), abs(math.cos(turned))), self.angle(share))

    def line_at(self, share, first, last, wide, colour, **more):
        return path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*self.spot(share, first), *self.spot(share, last)), stroke=colour, stroke_width=wide, **more)

    def field(self, low, high):
        """The piece of the band between two values. The corner of the frame belongs to it if it lies between them."""
        corner = 1 - 45 / FAN
        shares = [low, *([corner] if low < corner < high else []), high]
        return [self.spot(share, self.line + 3) for share in shares] + [self.spot(share, self.edge) for share in reversed(shares)]


DOMES = {"full": Dome((800, 274), 232, 84, 184), "panel": Dome((288, 176), 154, 60, 124)}
FANS = {"full": {"BatteryBar": Fan((326, 352), 1, 142, 188, CHARGES, 21), "TemperatureBar": Fan((1274, 352), -1, 142, 188, DEGREES, 21)},
        "panel": {"BatteryBar": Fan((130, 435), 1, 54, 74, CHARGES[::2], 15), "TemperatureBar": Fan((446, 435), -1, 54, 74, DEGREES, 15)}}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class Glass(LitBench):
    name, title, fonts, themes, wheels = "glass", "LIT GLASS", {"Saira": "saira.ttf"}, THEMES, WHEELS
    weight = 500
    front, quiet, mark, behind_chosen = PALE, "#8fb4cc", ORANGE, "#00000060"
    sidebar_trim, tile_view = "alloy", (560, 30, 480)
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED_TURN} power -80 80 {2 * POWER_TURN} battery 0 100 {FAN} temperature -20 40 -{FAN}"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 256), "speed"), SpeedLimit=((800, 319), "limit"), PowerCounter=((800, 392), "value"), Battery=((446, 190), "value"), RangeCounter=((446, 262), "small"), Outside=((1154, 200), "value"), Clock=((1154, 300), "small"), Odometer=((446, 358), "small"), TripCounter=((1154, 400), "small")),
                  {name: (first + at * 52, 552) for first, names in ((416, LOW), (1028, HIGH)) for at, name in enumerate(names)}, 20, {"left": (236, 446), "right": (1364, 446)}, 21, (774, 293, 52, 52), (688, 524, 56, 62), ((800, 426), 60), (470, 446),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 274), -SPEED_TURN)), "PowerNeedle": ((800, 274), -POWER_TURN), "BatteryNeedle": ((326, 352), -FAN), "TemperatureNeedle": ((1274, 352), FAN)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 163), "panel_speed"), SpeedLimit=((288, 206), "panel_limit"), PowerCounter=((288, 257), "panel"), Battery=((226, 396), "panel"), RangeCounter=((62, 42), "panel"), Outside=((350, 396), "panel"), Clock=((514, 42), "panel"), TripCounter=((490, 556), "panel")),
                   {name: (288 + side * (32 + at * 64), 515) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 17, {"left": (44, 262), "right": (532, 262)}, 19, (269, 187, 38, 38), (196, 537, 46, 60), ((288, 276), 42), (88, 568),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 176), -SPEED_TURN)), "PowerNeedle": ((288, 176), -POWER_TURN), "BatteryNeedle": ((130, 435), -FAN), "TemperatureNeedle": ((446, 435), FAN)})

    def materials(self, theme):
        return {"alloy": kind("#c7cacd", 1, .20), "hide": kind("#17181b", 0, .55, .2), "paper": kind(theme["paper"], 0, .50, .06, painted=True), "ice": kind("#9fd4ff", 0, .3, .6, more="m.shine=vec3(.18,.50,1.1);")}

    def write(self, text, at, size, colour, weight=0, stretch=0, turned=0, anchor="middle"):
        """All writing leans a little."""
        return placed(f'<g transform="skewX(-7)">{super().write(text, (0, 0), size, colour, weight, stretch, 0, anchor)}</g>', *at, 1, turned)

    def forged(self, theme, layout):
        s = self.board_for(theme, layout, self.materials(theme), glows=1.1, exposure=(1.55, 1.25))
        s.board("hide", "noise(q*.5)*.6+cloud(q*.05)*1.5")
        self.wings(s, layout)
        self.dome(s, theme, DOMES[layout.name])
        for fan in FANS[layout.name].values():
            s.print(self.fan(theme, fan), shines=True)
        left, top, wide, high = layout.gears
        s.box(left - 18, top + 2, 4 * wide + 36, high - 4, 0, 36, "alloy", high / 2 - 3, 9)
        s.box(left - 10, top + 10, 4 * wide + 20, high - 20, 0, 37, "cell", high / 2 - 11, 1)
        s.over += "".join(self.labels(layout, theme, layout.name == "full"))
        return s

    def framed(self, s, shape, high, wide):
        """Black glass in a frame of polished metal, the same around the dome and the wings."""
        s.code.append(f"{{ float d={shape}; h=U(h,vec2(ext(d-{wide}.,p.z,-10.,{high}.,{wide * .58:.1f})*.7,{s.of('alloy')}.)); h=U(h,vec2(ext(d,p.z,-10.,{high + 2}.,1.)*.7,{s.of('paper')}.)); }}")

    def wings(self, s, layout):
        """On the wide screen they reach below the dome, like two arms."""
        dome = DOMES[layout.name]
        for side in (-1, 1):
            if layout.name == "full":
                self.framed(s, f"smax(box(vec2((q.x-{800 + side * 410}.)*{side}.-8.,q.y-302.),vec2(320.,192.),88.),-(length(q-{v2(*dome.hub)})-{dome.radius + 46}.),18.)", 28, 12)
            else:
                self.framed(s, f"box(q-vec2({288 + side * 138}.,408.),vec2(125.,76.),22.)", 28, 8)

    def dome(self, s, theme, dome):
        (x, y), r = dome.hub, dome.radius
        k = r / 232
        s.parts.append(("dome", "circle", (x, y, r + round(12 * k))))
        shape = f"smax(length(q-{v2(x, y)})-{r}.,q.y-{y + dome.foot}.,{26 * k:.1f})"
        self.framed(s, shape, 38, round(12 * k))
        s.code.append(f"{{ float d={shape}; h=U(h,vec2(ext(max(d+.5,-d-{4.5 * k:.1f}),p.z,-10.,42.,1.5)*.7,{s.of('ice')}.)); }}")
        s.print(f'<clipPath id="dome">{rect(0, 0, s.size[0], y + dome.foot - 4)}</clipPath><g clip-path="url(#dome)">{self.etched(theme, dome)}</g>', shines=True)
        s.ring(x, y, dome.middle, dome.middle + 6 * k, 38, 46, "ice", 2.5)

    def etched(self, theme, dome):
        """Rings, rays and both scales: the speed outside, the power inside. The inner ring ends with its scale, so that the foot stays free."""
        hub, r, ink = dome.hub, dome.radius, theme["ink"]
        k = r / 232
        speed, power = (lambda share: SPEED_TURN * (2 * share - 1)), (lambda share: POWER_TURN * (2 * share - 1))
        between, inner = r * .69, dome.middle + 8 * k
        arc = lambda at, wide: path("M{:.1f} {:.1f}A{r:.1f} {r:.1f} 0 1 1 {:.1f} {:.1f}".format(*point(hub, at, -RING_TURN), *point(hub, at, RING_TURN), r=at), fill="none", stroke=BLUE, stroke_width=wide)
        drawn = circle(*hub, round(r * .975, 1), fill="none", stroke=BLUE, stroke_width=1.5) + arc(between + 7 * k, 1.5) + arc(between, 4 * k)
        drawn += ticks(hub, r * .965, r * .92, [speed(at / 48) for at in range(49)], 2, BLUE) + ticks(hub, r * .965, r * .895, [speed(share) for share, _ in SPEEDS], 4 * k, ink)
        drawn += ticks(hub, between - 5 * k, between - 13 * k, [power(at / 32) for at in range(33)], 1.6, BLUE) + ticks(hub, between - 5 * k, between - 19 * k, [power(share) for share, _ in POWERS], 3.2 * k, ink)
        drawn += "".join(self.write(text, point(hub, r * .778, speed(share)), max(27 * k, 20), ink, turned=speed(share)) for share, text in SPEEDS)
        drawn += "".join(self.write(text, point(hub, (between + inner) / 2 - 6 * k, power(share)), max(21 * k, 16), BLUE, 600, turned=power(share)) for share, text in POWERS)
        rays = (point(hub, between, at) + point(hub, inner, at + 24) for at in range(-RING_TURN, RING_TURN - 18, 6))
        return drawn + "".join(path(f"M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}", stroke=BLUE, stroke_width=.9, opacity=.42) for a, b, c, d in rays)

    def fan(self, theme, fan):
        """Rays run from a ring to the frame, and the numbers stand beyond the fields."""
        (x, y), line, k = fan.at, fan.line, fan.line / 142
        round_ = 22 * k
        drawn = path(f"M{x - fan.side * line} {fan.spot(0, line)[1] + 6 * k:.1f}V{y - line + round_:.1f}Q{x - fan.side * line} {y - line} {x - fan.side * (line - round_):.1f} {y - line}H{x + fan.side * 30 * k:.1f}", fill="none", stroke=BLUE, stroke_width=max(3.6 * k, 2.2))
        drawn += "".join(fan.line_at(at / 40, 40 * k, line - 6 * k, .9, BLUE, opacity=.34) for at in range(0, 41, 1 if k == 1 else 2))
        drawn += "".join(fan.line_at(at / 12, line, fan.edge - 18 * k, 1.4, BLUE) for at in range(13)) + "".join(fan.line_at(share, line, fan.edge, max(2.6 * k, 1.8), theme["ink"]) for share, _ in fan.marks)
        drawn += "".join(self.write(text, fan.spot(share, fan.edge + fan.size * .8), fan.size, theme["ink"]) for share, text in fan.marks)
        return drawn + circle(x, y, 24 * k, fill="none", stroke=BLUE, stroke_width=max(5 * k, 3))

    def bars(self, layout, theme):
        """The fields that fill. The lowest of each are red: an almost empty battery, and hard frost."""
        found = super().bars(layout, theme)
        for name, fan in FANS[layout.name].items():
            places, drawn = [], {}
            for at in range(FIELDS[name]):
                corners = fan.field(at / FIELDS[name] + .003, (at + 1) / FIELDS[name] - .003)
                left, top = (math.floor(min(corner[way] for corner in corners)) for way in (0, 1))
                right, bottom = (math.ceil(max(corner[way] for corner in corners)) for way in (0, 1))
                drawn[f"{name}_{at + 1}"] = path("M" + "L".join(f"{x - left:.1f} {y - top:.1f}" for x, y in corners) + "Z", fill=RED if at < LOWEST_FIELDS else LIT, opacity=.8)
                places.append(((left, top, right - left, bottom - top), f"{name}_{at + 1}"))
            found[name] = numbered(places, drawn, 15) if name == "BatteryBar" else numbered(places, drawn, 16, COLDEST_FIELD)
        return found

    def labels(self, layout, theme, full):
        names = {"Battery": "BATTERY %", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C", "Clock": "TIME", "Odometer": "TOTAL KM", "TripCounter": "TRIP KM"}
        for name in names.keys() & layout.counters.keys():
            x, y, wide, high = layout.counters[name][1]
            yield self.write(names[name], (x + wide / 2, y + high + 10), 13 if full or name not in ("Battery", "Outside") else 11.5, theme["label"], 600, 100)
        for name, text, size in (("PowerCounter", "kW", 15), ("Speed", "km/h", 15 if full else 12)):
            x, y, wide, high = layout.counters[name][1]
            yield self.write(text, (x + wide + 15, y + high / 2 + 2) if name == "PowerCounter" else (x + wide / 2, y - 4), size if full else 12, theme["label"], 600, 100)

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 2), height * .52, ORANGE if chosen else theme["quiet"], 600)
        return shining(drawn) if chosen else drawn

    def hands(self, layout, theme):
        """None of them reaches the hub: they end at a ring."""
        light, night, dome, name = self.light(theme), theme["shines"], DOMES[layout.name], layout.name
        r, k = dome.radius, dome.radius / 232
        line = FANS[name]["BatteryBar"].line
        glowing = lambda colour, shine: kind(colour, 0, .3, .5, more=f"m.shine=vec3({shine});")
        rod = lambda part, inner, outer, half, enamel: far_hand(f"glass-{name}-{part}-{night}", inner, outer, half, light, enamel)
        orange, ice = glowing("#ff7a1a", ".85,.16,.01"), glowing("#dff2ff", ".55,.80,1.0")
        in_a_wing = rod("fan", line * .205, line * .97, 2 + line / 71, orange)
        return stops(r, light, "#e0301c", "steel") | {"SpeedNeedle": rod("speed", dome.middle + 8 * k, r * .94, 4 * k + .6, orange), "PowerNeedle": rod("power", dome.middle + 7 * k, r * .66, 3.2 * k + .5, ice), "BatteryNeedle": in_a_wing, "TemperatureNeedle": in_a_wing}

    def scene_for(self, layout, theme):
        """The distance is a scale of seven pieces in the foot of the dome, the doors are six letters."""
        full = layout.name == "full"
        edge = lambda at, y: (at - 3.5) * 30 * (1 + (y - 14) / 200)
        piece = lambda at, colour: path(f"M{edge(at, 14) + 3:.1f} 14L{edge(at + 1, 14) - 3:.1f} 14L{edge(at + 1, 34) - 3:.1f} 34L{edge(at, 34) + 3:.1f} 34Z", fill=colour)
        places = door_places(*((60, 46) if full else (108, 72)))
        sign = lambda name, colour: self.write(DOORS[name], places[name], 32 if full else 50, colour, 600)
        return Scene(self.shapes(theme), "".join(piece(at, theme["off"]) for at in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in places), {name: shining(sign(name, "#ff4a30")) for name in places}, [shining(piece(at, ORANGE)) for at in range(STEPS)],
                     area=(-130, 4, 260, 42), doors_area=(-98, -49, 196, 98) if full else (-166, -74, 332, 148))


if __name__ == "__main__":
    Glass().main(*sys.argv[1:])
