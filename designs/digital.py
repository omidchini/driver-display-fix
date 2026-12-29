"""Builds the digital look, after the first cars with glowing segments instead of needles in the 1980s, into build/digital/ui from the maker's own screens.

Usage: python designs/digital.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, icon, light, linear, path, rect, shining, type_
from drawn_look import Bars, Column, DrawnLook, Layout, doors, moved, two_rows
from round_window import Scene

THEMES = {
    "Day": dict(main="#45ffd2", bright="#b8fff0", ghost=.10, amber="#ffb02e", red="#ff4b3a", green="#7dff5a", blue="#5aa2ff", glass=("#0b1416", "#04090a"), frame=("#5a5f63", "#2c3033", "#16181a"), edge="#8d9499", writing="#9fb4b2", floor=.17),
    "Night": dict(main="#1fc9b0", bright="#7fe6d6", ghost=.055, amber="#d98a1c", red="#e0382a", green="#4fbf3c", blue="#3f78cf", glass=("#040809", "#010202"), frame=("#1d2022", "#0f1112", "#070808"), edge="#34393c", writing="#4f6a68", floor=.10),
}
LAMPS = {"low": "green", "side": "green", "hold": "green", "left": "green", "right": "green", "high": "blue", "wheel": "blue", "fog": "amber", "belt": "red", "brake": "red"}
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", "+": "gv"}
DIGIT = .845  # Of the height of its place, so that its light has room.
SLANT = -7
MOST_SPEED, SPEED_BARS, FAST = 240, 48, 130
ROOM = 6  # Around a bar, for its light.
# Left, right, foot, height of the first and the last bar.
FULL_CURVE, PANEL_CURVE = (330, 1270, 216, 28, 178), (60, 516, 176, 14, 78)
# Left, top, width, height of one block, and how many.
FULL_BLOCKS = {"BatteryBar": (62, 86, 52, 20, 15), "PowerBar": (1486, 84, 52, 19, 16)}
PANEL_BLOCKS = {"BatteryBar": (24, 232, 30, 16, 15), "PowerBar": (522, 232, 30, 15, 16)}
GLASS = {"full": "M18 40L48 14H1552L1582 40V560L1552 586H48L18 560Z", "panel": "M8 24L24 8H552L568 24V576L552 592H24L8 576Z"}
HORIZON = {"full": 430, "panel": 488}
AMBER_COUNTERS = {"TripCounter": range(5), "PowerCounter": range(3)}
WHEELS = Wheels("digital", {"speed": (131, 216), "panel_speed": (81, 132), "large": (42, 68), "middle": (29, 48), "small": (23, 38), "trip": (23, 38), "clock": (33, 54), "limit": (28, 46), "panel": (23, 38), "range": (26, 43), "panel_limit": (18, 30)},
                {name: dict.fromkeys(at, "amber") for name, at in AMBER_COUNTERS.items()} | {"SpeedLimit": dict.fromkeys(range(3), "sign")},
                {"Clock": (2, "colon", .36), "Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36)}, fades=True)


def label(text, at, size, colour, anchor="middle"):
    return type_(text, at, size, colour, 600, 115, round(size * .14, 1), anchor=anchor)


def segment(name, width, height, thick):
    """One of the seven bars of a sign. Its upper left corner is (0, 0)."""
    gap, half, middle, end = height * .022, thick / 2, height / 2, thick * .5
    across = lambda y: f"M{thick * .6 + gap:.2f} {y:.2f}L{thick * 1.1 + gap:.2f} {y - half:.2f}H{width - thick * 1.1 - gap:.2f}L{width - thick * .6 - gap:.2f} {y:.2f}L{width - thick * 1.1 - gap:.2f} {y + half:.2f}H{thick * 1.1 + gap:.2f}Z"
    down = lambda x, top, low: f"M{x:.2f} {top + gap:.2f}L{x + half:.2f} {top + end + gap:.2f}V{low - end - gap:.2f}L{x:.2f} {low - gap:.2f}L{x - half:.2f} {low - end - gap:.2f}V{top + end + gap:.2f}Z"
    return {"a": lambda: across(half), "g": lambda: across(middle), "d": lambda: across(height - half), "f": lambda: down(half, half, middle), "b": lambda: down(width - half, half, middle),
            "e": lambda: down(half, middle, height - half), "c": lambda: down(width - half, middle, height - half), "v": lambda: f"M{width / 2 - thick * .36:.2f} {height * .27:.2f}h{thick * .72:.2f}V{height * .73:.2f}h{-thick * .72:.2f}Z"}[name]()


def slanted(content, width, height):
    return f'<g transform="skewX({SLANT}) translate({-width / 2:.2f} {-height / 2:.2f})">{content}</g>'


def digit(sign, height, colour, ghost):
    """The dark bars stay faintly visible, as on the real glass."""
    width, thick = height * .52, height * .125
    drawn = lambda names, **look: slanted(path("".join(segment(name, width, height, thick) for name in names), fill=colour, **look), width, height)
    return (drawn([name for name in "abcdefg" if name not in SEGMENTS[sign]], opacity=ghost) if ghost else "") + shining(drawn(SEGMENTS[sign]))


def speed_bar(curve, number):
    """The four corners of a bar. They grow taller to the right."""
    left, right, foot, first, last = curve
    start, end = number / SPEED_BARS, (number + .72) / SPEED_BARS
    height = lambda share: first + (last - first) * share ** 1.7
    return (left + (right - left) * start, foot - height(start)), (left + (right - left) * end, foot - height(end)), foot


def bar_shape(bar, left=0, top=0):
    (start, high), (end, higher), foot = bar
    return f"M{start - left:.2f} {foot - top:.2f}V{high - top:.2f}L{end - left:.2f} {higher - top:.2f}V{foot - top:.2f}Z"


def block_colour(name, number):
    if name == "PowerBar":
        return "green" if number < 8 else "amber"
    return "red" if number < 2 else "amber" if number < 4 else "main"


def block_box(place, number):
    left, top, width, height, count = place
    return left - ROOM, top + (count - 1 - number) * height - ROOM, width + 2 * ROOM, height + 2 * ROOM


def block(place, colour):
    _, _, width, height, _ = place
    return rect(ROOM, ROOM + height * .14, width, height * .72, fill=colour, rx=1.5)


def horizon(size, start, theme):
    """The floor that runs to the horizon."""
    width, height = size
    middle, y, step = width / 2, start, 5
    drawn = "".join(f"M{middle + line * 26} {start}L{middle + line * 190} {height}" for line in range(-24, 25))
    while y < height:
        drawn += f"M0 {y:.1f}H{width}"
        y, step = y + step, step * 1.33
    return path(drawn, stroke=theme["main"], opacity=theme["floor"])


def road(theme):
    """Bars across a road that light up from the car ahead towards the driver."""
    edge = lambda y: 3 + (y + 58) * .52
    rows, stripes = [-46 + 108 * (step / 7) ** 1.35 for step in range(8)], []
    for top, below in zip(rows, rows[1:]):
        low = below - 4
        stripes.append(path(f"M{-edge(top):.1f} {top:.1f}H{edge(top):.1f}L{edge(low):.1f} {low:.1f}H{-edge(low):.1f}Z", fill=theme["amber"]))
    behind = path("M-10 -58L-72 62M10 -58L72 62", fill="none", stroke=theme["main"], stroke_width=2.4, opacity=.75) + f'<g opacity="{theme["ghost"] * 1.4}">{"".join(stripes)}</g>'
    return behind + shining(path("M-15 -64H15V-73L10 -84H-10L-15 -73ZM-13 -64V-59H-8V-64M8 -64V-59H13V-64", fill="none", stroke=theme["bright"], stroke_width=3)), [shining(stripe) for stripe in stripes]


def car(theme):
    line = dict(fill="none", stroke=theme["main"])
    windows = "M-22 -34L-16 -44H16L22 -34L18 -16H-18ZM-18 28H18L22 48L16 54H-16L-22 48ZM-18 -16V28M18 -16V28M-14 -84L-12 -48M14 -84L12 -48M-32 -30H-24M32 -30H24M-32 6H-20M32 6H20"
    return shining(path("M-24 -82L-14 -90H14L24 -82L32 -60V60L26 82L14 88H-14L-26 82L-32 60V-60Z", stroke_width=2.6, **line) + path(windows, stroke_width=1.7, opacity=.8, **line))


def open_doors(theme):
    red = lambda line: shining(path(line, fill=theme["red"], stroke=theme["red"], stroke_width=2, fill_opacity=.45))
    return doors(red("M-32 -30L-72 -4L-68 6L-32 6Z"), red("M-24 -82L-14 -90H14L24 -82L31 -62L20 -48H-20L-31 -62Z"), red("M-20 58H20L32 60L26 82L14 88H-14L-26 82L-32 60Z"), 38)


class Digital(DrawnLook):
    name, title, fonts, themes, wheels = "digital", "1980s DIGITAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    full = Layout("full", FULL, WHEELS.places(Speed=((730, 350), "speed"), Battery=((234, 122), "large"), PowerCounter=((1370, 122), "large"), RangeCounter=((232, 226), "middle"), Outside=((1366, 226), "middle"),
                                              Clock=((1348, 334), "clock"), Odometer=((254, 334), "small"), TripCounter=((300, 522), "trip"), SpeedLimit=((1004, 327), "limit")),
                  {**{name: (420 + 62 * at, 490) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (994 + 62 * at, 490) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 24, {"left": (464, 350), "right": (1136, 350)}, 38, (944, 276, 120, 100), (664, 460, 68, 60), ((1470, 506), 80), (130, 506))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((284, 274), "panel_speed"), Battery=((102, 252), "panel"), PowerCounter=((470, 252), "panel"), TripCounter=((288, 456), "trip"), RangeCounter=((74, 546), "range"),
                                                 Outside=((500, 546), "range"), SpeedLimit=((462, 319), "panel_limit")),
                   two_rows(288, 510, 58, 48), 20, {"left": (134, 50), "right": (442, 50)}, 22, (424, 284, 76, 68), (180, 358, 54, 48), ((516, 62), 48), (60, 62))
    instruments = {"full": (FULL_CURVE, FULL_BLOCKS), "panel": (PANEL_CURVE, PANEL_BLOCKS)}

    def shapes(self, theme):
        sheen = "<linearGradient id='sheen' x1='0' y1='0' x2='1' y2='.5'>" + "".join(f"<stop offset='{at}' stop-color='#fff' stop-opacity='{seen}'/>" for at, seen in ((.18, 0), (.30, .055), (.36, .02), (.5, 0))) + "</linearGradient>"
        mesh = '<pattern id="mesh" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0H4M0 0V4" stroke="#000" stroke-width="1" opacity=".30"/></pattern>'
        return "<defs>" + linear("glass", *theme["glass"]) + linear("frame", *theme["frame"]) + light("weak", 2.4) + SHADOW + mesh + sheen + "</defs>"

    def background(self, theme, layout):
        size, main, ghost = layout.size, theme["main"], theme["ghost"]
        width, height = size
        curve, blocks = self.instruments[layout.name]
        full = layout.name == "full"
        glass = GLASS[layout.name]
        drawn = rect(0, 0, width, height, fill="url(#frame)") + "".join(path(f"M0 {y}H{width}", stroke=theme["edge"], opacity=.10) for y in range(3, height, 6)) + path(glass, fill="url(#glass)", stroke="#000", stroke_width=6) + path(glass, fill="none", stroke=theme["edge"], stroke_width=1.2, opacity=.5)
        drawn += f'<clipPath id="inside"><path d="{glass}"/></clipPath><g clip-path="url(#inside)">' + horizon(size, HORIZON[layout.name], theme)
        for colour, bars in (("main", range(FAST // 5)), ("red", range(FAST // 5, SPEED_BARS))):
            drawn += path("".join(bar_shape(speed_bar(curve, number)) for number in bars), fill=theme[colour], opacity=ghost * 1.3)
        left, right, foot = curve[:3]
        drawn += path(f"M{left} {foot + 5}H{right}", stroke=main, stroke_width=2, opacity=.6)
        drawn += "".join(label(value, (left + (right - left) * value / MOST_SPEED, foot + (22 if full else 18)), 17 if full else 14, theme["red"] if value > FAST else main) for value in range(0, 241, 20 if full else 40))
        for name, place in blocks.items():
            drawn += "".join(f'<g opacity="{ghost * 1.5}">{moved(block(place, theme[block_colour(name, number)]), block_box(place, number)[:2])}</g>' for number in range(place[4]))
        return drawn + self.labels(layout, blocks, theme) + rect(0, 0, width, height, fill="url(#mesh)") + rect(0, 0, width, height, fill="url(#sheen)") + "</g>"

    def labels(self, layout, blocks, theme):
        main, writing = theme["main"], theme["writing"]
        if layout.name == "panel":
            return "".join(label(name, at, 11 if len(name) > 7 else 10, writing) for name, at in (("BATTERY", (44, 219)), ("POWER", (537, 219)), ("TRIP KM", (288, 430)), ("RANGE KM", (74, 514)), ("OUTSIDE \u00b0C", (500, 514)))) + label("KM/H", (112, 319), 16, theme["bright"])
        drawn = "".join(label(name, at, size, writing) for name, at, size in (("BATTERY", (234, 62), 15), ("RANGE KM", (232, 190), 13), ("TOTAL KM", (254, 292), 14), ("TRIP KM", (300, 480), 14), ("POWER", (1370, 62), 15),
                                                                             ("OUTSIDE \u00b0C", (1366, 190), 13), ("CLOCK", (1348, 292), 14)))
        for name, side, numbers in (("BatteryBar", 1, ("0", "25", "50", "75", "100")), ("PowerBar", -1, ("80", "40", "0", "40", "80"))):
            left, top, width, height, count = blocks[name]
            x = left + width + 6 if side > 0 else left - 6
            for step, number in enumerate(numbers):
                y = top + count * height * (1 - step / 4)
                drawn += path(f"M{x} {y}h{side * 10}", stroke=main, stroke_width=2) + label(number, (x + side * 16, y + 1), 15, main, "start" if side > 0 else "end")
        return drawn + label("%", (306, 143), 20, theme["bright"], "start") + label("KM/H", (1004, 418), 24, theme["bright"]) + label("USE", (1512, 66), 13, theme["amber"]) + label("CHARGE", (1512, 404), 13, theme["green"])

    def lamp(self, name, radius, theme, on):
        drawn = icon(name, (0, 0), 2 * radius, theme[LAMPS[name]])
        return shining(drawn) if on else f'<g opacity="{theme["ghost"] * 1.7}">{drawn}</g>'

    def gear(self, letter, width, height, theme, chosen):
        half, size = height * .40, height * .60
        if chosen:
            return shining(rect(-half, -half, 2 * half, 2 * half, fill=theme["amber"], rx=4)) + type_(letter, (0, 2), size, "#120a00", 800, 100)
        return rect(-half, -half, 2 * half, 2 * half, fill="none", rx=4, stroke=theme["main"], stroke_width=1.6, opacity=.35) + type_(letter, (0, 2), size, theme["main"], 600, 100, extra='opacity=".42"')

    def limit(self, width, height, theme, known):
        """A box of light whose upper edge leaves room for its name."""
        size, across, down = width * .15, width * .44, height * .42
        gap, corner = size * 1.75, width * .08
        box = path(f"M{-gap:.1f} {-down:.1f}H{corner - across:.1f}Q{-across:.1f} {-down:.1f} {-across:.1f} {corner - down:.1f}V{down - corner:.1f}Q{-across:.1f} {down:.1f} {corner - across:.1f} {down:.1f}H0", fill="none", stroke=theme["red"], stroke_width=width * .032)
        drawn = box + f'<g transform="scale(-1 1)">{box}</g>' + label("MAX", (size * .07, -down), size, theme["red"])
        dark = "".join(moved(digit("8", height * .45 * DIGIT, theme["main"], 0), (at * width * .235, 0)) for at in (-1, 0, 1))
        return f'<g opacity="{theme["ghost"]}">{dark}</g>' + (shining(drawn) if known else f'<g opacity="{theme["ghost"] * 2}">{drawn}</g>')

    def number(self, sign, width, height, theme, face):
        return digit(sign, height * DIGIT, theme[{"amber": "amber", "sign": "bright"}.get(face, "main")], 0 if face == "sign" else theme["ghost"])

    def between(self, sign, kind, width, height, theme):
        size = height * DIGIT
        dot, colour = size * .125, theme["amber" if kind == "trip" else "main"]
        return shining(slanted("".join(rect(size * .26 - dot / 2, y - dot / 2, dot, dot, fill=colour) for y in ((size - dot / 2,) if sign == "." else (size * .32, size * .68))), size * .52, size))

    def bars(self, layout, theme):
        curve, blocks = self.instruments[layout.name]
        places, drawn = [], {}
        for number in range(SPEED_BARS):
            bar = speed_bar(curve, number)
            left, top = int(bar[0][0]) - ROOM, int(bar[1][1]) - ROOM
            name = f"speed{number + 1}"
            places.append(((left, top, int(bar[1][0]) + 1 + ROOM - left, bar[2] + ROOM - top), name))
            drawn[name] = shining(path(bar_shape(bar, left, top), fill=theme["main" if number * 5 < FAST else "red"]))
        found = {"SpeedBar": Bars(places, drawn)}
        for name, place in blocks.items():
            colours = [block_colour(name, number) for number in range(place[4])]
            found[name] = Bars([(block_box(place, number), f"{name}_{colour}") for number, colour in enumerate(colours)], {f"{name}_{colour}": shining(block(place, theme[colour])) for colour in dict.fromkeys(colours)})
        return found

    def columns(self, layout, theme):
        """A gate on the scale a little above the speed limit. The strip is twice as wide as the scale, with the gate in its middle."""
        left, right, foot, _, last = self.instruments[layout.name][0]
        width, height = right - left, round(last * .5)
        post = path(f"M{width - 2.5} 0H{width + 2.5}V{height - 9}L{width + 9} {height}H{width - 9}L{width - 2.5} {height - 9}Z", fill=theme["red"], stroke="#050909", stroke_width=2.5, paint_order="stroke")
        return {"LimitMark": Column((left, foot + 6 - height, width, height), (2 * width, height), post)}

    def scene(self, theme):
        behind, stripes = road(theme)
        return Scene(self.shapes(theme), behind, car(theme), open_doors(theme), stripes)

    def tile(self, theme):
        bars = "".join(path(bar_shape(speed_bar((8, 98, 54, 4, 20), number)), fill=theme["main" if number < 26 else "red"]) for number in range(0, SPEED_BARS))
        return rect(0, 0, 106, 60, fill="url(#glass)") + "".join(moved(digit(sign, 24, theme["main"], theme["ghost"]), (34 + at * 19, 19)) for at, sign in enumerate("088")) + bars

    def sidebar(self, theme):
        return {"back": rect(0, 0, 178, 600, fill="url(#glass)") + horizon((178, 600), 430, theme) + rect(0, 0, 178, 600, fill="url(#mesh)"), "front": theme["main"], "quiet": theme["writing"], "tile": "#45ffd21a", "mark": theme["amber"]}


if __name__ == "__main__":
    Digital().main(*sys.argv[1:])
