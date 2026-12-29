"""Builds the Art Deco look, brass fans inlaid in lacquer after the 1930s, into build/deco/ui from the maker's own screens.

Usage: python designs/deco.py <the display's own ui folder> <Chrome program>
"""
import functools
import sys

from assembly import FULL, PANEL, Face, Needle, Wheels, build, stop_pictures, stops
from drawing import arc, circle, icon, lines, linear, path, point, ticks, wedge
from looks import MAKER, Look
from round_window import RoundWindow
from scenes import deco as scene
from sidebar import SIZE, sidebar_drawings
from too_fast import RED_NUMBERS, red_number, red_wheel, shining_stop, stop
from vintage_pictures import AMBER, BLUE, svg

LOOK, OWN = Look("deco"), "deco"
THEMES = {
    "Day": dict(lacquer=("#12403c", "#0a2a29", "#061b1b"), scale="#c9a45a", scales=.20, face="#fbf1d8", rays=("#e3cd99", "#f5e8c8"), ink="#1c1712",
                brass=("#fff0bd", "#c2923f", "#f7dc98", "#8b6224", "#e2bb68"), needle="#b3261c", hub=("#14403c", "#07201f"), lit="#f8e9c2", window="#0b1c1b", glow=False,
                label="#e6c989", charging="#2f8f63", chosen="url(#brass)", land="#0a2a29", road="#164b46"),
    "Night": dict(lacquer=("#0d0f10", "#070809", "#030303"), scale="#a57c36", scales=.17, face="#2a1d0c", rays=("#3a2810", "#1d1306"), ink="#ffc766",
                  brass=("#a88645", "#5a3f16", "#98753a", "#35240c", "#79592a"), needle="#ff5a36", hub=("#181109", "#120c06"), lit="#ffc766", window="#050403", glow=True,
                  label="#c99a4c", charging="#46d08d", chosen="#ffc766", land="#0c0906", road="#3a2810"),
}
SPEED, POWER, BATTERY = (.69, -82.8), (.88, 0), (1.48, -74)
DIALS = "speed 0 240 {:g} power -84 84 {:g} battery 0 100 {:g}".format(*(round(per * span, 2) for (per, _), span in ((SPEED, 240), (POWER, 168), (BATTERY, 100))))
RESTS = {"speed": SPEED[1], "power": -84 * POWER[0], "battery": BATTERY[1]}
# How much of a fan its hub takes. The one of the speed needs room for the limit above the number.
HUBS, HUB, REACH = {380: .46, 232: .52}, .348, .87
FULL_FANS = {"speed": ((800, 436), 380), "power": ((212, 262), 166), "battery": ((1388, 262), 166)}
PANEL_FANS = {"speed": ((288, 274), 232), "power": ((108, 412), 88), "battery": ((468, 412), 88)}
WHEELS = Wheels(OWN, {"small": (20, 28), "limit": (24, 34), "panel_limit": (16, 23), "medium": (24, 36), "drum": (28, 42), "speed": (30, 42), "large": (44, 62)},
                faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}, "SpeedLimit": dict.fromkeys(range(3), "enamel")}, between={"Clock": (2, "colon", .46)})
SIGNS = {"colon": ":"}
FULL_COUNTERS = WHEELS.places(Speed=((800, 392), "large"), PowerCounter=((212, 238), "small"), Battery=((1388, 238), "small"), TripCounter=((212, 334), "drum"),
                              Outside=((212, 416), "medium"), RangeCounter=((1388, 334), "drum"), Clock=((1388, 416), "medium"), Odometer=((925, 480), "medium"),
                              SpeedLimit=((800, 318), "limit"))
PANEL_COUNTERS = WHEELS.places(Speed=((288, 248), "speed"), PowerCounter=((108, 446), "small"), Battery=((468, 446), "small"), TripCounter=((288, 424), "medium"),
                               Outside=((108, 514), "medium"), RangeCounter=((468, 514), "medium"), SpeedLimit=((288, 191), "panel_limit"))
LAMP, TURN, GEAR = 40, (58, 42), {"full": (58, 56), "panel": (40, 42)}
FULL_LAMPS = {**{name: (212 + 46 * at, 519) for at, name in zip((-1.5, -.5, .5, 1.5), ("low", "side", "high", "fog"))},
              **{name: (1388 + 46 * at, 519) for at, name in zip((-1.5, -.5, .5, 1.5), ("hold", "wheel", "belt", "brake"))}}
PANEL_LAMPS = {**{name: (288 + 40 * at, 496) for at, name in zip((-1.5, -.5, .5, 1.5), ("low", "side", "high", "fog"))},
               **{name: (228 + 40 * at, 540) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}
FULL_TURNS, PANEL_TURNS = {"left": (560, 50), "right": (1040, 50)}, {"left": (146, 40), "right": (430, 40)}
FULL_LIMIT, PANEL_LIMIT = (749, 284, 102, 68), (252, 166, 72, 50)
FULL_WINDOW, PANEL_WINDOW, FULL_DOORS, PANEL_DOORS = ((1160, 112), 50), ((516, 68), 35), (440, 112), (60, 68)
FULL_GEARS, PANEL_GEARS = (546, 454), (208, 322)
COLOURS = {"low": "#35c877", "side": "#35c877", "high": BLUE, "fog": AMBER, "hold": "#35c877", "wheel": BLUE, "belt": "#ff3b2f", "brake": "#ff3b2f"}


def on(scale, value):
    return scale[0] * value + scale[1]


def shapes(theme):
    """The colours every drawing of the look uses."""
    glow = ('<filter id="lit" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" result="far"/><feGaussianBlur in="SourceGraphic" stdDeviation="1.8" result="near"/>'
            '<feMerge><feMergeNode in="far"/><feMergeNode in="near"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    return ("<defs>" + linear("lacquer", *theme["lacquer"], to="x2='.3' y2='1'") + linear("brass", *theme["brass"], to="x2='.7' y2='1'") + linear("hub", *theme["hub"]) + glow
            + '<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="7" stdDeviation="9" flood-color="#000" flood-opacity=".6"/></filter></defs>')


def lit(theme, content):
    return f'<g filter="url(#lit)">{content}</g>' if theme["glow"] else content


def scales(width, height, theme):
    """Fish scales, each covering the ones above it."""
    rows = ""
    for row in range(-1, height // 46 + 2):
        for column in range(-1, width // 92 + 2):
            x, y = column * 92 + row % 2 * 46, row * 46 + 46
            rows += f'<path d="M{x - 46} {y}A46 46 0 0 1 {x + 46} {y}Z" fill="url(#lacquer)"/>' + "".join(
                f'<path d="M{x - reach} {y}A{reach} {reach} 0 0 1 {x + reach} {y}" fill="none" stroke="{theme["scale"]}" stroke-width="{wide}"/>'
                for reach, wide in ((46, 1.8), (36, 1), (27, 1), (18, 1)))
    return f'<rect width="{width}" height="{height}" fill="url(#lacquer)"/><g opacity="{theme["scales"]}">{rows}</g>'


def edge(width, height):
    def line(inset, step, wide):
        far, low = width - inset, height - inset
        return (f'<path d="M{inset} {inset + 2 * step}h{step}v{-step}h{step}v{-step}H{far - 2 * step}v{step}h{step}v{step}h{step}V{low - 2 * step}h{-step}v{step}h{-step}v{step}'
                f'H{inset + 2 * step}v{-step}h{-step}v{-step}h{-step}Z" fill="none" stroke="url(#brass)" stroke-width="{wide}"/>')
    return line(9, 15, 3) + line(19, 14, 1)


def tower(middle, top, width, height, step=14, steps=3):
    """A block whose lower corners step in like a skyscraper."""
    drawn = ""
    for grow, fill in ((5, "url(#brass)"), (0, "url(#hub)")):
        left, right, low = middle - width / 2 - grow, middle + width / 2 + grow, top + height + grow
        drawn += (f'<path d="M{left} {top - grow}H{right}V{low - step * steps}' + f"h{-step}v{step}" * steps + f"H{left + step * steps}" + f"v{-step}h{-step}" * steps + f'Z" fill="{fill}"/>')
    return f'<g filter="url(#shadow)">{drawn}</g>'


def stepped(middle, top, wide, deep):
    """The plinth of a fan: every step is narrower than the one above. deep gives how far each reaches down and its half width."""
    drawn = ""
    for grow, fill in ((5, "url(#brass)"), (0, "url(#hub)")):
        right = "".join(f"V{top + low + grow}H{middle + half + grow}" for low, half in zip([low for low, _ in deep], [half for _, half in deep][1:]))
        left = "".join(f"V{top + low + grow}H{middle - half - grow}" for low, half in reversed(list(zip([low for low, _ in deep], [half for _, half in deep]))))
        drawn += f'<path d="M{middle - wide - grow} {top}H{middle + wide + grow}{right}V{top + deep[-1][0] + grow}H{middle - deep[-1][1] - grow}{left}Z" fill="{fill}"/>'
    return f'<g filter="url(#shadow)">{drawn}</g>'


def hub_of(radius):
    return radius * HUBS.get(radius, HUB)


def fan(dial, scale, numbers, fine, size, theme, rays, red=None, green=None, narrow=.86):
    centre, radius = dial
    part, inner = radius / 396, hub_of(radius)
    drawn = f'<g filter="url(#shadow)">{wedge(centre, .1, radius + 13 * part + 3, -90, 90, "url(#brass)")}</g>'
    drawn += wedge(centre, .1, radius + 8 * part + 1, -90, 90, "#0b0906") + wedge(centre, .1, radius + 3 * part, -90, 90, "url(#brass)") + wedge(centre, .1, radius, -90, 90, theme["face"])
    drawn += "".join(wedge(centre, inner, radius * .74, -90 + ray * 180 / rays, -90 + (ray + 1) * 180 / rays, theme["rays"][ray % 2]) for ray in range(rays))
    drawn += "".join(arc(centre, radius * at, -90, 90, wide * part + .4, "url(#brass)") for at, wide in ((.75, 3.5), (.725, 1.2)))
    for span, colour in ((red, theme["needle"]), (green, theme["charging"])):
        if span:
            drawn += arc(centre, radius * .965, on(scale, span[0]), on(scale, span[1]), 7 * part + 2, colour)
    marks = ticks(centre, radius * .985, radius * .945, [on(scale, value) for value in fine], 1.3, theme["ink"])
    marks += ticks(centre, radius * .985, radius * .915, [on(scale, value) for value in numbers], 3.4 * part + .8, theme["ink"])
    marks += "".join(lines(str(abs(value)), point(centre, radius * .838, on(scale, value)), size, theme["ink"], 9 if size > 30 else 11, on(scale, value), narrow=narrow, gap=12)
                     for value in numbers)
    return (drawn + lit(theme, marks) + wedge(centre, .1, inner, -90, 90, "url(#brass)") + wedge(centre, .1, inner - 4 * part - 1, -90, 90, "url(#hub)"))


def speed_fan(dial, theme):
    size = dial[1] / 396
    return fan(dial, SPEED, range(0, 241, 20), range(0, 241, 5), 38 * size + 1, theme, 36, red=(130, 240), narrow=.74)


def power_fan(dial, theme):
    small = dial[1] < 100
    return fan(dial, POWER, (-80, 0, 80) if small else (-80, -40, 0, 40, 80), range(-80, 81, 20 if small else 10), 13 if small else 20, theme, 18, green=(-84, 0))


def battery_fan(dial, theme):
    small = dial[1] < 100
    return fan(dial, BATTERY, (0, 50, 100) if small else (0, 25, 50, 75, 100), range(0, 101, 10 if small else 5), 13 if small else 20, theme, 18, red=(0, 12))


def frame(box, pad=5):
    left, top, width, height = box
    return (f'<rect x="{left - pad}" y="{top - pad}" width="{width + 2 * pad}" height="{height + 2 * pad}" rx="3" fill="url(#brass)"/>'
            f'<rect x="{left - 1}" y="{top - 1}" width="{width + 2}" height="{height + 2}" fill="#050505"/>')


def frames(counters, *without):
    return "".join(frame(box) for name, (_, box) in counters.items() if name not in without)


def title(written, at, size, theme):
    return lines(written, at, size, theme["label"], 10, gap=28)


def medallion(dial):
    (x, y), radius = dial
    rays = "".join(wedge(dial[0], radius * .30, radius * .92, angle, angle + 7, "url(#brass)", 'opacity=".16"') for angle in range(0, 360, 15))
    return (f'<g filter="url(#shadow)"><circle cx="{x}" cy="{y}" r="{radius + 6}" fill="url(#brass)"/><circle cx="{x}" cy="{y}" r="{radius + 2}" fill="#0b0906"/></g>'
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="url(#hub)"/>{rays}')


def lamp(name, theme, burning):
    middle = LAMP / 2
    glass = COLOURS[name] if burning else theme["window"]
    ink = "#fff" if burning else theme["label"]
    return (f'<circle cx="{middle}" cy="{middle}" r="{middle - 1}" fill="url(#brass)"/><circle cx="{middle}" cy="{middle}" r="{middle - 3}" fill="#050505"/>'
            f'<circle cx="{middle}" cy="{middle}" r="{middle - 4}" fill="{glass}"/><g opacity="{1 if burning else .45}">{icon(name, (middle, middle), LAMP * .62, ink, 3.6)}</g>')


def turn(name, theme, burning):
    (width, height), way = TURN, 1 if name == "right" else -1
    middle, colour = width / 2 - 8 * way, "#42d67e" if burning else theme["label"]
    chevrons = "".join(f'<path d="M{middle + way * (at * 13 - 12)} 5l{way * 16} 16l{-way * 16} 16" fill="none" stroke="{colour}" stroke-width="5"/>' for at in range(3))
    return f'<g opacity="{1 if burning else .45}">{chevrons}</g>'


def standing(places, size, draw, theme):
    """The dark lamps are part of the background."""
    return "".join(f'<g transform="translate({x - size[0] / 2} {y - size[1] / 2})">{draw(name, theme, False)}</g>' for name, (x, y) in places.items())


def pictures_between(theme, lamps, turns):
    return standing(lamps, (LAMP, LAMP), lamp, theme) + standing(turns, TURN, turn, theme)


def dark_limit(box, theme):
    left, top, *size = box
    return f'<g transform="translate({left} {top})">{limit_sign(*size, theme, known=False)}</g>'


def full_background(theme):
    drawn = shapes(theme) + scales(*FULL, theme) + edge(*FULL)
    for middle in (212, 1388):
        drawn += tower(middle, 262, 324, 212)
        drawn += "".join(f'<path d="M{middle + side * (150 - at * 7)} 274V{446 - at * 14}" stroke="url(#brass)" stroke-width="1.4"/>' for side in (-1, 1) for at in range(4))
    drawn += stepped(800, 436, 396, ((16, 396), (36, 350), (62, 310), (86, 256)))
    drawn += power_fan(FULL_FANS["power"], theme) + battery_fan(FULL_FANS["battery"], theme) + speed_fan(FULL_FANS["speed"], theme)
    drawn += frames(FULL_COUNTERS, "SpeedLimit", "LitSpeed") + medallion(FULL_WINDOW) + medallion((FULL_DOORS, FULL_WINDOW[1]))
    for written, at, size in (("POWER", (212, 290), 14), ("BATTERY %", (1388, 290), 14), ("TRIP KM", (212, 375), 12), ("OUTSIDE \u00b0C", (212, 451), 10.5),
                              ("RANGE KM", (1388, 375), 12), ("CLOCK", (1388, 451), 10.5), ("KM/H", (800, 451), 10.5), ("TOTAL KM", (925, 514), 10.5)):
        drawn += title(written, at, size, theme)
    return svg(*FULL, drawn + dark_limit(FULL_LIMIT, theme) + pictures_between(theme, FULL_LAMPS, FULL_TURNS))


def panel_background(theme):
    drawn = shapes(theme) + scales(*PANEL, theme) + edge(*PANEL)
    for middle in (108, 468):
        drawn += tower(middle, 412, 156, 146, 10, 2)
    drawn += stepped(288, 274, 242, ((14, 242), (32, 200), (290, 84)))
    drawn += power_fan(PANEL_FANS["power"], theme) + battery_fan(PANEL_FANS["battery"], theme) + speed_fan(PANEL_FANS["speed"], theme)
    drawn += frames(PANEL_COUNTERS, "SpeedLimit", "LitSpeed") + medallion(PANEL_WINDOW) + medallion((PANEL_DOORS, PANEL_WINDOW[1]))
    for written, at, size in (("POWER", (108, 473), 10), ("BATTERY %", (468, 473), 10), ("OUTSIDE \u00b0C", (108, 544), 9.5), ("RANGE KM", (468, 544), 9.5), ("TRIP KM", (288, 457), 10.5)):
        drawn += title(written, at, size, theme)
    return svg(*PANEL, drawn + dark_limit(PANEL_LIMIT, theme) + pictures_between(theme, PANEL_LAMPS, PANEL_TURNS))


def wheel(signs, width, height, theme, face):
    colour, ink = {"white": (theme["lit"], theme["window"]), "enamel": ("#f3e4bd", "#17110b")}.get(face, (theme["window"], theme["lit"]))
    number = lambda sign, at: lines(sign, (width / 2, height * (at + .5)), height * .66, ink, 9 if height > 50 else 11 if sign != ":" else 17, narrow=min(.8, width / height * 1.16))
    if face == RED_NUMBERS:
        return svg(width, height * len(signs), red_wheel(width, height, len(signs)) + "".join(red_number(number(sign, at), (0, at * height, width, height)) for at, sign in enumerate(signs)))
    numbers = "".join(number(sign, at) for at, sign in enumerate(signs) if sign != " ")
    whole = height * len(signs)
    return svg(width, whole, f'<rect width="{width}" height="{whole}" fill="#000"/><rect x=".7" width="{width - 1.4}" height="{whole}" fill="{colour}"/>{numbers}')


def roundness(width, height):
    shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .7), (.3, .05), (.7, .05), (1, .7)))
    return svg(width, height, f'<defs><linearGradient id="roll" x1="0" y1="0" x2="0" y2="1">{shade}</linearGradient></defs><rect width="{width}" height="{height}" fill="url(#roll)"/>')


def limit_sign(width, height, theme, known=True):
    """A stepped plaque like the sign over the entrance of a cinema, with the number in its middle."""
    step, band, foot = width * .20, height * .24, height * .07
    outline = lambda edge: (f"M{edge} {height - foot - edge}V{band * .86 + edge}H{step * .5 + edge}V{band * .43 + edge}H{step + edge}V{edge}H{width - step - edge}V{band * .43 + edge}H{width - step * .5 - edge}"
                            f"V{band * .86 + edge}H{width - edge}V{height - foot - edge}Z")
    left, top = width * .10, band + height * .01
    room = f'x="{left}" y="{top}" width="{width - 2 * left}" height="{height - 2 * top}"'
    return (shapes(theme) + f'<path d="{outline(0)}" fill="url(#brass)"/><path d="{outline(2)}" fill="{"#a5281c" if known else theme["window"]}"/><rect {room} fill="#f3e4bd" stroke="url(#brass)" stroke-width="4"/>'
            + lines("MAX", (width / 2, band * .62), band * .50, "#ffe9bd" if known else theme["label"], 10, gap=30))


def gears(chosen, tile, theme):
    (width, height), drawn = tile, shapes(theme)
    for at, letter in enumerate("PRND"):
        x, middle = width * (at + .5), height * .53
        if letter == chosen:
            half, low = width * .42, height - 1
            drawn += f'<path d="M{x - half} {low}V{height * .22}h6v-6h{2 * half - 12}v6h6V{low}Z" fill="{theme["chosen"]}"/>' + lines(letter, (x, middle), height * .54, "#1a0f05", 11)
        else:
            drawn += lines(letter, (x, middle), height * .42, theme["label"], 8, extra='opacity=".62"')
    return svg(4 * width, height, drawn)


def needle_size(radius):
    """Half its width, and how far it reaches from the hub."""
    return round(9 * radius / 396 + 5), round(radius * REACH)


def needle(radius, theme):
    """Only the part outside the hub. Its thin tip passes over the numbers, far enough to strike the stop."""
    half, reach = needle_size(radius)
    inner, foot = hub_of(radius) - 1, half * .62
    middle = reach - max(radius * .52, inner + 2 * half)
    low = reach - (inner ** 2 - foot ** 2) ** .5
    return svg(2 * half, reach + 2, f'<path d="M{half} 0L{half + foot} {low:.2f}A{inner} {inner} 0 0 0 {half - foot} {low:.2f}Z" fill="{theme["needle"]}"/>'
               f'<circle cx="{half}" cy="{middle}" r="{half * .8}" fill="{theme["needle"]}"/><circle cx="{half}" cy="{middle}" r="{half * .38}" fill="{theme["face"]}"/>')


def clamp(theme):
    """Brass in steps, like everything here, with the ring of the needle."""
    drawn = (path("M-13 -204H19V-196H15V-188H11V-180H-5V-188H-9V-196H-13Z", fill="url(#brass)", stroke="#0b0906", stroke_width=1.2)
            + circle(3, -193, 5, fill=theme["needle"]) + circle(3, -193, 2.3, fill=theme["face"]))
    return f'<g transform="translate(3 -192) scale(.66) translate(-3 192)">{drawn}</g>'


def tile():
    theme = THEMES["Day"]
    dial = (53, 56), 46
    rays = "".join(wedge(dial[0], 14, 46, -90 + at * 15, -75 + at * 15, theme["rays"][at % 2]) for at in range(12))
    return svg(106, 60, shapes(theme) + '<rect width="106" height="60" fill="url(#lacquer)"/>' + wedge(dial[0], .1, 49, -90, 90, "url(#brass)") + rays
               + f'<path d="M36 18L56 44L50 48Z" fill="{theme["needle"]}"/>' + wedge(dial[0], .1, 15, -90, 90, "url(#brass)") + wedge(dial[0], .1, 12, -90, 90, "url(#hub)")), "ART DECO"


@functools.cache
def window(mode, glass, folder=""):
    return RoundWindow(LOOK, f"{OWN}/{folder}{mode}", glass, scene(shapes(THEMES[mode]), THEMES[mode]))


def drawings():
    """Every picture as (file, width, height, content)."""
    for mode, theme in THEMES.items():
        yield f"{MAKER}/{mode}Mode/P3.png", *PANEL, panel_background(theme)
        yield f"{OWN}/{mode}/background.png", *FULL, full_background(theme)
    strips, between = WHEELS.used(FULL_COUNTERS, PANEL_COUNTERS)
    for mode, theme in THEMES.items():
        for kind, numbers, face in strips:
            width, height = WHEELS.sizes[kind]
            yield WHEELS.picture(mode, kind, numbers, face), width, height * len(numbers), wheel(numbers, width, height, theme, face)
        for kind, sign, width in between:
            height = WHEELS.sizes[kind][1]
            yield WHEELS.picture(mode, kind, sign), width, height, wheel(SIGNS[sign], width, height, theme, "")
        for dial, radius in sorted({(name, radius) for fans in (FULL_FANS, PANEL_FANS) for name, (_, radius) in fans.items()}):
            half, reach = needle_size(radius)
            yield f"{OWN}/{mode}/needle_{dial}{radius}.png", 2 * half, reach + 2, needle(radius, theme)
        for size, box in GEAR.items():
            for letter in "PRND":
                yield f"{OWN}/{mode}/gear_{size}_{letter}.png", 4 * box[0], box[1], gears(letter, box, theme)
        for name in FULL_LAMPS:
            yield f"{OWN}/{mode}/lamp_{name}.png", LAMP, LAMP, svg(LAMP, LAMP, shapes(theme) + lamp(name, theme, True))
    for name in FULL_TURNS:
        yield f"{OWN}/turn_{name}.png", *TURN, svg(*TURN, turn(name, THEMES["Day"], True))
    for mode, theme in THEMES.items():
        for _, _, *size in (FULL_LIMIT, PANEL_LIMIT):
            yield f"{OWN}/{mode}/limit{size[0]}.png", *size, svg(*size, limit_sign(*size, theme))
    for _, radius in (FULL_FANS["speed"], PANEL_FANS["speed"]):
        yield from stop_pictures(OWN, {mode: (shapes(theme), stop(radius, clamp(theme), theme["needle"])) for mode, theme in THEMES.items()}, radius, shining_stop(radius))
    for size in WHEELS.fronts(FULL_COUNTERS, PANEL_COUNTERS):
        yield WHEELS.front(*size), *size, roundness(*size)
    yield from sidebar_drawings(OWN, sidebar_style(), tile())


def sidebar_style():
    theme = THEMES["Day"]
    back = svg(*SIZE, shapes(theme) + f'<clipPath id="room"><rect x="1" y="1" width="220" height="598" rx="24"/></clipPath><g clip-path="url(#room)">{scales(*SIZE, theme)}</g>'
               '<rect x="3" y="3" width="220" height="594" rx="22" fill="none" stroke="url(#brass)" stroke-width="3"/>')
    return {"back": back, "front": theme["label"], "quiet": theme["label"], "tile": "#04100fe6", "mark": "#ffdf9a"}


def around(places, size, folder):
    return {name: (f"{OWN}/{folder}{name}.png", (round(x - size[0] / 2), round(y - size[1] / 2), *size)) for name, (x, y) in places.items()}


def face(mode, counters, fans, lamps, turns, limit, gear, gears_at, window, doors, **more):
    width, height = GEAR[gear]
    needles = {f"{name.title()}Needle": Needle(f"{OWN}/{mode}/needle_{name}{size}.png", 2 * needle_size(size)[0], needle_size(size)[1], 2, centre, RESTS[name])
               for name, (centre, size) in fans.items()}
    return Face(WHEELS.counters(mode, counters), around(lamps, (LAMP, LAMP), f"{mode}/lamp_") | around(turns, TURN, "turn_"),
                (f"{OWN}/{mode}/limit{limit[2]}.png", limit), (f"{OWN}/{mode}/gear_{gear}_{{}}.png", (*gears_at, 4 * width, height)),
                window, doors, needles=needles | stops(OWN, mode, fans["speed"], RESTS["speed"]), dials=DIALS, **more)


def full_face(mode):
    return face(mode, FULL_COUNTERS, FULL_FANS, FULL_LAMPS, FULL_TURNS, FULL_LIMIT, "full", FULL_GEARS,
                window(mode, FULL_WINDOW), FULL_DOORS)


def panel_face(mode):
    return face(mode, PANEL_COUNTERS, PANEL_FANS, PANEL_LAMPS, PANEL_TURNS, PANEL_LIMIT, "panel", PANEL_GEARS, window(mode, PANEL_WINDOW, "panel/"), PANEL_DOORS)


def main(maker, chrome):
    build(LOOK, OWN, maker, chrome, drawings, full_face, panel_face, warmer=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
