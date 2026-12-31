"""A round screen as on old radars and sonars: a beam that turns, an afterglow that fades behind it, noise, and the echo of the car ahead."""
import math
import random

from drawing import circle, path, shining, ticks
from forge import kind, medal
from vintage_pictures import point

BEAM_AT = 38


def arc_shape(radius, start, end):
    (a, b), (c, d) = point((0, 0), radius, start), point((0, 0), radius, end)
    return f"M{a:.2f} {b:.2f}A{radius} {radius} 0 {int(end - start > 180)} 1 {c:.2f} {d:.2f}"


def glass_of(name, light, colour, grid, bearings=True, depth=12):
    """The curved tube with its engraved rings, lit a little from inside."""
    lines = "".join(circle(0, 0, r, fill="none", stroke=colour, stroke_width=.8, opacity=grid) for r in (22, 44, 66, 84)) + path("M-84 0H84M0 -84V84", stroke=colour, stroke_width=.7, opacity=grid * .8)
    if bearings:
        lines += ticks((0, 0), 98, 94, range(0, 360, 5), .7, colour, 'opacity=".7"') + ticks((0, 0), 98, 91.5, range(0, 360, 30), 1.3, colour, 'opacity=".9"')
    def tube(s):
        s.kinds["tube"] = kind("#020604", 0, .85, 0, painted=True)
        s.add("length(vec3(q-vec2(100.,100.),p.z+290.))-306.", "tube")
    red, green, blue = (int(colour[at:at + 2], 16) for at in (1, 3, 5))
    deep = f"#{red // depth + 2:02x}{green // depth + 3:02x}{blue // depth + 3:02x}"
    return medal(name, light, ground="black", more=tube, printed=circle(0, 0, 101, fill=deep) + lines, glows=.55)


def age(angle):
    """How long ago the beam was here: 0 just now, 1 a whole turn."""
    return ((BEAM_AT - angle) % 360) / 360


def noise(colour, seed, amount, clutter=26):
    """Specks all over, denser near the middle, each as bright as the beam has left it."""
    chance, drawn = random.Random(seed), ""
    for _ in range(amount):
        near = chance.random() < .45
        r, angle = (abs(chance.gauss(0, clutter)) + 5 if near else 90 * math.sqrt(chance.random())), chance.uniform(0, 360)
        if r > 89: continue
        wide, bright = chance.uniform(1.2, 4.5) * 22 / max(r, 16), chance.uniform(.25, 1) ** 2
        drawn += path(arc_shape(r, angle - wide, angle + wide), fill="none", stroke=colour, stroke_width=chance.uniform(.7, 1.7), stroke_linecap="round", opacity=round(bright * (.16 + .84 * (1 - age(angle)) ** 2.6), 3))
    return drawn


def coast(colour, seed):
    """Land on both sides of a channel, ragged as a radar shows it."""
    chance, drawn = random.Random(seed), ""
    for side in (-1, 1):
        for step in range(330):
            y = chance.uniform(-88, 88)
            shore = 45 + 9 * math.sin(y * .055 + side) + 5 * math.sin(y * .17 + side * 2) - (12 if side > 0 and y > 10 else 0)
            x = side * (shore + abs(chance.gauss(0, 7)))
            r, angle = math.hypot(x, y), math.degrees(math.atan2(x, -y))
            if r > 89: continue
            wide = chance.uniform(1.5, 3.6) * 40 / r
            drawn += path(arc_shape(r, angle - wide, angle + wide), fill="none", stroke=colour, stroke_width=chance.uniform(1.2, 2.6), opacity=round((.12 + .62 * (1 - age(angle)) ** 2) * chance.uniform(.4, 1), 3))
    return drawn


def beam(colour, hot):
    """Drawn pointing up; the afterglow lies to its left, where the beam came from."""
    drawn, pieces, span = "", 90, 120
    for at in range(pieces):
        start = -span + at * span / pieces
        (a, b), (c, d) = point((0, 0), 90, start), point((0, 0), 90, start + span / pieces + .35)
        drawn += path(f"M0 0L{a:.2f} {b:.2f}A90 90 0 0 1 {c:.2f} {d:.2f}Z", fill=colour, opacity=round(.36 * ((at + 1) / pieces) ** 3, 4))
    return drawn + shining(path("M0 0V-90", stroke=hot, stroke_width=1.5))


def echo(colour, hot, step):
    """The car ahead: a short bow, bright in its middle. The further away, the wider."""
    r, drawn = 15 + (step - 1) * 11.6, ""
    wide = math.degrees(math.atan(10.5 / r))
    glow = lambda width, half, tone, seen: path(arc_shape(r, -half, half), fill="none", stroke=tone, stroke_width=width, stroke_linecap="round", opacity=seen)
    return glow(13, wide * .9, colour, .16) + glow(9, wide * .95, colour, .34) + shining(glow(6.6, wide, colour, .95)) + glow(3, wide * .6, hot, 1)


def own_ship(colour):
    return path("M0 -6.5L3.4 1V6H-3.4V1Z", fill=colour) + path("M0 -8V-90", stroke=colour, stroke_width=.8, stroke_dasharray="2.5 3.5", opacity=.55)
