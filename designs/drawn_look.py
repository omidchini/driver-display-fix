"""What a look with drawn instruments is made of. A look says what its pieces look like and where they stand, this makes the pictures and the screens."""
import functools
import math
import pathlib
from dataclasses import dataclass, field

from assembly import FLAPS, FULL, PANEL, Face, Needle, Slider, build, nothing_of
from drawing import path, rect
from looks import MAKER, Look
from round_window import RoundWindow
from sidebar import SIZE, sidebar_drawings
from too_fast import LIGHTS, RED_NUMBERS, lit_number, lit_wheel, shining_stop, stop, stop_size, warning_ink
from vintage_pictures import AMBER, BLUE, GREEN, ICE, RED, svg

FONTS = pathlib.Path(__file__).resolve().parent.parent / "fonts"
SIGNS = {"colon": ":", "dot": "."}
GEARS = "PRND"
LAMP_COLOURS = {"low": GREEN, "side": GREEN, "high": BLUE, "fog": AMBER, "hold": GREEN, "wheel": BLUE, "belt": RED, "brake": RED, "left": GREEN, "right": GREEN,
                "snow": ICE, "battery": RED, "tire": AMBER, "flat": RED, "cup": AMBER}
# What the helper lights for frost, an almost empty battery, a tire with too little or too much air, a flat one, and after two hours of driving.
WARNING_PARTS = {"snow": "Frost", "battery": "BatteryLow", "tire": "LowTire", "flat": "FlatTire", "cup": "TakeABreak"}
# A car from above, 176 long around (0, 0): its outline and its windows.
CAR = "M-23 -82Q0 -89 23 -82Q31 -79 32 -64L34 -20V24L33 66Q31 82 23 85Q0 90 -23 85Q-31 82 -33 66L-34 24V-20L-32 -64Q-31 -79 -23 -82Z"
CAR_WINDOWS = "M-24 -34Q0 -46 24 -34L20 -10V24L24 44Q0 52 -24 44L-20 24V-10Z"


def with_flat_tire(places):
    return places | ({"flat": places["tire"]} if "tire" in places else {})


@dataclass
class Hand:
    """A needle drawn upright around its hub (0, 0). It reaches so far to each side, above and below."""
    drawn: str
    side: int
    above: int
    below: int


@dataclass
class Bars:
    """Bars that shine one after another. Each is (box, picture's name), or nothing for one that is left out, and drawn names every picture with its content, drawn from its upper left corner."""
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
    brake is the box of a brake light that is not one of the lamps. gears gives the box of the first gear, and the others follow to its right, or above it if the gears are upright. With from_above the box is that of the highest one, and P stands there."""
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
    upright: bool = False
    from_above: bool = False
    # Only the chosen gear shows, in the one box of gears.
    one_gear: bool = False
    # The gears stand in two rows of two.
    gears_in_pairs: bool = False
    # Where READY and NEUTRAL shine, for a look that has these signs.
    gear_sign: tuple = ()
    # Lamps that only shine as a warning: snow, battery, tire and cup. They are as large as the other lamps if nothing else is said.
    warnings: dict = field(default_factory=dict)
    warning_radius: int = 0

    def lamp_groups(self):
        """All that is drawn as a lamp, as (places, radius)."""
        return (self.lamps, self.lamp_radius), (self.turns, self.turn_radius), (self.warnings, self.warning_radius or self.lamp_radius)

    def lit_lamps(self):
        """The same while they shine. The sign of the tires has a second colour in the same place."""
        return tuple((with_flat_tire(places), radius) for places, radius in self.lamp_groups())

    def all_gears(self):
        """The box around them, and the middle of each inside it."""
        left, top, width, height = self.gears
        if self.one_gear:
            return self.gears, [(width / 2, height / 2)] * 4
        if self.gears_in_pairs:
            return (left, top, 2 * width, 2 * height), [((at % 2 + .5) * width, (at // 2 + .5) * height) for at in range(4)]
        if self.upright:
            return (left, top, width, 4 * height), [(width / 2, ((at if self.from_above else 3 - at) + .5) * height) for at in range(4)]
        return (left, top, 4 * width, height), [((at + .5) * width, height / 2) for at in range(4)]


def moved(content, at):
    return f'<g transform="translate({at[0]} {at[1]})">{content}</g>'


def flap_cells(card, signs, width, height, down=False):
    """What a strip of flaps shows: every number standing, then its upper half falling, faster and faster, onto the lower half of the next, or of the one before. Numbers without a card just change."""
    cells = [card + sign for sign in signs]
    half = lambda content, name, top: f'<clipPath id="{name}">{rect(0, top, width, height / 2)}</clipPath><g clip-path="url(#{name})">{content}</g>'
    upper, lower = (lambda content: half(content, "upper", 0)), (lambda content: half(content, "lower", height / 2))

    def turned(side, content, share):
        """The flap as high as it looks from the front, and darker the more it points away."""
        shade = rect(0, 0, width, height, fill="#000", opacity=.5 * (1 - share))
        return f'<g transform="translate(0 {height / 2}) scale(1 {max(share, .06):.3f}) translate(0 {-height / 2})">{side(content + shade)}</g>'

    neighbours = (cells[max(len(cells) - 2, 0)], *cells[:-1]) if down else (*cells[1:], cells[min(1, len(cells) - 1)])
    for number, following in zip(cells, neighbours):
        yield number
        for picture in range(1, FLAPS):
            if not card:
                yield number if picture < FLAPS / 2 else following
                continue
            seen = math.cos(math.pi * (picture / FLAPS) ** 1.5)
            yield upper(following) + lower(number) + (turned(upper, number, seen) if seen > 0 else turned(lower, following, -seen))


def two_rows(x, y, step, down):
    """Four lamps above four others, around the middle x."""
    return {name: (x + across * step // 2, y + row * down) for name, across, row in (("low", -3, 0), ("side", -1, 0), ("high", 1, 0), ("fog", 3, 0), ("hold", -3, 1), ("wheel", -1, 1), ("belt", 1, 1), ("brake", 3, 1))}


def doors(front_left, hood, trunk, back):
    """The open doors of a car. The one at the front left serves the others too: mirrored, and so far further back."""
    mirrored = lambda content: f'<g transform="scale(-1 1)">{content}</g>'
    back_left = moved(front_left, (0, back))
    return {"left_front": front_left, "right_front": mirrored(front_left), "left_back": back_left, "right_back": mirrored(back_left), "hood": hood, "trunk": trunk}


def stops(radius, clamp, colour):
    """What waits for the speed needle a little above the limit, and what shines over it once the car is too fast."""
    above, side = stop_size(radius)
    return {"LimitStop": Hand(stop(radius, clamp, colour), side, above, 2), "LitStop": Hand(shining_stop(radius), side, above, 2)}


class DrawnLook:
    """name, title, fonts, themes, wheels, dials, full and panel are given by the look, and it draws what raises NotImplementedError here."""
    name, title, fonts, themes, wheels, dials, full, panel = "", "", {}, {}, None, "", None, None
    room_for_light = 4
    # The whole scale above the limit turns red, not one line of it.
    limit_to_the_end = False
    # On a scale of light only the mark at the limit is red, and grows with the speed while the car is too fast.
    limit_to_the_speed = False
    # Some looks have the sign with the speed limit printed on their background, so that nothing of it has to light up.
    limit_is_printed = False
    limit_is_flat = True
    stop_lies_low = False
    limit_lies_low = False
    # The face the red numbers are drawn with.
    red_face = ""
    speed_stands_on_light = False
    # The colour of the theme the numbers of the speed are drawn with. A look that names it shows an N in their place while the car stands in N.
    speed_ink = ""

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

    def gear_sign(self, text, width, height, theme, colour):
        """READY or NEUTRAL while it shines, around (0, 0)."""
        raise NotImplementedError

    def limit(self, width, height, theme, known):
        """The sign with the highest speed allowed, around (0, 0), without its number."""
        raise NotImplementedError

    def number(self, sign, width, height, theme, face):
        """Around the middle (0, 0) of its place on the wheel."""
        raise NotImplementedError

    def too_fast(self, number, box):
        """A number of the speed while the car is too fast."""
        return self.warned(number, box, RED_NUMBERS)

    def warned(self, number, box, colour):
        """A number in the colour of a warning."""
        return warning_ink(number, box, colour) if self.speed_stands_on_light else lit_number(number, box, colour)

    def warned_wheel(self, width, height, count, colour):
        """What lies behind the numbers of a wheel while they warn."""
        return lit_wheel(width, height, count, colour)

    def between(self, sign, kind, width, height, theme):
        """Around the middle of the narrow place between two wheels. kind and width are those of the wheels beside it."""
        return self.number(sign, width, height, theme, "")

    def wheel(self, width, height, theme, face):
        """What lies behind the numbers of a wheel, over its whole length."""
        return ""

    def roundness(self, width, height):
        """What lies over the wheels of a counter, so that they look round. The sign with the speed limit is flat in most looks."""
        return ""

    def hands(self, layout, theme):
        return {}

    def columns(self, layout, theme):
        return {}

    def bars(self, layout, theme):
        return {}

    def rails(self, layout):
        """Hidden parts along which the helper moves something, as name: box."""
        return {}

    def scene(self, theme):
        raise NotImplementedError

    def scene_for(self, layout, theme):
        """For a look whose window shows something else on each screen."""
        return self.scene(theme)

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
        return RoundWindow(self.look, f"{self.name}/{layout_name}/{mode}", layout.window, self.scene_for(layout, theme))

    def dark(self, layout, theme):
        """Every lamp as it looks while it is off, for the background."""
        found = "".join(moved(self.lamp(name, radius, theme, False), at) for places, radius in layout.lamp_groups() for name, at in places.items())
        for _, sign, (left, top, width, height) in self.signs(layout):
            found += moved(sign(width, height, theme, False), (left + width / 2, top + height / 2))
        return found

    def limit_lights_up(self, layout):
        return layout.limit and not self.limit_is_printed

    def lamp_size(self, radius):
        return (2 * (radius + self.room_for_light),) * 2

    def size_of_lamp(self, name, radius):
        """For a look some of whose lamps light up more than themselves."""
        return self.lamp_size(radius)

    def signs(self, layout):
        """What lights up in a box of its own, as (name, how it is drawn, box)."""
        return ([("limit", self.limit, layout.limit)] if self.limit_lights_up(layout) else []) + ([("brake", self.brake, layout.brake)] if layout.brake else [])

    def drawings(self):
        """Every picture as (file, width, height, content)."""
        layouts = self.full, self.panel
        for mode, theme in self.themes.items():
            draw = lambda width, height, content, theme=theme: (width, height, svg(width, height, self.shapes(theme) + content))
            middle = lambda width, height, content, draw=draw: draw(width, height, moved(content, (width / 2, height / 2)))
            yield self.file(mode, "background"), *draw(*FULL, self.background(theme, self.full) + self.dark(self.full, theme))
            yield f"{MAKER}/{mode}Mode/P3.png", *draw(*PANEL, self.background(theme, self.panel) + self.dark(self.panel, theme))
            strips, between = self.wheels.used(*(layout.counters for layout in layouts))
            falling = self.wheels.falling(*(layout.counters for layout in layouts))
            for kind, numbers, face in strips:
                width, height = self.wheels.sizes[kind]
                warns = face in LIGHTS
                drawn = lambda sign: self.number(sign, width, height, theme, self.red_face if warns else face)
                box = (-width / 2, -height / 2, width, height)
                warned = lambda number: self.too_fast(number, box) if face == RED_NUMBERS else self.warned(number, box, face)
                signs = [moved(warned(drawn(sign)) if warns else drawn(sign), (width / 2, height / 2)) if sign != " " else "" for sign in numbers]
                if self.wheels.pictures_for_a_number > 1:
                    card = self.wheel(width, height, theme, self.red_face if warns else face)
                    kinds = [(down, [*flap_cells(card, signs, width, height, down)], "") for down in (False, True) if not down or (kind, numbers, face) in falling]
                else:
                    back = self.wheel(width, height * len(numbers), theme, face) if not warns else "" if self.wheels.fades else self.warned_wheel(width, height, len(numbers), face)
                    kinds = [(False, signs, back)]
                for down, cells, back in kinds:
                    yield self.wheels.picture(mode, kind, numbers, face, down), *draw(width, height * len(cells), back + "".join(f'<svg y="{at * height}" width="{width}" height="{height}">{sign}</svg>' for at, sign in enumerate(cells) if sign))
            for kind, sign, width in between:
                usual, height = self.wheels.sizes[kind]
                yield self.wheels.picture(mode, kind, sign), *draw(width, height, self.wheel(width, height, theme, "") + moved(self.between(SIGNS[sign], kind, usual, height, theme), (width / 2, height / 2)))
            for layout in layouts:
                yield from self.pictures_of(layout, theme, lambda name, mode=mode: self.file(mode, name), draw, middle)
        signs = [layout.counters["SpeedLimit"][1][2:] for layout in layouts]
        for size in self.wheels.fronts(*(layout.counters for layout in layouts)):
            yield self.wheels.front(*size), *size, svg(*size, "" if self.limit_is_flat and size in signs else self.roundness(*size))
        theme = next(iter(self.themes.values()))
        style = self.sidebar(theme)
        style["back"] = svg(*SIZE, self.shapes(theme) + f'<clipPath id="room"><rect x="1" y="1" width="220" height="598" rx="24"/></clipPath><g clip-path="url(#room)">{style["back"]}</g>')
        yield from sidebar_drawings(self.name, style, (svg(106, 60, self.shapes(theme) + self.tile(theme)), self.title))

    def shining_signs(self, layout, theme):
        """What shines only at times: while the car stands in R or D, while N is in, and in place of the speed while it stands in N, as name: (box, drawn around its middle)."""
        found, warning = {}, self.warning(theme)
        if layout.gear_sign:
            found |= {text.title(): (layout.gear_sign, self.gear_sign(text, *layout.gear_sign[2:], theme, colour)) for text, colour in (("READY", self.ready_colour(theme)), ("NEUTRAL", warning))}
        if self.speed_ink:
            box = layout.counters["Speed"][1]
            found["StandingInNeutral"] = box, self.number("N", box[2] / 3, box[3], theme | {self.speed_ink: warning}, self.wheels.faces.get("Speed", {}).get(1, ""))
        return found

    def ready_colour(self, theme):
        return GREEN

    def warning(self, theme):
        """A car that stands in N may roll away."""
        return "#d8921f" if theme["shines"] else "#ffb02e"

    def pictures_of(self, layout, theme, file, draw, middle):
        for name, (box, drawn) in self.shining_signs(layout, theme).items():
            yield file(f"{layout.name}_{name}"), *middle(*box[2:], drawn)
        for places, radius in layout.lit_lamps():
            for name in places:
                yield file(f"{layout.name}_{name}"), *middle(*self.size_of_lamp(name, radius), self.lamp(name, radius, theme, True))
        for name, sign, box in self.signs(layout):
            yield file(f"{layout.name}_{name}"), *middle(*box[2:], sign(*box[2:], theme, True))
        whole, middles = layout.all_gears()
        for chosen in GEARS:
            yield file(f"{layout.name}_gear_{chosen}"), *draw(*whole[2:], "".join(moved(self.gear(letter, *layout.gears[2:], theme, letter == chosen), at) for at, letter in zip(middles, GEARS)))
        for name, hand in self.hands(layout, theme).items():
            yield file(f"{layout.name}_{name}"), *draw(2 * hand.side, hand.above + hand.below, moved(hand.drawn, (hand.side, hand.above)))
        for name, column in self.columns(layout, theme).items():
            width, height = column.box[2:]
            yield file(f"{layout.name}_{name}"), *draw(*(column.length if isinstance(column.length, tuple) else (width, column.length)), column.drawn)
            if column.front:
                yield file(f"{layout.name}_{name}_front"), *draw(width, height, column.front)
        for name, bars in self.bars(layout, theme).items():
            sizes = {picture: box[2:] for box, picture in filter(None, bars.places)}
            for picture, drawn in bars.drawn.items():
                yield file(f"{layout.name}_{picture}"), *draw(*sizes[picture], drawn)

    def face(self, layout, mode):
        theme = self.themes[mode]
        file = lambda name: self.file(mode, f"{layout.name}_{name}")
        lamps, turns, warnings = ({name: (file(name), (x - wide // 2, y - high // 2, wide, high)) for name, (x, y) in places.items() for wide, high in (self.size_of_lamp(name, radius),)} for places, radius in layout.lit_lamps())
        hands, needles = self.hands(layout, theme), {}
        for name, (hub, rests_at) in layout.needles.items():
            hand = hands[name]
            needles[name] = Needle(file(name), 2 * hand.side, hand.above, hand.below, hub, rests_at, self.stop_lies_low and name in ("LimitStop", "LitStop"))
        left, top, width, height = layout.counters["SpeedLimit"][1]
        limit = (file("limit"), layout.limit) if self.limit_lights_up(layout) else (nothing_of(self.name), (left - 4, top - 4, width + 8, height + 8))
        return Face(self.wheels.counters(mode, layout.counters), lamps | turns, limit, (file("gear_{}"), layout.all_gears()[0]),
                    self.window(mode, layout.name), layout.doors, (file("brake"), layout.brake) if layout.brake else (), needles,
                    {name: Slider(file(name), column.box, column.length, file(f"{name}_front") if column.front else "") for name, column in self.columns(layout, theme).items()},
                    self.dials,
                    {f"{name}{number}": (file(picture), box) for name, bars in self.bars(layout, theme).items() for number, place in enumerate(bars.places, 1) if place for box, picture in (place,)},
                    {name: (file(name), box) for name, (box, _) in self.shining_signs(layout, theme).items()} | {WARNING_PARTS[name]: lamp for name, lamp in warnings.items()},
                    hidden={part: (0, 0, 1, 1) for part, wanted in (("LimitToTheEnd", self.limit_to_the_end), ("LimitToTheSpeed", self.limit_to_the_speed)) if wanted} | self.rails(layout), limit_lies_low=self.limit_lies_low)

    def main(self, maker, chrome):
        build(self.look, self.name, maker, chrome, self.drawings, lambda mode: self.face(self.full, mode), lambda mode: self.face(self.panel, mode), fitted=True)
