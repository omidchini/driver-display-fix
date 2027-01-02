"""The aircraft instruments with real light: wrinkle paint, machined square housings, screws with worn slots, printed glass dials."""
import sys
import dataclasses
import math
import pathlib
from assembly import FULL, PANEL, Wheels
from drawing import kilowatts_at, arc, circle, icon, linear, path, radial, rect, shining, ticks, type_
from drawn_look import Column, DrawnLook, Hand, Layout
from forge import Forge, Real, SHADE, brighter, hand, kind, medal, shown, v2, with_shadow
from looks import Look
from scenes import RADAR_GREEN, cockpit
from scope import beam, echo, glass_of, noise, own_ship
from too_fast import in_a_bright_window
from vintage_pictures import AMBER, BLUE, point, svg



def lit(theme, content):
    return f'<g filter="url(#lit)">{content}</g>' if theme["glow"] else content


def title(written, at, size, theme):
    return lit(theme, type_(written, at, size, theme["dim"], 600, 90, size * .1))


LOOK, OWN = Look("cockpit", {"Saira": pathlib.Path(__file__).resolve().parent.parent / "fonts/saira.ttf"}), "cockpit"
WHEELS = Wheels(OWN, {"tiny": (14, 21), "small": (18, 26), "medium": (22, 34), "limit": (20, 31), "range": (28, 42), "panel_speed": (33, 52), "large": (34, 54), "speed": (40, 62)}, faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}},
                between={"Clock": (2, "colon", .42)})
SPEED, BATTERY, OUTSIDE = (1.1, -132), (2.6, -130), (2.35, -23.5)
COLDEST, WARMEST = -40, 60
DIALS = f"speed 0 240 {240 * SPEED[0]:g} battery 0 100 {100 * BATTERY[0]:g} temperature {COLDEST} {WARMEST} {(WARMEST - COLDEST) * OUTSIDE[0]:g}"
THEMES = {
    "Day": dict(paint="#4a4d4c", light=1.05, shine="#8d918f", ink="#f1ecdc", dim="#c9c5b6", face=("#1d1e1e", "#0c0d0d"), needle="#f6f1e2", tail="#0d0d0d", tip="#ff7a1f",
                bezel=("#5d605f", "#2a2c2c", "#121313"), glow=False, sky=("#3f86a8", "#8fc0cc"), ground=("#7a5230", "#432a17"), plate="#111212", screw=("#a5a8a6", "#4b4d4c"),
                fine="#3fae68", cold="#5fa9d8", ring="#d3341f", dark="#77796f", wheel="#171817", enamel="#e9dfc6", radar=1, stripes=("#f3efe4", "#d9261a")),
    "Night": dict(paint="#1b1a1a", light=.44, shine="#6b6563", ink="#ff6a45", dim="#d9502f", face=("#170806", "#080303"), needle="#ff7d55", tail="#0d0504", tip="#ffb14a",
                  bezel=("#2b2a2a", "#141313", "#080808"), glow=True, sky=("#3a1c1a", "#5a2a22"), ground=("#1a0c09", "#0d0504"), plate="#090808", screw=("#4c4a49", "#1c1b1b"),
                  fine="#7d3a28", cold="#7d3a28", ring="#e0402a", dark="#5d3a30", wheel="#120706", enamel="#b8472c", radar=.62, stripes=("#ffb59c", "#8d1b10")),
}
FULL_DIALS = {"speed": ((432, 262), 198), "battery": ((1168, 262), 198), "outside": ((108, 392), 82)}
PANEL_DIALS = {"speed": ((288, 200), 160), "battery": ((86, 431), 70)}


def on_dial(dial, low):
    (x, y), radius = dial
    return x, round(y + low * radius)


CLOCK, FULL_HORIZON, PANEL_HORIZON = ((108, 140), 82), ((800, 190), 126), ((490, 431), 70)
FULL_COUNTERS = WHEELS.places(Speed=(on_dial(FULL_DIALS["speed"], .45), "speed"), Battery=(on_dial(FULL_DIALS["battery"], .42), "large"), RangeCounter=(on_dial(FULL_DIALS["battery"], .775), "range"),
                              PowerCounter=(on_dial(FULL_HORIZON, .66), "small"), Clock=((108, 266), "small"), Outside=(on_dial(FULL_DIALS["outside"], .46), "tiny"),
                              TripCounter=((1492, 262), "medium"), Odometer=((1492, 354), "medium"), SpeedLimit=((432, 419), "limit"))
LAMP_ORDER = "low", "side", "high", "fog", "hold", "wheel", "belt", "brake"
WARNINGS = "snow", "battery", "cup", "tire"


def lamp_places(room):
    """Three rows of four windows, the warnings in the lowest: the lamps, and the warnings."""
    left, top, width, height = room
    places = {name: (round(left + 8 + (at % 4 + .5) * (width - 16) / 4), round(top + 7 + (at // 4 + .5) * (height - 14) / 3)) for at, name in enumerate(LAMP_ORDER + WARNINGS)}
    return [{name: places[name] for name in names} for names in (LAMP_ORDER, WARNINGS)]


FULL_ROOM, PANEL_ROOM = (676, 352, 248, 119), (181, 441, 214, 98)
LAMP, TURN, GEAR = (56, 32), 38, {"full": (58, 40), "panel": (40, 36)}
(FULL_LAMPS, FULL_WARNINGS), (PANEL_LAMPS, PANEL_WARNINGS) = lamp_places(FULL_ROOM), lamp_places(PANEL_ROOM)
FULL_TURNS, PANEL_TURNS = {"left": (686, 38), "right": (914, 38)}, {"left": (120, 27), "right": (456, 27)}
FULL_GEARS, PANEL_GEARS = (684, 492), (208, 393)
FULL_WINDOW, PANEL_WINDOW, FULL_DOORS, PANEL_DOORS = ((1492, 484), 74), ((526, 56), 38), (1492, 118), (50, 56)


def on(scale, value):
    return scale[0] * value + scale[1]


PANEL_COUNTERS = WHEELS.places(Speed=(on_dial(PANEL_DIALS["speed"], .42), "panel_speed"), TripCounter=((324, 568), "small"), Battery=(on_dial(PANEL_DIALS["battery"], .50), "small"),
                               PowerCounter=(on_dial(PANEL_HORIZON, .64), "tiny"), RangeCounter=((86, 558), "small"), Outside=((490, 558), "small"), SpeedLimit=((288, 318), "limit"))
NIGHT = brighter(dict(light1="-.45,-.72,.62", size1=".50,.16", colour1="2.9,.42,.25", light2=".94,-.05,.55", size2=".09,.6", colour2="1.5,.30,.19", room=".016,.006,.004", ceiling=".16,.045,.028", eye="900."), 2.5)
DAY = dict(light1="-.45,-.72,.62", size1=".50,.16", colour1="7.4,7.2,6.8", light2=".94,-.05,.55", size2=".09,.6", colour2="3.0,3.3,3.8", room=".055,.06,.066", ceiling=".60,.62,.64", eye="900.")


def shapes(theme):
    shine = ("rgba(255,200,180,.06)" if theme["glow"] else "rgba(255,255,255,.16)"), "rgba(255,255,255,0)"
    return ("<defs>" + linear("bezel", *theme["bezel"], to="x2='.5' y2='1'") + linear("lip", *reversed(theme["bezel"]), to="x2='.4' y2='1'") + linear("sky", *theme["sky"])
            + linear("ground", *theme["ground"]) + radial("face", (0, theme["face"][0], 1), (1, theme["face"][1], 1)) + linear("screw", *theme["screw"])
            + linear("glass", *shine, to="x2='.35' y2='.6'")
            + f'<filter id="crackle" x="0" y="0" width="100%" height="100%"><feTurbulence type="turbulence" baseFrequency=".34 .38" numOctaves="2" seed="8" result="n"/>'
            f'<feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="{theme["light"]}" lighting-color="{theme["shine"]}"><feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting></filter>'
            '<filter id="lit" filterUnits="userSpaceOnUse" x="-50" y="-50" width="1700" height="700"><feGaussianBlur stdDeviation="6" result="far"/><feGaussianBlur in="SourceGraphic" stdDeviation="1.6" result="near"/>'
            '<feMerge><feMergeNode in="far"/><feMergeNode in="near"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity=".75"/></filter></defs>')


LAMPLIT = " float pool=0.; for(int i=0;i<%d;i++){ vec2 d=(p.xy-vec2(%.1f+%.1f*float(i),-14.))/vec2(%.1f,300.); pool+=exp(-dot(d,d)*2.2); } m.colour*=.55+1.55*pool;"
WORN = "float c=cloud(p.xy*.10+3.); m.colour*=.85+.3*cloud(p.xy*.015); if(c>.81){ m.colour=vec3(.34,.34,.33); m.metal=1.; m.coat=0.; m.rough=.34; }"
CHIPPED = "float edge_=smoothstep(.10,.55,1.-normal(p-vec3(0.,0.,3.2)).z), c=cloud(p.xy*.045+8.), fine_=noise(p.xy*.55); if(edge_*(.25+1.05*c+.30*fine_)>.80||c>.86){ m.colour=vec3(.58,.58,.57); m.metal=1.; m.coat=0.; m.rough=.32; }"
EXTRA = {"wrinkle": kind("#4d5250", 0, .40, .25, more=WORN), "housing": kind("#1b1d1e", .35, .40, .15, grain=4, amount=.05, more=CHIPPED), "placard": kind("#101112", 0, .4, .2, painted=True), "drum": kind("#121314", 0, .5, painted=True)}


def scale(dial, angles, theme, fine, numbers, size, bands, reach=.67):
    centre, radius = dial
    marks = ticks(centre, radius * .95, radius * .885, [on(angles, value) for value in fine], max(1.3, radius / 99), theme["ink"])
    marks += ticks(centre, radius * .95, radius * .82, [on(angles, value) for value in numbers], max(3, radius / 40), theme["ink"])
    marks += "".join(type_(str(value).replace("-", "\u2212"), (x, y + 1), size, theme["ink"], 650, 78) for value in numbers for x, y in (point(centre, radius * reach, on(angles, value)),))
    return lit(theme, marks) + "".join(arc(centre, radius * .97, on(angles, first), on(angles, last), max(3.5, radius * .035), colour) for first, last, colour in bands)


PANEL_LAMP = (48, 25)
GREEN, RED = "#48d27c", "#e2321f"
COLOURS = {"low": GREEN, "side": GREEN, "high": BLUE, "fog": AMBER, "hold": GREEN, "wheel": BLUE, "belt": RED, "snow": "#4fb4ff", "battery": RED, "flat": RED, "cup": AMBER, "tire": AMBER}


def roundness(width, height):
    shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .85), (.32, .05), (.68, .05), (1, .85)))
    return svg(width, height, f'<defs><linearGradient id="roll" x1="0" y1="0" x2="0" y2="1">{shade}</linearGradient></defs><rect width="{width}" height="{height}" fill="url(#roll)"/>')


MOST_POWER, BALL, PANEL_BALL, SINKS = 84, .80, .655, .0080


def horizon_window(dial):
    (x, y), radius = dial
    reach = round(radius * (PANEL_BALL if dial == PANEL_HORIZON else BALL))
    return x - reach, y - reach, 2 * reach, 2 * reach


def ball(dial, theme):
    """The strip that sinks with power and rises while charging, with the power written on it."""
    radius = dial[1]
    size, step = horizon_window(dial)[2], radius * SINKS
    length = round(size + 2 * MOST_POWER * step)
    middle, level, ink = size / 2, length / 2, theme["ink"]
    drawn = (f'<rect width="{size}" height="{level}" fill="url(#sky)"/><rect y="{level}" width="{size}" height="{level}" fill="url(#ground)"/><path d="M0 {level}H{size}" stroke="{ink}" stroke-width="3"/>'
             + "".join(f'<path d="M{middle} {level}L{middle + ray * radius * .55} {level + radius * 1.2}" stroke="{ink}" stroke-width="1" opacity=".28"/>' for ray in range(-5, 6)))
    for value in range(-80, 81, 10):
        if not value:
            continue
        y, long = level - value * step, radius * (.23 if value % 20 == 0 else .12)
        drawn += f'<path d="M{middle - long} {y}h{2 * long}" stroke="{ink}" stroke-width="2"/>'
        if value % 20 == 0 and radius > 100:
            drawn += "".join(type_(kilowatts_at(value), (middle + side * 47, y + 1), 15, ink, 600, 85) for side in (-1, 1))
    return svg(size, length, shapes(theme) + drawn), size, length


FLAGS = {"hood": (0, -60), "left_front": (-37, -9), "right_front": (37, -9), "left_back": (-37, 38), "right_back": (37, 38), "trunk": (0, 80)}
FLAG = (54, 21)
FLAG_NAMES = {"hood": "HOOD", "left_front": "LF", "right_front": "RF", "left_back": "LR", "right_back": "RR", "trunk": "TRUNK"}


class Cockpit(Real, DrawnLook):
    sidebar_trim = "dark steel"
    name, title, fonts, wheels, dials, passes = "cockpit", "COCKPIT", {"Saira": "saira.ttf"}, WHEELS, DIALS, 120
    themes = {mode: theme | {"shines": theme["glow"]} for mode, theme in THEMES.items()}
    places = {name: (dials["speed"], dials["battery"], dials.get("outside")) for name, dials in (("full", FULL_DIALS), ("panel", PANEL_DIALS))}
    full = Layout("full", FULL, FULL_COUNTERS, FULL_LAMPS, 16, FULL_TURNS, 27, (), (*FULL_GEARS, *GEAR["full"]), FULL_WINDOW, FULL_DOORS,
                  {"TemperatureNeedle": (FULL_DIALS["outside"][0], on(OUTSIDE, COLDEST)), "BatteryNeedle": (FULL_DIALS["battery"][0], BATTERY[1]), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0), **dict.fromkeys(("LimitStop", "LitStop", "SpeedNeedle"), (FULL_DIALS["speed"][0], SPEED[1]))}, warnings=FULL_WARNINGS)
    panel = Layout("panel", PANEL, PANEL_COUNTERS, PANEL_LAMPS, 15, {"left": (42, 148), "right": (534, 148)}, 27, (), (*PANEL_GEARS, *GEAR["panel"]), ((519, 58), 48), (57, 58),
                   {"BatteryNeedle": (PANEL_DIALS["battery"][0], BATTERY[1]), **dict.fromkeys(("LimitStop", "LitStop", "SpeedNeedle"), (PANEL_DIALS["speed"][0], SPEED[1]))}, warnings=PANEL_WARNINGS)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return shapes(theme) + SHADE

    def square(self, s, dial, corner=.42):
        """The square housing with its corners cut off, and the round instrument in it."""
        (x, y), r = dial
        reach = r * 1.13
        cut = reach * corner
        with s.near(x - reach - 3, y - reach - 3, 2 * reach + 6, 2 * reach + 6):
            s.poly([(x - reach + cut, y - reach), (x + reach - cut, y - reach), (x + reach, y - reach + cut), (x + reach, y + reach - cut), (x + reach - cut, y + reach), (x - reach + cut, y + reach), (x - reach, y + reach - cut), (x - reach, y - reach + cut)], -20, 11, "housing", 2, 3.5)
        s.code[-2] = s.code[-2].replace("h=U(h,vec2(", f"h=U(h,vec2(max({r * .99:.1f}-length(q-{v2(x, y)}),", 1).replace(",3.50),", ",3.50)),", 1)
        for side in (-1, 1):
            for end in (-1, 1):
                s.screw(x + side * reach * .815, y + end * reach * .815, max(4.5, r * .042), 11, "steel", (x * 37 + y * 53 + side * 20 + end * 50) % 180)
        s.gauge(x, y, r, "housing", "black dial", 0, 0, 12, lip="dark steel")

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        lamps = LAMPLIT % ((4, 110, 460, 190) if full else (2, 128, 320, 170))
        s = Forge(layout.size, self.light(theme), EXTRA | ({"wrinkle": EXTRA["wrinkle"] | {"more": WORN + lamps}} if night else {}), 1.35 if night else 0)
        s.board("wrinkle", "cloud(q*.30)*.9+cloud(q*.62+7.)*.55")
        plain, lit = theme | {"glow": False}, dict(shines=night)
        ink = theme["ink"]
        speed, battery, outside = self.places[layout.name]
        horizon_dial = FULL_HORIZON if full else PANEL_HORIZON
        if full:
            for x in (208, 1392):
                s.add(f"max(abs(q.x-{x}.)-1.6,p.z-1.)", "matt black")
            for x in (16, 192, 224, 1376, 1408, 1584):
                for y in (18, 582):
                    s.screw(x, y, 7.5, 2, "steel", (x * 3 + y) % 180)
        else:
            for x in (14, 562):
                s.screw(x, 584, 6.5, 2, "steel", x % 90)
        for dial in (speed, battery, horizon_dial, layout.window, (layout.doors, layout.window[1])) + ((CLOCK, outside) if full else ()):
            self.square(s, dial)
        title = lambda text, at, size: s.print(type_(text, at, size, theme["dim"], 600, 90, size * .1), **lit)
        def face(dial, angles, fine, numbers, size, bands, reach=.67):
            s.print(scale(dial, angles, plain, fine, numbers, size, bands, reach), **lit)
        (x, y), r = speed
        face(speed, SPEED, range(0, 241, 5), range(0, 241, 20), r / 6, ((0, 130, theme["fine"]), (130, 200, "#e9b22f"), (200, 240, theme["ring"])))
        title("KM/H", (x, y - r * .32), r * .09)
        title("MAX", (x, 447 if full else 345), 12.5 if full else 11)
        (x, y), r = battery
        face(battery, BATTERY, range(0, 101, 2 if full else 10), range(0, 101, 20) if full else (20, 50, 80), 33 if full else 17, ((0, 15, theme["ring"]), (15, 25, "#e9b22f"), (25, 100, theme["fine"])), .67 if full else .60)
        title("BATTERY %" if full else "BATTERY", (x, y + r * (-.32 if full else .84)), 18 if full else 9.5)
        if full:
            title("RANGE KM", (x, y + r * .613), 12)
            (x, y), r = outside
            face(outside, OUTSIDE, range(COLDEST, WARMEST + 1, 5), range(COLDEST, WARMEST + 1, 20), 18, ((COLDEST, 3, theme["cold"]),), .58)
            title("OUTSIDE °C", (x, y + r * .755), 10)
            c, r = CLOCK
            s.print(ticks(c, r * .94, r * .86, range(0, 360, 6), 1.3, ink) + ticks(c, r * .94, r * .8, range(0, 360, 30), 3.4, ink) + "".join(type_(str(h), point(c, r * .62, h * 30), 21, ink, 650, 80) for h in (12, 3, 6, 9)), **lit)
        (x, y), r = horizon_dial
        title("POWER", (x, y - r * .885), max(8, r * .092))
        for name, (_, (x, y, w, h)) in layout.counters.items():
            if name.startswith("Lit"):
                continue
            standing = not any(math.dist((x + w / 2, y + h / 2), c) < r for c, r in (speed, battery, horizon_dial) + ((outside,) if full else ()))
            s.slot((x - 1, y - 1, w + 2, h + 2), "dark steel", 4 if full else 3, 5 if standing else -4, 2.5, "drum", 5)
        for text, (x, y), size in ((("TRIP KM", (1492, 226), 13), ("TOTAL KM", (1492, 318), 13)) if full else (("TRIP KM", (234, 568), 10), ("RANGE KM", (86, 533), 10), ("OUTSIDE °C", (490, 533), 10))):
            w = len(text) * size * .62 + 18
            s.plate((x - w / 2, y - size * .8, w, size * 1.6), "placard", None, 4, (), 2.5)
            s.print(type_(text, (x, y + 1), size, ink, 600, 90, 1.4), **lit)
        x, y, w, h = FULL_ROOM if full else PANEL_ROOM
        s.parts.append(("lamps", "box", (x, y, w, h)))
        s.box(x, y, w, h, -4, 10, "housing", 7, 2.5)
        lw, lh = LAMP if full else PANEL_LAMP
        for lx, ly in (layout.lamps | layout.warnings).values():
            s.windows.append((lx - lw / 2, ly - lh / 2, lw, lh, 0))
            s.box(lx - lw / 2 - 1.5, ly - lh / 2 - 1.5, lw + 3, lh + 3, 0, 12, "satin", 4, 1)
            s.box(lx - lw / 2 + 1, ly - lh / 2 + 1, lw - 2, lh - 2, 0, 13.5, "glass", 3, 1.6)
        x, y, step, tall = layout.gears
        s.slot((x, y, 4 * step, tall), "housing", 7, 10, 3, "glass", 8)
        for lx, ly in layout.turns.values():
            s.well(lx, ly, 22, "dark steel", 9, 5)
            s.print(circle(lx, ly, 23, fill="#0b0c0d"))
        return s

    stop_lies_low = True
    tile_view = (222, 50, 420)

    def lamp_size(self, radius):
        return {16: LAMP, 15: PANEL_LAMP}.get(radius) or super().lamp_size(radius)

    def lamp(self, name, radius, theme, on):
        if name in ("left", "right"):
            return Real.lamp(self, name, radius * .82, theme, on)
        w, h = LAMP if radius == 16 else PANEL_LAMP
        colour, known = COLOURS.get(name, RED), name in COLOURS
        tint = "#120a05" if on and colour != RED and colour != BLUE else "#fff" if on else theme["dark"]
        mark = icon(name, (0, 0), h * .94, tint, 3.4) if known else type_("BRAKE", (0, 1), h * .45, tint, 700, 85, 1)
        if not on:
            return mark
        glow = f'<radialGradient id="behind{name}"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        return shining(rect(2 - w / 2, 2 - h / 2, w - 4, h - 4, rx=3, fill=colour)) + glow + rect(2 - w / 2, 2 - h / 2, w - 4, h - 4, rx=3, fill=f"url(#behind{name})") + mark

    def gear(self, letter, width, height, theme, chosen):
        if not chosen:
            return type_(letter, (0, 1), height * .56, theme["dim"], 600, 90, extra='opacity=".7"')
        return shining(rect(3 - width / 2, 1 - height / 2, width - 6, height - 2, rx=3, fill=theme["tip"])) + type_(letter, (0, 1), height * .78, "#120a05", 750, 90)

    def paint_of(self, theme, face):
        return (theme["ink"], "#0b0b0b") if face else (theme["wheel"], theme["ink"])

    def wheel(self, width, height, theme, face):
        return rect(0, 0, width, height, fill="#000") + rect(.7, 0, width - 1.4, height, fill=self.paint_of(theme, face)[0])

    def number(self, sign, width, height, theme, face):
        return type_("−" if sign == "-" else sign, (0, height * .04), height * .80, self.paint_of(theme, face)[1], 600, 80)

    def between(self, sign, kind, width, height, theme):
        return type_(sign, (0, 0), height * .80, theme["ink"], 600, 80)

    def warned(self, number, box, colour):
        return in_a_bright_window(number, box, colour)

    def roundness(self, width, height):
        return roundness(width, height)

    def columns(self, layout, theme):
        dial = FULL_HORIZON if layout.name == "full" else PANEL_HORIZON
        (left, top, size, _), (x, y), r = horizon_window(dial), dial[0], dial[1]
        drawn, _, length = ball(dial, theme)
        name = f"horizon-{layout.name}-{'Night' if theme['shines'] else 'Day'}"
        half, part = size / 2, r / 126
        low = half + r * .44
        s = Forge((size, size), dict(self.light(theme), eye="700."), EXTRA)
        s.add(f"ext(max({half - 5 * part:.1f}-length(q-{v2(half, half)}),length(q-{v2(half, half)})-{half + 3 * part:.1f}),p.z,-10.,8.,3.)", "matt black")
        s.ring(half, half, half - 9 * part, half - 4 * part, -10, 9, "dark steel", 2)
        s.add(f"max(ext(max({low:.1f}-q.y,length(q-{v2(half, half)})-{half - 2:.1f}),p.z,-10.,7.,1.5),-1e3)", "housing")
        x0, y0, w0, h0 = layout.counters["PowerCounter"][1]
        s.slot((x0 - left - 1, y0 - top - 1, w0 + 2, h0 + 2), "dark steel", 3, 9, 2, "matt black", 2)
        s.kinds["wings"] = kind(theme["tip"], 0, .35, .5, more="m.shine=m.colour*.55;" if theme["shines"] else "")
        for side in (-1, 1):
            a, b, c = (half + side * 80 * part, half), (half + side * 40 * part, half), (half + side * 26 * part, half + 15 * part)
            for p, q in ((a, b), (b, c)):
                s.add(f"length(vec2(seg(q,{v2(*p)},{v2(*q)}),p.z-12.))-{3.2 * part:.2f}", "wings")
        s.disc(half, half, 4.2 * part, 8, 15, "wings", 1.5)
        around = shown(s.picture(name, 100, cut=True), 0, 0, size, size)
        shade = f'<radialGradient id="round{name}"><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-opacity=".62"/></radialGradient><radialGradient id="gloss{name}" cx=".36" cy=".26" r=".5"><stop offset="0" stop-color="#fff" stop-opacity="{.10 if theme["shines"] else .34}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        corners = (f'<mask id="corners{name}">{rect(0, 0, size, size, fill="#fff")}{circle(half, half, half - 3, fill="#000")}</mask><g mask="url(#corners{name})"><g transform="translate({-left} {-top})">{self.background(theme, layout)}</g></g>')
        front = corners + shade + circle(half, half, half - 4, fill=f"url(#round{name})") + circle(half, half, half - 4, fill=f"url(#gloss{name})") + around
        return {"HorizonBall": Column((left, top, size, size), length, drawn, front)}

    def hands(self, layout, theme):
        light, night = self.light(theme), theme["shines"]
        speed, battery, outside = self.places[layout.name]
        def one(name, length, wide, hub):
            return hand(f"cockpit-{layout.name}-{name}-{night}", length, wide, hub, light, theme["needle"], "dark steel", .55 if night else None, .2, .42)
        def striped(r, lit=False):
            """While the car is too fast, it shines the same by day and by night."""
            shine = "m.shine=m.colour*1.1;" if lit else "m.shine=m.colour*.28;" if night else ""
            above, side, k = round(r * .90) + 3, 12, r / 198
            s = Forge((2 * side, above + 14), dict(DAY if lit else light, eye="500."), {"stripes": kind("#f3efe4", 0, .35, .4, more="float t=fract((p.x+p.y*1.6)/22.); if(t>.5) m.colour=vec3(.70,.02,.008);" + shine)}, exposure=1.05)
            s.poly([(side - 5.6 * k, above - 150 * k), (side, above - 176 * k), (side + 5.6 * k, above - 150 * k), (side + 3.4 * k, above), (side - 3.4 * k, above)], -2, 4, "stripes", 0, 1.4)
            return with_shadow(s.picture(f"barber-{layout.name}-{'lit' if lit else night}", 90, cut=True), side, above, 14)
        r = speed[1]
        found = {"LimitStop": striped(r), "LitStop": striped(r, lit=True), "SpeedNeedle": one("speed", r * .88, r * .075, r * .085), "BatteryNeedle": one("battery", battery[1] * .84, battery[1] * .075, battery[1] * .09)}
        return found | ({"TemperatureNeedle": one("outside", outside[1] * .84, 7, 7.5), "HourHand": one("hour", 44, 8, 6), "MinuteHand": one("minute", 66, 6, 6)} if layout.name == "full" else {})

    def echo(self, theme, step):
        return echo(RADAR_GREEN, "#eafff0", step)

    def scene(self, theme):
        name, light, green = "Night" if theme["shines"] else "Day", self.light(theme), RADAR_GREEN
        found = cockpit("", theme, True)
        behind = glass_of(f"cockpit-radar-{name}", light, green, .40) + noise(green, 11, 300) + own_ship("#eafff0")
        def windows(s):
            for x, y in FLAGS.values():
                w, h = FLAG
                s.slot((100 + x - w / 2, 100 + y - h / 2, w, h), "satin", 3, 5, 2, "matt black", 7)
        letters = "".join(type_(FLAG_NAMES[door], (x, y - 21), 14, theme["ink"], 650, 85, .8) for door, (x, y) in FLAGS.items())
        car = medal(f"cockpit-flags-{name}", light, ground="black dial", more=windows, printed=letters, glows=1.1 if theme["shines"] else False)
        def flag(door):
            (x, y), (w, h) = FLAGS[door], FLAG
            stripes = "".join(path(f"M{x - w + at * 12} {y + h / 2}l{h} {-h}h6l{-h} {h}Z", fill="#d8281a") for at in range(8))
            return f'<clipPath id="flag_{door}">{rect(x - w / 2, y - h / 2, w, h, rx=2)}</clipPath><g clip-path="url(#flag_{door})">{rect(x - w / 2, y - h / 2, w, h, fill="#f4ead6")}{stripes}{rect(x - w / 2, y - h / 2, w, 5, fill="#000", opacity=.45)}</g>'
        return dataclasses.replace(found, shapes=self.shapes(theme), behind=behind, car=car, doors={door: flag(door) for door in found.doors}, marks=[], echoes=[self.echo(theme, step) for step in range(1, 8)], strips={}, beam=beam(green, "#4fae74"))


if __name__ == "__main__":
    Cockpit().main(*sys.argv[1:])
