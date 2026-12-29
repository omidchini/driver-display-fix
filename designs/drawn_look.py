"""What a look with drawn instruments is made of. A look says what its pieces look like and where they stand, this makes the pictures and the screens."""
import functools
import pathlib
from dataclasses import dataclass, field

from assembly import FULL, PANEL, Face, Needle, Slider, build
from drawing import circle, icon, path, shining
from looks import MAKER, Look
from round_window import RoundWindow
from sidebar import SIZE, sidebar_drawings
from too_fast import RED_NUMBERS, red_number, red_wheel, shining_stop, stop, stop_size
from vintage_pictures import AMBER, BLUE, GREEN, RED, svg

FONTS = pathlib.Path(__file__).resolve().parent.parent / "fonts"
SIGNS = {"colon": ":", "dot": "."}
GEARS = "PRND"
LAMP_COLOURS = {"low": GREEN, "side": GREEN, "high": BLUE, "fog": AMBER, "hold": GREEN, "wheel": BLUE, "belt": RED, "brake": RED, "left": GREEN, "right": GREEN}
# A car from above, 176 long around (0, 0): its outline and its windows.
CAR = "M-23 -82Q0 -89 23 -82Q31 -79 32 -64L34 -20V24L33 66Q31 82 23 85Q0 90 -23 85Q-31 82 -33 66L-34 24V-20L-32 -64Q-31 -79 -23 -82Z"
CAR_WINDOWS = "M-24 -34Q0 -46 24 -34L20 -10V24L24 44Q0 52 -24 44L-20 24V-10Z"
CAR_LINES = "M-20 -10H20M-20 24H20M-12 -82L-10 -42M12 -82L10 -42"


@dataclass
class Hand:
    """A needle drawn upright around its hub (0, 0). It reaches so far to each side, above and below."""
    drawn: str
    side: int
    above: int
    below: int


@dataclass
class Bars:
    """Bars that shine one after another. Each is (box, picture's name), and drawn names every picture with its content, drawn from its upper left corner."""
    places: list
    drawn: dict


@dataclass
class Column:
    """A strip behind a window, drawn from its upper left corner, and what lies over it. One that slides sideways gives its width and height as its length."""
    box: tuple
    length: int | tuple
    drawn: str
    front: str = ""


@dataclass
class Layout:
    """Where everything stands on one screen. Lamps are given by their middle, boxes by left, top, width and height.
    limit is the box of the sign with the highest speed allowed, window the round glass for the distance, doors the middle of the one for the doors.
    brake is the box of a brake light that is not one of the lamps."""
    name: str
    size: tuple
    counters: dict
    lamps: dict
    lamp_radius: int
    turns: dict
    turn_radius: int
    limit: tuple
    gears: tuple
    window: tuple
    doors: tuple
    needles: dict = field(default_factory=dict)
    brake: tuple = ()


def moved(content, at):
    return f'<g transform="translate({at[0]} {at[1]})">{content}</g>'


def two_rows(x, y, step, down):
    """Four lamps above four others, around the middle x."""
    return {name: (x + across * step // 2, y + row * down) for name, across, row in (("low", -3, 0), ("side", -1, 0), ("high", 1, 0), ("fog", 3, 0), ("hold", -3, 1), ("wheel", -1, 1), ("belt", 1, 1), ("brake", 3, 1))}


def glass_lamp(name, radius, on, rim, shines, off, mark, wide=5):
    """A coloured glass in a ring of metal, around (0, 0)."""
    glass = circle(0, 0, radius, fill=LAMP_COLOURS[name] if on else off)
    return (circle(0, 0, radius + wide, fill=rim) + circle(0, 0, radius + 1, fill="#000") + (shining(glass) if on and shines else glass)
            + f'<ellipse cx="{-radius * .15}" cy="{-radius * .5}" rx="{radius * .55}" ry="{radius * .25}" fill="#fff" opacity="{.5 if on else .18}"/>'
            + icon(name, (0, 1), radius * 1.25, mark if not on else "#fff" if LAMP_COLOURS[name] == RED else "#10140f"))


def doors(front_left, hood, trunk, back):
    """The open doors of a car. The one at the front left serves the others too: mirrored, and so far further back."""
    mirrored = lambda content: f'<g transform="scale(-1 1)">{content}</g>'
    back_left = moved(front_left, (0, back))
    return {"left_front": front_left, "right_front": mirrored(front_left), "left_back": back_left, "right_back": mirrored(back_left), "hood": hood, "trunk": trunk}


def reflection(dial, fill):
    """The light on the glass of a round dial."""
    (x, y), radius = dial
    return path(f"M{x - radius * .93:.1f} {y - radius * .12:.1f}A{radius * .94:.1f} {radius * .94:.1f} 0 0 1 {x + radius * .55:.1f} {y - radius * .76:.1f}Q{x - radius * .1:.1f} {y - radius * .61:.1f} {x - radius * .93:.1f} {y - radius * .12:.1f}Z", fill=fill)


def stops(radius, clamp, colour):
    """What waits for the speed needle a little above the limit, and what shines over it once the car is too fast."""
    above, side = stop_size(radius)
    return {"LimitStop": Hand(stop(radius, clamp, colour), side, above, 2), "LitStop": Hand(shining_stop(radius), side, above, 2)}


class DrawnLook:
    """name, title, fonts, themes, wheels, dials, full and panel are given by the look, and it draws what raises NotImplementedError here."""
    name, title, fonts, themes, wheels, dials, full, panel = "", "", {}, {}, None, "", None, None
    room_for_light = 4

    def __init__(self):
        self.look = Look(self.name, {font: FONTS / file for font, file in self.fonts.items()})

    def shapes(self, theme):
        raise NotImplementedError

    def background(self, theme, layout):
        raise NotImplementedError

    def lamp(self, name, radius, theme, on):
        """Around (0, 0)."""
        raise NotImplementedError

    def brake(self, width, height, theme, on):
        """Around (0, 0)."""
        raise NotImplementedError

    def gear(self, letter, width, height, theme, chosen):
        """Around (0, 0)."""
        raise NotImplementedError

    def limit(self, width, height, theme, known):
        """The sign with the highest speed allowed, around (0, 0), without its number."""
        raise NotImplementedError

    def number(self, sign, width, height, theme, face):
        """Around the middle (0, 0) of its place on the wheel."""
        raise NotImplementedError

    def between(self, sign, kind, width, height, theme):
        """Around the middle of the narrow place between two wheels. kind and width are those of the wheels beside it."""
        return self.number(sign, width, height, theme, "")

    def wheel(self, width, height, theme, face):
        """What lies behind the numbers of a wheel, over its whole length."""
        return ""

    def roundness(self, width, height):
        """What lies over the wheels of a counter, so that they look round. The sign with the speed limit is flat."""
        return ""

    def hands(self, layout, theme):
        return {}

    def columns(self, layout, theme):
        return {}

    def bars(self, layout, theme):
        return {}

    def scene(self, theme):
        raise NotImplementedError

    def tile(self, theme):
        """A small picture, 106 by 60, for the choice of looks."""
        raise NotImplementedError

    def sidebar(self, theme):
        """What the sidebar needs: the drawing behind it, and the colours front, quiet, tile and mark."""
        raise NotImplementedError

    def file(self, mode, name):
        """What shines by itself has one picture for day and night, because Chrome may draw two a little differently."""
        return f"{self.name}/{'any_light' if name.endswith('LitStop') else mode}/{name}.png"

    @functools.cache
    def window(self, mode, layout_name):
        layout, theme = getattr(self, layout_name), self.themes[mode]
        return RoundWindow(self.look, f"{self.name}/{layout_name}/{mode}", layout.window, self.scene(theme))

    def dark(self, layout, theme):
        """Every lamp as it looks while it is off, for the background."""
        found = "".join(moved(self.lamp(name, radius, theme, False), at) for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)) for name, at in places.items())
        for _, sign, (left, top, width, height) in self.signs(layout):
            found += moved(sign(width, height, theme, False), (left + width / 2, top + height / 2))
        return found

    def signs(self, layout):
        """What lights up in a box of its own, as (name, how it is drawn, box)."""
        return [("limit", self.limit, layout.limit)] + ([("brake", self.brake, layout.brake)] if layout.brake else [])

    def drawings(self):
        """Every picture as (file, width, height, content)."""
        layouts = self.full, self.panel
        for mode, theme in self.themes.items():
            draw = lambda width, height, content, theme=theme: (width, height, svg(width, height, self.shapes(theme) + content))
            middle = lambda width, height, content, draw=draw: draw(width, height, moved(content, (width / 2, height / 2)))
            yield self.file(mode, "background"), *draw(*FULL, self.background(theme, self.full) + self.dark(self.full, theme))
            yield f"{MAKER}/{mode}Mode/P3.png", *draw(*PANEL, self.background(theme, self.panel) + self.dark(self.panel, theme))
            strips, between = self.wheels.used(*(layout.counters for layout in layouts))
            for kind, numbers, face in strips:
                width, height = self.wheels.sizes[kind]
                red = face == RED_NUMBERS
                sign_of = (lambda sign: red_number(self.number(sign, width, height, theme, ""), (-width / 2, -height / 2, width, height))) if red else lambda sign: self.number(sign, width, height, theme, face)
                back = self.wheel(width, height * len(numbers), theme, face) if not red else "" if self.wheels.fades else red_wheel(width, height, len(numbers))
                cells = "".join(moved(svg(width, height, moved(sign_of(sign), (width / 2, height / 2))), (0, at * height)) for at, sign in enumerate(numbers) if sign != " ")
                yield self.wheels.picture(mode, kind, numbers, face), *draw(width, height * len(numbers), back + cells)
            for kind, sign, width in between:
                usual, height = self.wheels.sizes[kind]
                yield self.wheels.picture(mode, kind, sign), *draw(width, height, self.wheel(width, height, theme, "") + moved(self.between(SIGNS[sign], kind, usual, height, theme), (width / 2, height / 2)))
            for layout in layouts:
                yield from self.pictures_of(layout, theme, lambda name, mode=mode: self.file(mode, name), draw, middle)
        if not self.wheels.fades:
            signs = [layout.counters["SpeedLimit"][1][2:] for layout in layouts]
            for size in self.wheels.fronts(*(layout.counters for layout in layouts)):
                yield self.wheels.front(*size), *size, svg(*size, "" if size in signs else self.roundness(*size))
        theme = next(iter(self.themes.values()))
        style = self.sidebar(theme)
        style["back"] = svg(*SIZE, self.shapes(theme) + f'<clipPath id="room"><rect x="1" y="1" width="220" height="598" rx="24"/></clipPath><g clip-path="url(#room)">{style["back"]}</g>')
        yield from sidebar_drawings(self.name, style, (svg(106, 60, self.shapes(theme) + self.tile(theme)), self.title))

    def pictures_of(self, layout, theme, file, draw, middle):
        for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            size = 2 * (radius + self.room_for_light)
            for name in places:
                yield file(f"{layout.name}_{name}"), *middle(size, size, self.lamp(name, radius, theme, True))
        for name, sign, box in self.signs(layout):
            yield file(f"{layout.name}_{name}"), *middle(*box[2:], sign(*box[2:], theme, True))
        _, _, width, height = layout.gears
        for chosen in GEARS:
            yield file(f"{layout.name}_gear_{chosen}"), *draw(4 * width, height, "".join(
                moved(self.gear(letter, width, height, theme, letter == chosen), ((at + .5) * width, height / 2)) for at, letter in enumerate(GEARS)))
        for name, hand in self.hands(layout, theme).items():
            yield file(f"{layout.name}_{name}"), *draw(2 * hand.side, hand.above + hand.below, moved(hand.drawn, (hand.side, hand.above)))
        for name, column in self.columns(layout, theme).items():
            width, height = column.box[2:]
            yield file(f"{layout.name}_{name}"), *draw(*(column.length if isinstance(column.length, tuple) else (width, column.length)), column.drawn)
            if column.front:
                yield file(f"{layout.name}_{name}_front"), *draw(width, height, column.front)
        for name, bars in self.bars(layout, theme).items():
            sizes = {picture: box[2:] for box, picture in bars.places}
            for picture, drawn in bars.drawn.items():
                yield file(f"{layout.name}_{picture}"), *draw(*sizes[picture], drawn)

    def face(self, layout, mode):
        theme = self.themes[mode]
        file = lambda name: self.file(mode, f"{layout.name}_{name}")
        lamps = {}
        for places, radius in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            reach = radius + self.room_for_light
            lamps |= {name: (file(name), (x - reach, y - reach, 2 * reach, 2 * reach)) for name, (x, y) in places.items()}
        left, top, width, height = layout.gears
        hands, needles = self.hands(layout, theme), {}
        for name, (hub, rests_at) in layout.needles.items():
            hand = hands[name]
            needles[name] = Needle(file(name), 2 * hand.side, hand.above, hand.below, hub, rests_at)
        return Face(self.wheels.counters(mode, layout.counters), lamps, (file("limit"), layout.limit), (file("gear_{}"), (left, top, 4 * width, height)),
                    self.window(mode, layout.name), layout.doors, (file("brake"), layout.brake) if layout.brake else (), needles,
                    {name: Slider(file(name), column.box, column.length, file(f"{name}_front") if column.front else "") for name, column in self.columns(layout, theme).items()},
                    self.dials,
                    {f"{name}{number}": (file(picture), box) for name, bars in self.bars(layout, theme).items() for number, (box, picture) in enumerate(bars.places, 1)})

    def main(self, maker, chrome):
        build(self.look, self.name, maker, chrome, self.drawings, lambda mode: self.face(self.full, mode), lambda mode: self.face(self.panel, mode), warmer=True)
