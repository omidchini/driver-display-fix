"""Lines, letters and shapes for the drawn looks. Angles count from the top, clockwise."""
import random

from vintage_pictures import SYMBOLS, point

# Own letters: thin lines in a box 100 high, with the low waist of the 1930s.
LETTERS = {
 "A": (60, "M4 100L30 0L56 100M12 70H48"), "B": (46, "M5 0V100M5 0H18A20 29 0 0 1 18 58H5M18 58A22 21 0 0 1 18 100H5"),
 "C": (74, "M70 16A38 50 0 1 0 70 84"), "D": (62, "M5 0V100H14A44 50 0 0 0 14 0Z"), "E": (40, "M38 0H5V100H38M5 66H31"),
 "F": (40, "M38 0H5V100M5 66H31"), "G": (78, "M70 16A38 50 0 1 0 74 66H46"), "H": (58, "M5 0V100M53 0V100M5 66H53"), "I": (10, "M5 0V100"),
 "K": (52, "M5 0V100M47 0L5 62M20 42L50 100"), "L": (38, "M5 0V100H36"), "M": (74, "M5 100L15 0L37 80L59 0L69 100"),
 "N": (62, "M5 100V0L57 100V0"), "O": (84, "M42 0A38 50 0 1 1 41.9 0Z"), "P": (46, "M5 100V0H18A22 33 0 0 1 18 66H5"),
 "R": (50, "M5 100V0H18A22 33 0 0 1 18 66H5M22 66L47 100"), "S": (48, "M42 14C36 -6 7 -5 7 22C7 52 43 46 43 76C43 106 9 104 5 84"),
 "T": (52, "M2 0H50M26 0V100"), "U": (60, "M5 0V68A25 32 0 0 0 55 68V0"), "W": (88, "M3 0L23 100L44 14L65 100L85 0"),
 "X": (56, "M4 0L52 100M52 0L4 100"), "Y": (54, "M3 0L27 54L51 0M27 54V100"), "/": (36, "M32 -4L4 104"), " ": (26, ""),
 ".": (12, "M6 95V100"), "-": (34, "M4 58H30"), "+": (34, "M1 54H33M17 34V74"), ":": (12, "M6 32V38M6 78V84"), "\u00b0": (26, "M13 0A10 11 0 1 1 12.9 0Z"),
 "%": (72, "M16 2A11 17 0 1 1 15.9 2ZM56 64A11 17 0 1 1 55.9 64ZM58 0L14 100"),
 "0": (70, "M35 0A31 50 0 1 1 34.9 0Z"), "1": (30, "M4 16L20 0V100"), "2": (56, "M6 29A22 28 0 0 1 50 28C50 50 14 72 4 100H54"),
 "3": (54, "M6 0H46L23 41A27 30 0 1 1 4 82"), "4": (62, "M45 100V0L4 72H60"), "5": (56, "M48 0H14L9 45A26 29 0 1 1 4 84"),
 "6": (58, "M42 0L8 57M29 43A25 28.500 0 1 1 28.9 43Z"), "7": (52, "M3 0H49L16 100"),
 "8": (56, "M28 0A20 23 0 1 1 27.9 0ZM28 46A25 27 0 1 1 27.9 46Z"), "9": (58, "M16 100L50 43M29 57A25 28.500 0 1 1 29.1 57Z"),
}


def lines(text, at, height, colour, weight=8, turned=0, gap=14, narrow=1.0, anchor="middle", extra="", even=0):
    """Text from own letters, vertically centred on the point. `even` gives every sign the same room."""
    scale, room = height / 100, lambda s: even or LETTERS[s][0]
    total, left, out = sum(room(s) + gap for s in text) - gap, 0, ""
    for s in text:
        out += f'<path transform="translate({left + (room(s) - LETTERS[s][0]) / 2} 0)" d="{LETTERS[s][1]}"/>'
        left += room(s) + gap
    start = {"middle": -total / 2, "start": 0, "end": -total}[anchor]
    return (f'<g transform="translate({at[0]:.1f} {at[1]:.1f}) rotate({turned:.2f}) scale({scale * narrow:.4f} {scale:.4f}) translate({start} -50)" fill="none" '
            f'stroke="{colour}" stroke-width="{weight}" stroke-linejoin="round" stroke-linecap="round" {extra}>{out}</g>')


EVERYDAY_SPEED, MOST_SPEED, FINE, COARSE = 140, 240, 5, 10
FINE_COLUMNS = EVERYDAY_SPEED // FINE
SPEED_COLUMNS = FINE_COLUMNS + (MOST_SPEED - EVERYDAY_SPEED) // COARSE


def column_at(speed):
    """All columns of a long speed scale are equally wide. Above the speeds of every day each stands for twice as much, so that the scale is seldom empty."""
    return speed / FINE if speed <= EVERYDAY_SPEED else FINE_COLUMNS + (speed - EVERYDAY_SPEED) / COARSE


def share_at(speed):
    return column_at(speed) / SPEED_COLUMNS


def speed_columns(speed_bars):
    """The column of each of the helper's bars of 5 km/h. Of two that share one, only the second has it."""
    return [None if start >= EVERYDAY_SPEED and (start - EVERYDAY_SPEED) % COARSE == 0 else int(column_at(start)) for start in range(0, FINE * speed_bars, FINE)]


def speeds_written(step):
    return *range(0, EVERYDAY_SPEED + 1, step), 200, MOST_SPEED


def kilowatts_at(place):
    """Small powers get most of a scale. Its marks stand evenly at 20, 40, 60 and 80 on either side of 0, as on_power_scale in helper/extras.c has them."""
    return {0: 0, 20: 10, 40: 20, 60: 40, 80: 80}[abs(place)]


def type_(text, at, size, colour, weight=600, stretch=75, spacing=0, turned=0, anchor="middle", extra=""):
    x, y = at
    return (f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({turned:.1f} {x:.1f} {y:.1f})" font-family="Saira" font-size="{size}" font-weight="{weight}" '
            f'style="font-stretch:{stretch}%" letter-spacing="{spacing}" fill="{colour}" text-anchor="{anchor}" dominant-baseline="central" {extra}>{text}</text>')


def arc(c, r, a, b, width, colour, extra=""):
    (x, y), (u, v) = point(c, r, a), point(c, r, b)
    return f'<path d="M{x:.2f} {y:.2f}A{r} {r} 0 {int(abs(b-a)>180)} {int(b>a)} {u:.2f} {v:.2f}" fill="none" stroke="{colour}" stroke-width="{width}" {extra}/>'


def wedge(c, inner, outer, a, b, fill, extra=""):
    p, q, s, t = point(c, outer, a), point(c, outer, b), point(c, inner, b), point(c, inner, a)
    big = int(abs(b - a) > 180)
    return (f'<path d="M{p[0]:.2f} {p[1]:.2f}A{outer} {outer} 0 {big} 1 {q[0]:.2f} {q[1]:.2f}L{s[0]:.2f} {s[1]:.2f}'
            f'A{inner} {inner} 0 {big} 0 {t[0]:.2f} {t[1]:.2f}Z" fill="{fill}" {extra}/>')


def ticks(c, outer, inner, angles, width, colour, extra=""):
    d = "".join("M{:.2f} {:.2f}L{:.2f} {:.2f}".format(*point(c, outer, a), *point(c, inner, a)) for a in angles)
    return f'<path d="{d}" stroke="{colour}" stroke-width="{width}" {extra}/>'


def linear(name, *colours, to="x2='0' y2='1'"):
    n = len(colours) - 1
    return f"<linearGradient id='{name}' x1='0' y1='0' {to}>" + "".join(f"<stop offset='{i/n:.3f}' stop-color='{c}'/>" for i, c in enumerate(colours)) + "</linearGradient>"


def radial(name, *stops, at="cx='.5' cy='.5' r='.5'"):
    return f"<radialGradient id='{name}' {at}>" + "".join(f"<stop offset='{o}' stop-color='{c}' stop-opacity='{p}'/>" for o, c, p in stops) + "</radialGradient>"


def icon(name, at, size, colour, weight=3.2):
    return (f'<g transform="translate({at[0]-size/2:.1f} {at[1]-size/3:.1f}) scale({size/48:.3f})" fill="none" stroke="{colour}" color="{colour}" '
            f'stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round">{SYMBOLS[name][0]}</g>')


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


def light(name, size):
    """A glow around a shape, for shining(). It suits shapes, not single straight lines, because its room depends on their size."""
    return (f'<filter id="{name}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{size}" result="far"/><feGaussianBlur in="SourceGraphic" stdDeviation="{size * .3:.2f}" result="near"/>'
            '<feMerge><feMergeNode in="far"/><feMergeNode in="far"/><feMergeNode in="near"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


SHADOW = '<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000" flood-opacity=".6"/></filter>'


def written(text, at, size, colour, font, weight=600, spacing=0, turned=0, anchor="middle", extra=""):
    x, y = at
    return (f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({turned:.1f} {x:.1f} {y:.1f})" font-family="{font}" font-size="{size:.1f}" font-weight="{weight}" letter-spacing="{spacing:.1f}" fill="{colour}" '
            f'text-anchor="{anchor}" dominant-baseline="central" style="font-variant-numeric:lining-nums" {extra}>{text}</text>')


def placed(content, x, y, scale=1, turned=0, extra=""):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({turned:.2f}) scale({scale:.4f})" {extra}>{content}</g>'


def scattered(width, height, count, colour, seed, room=lambda x, y: True):
    """Little dots like stars, always the same ones."""
    chance, found = random.Random(seed), ""
    for _ in range(count):
        x, y, size, seen = chance.uniform(0, width), chance.uniform(0, height), chance.choice((.6, .7, .9, 1.2, 1.6)), chance.uniform(.25, .9)
        if room(x, y):
            found += circle(round(x, 1), round(y, 1), size, fill=colour, opacity=round(seen, 2))
    return found


# The sidebar's board begins a little right of its picture, so that its shadow has room, and ends beyond the screen.
SIDEBAR, SIDEBAR_CORNER = (5, 1, 230, 598), 24


def sidebar_shape(shrunk=0, **style):
    x, y, w, h = SIDEBAR
    return rect(x + shrunk, y + shrunk, w - 2 * shrunk, h - 2 * shrunk, rx=SIDEBAR_CORNER - shrunk, **style)


SIDEBAR_SHADOW = '<filter id="under_sidebar" x="-10%" y="-5%" width="120%" height="110%"><feGaussianBlur stdDeviation="2.6"/></filter>' + sidebar_shape(-1, fill="#000", opacity=.85, filter="url(#under_sidebar)")


def sidebar_board(content, *lines):
    """A drawn board with the sidebar's round edge. Each line around it is (how far inside, how wide, colour)."""
    return (f'{SIDEBAR_SHADOW}<clipPath id="sidebar_edge">{sidebar_shape()}</clipPath><g clip-path="url(#sidebar_edge)">{content}</g>'
            + "".join(sidebar_shape(inside, fill="none", stroke=colour, stroke_width=wide) for inside, wide, colour in lines))
