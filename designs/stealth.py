"""The look after the panel of a stealth jet with real light: black frames with cut corners, thin lines on dark glass, and two roads that show speed and power."""
import math
import sys
from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, icon, kilowatts_at, light, linear, path, radial, rect, shining, ticks, type_
from drawn_look import Bars, Column, DrawnLook, Hand, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point

WHEELS = Wheels("stealth", {"speed": (92, 150), "panel_speed": (54, 90), "row": (24, 40), "small": (19, 32), "limit": (30, 48), "panel_row": (20, 33), "panel_limit": (22, 36)},
                {"SpeedLimit": dict.fromkeys(range(3), "sign"), "Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4), "Clock": (2, "colon", .4)}, fades=True)
WHEELS.sizes |= {"panel_large": (72, 118), "panel_little": (15, 26), "panel_sign": (19, 31)}
LAMPS = {**{name: (156 + 66 * at, 536) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1246 + 66 * at, 536) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}
TURNS = {"left": (70, 536), "right": (1530, 536)}
FULL_ROADS = {"SpeedBar": (236, 428, 146, 136, 50, 48)}
PANEL_ROADS = {"SpeedBar": (84, 450, 146, 46, 16, 48)}


def half_at(road, share):
    _, _, _, low, high, _ = road
    return low + (high - low) * share


FULL_SIDE = ((44, 108), (778, 108), (778, 474), (116, 474), (20, 418), (20, 134))
flip = lambda corners, wide: tuple((wide - x, y) for x, y in corners[::-1])
PANEL_SIDE = ((30, 100), (279, 100), (279, 456), (253, 482), (46, 482), (12, 446), (12, 118))
LEFT_PANEL = (((30, 100), (279, 100), (279, 456), (253, 482), (46, 482), (12, 446), (12, 118)),)
across = lambda parts: tuple(tuple((576 - x, y) for x, y in part[::-1]) for part in parts)
PANEL_SCREENS = {"left": LEFT_PANEL, "right": across(LEFT_PANEL), "middle": ((170, 16), (406, 16), (442, 78), (424, 256), (152, 256), (134, 78))}
REACH = {"Battery": (84, 6), "Temperature": (-84, -6)}


# Small signs drawn around (0, 0), 20 points high.
SIGNS = {"Battery": "M-12 -6H12V8H-12ZM-8 -6V-10H-4V-6M4 -6V-10H8V-6M-8 1H-3M3 1H8M5.5 -1.5V3.5", "Temperature": "M-3 2V-7A3 3 0 0 1 3 -7V2A5 5 0 1 1 -3 2ZM0 -4V5M6 -7H10M6 -2.5H9"}


def quarter(which, place, theme, size):
    """A quarter circle in thin lines, its numbers outside. The left one is the right one in a mirror."""
    middle, radius, numbers, (first, last), unit = place
    low, high = REACH[which]
    on = lambda share: low + (high - low) * share
    drawn = arc(middle, radius, min(low, high), max(low, high), 3, theme["green"]) + arc(middle, radius, min(on(first), on(last)), max(on(first), on(last)), 4.5, theme["red"])
    for at, value in enumerate(numbers):
        share = at / (len(numbers) - 1)
        drawn += ticks(middle, radius + 7, radius - 2, [on(share)], 2, theme["red"] if first <= share <= last else theme["green"])
        written = f"\u2212{-value}" if value < 0 else f"{value}{unit if value == numbers[-1] else ''}"
        drawn += type_(written, point(middle, radius + size * 1.45, on(share)), size, theme["white"], 700, 92)
    x, y = point(middle, radius + size * 1.45, on(1))
    return drawn + f'<g transform="translate({x + math.copysign(size * 2.5, low):.1f} {y:.1f}) scale({size / 15:.2f})">' + path(SIGNS[which], fill="none", stroke=theme["white"], stroke_width=1.8, stroke_linejoin="round", stroke_linecap="round") + "</g>"


FULL_POWER, PANEL_POWER = (1364, 428, 146, 136, 50, 40), (492, 450, 146, 46, 16, 21)
MOST_SPEED = 240


def edges(road, theme, size, written):
    """Two lines that run together in the distance, with their numbers outside."""
    middle, bottom, top, low, high, _ = road
    drawn = "".join(path(f"M{middle + side * (low + 5)} {bottom + 3}L{middle + side * (high + 5)} {top - 5}", stroke=theme["orange"], stroke_width=2.4) for side in (-1, 1))
    for value in range(0, 241, 20):
        share = value / MOST_SPEED
        y, half = bottom - (bottom - top) * share, half_at(road, share) + 5
        for side in (-1, 1):
            drawn += path(f"M{middle + side * half:.1f} {y:.1f}h{side * -size * .55}", stroke=theme["red"] if value > 130 else theme["green"], stroke_width=2)
            if value % 40 == 0 and side in written:
                drawn += type_(value, (middle + side * (half + size * 1.15), y), size, theme["red"] if value > 130 else theme["white"], 700, 92)
    return drawn


def power_edges(road, theme, size, written):
    """The road the ball for the power rolls on: up while driving, down while charging."""
    middle, bottom, top, low, high, ball = road
    at = lambda share: low + (high - low) * share
    drawn = "".join(path(f"M{middle + side * (low + 5)} {bottom + 3}L{middle + side * (high + 5)} {top - 5}", stroke=theme["orange"], stroke_width=2.4) for side in (-1, 1))
    travel = (bottom - top) / 2 - ball - 2
    for value in range(-80, 81, 20):
        y = (bottom + top) / 2 - travel * value / 80
        half = at((bottom - y) / (bottom - top)) + 5
        colour = theme["cyan"] if value < 0 else theme["white"] if not value else theme["orange"]
        for side in (-1, 1):
            drawn += path(f"M{middle + side * half:.1f} {y:.1f}h{side * -size * .8}", stroke=theme["green"], stroke_width=2) + (type_(kilowatts_at(value), (middle + side * (half + size * 1.15), y), size, colour, 700, 92) if side in written else "")
    return drawn


def words(text, at, size, colour, spacing=1.0, weight=500, anchor="middle"):
    return type_(text, at, size, colour, weight, 112, spacing, anchor=anchor)


def ring_mark(radius, theme, size=6.5):
    """A small ring on an arc, with two short lines."""
    return Hand(moved(circle(0, 0, size, fill=theme["screen"][0], stroke=theme["white"], stroke_width=2.6) + path(f"M{-size * 2.4} 0H{-size - .5}M{size + .5} 0H{size * 2.4}", stroke=theme["white"], stroke_width=2.4), (0, -radius)), round(size * 2.5), radius + 9, 0)


ROOM = 6


def road_bar(road, number):
    """The box of one bar, and half its width below and above."""
    middle, bottom, top, _, _, count = road
    step = (bottom - top) / count
    below, above = half_at(road, number / count), half_at(road, (number + .72) / count)
    y = bottom - (number + 1) * step
    half = math.ceil(below) + ROOM
    return (middle - half, math.floor(y) - ROOM, 2 * half, math.ceil(step) + 2 * ROOM), below, above, step


NIGHT = brighter(dict(light1="-.50,-.70,.60", size1=".50,.10", colour1="2.0,2.2,2.6", light2=".94,.05,.50", size2=".07,.6", colour2="1.4,1.7,2.3", room=".008,.010,.014", ceiling=".10,.115,.15", eye="900."), 1.8)
DAY = dict(light1="-.50,-.70,.60", size1=".55,.16", colour1="6.0,6.0,6.0", light2=".94,.05,.50", size2=".10,.7", colour2="3.0,3.4,3.9", room=".040,.043,.050", ceiling=".50,.52,.56", eye="900.")
SKIN = "float w=cloud(p.xy*.02); m.colour*=.86+.28*w; m.rough+=.08*w;"


def cut_box(left, top, wide, tall, cut):
    return ((left + cut, top), (left + wide - cut, top), (left + wide, top + cut), (left + wide, top + tall - cut), (left + wide - cut, top + tall), (left + cut, top + tall), (left, top + tall - cut), (left, top + cut))


def many(middle, radius, sides, turned):
    return tuple(point(middle, radius, step * 360 / sides + turned) for step in range(sides))


PANEL_SCREWS = ((26, 48), (26, 574))


def shape(corners):
    return "M" + "L".join(f"{x} {y}" for x, y in corners) + "Z"


THEMES = {
    "Day": dict(shines=False, skin=("#4b4f53", "#2f3235", "#202224", "#3a3d40", "#121314"), screen=("#141b2c", "#0a0e18"), orange="#ff8f62", green="#86f59a", white="#f4f8ff", quiet="#7f8ca6", red="#ff4646", cyan="#7fd4ff", grid="#5f6f92", edge="#9aa0a5", off=.13),
    "Night": dict(shines=True, skin=("#2c2f32", "#1a1c1e", "#101213", "#222527", "#08090a"), screen=("#0a0f1a", "#04060b"), orange="#f07a4c", green="#6fe085", white="#d6e0f0", quiet="#53607a", red="#ff3a3a", cyan="#5fb8e6", grid="#3a4763", edge="#5b6065", off=.10),
}


def ball(road, theme):
    middle, bottom, top, _, _, radius = road
    side = radius + 24
    return shining(circle(side, 0, radius, fill="none", stroke=theme["green"], stroke_width=3.2) + "".join(path(f"M{side + way * (radius + 2)} 0h{way * 19}M{side + way * (radius + 2)} -3.5l{way * 9} 3.5l{way * -9} 3.5", fill="none", stroke=theme["green"], stroke_width=2.2) for way in (-1, 1))) + circle(side, 0, radius * .16, fill="none", stroke=theme["green"], stroke_width=2) + path(f"M{side} {-radius}v{radius * .3}M{side} {radius}v{-radius * .3}", stroke=theme["green"], stroke_width=2)


class Stealth(Real, DrawnLook):
    sidebar_trim = "milled"
    name, title, fonts, themes, wheels = "stealth", "STEALTH", {"Saira": "saira.ttf"}, THEMES, WHEELS
    room_for_light = 8
    front, quiet, mark, tile_view = "#f4f7ff", "#aeb6c4", "#ff8a5c", (40, 120, 440)

    def shapes(self, theme):
        matt = '<filter id="matt" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .8 0 0 0 -.2"/></filter>'
        light_one, middle, dark, soft, black = theme["skin"]
        return "<defs>" + linear("milled", light_one, dark, soft, black, to="x2='.5' y2='1'") + linear("screen", *theme["screen"]) + radial("well", (0, theme["screen"][0], 1), (1, theme["screen"][1], 1)) + light("weak", 2.2) + SHADOW + matt + "</defs>" + SHADE

    def columns(self, layout, theme):
        road = FULL_POWER if layout.name == "full" else PANEL_POWER
        middle, bottom, top, _, _, radius = road
        side, height = radius + 24, bottom - top
        length = height + 2 * (height // 2 - radius - 2)
        return {"PowerBall": Column((middle - side, top, 2 * side, height), length, moved(ball(road, theme), (0, length / 2)))}

    def ringed_letter(self, letter, width, height, theme, chosen):
        size = min(width, height) * .44
        ring = circle(0, 0, size, fill="none", stroke=theme["green"] if chosen else theme["quiet"], stroke_width=2.6 if chosen else 1.4)
        return (shining(ring) if chosen else ring) + type_(letter, (0, 1), size * 1.2, theme["white"] if chosen else theme["quiet"], 700, 105)

    def number(self, sign, width, height, theme, face):
        colour = {"sign": theme["white"], "tenth": theme["orange"]}.get(face, theme["white"])
        return type_("−" if sign == "-" else sign, (0, height * .035), height * (.98 if height > 60 else .90), colour, 500 if height > 60 else 600, 88)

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

    dials = f"battery 0 100 {REACH['Battery'][1] - REACH['Battery'][0]} temperature -20 40 {REACH['Temperature'][1] - REACH['Temperature'][0]}"

    def bars(self, layout, theme):
        """Only a thin line that climbs the road behind the gears."""
        road = (FULL_ROADS if layout.name == "full" else PANEL_ROADS)["SpeedBar"]
        def line(number):
            (_, _, width, height), _, half, _ = road_bar(road, number - .5)
            drawn = rect(width / 2 - half - 3, height / 2 - 1.3, 2 * half + 6, 2.6, fill=theme["white"])
            return shining(drawn) + "".join(circle(width / 2 + side * half * share, height / 2, 3.6 if layout.name == "full" else 2.8, fill=theme["screen"][0], stroke=theme["white"], stroke_width=1.8) for side in (-1, 1) for share in (.34, .84))
        lines, limits = range(road[5] + 1), LIMIT_LINES
        room = 12
        def limit_box(value):
            half, y = math.ceil(half_at(road, value / MOST_SPEED)) + room, round(road[1] - (road[1] - road[2]) * value / MOST_SPEED)
            return road[0] - half, y - room, 2 * half, 2 * room
        box, drawn = self.sight(layout, theme["red"])
        return {"TooFastSign": Bars([(box, "sight")], {"sight": moved(shining(drawn), (-box[0], -box[1]))}),
                "SpeedLine": Bars([(road_bar(road, number - .5)[0], f"SpeedLine_{number}") for number in lines], {f"SpeedLine_{number}": line(number) for number in lines}),
                "LimitLine": Bars([(limit_box(value), f"LimitLine_{value}") for value in limits], {f"LimitLine_{value}": moved(self.limit_line(layout, theme, value), (-limit_box(value)[0], -limit_box(value)[1])) for value in limits})}

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full = layout.name == "full"
        s = Forge(layout.size, self.light(theme), {"skin": kind("#5d6165", .55, .40, 0, 4, .10, more=SKIN), "milled": kind("#52565a" if theme["shines"] else "#1d1f22", .35, .42, 0, 4, .06), "pane": kind("#04060c", 0, .045, .9, painted=True), "socket": kind("#2b2d30", 1, .35)})
        folds = ("float e=abs(q.x-800.)-(286.-(q.y-96.)*.17); float skin=min(min(-3.-(100.-q.y)*.34,-3.-(q.y-486.)*.30),-3.-(e>0.?e*.035:-e*.16)); skin=min(skin,-3.-(abs(q.x-800.)*.62-(q.y-430.)*1.1-330.)*-.0-max(0.,abs(q.x-800.)*.55+(q.y-470.)*.9-420.)*.12);"
                 if full else "float e=abs(q.x-288.)-190.; float skin=min(min(-3.-(112.-q.y)*.30-abs(q.x-288.)*.05,-3.-(q.y-466.)*.22),-3.-max(0.,e)*.20);")
        frame = s.frame
        s.glass = []
        def noted(corners, *more, **values):
            s.glass.extend(corners if isinstance(corners[0][0], tuple) else (corners,))
            frame(corners, *more, **values)
        s.frame = noted
        s.floor, s.bump = s.of("skin"), "FOLD(q)"
        s.folds = f"float FOLD(vec2 q){{ {folds} return min(skin,-1.); }}\n"
        for name, corners in self.screens(layout).items():
            s.frame(corners, "milled", 18 if full else 9, (46 if full else 30) if name == "middle" else 16 if full else 9, 6, "pane")
        for middle in self.eyes(layout):
            size = layout.window[1]
            s.frame(many(middle, size * 1.085, 8, 22.5), "milled", size * .14, 13 if full else 9, 6, "pane")
            s.parts.append((f"window at {middle}", "circle", (*middle, size * 1.18)))
        for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for at in places.values():
                s.frame(many(at, radius * 1.02, 6, 30), "milled", 5 if full else 3.5, 6, 4, "pane")
                s.parts.append((f"lamp at {at}", "circle", (*at, radius + (4 if full else 3))))
        for x, y in (((40, 60), (548, 60), (1052, 60), (1560, 60), (24, 580), (1576, 580), (554, 560), (1046, 560)) if full else tuple((at, y) for x, y in PANEL_SCREWS for at in (x, 576 - x))):
            s.disc(x, y, 7 if full else 5, -60, 1, "milled", 2)
            s.disc(x, y, 3.4 if full else 2.4, -60, 1.4, "socket", .2)
        return s

    def lamp(self, name, radius, theme, on):
        colour = {"brake": theme["red"], "belt": theme["red"], "high": theme["cyan"], "wheel": theme["cyan"], "hold": theme["orange"], "fog": theme["orange"]}.get(name, theme["green"])
        mark = icon(name, (0, 1), radius * 1.22, colour if on else theme["quiet"], 3.4 if on else 3)
        return shining(mark + path(shape(many((0, 0), radius * (.90 if radius > 13 else .84), 6, 30)), fill="none", stroke=colour, stroke_width=1.6)) if on else f'<g opacity=".7">{mark}</g>'

    def limit(self, width, height, theme, known):
        return path(shape(cut_box(3 - width / 2, 3 - height / 2, width - 6, height - 6, height * .20)), fill="none", stroke=theme["red"] if known else theme["quiet"], stroke_width=3)

    def scene(self, theme):
        """Doors as the lamps for a landing gear: thin and green when shut, full and red when open."""
        behind, marks = self.road_ahead(theme)
        leaf = lambda side, top, tall: f"M{side * 26} {top}L{side * 44} {top + 8}V{top + tall - 8}L{side * 26} {top + tall}Z"
        lid = lambda way: f"M-20 {way * 56}L-30 {way * 74}Q0 {way * 90} 30 {way * 74}L20 {way * 56}Z"
        places = {"left_front": leaf(-1, -44, 40), "right_front": leaf(1, -44, 40), "left_back": leaf(-1, 4, 40), "right_back": leaf(1, 4, 40), "hood": lid(-1), "trunk": lid(1)}
        shut = "".join(path(line, fill="none", stroke=theme["green"], stroke_width=2.6) for line in places.values())
        aim = path("M0 -30V-12M0 12V30M-10 0H10", stroke=theme["quiet"], stroke_width=2) + "".join(path(f"M{side * 46} -70H{side * 62}V-54M{side * 46} 70H{side * 62}V54", fill="none", stroke=theme["orange"], stroke_width=2.2) for side in (-1, 1))
        open_ = {name: path(line, fill=theme["screen"][1], stroke=theme["screen"][1], stroke_width=4) + shining(path(line, fill=theme["red"], stroke=theme["red"], stroke_width=2.6)) for name, line in places.items()}
        return Scene(self.shapes(theme), behind, aim + shut, open_, marks)

    def eyes(self, layout):
        return ()

    def quarters(self, layout, theme):
        full = layout.name == "full"
        middle, radius = self.arcs[layout.name]
        numbers = {"Battery": ((0, 50, 100), (0, .15), "%"), "Temperature": ((-20, 10, 40), (.85, 1), "\u00b0C")}
        return "".join(quarter(which, ((middle[0] if which == "Battery" else layout.size[0] - middle[0], middle[1]), radius, *numbers[which]), theme, 14 if full else 11) for which in numbers)

    def roads(self, theme, layout):
        full = layout.name == "full"
        road, power = (FULL_ROADS if full else PANEL_ROADS)["SpeedBar"], FULL_POWER if full else PANEL_POWER
        lines = "".join(path(f"M{road[0] - half_at(road, step / 12):.1f} {road[1] - (road[1] - road[2]) * step / 12:.1f}h{2 * half_at(road, step / 12):.1f}", stroke=theme["grid"], stroke_width=1, opacity=.5) for step in range(13))
        sides = (-1, 1)
        return lines + edges(road, theme, 16 if full else 11, sides) + power_edges(power, theme, 15 if full else 11, tuple(-side for side in sides))

    def roads_and_quarters(self, theme, layout):
        full = layout.name == "full"
        drawn = Real.background(self, theme, layout) + self.roads(theme, layout) + self.quarters(layout, theme)
        paint = {"DRIVE": theme["orange"], "GAIN": theme["cyan"]}
        return drawn + "".join(words(name.strip(), at, size, paint.get(name, theme["quiet"]), 1 if full else .6, 600) for name, (at, size) in self.titles[layout.name].items())

    def hands(self, layout, theme):
        mark = ring_mark(self.arcs[layout.name][1], theme, 6.5 if layout.name == "full" else 5)
        return {"BatteryNeedle": mark, "TemperatureNeedle": mark}
    arcs = {"full": ((412, 252), 92), "panel": ((190, 346), 54)}
    titles = {"full": {"KM/H": ((800, 44), 14), "KM/H ": ((236, 124), 11), "DRIVE": ((1364, 124), 11), "GAIN": ((1364, 442), 11), "BATTERY": ((442, 250), 11), "OUTSIDE": ((1158, 250), 11), "RANGE KM": ((520, 400), 11), "TRIP KM": ((1080, 400), 11)},
              "panel": {"KM/H": ((288, 32), 9), "KM/H ": ((84, 126), 9), "DRIVE": ((492, 126), 9), "GAIN": ((492, 466), 9), "RANGE KM": ((199, 193), 8.5), "TRIP KM": ((377, 193), 8.5), "BATTERY": ((212, 352), 7.5), "OUTSIDE": ((364, 352), 7.5)}}
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 140), "speed"), Battery=((442, 220), "row"), RangeCounter=((520, 430), "row"), Outside=((1158, 220), "row"), TripCounter=((1080, 430), "small"), SpeedLimit=((800, 262), "limit")),
                  LAMPS, 22, TURNS, 26, (736, 229, 128, 66), (213, 134, 46, 77), ((694, 402), 58), (906, 402), {"BatteryNeedle": ((412, 252), 84), "TemperatureNeedle": ((1188, 252), -84)}, upright=True)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 104), "panel_large"), Battery=((209, 330), "panel_little"), RangeCounter=((199, 214), "panel_little"), Outside=((367, 330), "panel_little"), TripCounter=((377, 214), "panel_little"), SpeedLimit=((288, 206), "panel_sign")),
                   {name: (92 + 56 * at, 545) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 16, {"left": (32, 545), "right": (544, 545)}, 19, (244, 183, 88, 46), (67, 118, 34, 90), ((222, 420), 44), (354, 420), {"BatteryNeedle": ((190, 346), 84), "TemperatureNeedle": ((386, 346), -84)}, upright=True)
    def gear(self, letter, width, height, theme, chosen):
        """P stands at the foot of the road and D at its top. The climbing line passes behind them."""
        return circle(0, 0, width * .44, fill="#05070c") + self.ringed_letter(letter, width, height, theme, chosen)

    def sight(self, layout, colour):
        """Beside the speed stands a T on each side, as in the sight of a jet. Answers the box around both, and both drawn."""
        (y, outer, inner, half), wide, room = (140, 600, 648, 30) if layout.name == "full" else (104, 154, 173, 15), layout.size[0], 5
        drawn = path("".join(f"M{a} {y}H{b}M{a} {y - half}V{y + half}" for a, b in ((outer, inner), (wide - outer, wide - inner))), fill="none", stroke=colour, stroke_width=2 if layout.name == "full" else 1.6)
        return (outer - room, y - half - room, wide - 2 * outer + 2 * room, 2 * (half + room)), drawn

    def background(self, theme, layout):
        return self.roads_and_quarters(theme, layout) + self.sight(layout, theme["green"])[1]

    def limit_line(self, layout, theme, value):
        """A red line across the road where the speed gets too high, with a mark at each edge."""
        road = (FULL_ROADS if layout.name == "full" else PANEL_ROADS)["SpeedBar"]
        half, y, size = half_at(road, value / 240), road[1] - (road[1] - road[2]) * value / 240, 9 if layout.name == "full" else 6
        marks = "".join(path(f"M{side * half:.1f} {-size * .7:.1f}L{side * (half - size * 1.5):.1f} 0L{side * half:.1f} {size * .7:.1f}Z", fill=theme["red"]) for side in (-1, 1))
        return moved(shining(rect(-half, -1.2, 2 * half, 2.4, fill=theme["red"]) + marks), (road[0], y))

    def screens(self, layout):
        if layout.name == "full":
            return {"left": FULL_SIDE, "right": flip(FULL_SIDE, 1600), "middle": ((650, 20), (950, 20), (1040, 150), (1012, 318), (588, 318), (560, 150))}
        return {"left": PANEL_SIDE, "right": flip(PANEL_SIDE, 576), "middle": PANEL_SCREENS["middle"]}


if __name__ == "__main__":
    Stealth().main(*sys.argv[1:])
