"""Builds the cockpit look, screwed-in instruments with luminous marks after aircraft of the 1950s, into build/cockpit/ui from the maker's own screens.

Usage: python designs/cockpit.py <the display's own ui folder> <Chrome program>
"""
import functools
import pathlib
import sys

from assembly import FULL, PANEL, Face, Needle, Slider, Wheels, build, nothing_of, stop_pictures, stops
from drawing import arc, icon, linear, path, placed, point, radial, ticks, type_
from looks import MAKER, Look
from round_window import RoundWindow
from scenes import cockpit as scene
from sidebar import SIZE, sidebar_drawings
from too_fast import RED_NUMBERS
from vintage_pictures import AMBER, BLUE, svg

LOOK, OWN = Look("cockpit", {"Saira": pathlib.Path(__file__).resolve().parent.parent / "fonts/saira.ttf"}), "cockpit"
GREEN, RED = "#48d27c", "#e2321f"
THEMES = {
    "Day": dict(paint="#4a4d4c", light=1.05, shine="#8d918f", ink="#f1ecdc", dim="#c9c5b6", face=("#1d1e1e", "#0c0d0d"), needle="#f6f1e2", tail="#0d0d0d", tip="#ff7a1f",
                bezel=("#5d605f", "#2a2c2c", "#121313"), glow=False, sky=("#3f86a8", "#8fc0cc"), ground=("#7a5230", "#432a17"), plate="#111212", screw=("#a5a8a6", "#4b4d4c"),
                fine="#3fae68", cold="#5fa9d8", ring="#d3341f", dark="#77796f", wheel="#171817", enamel="#e9dfc6", radar=1, stripes=("#f3efe4", "#d9261a")),
    "Night": dict(paint="#1b1a1a", light=.44, shine="#6b6563", ink="#ff6a45", dim="#d9502f", face=("#170806", "#080303"), needle="#ff7d55", tail="#0d0504", tip="#ffb14a",
                  bezel=("#2b2a2a", "#141313", "#080808"), glow=True, sky=("#3a1c1a", "#5a2a22"), ground=("#1a0c09", "#0d0504"), plate="#090808", screw=("#4c4a49", "#1c1b1b"),
                  fine="#7d3a28", cold="#7d3a28", ring="#e0402a", dark="#5d3a30", wheel="#120706", enamel="#b8472c", radar=.62, stripes=("#ffb59c", "#8d1b10")),
}
SPEED, BATTERY, OUTSIDE = (1.1, -132), (2.6, -130), (2.35, -23.5)
COLDEST, WARMEST = -40, 60
DIALS = f"speed 0 240 {240 * SPEED[0]:g} battery 0 100 {100 * BATTERY[0]:g} temperature {COLDEST} {WARMEST} {(WARMEST - COLDEST) * OUTSIDE[0]:g}"
FULL_DIALS = {"speed": ((432, 262), 198), "battery": ((1168, 262), 198), "outside": ((108, 392), 82)}
PANEL_DIALS = {"speed": ((288, 200), 160), "battery": ((86, 431), 70)}
CLOCK, FULL_HORIZON, PANEL_HORIZON = ((108, 140), 82), ((800, 190), 126), ((490, 431), 70)
FULL_WINDOW, PANEL_WINDOW, FULL_DOORS, PANEL_DOORS = ((1492, 484), 74), ((526, 56), 38), (1492, 118), (50, 56)
# On the narrow screen, the corners of the horizon stay on the black disc around it.
MOST_POWER, BALL, PANEL_BALL, SINKS = 84, .80, .655, .0075
WHEELS = Wheels(OWN, {"tiny": (14, 21), "small": (18, 26), "medium": (22, 34), "limit": (16, 24), "panel": (28, 44), "large": (34, 54)}, faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}},
                between={"Clock": (2, "colon", .42)})
SIGNS, FRAME = {"colon": ":"}, 4


def on_dial(dial, low):
    (x, y), radius = dial
    return x, round(y + low * radius)


FULL_COUNTERS = WHEELS.places(Speed=(on_dial(FULL_DIALS["speed"], .45), "large"), Battery=(on_dial(FULL_DIALS["battery"], .50), "large"), RangeCounter=(on_dial(FULL_DIALS["battery"], .83), "small"),
                              PowerCounter=(on_dial(FULL_HORIZON, .66), "small"), Clock=((108, 266), "small"), Outside=(on_dial(FULL_DIALS["outside"], .46), "tiny"),
                              TripCounter=((1492, 262), "medium"), Odometer=((1492, 354), "medium"), SpeedLimit=((432, 421), "small"))
PANEL_COUNTERS = WHEELS.places(Speed=(on_dial(PANEL_DIALS["speed"], .42), "panel"), TripCounter=((324, 566), "small"), Battery=(on_dial(PANEL_DIALS["battery"], .50), "small"),
                               PowerCounter=(on_dial(PANEL_HORIZON, .64), "tiny"), RangeCounter=((86, 558), "small"), Outside=((490, 558), "small"), SpeedLimit=((288, 314), "limit"))
LAMP, TURN, GEAR = (56, 32), 38, {"full": (58, 40), "panel": (40, 36)}
FULL_ROOM, PANEL_ROOM = (676, 362, 248, 82), (181, 458, 214, 80)
LAMP_ORDER = "low", "side", "high", "fog", "hold", "wheel", "belt"
FULL_GEARS, PANEL_GEARS = (684, 472), (208, 403)
FULL_TURNS, PANEL_TURNS = {"left": (680, 38), "right": (920, 38)}, {"left": (120, 27), "right": (456, 27)}
COLOURS = {"low": GREEN, "side": GREEN, "high": BLUE, "fog": AMBER, "hold": GREEN, "wheel": BLUE, "belt": RED}


def lamp_places(room, size):
    left, top, width, height = room
    return {name: (left + 8 + (at % 4 + .5) * (width - 16) / 4, top + 8 + (at // 4 + .5) * (height - 14) / 2) for at, name in enumerate((*LAMP_ORDER, "brake"))}


FULL_LAMPS, PANEL_LAMPS = lamp_places(FULL_ROOM, LAMP), lamp_places(PANEL_ROOM, LAMP)
PANEL_LAMP = (48, 30)
BRAKE, PANEL_BRAKE = (tuple(round(lamps["brake"][side] - size[side] / 2) for side in (0, 1)) + size for lamps, size in ((FULL_LAMPS, LAMP), (PANEL_LAMPS, PANEL_LAMP)))


def on(scale, value):
    return scale[0] * value + scale[1]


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


def lit(theme, content):
    return f'<g filter="url(#lit)">{content}</g>' if theme["glow"] else content


def paint(width, height, theme):
    """Crackle paint as on the panels of the time."""
    return (f'<rect width="{width}" height="{height}" fill="#222"/><rect width="{width}" height="{height}" filter="url(#crackle)"/><rect width="{width}" height="{height}" fill="{theme["paint"]}" opacity=".38"/>'
            '<defs><radialGradient id="edges" cx=".5" cy=".35" r=".75"><stop offset=".5" stop-opacity="0"/><stop offset="1" stop-opacity=".55"/></radialGradient></defs>'
            f'<rect width="{width}" height="{height}" fill="url(#edges)"/>')


def screw(x, y, radius=8):
    arm = radius * .75
    return (f'<circle cx="{x}" cy="{y}" r="{radius + 1.6}" fill="#050505" opacity=".8"/><circle cx="{x}" cy="{y}" r="{radius}" fill="url(#screw)"/>'
            f'<g transform="rotate({(x * 37 + y * 53) % 180:.0f} {x} {y})" stroke="#141414" stroke-width="{radius * .3}"><path d="M{x - arm} {y}H{x + arm}M{x} {y - arm}V{y + arm}"/></g>')


def bezel(dial, corner=.42):
    """The square housing of an instrument with its corners cut off."""
    (x, y), radius = dial
    reach = radius * 1.13
    cut = reach * corner
    screws = "".join(screw(x + side * reach * .815, y + end * reach * .815, max(4.5, radius * .042)) for side in (-1, 1) for end in (-1, 1))
    return (f'<path d="M{x - reach + cut} {y - reach}H{x + reach - cut}L{x + reach} {y - reach + cut}V{y + reach - cut}L{x + reach - cut} {y + reach}H{x - reach + cut}L{x - reach} {y + reach - cut}V{y - reach + cut}Z" '
            f'fill="url(#bezel)" filter="url(#shadow)" stroke="#000" stroke-width="1.5"/>{screws}<circle cx="{x}" cy="{y}" r="{radius * 1.045}" fill="url(#lip)"/>')


def glass(dial):
    (x, y), radius = dial
    return (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="none" stroke="#000" stroke-width="{radius * .05}" opacity=".55"/>'
            f'<path d="M{x - radius * .86} {y - radius * .2}A{radius * .88} {radius * .88} 0 0 1 {x + radius * .45} {y - radius * .76}Q{x - radius * .2} {y - radius * .62} {x - radius * .86} {y - radius * .2}Z" fill="url(#glass)"/>')


def instrument(dial, inside):
    (x, y), radius = dial
    return bezel(dial) + f'<circle cx="{x}" cy="{y}" r="{radius}" fill="url(#face)"/>{inside}{glass(dial)}'


def scale(dial, angles, theme, fine, numbers, size, bands, reach=.67):
    centre, radius = dial
    marks = ticks(centre, radius * .95, radius * .885, [on(angles, value) for value in fine], max(1.3, radius / 99), theme["ink"])
    marks += ticks(centre, radius * .95, radius * .82, [on(angles, value) for value in numbers], max(3, radius / 40), theme["ink"])
    marks += "".join(type_(str(value).replace("-", "\u2212"), (x, y + 1), size, theme["ink"], 650, 78) for value in numbers for x, y in (point(centre, radius * reach, on(angles, value)),))
    return lit(theme, marks) + "".join(arc(centre, radius * .97, on(angles, first), on(angles, last), max(3.5, radius * .035), colour) for first, last, colour in bands)


def title(written, at, size, theme):
    return lit(theme, type_(written, at, size, theme["dim"], 600, 90, size * .1))


def speed_dial(dial, theme):
    (x, y), radius = dial
    bands = (0, 130, theme["fine"]), (130, 200, "#e9b22f"), (200, 240, theme["ring"])
    return instrument(dial, scale(dial, SPEED, theme, range(0, 241, 5), range(0, 241, 20), radius / 6, bands) + title("KM/H", (x, y - radius * .32), radius * .09, theme))


def battery_dial(dial, theme):
    (x, y), radius = dial
    bands = (0, 10, theme["ring"]), (10, 20, "#e9b22f"), (20, 80, theme["fine"])
    small = radius < 100
    return instrument(dial, scale(dial, BATTERY, theme, range(0, 101, 10 if small else 2), (20, 50, 80) if small else range(0, 101, 20), 17 if small else 33, bands, .60 if small else .67)
                      + title("BATTERY" if small else "BATTERY %", (x, y + radius * (.84 if small else -.32)), 9.5 if small else 18, theme)
                      + ("" if small else title("RANGE KM", (x, y + radius * .705), 13, theme)))


def outside_dial(dial, theme):
    (x, y), radius = dial
    return instrument(dial, scale(dial, OUTSIDE, theme, range(COLDEST, WARMEST + 1, 5), range(COLDEST, WARMEST + 1, 20), 18, ((COLDEST, 3, theme["cold"]),), .58)
                      + title("OUTSIDE \u00b0C", (x, y + radius * .755), 10, theme))


def clock(dial, theme):
    centre, radius = dial
    marks = ticks(centre, radius * .94, radius * .86, range(0, 360, 6), 1.3, theme["ink"]) + ticks(centre, radius * .94, radius * .8, range(0, 360, 30), 3.4, theme["ink"])
    marks += "".join(type_(str(hour), (x, y + 1), 21, theme["ink"], 650, 80) for hour in (12, 3, 6, 9) for x, y in (point(centre, radius * .62, hour * 30),))
    return instrument(dial, lit(theme, marks))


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
            drawn += "".join(type_(str(abs(value)), (middle + side * 47, y + 1), 15, ink, 600, 85) for side in (-1, 1))
    return svg(size, length, shapes(theme) + drawn), size, length


def horizon_front(dial, theme):
    """What stands still in front of the ball: the instrument with a round hole, the wings and the plate for the number."""
    left, top, size, _ = horizon_window(dial)
    radius = dial[1]
    half, part = size / 2, radius / 126
    low = half + radius * .44
    black = f'<rect x="{left}" y="{top}" width="{size}" height="{size}" fill="#101111"/>'
    around = (f'<mask id="hole"><rect width="{size}" height="{size}" fill="#fff"/><circle cx="{half}" cy="{half}" r="{half - 1}" fill="#000"/></mask>'
              f'<g mask="url(#hole)"><g transform="translate({-left} {-top})">{horizon(dial, theme) if dial == FULL_HORIZON else black}</g></g>')
    plate = f'<clipPath id="round"><circle cx="{half}" cy="{half}" r="{half - 1}"/></clipPath><path d="M0 {low}H{size}V{size}H0Z" fill="#101111" clip-path="url(#round)"/><path d="M0 {low}H{size}" stroke="#000" stroke-width="3" clip-path="url(#round)"/>'
    wings = (f'<g stroke="{theme["tip"]}" stroke-width="{6 * part}" fill="none" stroke-linejoin="round"><path d="M{half - 80 * part} {half}h{40 * part}l{14 * part} {15 * part}M{half + 80 * part} {half}h{-40 * part}l{-14 * part} {15 * part}"/>'
             f'<circle cx="{half}" cy="{half}" r="{4 * part}" fill="{theme["tip"]}"/></g>')
    return svg(size, size, f'{shapes(theme)}{around}<circle cx="{half}" cy="{half}" r="{half - 6 * part}" fill="none" stroke="#000" stroke-width="{12 * part}" opacity=".35"/>{plate}{wings}'), size


def horizon(dial, theme):
    (x, y), radius = dial
    return instrument(dial, f'<circle cx="{x}" cy="{y}" r="{radius * .93}" fill="#101111"/>' + title("POWER", (x, y - radius * .885), max(8, radius * .092), theme))


def frame(box, pad=FRAME):
    left, top, width, height = box
    return (f'<rect x="{left - pad}" y="{top - pad}" width="{width + 2 * pad}" height="{height + 2 * pad}" rx="4" fill="url(#lip)" stroke="#000"/>'
            f'<rect x="{left - 1}" y="{top - 1}" width="{width + 2}" height="{height + 2}" fill="#000"/>')


def frames(counters):
    return "".join(frame(box) for name, (_, box) in counters.items() if name != "LitSpeed")


def placard(written, at, theme, size=13):
    (x, y), width = at, len(written) * size * .62 + 18
    return (f'<rect x="{x - width / 2}" y="{y - size * .8}" width="{width}" height="{size * 1.6}" rx="2.500" fill="{theme["plate"]}" stroke="{theme["dim"]}" stroke-opacity=".45"/>'
            + lit(theme, type_(written, (x, y + 1), size, theme["ink"], 600, 90, 1.4)))


def lamp(name, size, theme, burning):
    width, height = size
    colour = COLOURS.get(name, RED)
    ink = "#120a05" if burning and colour in (AMBER, GREEN) else "#fff" if burning else theme["dark"]
    drawn = icon(name, (width / 2, height / 2), height * .94, ink, 3.4) if name in COLOURS else type_("BRAKE", (width / 2, height / 2 + 1), height * .45, ink, 700, 85, 1)
    return (f'<rect width="{width}" height="{height}" rx="3" fill="#050505"/><rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="2" fill="{colour if burning else "#1b1c1b"}"/>' + drawn)


def turn(name, theme, burning):
    half = TURN / 2
    return (f'<circle cx="{half}" cy="{half}" r="{half - 1}" fill="url(#bezel)" stroke="#000"/><circle cx="{half}" cy="{half}" r="{half - 4.5}" fill="{GREEN if burning else "#1a1b1a"}"/>'
            + icon(name, (half, half), TURN * .52, "#06160c" if burning else theme["dark"], 1))


def standing(places, size, draw):
    return "".join(f'<g transform="translate({x - size[0] / 2} {y - size[1] / 2})">{draw(name)}</g>' for name, (x, y) in places.items())


def housing(box, theme, pad=0):
    left, top, width, height = box
    return f'<rect x="{left - pad}" y="{top - pad}" width="{width + 2 * pad}" height="{height + 2 * pad}" rx="6" fill="url(#bezel)" filter="url(#shadow)" stroke="#000"/>'


def lamps_and_gears(theme, room, lamps, size, turns, gear, gears_at):
    width, height = GEAR[gear]
    return (housing(room, theme) + standing(lamps, size, lambda name: lamp(name, size, theme, False)) + standing(turns, (TURN, TURN), lambda name: turn(name, theme, False))
            + housing((*gears_at, 4 * width, height), theme, 7) + f'<rect x="{gears_at[0]}" y="{gears_at[1]}" width="{4 * width}" height="{height}" rx="3" fill="#0a0a0a"/>')


def full_background(theme):
    drawn = shapes(theme) + paint(*FULL, theme)
    drawn += ('<path d="M208 0V600M1392 0V600" stroke="#000" stroke-width="3" opacity=".75"/><path d="M210.5 0V600M1394.5 0V600" stroke="#fff" stroke-width="1" opacity=".13"/>'
              + "".join(screw(x, y) for x in (16, 192, 224, 1376, 1408, 1584) for y in (18, 582)))
    drawn += speed_dial(FULL_DIALS["speed"], theme) + horizon(FULL_HORIZON, theme) + battery_dial(FULL_DIALS["battery"], theme) + clock(CLOCK, theme) + outside_dial(FULL_DIALS["outside"], theme)
    drawn += title("MAX", (432, 449), 12.5, theme) + instrument(FULL_WINDOW, "") + instrument((FULL_DOORS, FULL_WINDOW[1]), "") + frames(FULL_COUNTERS) + placard("TRIP KM", (1492, 226), theme) + placard("TOTAL KM", (1492, 318), theme)
    return svg(*FULL, drawn + lamps_and_gears(theme, FULL_ROOM, FULL_LAMPS, LAMP, FULL_TURNS, "full", FULL_GEARS))


def panel_background(theme):
    drawn = shapes(theme) + paint(*PANEL, theme) + "".join(screw(x, y, 7) for x in (14, 562) for y in (584,))
    drawn += speed_dial(PANEL_DIALS["speed"], theme) + placard("TRIP KM", (234, 566), theme, 10) + horizon(PANEL_HORIZON, theme) + battery_dial(PANEL_DIALS["battery"], theme)
    drawn += title("MAX", (288, 338), 11, theme) + instrument(PANEL_WINDOW, "") + instrument((PANEL_DOORS, PANEL_WINDOW[1]), "") + frames(PANEL_COUNTERS) + placard("RANGE KM", (86, 533), theme, 10) + placard("OUTSIDE \u00b0C", (490, 533), theme, 10)
    return svg(*PANEL, drawn + lamps_and_gears(theme, PANEL_ROOM, PANEL_LAMPS, PANEL_LAMP, PANEL_TURNS, "panel", PANEL_GEARS))


def wheel(signs, width, height, theme, face):
    """Everything here glows red at night, so the car being too fast shows as dark numbers on a bright red wheel, like a warning light."""
    fill, ink = {"": (theme["wheel"], theme["ink"]), RED_NUMBERS: ("#ff4a30", "#160302")}.get(face, (theme["ink"], "#0b0b0b"))
    number = lambda sign, at: type_("\u2212" if sign == "-" else sign, (width / 2, height * (at + .5) + height * .04), height * .80, ink, 600, 80)
    numbers = "".join(number(sign, at) for at, sign in enumerate(signs) if sign != " ")
    whole = height * len(signs)
    return svg(width, whole, f'<rect width="{width}" height="{whole}" fill="#000"/><rect x=".7" width="{width - 1.4}" height="{whole}" fill="{fill}"/>{numbers}')


def roundness(width, height):
    shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .85), (.32, .05), (.68, .05), (1, .85)))
    return svg(width, height, f'<defs><linearGradient id="roll" x1="0" y1="0" x2="0" y2="1">{shade}</linearGradient></defs><rect width="{width}" height="{height}" fill="url(#roll)"/>')


def gears(chosen, size, theme):
    (width, height), drawn = size, ""
    for at, letter in enumerate("PRND"):
        middle = width * (at + .5), height / 2 + 1
        if letter == chosen:
            drawn += f'<rect x="{width * at + 3}" width="{width - 6}" height="{height}" rx="3" fill="{theme["tip"]}"/>' + type_(letter, middle, height * .78, "#120a05", 750, 90)
        else:
            drawn += type_(letter, middle, height * .56, theme["dim"], 600, 90, extra='opacity=".7"')
    return svg(4 * width, height, drawn)


def needle_size(radius, reach=.88):
    """Half its width, how far it reaches from the hub and how far its tail stands out."""
    half = round(radius * .075 + 3)
    return half, round(radius * reach), round(radius * .17 + half * .4)


def needle(radius, theme):
    """It ends at the short marks. Below a third of its length it is dark, as if it were only half painted with luminous paint."""
    half, reach, tail = needle_size(radius)
    wide, hub = half * .74, radius * .075 + 2
    low = reach + tail
    return svg(2 * half, low, f'<path d="M{half - wide * .5} {low}H{half + wide * .5}L{half + wide * .75} {reach}L{half + wide} {reach * .28}L{half} 0L{half - wide} {reach * .28}L{half - wide * .75} {reach}Z" fill="{theme["needle"]}"/>'
               f'<path d="M{half - wide * .5} {low}H{half + wide * .5}L{half + wide * .85} {reach * .68}H{half - wide * .85}Z" fill="{theme["tail"]}" stroke="#2c2c2c" stroke-width=".6"/>'
               f'<circle cx="{half}" cy="{reach}" r="{hub}" fill="#1a1a1a" stroke="#444"/><circle cx="{half}" cy="{reach}" r="{hub * .4}" fill="#666"/>')


STRIPED = "M-3.2 0L-5.6 -150L0 -176L5.6 -150L3.2 0Z"


def limit_needle(radius, stripes, shines=False):
    """The striped needle that shows airline pilots the highest speed allowed. It lies under the needle for the speed."""
    light, dark = stripes
    pattern = (f'<defs><pattern id="stripes" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)"><rect width="22" height="22" fill="{light}"/><rect width="22" height="11" fill="{dark}"/></pattern>'
               '<filter id="shine" x="-300%" y="-30%" width="700%" height="160%"><feGaussianBlur stdDeviation="3.2"/></filter></defs>')
    behind = f'<g filter="url(#shine)">{path(STRIPED, fill="#ff2a18", stroke="#ff2a18", stroke_width=5)}</g>' if shines else f'<g transform="translate(2 4)" opacity=".5">{path(STRIPED, fill="#000")}</g>'
    return placed(pattern + behind + path(STRIPED, fill="url(#stripes)", stroke="#000", stroke_width=1), 0, 0, radius / 198)


HANDS = {"hour": (6, 44, 10), "minute": (6, 68, 12)}


def hand(name, theme):
    half, reach, tail = HANDS[name]
    wide = half * (.62 if name == "hour" else .42)
    cap = "" if name == "hour" else f'<circle cx="{half}" cy="{reach}" r="{half - .5}" fill="#222" stroke="#555"/>'
    return svg(2 * half, reach + tail, f'<path d="M{half - wide} {reach + tail}V{reach * .2}L{half} 0L{half + wide} {reach * .2}V{reach + tail}Z" fill="{theme["needle"]}" stroke="#000" stroke-width=".7"/>{cap}')


@functools.cache
def window(mode, glass, folder=""):
    return RoundWindow(LOOK, f"{OWN}/{folder}{mode}", glass, scene(shapes(THEMES[mode]), THEMES[mode], lettered=not folder))


def engine_turned():
    """A small instrument for the choice of looks."""
    theme, dial = THEMES["Day"], ((53, 32), 25)
    return svg(106, 60, shapes(theme) + paint(106, 60, theme) + instrument(dial, scale(dial, SPEED, theme, range(0, 241, 20), (0, 60, 120, 180, 240), 0, ((130, 200, "#e9b22f"), (200, 240, RED))))
               + f'<path d="M50.500 38L63 14L56 34Z" fill="{theme["needle"]}"/><circle cx="53" cy="32" r="3.500" fill="#555"/>' + "".join(screw(x, y, 4) for x in (12, 94) for y in (12, 48))), "COCKPIT"


def drawings():
    """Every picture as (file, width, height, content)."""
    for mode, theme in THEMES.items():
        yield f"{MAKER}/{mode}Mode/P3.png", *PANEL, panel_background(theme)
        yield f"{OWN}/{mode}/background.png", *FULL, full_background(theme)
    strips, between = WHEELS.used(FULL_COUNTERS, PANEL_COUNTERS)
    for mode, theme in THEMES.items():
        for kind, numbers, look in strips:
            width, height = WHEELS.sizes[kind]
            yield WHEELS.picture(mode, kind, numbers, look), width, height * len(numbers), wheel(numbers, width, height, theme, look)
        for kind, sign, width in between:
            height = WHEELS.sizes[kind][1]
            yield WHEELS.picture(mode, kind, sign), width, height, wheel(SIGNS[sign], width, height, theme, "")
        for radius in sorted({radius for dials in (FULL_DIALS, PANEL_DIALS) for _, radius in dials.values()}):
            half, reach, tail = needle_size(radius)
            yield f"{OWN}/{mode}/needle{radius}.png", 2 * half, reach + tail, needle(radius, theme)
        for name, (half, reach, tail) in HANDS.items():
            yield f"{OWN}/{mode}/hand_{name}.png", 2 * half, reach + tail, hand(name, theme)
        for dial in (FULL_HORIZON, PANEL_HORIZON):
            radius = dial[1]
            drawn, width, length = ball(dial, theme)
            yield f"{OWN}/{mode}/ball{radius}.png", width, length, drawn
            front, size = horizon_front(dial, theme)
            yield f"{OWN}/{mode}/horizon{radius}.png", size, size, front
        for size, box in GEAR.items():
            for letter in "PRND":
                yield f"{OWN}/{mode}/gear_{size}_{letter}.png", 4 * box[0], box[1], gears(letter, box, theme)
    for size, box in (("full", LAMP), ("panel", PANEL_LAMP)):
        for name in (*LAMP_ORDER, "brake"):
            yield f"{OWN}/lamp_{size}_{name}.png", *box, svg(*box, lamp(name, box, THEMES["Day"], True))
    for name in FULL_TURNS:
        yield f"{OWN}/turn_{name}.png", TURN, TURN, svg(TURN, TURN, shapes(THEMES["Day"]) + turn(name, THEMES["Day"], True))
    for _, radius in (FULL_DIALS["speed"], PANEL_DIALS["speed"]):
        yield from stop_pictures(OWN, {mode: ("", limit_needle(radius, theme["stripes"])) for mode, theme in THEMES.items()}, radius, limit_needle(radius, ("#fff", "#ff3a22"), shines=True))
    for size in WHEELS.fronts(FULL_COUNTERS, PANEL_COUNTERS):
        yield WHEELS.front(*size), *size, roundness(*size)
    yield from sidebar_drawings(OWN, sidebar_style(), engine_turned())


def sidebar_style():
    theme = THEMES["Day"]
    back = svg(*SIZE, shapes(theme) + f'<clipPath id="room"><rect x="1" y="1" width="220" height="598" rx="24"/></clipPath><g clip-path="url(#room)">{paint(*SIZE, theme)}</g>'
               '<rect x="2" y="2" width="220" height="596" rx="23" fill="none" stroke="#0c0d0d" stroke-width="3"/>' + "".join(screw(x, y, 6) for x in (18, 112) for y in (13, 587)))
    return {"back": back, "front": theme["ink"], "quiet": theme["ink"], "tile": "#0b0c0cd9", "mark": theme["tip"]}


def around(places, size, picture):
    width, height = size
    return {name: (picture.format(name), (round(x - width / 2), round(y - height / 2), width, height)) for name, (x, y) in places.items()}


def face(mode, counters, dials, ball_at, lamps, lamp_size, turns, gear, gears_at, window, doors, hands=False, **more):
    resting = {"speed": SPEED[1], "battery": BATTERY[1], "outside": on(OUTSIDE, COLDEST)}
    needles = {}
    for name, (centre, radius) in dials.items():
        half, reach, tail = needle_size(radius)
        needles[f"{'Temperature' if name == 'outside' else name.title()}Needle"] = Needle(f"{OWN}/{mode}/needle{radius}.png", 2 * half, reach, tail, centre, resting[name])
    for name, (half, reach, tail) in HANDS.items() if hands else ():
        needles[f"{name.title()}Hand"] = Needle(f"{OWN}/{mode}/hand_{name}.png", 2 * half, reach, tail, CLOCK[0], 0)
    opening, radius = horizon_window(ball_at), ball_at[1]
    slider = Slider(f"{OWN}/{mode}/ball{radius}.png", opening, round(opening[3] + 2 * MOST_POWER * radius * SINKS), f"{OWN}/{mode}/horizon{radius}.png")
    left, top, *limit_size = counters["SpeedLimit"][1]
    width, height = GEAR[gear]
    return Face(WHEELS.counters(mode, counters), around(lamps, lamp_size, f"{OWN}/lamp_{gear}_{{}}.png") | around(turns, (TURN, TURN), f"{OWN}/turn_{{}}.png"),
                (nothing_of(OWN), (left - FRAME, top - FRAME, *(length + 2 * FRAME for length in limit_size))), (f"{OWN}/{mode}/gear_{gear}_{{}}.png", (*gears_at, 4 * width, height)),
                window, doors, needles=needles | stops(OWN, mode, dials["speed"], SPEED[1], low=True), sliders={"HorizonBall": slider}, dials=DIALS, **more)


def full_face(mode):
    return face(mode, FULL_COUNTERS, FULL_DIALS, FULL_HORIZON, FULL_LAMPS, LAMP, FULL_TURNS, "full", FULL_GEARS, window(mode, FULL_WINDOW), FULL_DOORS, hands=True,
                brake=(f"{OWN}/lamp_full_brake.png", BRAKE))


def panel_face(mode):
    return face(mode, PANEL_COUNTERS, PANEL_DIALS, PANEL_HORIZON, PANEL_LAMPS, PANEL_LAMP, PANEL_TURNS, "panel", PANEL_GEARS, window(mode, PANEL_WINDOW, "panel/"), PANEL_DOORS, brake=(f"{OWN}/lamp_panel_brake.png", PANEL_BRAKE))


def main(maker, chrome):
    build(LOOK, OWN, maker, chrome, drawings, full_face, panel_face, warmer=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
