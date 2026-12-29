"""What stands in the round window of each look: a real instrument of its time for the following distance, and a car for its doors."""
import itertools
import math

from drawing import point, radial, ticks, type_, wedge
from round_window import DOORS, Number, Scene, Strip
from vintage_lettering import written
from vintage_pictures import words

MOST = 7
MIDDLE = 0, 0
RED = "#ff4632"


def glow(name, size):
    """Drawn in points of the window, so that a thin line keeps its light."""
    return (f'<filter id="{name}" filterUnits="userSpaceOnUse" x="-140" y="-140" width="700" height="280"><feGaussianBlur stdDeviation="{size}" result="far"/>'
            f'<feGaussianBlur in="SourceGraphic" stdDeviation="{size * .35:.2f}" result="near"/><feMerge><feMergeNode in="far"/><feMergeNode in="near"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


GLOWS = "<defs>" + glow("strong", 5) + glow("weak", 2.5) + "</defs>"


def shining(content, how="weak"):
    return f'<g filter="url(#{how})">{content}</g>'


def tag(name, **values):
    return f"<{name} " + " ".join(f'{key.replace("_", "-")}="{value}"' for key, value in values.items()) + "/>"


def path(line, **values):
    return tag("path", d=line, **values)


def rect(left, top, width, height, **values):
    return tag("rect", x=round(left, 2), y=round(top, 2), width=round(width, 2), height=round(height, 2), **values)


def circle(x, y, radius, **values):
    return tag("circle", cx=x, cy=y, r=radius, **values)


def mirrored(content):
    return content + f'<g transform="scale(-1 1)">{content}</g>'


def ink(line, colour, wide, seen=1):
    return path(line, fill="none", stroke=colour, stroke_width=wide, stroke_linejoin="round", stroke_linecap="round", opacity=seen)


def polygon(points, close=True):
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + ("Z" if close else "")


# Wood and round dials: the floating drum of a dashboard compass, and a car etched into the dial with a jewel lamp for every door.
STEP_OF_THE_COMPASS, COMPASS = 44, (-84, -37, 168, 79)
JEWELS = {"hood": (0, -57), "left_front": (-33, -14), "right_front": (33, -14), "left_back": (-33, 28), "right_back": (33, 28), "trunk": (0, 70)}
JEWEL = 11.5


def compass_tape(theme):
    left, top, width, height = COMPASS
    drawn = rect(left, top, width + (MOST - 1) * STEP_OF_THE_COMPASS, height, fill="#46484c")
    for quarter in range(4 * (MOST - 1) + 1):
        x, whole = quarter * STEP_OF_THE_COMPASS / 4, quarter % 4 == 0
        drawn += path(f"M{x} -36V{-18 if whole else -26}", stroke=theme["ink"], stroke_width=3 if whole else 1.6)
        if whole:
            drawn += written(str(quarter // 4 + 1), (x, 11), 44, theme["ink"])
    return drawn


def compass_front():
    """The drum darkens to its sides, and the chrome around it covers the corners."""
    left, top, width, height = COMPASS
    shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .96), (.2, .45), (.42, 0), (.58, 0), (.8, .45), (1, .96)))
    opening = "M-81 -29Q0 -42 81 -29V33Q0 46 -81 33Z"
    return (f'<defs><linearGradient id="drum" gradientUnits="userSpaceOnUse" x1="{left}" x2="{left + width}" y1="0" y2="0">{shade}</linearGradient></defs>' + rect(left, top, width, height, fill="url(#drum)")
            + path("M-81 -29Q0 -42 81 -29L81 -10Q0 -23 -81 -10Z", fill="#fff", opacity=.10) + path("M0 -37V-17M0 33V42", stroke="#ff4a1c", stroke_width=3)
            + path(f"M{left} {top}H{left + width}V{top + height}H{left}Z{opening}", fill="url(#chrome)", fill_rule="evenodd") + path(opening, fill="none", stroke="#000", stroke_width=1.5))


def jewel(at, lit):
    (x, y), facets = at, ""
    for turn in range(0, 360, 45):
        u, v = point(at, JEWEL * .92, turn)
        facets += path(f"M{x} {y}L{u:.1f} {v:.1f}", stroke="#fff", stroke_width=.8, opacity=.28 if lit else .10)
    glass = circle(x, y, JEWEL, fill="url(#lit_jewel)" if lit else "url(#dark_jewel)")
    return circle(x, y, JEWEL + 4, fill="url(#chrome)") + circle(x, y, JEWEL + 1.5, fill="#111") + (shining(glass, "strong") if lit else glass) + facets


def vintage(shapes, theme):
    cream, spot = theme["ink"], "cx='.38' cy='.3' r='.8'"
    jewels = "<defs>" + radial("lit_jewel", (0, "#ffd2c4", 1), (.25, "#ff4a36", 1), (1, "#8d0d06", 1), at=spot) + radial("dark_jewel", (0, "#a0605a", 1), (.3, "#4a1512", 1), (1, "#1c0605", 1), at=spot) + "</defs>"
    car = (ink("M-23 -82Q0 -89 23 -82Q30 -79 30 -69L28 -24Q26 0 29 24L31 70Q31 82 23 84H-23Q-31 82 -31 70L-29 24Q-26 0 -28 -24L-30 -69Q-30 -79 -23 -82Z", cream, 2.4)
           + ink("M-23 -22Q0 -33 23 -22L18 -5H-18ZM-17 31H17L22 52Q0 58 -22 52Z", cream, 1.8) + ink("M-10 -80L-9 -34M10 -80L9 -34M-20 -1V27M20 -1V27", cream, 1.4, .7))
    left, top, width, height = COMPASS
    behind = words((0, -62), "DISTANCE", 18, cream, spacing=1) + rect(left - 4, top - 4, width + 8, height + 8, rx=7, fill="url(#chrome)")
    return Scene(shapes + GLOWS + jewels, behind, car + "".join(jewel(at, False) for at in JEWELS.values()), {door: jewel(JEWELS[door], True) for door in DOORS},
                 strips={"DistanceTape": Strip(COMPASS, (width + (MOST - 1) * STEP_OF_THE_COMPASS, height), compass_tape(theme), compass_front())})


# Art Deco: a road that shines from the sun towards the driver, and a winged badge whose open feathers turn red.
HORIZON, ROAD_BEGINS, FIRST_STEP, STEPS_GROW = -22, -19, 8, 1.24
SHAFTS = {"hood": "M-12 -42L-22 -70L-9 -74L-6 -46H-3L-4 -80H4L3 -46H6L9 -74L22 -70L12 -42Z", "trunk": "M-13 40H13L20 58H12L14 72H5L0 84L-5 72H-14L-12 58H-20Z"}


def feathers(top, long, side, fill):
    lines = "".join(path(f"M12 {top + at * 6.4}H{long - at * 9}Q{long - at * 9 - 3} {top + at * 6.4 + 5.2} {long - at * 9 - 12} {top + at * 6.4 + 5.2}H12Z", fill=fill) for at in range(4))
    return f'<g transform="scale({side} 1)">{lines}</g>'


def deco(shapes, theme):
    edge = lambda y: 5 + (y - HORIZON) * .60
    tops = [ROAD_BEGINS + sum(FIRST_STEP * STEPS_GROW ** at for at in range(number)) for number in range(MOST + 1)]
    step = lambda top, low, fill: path(f"M{-edge(top)} {top}H{edge(top)}L{edge(low)} {low}H{-edge(low)}Z", fill=fill)
    steps = [(top, below - 2.4) for top, below in itertools.pairwise(tops)]
    rays = "".join(wedge((0, HORIZON), 30, 96, turn, turn + 7.5, "url(#brass)", 'opacity=".75"') for turn in range(-90, 90, 15)) + wedge((0, HORIZON), .1, 26, -90, 90, "url(#brass)")
    round_ = '<clipPath id="round"><circle r="97"/></clipPath>'
    behind = (f'{round_}<g clip-path="url(#round)">{rays}' + rect(-100, HORIZON, 200, 130, fill=theme["land"]) + path(f"M-100 {HORIZON}H100", stroke="url(#brass)", stroke_width=2.5)
              + "".join(step(*at, theme["road"]) for at in steps)
              + path(f"M{-edge(HORIZON) - 3} {HORIZON}L{-edge(100) - 4} 100M{edge(HORIZON) + 3} {HORIZON}L{edge(100) + 4} 100", stroke="url(#brass)", stroke_width=2.5) + "</g>")
    wings = {f"{side}_{row}": (top, long, turn) for side, turn in (("left", -1), ("right", 1)) for row, top, long in (("front", -32, 92), ("back", 2, 72))}
    parts = lambda fill: {name: feathers(*at, fill) for name, at in wings.items()} | {name: path(line, fill=fill) for name, line in SHAFTS.items()}
    body = (path("M0 -44C13 -36 15 -14 14 2C13 22 8 34 0 42C-8 34 -13 22 -14 2C-15 -14 -13 -36 0 -44Z", fill="#0b1c1b", stroke="url(#brass)", stroke_width=3)
            + path("M0 -34V32M-7 -8Q0 -14 7 -8", stroke="url(#brass)", stroke_width=2, fill="none"))
    return Scene(shapes + GLOWS, behind, "".join(parts("url(#brass)").values()) + body, {name: shining(drawn) for name, drawn in parts(RED).items()},
                 marks=[f'{round_}<g clip-path="url(#round)">{shining(step(*at, "#ffd98c"))}</g>' for at in steps])


# The cockpit: a radar with the car ahead as its echo, and flag windows on a car with a glass roof.
RING, LANE, ECHO = 13, 9, (-20, -98, 40, 92)
RADAR_GREEN = "#54ff8f"
FLAGS = {"hood": (0, -54), "left_front": (-50, -20), "right_front": (50, -20), "left_back": (-50, 28), "right_back": (50, 28), "trunk": (0, 55)}
FLAG_NAMES = {"hood": ("HOOD", -71), "left_front": ("LF", -42), "right_front": ("RF", -42), "left_back": ("LR", 5), "right_back": ("RR", 5), "trunk": ("TRUNK", 72)}


def radar_face():
    colours = "<defs>" + radial("screen", (0, "#0c3a20", 1), (1, "#03140a", 1)) + "</defs>"
    slant = 64.3
    rings = "".join(circle(0, 0, RING * number, fill="none", stroke="#2f9a59", stroke_width=1.1, opacity=.6) for number in range(1, MOST + 1))
    return (colours + circle(0, 0, 97, fill="url(#screen)") + rings + path(f"M-91 0H91M0 -91V91M{-slant} {-slant}L{slant} {slant}M{-slant} {slant}L{slant} {-slant}", stroke="#2f9a59", stroke_width=.8, opacity=.42)
            + ticks(MIDDLE, 97, 92, range(0, 360, 10), 1.2, "#4fc97f") + ticks(MIDDLE, 97, 88, range(0, 360, 30), 2.2, "#7dffb0") + path("M0 -8L5.500 6L0 3L-5.500 6Z", fill="#eafff0"))


def radar_beam():
    pieces, span = 48, 110
    fading = "".join(wedge(MIDDLE, .1, 91, -span + at * span / pieces, -span + (at + 1) * span / pieces + .4, RADAR_GREEN, f'opacity="{.5 * ((at + 1) / pieces) ** 2:.4f}"') for at in range(pieces))
    return fading + path("M0 0V-91", stroke="#d9ffe4", stroke_width=2.2)


def cockpit(shapes, theme, lettered):
    """The letters are too small to be read on the narrow screen."""
    white, half = theme["ink"], lambda line, wide, seen=1: mirrored(ink(line, white, wide, seen))
    way = [rect(-LANE, -RING * number + 1.2, 2 * LANE, RING - (9 if number == 1 else 2.4), fill=RADAR_GREEN, opacity=.42) for number in range(1, MOST + 1)]
    echo = shining(path(f"M-11 {-RING}Q0 {-RING - 3} 11 {-RING}", stroke="#c9ffd9", stroke_width=7, fill="none"), "weak")
    car = (half("M0 -84C16 -84 27 -79 31 -66C33 -56 32 -44 32 -30L33 34C33 52 32 66 28 75C23 83 12 85 0 85", 1.9, .9) + half("M0 -41C12 -41 21 -37 25 -29L22 -4V24L24 38C16 43 8 44 0 44", 1.9, .9)
           + half("M0 -12C8 -12 15 -11 22 -8M0 17C8 17 15 16 22 14", 1.2, .6))
    size = lambda door: (38, 19) if door in ("hood", "trunk") else (38, 21)

    def flag(door, fill):
        (x, y), (width, height) = FLAGS[door], size(door)
        return (rect(x - width / 2 - 2.5, y - height / 2 - 2.5, width + 5, height + 5, rx=3.5, fill="#9a9e9c") + rect(x - width / 2, y - height / 2, width, height, rx=2, fill=fill)
                + rect(x - width / 2, y - height / 2, width, 4, fill="#000", opacity=.45))

    letters = "".join(type_(name, (FLAGS[door][0], y), 12, white, 650, 85, .7) for door, (name, y) in FLAG_NAMES.items()) if lettered else ""
    stripes = '<defs><pattern id="stripes" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="12" height="12" fill="#f4ead6"/><rect width="6" height="12" fill="#d8281a"/></pattern></defs>'
    left, top, width, height = ECHO
    dimmed = lambda content: f'<g opacity="{theme["radar"]}">{content}</g>'
    return Scene(shapes + GLOWS + stripes, dimmed(radar_face()), car + "".join(flag(door, "#0a0a0a") for door in DOORS) + letters, {door: flag(door, "url(#stripes)") for door in DOORS},
                 marks=way, strips={"DistanceTape": Strip(ECHO, (width, height + (MOST - 1) * RING), echo)}, beam=dimmed(radar_beam()))


# The number tubes: an amber oscilloscope with two pulses, whose gap is the distance, and a car of thin lines on the same screen.
GRID, CELL, TRACE, FIRST_PULSE, FIRST_GAP, STEP_OF_THE_PULSE = (-74, -60, 148, 120), 18.5, 34, -60, 25, 16
SCREEN, AMBER, HOT, DIM = "#160904", "#ff9c4a", "#fff0dc", "#b06a35"
TURNED, TILTED, LARGE = math.radians(-36), math.radians(34), 36
OUTLINE = (-2.2, .25), (-2.2, .85), (-1.35, .9), (-.75, 1.3), (.1, 1.3), (.95, .85), (2.25, .55), (2.25, .25)


def seen_from_above(spot):
    """Where a spot of the car lies on the screen: across, ahead and up in the car."""
    across, ahead, up = spot
    u, v = across * math.cos(TURNED) + ahead * math.sin(TURNED), -across * math.sin(TURNED) + ahead * math.cos(TURNED)
    return u * LARGE + 2, 14 - (up * math.cos(TILTED) + v * math.sin(TILTED)) * LARGE


def frame(spots, close=True):
    return polygon(map(seen_from_above, spots), close)


def grid():
    left, top, width, height = GRID
    lines = "".join(f"M{x} {top}V{top + height}" for x in (at * CELL for at in range(-3, 4))) + "".join(f"M{left} {y}H{left + width}" for y in (at * CELL for at in range(-3, 4)))
    fine = "".join(f"M{at * CELL / 4:.1f} -3V3" for at in range(-15, 16)) + "".join(f"M-3 {at * CELL / 4:.1f}H3" for at in range(-12, 13))
    return path(lines, stroke=DIM, stroke_width=.9, opacity=.34) + path(fine, stroke=DIM, stroke_width=.9, opacity=.5) + rect(left, top, width, height, fill="none", stroke=DIM, stroke_width=1.4, opacity=.6)


def screen():
    return circle(0, 0, 99, fill=SCREEN) + grid()


def trace():
    """The echo stands where it does at the largest distance, and the strip slides it back."""
    at = FIRST_PULSE + FIRST_GAP + (MOST - 1) * STEP_OF_THE_PULSE
    left, end = GRID[0] - 5, GRID[0] + GRID[2] + (MOST - 1) * STEP_OF_THE_PULSE + 5
    return shining(ink(f"M{left} {TRACE}H{at - 7}L{at - 3.5} {TRACE - 12}L{at} {TRACE - 48}L{at + 3.5} {TRACE - 10}L{at + 7} {TRACE}H{end}", AMBER, 3.4), "strong")


def phosphor():
    """The line is brightest where the beam has just been, on its left, and has nearly gone where the beam comes next."""
    left, top, width, height = GRID
    fading = "".join(f'<stop offset="{at}" stop-color="{SCREEN}" stop-opacity="{dark}"/>' for at, dark in ((0, .93), (.3, .82), (.6, .58), (.85, .25), (1, 0)))
    return (f'<defs><linearGradient id="fading" gradientUnits="userSpaceOnUse" x1="{left}" x2="{left + width}" y1="0" y2="0" spreadMethod="repeat">{fading}</linearGradient></defs>'
            + rect(left, top, 2 * width, height, fill="url(#fading)"))


def wire_car():
    half = lambda up: .95 if up <= .9 else .68
    drawn = "".join(frame([(side * half(up), ahead, up) for ahead, up in OUTLINE]) for side in (-1, 1)) + "".join(frame([(-half(up), ahead, up), (half(up), ahead, up)], False) for ahead, up in OUTLINE)
    for side in (-1, 1):
        drawn += frame([(side * .95, -1.35, .88), (side * .95, .95, .84)], False) + "".join(frame([(side * .95, ahead, .25), (side * .95, ahead, .86)], False) for ahead in (.85, -.2, -1.15))
        drawn += "".join(frame([(side * .96, axle + .34 * math.cos(turn * math.pi / 8), .25 + .34 * math.sin(turn * math.pi / 8)) for turn in range(16)]) for axle in (1.45, -1.45))
    return ink(drawn, AMBER, 1.6, .7)


def open_wire_doors():
    swung, risen, found = math.radians(62), math.radians(58), {}
    for side, turn in (("left", -1), ("right", 1)):
        for row, hinge, long in (("front", .85, 1.05), ("back", -.2, .95)):
            across, ahead, end, back = turn * .95, hinge, turn * (.95 + long * math.sin(swung)), hinge - long * math.cos(swung)
            found[f"{side}_{row}"] = (frame([(across, ahead, .28), (across, ahead, .86), (end, back, .86), (end, back, .28)])
                                      + frame([(across, ahead, .86), (across - turn * .15, ahead - .45, 1.28), (end - turn * .2, back + .05, 1.28), (end, back, .86)]))
    lid = lambda hinge, up, long, way: frame([(-.85, hinge, up), (.85, hinge, up), (.85, hinge + way * long * math.cos(risen), up + long * math.sin(risen)), (-.85, hinge + way * long * math.cos(risen), up + long * math.sin(risen))])
    found |= {"trunk": lid(-1.35, .9, .9, -1), "hood": lid(.95, .85, 1.1, 1)}
    return {door: shining(path(drawn, stroke=HOT, stroke_width=3, fill=AMBER, fill_opacity=.30, stroke_linejoin="round"), "strong") for door, drawn in found.items()}


def tubes(shapes):
    left, top, width, height = GRID
    pulse = f"M{left} {TRACE}H{FIRST_PULSE - 5}L{FIRST_PULSE} {top + 9}L{FIRST_PULSE + 5} {TRACE}"
    number = lambda sign: type_(sign, (0, 1), 34, "#ffb878", 600, 90, extra='filter="url(#weak)"')
    return Scene(shapes + GLOWS, screen() + shining(ink(pulse, AMBER, 3.4), "strong"), screen() + wire_car(), open_wire_doors(), number=Number((50, -38), (30, 38), number, True),
                 strips={"DistancePulse": Strip(GRID, (width + (MOST - 1) * STEP_OF_THE_PULSE, height), trace()), "Phosphor": Strip(GRID, (2 * width, height), phosphor(), grid())})
