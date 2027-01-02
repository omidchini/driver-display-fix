"""Builds the lit glass look, after Swedish hyper cars, into build/glass/ui: a dome of black glass between two wings, with scales that are etched into the glass and lit from inside, and glowing rods for hands. In each wing one band of glass runs along the edge, and its fields fill with light: battery and distance on the left, temperature and tires on the right."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, ICE, MOST_SPEED, POWERS, SPEEDS, Dial, LitBench, numbered
from drawing import circle, path, placed, rect, shining, ticks
from drawn_look import Layout, moved
from forge import far_hand, kind, v2
from round_window import Scene
from vintage_pictures import point
from wire_car import Camera, drawn_open, drawn_shut

WHEELS = Wheels("glass", {"speed": (40, 64), "panel_speed": (29, 45), "value": (26, 44), "small": (17, 29), "limit": (18, 33), "panel": (18, 31), "panel_limit": (16, 32)},
                between={"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True)
BLUE, LIT, PALE, ORANGE, STEPS = "#43a6ff", "#2680ff", "#d6efff", "#ff8a2a", 7
RED, ON_ICE = "#ff3a22", "#06202c"
THEMES = {
    "Day": dict(ink=PALE, label="#7fb0d2", digit=PALE, digit_speed="#ffffff", sign_paper="#05090e", sign_ink="#ffffff", quiet="#4f7d9c", lamp_off="#565d64", paper="#03070c", paper_glows=0, shines=False),
    "Night": dict(ink=PALE, label="#6a9cc0", digit=PALE, digit_speed="#ffffff", sign_paper="#04070b", sign_ink="#ffffff", quiet="#43708e", lamp_off="#4c5359", paper="#03070c", paper_glows=0, shines=True),
}
# How far speed and power turn to each side, and where the ring around the power ends.
SPEED_TURN, POWER_TURN, RING_TURN = 122, 104, 126
# Where the upper scale of a wing meets the one along the foot, seen from the hub. Its other end points straight up.
CORNER = 135
DEGREES = [((value + 20) / 60, text) for value, text in ((-20, "-20"), (0, "0"), (20, "20"), (40, "40"))]
# How many fields each scale has. Those of the temperature stand for 5 degrees each, and the first of them for -20. The helper counts them from -40.
CHARGE_FIELDS, DEGREE_FIELDS, TIRE_FIELDS, COLDEST_FIELD = 15, 12, 10, 5


@dataclass
class Dome:
    """The hub, the radius, the one of the ring in the middle, and how far below the hub the foot lies."""
    hub: tuple
    radius: int
    middle: int
    foot: int


@dataclass
class Wing:
    """A wing as the left one has it, side -1 is its mirror. One band of glass runs along the edge: the upper scale climbs from the corner below and ends above the hub, the lower one lies along the foot.
    The middle, half the size, the radius of the corners, the hub, how far the frame and the edge lie from it on every side, how far the lower scale goes, and the size of the numbers."""
    middle: tuple
    half: tuple
    corner: int
    hub: tuple
    side: int
    line: int
    edge: int
    foot: int
    size: int

    def spot(self, turn, away):
        """Where a ray from the hub crosses the square around it. Turns count from straight up towards the outer edge."""
        turned = math.radians(turn)
        return point(self.hub, away / max(abs(math.sin(turned)), abs(math.cos(turned))), -self.side * turn)

    def upper(self, share):
        return CORNER * (1 - share)

    def lower(self, share):
        return CORNER + self.foot * (1 - share)

    def glass(self):
        """The whole band, as a path to cut with."""
        (x, y), (across, down), (left, top) = self.middle, self.half, self.hub
        box = lambda x, y, across, down, r: f"M{x - across + r} {y - down}H{x + across - r}A{r} {r} 0 0 1 {x + across} {y - down + r}V{y + down - r}A{r} {r} 0 0 1 {x + across - r} {y + down}H{x - across + r}A{r} {r} 0 0 1 {x - across} {y + down - r}V{y - down + r}A{r} {r} 0 0 1 {x - across + r} {y - down}Z"
        return box(x, y, across - 2, down - 2, self.corner - 2) + box(left, top, self.line + 2, self.line + 2, self.bend)

    @property
    def bend(self):
        """The radius of the frame at its corners."""
        return round(self.line * .15)

    def field(self, turns):
        """A field between two rays, as its box and as a path that only the band cuts."""
        first, last = sorted(turns)
        ways = [first, *(corner for corner in (45, 135, 225) if first < corner < last), last]
        reached = [self.spot(turn, away) for away in (self.line - self.bend * .3, self.edge) for turn in ways]
        (left, top), (right, foot) = (tuple(map(way, zip(*reached))) for way in (min, max))
        left, top = math.floor(left), math.floor(top)
        rays = "M{:.1f} {:.1f}L".format(*self.hub) + "L".join("{:.1f} {:.1f}".format(*self.spot(turn, 2 * self.edge)) for turn in ways) + "Z"
        return (left, top, math.ceil(right) - left, math.ceil(foot) - top), rays


DOMES = {"full": Dome((800, 274), 232, 95, 184), "panel": Dome((288, 176), 154, 72, 124)}
WINGS = {"full": [Wing((800 - side * 444, 338), (294, 228), 58, (800 - side * 510, 338), side, 160, 228, 79, 22) for side in (1, -1)],
         "panel": [Wing((288 - side * 143, 430), (127, 107), 22, (288 - side * 163, 430), side, 75, 107, 55, 15) for side in (1, -1)]}
GAPS, BARS = [((step + .5) / STEPS, str(step + 1)) for step in range(0, STEPS, 2)], [(0, "2"), (.5, "3"), (1, "4")]
# The upper and the lower scale of both wings: how many fields, and the numbers.
SCALES = {1: ((CHARGE_FIELDS, CHARGES), (STEPS, GAPS)), -1: ((DEGREE_FIELDS, DEGREES), (TIRE_FIELDS, BARS))}
# How long a metre of the car over the speed is.
METRE = {"full": 38, "panel": 29}
PANEL_LAMPS = {"fog": (250, 474), "low": (174, 512), "side": (212, 512), "high": (250, 512), "hold": (326, 474), "wheel": (326, 512), "belt": (364, 512), "brake": (402, 512)}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class Glass(LitBench):
    name, title, fonts, themes, wheels = "glass", "LIT GLASS", {"Saira": "saira.ttf"}, THEMES, WHEELS
    weight, limit_to_the_end = 500, True
    front, quiet, mark, behind_chosen = PALE, "#8fb4cc", ORANGE, "#00000060"
    sidebar_trim, tile_view = "alloy", (560, 30, 480)
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED_TURN} power -80 80 {2 * POWER_TURN} battery 0 100 {CORNER} temperature -20 40 -{CORNER}"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 236), "speed"), SpeedLimit=((800, 322), "limit"), PowerCounter=((800, 414), "value"), Battery=((446, 166), "value"), RangeCounter=((446, 246), "value"), Clock=((1154, 166), "value"), TireCounter=((1154, 246), "value"), Odometer=((446, 330), "small"), TripCounter=((1154, 330), "small")),
                  {name: (first + at * 46, 534) for first, names in ((484, LOW), (978, HIGH)) for at, name in enumerate(names)}, 19, {"left": (606, 48), "right": (994, 48)}, 29, (763, 285, 74, 74), (696, 524, 52, 60), ((253, 532), 100), (800, 274),
                  {"SpeedNeedle": ((800, 274), -SPEED_TURN), "PowerNeedle": ((800, 274), -POWER_TURN), "BatteryNeedle": (WINGS["full"][0].hub, -CORNER), "TemperatureNeedle": (WINGS["full"][1].hub, CORNER)},
                  warnings={"battery": (484, 482), "cup": (530, 482), "tire": (1070, 482), "snow": (1116, 482)}, warning_radius=19)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 148), "panel_speed"), SpeedLimit=((288, 206), "panel_limit"), PowerCounter=((288, 271), "panel"), Battery=((226, 356), "panel"), RangeCounter=((226, 409), "panel"), Clock=((350, 356), "panel"), TripCounter=((357, 409), "small")),
                   PANEL_LAMPS, 15, {"left": (48, 46), "right": (528, 46)}, 26, (257, 175, 62, 62), (200, 548, 44, 48), ((82, 521), 100), (288, 176),
                   {"SpeedNeedle": ((288, 176), -SPEED_TURN), "PowerNeedle": ((288, 176), -POWER_TURN), "BatteryNeedle": (WINGS["panel"][0].hub, -CORNER), "TemperatureNeedle": (WINGS["panel"][1].hub, CORNER)},
                   warnings={"battery": (174, 474), "cup": (212, 474), "tire": (364, 474), "snow": (402, 474)}, warning_radius=15)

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
        for wing in WINGS[layout.name]:
            s.print(self.band(theme, wing), shines=True)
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
        for wing in WINGS[layout.name]:
            shape = f"box(q-{v2(*wing.middle)},{v2(*wing.half)},{wing.corner}.)"
            if layout.name == "full":
                self.framed(s, f"smax(box(q-vec2({800 - wing.side * 186}.,48.),vec2(68.,30.),26.),-(length(q-{v2(*dome.hub)})-{dome.radius + 32}.),8.)", 28, 8)
                self.framed(s, f"smax({shape},-(length(q-{v2(*dome.hub)})-{dome.radius + 46}.),18.)", 28, 12)
            else:
                self.framed(s, shape, 28, 8)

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

    def band(self, theme, wing):
        """The frame is one line around the corners. It turns to the edge at both ends, like a tab, and a line through the corner parts the two scales."""
        k, (x, y), out = wing.line / 160, wing.hub, -wing.side
        line, edge, bend = wing.line, wing.edge, wing.bend
        end = lambda turn, away: abs(wing.spot(turn, away)[0] - x)
        last = CORNER + wing.foot
        frame = f"M{x - out * 26 * k:.1f} {y - edge}Q{x - out * 12 * k:.1f} {y - line} {x + out * 6 * k:.1f} {y - line}H{x + out * (line - bend)}Q{x + out * line} {y - line} {x + out * line} {y - line + bend}V{y + line - bend}Q{x + out * line} {y + line} {x + out * (line - bend)} {y + line}"
        frame += f"H{x - out * end(last, line) * .94:.1f}Q{x - out * (end(last, line) + 9 * k):.1f} {y + line} {x - out * (end(last, edge) + 10 * k):.1f} {y + edge}"
        ray = lambda turn, first, to, wide, **more: path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*wing.spot(turn, first), *wing.spot(turn, to)), stroke=BLUE, stroke_width=wide, **more)
        beam = lambda turn: path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point(wing.hub, 42 * k, -wing.side * turn), *wing.spot(turn, line * (.74 if turn > 154 else .96))), stroke=BLUE, stroke_width=.9, opacity=.34)
        faint = "".join(beam(at * 4.5) for at in range(0, int(last / 4.5) + 1, 1 if k == 1 else 2))
        parted = "".join(ray(climb(at / count), line, edge * 1.5, 1.3, opacity=.5) for (count, _), climb in zip(SCALES[wing.side], (wing.upper, wing.lower)) for at in range(count + 1))
        thick = max(3.6 * k, 2.2)
        on_glass = self.in_band(wing, parted + ray(CORNER, line, edge * 1.5, thick) + self.numbers(wing, theme["ink"]))
        return faint + on_glass + path(frame, fill="none", stroke=BLUE, stroke_width=thick) + circle(x, y, 24 * k, fill="none", stroke=BLUE, stroke_width=max(5 * k, 3))

    def in_band(self, wing, drawn):
        name = f"band{wing.side}-{wing.line}"
        return f'<clipPath id="{name}"><path clip-rule="evenodd" d="{wing.glass()}"/></clipPath><g clip-path="url(#{name})">{drawn}</g>'

    def numbers(self, wing, ink):
        """Each stands in the middle of the field its value belongs to, which lights up around it."""
        field = lambda share, count: (min(int(share * count), count - 1) + .5) / count
        return "".join(self.write(text, wing.spot(climb(field(share, count)), (wing.line + wing.edge) / 2), wing.size, ink) for (count, marks), climb in zip(SCALES[wing.side], (wing.upper, wing.lower)) for share, text in marks)

    def lit_field(self, theme, wing, climb, count, at, colour=LIT, strength=.8):
        """One field of a scale with the part of the numbers that stands on it, as its box and its drawing on the screen."""
        gap = .5 if wing.line > 100 else .8
        low, high = sorted((climb(at / count), climb((at + 1) / count)))
        box, rays = wing.field((low + gap, high - gap))
        cut = f"field{wing.side}-{wing.line}-{round(low * 10)}"
        return box, self.in_band(wing, f'<clipPath id="{cut}"><path d="{rays}"/></clipPath><g clip-path="url(#{cut})">{path(rays, fill=colour, opacity=strength)}{self.numbers(wing, ON_ICE if colour == ICE else theme["ink"])}</g>')

    def bars(self, layout, theme):
        """The fields that fill."""
        dome = DOMES[layout.name]
        r, k = dome.radius, dome.radius / 232
        found = super().bars(layout, theme) | {
            "LimitLine": self.red_scale(Dial(dome.hub, r, SPEEDS, 48, SPEED_TURN, max(27 * k, 20), .778, turned=True), (.965, .92), .895, (2, 4 * k), RED, band=(.975, 5 * k))}
        left, right = WINGS[layout.name]
        for name, (wing, climb, count, first, lit, colour, strength) in {
                "BatteryBar": (left, left.upper, CHARGE_FIELDS, 0, CHARGE_FIELDS, LIT, .8), "LowBatteryBar": (left, left.upper, CHARGE_FIELDS, 0, 3, RED, 1),
                "TemperatureBar": (right, right.upper, DEGREE_FIELDS, COLDEST_FIELD, DEGREE_FIELDS, LIT, .8), "FrostBar": (right, right.upper, DEGREE_FIELDS, COLDEST_FIELD, 5, ICE, 1),
                "TireBar": (right, right.lower, TIRE_FIELDS, 0, TIRE_FIELDS, LIT, .8)}.items():
            fields = [self.lit_field(theme, wing, climb, count, at, colour, strength) for at in range(lit)]
            found[name] = numbered([(box, f"{name}_{at}") for at, (box, _) in enumerate(fields)], {f"{name}_{at}": moved(drawn, (-box[0], -box[1])) for at, (box, drawn) in enumerate(fields)}, 16 if first else lit, *([first] if first else []))
        return found

    def labels(self, layout, theme, full):
        names = {"Battery": "BATTERY %", "RangeCounter": "RANGE KM", "TireCounter": "TIRES BAR", "Clock": "TIME", "Odometer": "TOTAL KM", "TripCounter": "TRIP KM"}
        for name in names.keys() & layout.counters.keys():
            x, y, wide, high = layout.counters[name][1]
            yield self.write(names[name], (x + wide / 2, y + high + 10), 13 if full or name == "TripCounter" else 11.5, theme["label"], 600, 100)
        left, right = WINGS[layout.name]
        x, y = right.hub
        yield self.write("\u00b0C", (x - (30 if full else 16), y + (30 if full else 17)), 17 if full else 12, theme["label"], 600, 100)
        for wing, text in ((left, "GAP"), (right, "TIRES BAR")) if full else ():
            yield self.write(text, (wing.hub[0] - wing.side * 20, wing.hub[1] + wing.line - 20), 14, theme["label"], 600, 100)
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
        line = WINGS[name][0].line
        glowing = lambda colour, shine: kind(colour, 0, .3, .5, more=f"m.shine=vec3({shine});")
        rod = lambda part, inner, outer, half, enamel: far_hand(f"glass-{name}-{part}-{night}", inner, outer, half, light, enamel)
        orange, ice = glowing("#ff7a1a", ".85,.16,.01"), glowing("#dff2ff", ".55,.80,1.0")
        in_a_wing = rod("fan", line * .18, line * .95, 2 + line / 71, orange)
        return {"SpeedNeedle": rod("speed", dome.middle + 8 * k, r * .94, 4 * k + .6, orange), "PowerNeedle": rod("power", dome.middle + 7 * k, r * .66, 3.2 * k + .5, ice), "BatteryNeedle": in_a_wing, "TemperatureNeedle": in_a_wing}

    def scene_for(self, layout, theme):
        """The distance fills the scale in the foot of the left wing. Open doors show on a car in the ring, in place of the speed."""
        (x, y), _ = layout.window
        wing = WINGS[layout.name][0]
        fields = [self.lit_field(theme, wing, wing.lower, STEPS, at) for at in range(STEPS)]
        left, top, right, foot = (way(edge) for way, edge in zip((min, min, max, max), zip(*((a, b, a + wide, b + high) for (a, b, wide, high), _ in fields))))
        room = DOMES[layout.name].middle - 1.5
        camera, line = Camera(36, 13, METRE[layout.name]), 2.6 if layout.name == "full" else 2.1
        glass, lower = circle(0, 0, room, fill=theme["paper"]), lambda drawn: moved(drawn, (0, room * .04))
        return Scene(self.shapes(theme), "", glass + lower(drawn_shut(camera, theme["ink"], theme["paper"], RED, line)), {name: lower(drawn) for name, drawn in drawn_open(camera, theme["paper"], RED, line).items()}, [moved(drawn, (-x, -y)) for _, drawn in fields],
                     area=(left - x, top - y, right - left, foot - top), doors_area=(-room, -room, 2 * room, 2 * room), doors_over_the_speed=True)


if __name__ == "__main__":
    Glass().main(*sys.argv[1:])
