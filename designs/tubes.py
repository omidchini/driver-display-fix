"""Builds the tubes look, glowing number tubes behind glass after laboratory instruments of the 1970s, into build/tubes/ui from the maker's own screens.

Usage: python designs/tubes.py <the display's own ui folder> <Chrome program>
"""
import functools
import pathlib
import sys

from assembly import FULL, PANEL, Face, Slider, Wheels, build
from drawing import LETTERS, icon, linear, radial, type_
from looks import MAKER, Look
from round_window import RoundWindow
from scenes import tubes as scene
from sidebar import SIZE, sidebar_drawings
from vintage_pictures import AMBER, BLUE, svg

LOOK, OWN = Look("tubes", {"Saira": pathlib.Path(__file__).resolve().parent.parent / "fonts/saira.ttf"}), "tubes"
GREEN, RED, SCALE_INK = "#3fd77f", "#ff3b2f", "#e8b98c"
THEMES = {
    "Day": dict(metal=("#d8d3c8", "#b9b3a7", "#a29c90"), brush=.5, grain=(1, 1, 1), ink="#2a2723", wood=("#8a5a34", "#5a3619"), edge="#fff", panel="#100c0a", ring="#b52c1d",
                lip=("#3a3733", "#0c0b0a", "#8e887d"), lens="#6c645a", mark="#a89c8c"),
    "Night": dict(metal=("#2a2826", "#1f1d1b", "#161412"), brush=.22, grain=(.8, .75, .7), ink="#c98a4e", wood=("#38200f", "#1d0f06"), edge="#6b6258", panel="#070504", ring="#7d1d12",
                  lip=("#1c1a18", "#060505", "#3d3833"), lens="#3b332c", mark="#7a6856"),
}
# Every kind of tube with its width, its height and the room it takes in a row. The numbers stand in the middle of it.
TUBES = {"speed": (158, 286, 176), "panel_speed": (102, 190, 114), "narrow": (25, 78, 28), "wide": (34, 78, 38), "medium": (30, 66, 33), "slim": (23, 58, 25), "limit": (27, 62, 30), "tiny": (17, 40, 18)}
NUMBER, ROOM_FOR_GLOW, NARROW, BELOW_MIDDLE = .56, 1.36, .78, .02
ANY_LIGHT = "any_light"
WHEELS = Wheels(OWN, {kind: (step, round(height * NUMBER * ROOM_FOR_GLOW)) for kind, (_, height, step) in TUBES.items()}, fades=True,
                between={"Clock": (2, "colon", .42), "Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
SIGNS = {"colon": ":", "dot": "."}
FULL_BAYS = {"speed": (520, 74, 560, 318), "power": (300, 74, 176, 318), "battery": (1124, 74, 176, 318), "odometer": (52, 74, 220, 102), "trip": (52, 252, 220, 102),
             "clock": (1328, 74, 220, 102), "outside": (1328, 252, 220, 102), "gear": (671, 434, 258, 84), "range": (1124, 434, 176, 84)}
PANEL_BAYS = {"speed": (112, 50, 352, 212), "power": (28, 310, 132, 130), "battery": (416, 310, 132, 130), "gear": (182, 310, 212, 52), "trip": (182, 376, 212, 64),
              "outside": (28, 488, 132, 66), "range": (416, 488, 132, 66)}
FULL_LABELS = {"KM/H": (800, 48, 17), "POWER": (388, 48, 15), "BATTERY %": (1212, 48, 15), "TOTAL KM": (162, 48, 15), "TRIP KM": (162, 228, 15), "CLOCK": (1438, 48, 15),
               "OUTSIDE \u00b0C": (1438, 228, 15), "GEAR": (800, 541, 14), "RANGE KM": (1212, 541, 14)}
PANEL_LABELS = {"KM/H": (288, 28, 15), "POWER": (94, 461, 12), "BATTERY %": (482, 461, 12), "TRIP KM": (288, 461, 12), "OUTSIDE \u00b0C": (94, 573, 12), "RANGE KM": (482, 573, 12)}


def middle_of(bay):
    left, top, width, height = bay
    return left + width / 2, top + height / 2 + 2


FULL_TUBES = {"Speed": (middle_of(FULL_BAYS["speed"]), "speed"), "PowerCounter": ((428, 233), "slim"), "Battery": ((1252, 233), "slim"), "Odometer": (middle_of(FULL_BAYS["odometer"]), "narrow"),
              "TripCounter": (middle_of(FULL_BAYS["trip"]), "narrow"), "Clock": (middle_of(FULL_BAYS["clock"]), "wide"), "Outside": (middle_of(FULL_BAYS["outside"]), "wide"),
              "RangeCounter": (middle_of(FULL_BAYS["range"]), "medium"), "SpeedLimit": ((162, 468), "limit")}
PANEL_TUBES = {"Speed": (middle_of(PANEL_BAYS["speed"]), "panel_speed"), "PowerCounter": ((112, 377), "slim"), "Battery": ((500, 377), "slim"), "TripCounter": (middle_of(PANEL_BAYS["trip"]), "slim"),
               "Outside": (middle_of(PANEL_BAYS["outside"]), "slim"), "RangeCounter": (middle_of(PANEL_BAYS["range"]), "slim"), "SpeedLimit": ((50, 92), "tiny")}


def counters_in(tubes):
    return WHEELS.places(**{name: ((x, y + TUBES[kind][1] * BELOW_MIDDLE), kind) for name, ((x, y), kind) in tubes.items()})


FULL_COUNTERS, PANEL_COUNTERS = counters_in(FULL_TUBES), counters_in(PANEL_TUBES)
MOST_POWER, COLUMN = 84, 26
FULL_COLUMNS = {"power": (328, 233, 127), "battery": (1152, 233, 129)}
PANEL_COLUMNS = {"power": (50, 375, 49), "battery": (438, 375, 49)}
LENS, SMALL_LENS, TURN = 19, 15, 20
FULL_LAMPS = {**{name: (301 + 58 * at, 455) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (301 + 58 * at, 505) for at, name in enumerate(("hold", "wheel", "belt"))}}
PANEL_LAMPS = {**{name: (207 + 54 * at, 501) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (234 + 54 * at, 548) for at, name in enumerate(("hold", "wheel", "belt"))}}
FULL_TURNS, PANEL_TURNS = {"left": (497, 38), "right": (1103, 38)}, {"left": (50, 212), "right": (526, 212)}
FULL_LIMIT, PANEL_LIMIT, PANEL_WINDOW, DOORS_GLASS = ((162, 468), 67), ((50, 92), 41), ((526, 92), 41), ((1438, 468), 67)
GEAR = {"full": (58, 64), "panel": (48, 42)}
FULL_GEARS, PANEL_GEARS = (684, 444), (192, 315)
BRAKE = 448, 490, 54, 30
COLOURS = {"low": GREEN, "side": GREEN, "high": BLUE, "fog": AMBER, "hold": GREEN, "wheel": BLUE, "belt": RED, "left": GREEN, "right": GREEN}


def shapes(theme):
    red, green, blue = theme["grain"]
    glass = "".join(f"<stop offset='{at}' stop-color='#fff' stop-opacity='{share}'/>" for at, share in ((0, .30), (.07, .07), (.2, .02), (.8, .02), (.93, .09), (1, .26)))
    return ("<defs>" + linear("metal", *theme["metal"]) + linear("wood", *theme["wood"]) + linear("bay", "#020101", theme["panel"], "#1b120c") + linear("lip", *theme["lip"])
            + f"<linearGradient id='tube' x1='0' y1='0' x2='1' y2='0'>{glass}</linearGradient>" + radial("warm", (0, "#ff6a1a", .62), (.5, "#ff4d08", .22), (1, "#ff3b00", 0))
            + linear("socket", "#4b4640", "#15120f", "#050404")
            + '<pattern id="mesh" width="7" height="6" patternUnits="userSpaceOnUse"><path d="M0 0L3.500 2L7 0M3.500 2V5L0 7M3.500 5L7 7" fill="none" stroke="#d6a27c" stroke-width=".55" opacity=".32"/></pattern>'
            f'<filter id="brushed" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".004 .9" numOctaves="3" seed="3"/>'
            f'<feColorMatrix values="0 0 0 0 {red}  0 0 0 0 {green}  0 0 0 0 {blue}  1.5 0 0 0 -.55"/></filter>'
            '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".09 .006" numOctaves="4" seed="11"/>'
            '<feColorMatrix values="0 0 0 0 .08  0 0 0 0 .03  0 0 0 0 .01  2.6 0 0 0 -1"/></filter>'
            '<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#000" flood-opacity=".55"/></filter></defs>')


def metal(width, height, theme):
    return f'<rect width="{width}" height="{height}" fill="url(#metal)"/><rect width="{width}" height="{height}" filter="url(#brushed)" opacity="{theme["brush"]}"/>'


def bay(box, theme):
    """A window in the metal. Everything that glows sits in one."""
    left, top, width, height = box
    return (f'<rect x="{left - 7}" y="{top - 7}" width="{width + 14}" height="{height + 14}" rx="16" fill="url(#lip)"/><rect x="{left}" y="{top}" width="{width}" height="{height}" rx="10" fill="url(#bay)"/>'
            f'<path d="M{left + 10} {top + height + 7.5}H{left + width - 10}" stroke="{theme["edge"]}" stroke-width="1.5" opacity=".6"/>')


def round_glass(dial, ring=""):
    (x, y), radius = dial
    outer = f'<circle cx="{x}" cy="{y}" r="{radius + 5}" fill="url(#lip)" filter="url(#shadow)"/>'
    return outer + (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{ring}"/>' if ring else "") + f'<circle cx="{x}" cy="{y}" r="{radius * (.80 if ring else 1):.1f}" fill="#0a0605"/>'


def glowing(shape, wide, room):
    """The same line four times: a halo, the orange glow, the bright line and its hot middle. room is how far the glow may reach."""
    width, height, reach = room
    region = f'filterUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}"'
    return (f'<defs><filter id="far" {region}><feGaussianBlur stdDeviation="{reach / 3:.2f}"/></filter><filter id="near" {region}><feGaussianBlur stdDeviation="{reach / 11:.2f}"/></filter></defs>'
            f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><g filter="url(#far)"><g stroke="#ff5210" stroke-width="{wide * 2.2:.2f}" opacity=".85">{shape}</g></g>'
            f'<g filter="url(#near)"><g stroke="#ff7a26" stroke-width="{wide * 1.3:.2f}">{shape}</g></g><g stroke="#ff9a4a" stroke-width="{wide:.2f}">{shape}</g><g stroke="#ffe0b0" stroke-width="{wide * .42:.2f}">{shape}</g></g>')


def sign_line(sign, x, y, height, narrow=NARROW):
    width, line = LETTERS[sign]
    part = height / 100
    return f'<g transform="translate({x - width * part * narrow / 2:.1f} {y - height / 2:.1f}) scale({part * narrow:.4f} {part:.4f})"><path d="{line}"/></g>'


def tube(x, y, width, height, may_be_dark):
    """The glass with everything in it that does not shine: the grid, the wires of the other numbers and the socket."""
    left, top, long, middle = x - width / 2, y - height / 2, height * NUMBER, y + height * BELOW_MIDDLE
    body = f'M{left} {top + height}V{top + width * .5}A{width / 2} {width * .46} 0 0 1 {left + width} {top + width * .5}V{top + height}Z'
    grid = f'cx="{x}" cy="{middle}" rx="{width * .41}" ry="{height * .35}"'
    warm = "" if may_be_dark else f'<ellipse cx="{x}" cy="{middle}" rx="{width * .72}" ry="{height * .48}" fill="url(#warm)"/>'
    wires = "".join(f'<g fill="none" stroke="#c98f68" stroke-width="2.2" opacity=".17">{sign_line(sign, x + (at - 1.5) * width * .012, middle, long)}</g>' for at, sign in enumerate("3850"))
    foot = height * .085
    return (f'<path d="M{x - 3} {top + 5}L{x} {top - height * .035}L{x + 3} {top + 5}Z" fill="#c9b8a6" opacity=".35"/><path d="{body}" fill="#0c0706"/>{warm}<ellipse {grid} fill="#000" opacity=".25"/>'
            f'<ellipse {grid} fill="url(#mesh)" stroke="#a88a72" stroke-width="{max(.8, width * .012)}" stroke-opacity=".4"/>{wires}'
            f'<path d="{body}" fill="url(#tube)" stroke="#fff" stroke-opacity=".16"/><path d="M{left + width * .13} {top + width * .62}V{top + height * .8}" stroke="#fff" stroke-width="{width * .035}" stroke-linecap="round" opacity=".22"/>'
            f'<path d="M{left + width * .2} {top + width * .34}Q{x - width * .1} {top + width * .1} {x + width * .12} {top + width * .13}" stroke="#fff" stroke-width="{width * .03}" stroke-linecap="round" fill="none" opacity=".32"/>'
            f'<rect x="{left - width * .05}" y="{top + height - foot}" width="{width * 1.1}" height="{foot + 3}" rx="{foot * .25}" fill="url(#socket)"/>'
            f'<rect x="{left - width * .05}" y="{top + height - foot}" width="{width * 1.1}" height="1.2" fill="#ffb27a" opacity=".5"/>')


def row(name, kind, box, middle):
    """The tubes of one counter, each behind the numbers the helper shows there."""
    width, height, step = TUBES[kind]
    gap, before = WHEELS.gap(name, kind), WHEELS.between.get(name, (99,))[0]
    return "".join(tube(box[0] + (at + .5) * step + (gap if at >= before else 0), middle[1], width, height, " " in numbers) for at, (_, numbers, _) in enumerate(WHEELS.strips(name, kind)))


def rows(tubes, counters):
    return "".join(row(name, kind, counters[name][1], middle) for name, (middle, kind) in tubes.items())


def column(place, marks, sides=1):
    """The glass of a neon column with its scale. With two sides it starts in the middle."""
    x, middle, half = place
    top, long = middle - half - 13, 2 * half + 26
    return (f'<rect x="{x - COLUMN / 2}" y="{top}" width="{COLUMN}" height="{long}" rx="{COLUMN / 2}" fill="#0c0706"/><path d="M{x} {top + 13}V{top + long - 13}" stroke="#a88a72" stroke-width="2" opacity=".45"/>'
            f'<rect x="{x - COLUMN / 2}" y="{top}" width="{COLUMN}" height="{long}" rx="{COLUMN / 2}" fill="url(#tube)" stroke="#fff" stroke-opacity=".18"/>'
            + "".join(f'<path d="M{x + COLUMN / 2 + 4} {y:.1f}h{10 if written else 6}" stroke="{SCALE_INK}" stroke-width="{2 if written else 1.2}" opacity=".8"/>'
                      + (type_(written, (x + COLUMN / 2 + 17, y + 1), 14, SCALE_INK, 600, 80, anchor="start") if written else "")
                      for share, written in marks for y in (middle + half * (1 - 2 * share),)))


def power_marks(written):
    return [(.5 + value / (2 * MOST_POWER), str(abs(value)) if written and value % 40 == 0 else "") for value in range(-80, 81, 20)]


def battery_marks(written):
    return [(value / 100, str(round(value)) if written and value % 25 == 0 else "") for value in (0, 12.5, 25, 37.5, 50, 62.5, 75, 87.5, 100)]


def labels(places, theme):
    return "".join(type_(written, (x, y), size, theme["ink"], 600, 100, size * .16) for written, (x, y, size) in places.items())


def lens(name, radius, theme, burning):
    middle, colour = radius + 5, COLOURS[name] if burning else theme["lens"]
    ink = theme["mark"] if not burning else "#fff" if colour == RED else "#1b0a04"
    return (f'<circle cx="{middle}" cy="{middle}" r="{middle}" fill="url(#lip)"/><circle cx="{middle}" cy="{middle}" r="{radius}" fill="{colour}"/>'
            f'<circle cx="{middle}" cy="{middle}" r="{radius}" fill="#000" opacity="{0 if burning else .45}"/><ellipse cx="{middle - radius * .2}" cy="{middle - radius * .45}" rx="{radius * .55}" ry="{radius * .28}" fill="#fff" opacity="{.4 if burning else .13}"/>'
            + icon(name, (middle, middle), radius * 1.25, ink, 3.4))


def dark_lenses(places, radius, theme):
    return "".join(f'<g transform="translate({x - radius - 5} {y - radius - 5})">{lens(name, radius, theme, False)}</g>' for name, (x, y) in places.items())


def brake(burning):
    width, height = BRAKE[2:]
    return (f'<rect width="{width}" height="{height}" rx="5" fill="url(#lip)"/><rect x="3" y="3" width="{width - 6}" height="{height - 6}" rx="3" fill="{"#ff3b2f" if burning else "#3a1411"}"/>'
            + type_("BRAKE", (width / 2, height / 2 + 1), 12, "#fff" if burning else "#a5736a", 700, 80))


def full_background(theme):
    drawn = shapes(theme) + metal(*FULL, theme)
    for x in (0, 1562):
        drawn += f'<rect x="{x}" width="38" height="600" fill="url(#wood)"/><rect x="{x}" width="38" height="600" filter="url(#grain)" opacity=".8"/>'
    drawn += f'<path d="M38 0V600M1562 0V600" stroke="#000" stroke-width="4" opacity=".6"/><path d="M41 0V600M1559 0V600" stroke="{theme["edge"]}" opacity=".35"/>'
    drawn += "".join(bay(box, theme) for box in FULL_BAYS.values()) + round_glass(FULL_LIMIT, theme["ring"]) + round_glass(DOORS_GLASS)
    drawn += column(FULL_COLUMNS["power"], power_marks(True)) + column(FULL_COLUMNS["battery"], battery_marks(True))
    drawn += type_("USE", (440, 104), 11, SCALE_INK, 600, 90, 1) + type_("CHARGE", (440, 364), 11, SCALE_INK, 600, 90, 1)
    drawn += rows(FULL_TUBES, FULL_COUNTERS) + labels(FULL_LABELS, theme) + dark_lenses(FULL_LAMPS, LENS, theme) + dark_lenses(FULL_TURNS, TURN, theme)
    drawn += f'<g transform="translate({BRAKE[0]} {BRAKE[1]})">{brake(False)}</g>'
    left, top, width, height = FULL_BAYS["speed"]
    drawn += ("<defs><linearGradient id='sheen' x1='0' y1='0' x2='1' y2='.35'><stop offset='.1' stop-color='#fff' stop-opacity='0'/><stop offset='.3' stop-color='#fff' stop-opacity='.07'/>"
              f"<stop offset='.42' stop-color='#fff' stop-opacity='0'/></linearGradient></defs><rect x='{left}' y='{top}' width='{width}' height='{height}' rx='10' fill='url(#sheen)'/>")
    return svg(*FULL, drawn)


def panel_background(theme):
    drawn = shapes(theme) + metal(*PANEL, theme) + "".join(bay(box, theme) for box in PANEL_BAYS.values()) + round_glass(PANEL_LIMIT, theme["ring"]) + round_glass(PANEL_WINDOW)
    drawn += column(PANEL_COLUMNS["power"], power_marks(False)) + column(PANEL_COLUMNS["battery"], battery_marks(False))
    return svg(*PANEL, drawn + rows(PANEL_TUBES, PANEL_COUNTERS) + labels(PANEL_LABELS, theme) + dark_lenses(PANEL_LAMPS, SMALL_LENS, theme) + dark_lenses(PANEL_TURNS, TURN, theme))


def numbers(signs, kind):
    """The lit numbers below each other, each with room for its glow."""
    height, (step, cell) = TUBES[kind][1], WHEELS.sizes[kind]
    long = height * NUMBER
    wide = long * (.052 if height > 100 else .075)
    cells = "".join(f'<g transform="translate(0 {at * cell})">{lit_sign(sign, step, cell, long, wide)}</g>' for at, sign in enumerate(signs) if sign != " ")
    return svg(step, cell * len(signs), cells)


def lit_sign(sign, width, height, long, wide):
    """Every number has a glow of its own, which must not reach into the next one."""
    return svg(width, height, glowing(sign_line(sign, width / 2, height / 2, long), wide, (width, height, (height - long) / 2)))


def dots(sign, width, kind):
    height, cell = TUBES[kind][1], WHEELS.sizes[kind][1]
    middle, radius = cell / 2 - height * BELOW_MIDDLE, max(1.8, TUBES[kind][0] * .055 + 1)
    places = (middle + height * .27,) if sign == "." else (middle - height * .1, middle + height * .14)
    places = [min(y, cell - 3) for y in places]
    return svg(width, cell, "".join(f'<circle cx="{width / 2}" cy="{y:.1f}" r="{radius * 1.9:.1f}" fill="#ff5a12" opacity=".5"/><circle cx="{width / 2}" cy="{y:.1f}" r="{radius:.1f}" fill="#ffd9a0"/>' for y in places))


def lit_column(half, glows_below, share=1):
    """A strip twice as long as its window. One half is dark and the other glows, so sliding it lets the column grow."""
    long = round(half * share)
    start, end = (long + 5, 2 * long + 20) if glows_below else (-20, long - 5)
    glow = glowing(f'<path d="M{COLUMN / 2} {start}V{end}"/>', COLUMN * .3, (COLUMN, 2 * long, COLUMN * .5))
    return svg(COLUMN, 2 * long, glow), long


def gears(chosen, size):
    (width, height), drawn = size, ""
    for at, letter in enumerate("PRND"):
        x = width * (at + .5)
        drawn += f'<rect x="{x - width * .42}" y="1" width="{width * .84}" height="{height - 2}" rx="5" fill="#0b0706" stroke="#fff" stroke-opacity=".12"/>'
        if letter == chosen:
            drawn += glowing(sign_line(letter, x, height / 2, height * .60, .8), height * .068, (4 * width, height, height * .3))
        else:
            drawn += f'<g fill="none" stroke="#c98f68" stroke-width="5" opacity=".32">{sign_line(letter, x, height / 2, height * .48, .8)}</g>'
    return svg(4 * width, height, drawn)


def limit_ring(dial):
    """While a limit is known, its ring shines. The tubes in the middle belong to the background."""
    radius = dial[1]
    return svg(2 * radius, 2 * radius, f'<circle cx="{radius}" cy="{radius}" r="{radius * .90}" fill="none" stroke="#ff3a22" stroke-width="{radius * .19}"/>'
               f'<circle cx="{radius}" cy="{radius}" r="{radius * .90}" fill="none" stroke="#ffb09a" stroke-width="{radius * .045}"/>')


@functools.cache
def window(folder, glass):
    return RoundWindow(LOOK, f"{OWN}/{folder}", glass, scene(shapes(THEMES["Day"])))


def tubes_in_metal():
    """Three small tubes for the choice of looks."""
    theme = THEMES["Day"]
    lit = "".join(f'<rect x="{x - 13}" y="9" width="26" height="42" rx="10" fill="#0c0706" stroke="#fff" stroke-opacity=".25"/>' + svg_at(x - 14, 8, glowing(sign_line(sign, 14, 23, 26), 2.8, (28, 46, 8)), 28, 46)
                  for x, sign in ((25, "0"), (53, "8"), (81, "7")))
    return svg(106, 60, shapes(theme) + metal(106, 60, theme) + f'<rect x="6" y="5" width="94" height="50" rx="8" fill="#0a0605" stroke="#3a3733" stroke-width="2"/>{lit}'), "TUBES"


def svg_at(left, top, content, width, height):
    return f'<g transform="translate({left} {top})">{svg(width, height, content)}</g>'


def drawings():
    """Every picture as (file, width, height, content). Tubes shine the same by day and by night."""
    for mode, theme in THEMES.items():
        yield f"{MAKER}/{mode}Mode/P3.png", *PANEL, panel_background(theme)
        yield f"{OWN}/{mode}/background.png", *FULL, full_background(theme)
        for radius, places in ((LENS, FULL_LAMPS), (SMALL_LENS, PANEL_LAMPS), (TURN, FULL_TURNS)):
            for name in places:
                box = 2 * radius + 10
                yield f"{OWN}/{mode}/lens{radius}_{name}.png", box, box, svg(box, box, shapes(theme) + lens(name, radius, theme, True))
    strips, between = WHEELS.used(FULL_COUNTERS, PANEL_COUNTERS)
    for kind, signs, _ in strips:
        yield WHEELS.picture(ANY_LIGHT, kind, signs), WHEELS.sizes[kind][0], WHEELS.sizes[kind][1] * len(signs), numbers(signs, kind)
    for kind, sign, width in between:
        yield WHEELS.picture(ANY_LIGHT, kind, sign), width, WHEELS.sizes[kind][1], dots(SIGNS[sign], width, kind)
    for half in (FULL_COLUMNS["power"][2], PANEL_COLUMNS["power"][2]):
        for name, glows_below in (("using", True), ("charging", False)):
            drawn, long = lit_column(half, glows_below)
            yield f"{OWN}/{name}{half}.png", COLUMN, 2 * long, drawn
    for half in (FULL_COLUMNS["battery"][2], PANEL_COLUMNS["battery"][2]):
        drawn, long = lit_column(half, True, 2)
        yield f"{OWN}/battery{half}.png", COLUMN, 2 * long, drawn
    for size, box in GEAR.items():
        for letter in "PRND":
            yield f"{OWN}/gear_{size}_{letter}.png", 4 * box[0], box[1], gears(letter, box)
    for dial in (FULL_LIMIT, PANEL_LIMIT):
        yield f"{OWN}/limit{dial[1]}.png", 2 * dial[1], 2 * dial[1], limit_ring(dial)
    yield f"{OWN}/brake.png", *BRAKE[2:], svg(*BRAKE[2:], shapes(THEMES["Day"]) + brake(True))
    yield from sidebar_drawings(OWN, sidebar_style(), tubes_in_metal())


def sidebar_style():
    theme = THEMES["Day"]
    back = svg(*SIZE, shapes(theme) + f'<clipPath id="room"><rect x="1" y="1" width="220" height="598" rx="24"/></clipPath><g clip-path="url(#room)">{metal(*SIZE, theme)}</g>'
               '<rect x="2" y="2" width="220" height="596" rx="23" fill="none" stroke="#3a3733" stroke-width="3"/>')
    return {"back": back, "front": theme["ink"], "quiet": theme["ink"], "tile": "#0c0706", "mark": "#ff9a4a"}


def around(places, radius, mode):
    box = 2 * radius + 10
    return {name: (f"{OWN}/{mode}/lens{radius}_{name}.png", (x - radius - 5, y - radius - 5, box, box)) for name, (x, y) in places.items()}


def columns(places):
    left = {name: x - COLUMN // 2 for name, (x, _, _) in places.items()}
    (_, middle, half), (_, battery_middle, battery_half) = places["power"], places["battery"]
    return {"UsingColumn": Slider(f"{OWN}/using{half}.png", (left["power"], middle - half, COLUMN, half), 2 * half),
            "ChargingColumn": Slider(f"{OWN}/charging{half}.png", (left["power"], middle, COLUMN, half), 2 * half),
            "BatteryColumn": Slider(f"{OWN}/battery{battery_half}.png", (left["battery"], battery_middle - battery_half, COLUMN, 2 * battery_half), 4 * battery_half)}


def face(mode, counters, places, lamps, limit, gear, gears_at, window, **more):
    (x, y), radius = limit
    width, height = GEAR[gear]
    return Face(WHEELS.counters(ANY_LIGHT, counters), lamps, (f"{OWN}/limit{radius}.png", (x - radius, y - radius, 2 * radius, 2 * radius)),
                (f"{OWN}/gear_{gear}_{{}}.png", (*gears_at, 4 * width, height)), window, sliders=columns(places), **more)


def full_face(mode):
    return face(mode, FULL_COUNTERS, FULL_COLUMNS, around(FULL_LAMPS, LENS, mode) | around(FULL_TURNS, TURN, mode), FULL_LIMIT, "full", FULL_GEARS,
                window("full", DOORS_GLASS), brake=(f"{OWN}/brake.png", BRAKE))


def panel_face(mode):
    return face(mode, PANEL_COUNTERS, PANEL_COLUMNS, around(PANEL_LAMPS, SMALL_LENS, mode) | around(PANEL_TURNS, TURN, mode), PANEL_LIMIT, "panel", PANEL_GEARS,
                window("panel", PANEL_WINDOW))


def main(maker, chrome):
    build(LOOK, OWN, maker, chrome, drawings, full_face, panel_face, warmer=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
