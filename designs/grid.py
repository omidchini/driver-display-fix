"""Builds the grid look, after the first cars with glowing bars instead of hands in the 1980s, into build/grid/ui: speed bars that grow taller to the right, the largest digits of all looks, and a floor of fine lines that runs to the horizon."""
import sys

from assembly import FULL, PANEL, Wheels
from bench import POWERS, LitBench
from drawing import SPEED_COLUMNS, column_at, icon, path, rect, share_at, shining, speed_columns
from drawn_look import Bars, Layout, moved, two_rows
from forge import kind
from jet_car import TurnedCamera, drawn, opened
from round_window import Scene
from segments import DIGIT, arrow, digit, dots
from too_fast import LIMIT_LINES

THEMES = {
    "Day": dict(main="#3df2e6", bright="#c4fff9", ghost=.11, amber="#ffb02e", red="#ff4b3a", green="#7dff5a", blue="#5aa2ff", ice="#8fd0ff", dark="#04090a", label="#a9c0be", lamp_off="#38524f", quiet="#3f7f79", floor=.20, paper="#04090a", ink="#a9c0be", paper_glows=0, shines=False),
    "Night": dict(main="#2acdc2", bright="#9be8e0", ghost=.07, amber="#e0962a", red="#e63d2e", green="#5fce48", blue="#4a86dc", ice="#78b0dc", dark="#030607", label="#7f9693", lamp_off="#2b403e", quiet="#316560", floor=.15, paper="#030607", ink="#7f9693", paper_glows=0, shines=True),
}
LAMPS = {"low": "green", "side": "green", "hold": "green", "left": "green", "right": "green", "high": "blue", "wheel": "blue", "fog": "amber", "belt": "red", "brake": "red", "snow": "ice", "battery": "red", "cup": "amber", "tire": "amber", "flat": "red"}
SPEED_BARS, FAST, ROOM, LOW_BLOCKS = 48, 130, 6, 3  # The room around a bar is for its light.
AMBER = {"PowerCounter": range(3)}
WHEELS = Wheels("grid", {"speed": (131, 216), "panel_speed": (81, 132), "large": (42, 68), "middle": (29, 48), "small": (23, 38), "trip": (23, 38), "limit": (28, 46), "range": (26, 43), "panel_limit": (18, 30)},
                {name: dict.fromkeys(at, "amber") for name, at in AMBER.items()} | {"SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Clock": (2, "colon", .36), "Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36)}, fades=True)
# The speed bars as left, right, foot, and the height of the first and the last. The blocks as left, top, width, the height of one, and how many.
CURVES = {"full": (350, 1250, 216, 30, 176), "panel": (60, 516, 178, 16, 62)}
BLOCKS = {"full": {"BatteryBar": (62, 84, 52, 304 / 15, 15), "PowerBar": (1486, 84, 52, 19, 16)}, "panel": {"BatteryBar": (24, 236, 30, 15.2, 15), "PowerBar": (522, 236, 30, 14.25, 16)}}
HORIZON = {"full": 430, "panel": 482}
CAMERAS = {"full": TurnedCamera(35, 30, 11, 44), "panel": TurnedCamera(35, 30, 11, 25)}
CAR_ROOM = {"full": (-133, -71, 266, 151), "panel": (-76, -40, 152, 84)}


def glass_of(size):
    """The corners of the glass, with its slanted edges."""
    width, height = size
    edge, cut = (18, 34) if width > height * 2 else (9, 22)
    return [(edge, edge + cut), (edge + cut, edge), (width - edge - cut, edge), (width - edge, edge + cut), (width - edge, height - edge - cut), (width - edge - cut, height - edge), (edge + cut, height - edge), (edge, height - edge - cut)]


def line_around(corners):
    return "M" + "L".join(f"{x} {y}" for x, y in corners) + "Z"


def floor(size, start, colour, seen):
    """Lines that run to the horizon, and others across them that come closer together there."""
    width, height = size
    lines, y, step = "".join(f"M{width / 2 + line * 26} {start}L{width / 2 + line * 190} {height}" for line in range(-24, 25)), start, 5
    while y < height:
        lines += f"M0 {y:.1f}H{width}"
        y, step = y + step, step * 1.33
    return path(lines, stroke=colour, opacity=seen)


def speed_bar(curve, number):
    """The upper corners of a bar, and where it stands."""
    left, right, foot, first, last = curve
    start, end = number / SPEED_COLUMNS, (number + .74) / SPEED_COLUMNS
    high = lambda share: first + (last - first) * share ** 1.7
    return (left + (right - left) * start, foot - high(start)), (left + (right - left) * end, foot - high(end)), foot


def bar_shape(bar, left=0, top=0):
    (start, high), (end, higher), foot = bar
    return f"M{start - left:.2f} {foot - top:.2f}V{high - top:.2f}L{end - left:.2f} {higher - top:.2f}V{foot - top:.2f}Z"


def block_colour(name, number):
    if name == "PowerBar":
        return "green" if number < 8 else "amber"
    return "red" if number < LOW_BLOCKS else "main"


def block_box(place, number):
    left, top, width, height, count = place
    return left - ROOM, round(top + (count - 1 - number) * height) - ROOM, width + 2 * ROOM, round(height) + 2 * ROOM


def block(place, colour):
    _, _, width, height, _ = place
    return rect(ROOM, ROOM + height * .14, width, height * .72, fill=colour, rx=1.5)


def road(theme):
    """Bars across a road that light up from the driver towards the car ahead."""
    half = lambda y: 10 + (y + 42) * .68
    rows, bars = [-34 + 104 * (step / 7) ** 1.3 for step in range(8)], []
    for top, below in zip(rows, rows[1:]):
        low = below - 4
        bars.append(path(f"M{-half(top) + 5:.1f} {top:.1f}H{half(top) - 5:.1f}L{half(low) - 5:.1f} {low:.1f}H{5 - half(low):.1f}Z", fill=theme["amber"]))
    line = lambda d, colour, width: path(d, fill=theme["dark"], stroke=colour, stroke_width=width, stroke_linejoin="round")
    behind = path(f"M{-half(-42)} -42L{-half(72)} 72H{half(72)}L{half(-42)} -42Z", fill=theme["dark"], opacity=.85) + path(f"M{-half(-42)} -42L{-half(72)} 72M{half(-42)} -42L{half(72)} 72", fill="none", stroke=theme["main"], stroke_width=2.4, opacity=.8)
    ahead = line("M-25 -48V-42H-16V-48M16 -48V-42H25V-48", theme["bright"], 2.4) + line("M-28 -48V-62L-24 -67H24L28 -62V-48Z", theme["bright"], 2.6) + line("M-20 -67L-14 -82H14L20 -67Z", theme["bright"], 2.6)
    lights = "".join(rect(x, -62, 9, 5, fill=theme["red"], rx=1) for x in (-24, 15))
    return behind + f'<g opacity="{theme["ghost"] * 1.5:.3f}">{"".join(bars)}</g>' + shining(ahead + lights), [shining(bar) for bar in bars[::-1]]


class Grid(LitBench):
    name, title, fonts, themes, wheels = "grid", "GRID", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, label_size = "main", 14
    front, quiet, mark, behind_chosen, sidebar_board = "#3df2e6", "#a9c0be", "#ffb02e", "#3df2e61a", "glass"
    sidebar_trim, tile_view = "frame", (330, 24, 940)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 350), "speed"), Battery=((250, 122), "large"), PowerCounter=((1350, 122), "large"), RangeCounter=((250, 228), "middle"), Outside=((1350, 228), "middle"), TripCounter=((250, 334), "trip"), Odometer=((1350, 334), "small"),
                                              Clock=((800, 550), "middle"), SpeedLimit=((1070, 351), "limit")),
                  {**{name: (440 + 55 * at, 492) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (995 + 55 * at, 492) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 23, {"left": (416, 350), "right": (1184, 350)}, 31, (1010, 300, 120, 100), (664, 462, 68, 60),
                  ((1450, 506), 90), (160, 504), gear_sign=(566, 530, 130, 42),
                  warnings={"snow": (330, 492), "battery": (385, 492), "cup": (1215, 492), "tire": (1270, 492)}, warning_radius=23)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 276), "panel_speed"), Battery=((102, 254), "small"), PowerCounter=((474, 254), "small"), TripCounter=((288, 450), "trip"), RangeCounter=((74, 550), "range"), Outside=((502, 550), "range"), Clock=((288, 54), "small"),
                                                 SpeedLimit=((462, 321), "panel_limit")),
                   two_rows(288, 511, 58, 50), 21, {"left": (190, 54), "right": (386, 54)}, 21, (424, 287, 76, 68), (180, 354, 54, 48), ((496, 64), 50), (84, 62),
                   warnings={"snow": (143, 511), "battery": (143, 561), "cup": (433, 511), "tire": (433, 561)}, warning_radius=21)

    def materials(self, theme):
        return {"frame": kind("#4b5054", 1, .34, .4), "glass": kind("#070b0c", 0, .14, .6)}

    def forged(self, theme, layout):
        full, size = layout.name == "full", layout.size
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("frame", "noise(vec2(q.x*.02,q.y*1.1))*.5")
        glass = glass_of(size)
        s.poly(glass, 0, -6, "glass", 3, 5)
        for x in (17, size[0] - 17) if full else ():
            for y in (17, size[1] - 17):
                s.screw(x, y, 9, 8, "steel", (x + y) % 180)
        s.over += f'<defs><clipPath id="inside"><path d="{line_around(glass)}"/></clipPath><pattern id="mesh" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0H4M0 0V4" stroke="#000" stroke-width="1" opacity=".30"/></pattern></defs>'
        s.over += f'<g clip-path="url(#inside)">{rect(0, 0, *size, fill=theme["dark"], opacity=.86)}{floor(size, HORIZON[layout.name], theme["main"], theme["floor"])}{self.scales(theme, layout, full)}{rect(0, 0, *size, fill="url(#mesh)")}</g>'
        s.over += self.names(theme, layout, full)
        return s

    def scales(self, theme, layout, full):
        """What is dark behind the bars, and the numbers beside them."""
        main, curve, ghost = theme["main"], CURVES[layout.name], theme["ghost"]
        left, right, foot = curve[:3]
        fast = int(column_at(FAST + 5))
        drawn_ = "".join(path("".join(bar_shape(speed_bar(curve, number)) for number in numbers), fill=theme[colour], opacity=ghost * 1.4) for colour, numbers in (("main", range(fast)), ("red", range(fast, SPEED_COLUMNS))))
        drawn_ += path(f"M{left} {foot + 5}H{right}", stroke=main, stroke_width=2, opacity=.6)
        for name, place in BLOCKS[layout.name].items():
            drawn_ += "".join(f'<g opacity="{ghost * 1.6:.3f}">{moved(block(place, theme[block_colour(name, number)]), block_box(place, number)[:2])}</g>' for number in range(place[4]))
        return drawn_

    def names(self, theme, layout, full):
        main, curve, size = theme["main"], CURVES[layout.name], 18 if full else 15
        left, right, foot = curve[:3]
        found = "".join(self.write(value, (left + (right - left) * share_at(value), foot + (23 if full else 19)), size, main if value <= FAST else theme["red"], 600, 110) for value in range(0, 241, 20 if full else 40))
        label = lambda text, at, big=14: self.label(text, at, theme["label"], big if full else 12)
        above = lambda name, text, gap: label(text, (layout.counters[name][1][0] + layout.counters[name][1][2] / 2, layout.counters[name][1][1] - gap))
        if not full:
            found += label("BATTERY %", (72, 219)) + label("POWER kW", (504, 219)) + above("TripCounter", "TRIP KM", 9) + above("RangeCounter", "RANGE KM", 9) + above("Outside", "OUTSIDE \u00b0C", 9)
            return found + self.write("KM/H", (112, 322), 18, theme["bright"], 600, 110)
        for name, text, gap in (("Battery", "BATTERY %", 12), ("PowerCounter", "POWER kW", 12), ("RangeCounter", "RANGE KM", 8), ("Outside", "OUTSIDE \u00b0C", 8), ("TripCounter", "TRIP KM", 11), ("Odometer", "TOTAL KM", 11)):
            found += above(name, text, gap)
        for name, side, marks in (("BatteryBar", 1, [(at / 4, 25 * at) for at in range(5)]), ("PowerBar", -1, POWERS)):
            x, top, width, height, count = BLOCKS["full"][name]
            x = x + width + 6 if side > 0 else x - 6
            for share, text in marks:
                y = top + count * height * (1 - share)
                found += rect(min(x, x + side * 9), y - 1, 9, 2, fill=main) + self.write(text, (x + side * 14, y + 1), 15, main, 600, anchor="start" if side > 0 else "end")
        return found + self.write("KM/H", (540, 351), 25, theme["bright"], 600, 110) + label("USE", (1512, 62)) + label("CHARGE", (1512, 408))

    def lamp(self, name, radius, theme, on):
        colour = theme[LAMPS[name]] if on else theme["lamp_off"]
        sign = arrow(name, radius, fill=colour) if name in ("left", "right") else icon(name, (0, 0), 1.7 * radius, colour)
        return shining(sign) if on else sign

    def gear(self, letter, width, height, theme, chosen):
        half = height * .41
        if chosen:
            return shining(rect(-half, -half, 2 * half, 2 * half, fill=theme["amber"], rx=4)) + self.write(letter, (0, 2), height * .62, "#120a00", 800, 100)
        return rect(-half, -half, 2 * half, 2 * half, fill=theme["dark"], rx=4, stroke=theme["quiet"], stroke_width=1.6) + self.write(letter, (0, 2), height * .62, theme["quiet"], 600, 100)

    def gear_sign(self, text, width, height, theme, colour):
        return shining(self.write(text, (0, 1), 26, colour, 700, 105))

    def limit(self, width, height, theme, known):
        """A box of light whose upper edge leaves room for its name."""
        size, across, down = width * .16, width * .44, height * .42
        gap, corner = size * 1.7, width * .08
        side = path(f"M{-gap:.1f} {-down:.1f}H{corner - across:.1f}Q{-across:.1f} {-down:.1f} {-across:.1f} {corner - down:.1f}V{down - corner:.1f}Q{-across:.1f} {down:.1f} {corner - across:.1f} {down:.1f}H0", fill="none", stroke=theme["red"], stroke_width=round(width * .036, 2))
        box = side + f'<g transform="scale(-1 1)">{side}</g>' + self.write("MAX", (0, -down), size, theme["red"], 700, 110)
        return shining(box) if known else f'<g opacity=".25">{box}</g>'

    def number(self, sign, width, height, theme, face):
        return digit(sign, height * DIGIT, theme[{"amber": "amber", "sign": "bright"}.get(face, "main")], 0 if face == "sign" else theme["ghost"])

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["main"])

    def bars(self, layout, theme):
        curve, found = CURVES[layout.name], {}
        for name, numbers, colour in (("SpeedBar", speed_columns(SPEED_BARS), lambda number: "main" if number < int(column_at(FAST + 5)) else "red"), ("LimitLine", [int(column_at(value)) for value in LIMIT_LINES], lambda number: "red")):
            places, drawn_ = [], {}
            for number in numbers:
                if number is None:
                    places.append(None)
                    continue
                bar = speed_bar(curve, number)
                left, top = int(bar[0][0]) - ROOM, int(bar[1][1]) - ROOM
                places.append(((left, top, int(bar[1][0]) + 1 + ROOM - left, bar[2] + ROOM - top), f"{name}{number}"))
                drawn_[f"{name}{number}"] = shining(path(bar_shape(bar, left, top), fill=theme[colour(number)]))
            found[name] = Bars(places, drawn_)
        for name, place in BLOCKS[layout.name].items():
            colours = ["main" if name == "BatteryBar" else block_colour(name, number) for number in range(place[4])]
            found[name] = Bars([(block_box(place, number), f"{name}_{colour}") for number, colour in enumerate(colours)], {f"{name}_{colour}": shining(block(place, theme[colour])) for colour in dict.fromkeys(colours)})
        found["LowBatteryBar"] = Bars([(block_box(BLOCKS[layout.name]["BatteryBar"], number), "low_battery") for number in range(LOW_BLOCKS)], {"low_battery": shining(block(BLOCKS[layout.name]["BatteryBar"], theme["red"]))})
        return found

    def scene_for(self, layout, theme):
        camera, k, line = CAMERAS[layout.name], layout.window[1] / 100, 1.7 if layout.name == "full" else 1.2
        scaled = lambda content: f'<g transform="scale({1 / k:.4f})">{content}</g>'
        behind, bars = road(theme)
        return Scene(self.shapes(theme), behind, scaled(shining(drawn(camera, theme["main"], theme["dark"], line))), {name: scaled(leaf) for name, leaf in opened(camera, theme["red"], line).items()}, bars,
                     area=(-94, -90, 188, 168), doors_area=tuple(size / k for size in CAR_ROOM[layout.name]))

    def finish_sidebar(self, board, width, height):
        board.print(floor((width, height), 430, THEMES["Day"]["main"], .3))


if __name__ == "__main__":
    Grid().main(*sys.argv[1:])
