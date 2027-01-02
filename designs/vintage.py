"""The wooden dashboard of the late 1960s with real light: walnut in a stitched black pad, deep pods, chrome, drums and jewel lamps."""
import sys
import dataclasses
import math
from assembly import FULL, PANEL, Wheels
from drawing import circle, kilowatts_at, path, placed, rect, shining
from drawn_look import DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, hand, kind, made_hand, medal, shown, stops, v2
from looks import Look
from round_window import Strip
from scenes import COMPASS, MOST, STEP_OF_THE_COMPASS, compass_tape, vintage
from segments import DOOR_SIGNS, door_places
from vintage_lettering import written
from vintage_pictures import AMBER, GREEN, ICE, RED, SMALL_TITLE_ARC, SYMBOLS, THEMES, arc, point, roundness, scale, shared_shapes, walnut, words

LOOK, OWN = Look("vintage"), "vintage"
WHEELS = Wheels(OWN, {"small": (15, 22), "limit": (22, 33), "medium": (20, 30), "drum": (26, 38), "large": (34, 50)},
                faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}},
                between={"Clock": (2, "colon", .47)})
FIRST_ANGLE, NO_POWER, EMPTY = -120, -50, -125
RESTS = {"speed": FIRST_ANGLE, "power": NO_POWER + (-84) * 70 / 84, "battery": EMPTY, "temperature": EMPTY}


def on_dial(dial, up):
    (x, y), radius = dial
    return x, y + up * radius


FULL_DIALS = {"speed": ((478, 270), 192), "power": ((1122, 270), 192), "temperature": ((132, 296), 96), "battery": ((1468, 296), 96)}
UPPER, LOWER, ABOVE_UPPER, IN_SMALL_DIAL, BELOW_SMALL_HUB = -.31, .42, -.52, -.43, .385
FULL_LIMIT, PANEL_LIMIT = ((478, 448), 52), ((288, 376), 49)
FULL_COUNTERS = WHEELS.places(Speed=(on_dial(FULL_DIALS["speed"], LOWER), "large"), Odometer=(on_dial(FULL_DIALS["speed"], UPPER), "drum"),
                              TripCounter=(on_dial(FULL_DIALS["power"], UPPER), "drum"), PowerCounter=(on_dial(FULL_DIALS["power"], LOWER), "large"), RangeCounter=((1468, 113), "large"), Clock=((132, 113), "large"),
                               Battery=(on_dial(FULL_DIALS["battery"], IN_SMALL_DIAL), "medium"), Outside=(on_dial(FULL_DIALS["temperature"], IN_SMALL_DIAL), "medium"),
                               SpeedLimit=(FULL_LIMIT[0], "limit"))
FULL_LAMPS = {"low": (98, 450), "side": (166, 450), "high": (98, 510), "fog": (166, 510), "hold": (1434, 450), "belt": (1502, 450), "wheel": (1468, 510)}
MIDDLE, PANEL_MIDDLE = 800, 288
FULL_TURNS, PANEL_TURNS = {"left": (656, 50), "right": (944, 50)}, {"left": (54, 40), "right": (522, 40)}
FULL_WARNINGS = {name: (MIDDLE + side * (22 + 44 * at), 50) for side, names in ((-1, ("tire", "cup")), (1, ("battery", "snow"))) for at, name in enumerate(names)}
PANEL_WARNINGS = {"cup": (172, 504), "tire": (172, 549), "battery": (404, 504), "snow": (404, 549)}
# The turn signals are plain triangles in chrome, as in dashboards of 1967, drawn for the wide screens, by the radius that names their size.
FULL_TURN, PANEL_TURN = 25, 24
ARROWS = {FULL_TURN: 1, PANEL_TURN: .74}
ARROW = (-25, 0), (17, -21), (17, 21)
# The same with its chrome rim.
RIM_OF_ARROW = (-37, 0), (22, -29.5), (22, 29.5)
GEARS = {"large": 56, "small": 46}
FULL_GEARS, PANEL_GEARS = (MIDDLE - 2 * GEARS["large"], 420), (PANEL_MIDDLE - 2 * GEARS["small"], 430)
FULL_WINDOW, FULL_DOORS = ((MIDDLE, 350), 52), (MIDDLE, 202)
PANEL_DIALS = {"speed": ((288, 214), 172), "power": ((488, 430), 68), "battery": ((88, 430), 68)}
AT = {"full": {name: FULL_DIALS[name] for name in ("speed", "power", "temperature", "battery")}, "panel": {name: PANEL_DIALS[name] for name in ("speed", "power", "battery")}}
# How far the gold edge of a small window reaches, in radii of the window.
BRAKE = (86, 30)
BRAKE_BOX = (MIDDLE - BRAKE[0] // 2, 251, *BRAKE)
PANEL_COUNTERS = WHEELS.places(Speed=(on_dial(PANEL_DIALS["speed"], LOWER), "large"), TripCounter=(on_dial(PANEL_DIALS["speed"], UPPER), "drum"),
                                RangeCounter=((88, 556), "drum"), Outside=((488, 556), "drum"), Battery=(on_dial(PANEL_DIALS["battery"], IN_SMALL_DIAL), "small"), PowerCounter=(on_dial(PANEL_DIALS["power"], BELOW_SMALL_HUB), "small"),
                                SpeedLimit=(PANEL_LIMIT[0], "limit"))
PANEL_LAMPS = {"low": (219, 504), "side": (265, 504), "high": (311, 504), "fog": (357, 504), "hold": (219, 549), "wheel": (265, 549), "belt": (311, 549), "brake": (357, 549)}
NIGHT = brighter(dict(light1="-.42,-.74,.62", size1=".50,.18", colour1="2.5,1.75,1.05", light2=".94,-.05,.55", size2=".09,.6", colour2=".8,1.0,1.4", room=".013,.011,.010", ceiling=".13,.095,.06", eye="900."), 1.9)
DAY = dict(light1="-.42,-.74,.62", size1=".50,.18", colour1="7.4,7.1,6.5", light2=".94,-.05,.55", size2=".09,.6", colour2="3.0,3.2,3.6", room=".055,.057,.06", ceiling=".64,.64,.64", eye="900.")
LACQUERED = ("float bend=cloud(p.xy*vec2(.006,.018)+3.), flame=sin((p.y+bend*150.+cloud(p.xy*vec2(.003,.03))*60.)*.085); float figure=smoothstep(.15,1.,flame)*.55+smoothstep(.55,.95,cloud(p.xy*vec2(.010,.055)+17.))*.45;"
             " m.colour=mix(m.colour,m.colour*vec3(.30,.20,.15),clamp(figure,0.,1.)*.88); m.colour*=vec3(1.12,.90,.74);")
PITTED = "float pits=noise(p.xy*1.1+4.)*smoothstep(.45,.8,cloud(p.xy*.05+9.)); if(pits>.70){ m.colour=vec3(.16,.12,.09); m.metal=.3; m.rough=.6; } m.colour*=.80+.24*cloud(p.xy*.09);"
EXTRA = {"pad": kind("#1b1a19", 0, .62, .05), "lip": kind("#121110", 0, .42, .12), "gold": kind("#d8a951", 1, .16, grain=1, amount=.04), "walnut": kind("#7a5236", 0, .30, .85, painted=True, worn=LACQUERED), "chrome": kind("#e6e8ea", 1, .08, more=PITTED), "face": kind("#24211e", 0, .55, painted=True),
         "drum": kind("#17181a", 0, .5, painted=True), "thread": kind("#8d8574", 0, .7), "satin": kind("#d5d2ca", 0, .34, .5), "red ring": kind("#c42318", 0, .3, .6, painted=True)}
FULL_WOOD, PANEL_WOOD = (8, 8, 1584, 584, 46), (2, 2, 572, 596, 34)


def speed_angle(speed):
    return FIRST_ANGLE + speed


def counter_title(dial, up, title, theme):
    return words(on_dial(dial, up), title, 13, theme["dim"], spacing=1.5)


def power_angle(power):
    return NO_POWER + power * (170 if power > 0 else 70) / 84


def battery_angle(percent):
    return EMPTY - 1.1 * percent


def temperature_angle(degrees):
    return EMPTY - 110 * (degrees + 20) / 60


def needle_size(radius):
    """Length and half width of the needle."""
    return round(radius * (.90 if radius > 100 else .74)), round(radius * (.135 if radius > 100 else .19))


# Six lamps in one chrome frame, by layout: the width and height of a lamp, and the gap between two.
PLATE, FRAME = {"full": (46, 32, 3), "panel": (21, 19, 2)}, 4


class Vintage(Real, DrawnLook):
    sidebar_trim = "chrome"
    name, title, fonts, wheels, passes = "vintage", "CLASSIC", {"Saira": "saira.ttf"}, WHEELS, 130
    sidebar_board, tile_view = "walnut", (278, 60, 400)

    def finish_sidebar(self, board, width, height):
        board.print(walnut((142, 102, 70), width, height))

    # The power is left out: it turns further for driving than for charging, as the helper does without being told.
    dials = "speed 0 240 240 battery 0 100 -110 temperature -20 40 -110"
    themes = {mode: theme | {"shines": bool(theme["glow"])} for mode, theme in THEMES.items()}
    needles_at = lambda dials: {f"{name.title()}Needle": (dials[name][0], NO_POWER if name == "power" else RESTS[name]) for name in dials} | dict.fromkeys(("LimitStop", "LitStop"), (dials["speed"][0], FIRST_ANGLE))
    full = Layout("full", FULL, FULL_COUNTERS, FULL_LAMPS, 23, FULL_TURNS, FULL_TURN, (), (*FULL_GEARS, GEARS["large"], GEARS["large"]), FULL_WINDOW, FULL_DOORS, needles_at(AT["full"]), BRAKE_BOX, warnings=FULL_WARNINGS, warning_radius=18)
    panel = Layout("panel", PANEL, PANEL_COUNTERS, PANEL_LAMPS, 16, PANEL_TURNS, PANEL_TURN, (), (*PANEL_GEARS, GEARS["small"], GEARS["small"]), ((528, 143), 36), (47, 136), needles_at(AT["panel"]), warnings=PANEL_WARNINGS, warning_radius=16)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return shared_shapes(theme) + SHADE

    def columns(self, layout, theme):
        return {}

    def pod(self, s, dial, marks, theme):
        """A deep funnel of black vinyl with a gold edge; a chrome ring and the dial lie at its bottom."""
        (x, y), r = dial
        out, chrome, deep = r * 1.2, r * 1.055, 26 if r > 100 else 15
        s.holes.append((x, y, out * .995))
        s.parts.append((f"pod at {round(x)},{round(y)}", "circle", (x, y, out)))
        with s.near(x, y, out + 3):
            s.ring(x, y, out - max(4, r * .025), out, -60, 9, "gold", 2.2, "")
            s.code.append(f"{{ float l=length(q-{v2(x, y)}); float slope=-{deep:.1f}+(l-{chrome:.1f})*{(deep + 5) / (out - chrome - 4):.3f}; h=U(h,vec2(max(max(p.z-slope-cloud(q*.7)*.35,l-{out - 3:.1f}),{chrome - 3:.1f}-l)*.62,{s.of('lip')}.)); }}")
            s.ring(x, y, r * 1.0, chrome, -90, -deep + 3, "chrome", 3)
            s.disc(x, y, r * 1.01, -90, -deep - 6, "face", .3)
        s.print(circle(x, y, r * 1.0, fill="#24211e" if not theme["shines"] else "#06130d"))
        s.print(marks, shines=theme["shines"])

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), EXTRA, 1.25 if night else 0)
        s.board("pad", "cells(q*.20)*1.5+cells(q*.42)*.5")
        plain, ink = theme | {"glow": 0}, theme["ink"]
        x, y, w, h, corner = FULL_WOOD if full else PANEL_WOOD
        dials = AT[layout.name]
        s.print(f'<g>{walnut((142, 102, 70) if not night else (126, 84, 52), width, height)}</g>')
        inside = f"box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2 - 3, h / 2 - 3)},{corner - 3}.)"
        s.add(f"max(ext({inside},p.z-cloud(q*vec2(.02,.22))*.16,-20.,4.,.6)*.85,HI(q))", "walnut")
        s.add(f"ext(abs({inside}-1.5)-{2.6 if full else 2.0}, p.z,-20.,7.,1.8)", "gold")
        def dial_ink(centre, r, angle_of, fine, coarse, size, named=None, number=abs):
            return scale(centre, r, plain, angle_of, fine, coarse, size, named, number)
        for name, (c, r) in dials.items():
            if name == "speed":
                marks = dial_ink(c, r, speed_angle, range(0, 241, 2), range(0, 241, 20), max(15, r * .165)) + words((c[0], c[1] + r * .205), "KM/H", max(11, r * .068), theme["dim"], spacing=1.5) + arc(c, r * .955, speed_angle(130), speed_angle(240), r * .022, RED)
                marks += counter_title(dials["speed"], ABOVE_UPPER, "TOTAL KM" if full else "TRIP KM", plain)
            elif name == "power":
                marks = dial_ink(c, r, power_angle, range(-80, 81, 4), range(-80, 81, 20 if r > 100 else 40), max(15, r * .165), number=kilowatts_at) + words((c[0], c[1] + r * .74), "POWER", max(12, r * .085), ink, spacing=1.5) + arc(c, r * .955, power_angle(-84), power_angle(0), r * .022, GREEN) + arc(c, r * .955, power_angle(70), power_angle(84), r * .022, RED)
                if full:
                    marks += counter_title(dials["power"], ABOVE_UPPER, "TRIP KM", plain)
            else:
                title, angle, fine, coarse, named, warned = ("BATTERY %", battery_angle, range(0, 101, 10), (0, 50, 100), {0: "E", 100: "F"}, (0, 15)) if name == "battery" else ("OUTSIDE °C", temperature_angle, range(-20, 41, 5), (-20, 10, 40), {-20: "-20", 40: "40"}, (-20, 3))
                step = SMALL_TITLE_ARC / 9
                first = -step * (len(title) - 1) / 2
                marks = "".join(words(point(c, r * .82, first + step * i), letter, r * .17, ink, first + step * i) for i, letter in enumerate(title))
                marks += arc(c, r * .93, -128, -62, 1.4, ink) + arc(c, r * .93, 62, 128, 1.4, ink) + dial_ink(c, r, angle, fine, coarse, r * .25, named) + arc(c, r * .95, *map(angle, warned), r * .05, RED if name == "battery" else ICE)
            self.pod(s, (c, r), marks, theme)
        deep = lambda box: next((-(26 if r > 100 else 15) - 6 for (c, r) in dials.values() if math.dist((box[0] + box[2] / 2, box[1] + box[3] / 2), c) < r), None)
        for name, (_, box) in layout.counters.items():
            if name.startswith("Lit") or name == "SpeedLimit":
                continue
            x, y, w, h = box
            floor = deep(box)
            tall = 0 if floor is not None else 18
            s.slot((x - 1, y - 1 - tall, w + 2, h + 2 + tall), "chrome" if floor is None else "satin", 4.5 if w > 60 else 3.2, 9 if floor is None else floor + 7, 4, "drum", 6)
            s.print(rect(x - 1, y - 1 - tall, w + 2, h + 2 + tall, fill="#0a0a0b"))
            s.glow += rect(x - 1, y - 1 - tall, w + 2, h + 2 + tall, fill="#000") if night else ""
            if tall:
                s.print(words((x + w / 2, y - 9), {"RangeCounter": "RANGE KM", "Clock": "CLOCK", "Outside": "OUTSIDE °C"}[name], 13, theme["dim"], spacing=1), shines=night)
        (x, y), r = FULL_LIMIT if full else PANEL_LIMIT
        k = r / 52
        s.parts.append(("limit", "circle", (x, y, r)))
        with s.near(x, y, r + 3):
            s.disc(x, y, r - 1, -60, 5, "lip", 1.5)
            s.ring(x, y, 48.5 * k, 52 * k, -60, 14, "gold", 2)
            s.ring(x, y, 42.5 * k, 47.5 * k, -60, 11, "red ring", 2.4)
            s.disc(x, y, 43 * k, -60, 7, "face", .5)
        s.print(circle(x, y, 48 * k, fill="#c42318"), shines=night)
        s.print(circle(x, y, 42.5 * k, fill="#24211e" if not night else "#06130d"))
        s.glow += circle(x, y, 42.5 * k, fill="#000") if night else ""
        s.print(words((x, y - 31.5 * k), "LIMIT", 11 * k, ink, spacing=1), shines=night)
        x, y, w, h = layout.counters["SpeedLimit"][1]
        s.slot((x - 1, y - 1, w + 2, h + 2), "chrome", 3, 12, 3, "drum", 5)
        s.print(rect(x - 1, y - 1, w + 2, h + 2, fill="#0a0a0b"))
        if night:
            s.glow += rect(x - 1, y - 1, w + 2, h + 2, fill="#000")
        s.gauge(*layout.window[0], layout.window[1], "gold", "face", .15, 0, 7, lip="chrome")
        if night:
            s.glow += circle(*layout.window[0], layout.window[1], fill="#000")
        a, t, step, tall = layout.gears
        s.slot((a, t, 4 * step, tall), "chrome", 5, 10, 6, "drum", 7)
        s.print(rect(a, t, 4 * step, tall, fill="#0a0a0b"))
        if layout.brake:
            x, y, w, h = layout.brake
            s.slot((x + 3, y + 3, w - 6, h - 6), "chrome", 3.5, 9, 6, "glass", 6)
            s.print(rect(x + 3, y + 3, w - 6, h - 6, fill="#101113"))
        for name, at in layout.turns.items():
            arrow = lambda points: [(at[0] + (x if name == "left" else -x) * ARROWS[layout.turn_radius], at[1] + y * ARROWS[layout.turn_radius]) for x, y in points]
            for points, high, kind_, round_, soft in ((RIM_OF_ARROW, 10, "chrome", 2, 4), (ARROW, 11, "glass", 1, 1)):
                s.poly(arrow(points)[::1 if name == "left" else -1], -20, high, kind_, round_, soft)
            s.print(path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in arrow(ARROW)) + "Z", fill="#0b0c0d"))
        for places, r in ((layout.lamps, layout.lamp_radius), (layout.warnings, layout.warning_radius)):
            for at in places.values():
                s.well(*at, r - 1, "chrome", 11, 4.5 if r > 20 else 3)
                s.print(circle(*at, r, fill="#0b0c0d"))
        return s

    def door_plate(self, layout, theme, lit):
        """The lamps of the doors around the middle of their frame, all dark or all lit."""
        wide, high, gap = PLATE[layout.name]
        half = (3 * wide + 2 * gap) / 2 + FRAME, (2 * high + gap) / 2 + FRAME
        places = door_places(wide + gap, high + gap)

        def plate(s, hub):
            box = lambda x, y, across, down, *more: s.box(hub[0] + x - across, hub[1] + y - down, 2 * across, 2 * down, -6, *more)
            box(0, 0, *half, 8, "frame", 6, 3)
            for x, y in places.values():
                box(x, y, wide / 2, high / 2, 9.5, "lamp", 2.5, 1)
        glass = kind("#c81a10", 0, .15, .8, more="m.shine=vec3(.75,.05,.02);") if lit else kind("#14100e", 0, .08, .9)
        side, up = (math.ceil(size) + 8 for size in half)
        drawn = made_hand(f"vintage-plate-{layout.name}-{lit}-{theme['shines']}", self.light(theme), side, up, up, {"frame": kind("#dfe1e4", 1, .08), "lamp": glass}, plate).drawn
        return drawn + "".join(words((x, y + 1), DOOR_SIGNS[name], high * .62, "#fff" if lit else "#8f857a", spacing=.6) for name, (x, y) in places.items())

    def background(self, theme, layout):
        return super().background(theme, layout) + moved(self.door_plate(layout, theme, False), layout.doors)

    def symbol(self, name, size, colour):
        return f'<g transform="translate({-size * .3} {-size * .2}) scale({size / 80})" fill="none" stroke="{colour}" color="{colour}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">{SYMBOLS[name][0]}</g>'

    def size_of_lamp(self, name, radius):
        k = ARROWS.get(radius)
        return (round(54 * k) * 2, round(32 * k) * 2) if k else super().size_of_lamp(name, radius)

    def lamp(self, name, radius, theme, on):
        """Pressed glass with a lamp behind it."""
        if name in ("left", "right"):
            shape = placed(path("M" + "L".join(f"{x} {y}" for x, y in ARROW) + "Z", fill=GREEN), 0, 0, ARROWS[radius])
            return f'<g transform="scale({1 if name == "left" else -1} 1)">{shining(shape)}</g>' if on else ""
        size, colour = radius * 2.35, SYMBOLS[name][1]
        if not on:
            return self.symbol(name, size, "#6a6c70")
        glass = f'<radialGradient id="lens{name}" cx=".5" cy=".42"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset=".35" stop-color="{colour}"/><stop offset="1" stop-color="{colour}" stop-opacity=".55"/></radialGradient>'
        return glass + shining(circle(0, 0, radius - 2, fill=colour, opacity=.8)) + circle(0, 0, radius - 1.5, fill=f"url(#lens{name})") + self.symbol(name, size, "#fff")

    def brake(self, width, height, theme, on):
        text = words((0, 1), "BRAKE", height * .55, "#fff" if on else "#6a6c70", spacing=1.5)
        return shining(rect(5 - width / 2, 5 - height / 2, width - 10, height - 10, rx=4, fill=RED)) + text if on else text

    def gear(self, letter, width, height, theme, chosen):
        if not chosen:
            return words((0, 0), letter, height * .56, "#8f8d86")
        return shining(rect(4 - width / 2, 4 - height / 2, width - 8, height - 8, rx=5, fill=AMBER)) + words((0, 0), letter, height * .8, "#1c0f02", weight=700)

    def wheel(self, width, height, theme, face):
        colour = {"": "#2a2c2f", "white": "#efeadb"}.get(face, "#5a130c")
        return rect(0, 0, width, height, fill="#000") + rect(.7, 0, width - 1.4, height, fill=colour)

    def number(self, sign, width, height, theme, face):
        return written(sign, (0, 0), height * .74, "#111" if face else theme["wheels"], thickness=13)

    def between(self, sign, kind, width, height, theme):
        return written(sign, (0, 0), height * .74, theme["wheels"], thickness=13)

    def roundness(self, width, height):
        return roundness(width, height)

    def hands(self, layout, theme):
        light, night, found = self.light(theme), theme["shines"], {}
        for name, (_, r) in AT[layout.name].items():
            reach, hub = needle_size(r)
            found[f"{name.title()}Needle"] = hand(f"vintage-{layout.name}-{name}-{night}", reach, max(5, r * .040), hub * .92, light, "#ff4a1c", "chrome", .8 if night else None, .0, .30, cap=True)
        return found | stops(AT[layout.name]["speed"][1], light, "#ff4a1c", "chrome", "chrome")

    def compass(self, theme, dial):
        """The drum of a compass behind a window in this dial, and the rim of the window."""
        left, top, width, height = COMPASS
        shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .97), (.2, .45), (.42, 0), (.58, 0), (.8, .45), (1, .97)))
        opening = "M-78 -27Q0 -39 78 -27V31Q0 43 -78 31Z"
        frame = lambda s: s.kinds.update(rim=kind("#e6e8ea", 1, .08)) or s.code.append(f"{{ vec2 c=q-vec2(100.,102.); float bow=(1.-c.x*c.x/6084.)*12.; float d=max(abs(c.x)-78.,abs(c.y)-27.-bow); h=U(h,vec2(ext(abs(d-4.)-4.5,p.z,-8.,8.,2.6)*.8,{s.of('rim')}.)); }}")
        name = f"compass-{'Night' if theme['shines'] else 'Day'}"
        s = Forge((200, 200), dict(self.light(theme), eye="900."), EXTRA)
        frame(s)
        rim = shown(s.picture(name, 110, cut=True), -100, -100, 200, 200)
        front = (f'<mask id="around">{rect(left, top, width, height, fill="#fff")}{path(opening, fill="#000")}</mask><g mask="url(#around)">{dial}</g><clipPath id="opening"><path d="{opening}"/></clipPath><g clip-path="url(#opening)"><linearGradient id="turned" gradientUnits="userSpaceOnUse" x1="-84" x2="84" y1="0" y2="0">{shade}</linearGradient>'
                 + rect(left, top, width, height, fill="url(#turned)") + path("M0 -40V-17M0 33V45", stroke="#ff4a1c", stroke_width=3) + "</g>" + rim)
        return Strip(COMPASS, (width + (MOST - 1) * STEP_OF_THE_COMPASS, height), compass_tape(theme).replace("#46484c", "#2f3134", 1), front), rim

    def scene_for(self, layout, theme):
        found, light, night = vintage("", theme, ), self.light(theme), theme["shines"]
        name = "Night" if night else "Day"
        title = words((0, -62), "DISTANCE", 18, theme["ink"], spacing=1)
        behind = medal(f"vintage-distance-{name}", light, ground="black dial", printed=title, glows=1.1 if night else False)
        drum, rim = self.compass(theme, behind)
        wide, high, gap = PLATE[layout.name]
        size, lit = 100 / layout.window[1], self.door_plate(layout, theme, True)
        door = lambda name, x, y: placed(f'<clipPath id="lamp_{name}">{rect(x - (wide + gap) / 2, y - (high + gap) / 2, wide + gap, high + gap)}</clipPath><g clip-path="url(#lamp_{name})">{lit}</g>', 0, 0, size)
        half = ((3 * wide + 2 * gap) / 2 + FRAME) * size, ((2 * high + gap) / 2 + FRAME) * size
        return dataclasses.replace(found, shapes=self.shapes(theme), behind=behind + rim, car="", doors={name: door(name, *at) for name, at in door_places(wide + gap, high + gap).items()}, strips={"DistanceTape": drum}, doors_area=(-half[0], -half[1], 2 * half[0], 2 * half[1]))


if __name__ == "__main__":
    Vintage().main(*sys.argv[1:])
