"""Builds the jukebox look, after jukeboxes of the 1950s with glowing tubes and bubbles, into build/jukebox/ui from the maker's own screens.

Usage: python designs/jukebox.py <the display's own ui folder> <Chrome program>
"""
import random
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, linear, path, point, radial, rect, shining, ticks, wedge, written
from drawn_look import Bars, Column, DrawnLook, Hand, Layout, doors, glass_lamp, stops, two_rows
from round_window import Number, Scene
from too_fast import cap
from vintage_pictures import RED

SLAB, GEOMETRIC = "Rokkitt", "Josefin"
THEMES = {
    "Day": dict(body=("#b3262b", "#7c1015", "#4d070b"), chrome=("#ffffff", "#8f969c", "#f4f6f7", "#565c62", "#dfe3e6"), dial=("#fff6dc", "#ffe2a6"), ink="#4a1410", card="#fff8e6", card_ink="#2a1a16", tenth="#c3141c",
                tube=("#ffd34d", "#ff8a2b", "#ff4a4a", "#e0379a"), grill="#3a0a0c", needle="#c3141c", using=("#ffd34d", "#ff7a2b"), charging=("#7dffd0", "#19b98f"), key=("#fffdf4", "#efe3c4", "#cdbb92"), key_ink="#4a1410",
                writing="#ffe9c9", off="#4a1216", mark="#a87e7e", rays=.28, slow="#1f9d7d", fast="#c3141c", cabin="#fff3d6", shines=False),
    "Night": dict(body=("#2c0709", "#1a0405", "#0b0102"), chrome=("#8c8a92", "#2b2a30", "#77757e", "#17161a", "#5a5862"), dial=("#e39a3c", "#8f3a14"), ink="#2a0603", card="#d99a52", card_ink="#1d0b05", tenth="#8d0f12",
                  tube=("#ffd34d", "#ff7a1b", "#ff2f5c", "#c72cff"), grill="#120203", needle="#fff2d0", using=("#ffd34d", "#ff5a1b"), charging=("#5dffc6", "#0f9d86"), key=("#b98a4e", "#7d5526", "#4f3212"), key_ink="#1d0a04",
                  writing="#ffb35c", off="#1d0608", mark="#6b4a4a", rays=.16, slow="#ffe07a", fast="#7a0610", cabin="#e08a3a", shines=True),
}
SPEED, MOST_SPEED = (-104, 208), 240
FULL_DIAL, PANEL_DIAL = ((800, 332), 254), ((288, 222), 166)
# Each arch is its middle, the radius of its two tubes, how wide they are, and the radius of the cloth inside.
FULL_ARCH, PANEL_ARCH = ((800, 350), ((334, 24), (296, 18)), 276), ((288, 236), ((218, 18), (190, 12)), 176)
# The left edge, the middle, and half the length of a column of bubbles, and its width.
FULL_COLUMNS, PANEL_COLUMNS = {"power": (376, 282, 186, 40), "battery": (1184, 282, 186, 40)}, {"power": (20, 262, 118, 22), "battery": (534, 262, 118, 22)}
FULL_CARDS = {"TOTAL KM": (50, 46, 248, 96), "TRIP KM": (50, 170, 248, 96), "CLOCK": (1302, 46, 248, 96), "OUTSIDE \u00b0C": (1302, 170, 118, 96), "RANGE KM": (1432, 170, 118, 96)}
PANEL_CARDS = {"TRIP KM": (202, 446, 172, 48), "OUTSIDE \u00b0C": (134, 326, 92, 54), "RANGE KM": (350, 326, 92, 54)}
FULL_NEON, PANEL_NEON = (424, 0, 752, 600), (56, 0, 464, 600)
# The tubes begin in the colours of the theme and go on to these.
MORE_COLOURS = {"neon1": ("#ff6fd0", "#c04dff", "#5a6bff", "#22c9ee"), "neon2": ("#d9ff5a", "#4fe07a", "#1fc9b4", "#2f8bff")}
GROOVES = range(7)
WHEELS = Wheels("jukebox", {"speed": (50, 66), "panel_speed": (36, 48), "card": (23, 44), "clock": (28, 50), "limit": (21, 34), "small": (17, 32), "tiny": (13, 24), "panel": (14, 28), "panel_limit": (15, 25)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "Battery": dict.fromkeys(range(3), "lit"), "PowerCounter": dict.fromkeys(range(3), "lit"), "Speed": dict.fromkeys(range(3), "flap")},
                {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})


def slab(text, at, size, colour, spacing=0, extra=""):
    return written(text, at, size, colour, SLAB, 700, spacing, extra=extra)


def geometric(text, at, size, colour, spacing=0):
    """The capitals of this font stand high in their line."""
    return written(text, (at[0], at[1] + size * .09), size, colour, GEOMETRIC, 700, spacing)


def on_speed(value):
    return SPEED[0] + value * SPEED[1] / MOST_SPEED


def arch(middle, radius, low=620):
    (x, y) = middle
    return f"M{x - radius} {low}V{y}A{radius} {radius} 0 0 1 {x + radius} {y}V{low}"


def neon(line, wide, theme, colours="tube"):
    lit = path(line, fill="none", stroke=f"url(#{colours})", stroke_width=wide)
    return ((shining(lit, "strong") if theme["shines"] else lit)
            + path(line, fill="none", stroke="#fff", stroke_width=wide * .22, opacity=.7 if theme["shines"] else .55, stroke_linecap="round"))


def tube(line, wide, theme):
    return path(line, fill="none", stroke="url(#chrome)", stroke_width=wide + 14) + path(line, fill="none", stroke="#1a0506", stroke_width=wide + 3) + neon(line, wide, theme)


def front(place, theme):
    middle, tubes, inside = place
    cloth = '<pattern id="cloth" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 10L10 0M0 0L10 10" stroke="#e8b45a" stroke-width="1" opacity=".22"/></pattern>'
    return (path(arch(middle, tubes[0][0] + 16) + "Z", fill=theme["grill"], filter="url(#shadow)") + "".join(tube(arch(middle, radius), wide, theme) for radius, wide in tubes)
            + path(arch(middle, inside) + "Z", fill=theme["grill"]) + cloth + path(arch(middle, inside - 2) + "Z", fill="url(#cloth)"))


def speed_dial(dial, theme):
    middle, radius = dial
    start, end = point(middle, radius, -112), point(middle, radius, 112)
    drawn = path(f"M{start[0]:.1f} {start[1]:.1f}A{radius} {radius} 0 1 1 {end[0]:.1f} {end[1]:.1f}Z", fill="url(#dial)", stroke="url(#chrome)", stroke_width=7, filter="url(#shadow)")
    drawn += "".join(wedge(middle, radius * .30, radius * .60, angle, angle + 6.5, "#fff", f'opacity="{theme["rays"]}"') for angle in range(-104, 104, 13))
    drawn += arc(middle, radius * .955, on_speed(0), on_speed(130), radius * .03, theme["slow"]) + arc(middle, radius * .955, on_speed(130), on_speed(240), radius * .03, theme["fast"])
    drawn += ticks(middle, radius * .93, radius * .88, [on_speed(value) for value in range(0, 241, 5)], max(1.2, radius / 170), theme["ink"])
    drawn += ticks(middle, radius * .93, radius * .84, [on_speed(value) for value in range(0, 241, 20)], radius / 62, theme["ink"])
    return drawn + "".join(slab(value, point(middle, radius * .725, on_speed(value)), radius * .108, theme["ink"]) for value in range(0, 241, 20)) + geometric("KM/H", (middle[0], middle[1] - radius * .43), radius * .068, theme["ink"], 2.5)


def frame(box, pad=7):
    left, top, width, height = box
    return rect(left - pad, top - pad, width + 2 * pad, height + 2 * pad, fill="url(#chrome)", rx=8, filter="url(#shadow)") + rect(left - 1, top - 1, width + 2, height + 2, fill="#120305", rx=4)


def card(name, box, theme):
    """A strip with a title, as it lies behind the glass for every record."""
    left, top, width, height = box
    band = max(3, height * .05)
    return (frame(box, 6 if height > 60 else 4) + rect(left, top, width, height, fill=theme["card"], rx=2) + "".join(rect(left, y, width, band, fill=theme["tenth"], rx=2) for y in (top, top + height - band))
            + geometric(name, (left + width / 2, top + height * .23), max(9, height * .15), theme["tenth"], 1.5))


def empty_column(place, theme):
    left, middle, half, width = place
    top, height, round_end = middle - half, 2 * half, width * .4
    drawn = rect(left - 7, top - 20, width + 14, height + 40, fill="#000", opacity=.5, rx=width / 2) + rect(left, top - round_end, width, height + 2 * round_end, fill="#1a0708", rx=width / 2, stroke="#fff", stroke_opacity=.3)
    return drawn + "".join(rect(left - 9, y, width + 18, 20, fill="url(#across)", rx=5, filter="url(#shadow)") + rect(left - 9, y + 8, width + 18, 2, fill="#000", opacity=.4) for y in (top - round_end - 12, top + height + round_end - 8))


def marks(place, names, side, theme):
    left, middle, half, width = place
    x, found = left - 12 if side < 0 else left + width + 12, ""
    for number in range(9):
        y, name = middle + half * (1 - number / 4), names.get(number, "")
        found += path(f"M{x} {y:.1f}h{side * (12 if name else 7)}", stroke=theme["writing"], stroke_width=2.6 if name else 1.4) + (geometric(name, (x + side * 30, y), 17, theme["writing"]) if name else "")
    return found


def liquid(width, length, fill, lit_from, lit_to, seed):
    """The lit half of a strip, full of bubbles. The other half stays clear."""
    chance = random.Random(seed)
    top, bottom = max(0, lit_from), min(length, lit_to)
    drawn = rect(0, top, width, bottom - top, fill=f"url(#{fill})", rx=0)
    for _ in range(round((bottom - top) * width / 560)):
        size = chance.uniform(1.6, width * .13)
        drawn += circle(round(chance.uniform(width * .22, width * .78), 1), round(chance.uniform(top + 8, bottom - 6), 1), round(size, 1), fill="#fff", opacity=round(chance.uniform(.3, .8), 2))
    edge = top if lit_from > 0 else bottom
    return drawn + rect(0, edge - 1.5, width, 3, fill="#fff", opacity=.75)


def record(theme):
    """One groove more shines for every step of the distance, from the label out."""
    behind = circle(0, 0, 100, fill="#0b0a0b") + "".join(circle(0, 0, radius, fill="none", stroke="#3a3638", stroke_width=.7) for radius in range(34, 99, 3))
    behind += "".join(wedge((0, 0), 30, 98, angle, angle + wide, "#fff", 'opacity=".09"') for angle, wide in ((28, 26), (208, 26), (35, 12), (215, 12)))
    behind += "".join(circle(0, 0, 39 + groove * 9, fill="none", stroke="#5b4a44", stroke_width=1.4) for groove in GROOVES)
    return behind + circle(0, 0, 29, fill="#d3222a") + circle(0, 0, 29, fill="none", stroke="#ffe2a6", stroke_width=1.5), [shining(circle(0, 0, 39 + groove * 9, fill="none", stroke="#ffb02e", stroke_width=4.6)) for groove in GROOVES]


def cabriolet(theme):
    red = dict(fill="#d3222a", rx=5)
    drawn = circle(0, 0, 100, fill=theme["cabin"]) + "".join(wedge((0, 0), 1, 100, angle, angle + 15, "#ff7d6a" if not theme["shines"] else "#b0481a", 'opacity=".35"') for angle in range(0, 360, 30))
    drawn += path("M-22 -88Q0 -94 22 -88Q31 -84 32 -66L34 -10L35 40L33 78Q36 92 26 94L18 86H-18L-26 94Q-36 92 -33 78L-35 40L-34 -10L-32 -66Q-31 -84 -22 -88Z", fill="#2fb3a4", stroke="#124b45", stroke_width=2.4)
    drawn += path("M-24 -26Q0 -38 24 -26L20 -14Q0 -22 -20 -14Z", fill="#dff6ff", stroke="#124b45", stroke_width=1.6) + rect(-24, -12, 48, 60, fill="#fff3d6", rx=8, stroke="#124b45", stroke_width=1.6)
    drawn += rect(-20, -6, 17, 20, **red) + rect(3, -6, 17, 20, **red) + rect(-20, 22, 40, 20, **red)
    return drawn + path("M-8 -84L-6 -38M8 -84L6 -38M-30 60L-26 88M30 60L26 88", fill="none", stroke="#eafffb", stroke_width=2)


def open_doors():
    red = lambda line: shining(path(line, fill="#ff3b2f", stroke="#7c0a0a", stroke_width=2))
    return doors(red("M-34 -14L-76 8L-72 15L-35 15Z"), red("M-26 -88Q0 -95 26 -88L30 -40Q0 -50 -30 -40Z"), red("M-30 52H30L26 90H-26Z"), 32)


class Jukebox(DrawnLook):
    name, title, fonts, themes, wheels = "jukebox", "JUKEBOX", {SLAB: "rokkitt.ttf", GEOMETRIC: "josefin.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {SPEED[1]}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 441), "speed"), PowerCounter=((396, 556), "small"), Battery=((1198, 556), "small"), Odometer=((174, 104), "card"), TripCounter=((174, 228), "card"),
                                              Clock=((1426, 104), "clock"), Outside=((1361, 228), "card"), RangeCounter=((1491, 228), "card"), SpeedLimit=((960, 477), "limit")),
                  {"low": (75, 552), "side": (141, 552), "high": (207, 552), "fog": (273, 552), "hold": (1360, 552), "wheel": (1426, 552), "belt": (1492, 552)}, 21,
                  {"left": (590, 548), "right": (1010, 548)}, 24, (912, 444, 96, 64), (676, 524, 62, 52), ((1426, 396), 104), (174, 396), dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (FULL_DIAL[0], SPEED[0])), (596, 458, 88, 36))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 290), "panel_speed"), PowerCounter=((30, 440), "tiny"), Battery=((546, 440), "tiny"), TripCounter=((288, 475), "panel"), Outside=((180, 359), "panel"),
                                                 RangeCounter=((396, 359), "panel"), SpeedLimit=((288, 354), "panel_limit")),
                   two_rows(288, 522, 50, 44), 15,
                   {"left": (150, 412), "right": (426, 412)}, 16, (253, 329, 70, 48), (200, 393, 44, 34), ((524, 52), 44), (52, 52), dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_DIAL[0], SPEED[0])))
    instruments = {"full": (FULL_DIAL, FULL_ARCH, FULL_COLUMNS, FULL_CARDS), "panel": (PANEL_DIAL, PANEL_ARCH, PANEL_COLUMNS, PANEL_CARDS)}

    def shapes(self, theme):
        glass = "".join(f'<stop offset="{at}" stop-color="{colour}" stop-opacity="{seen}"/>' for at, colour, seen in ((0, "#fff", .55), (.25, "#fff", .12), (.7, "#000", .05), (1, "#000", .4)))
        stops_of = lambda colours: "".join(f'<stop offset="{at / 3:.2f}" stop-color="{colour}"/>' for at, colour in enumerate(colours))
        glowing = "".join(f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="600">{stops_of(colours)}</linearGradient>' for name, colours in {"tube": theme["tube"], **MORE_COLOURS}.items())
        return ("<defs>" + linear("body", *theme["body"]) + linear("chrome", *theme["chrome"]) + linear("across", *theme["chrome"], to="x2='1' y2='0'") + radial("dial", (0, theme["dial"][0], 1), (1, theme["dial"][1], 1), at="cx='.5' cy='.75' r='.8'")
                + f'{glowing}<linearGradient id="glass" x1="0" y1="0" x2="1" y2="0">{glass}</linearGradient>'
                + linear("using", *theme["using"]) + linear("charging", *theme["charging"]) + linear("key", *theme["key"]) + light("weak", 3) + light("strong", 12) + SHADOW + "</defs>")

    def background(self, theme, layout):
        dial, arches, columns, cards = self.instruments[layout.name]
        width, height = layout.size
        full = layout.name == "full"
        drawn = rect(0, 0, width, height, fill="url(#body)")
        if full:
            drawn += "".join(wedge((800, 330), 350, 1000, angle, angle + 6, "#fff", f'opacity="{.02 if theme["shines"] else .05}"') for angle in range(-92, 92, 12))
        drawn += front(arches, theme) + speed_dial(dial, theme) + "".join(empty_column(place, theme) for place in columns.values()) + "".join(card(name, box, theme) for name, box in cards.items())
        if full:
            drawn += marks(columns["power"], {0: "80", 2: "40", 4: "0", 6: "40", 8: "80"}, -1, theme) + marks(columns["battery"], {0: "0", 2: "25", 4: "50", 6: "75", 8: "100"}, 1, theme)
            drawn += geometric("%", (1240, 557), 22, theme["writing"])
        for name in ("power", "battery"):
            left, middle, half, wide = columns[name]
            size = 16 if full else 9
            across = left + wide / 2
            drawn += geometric(name.upper(), (across, 526 if full else 419), size, theme["writing"], 1.5 if full else .5)
        left, top, width, height = layout.limit
        drawn += frame((left + 1, top + 1, width - 2, height - 2), 5)
        radius = layout.window[1]
        drawn += "".join(circle(x, y, radius + 7, fill="url(#chrome)", filter="url(#shadow)") + circle(x, y, radius, fill="#0b0a0b") for x, y in (layout.window[0], layout.doors))
        left, top, step, high = layout.gears
        return drawn + frame(layout.counters["Speed"][1]) + frame((left, top, 4 * step, high))

    def lamp(self, name, radius, theme, on):
        return glass_lamp(name, radius, on, "url(#chrome)", theme["shines"], theme["off"], theme["mark"])

    def brake(self, width, height, theme, on):
        return (rect(-width / 2, -height / 2, width, height, fill="url(#chrome)", rx=7) + rect(4 - width / 2, 4 - height / 2, width - 8, height - 8, fill=RED if on else theme["off"], rx=4)
                + geometric("BRAKE", (0, 0), height * .44, "#fff" if on else theme["mark"], 1))

    def gear(self, letter, width, height, theme, chosen):
        key = rect(3 - width / 2, 1 - height / 2, width - 6, height - 2, fill="#ff5a26" if chosen else "url(#key)", rx=5)
        return ((shining(key) if chosen else key) + rect(6 - width / 2, 4 - height / 2, width - 12, height * .22, fill="#fff", rx=3, opacity=.45 if chosen or not theme["shines"] else .2)
                + slab(letter, (0, height * .06), height * .62, "#fff" if chosen else theme["key_ink"]))

    def limit(self, width, height, theme, known):
        """A title strip as in the front of a jukebox."""
        band = height * .23
        drawn = rect(-width / 2, -height / 2, width, height, fill=theme["tenth"] if known else theme["off"], rx=3) + rect(-width / 2, band - height / 2, width, height - 2 * band, fill=theme["card"])
        return drawn + "".join(geometric(text, (0, side * (height - band) / 2), band * .78, "#fff3d6" if known else theme["mark"], 1.5) for text, side in (("MAX", -1), ("KM/H", 1))[:2 if width > 90 else 1])

    def wheel(self, width, height, theme, face):
        return "" if face == "lit" else rect(0, 0, width, height, fill=theme["card"])

    def number(self, sign, width, height, theme, face):
        flap = path(f"M{-width / 2} 0H{width / 2}", stroke="#000", stroke_width=1.6, opacity=.35) + path(f"M{.8 - width / 2} {-height / 2}V{height / 2}M{width / 2 - .8} {-height / 2}V{height / 2}", stroke="#120305", stroke_width=2) if face == "flap" else ""
        colour = {"tenth": theme["tenth"], "lit": "#fff3d6"}.get(face, theme["card_ink"])
        return slab("\u2212" if sign == "-" else sign, (0, height * .05), width * (1.55 if face == "flap" else 1.85), colour) + flap

    def roundness(self, width, height):
        return rect(0, 0, width, height * .10, fill="#000", opacity=.10) + rect(0, height * .90, width, height * .10, fill="#000", opacity=.10)

    def hands(self, layout, theme):
        radius = self.instruments[layout.name][0][1]
        hand = path(f"M-{radius * .022} {radius * .16}L-{radius * .012} -{radius * .80}L0 -{radius * .90}L{radius * .012} -{radius * .80}L{radius * .022} {radius * .16}Z", fill=theme["needle"], stroke="#000", stroke_opacity=.35)
        hand += circle(0, -radius * .62, radius * .035, fill="none", stroke=theme["needle"], stroke_width=radius * .018) + circle(0, 0, radius * .085, fill="url(#chrome)") + circle(0, 0, radius * .045, fill="#a3141a")
        clamp = rect(-10, -204, 26, 24, fill="url(#chrome)", rx=8, stroke="#0009") + cap("#d3141c", "#ff9a86")
        return {"SpeedNeedle": Hand(hand, round(radius * .09) + 2, round(radius * .91), round(radius * .17))} | stops(radius, clamp, theme["needle"])

    def columns(self, layout, theme):
        found, places = {}, self.instruments[layout.name][2]
        shine = lambda width, height: rect(0, 0, width, height, fill="url(#glass)")
        left, middle, half, width = places["power"]
        found["UsingColumn"] = Column((left, middle - half, width, half), 2 * half, liquid(width, 2 * half, "using", half, 2 * half, 1), shine(width, half))
        found["ChargingColumn"] = Column((left, middle, width, half), 2 * half, liquid(width, 2 * half, "charging", -1, half, 2), shine(width, half))
        left, middle, half, width = places["battery"]
        found["BatteryColumn"] = Column((left, middle - half, width, 2 * half), 4 * half, liquid(width, 4 * half, "charging", 2 * half, 4 * half, 3), shine(width, 2 * half))
        return found

    def bars(self, layout, theme):
        box = FULL_NEON if layout.name == "full" else PANEL_NEON
        middle, tubes, _ = self.instruments[layout.name][1]
        glowing = lambda colours: "".join(neon(arch((middle[0] - box[0], middle[1]), radius), wide, theme, colours) for radius, wide in tubes)
        fading_out = linear("sides", "#000", *["#fff"] * 24, "#000", to="x2='1' y2='0'") + f'<mask id="inside">{rect(0, 0, *box[2:], fill="url(#sides)")}</mask>'
        return {"Neon": Bars([(box, colours) for colours in MORE_COLOURS], {colours: f'{fading_out}<g mask="url(#inside)">{glowing(colours)}</g>' for colours in MORE_COLOURS})}

    def scene(self, theme):
        behind, grooves = record(theme)
        return Scene(self.shapes(theme), behind, cabriolet(theme), open_doors(), grooves, number=Number((0, 1), (30, 34), lambda sign: slab(sign, (0, 2), 34, "#fff3d6"), False))

    def tile(self, theme):
        lit = "".join(path(arch((53, 40), radius, 70), fill="none", stroke=colour, stroke_width=5) for radius, colour in ((35, "#ffd34d"), (28, "#ff4a4a")))
        return rect(0, 0, 106, 60, fill="url(#body)") + lit + path(arch((53, 40), 23, 70) + "Z", fill="url(#dial)") + path("M53 46L64 26", stroke=theme["needle"], stroke_width=2.5)

    def sidebar(self, theme):
        return {"back": rect(0, 0, 178, 600, fill="url(#body)") + path("M4 0V600", stroke="url(#chrome)", stroke_width=6), "front": theme["writing"], "quiet": theme["writing"], "tile": "#0000004d", "mark": "#ffd34d"}


if __name__ == "__main__":
    Jukebox().main(*sys.argv[1:])
