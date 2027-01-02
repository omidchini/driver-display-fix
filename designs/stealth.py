"""The look after the panel of a stealth jet with real light: black frames with cut corners, thin lines on dark glass, and two towers that show speed and power."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import FREEZING, HARDEST, HEALTHY, ICE, SOFTEST, TOO_SOFT
from drawing import SHADOW, arc, circle, icon, kilowatts_at, light, linear, path, placed, rect, shining, ticks, type_
from drawn_look import Bars, Column, DrawnLook, Hand, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind
from round_window import Number, Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point
from wire_car import Camera, drawn_ground, drawn_open, drawn_shut

WHEELS = Wheels("stealth", {"speed": (92, 150), "row": (24, 40), "small": (19, 32), "limit": (30, 48), "ring": (26, 43), "panel_large": (72, 118), "panel_little": (15, 26), "panel_sign": (19, 31), "panel_ring": (14, 24)},
                {"SpeedLimit": dict.fromkeys(range(3), "sign"), "TripCounter": {4: "tenth"}}, {"TripCounter": (4, "dot", .4), "Clock": (2, "colon", .4)}, fades=True)
MOST_SPEED, MOST_POWER = 240, 80


@dataclass(frozen=True)
class Tower:
    """Two lines that run together towards the top: where their middle, foot and top are, and how far each is from the middle at the foot and at the top."""
    middle: int
    foot: int
    top: int
    wide: int
    narrow: int

    @property
    def height(self):
        return self.foot - self.top

    @property
    def centre(self):
        return (self.foot + self.top) / 2

    def level(self, share):
        return self.foot - self.height * share

    def half(self, y):
        return self.wide + (self.narrow - self.wide) * (self.foot - y) / self.height

    def mirrored(self, wide):
        return Tower(wide - self.middle, self.foot, self.top, self.wide, self.narrow)


@dataclass(frozen=True)
class Arch:
    """The two curved lines the numbers of the power run between, and the ring that stands in their middle. step is how far apart two units of the scale are."""
    wide: int
    narrow: int
    ring: int
    arrow: int
    numbers: float
    fades: int
    strokes: int

    def half(self, tower, y):
        return self.wide - (self.wide - self.narrow) * (2 * (y - tower.centre) / tower.height) ** 2


SPEED_TOWERS = {"full": Tower(230, 514, 234, 160, 64), "panel": Tower(82, 474, 212, 46, 22)}
POWER_TOWERS = {"full": SPEED_TOWERS["full"].mirrored(FULL[0]), "panel": SPEED_TOWERS["panel"].mirrored(PANEL[0])}
ARCHES = {"full": Arch(38, 23, 62, 20, 23, 26, 16), "panel": Arch(17, 10, 27, 8, 13, 18, 0)}
SPEED_STEPS, POWER_STEPS = 48, 32

flip = lambda corners, wide: tuple((wide - x, y) for x, y in corners[::-1])
WIDE_HALF, WIDE_LAMPS = ((44, 206), (778, 206), (778, 578), (150, 578), (20, 508), (20, 232)), ((226, 172), (300, 62), (680, 28), (620, 172))
PANEL_HALF, PANEL_LAMPS = ((30, 172), (279, 172), (279, 586), (132, 586), (12, 506), (12, 190)), ((8, 146), (46, 62), (182, 24), (160, 146))
MIDDLE = {"full": ((650, 20), (950, 20), (1040, 150), (1012, 318), (588, 318), (560, 150)), "panel": ((170, 16), (406, 16), (442, 78), (424, 256), (152, 256), (134, 78))}
SCREWS = {"full": ((40, 60), (548, 60), (24, 580)), "panel": ((26, 48), (26, 574))}

# The sights beside the speed: at which height, from where to where on the left, and half their height.
SIGHTS = {"full": (140, 600, 648, 30), "panel": (104, 154, 173, 15)}


@dataclass(frozen=True)
class InPlaceOfTheSpeed:
    """The car that shows while something is open: the middle of its picture, half its size, and how far above that middle the car stands."""
    middle: tuple
    side: int
    reach: int
    above: int
    metre: int
    line: float


CARS = {"full": InPlaceOfTheSpeed((800, 126), 212, 97, -7, 49, 1.9), "panel": InPlaceOfTheSpeed((288, 100), 142, 78, -6, 40, 1.6)}

# Small signs drawn around (0, 0), 20 points high.
SIGNS = {"Battery": "M-12 -6H12V8H-12ZM-8 -6V-10H-4V-6M4 -6V-10H8V-6M-8 1H-3M3 1H8M5.5 -1.5V3.5", "Temperature": "M-3 2V-7A3 3 0 0 1 3 -7V2A5 5 0 1 1 -3 2ZM0 -4V5M6 -7H10M6 -2.5H9",
         "Range": "M-9 9L-3 -9M9 9L3 -9M0 -9V-6M0 -2V2M0 6V9",
         "Tire": "M-7.5 9C-12 2 -11 -7 -6 -9M7.5 9C12 2 11 -7 6 -9M-7.5 9H7.5M0 -7V1M0 5V5.4"}
# The numbers of each quarter circle, which share of it warns, and what is measured.
HOT = 55 / 60, 1  # From 35 degrees up.
QUARTERS = {"Battery": ((0, 50, 100), (0, .15), "%"), "Range": ((0, 300, 600), (0, .12), ""), "Temperature": ((-20, 10, 40), FREEZING, "\u00b0C"), "Tire": ((SOFTEST, HEALTHY, HARDEST), TOO_SOFT, "")}
ON_THE_LEFT = "Battery", "Range"
STARTS, TURNS = 84, 78
PLACES = {"full": {"Battery": ((436, 344), 88), "Range": ((566, 532), 96), "Temperature": ((1164, 344), 88), "Tire": ((1034, 532), 96)},
          "panel": {"Battery": ((164, 350), 48), "Range": ((186, 530), 58), "Temperature": ((412, 350), 48), "Tire": ((390, 530), 58)}}
TITLES = {"full": {"KM/H": ((230, 224), 11), "DRIVE": ((1370, 224), 11), "GAIN": ((1370, 530), 11), "TRIP KM": ((954, 242), 10), "TIME": ((646, 242), 10),
                   "BATTERY": ((466, 340), 11), "OUTSIDE": ((1134, 340), 11), "RANGE KM": ((598, 528), 11), "TIRES BAR": ((1002, 528), 11)},
          "panel": {"KM/H": ((82, 194), 9), "DRIVE": ((494, 194), 9), "GAIN": ((494, 487), 9), "TIME": ((199, 193), 8.5), "TRIP KM": ((377, 193), 8.5),
                    "BATTERY": ((180, 355), 7.5), "OUTSIDE": ((396, 355), 7.5), "RANGE KM": ((204, 534), 8), "TIRES BAR": ((372, 534), 8)}}
# Beside the tower of the power, as (what it says, how far from the middle, height, size). On the narrow screen the last one stands below the foot, where there is room.
SHARES = {"full": (("100%", 94, 234, 14), ("0", 131, 374, 16), ("100%", 183, 502, 14)), "panel": (("100%", 44, 212, 9.5), ("0", 47, 343, 11), ("100%", 42, 487, 9.5))}
UNIT_IN_THE_RING = {"full": (34, 13), "panel": (17, 7)}

NIGHT = brighter(dict(light1="-.50,-.70,.60", size1=".50,.10", colour1="2.0,2.2,2.6", light2=".94,.05,.50", size2=".07,.6", colour2="1.4,1.7,2.3", room=".008,.010,.014", ceiling=".10,.115,.15", eye="900."), 1.8)
DAY = dict(light1="-.50,-.70,.60", size1=".55,.16", colour1="6.0,6.0,6.0", light2=".94,.05,.50", size2=".10,.7", colour2="3.0,3.4,3.9", room=".040,.043,.050", ceiling=".50,.52,.56", eye="900.")
SKIN = "float w=cloud(p.xy*.02); m.colour*=.86+.28*w; m.rough+=.08*w;"
FOLDS = {"full": "float e=abs(q.x-800.)-(286.-(q.y-96.)*.17); float skin=min(min(-3.-(100.-q.y)*.34,-3.-(q.y-486.)*.30),-3.-(e>0.?e*.035:-e*.16)); skin=min(skin,-3.-max(0.,abs(q.x-800.)*.55+(q.y-470.)*.9-420.)*.12);",
         "panel": "float e=abs(q.x-288.)-190.; float skin=min(min(-3.-(112.-q.y)*.30-abs(q.x-288.)*.05,-3.-(q.y-466.)*.22),-3.-max(0.,e)*.20);"}
THEMES = {
    "Day": dict(shines=False, skin=("#4b4f53", "#2f3235", "#202224", "#3a3d40", "#121314"), screen=("#141b2c", "#0a0e18"), orange="#ff8f62", amber="#ffb23a", green="#86f59a", white="#f4f8ff", quiet="#7f8ca6", red="#ff4646", cyan="#7fd4ff", ice=ICE, grid="#5f6f92"),
    "Night": dict(shines=True, skin=("#2c2f32", "#1a1c1e", "#101213", "#222527", "#08090a"), screen=("#0a0f1a", "#04060b"), orange="#f07a4c", amber="#e89a2c", green="#6fe085", white="#d6e0f0", quiet="#53607a", red="#ff3a3a", cyan="#5fb8e6", ice=ICE, grid="#3a4763"),
}
LAMP_COLOURS = {"brake": "red", "belt": "red", "high": "cyan", "wheel": "cyan", "hold": "orange", "fog": "orange", "snow": "ice", "battery": "red", "tire": "amber", "flat": "red", "cup": "amber"}


def cut_box(left, top, wide, tall, cut):
    return ((left + cut, top), (left + wide - cut, top), (left + wide, top + cut), (left + wide, top + tall - cut), (left + wide - cut, top + tall), (left + cut, top + tall), (left, top + tall - cut), (left, top + cut))


def shape(corners):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + "Z"


def inside(corners, share):
    """The same shape, so much smaller around its middle."""
    x, y = (sum(side) / len(corners) for side in zip(*corners))
    return [(x + (a - x) * share, y + (b - y) * share) for a, b in corners]


def quarter(which, hub, radius, theme, size):
    """A quarter circle in thin lines, its numbers outside. The ones on the right are those on the left in a mirror."""
    numbers, (first, last), unit = QUARTERS[which]
    warns = theme["ice" if which == "Temperature" else "red"]
    heat, hot = HOT if which == "Temperature" else (2, 2), theme["red"]
    side = 1 if which in ON_THE_LEFT else -1
    on = lambda share: side * (STARTS - TURNS * share)
    drawn = arc(hub, radius, on(0), on(1), 3, theme["green"]) + arc(hub, radius, on(first), on(last), 4.5, warns) + (arc(hub, radius, on(heat[0]), on(heat[1]), 4.5, hot) if which == "Temperature" else "")
    for at, value in enumerate(numbers):
        share = at / (len(numbers) - 1)
        drawn += ticks(hub, radius + 7, radius - 2, [on(share)], 2, warns if first <= share <= last else hot if heat[0] <= share else theme["green"])
        drawn += type_(f"\u2212{-value}" if value < 0 else f"{value}{unit if value == numbers[-1] else ''}", point(hub, radius + size * 1.45, on(share)), size, theme["white"], 700, 92)
    x, y = point(hub, radius + size * 1.45, on(1))
    return drawn + placed(path(SIGNS[which], fill="none", stroke=theme["white"], stroke_width=1.8, stroke_linejoin="round", stroke_linecap="round"), x + side * size * 2.6, y, size / 15)


def ring_mark(radius, theme, size):
    """A small ring on a quarter circle, with two short lines."""
    drawn = circle(0, 0, size, fill=theme["screen"][0], stroke=theme["white"], stroke_width=2.6) + path(f"M{-size * 2.4} 0H{-size - .5}M{size + .5} 0H{size * 2.4}", stroke=theme["white"], stroke_width=2.4)
    return Hand(moved(drawn, (0, -radius)), math.ceil(size * 2.5) + 1, radius + 9, 0)


class Stealth(Real, DrawnLook):
    sidebar_trim = "milled"
    name, title, fonts, themes, wheels = "stealth", "STEALTH", {"Saira": "saira.ttf"}, THEMES, WHEELS
    room_for_light = 5
    speed_ink = "white"
    front, quiet, mark, tile_view = "#f4f7ff", "#aeb6c4", "#ff8a5c", (560, 14, 480)
    dials = f"battery 0 100 {-TURNS} range 0 600 {-TURNS} temperature -20 40 {TURNS} tire {SOFTEST} {HARDEST} {TURNS}"
    needles = lambda places: {f"{which}Needle": (hub, STARTS if which in ON_THE_LEFT else -STARTS) for which, (hub, _) in places.items()}
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 140), "speed"), Battery=((466, 310), "row"), RangeCounter=((598, 496), "row"), Outside=((1134, 310), "row"), TireCounter=((1002, 496), "row"), PowerCounter=((1370, 372), "ring"),
                                              TripCounter=((954, 270), "small"), Clock=((646, 270), "small"), SpeedLimit=((800, 262), "limit")),
                  {**{name: (322 + 58 * at, 134) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1104 + 58 * at, 134) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 13,
                  {"left": (408, 82), "right": (1192, 82)}, 17, (736, 229, 128, 66), (207, 230, 46, 72), (CARS["full"].middle, 100), CARS["full"].middle, needles(PLACES["full"]), upright=True, gear_sign=(725, 29, 150, 36),
                  warnings={"battery": (466, 372), "cup": (598, 556), "snow": (1134, 372), "tire": (1002, 556)}, warning_radius=14)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 104), "panel_large"), Battery=((177, 335), "panel_little"), RangeCounter=((203, 512), "panel_little"), Outside=((399, 335), "panel_little"), TireCounter=((372, 512), "panel_little"),
                                                 PowerCounter=((494, 342), "panel_ring"), TripCounter=((377, 214), "panel_little"), Clock=((199, 214), "panel_little"), SpeedLimit=((288, 206), "panel_sign")),
                   {"low": (62, 93), "side": (104, 93), "high": (44, 125), "fog": (86, 125), "hold": (472, 93), "wheel": (514, 93), "belt": (490, 125), "brake": (532, 125)}, 11,
                   {"left": (112, 56), "right": (464, 56)}, 14, (244, 183, 88, 46), (65, 200, 34, 71), (CARS["panel"].middle, 100), CARS["panel"].middle, needles(PLACES["panel"]), upright=True, gear_sign=(243, 21, 90, 24),
                   warnings={"battery": (180, 376), "cup": (204, 556), "snow": (396, 376), "tire": (372, 556)}, warning_radius=11)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return "<defs>" + linear("milled", *(theme["skin"][at] for at in (0, 2, 3, 4)), to="x2='.5' y2='1'") + linear("screen", *theme["screen"]) + light("weak", 2.2) + SHADOW + "</defs>" + SHADE

    def forged(self, theme, layout):
        full = layout.name == "full"
        s = Forge(layout.size, self.light(theme), {"skin": kind("#5d6165", .55, .40, 0, 4, .10, more=SKIN), "milled": kind("#52565a" if theme["shines"] else "#1d1f22", .35, .42, 0, 4, .06), "pane": kind("#04060c", 0, .045, .5, painted=True), "socket": kind("#2b2d30", 1, .35)})
        s.floor, s.bump = s.of("skin"), "FOLD(q)"
        s.folds = f"float FOLD(vec2 q){{ {FOLDS[layout.name]} return min(skin,-1.); }}\n"
        half, lamps = (WIDE_HALF, WIDE_LAMPS) if full else (PANEL_HALF, PANEL_LAMPS)
        for corners in (half, flip(half, layout.size[0]), lamps, flip(lamps, layout.size[0]), MIDDLE[layout.name]):
            s.frame(corners, "milled", 18 if full else 9, (46 if full else 30) if corners == MIDDLE[layout.name] else 16 if full else 9, 6, "pane")
        for x, y in SCREWS[layout.name]:
            for at in (x, layout.size[0] - x):
                s.disc(at, y, 7 if full else 5, -60, 1, "milled", 2)
                s.disc(at, y, 3.4 if full else 2.4, -60, 1.4, "socket", .2)
        return s

    def background(self, theme, layout):
        size = 15 if layout.name == "full" else 10.5
        paint = {"DRIVE": theme["orange"], "GAIN": theme["cyan"]}
        return (super().background(theme, layout) + self.speed_tower(theme, layout) + self.power_tower(theme, layout) + "".join(quarter(which, *place, theme, size) for which, place in PLACES[layout.name].items())
                + "".join(type_(name, at, size, paint.get(name, theme["quiet"]), 600, 112, 1 if layout.name == "full" else .6) for name, (at, size) in TITLES[layout.name].items()) + self.sights(layout, theme["green"])[1])

    def tower_lines(self, tower, theme):
        return "".join(path(f"M{tower.middle + side * (tower.wide + 5)} {tower.foot + 3}L{tower.middle + side * (tower.narrow + 5)} {tower.top - 5}", stroke=theme["orange"], stroke_width=2.4) for side in (-1, 1))

    def marks(self, tower, y, long, colour):
        """On both lines of a tower, pointing inwards."""
        return "".join(path(f"M{tower.middle + side * (tower.half(y) + 5):.1f} {y:.1f}h{-side * long:.1f}", stroke=colour, stroke_width=2) for side in (-1, 1))

    def speed_tower(self, theme, layout):
        tower, size = SPEED_TOWERS[layout.name], 16 if layout.name == "full" else 11
        drawn = self.tower_lines(tower, theme)
        for value in range(0, MOST_SPEED + 1, 20):
            y = tower.level(value / MOST_SPEED)
            drawn += path(f"M{tower.middle - tower.half(y):.1f} {y:.1f}h{2 * tower.half(y):.1f}", stroke=theme["grid"], stroke_width=1, opacity=.5) + self.marks(tower, y, size * .55, theme["green"])
            if value % 40 == 0:
                drawn += "".join(type_(value, (tower.middle + side * (tower.half(y) + 5 + size * 1.15), y), size, theme["white"], 700, 92) for side in (-1, 1))
        return drawn

    def power_tower(self, theme, layout):
        """Outside stands how much of the scale is in use, red for driving and white for charging, and between the inner lines the numbers run."""
        tower, arch = POWER_TOWERS[layout.name], ARCHES[layout.name]
        curve = lambda side: "M" + "L".join(f"{tower.middle + side * arch.half(tower, y):.1f} {y}" for y in range(tower.top - 4, tower.foot + 5, 4))
        drawn = self.tower_lines(tower, theme) + "".join(path(curve(side), fill="none", stroke=theme["orange"], stroke_width=2.4 if arch.strokes else 2) for side in (-1, 1))
        for value in range(-MOST_POWER, MOST_POWER + 1, 20):
            drawn += self.marks(tower, tower.level(.5 + value / MOST_POWER / 2), 9 if arch.strokes else 6, theme["red"] if value > 0 else theme["white"])
        for (text, away, y, size), colour in zip(SHARES[layout.name], ("red", "white", "white")):
            drawn += "".join(type_(text, (tower.middle + side * away, y), size, theme[colour], 700, 84) for side in (-1, 1))
        if arch.strokes:
            for share in (.10, .22, .78, .90):
                y = tower.level(share)
                drawn += "".join(path(f"M{tower.middle + side * (arch.half(tower, y) + 6):.1f} {y:.1f}h{side * arch.strokes}", stroke=theme["green"], stroke_width=2) for side in (-1, 1))
        return drawn

    def sights(self, layout, colour):
        """Beside the speed stands a T on each side, as in the sight of a jet. Answers the box around both, and both drawn."""
        (y, outer, inner, half), wide, room = SIGHTS[layout.name], layout.size[0], 5
        drawn = path("".join(f"M{a} {y}H{b}M{a} {y - half}V{y + half}" for a, b in ((outer, inner), (wide - outer, wide - inner))), fill="none", stroke=colour, stroke_width=2 if layout.name == "full" else 1.6)
        return (outer - room, y - half - room, wide - 2 * outer + 2 * room, 2 * (half + room)), drawn

    def columns(self, layout, theme):
        """The numbers of the power run behind the ring, the highest at the top of the strip. At both ends they fade into the glass."""
        tower, arch = POWER_TOWERS[layout.name], ARCHES[layout.name]
        side, height, step = arch.ring + arch.arrow + 6, tower.height, tower.height / (2 * MOST_POWER)
        numbers = ""
        for value in range(-MOST_POWER, MOST_POWER + 1, 10):
            y, colour = height / 2 + (MOST_POWER - value) * step, theme["cyan"] if value < 0 else theme["orange"] if value else theme["white"]
            numbers += path(f"M{side - arch.narrow * .28:.1f} {y:.1f}h{arch.narrow * .56:.1f}", stroke=colour, stroke_width=2) if value % 20 else type_(kilowatts_at(value), (side, y), arch.numbers, colour, 700, 84)
        glass = moved(super().background(theme, layout), (side - tower.middle, -tower.top))
        ends = "".join(f"<linearGradient id='end{at}' x1='0' x2='0' y1='{1 - at}' y2='{at}'><stop offset='.25' stop-color='#fff'/><stop offset='1' stop-color='#000'/></linearGradient>" for at in (0, 1))
        between = "M" + "L".join(f"{side + way * (arch.half(tower, tower.top + y) - 2):.1f} {y}" for way, down in ((-1, 1), (1, -1)) for y in range(0, height + 1, 4)[::down]) + "Z"
        fade = (f"<defs>{ends}<mask id='ends'>{rect(0, 0, 2 * side, arch.fades, fill='url(#end1)')}{rect(0, height - arch.fades, 2 * side, arch.fades, fill='url(#end0)')}</mask><clipPath id='between'>{path(between)}</clipPath></defs>"
                f"<g mask='url(#ends)'><g clip-path='url(#between)'>{glass}</g></g>")
        middle, (below, size), line = height / 2, UNIT_IN_THE_RING[layout.name], 3.6 if arch.strokes else 2.6
        arrows = "".join(path(f"M{side + way * (arch.ring + 2)} {middle}h{way * arch.arrow}M{side + way * (arch.ring + 2)} {middle - arch.arrow * .2}l{way * arch.arrow * .5} {arch.arrow * .2}l{-way * arch.arrow * .5} {arch.arrow * .2}", fill="none", stroke=theme["green"], stroke_width=line * .65) for way in (-1, 1))
        ring = circle(side, middle, arch.ring, fill=theme["screen"][1]) + shining(circle(side, middle, arch.ring, fill="none", stroke=theme["green"], stroke_width=line) + arrows) + type_("KW", (side, middle + below), size, theme["quiet"], 600, 112)
        return {"PowerTape": Column((tower.middle - side, tower.top, 2 * side, height), 2 * height, numbers, fade + ring)}

    def climbing(self, name, tower, shares, room, draw):
        """Lines that lie across a tower, each at its share of the height, drawn around the middle of the tower."""
        places = []
        drawn = {}
        for share in shares:
            y = tower.level(share)
            side, at, picture = math.ceil(tower.half(y)) + room, round(y), f"{name}_{share * 1000:.0f}"
            places.append(((tower.middle - side, at - room, 2 * side, 2 * room), picture))
            drawn[picture] = moved(draw(y), (side, room))
        return Bars(places, drawn)

    def bars(self, layout, theme):
        speed, power, arch, small = SPEED_TOWERS[layout.name], POWER_TOWERS[layout.name], ARCHES[layout.name], layout.name == "panel"
        bead = lambda x: circle(round(x, 1), 0, 2.8 if small else 3.6, fill=theme["screen"][0], stroke=theme["white"], stroke_width=1.8)
        line = lambda first, last: rect(first, -1.3, last - first, 2.6, fill=theme["white"])

        def speed_line(y):
            half = speed.half(y)
            return shining(line(-half - 3, half + 3)) + "".join(bead(side * half * share) for side in (-1, 1) for share in (.34, .84))

        def power_line(y):
            first, last = arch.half(power, y) + 3, power.half(y) + 3
            return shining(line(-last, -first) + line(first, last)) + "".join(bead(side * (first + .72 * (last - first))) for side in (-1, 1))

        def limit_line(y):
            half, size = speed.half(y), 6 if small else 9
            return shining(rect(-half, -1.2, 2 * half, 2.4, fill=theme["red"]) + "".join(path(f"M{side * half:.1f} {-size * .7:.1f}L{side * (half - size * 1.5):.1f} 0L{side * half:.1f} {size * .7:.1f}Z", fill=theme["red"]) for side in (-1, 1)))

        box, drawn = self.sights(layout, theme["red"])
        return {"TooFastSign": Bars([(box, "sight")], {"sight": moved(shining(drawn), (-box[0], -box[1]))}),
                "SpeedLine": self.climbing("SpeedLine", speed, [at / SPEED_STEPS for at in range(SPEED_STEPS + 1)], 10, speed_line),
                "PowerLine": self.climbing("PowerLine", power, [at / POWER_STEPS for at in range(POWER_STEPS + 1)], 10, power_line),
                "LimitLine": self.climbing("LimitLine", speed, [value / MOST_SPEED for value in LIMIT_LINES], 12, limit_line)}

    def lamp(self, name, radius, theme, on):
        mark = icon(name, (0, 1), radius * 1.9, theme[LAMP_COLOURS.get(name, "green")] if on else theme["quiet"], 3.4 if on else 3)
        return shining(mark) if on else f'<g opacity=".7">{mark}</g>'

    def ready_colour(self, theme):
        return theme["green"]

    def gear_sign(self, text, width, height, theme, colour):
        size = height * .47
        wide, tall = size * (1.4 + .94 * len(text)), size * 1.65
        return shining(path(shape(cut_box(-wide / 2, -tall / 2, wide, tall, tall * .28)), fill="none", stroke=colour, stroke_width=size * .12) + type_(text, (0, .5), size, colour, 700, 112, size * .11))

    def limit(self, width, height, theme, known):
        return path(shape(cut_box(3 - width / 2, 3 - height / 2, width - 6, height - 6, height * .20)), fill="none", stroke=theme["red"] if known else theme["quiet"], stroke_width=3)

    def gear(self, letter, width, height, theme, chosen):
        """P stands at the foot of the tower and D at its top. The climbing line passes behind them."""
        size = min(width, height) * .44
        ring = circle(0, 0, size, fill="none", stroke=theme["green"] if chosen else theme["quiet"], stroke_width=2.6 if chosen else 1.4)
        return circle(0, 0, size, fill="#05070c") + (shining(ring) if chosen else ring) + type_(letter, (0, 1), size * 1.2, theme["white"] if chosen else theme["quiet"], 700, 105)

    def number(self, sign, width, height, theme, face):
        return type_("\u2212" if sign == "-" else sign, (0, height * .035), height * (.98 if height > 60 else .90), theme["orange" if face == "tenth" else "white"], 500 if height > 60 else 600, 88)

    def hands(self, layout, theme):
        return {f"{which}Needle": ring_mark(radius, theme, 6.5 if layout.name == "full" else 5) for which, (_, radius) in PLACES[layout.name].items()}

    def road_ahead(self, theme):
        """A net of lines over the ground. The frame around the car ahead is reached step by step."""
        far = -30
        behind = '<clipPath id="room"><circle r="97"/></clipPath><g clip-path="url(#room)">' + "".join(path(f"M{x * .16:.1f} {far}L{x * 1.5:.1f} 100", stroke=theme["grid"], stroke_width=1.2) for x in range(-160, 161, 32)) + "".join(path(f"M-100 {far + 130 * (step / 8) ** 1.9:.1f}H100", stroke=theme["grid"], stroke_width=1.2) for step in range(9))
        behind += "</g>" + "".join(arc((0, 0), 93, a, b, 2.4, theme["orange"]) + arc((0, 0), 82, a, b, 2.4, theme["orange"]) + path("M{:.1f} {:.1f}L{:.1f} {:.1f}M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point((0, 0), 93, a), *point((0, 0), 82, a), *point((0, 0), 93, b), *point((0, 0), 82, b)), stroke=theme["orange"], stroke_width=2.4) for a, b in ((-122, -52), (-46, 46), (52, 122))) + circle(0, -46, 9, fill="none", stroke=theme["green"], stroke_width=2.6) + path("M-30 -46H-12M12 -46H30M0 -76V-58", stroke=theme["green"], stroke_width=2.4)
        marks = []
        for step in range(7):
            low, high = 1 - step / 7, 1 - (step + .62) / 7
            y, u = far + 108 * low ** 1.7, far + 108 * high ** 1.7
            a, b = 9 + 40 * low ** 1.7, 9 + 40 * high ** 1.7
            marks.append(shining(path(f"M{-a:.1f} {y:.1f}L{-b:.1f} {u:.1f}H{b:.1f}L{a:.1f} {y:.1f}Z", fill=theme["green"], opacity=.92)))
        behind += "".join(mark.replace("weak", "none").replace(theme["green"], theme["grid"]).replace('opacity="0.92"', 'opacity=".35"') for mark in marks).replace('filter="url(#none)"', "")
        return behind, marks

    def scene_for(self, layout, theme):
        """The car lies over the speed, on a piece of the same glass, and so does the distance for a moment after it was set."""
        car = CARS[layout.name]
        x, y = car.middle
        camera, thin, lines = Camera(36, 13, car.metre), car.line * .6, theme["screen"][1]
        glass = moved(super().background(theme, layout), (-x, -y)) + f"<clipPath id='glass'>{path(shape([(a - x, b - y) for a, b in inside(MIDDLE[layout.name], .975)]))}</clipPath>"
        on_glass = lambda drawn: glass + f"<g clip-path='url(#glass)'>{drawn}</g>"
        shut = on_glass(moved(drawn_ground(camera, theme['grid'], theme['orange'], thin) + drawn_shut(camera, theme['white'], lines, theme['red'], car.line), (0, -car.above)))
        doors = {name: moved(drawn, (0, -car.above)) for name, drawn in drawn_open(camera, lines, theme["red"], car.line).items()}
        road, marks = self.road_ahead(theme)
        size = car.reach / 100
        placed_ahead = lambda drawn: placed(drawn, 0, 4 * size, size)
        beside, tall = car.side * .78, 64 * size
        number = Number((beside, 0), (tall * .62, tall), lambda sign: type_(sign, (0, tall * .035), tall * .98, theme["white"], 500, 88), True)
        whole = -car.side, -car.reach, 2 * car.side, 2 * car.reach
        return Scene(self.shapes(theme), on_glass(placed_ahead(road) + type_("GAP", (-beside, 0), 18 * size, theme["quiet"], 600, 112, 1)), shut, doors, [placed_ahead(mark) for mark in marks],
                     only_while_set=True, number=number, area=whole, doors_area=whole, doors_over_the_speed=True, distance_over_the_speed=True)


if __name__ == "__main__":
    Stealth().main(*sys.argv[1:])
