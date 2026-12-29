"""Builds the vintage look, after American cars of the late 1960s, for the display into build/vintage/ui from the maker's own screens.

Usage: python designs/vintage.py <the display's own ui folder> <Chrome program>
"""
import functools
import sys

from assembly import FULL as FULL_SIZE, PANEL as PANEL_SIZE, Face, Needle, Wheels, build, nothing_of, stop_pictures, stops
from looks import MAKER, Look
from round_window import RoundWindow
from scenes import vintage as scene
from sidebar import SIZE, sidebar_drawings
from too_fast import shining_stop, stop
from vintage_pictures import (AMBER, CAP, GREEN, NEEDLE, RED, SYMBOLS, THEMES, arc, big_dial, brake_lamp, dash, frame, gears, lamp, needle, roundness, shared_shapes, small_dial, strip, words)

LOOK, OWN = Look("vintage"), "vintage"
FIRST_ANGLE, NO_POWER, EMPTY = -120, -50, -125
# The power is left out: it turns further for driving than for charging, as the helper does without being told.
DIALS = "speed 0 240 240 battery 0 100 -110 temperature -20 40 -110"
FULL = {"speed": ((478, 270), 192), "power": ((1122, 270), 192), "temperature": ((132, 296), 96), "battery": ((1468, 296), 96)}
PANEL = {"speed": ((288, 214), 172), "power": ((488, 430), 68), "battery": ((88, 430), 68)}
FULL_WOOD, PANEL_WOOD = (8, 8, 1584, 584, 46), (2, 2, 572, 596, 34)
MIDDLE, PANEL_MIDDLE = 800, 288
UPPER, LOWER, ABOVE_UPPER, IN_SMALL_DIAL, BELOW_SMALL_HUB = -.31, .42, -.52, -.43, .385
WHEELS = Wheels(OWN, {"small": (15, 22), "small_limit": (17, 25), "large_limit": (21, 32), "medium": (20, 30), "drum": (26, 38), "large": (34, 50)},
                faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}},
                between={"Clock": (2, "colon", .47)})
SIGNS = {"colon": ":"}
GEARS = {"large": 56, "small": 46}
LAMP, PANEL_LAMP, TURN = 54, 38, 58
BRAKE = (86, 30)
FULL_LAMPS = {"low": (98, 450), "side": (166, 450), "high": (98, 510), "fog": (166, 510), "hold": (1434, 450), "belt": (1502, 450), "wheel": (1468, 510)}
PANEL_LAMPS = {"low": (219, 504), "side": (265, 504), "high": (311, 504), "fog": (357, 504), "hold": (219, 549), "wheel": (265, 549), "belt": (311, 549), "brake": (357, 549)}
FULL_TURNS, PANEL_TURNS = {"left": (752, 62), "right": (848, 62)}, {"left": (44, 48), "right": (532, 48)}
# The steering wheel hides the lower edge of the display.
FULL_GEARS, PANEL_GEARS = (MIDDLE - 2 * GEARS["large"], 420), (PANEL_MIDDLE - 2 * GEARS["small"], 430)
SIDEBAR_WOOD = (8, 8, 200, 584, 30)
BRAKE_BOX = (MIDDLE - BRAKE[0] // 2, 251, *BRAKE)


def speed_angle(speed):
    return FIRST_ANGLE + speed


def power_angle(power):
    return NO_POWER + power * (170 if power > 0 else 70) / 84


def battery_angle(percent):
    return EMPTY - 1.1 * percent


def temperature_angle(degrees):
    return EMPTY - 110 * (degrees + 20) / 60


def speedometer(centre, radius, theme):
    x, y = centre
    return big_dial(centre, radius, theme, speed_angle, range(0, 241, 2), range(0, 241, 20), "",
                    words((x, y + radius * .205), "KM/H", max(11, radius * .068), theme["dim"], spacing=1.5) + arc(centre, radius * .955, speed_angle(130), speed_angle(240), radius * .022, RED))


def power_dial(centre, radius, theme, title="POWER"):
    return big_dial(centre, radius, theme, power_angle, range(-80, 81, 4), range(-80, 81, 20 if radius > 100 else 40), title,
                    arc(centre, radius * .955, power_angle(-84), power_angle(0), radius * .022, GREEN)
                    + arc(centre, radius * .955, power_angle(70), power_angle(84), radius * .022, RED))


def battery_dial(centre, radius, theme):
    return small_dial(centre, radius, theme, "BATTERY %", battery_angle, range(0, 101, 10), (0, 50, 100), {0: "E", 100: "F"}, (0, 15))


def temperature_dial(centre, radius, theme):
    return small_dial(centre, radius, theme, "OUTSIDE \u00b0C", temperature_angle, range(-20, 41, 5), (-20, 10, 40), {-20: "-20", 40: "40"}, (-20, 0))


def dark_lamps(places, size):
    return "".join(f'<g transform="translate({x - size / 2} {y - size / 2})">{lamp(name, size, on=False)}</g>' for name, (x, y) in places.items())


def on_dial(dial, up):
    (x, y), radius = dial
    return x, y + up * radius


FULL_LIMIT, PANEL_LIMIT = ((478, 448), 52), ((288, 377), 43)
FULL_WINDOW, PANEL_WINDOW, FULL_DOORS, PANEL_DOORS = ((MIDDLE, 350), 52), ((531, 132), 32), (MIDDLE, 182), (45, 132)
FULL_COUNTERS = WHEELS.places(Speed=(on_dial(FULL["speed"], LOWER), "large"), Odometer=(on_dial(FULL["speed"], UPPER), "drum"),
                              TripCounter=(on_dial(FULL["power"], UPPER), "drum"), PowerCounter=(on_dial(FULL["power"], LOWER), "large"), RangeCounter=((132, 113), "large"), Clock=((1468, 113), "large"),
                               Battery=(on_dial(FULL["battery"], IN_SMALL_DIAL), "medium"), Outside=(on_dial(FULL["temperature"], IN_SMALL_DIAL), "medium"),
                               SpeedLimit=(FULL_LIMIT[0], "large_limit"))
PANEL_COUNTERS = WHEELS.places(Speed=(on_dial(PANEL["speed"], LOWER), "large"), TripCounter=(on_dial(PANEL["speed"], UPPER), "drum"),
                                RangeCounter=((88, 556), "drum"), Outside=((488, 556), "drum"), Battery=(on_dial(PANEL["battery"], IN_SMALL_DIAL), "small"), PowerCounter=(on_dial(PANEL["power"], BELOW_SMALL_HUB), "small"),
                                SpeedLimit=(PANEL_LIMIT[0], "small_limit"))


def frames(counters, *names):
    return "".join(frame(*counters[name][1]) for name in names)


def counter_title(dial, up, title, theme):
    return words(on_dial(dial, up), title, 13, theme["dim"], spacing=1.5)


def titled_frame(place, title, theme):
    """The title is inside, because letters on the grain of the wood are hard to read."""
    left, top, width, height = place
    return frame(left, top - 18, width, height + 18) + words((left + width / 2, top - 9), title, 13, theme["dim"], spacing=1)


def limit_dial(dial, theme):
    """Its edge touches the edge of the large dial from inside. The red ring says that it is a limit."""
    (x, y), radius = dial
    k = radius / 52
    ring = lambda reach, fill: f'<circle cx="{x}" cy="{y}" r="{reach * k:.2f}" fill="{fill}"/>'
    lit = ' filter="url(#lit)"' if theme["glow"] else ""
    return (ring(52, "url(#gold)") + ring(49, "#0c0b0a") + ring(43, "url(#face)") + f'<g{lit}><circle cx="{x}" cy="{y}" r="{45 * k:.2f}" fill="none" stroke="{RED}" stroke-width="{4 * k:.2f}"/>'
            + words((x, y - 31.5 * k), "LIMIT", 11 * k, theme["ink"], spacing=1) + "</g>")


def full_background(theme):
    return dash(1600, 600, FULL_WOOD, theme, speedometer(*FULL["speed"], theme) + power_dial(*FULL["power"], theme) + battery_dial(*FULL["battery"], theme)
                + temperature_dial(*FULL["temperature"], theme) + counter_title(FULL["speed"], ABOVE_UPPER, "TOTAL KM", theme) + counter_title(FULL["power"], ABOVE_UPPER, "TRIP KM", theme)
                + limit_dial(FULL_LIMIT, theme) + frames(FULL_COUNTERS, "Speed", "SpeedLimit", "Odometer", "TripCounter", "PowerCounter", "Battery", "Outside")
                + titled_frame(FULL_COUNTERS["RangeCounter"][1], "RANGE KM", theme) + titled_frame(FULL_COUNTERS["Clock"][1], "CLOCK", theme) + dark_lamps(FULL_LAMPS, LAMP)
                + dark_lamps(FULL_TURNS, TURN)
                + f'<g transform="translate({BRAKE_BOX[0]} {BRAKE_BOX[1]})">{brake_lamp(*BRAKE, on=False)}</g>' + small_glass(FULL_WINDOW) + small_glass((FULL_DOORS, FULL_WINDOW[1])) + frame(*FULL_GEARS, 4 * GEARS["large"], GEARS["large"]))


def panel_background(theme):
    return dash(576, 600, PANEL_WOOD, theme, speedometer(*PANEL["speed"], theme) + power_dial(*PANEL["power"], theme) + battery_dial(*PANEL["battery"], theme)
                + counter_title(PANEL["speed"], ABOVE_UPPER, "TRIP KM", theme) + limit_dial(PANEL_LIMIT, theme) + frames(PANEL_COUNTERS, "Speed", "SpeedLimit", "TripCounter", "PowerCounter", "Battery")
                + titled_frame(PANEL_COUNTERS["RangeCounter"][1], "RANGE KM", theme) + titled_frame(PANEL_COUNTERS["Outside"][1], "OUTSIDE &#176;C", theme) + dark_lamps(PANEL_LAMPS, PANEL_LAMP) + dark_lamps(PANEL_TURNS, TURN)
                + small_glass(PANEL_WINDOW) + small_glass((PANEL_DOORS, PANEL_WINDOW[1])) + frame(*PANEL_GEARS, 4 * GEARS["small"], GEARS["small"]))


def small_glass(window):
    (x, y), radius = window
    return "".join(f'<circle cx="{x}" cy="{y}" r="{radius * (1 + rim / 32):.1f}" fill="{fill}"/>' for rim, fill in ((6, "url(#gold)"), (5, "url(#lip)"), (2, "url(#chrome)"), (0, "url(#face)")))


def needle_size(radius):
    """Length and half width of the needle."""
    return round(radius * (.90 if radius > 100 else .74)), round(radius * (.135 if radius > 100 else .19))


def drawings():
    """Every picture as (file, width, height, content)."""
    for mode, theme in THEMES.items():
        yield f"{MAKER}/{mode}Mode/P3.png", *PANEL_SIZE, panel_background(theme)
        yield f"{OWN}/{mode}/background.png", *FULL_SIZE, full_background(theme)
    strips, between = WHEELS.used(FULL_COUNTERS, PANEL_COUNTERS)
    for mode, theme in THEMES.items():
        for wheel, numbers, face in strips:
            width, height = WHEELS.sizes[wheel]
            yield WHEELS.picture(mode, wheel, numbers, face), width, height * len(numbers), strip(numbers, width, height, theme["wheels"], face)
        for wheel, sign, width in between:
            height = WHEELS.sizes[wheel][1]
            yield WHEELS.picture(mode, wheel, sign), width, height, strip(SIGNS[sign], width, height, theme["wheels"])
    for size, tile in GEARS.items():
        for letter in "PRND":
            yield f"{OWN}/{size}{letter}.png", 4 * tile, tile, gears(letter, tile)
    for size, box in (("large", LAMP), ("small", PANEL_LAMP), ("turn", TURN)):
        for name in SYMBOLS:
            yield f"{OWN}/lamp_{size}_{name}.png", box, box, lamp(name, box, on=True)
    for size in WHEELS.fronts(FULL_COUNTERS, PANEL_COUNTERS):
        yield WHEELS.front(*size), *size, roundness(*size)
    yield f"{OWN}/brake.png", *BRAKE, brake_lamp(*BRAKE, on=True)
    for radius in sorted({radius for _, radius in (*FULL.values(), *PANEL.values())}):
        reach, hub = needle_size(radius)
        yield f"{OWN}/needle{radius}.png", 2 * hub, reach + hub, needle(reach, hub)
    for _, radius in (FULL["speed"], PANEL["speed"]):
        yield from stop_pictures(OWN, {mode: (f"{shared_shapes(theme)}<defs>{CAP}</defs>", stop(radius, clamp(theme), NEEDLE)) for mode, theme in THEMES.items()}, radius, shining_stop(radius))
    yield from sidebar_drawings(OWN, sidebar_style(), dial_in_walnut())


def dial_in_walnut():
    """A dial in walnut, for the choice of looks."""
    theme, dial = THEMES["Day"], ((53, 52), 34)
    marks = arc(*dial[:1], 30, -120, 120, 1.5, theme["ink"]) + "".join(arc((53, 52), 28, angle - 1.5, angle + 1.5, 5, theme["ink"]) for angle in range(-120, 121, 24)) + arc((53, 52), 30, 40, 120, 2.5, RED)
    return dash(106, 60, (-6, -6, 118, 80, 4), theme, '<circle cx="53" cy="52" r="42" fill="url(#gold)"/><circle cx="53" cy="52" r="40" fill="url(#lip)"/><circle cx="53" cy="52" r="35" fill="url(#chrome)"/>'
                '<circle cx="53" cy="52" r="33" fill="url(#face)"/>' + marks + '<path d="M51.600 52L36 30L54.400 50Z" fill="#ff4a1c"/><circle cx="53" cy="52" r="5" fill="url(#chrome)"/>'), "CLASSIC"


def sidebar_style():
    """One sidebar serves day and night, so its wood lies between the two."""
    theme = THEMES["Day"] | {"wood": (92, 66, 45)}
    return {"back": dash(*SIZE, SIDEBAR_WOOD, theme, ""), "front": theme["ink"], "quiet": theme["ink"], "tile": "#14110ee6", "mark": AMBER}


def lamps(places, size, box):
    return {name: (f"{OWN}/lamp_{size}_{name}.png", (x - box // 2, y - box // 2, box, box)) for name, (x, y) in places.items()}


def limit(dial):
    (x, y), radius = dial
    return nothing_of(OWN), (x - radius, y - radius, 2 * radius, 2 * radius)


def gear_box(size, at):
    return f"{OWN}/{size}{{}}.png", (*at, 4 * GEARS[size], GEARS[size])


def turning(dial, rests_at):
    centre, radius = dial
    reach, hub = needle_size(radius)
    return Needle(f"{OWN}/needle{radius}.png", 2 * hub, reach, hub, centre, rests_at)


def clamp(theme):
    """Its cap is the one of the hub."""
    dark = ' style="filter:brightness(.45)"' if theme["glow"] else ""
    return ('<path d="M-9 -203H15V-181Q3 -176 -9 -181Z" fill="url(#chrome)" stroke="#2a2622"/><circle cx="3" cy="-191" r="6.6" fill="#0a0a0b"/>'
            f'<circle cx="3" cy="-191" r="5.5" fill="url(#cap)"{dark}/>')


def needles(dials):
    resting = {"speed": FIRST_ANGLE, "power": NO_POWER, "battery": EMPTY, "temperature": EMPTY}
    return {f"{name.title()}Needle": turning(dial, resting[name]) for name, dial in dials.items()}


@functools.cache
def round_window(mode, glass, folder=""):
    return RoundWindow(LOOK, f"{OWN}/{folder}{mode}", glass, scene(shared_shapes(THEMES[mode]), THEMES[mode]))


def panel_face(mode):
    return Face(WHEELS.counters(mode, PANEL_COUNTERS), lamps(PANEL_LAMPS, "small", PANEL_LAMP) | lamps(PANEL_TURNS, "turn", TURN),
                limit(PANEL_LIMIT), gear_box("small", PANEL_GEARS), round_window(mode, PANEL_WINDOW, "panel/"), PANEL_DOORS, needles=needles(PANEL) | stops(OWN, mode, PANEL["speed"], FIRST_ANGLE), dials=DIALS)


def full_face(mode):
    return Face(WHEELS.counters(mode, FULL_COUNTERS), lamps(FULL_LAMPS, "large", LAMP) | lamps(FULL_TURNS, "turn", TURN),
                limit(FULL_LIMIT), gear_box("large", FULL_GEARS),
                round_window(mode, FULL_WINDOW), FULL_DOORS, needles=needles(FULL) | stops(OWN, mode, FULL["speed"], FIRST_ANGLE), dials=DIALS, brake=(f"{OWN}/brake.png", BRAKE_BOX))


def main(maker, chrome):
    build(LOOK, OWN, maker, chrome, drawings, full_face, panel_face)


if __name__ == "__main__":
    main(*sys.argv[1:])
