"""Builds the tubes look, glowing number tubes of real glass after laboratory instruments of the 1970s, into build/tubes/ui from the maker's own screens.

Usage: python designs/tubes.py <the display's own ui folder> <Chrome program>
"""
import functools
import pathlib
import sys

import rays
from assembly import FULL, PANEL, Face, Slider, Wheels, build, nothing_of
from bulb import BLUE, GREEN, ORANGE, RED, bulbs, neon_column, width_of_signs
from drawing import icon, kilowatts_at, path, radial, shining, sidebar_board, type_
from drawn_look import LAMP_COLOURS, WARNING_PARTS, with_flat_tire
from forge import Forge, brighter, kind, medal, shown
from looks import MAKER, Look
from round_window import RoundWindow
from scenes import tubes as scene
from sidebar import SIZE, sidebar_drawings
from too_fast import CHARGING_NUMBERS, ICE_NUMBERS, RED_NUMBERS
from vintage import LACQUERED
from vintage_pictures import svg, walnut

LOOK, OWN = Look("tubes", {"Saira": pathlib.Path(__file__).resolve().parent.parent / "fonts/saira.ttf"}), "tubes"
SCALE_INK = "#e8b98c"
GASES = {RED_NUMBERS: RED, ICE_NUMBERS: BLUE, CHARGING_NUMBERS: GREEN}
NIGHT = brighter(dict(light1="-.45,-.74,.62", size1=".50,.12", colour1="1.7,1.45,1.2", light2=".94,-.05,.55", size2=".08,.5", colour2=".8,.85,1.0", room=".010,.009,.009", ceiling=".095,.082,.070", eye="900."), 1.7)
DAY = dict(light1="-.45,-.74,.62", size1=".60,.20", colour1="5.6,5.5,5.2", light2=".94,-.05,.55", size2=".10,.6", colour2="2.4,2.6,2.8", room=".055,.056,.057", ceiling=".62,.63,.62", eye="900.")
# The front shines the same on both sides.
FROM_THE_MIDDLE = dict(light1="0.,-.80,.60", light2="0.,.88,.48", size1=".62,.12", size2=".62,.06", eye="900.")
# What the glass mirrors. It is the same by day and by night, because the numbers are.
GLASS_LIGHT = dict(light1="-.45,-.74,.62", size1=".50,.16", colour1="4.2,4.1,3.9", light2=".94,-.05,.58", size2=".08,.5", colour2="1.5,1.6,1.7", room=".030,.029,.028", ceiling=".26,.26,.26", eye=".5")
THEMES = {"Day": dict(ink="#11100e", shines=False, wood=(112, 70, 42), mark="#d9cdbd"), "Night": dict(ink="#ffb268", shines=True, wood=(112, 70, 42), mark="#a8967f")}
BRUSHED = "float w=noise(p.xy*vec2(.010,2.3))*.55+noise(p.xy*vec2(.045,1.1)+7.)*.45; m.colour*=.74+.50*w; m.rough+=.10*w;"
EXTRA = {"front": kind("#c2c1bc", 1, .24, grain=3, amount=.26, more=BRUSHED), "bezel": kind("#1c1b1a", .5, .36, .25, grain=4, amount=.04), "bay": kind("#100b08", 0, .30, .35, painted=True), "red rim": kind("#c0180f", 0, .25, .7, more="m.shine=m.colour*.22;"), "cheek": kind("#7a5236", 0, .30, .85, painted=True, worn=LACQUERED)}
# Every kind of tube with its width, its height and the room it takes in a row. The numbers stand in the middle of it.
TUBES = {"speed": (158, 286, 176), "panel_speed": (102, 190, 114), "narrow": (27, 78, 28), "wide": (34, 78, 38), "medium": (30, 66, 33), "slim": (23, 58, 25), "limit": (23, 58, 27), "low": (22, 50, 24)}
NUMBER, ROOM_FOR_GLOW, NARROW, BELOW_MIDDLE = .56, 1.36, .78, .02
ANY_LIGHT = "any_light"
WHEELS = Wheels(OWN, {kind: (step, round(height * NUMBER * ROOM_FOR_GLOW)) for kind, (_, height, step) in TUBES.items()}, fades=True, charging_glows=True,
                between={"Clock": (2, "colon", .42), "Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
SIGNS = {"colon": ":", "dot": "."}
FULL_BAYS = {"speed": (520, 74, 560, 318), "power": (300, 74, 176, 318), "battery": (1124, 74, 176, 318), "odometer": (52, 74, 220, 102), "trip": (52, 252, 220, 102),
             "clock": (1328, 74, 220, 102), "outside": (1328, 252, 220, 102), "gear": (526, 432, 196, 72), "limit": (747, 432, 106, 72), "range": (878, 432, 196, 72)}
PANEL_BAYS = {"speed": (112, 50, 352, 212), "limit": (236, 276, 104, 54), "power": (28, 310, 132, 130), "battery": (416, 310, 132, 130), "gear": (182, 359, 212, 44), "trip": (182, 418, 212, 62),
              "outside": (28, 488, 132, 66), "range": (416, 488, 132, 66)}
FULL_LABELS = {"KM/H": (800, 48, 17), "POWER": (388, 48, 15), "BATTERY %": (1212, 48, 15), "TOTAL KM": (162, 48, 15), "TRIP KM": (162, 228, 15), "CLOCK": (1438, 48, 15),
               "OUTSIDE \u00b0C": (1438, 228, 15), "GEAR": (624, 526, 14), "MAX": (800, 526, 14), "RANGE KM": (976, 526, 14)}
PANEL_LABELS = {"KM/H": (288, 28, 15), "MAX": (288, 347, 10), "POWER": (94, 461, 12), "BATTERY %": (482, 461, 12), "TRIP KM": (288, 500, 12), "OUTSIDE \u00b0C": (94, 573, 12), "RANGE KM": (482, 573, 12)}


def middle_of(bay):
    left, top, width, height = bay
    return left + width / 2, top + height / 2 + 2


FULL_TUBES = {"Speed": (middle_of(FULL_BAYS["speed"]), "speed"), "PowerCounter": ((428, 233), "slim"), "Battery": ((1252, 233), "slim"), "Odometer": (middle_of(FULL_BAYS["odometer"]), "narrow"),
              "TripCounter": (middle_of(FULL_BAYS["trip"]), "narrow"), "Clock": (middle_of(FULL_BAYS["clock"]), "wide"), "Outside": (middle_of(FULL_BAYS["outside"]), "wide"),
              "RangeCounter": ((976, 466), "medium"), "SpeedLimit": ((800, 467), "limit")}
PANEL_TUBES = {"Speed": (middle_of(PANEL_BAYS["speed"]), "panel_speed"), "PowerCounter": ((112, 377), "slim"), "Battery": ((500, 377), "slim"), "TripCounter": (middle_of(PANEL_BAYS["trip"]), "slim"),
               "Outside": (middle_of(PANEL_BAYS["outside"]), "slim"), "RangeCounter": (middle_of(PANEL_BAYS["range"]), "slim"), "SpeedLimit": ((288, 303), "low")}


def counters_in(tubes):
    return WHEELS.places(**{name: ((x, y + TUBES[kind][1] * BELOW_MIDDLE), kind) for name, ((x, y), kind) in tubes.items()})


FULL_COUNTERS, PANEL_COUNTERS = counters_in(FULL_TUBES), counters_in(PANEL_TUBES)
MOST_POWER, COLUMN = 84, 26
FULL_COLUMNS = {"power": (328, 233, 127), "battery": (1152, 233, 129)}
PANEL_COLUMNS = {"power": (50, 375, 49), "battery": (438, 375, 49)}
LENS, SMALL_LENS, TURN = 19, 14, 20
FULL_LAMPS = {"low": (359, 442), "side": (417, 442), "high": (359, 494), "fog": (417, 494), "hold": (1183, 442), "wheel": (1241, 442), "belt": (1183, 494), "brake": (1241, 494)}
FULL_WARNINGS = {"tire": (359, 546), "cup": (417, 546), "battery": (1183, 546), "snow": (1241, 546)}
PANEL_ROWS = ("low", "side", "high", "fog", "hold", "wheel"), ("belt", "brake", "battery", "tire", "cup", "snow")
PANEL_LENSES = {name: (188 + 40 * at, y) for y, row in zip((536, 575), PANEL_ROWS) for at, name in enumerate(row)}
PANEL_WARNINGS = {name: PANEL_LENSES.pop(name) for name in FULL_WARNINGS}
PANEL_LAMPS = PANEL_LENSES
FULL_TURNS, PANEL_TURNS = {"left": (497, 38), "right": (1103, 38)}, {"left": (50, 212), "right": (526, 212)}
FULL_WINDOW, PANEL_WINDOW, FULL_DOORS, PANEL_DOORS = ((1438, 468), 67), ((526, 92), 41), (162, 468), (50, 92)
GEAR = {"full": (47, 58), "panel": (48, 42)}
FULL_GEARS, PANEL_GEARS = (530, 439), (192, 360)


def narrow(kind_):
    width, height, _ = TUBES[kind_]
    return width_of_signs(width, height, NUMBER, NARROW)


def bulb_strip(kind_, letters, colours=ORANGE):
    """The calculated bulbs of these signs below each other, a dark one at the end."""
    width, height, step = TUBES[kind_]
    return bulbs(f"bulb-{kind_}", width, height, step, letters, colours, GLASS_LIGHT, NUMBER, narrow(kind_), .5 + BELOW_MIDDLE)


ALL_SIGNS = "0123456789", "+-"
signs_with = lambda sign: next(signs for signs in ALL_SIGNS if sign in signs)


def one_of(file, at, width, height, whole, left=0, top=0, first=0, tall=0):
    """One field of a picture that holds `whole` of them below each other, or only the rows from `first` on."""
    tall = tall or height
    return (f'<svg x="{left}" y="{top}" width="{width}" height="{tall}" viewBox="0 {at * height + first} {width} {tall}">{shown(file, 0, 0, width, height * whole)}</svg>')


def above_the_strip(kind_):
    """How much of a bulb shows above the part that changes with the number."""
    height, cell = TUBES[kind_][1], WHEELS.sizes[kind_][1]
    return round(height * (.5 + BELOW_MIDDLE) - cell / 2)


def standing(name, kind_, box):
    """The bulbs of one counter without their numbers. Where one always shines, its dome and its foot are lit."""
    width, height, step = TUBES[kind_]
    gap, before = WHEELS.gap(name, kind_), WHEELS.between.get(name, (99,))[0]
    drawn, top, cell = "", box[1] - above_the_strip(kind_), WHEELS.sizes[kind_][1]
    for at, (_, numbers, _) in enumerate(WHEELS.strips(name, kind_)):
        letters = signs_with(numbers.strip()[0])
        file, left, whole = bulb_strip(kind_, letters), box[0] + at * step + (gap if at >= before else 0), len(letters) + 1
        drawn += one_of(file, len(letters), step, height, whole, left, top)
        if " " not in numbers:
            first = above_the_strip(kind_) + SOFT_EDGE // 2
            drawn += one_of(file, len(letters) // 2, step, height, whole, left, top, 0, first) + one_of(file, len(letters) // 2, step, height, whole, left, box[1] + cell - SOFT_EDGE // 2, first + cell - SOFT_EDGE, height - first - cell + SOFT_EDGE)
    return drawn


SOFT_EDGE = 4


def rows(tubes, counters):
    return "".join(standing(name, kind_, counters[name][1]) for name, (_, kind_) in tubes.items())


def column_glass(half, colours=ORANGE):
    return neon_column(f"column-{half}", COLUMN - 4, 2 * half + 2 * PAST_THE_SCALE, COLUMN, GLASS_LIGHT, colours)


PAST_THE_SCALE = 17


def column(place):
    """The dark glass of a neon column."""
    x, middle, half = place
    tall = 2 * half + 2 * PAST_THE_SCALE
    return one_of(column_glass(half), 1, COLUMN, tall, 2, x - COLUMN // 2, middle - half - PAST_THE_SCALE)


def scale(place, marks):
    x, middle, half = place
    return "".join(path(f"M{x + COLUMN / 2 + 4} {y:.1f}h{10 if written else 6}", stroke=SCALE_INK, stroke_width=2 if written else 1.2)
                   + (type_(written, (x + COLUMN / 2 + 17, y + 1), 14, SCALE_INK, 600, 80, anchor="start") if written else "")
                   for share, written in marks for y in (middle + half * (1 - 2 * share),))


def power_marks(written):
    return [(.5 + value / (2 * MOST_POWER), str(kilowatts_at(value)) if written else "") for value in range(-80, 81, 20)]


def battery_marks(written):
    return [(value / 100, str(round(value)) if written and value % 25 == 0 else "") for value in (0, 12.5, 25, 37.5, 50, 62.5, 75, 87.5, 100)]


def labels(places, theme):
    return "".join(type_(written, (x, y), size, theme["ink"], 700, 100, size * .16) for written, (x, y, size) in places.items())



DARK_LENS = "#5d554c"


def lens(name, radius, theme, burning):
    """A pilot lamp: a domed lens of coloured plastic in a steel ring."""
    middle, colour = radius + 5, LAMP_COLOURS[name] if burning else DARK_LENS
    def dome(s):
        shine = "vec3 to=vec3(p.xy-100.,0.)/80.; m.shine=m.colour*(1.15-.85*dot(to.xy,to.xy));" if burning else ""
        s.kinds["lens"] = kind(colour, 0, .12, .5, more=shine)
        s.ring(100, 100, 80, 99, -4, 12, "satin", 5)
        s.add("max(length(vec3(q-vec2(100.,100.),p.z+110.))-138.,length(q-vec2(100.,100.))-81.)*.9", "lens")
    ink = theme["mark"] if not burning else "#fff" if name in ("belt", "brake", "high", "wheel", "battery", "flat") else "#1b0a04"
    glass = medal(f"lens-{colour[1:]}-{'on' if burning else 'off'}", (NIGHT if theme["shines"] else DAY) | {"soft": "true"}, ground="black", more=dome, passes=70)
    return f'<g transform="translate({middle} {middle}) scale({middle / 100:.4f})">{glass}</g>' + icon(name, (middle, middle), radius * 1.2, ink, 3.6)


def dark_lenses(places, radius, theme):
    return "".join(f'<g transform="translate({x - radius - 5} {y - radius - 5})">{lens(name, radius, theme, False)}</g>' for name, (x, y) in places.items())


def front(name, theme, size, bays, limit, scopes, printed, scales, lit, screws, cheeks=0):
    """The empty front: brushed metal between wooden cheeks, with a deep bay for everything that glows. lit names the places the numbers shine on, as (x, y, across, down)."""
    night, (width, height) = theme["shines"], size
    s = Forge(size, (brighter(NIGHT, .65) if night else DAY) | FROM_THE_MIDDLE, EXTRA, 1.0)
    s.board("front")
    if cheeks:
        wood = lambda x: f'<g transform="translate({x + cheeks} 0) rotate(90)">{walnut(theme["wood"], height, cheeks)}</g>'
        s.print(wood(0) + wood(width - cheeks))
        s.add(f"ext({cheeks - 1}.-min(q.x,{width}.-q.x),p.z,-20.,-19.,1.)", "bezel")
        s.add(f"ext(abs(q.x-{width / 2:.1f})*-1.+{width / 2 - cheeks:.1f},p.z,-20.,10.,5.)", "cheek")
    for box in bays:
        s.slot(box, "red rim" if box == limit else "bezel", *((8, 7, 12) if cheeks else (6, 6, 5)), "bay", 26)
    for (x, y), radius in scopes:
        s.well(x, y, radius, "bezel", 9, 7)
    for x, y in screws:
        s.screw(x, y, 7, 0, "satin", (x * 7 + y) % 180)
    s.print(scales, shines=True)
    glow = radial("warm", (0, "#ff5a10", .55), (.45, "#ff4400", .24), (1, "#ff3000", 0))
    s.glow += glow + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{across}" ry="{down}" fill="url(#warm)"/>' for x, y, across, down in lit)
    written = labels(printed, theme)
    return shown(s.picture(f"tubes-{name}-{'Night' if night else 'Day'}", 110), 0, 0, *size) + (shining(written) if night else written)


BEHIND_GLASS = '<filter id="behind" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="5" dy="7" stdDeviation="4" flood-color="#000" flood-opacity=".7"/></filter>'


def lit_places(tubes, counters):
    """Where the light of the numbers falls on the wall behind them."""
    for name, (_, kind_) in tubes.items():
        left, top, width, height = counters[name][1]
        yield left + width / 2, top + height / 2, width * .5 + TUBES[kind_][0] * .9, TUBES[kind_][1] * .72


FULL_SCREWS, PANEL_SCREWS = [(x, y) for x in (62, 1538) for y in (24, 576)], [(x, y) for x in (17, 559) for y in (17, 583)]


def full_background(theme):
    scales = scale(FULL_COLUMNS["power"], power_marks(True)) + scale(FULL_COLUMNS["battery"], battery_marks(True)) + type_("USE", (440, 104), 11, SCALE_INK, 600, 90, 1) + type_("CHARGE", (440, 364), 11, SCALE_INK, 600, 90, 1)
    drawn = front("full", theme, FULL, FULL_BAYS.values(), FULL_BAYS["limit"], (FULL_WINDOW, (FULL_DOORS, FULL_WINDOW[1])), FULL_LABELS, scales, lit_places(FULL_TUBES, FULL_COUNTERS), FULL_SCREWS, 38)
    return svg(*FULL, BEHIND_GLASS + drawn + f'<g filter="url(#behind)">{rows(FULL_TUBES, FULL_COUNTERS)}{column(FULL_COLUMNS["power"])}{column(FULL_COLUMNS["battery"])}</g>' + dark_lenses(FULL_LAMPS | FULL_WARNINGS, LENS, theme) + dark_lenses(FULL_TURNS, TURN, theme))


def panel_background(theme):
    drawn = front("panel", theme, PANEL, PANEL_BAYS.values(), PANEL_BAYS["limit"], (PANEL_WINDOW, (PANEL_DOORS, PANEL_WINDOW[1])), PANEL_LABELS, scale(PANEL_COLUMNS["power"], power_marks(False)) + scale(PANEL_COLUMNS["battery"], battery_marks(False)),
                  lit_places(PANEL_TUBES, PANEL_COUNTERS), PANEL_SCREWS)
    return svg(*PANEL, BEHIND_GLASS + drawn + f'<g filter="url(#behind)">{rows(PANEL_TUBES, PANEL_COUNTERS)}{column(PANEL_COLUMNS["power"])}{column(PANEL_COLUMNS["battery"])}</g>' + dark_lenses(PANEL_LAMPS | PANEL_WARNINGS, SMALL_LENS, theme) + dark_lenses(PANEL_TURNS, TURN, theme))


def soft_ends(width, height, content, top=SOFT_EDGE, bottom=SOFT_EDGE):
    """The picture fades out at its upper and lower end, so that nobody sees where it stops."""
    stops = "".join(f'<stop offset="{at / height:.4f}" stop-color="#fff" stop-opacity="{seen}"/>' for at, seen in ((0, 0 if top else 1), (top, 1), (height - bottom, 1), (height, 0 if bottom else 1)))
    return f'<defs><linearGradient id="ends" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient><mask id="soft"><rect width="{width}" height="{height}" fill="url(#ends)"/></mask></defs><g mask="url(#soft)">{content}</g>'


def numbers(signs, kind_, colours):
    """The lit bulbs below each other, as much of each as changes with the number."""
    height, (step, cell) = TUBES[kind_][1], WHEELS.sizes[kind_]
    letters = signs_with(signs.strip()[0])
    lit = lambda sign: soft_ends(step, cell, one_of(bulb_strip(kind_, letters, colours), letters.index(sign), step, height, len(letters) + 1, 0, 0, above_the_strip(kind_), cell))
    return svg(step, cell * len(signs), "".join(f'<g transform="translate(0 {at * cell})">{svg(step, cell, lit(sign))}</g>' for at, sign in enumerate(signs) if sign != " "))


def dots(sign, width, kind_):
    height, cell = TUBES[kind_][1], WHEELS.sizes[kind_][1]
    middle, radius = cell / 2 - height * BELOW_MIDDLE, max(1.8, TUBES[kind_][0] * .055 + 1)
    places = (middle + height * .27,) if sign == "." else (middle - height * .1, middle + height * .14)
    places = [min(y, cell - 3) for y in places]
    return svg(width, cell, "".join(f'<circle cx="{width / 2}" cy="{y:.1f}" r="{radius * 1.9:.1f}" fill="#ff5a12" opacity=".5"/><circle cx="{width / 2}" cy="{y:.1f}" r="{radius:.1f}" fill="#ffd9a0"/>' for y in places))


def lit_column(half, glows_below, share=1, colours=ORANGE):
    """A strip twice as long as its window. One half is dark and the other glows, so sliding it lets the column grow."""
    long = round(half * share)
    file, tall = column_glass(half, colours), 2 * half + 2 * PAST_THE_SCALE
    glow = soft_ends(COLUMN, long, one_of(file, 0, COLUMN, tall, 2, 0, 0, PAST_THE_SCALE, long), *((SOFT_EDGE, 0) if glows_below else (0, SOFT_EDGE)))
    return svg(COLUMN, 2 * long, f'<g transform="translate(0 {long if glows_below else 0})">{svg(COLUMN, long, glow)}</g>'), long


def gears(chosen, size):
    """A bulb for each gear, each with only one wire in it."""
    width, height = size
    bulb = lambda at, letter: one_of(bulbs(f"gear-{letter}", round(width * .74), height, width, letter, ORANGE, GLASS_LIGHT, .50, .84, .5 + BELOW_MIDDLE), 0 if letter == chosen else 1, width, height, 2, at * width)
    return svg(4 * width, height, "".join(bulb(at, letter) for at, letter in enumerate("PRND")))


@functools.cache
def window(folder, glass):
    return RoundWindow(LOOK, f"{OWN}/{folder}", glass, scene(""))


def board(width, height):
    s = Forge((width, height), DAY, EXTRA)
    s.board("front")
    return shown(s.picture("tubes-board", 110), 0, 0, width, height)


def tubes_in_metal():
    """Three tubes for the choice of looks."""
    file, (_, height, step) = bulb_strip("medium", ALL_SIGNS[0]), TUBES["medium"]
    lit = "".join(f'<g transform="translate({x} 7) scale(.72)">{one_of(file, int(sign), step, height, 11)}</g>' for x, sign in ((14, "0"), (41, "8"), (68, "7")))
    return svg(106, 60, f'<g transform="translate(0 0)">{board(178, 600)}</g><rect x="6" y="5" width="94" height="50" rx="8" fill="#0a0605" stroke="#26231f" stroke-width="2"/>{lit}'), "TUBES"


def drawings():
    """Every picture as (file, width, height, content). Tubes shine the same by day and by night."""
    for mode, theme in THEMES.items():
        yield f"{MAKER}/{mode}Mode/P3.png", *PANEL, panel_background(theme)
        yield f"{OWN}/{mode}/background.png", *FULL, full_background(theme)
        for radius, places in ((LENS, FULL_LAMPS | FULL_WARNINGS), (SMALL_LENS, PANEL_LAMPS | PANEL_WARNINGS), (TURN, FULL_TURNS)):
            for name in with_flat_tire(places):
                box = 2 * radius + 10
                yield f"{OWN}/{mode}/lens{radius}_{name}.png", box, box, svg(box, box, lens(name, radius, theme, True))
    strips, between = WHEELS.used(FULL_COUNTERS, PANEL_COUNTERS)
    for kind, signs, face in strips:
        yield WHEELS.picture(ANY_LIGHT, kind, signs, face), WHEELS.sizes[kind][0], WHEELS.sizes[kind][1] * len(signs), numbers(signs, kind, GASES.get(face, ORANGE))
    for kind, sign, width in between:
        yield WHEELS.picture(ANY_LIGHT, kind, sign), width, WHEELS.sizes[kind][1], dots(SIGNS[sign], width, kind)
    for half in (FULL_COLUMNS["power"][2], PANEL_COLUMNS["power"][2]):
        for name, glows_below, colours in (("using", True, ORANGE), ("charging", False, GREEN)):
            drawn, long = lit_column(half, glows_below, colours=colours)
            yield f"{OWN}/{name}{half}.png", COLUMN, 2 * long, drawn
    for half in (FULL_COLUMNS["battery"][2], PANEL_COLUMNS["battery"][2]):
        for name, colours in (("battery", ORANGE), ("low_battery", RED)):
            drawn, long = lit_column(half, True, 2, colours)
            yield f"{OWN}/{name}{half}.png", COLUMN, 2 * long, drawn
    for size, box in GEAR.items():
        for letter in "PRND":
            yield f"{OWN}/gear_{size}_{letter}.png", 4 * box[0], box[1], gears(letter, box)
    yield from sidebar_drawings(OWN, sidebar_style(), tubes_in_metal())


def sidebar_style():
    ink = THEMES["Day"]["ink"]
    return {"back": svg(*SIZE, sidebar_board(board(*SIZE), (1, 2, "#e9ecef"), (3.5, 3, "#8d9298"), (5.6, 1.2, "#3a3d41"))), "front": ink, "quiet": ink, "tile": "#0c0706", "mark": "#ff9a4a"}


def around(places, radius, mode):
    box = 2 * radius + 10
    return {name: (f"{OWN}/{mode}/lens{radius}_{name}.png", (x - radius - 5, y - radius - 5, box, box)) for name, (x, y) in places.items()}


def warnings(places, radius, mode):
    return {WARNING_PARTS[name]: lamp for name, lamp in around(with_flat_tire(places), radius, mode).items()}


def columns(places):
    left = {name: x - COLUMN // 2 for name, (x, _, _) in places.items()}
    (_, middle, half), (_, battery_middle, battery_half) = places["power"], places["battery"]
    return {"UsingColumn": Slider(f"{OWN}/using{half}.png", (left["power"], middle - half, COLUMN, half), 2 * half),
            "ChargingColumn": Slider(f"{OWN}/charging{half}.png", (left["power"], middle, COLUMN, half), 2 * half),
            **{name: Slider(f"{OWN}/{picture}{battery_half}.png", (left["battery"], battery_middle - battery_half, COLUMN, 2 * battery_half), 4 * battery_half) for name, picture in (("BatteryColumn", "battery"), ("LowBatteryColumn", "low_battery"))}}


def face(mode, counters, places, lamps, limit, gear, gears_at, window, doors, **more):
    width, height = GEAR[gear]
    return Face(WHEELS.counters(ANY_LIGHT, counters), lamps, (nothing_of(OWN), limit),
                (f"{OWN}/gear_{gear}_{{}}.png", (*gears_at, 4 * width, height)), window, doors, sliders=columns(places), **more)


def full_face(mode):
    return face(mode, FULL_COUNTERS, FULL_COLUMNS, around(FULL_LAMPS, LENS, mode) | around(FULL_TURNS, TURN, mode), FULL_BAYS["limit"], "full", FULL_GEARS,
                window("full", FULL_WINDOW), FULL_DOORS, shining_signs=warnings(FULL_WARNINGS, LENS, mode))


def panel_face(mode):
    return face(mode, PANEL_COUNTERS, PANEL_COLUMNS, around(PANEL_LAMPS, SMALL_LENS, mode) | around(PANEL_TURNS, TURN, mode), PANEL_BAYS["limit"], "panel", PANEL_GEARS,
                window("panel", PANEL_WINDOW), PANEL_DOORS, shining_signs=warnings(PANEL_WARNINGS, SMALL_LENS, mode))


def main(maker, chrome):
    rays.CHROME = chrome
    rays.calculate_ahead(lambda: list(drawings()))
    build(LOOK, OWN, maker, chrome, drawings, full_face, panel_face, fitted=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
