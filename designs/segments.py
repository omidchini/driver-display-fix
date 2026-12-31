"""What the looks with glowing displays share: numbers of seven bars, and the block of six panes that stands for the doors."""
from drawing import path, rect, shining, type_

SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "N": "ceg", "-": "g", "+": "gv"}
DIGIT = .845  # Of the height of its place, so that its light has room.
SLANT = -7
DOOR_SIGNS = {"left_front": "FL", "hood": "F", "right_front": "FR", "left_back": "RL", "trunk": "T", "right_back": "RR"}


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


def dots(sign, height, colour):
    """The point or the colon between two numbers."""
    dot = height * .125
    return shining(slanted("".join(rect(height * .26 - dot / 2, y - dot / 2, dot, dot, fill=colour) for y in ((height - dot / 2,) if sign == "." else (height * .32, height * .68))), height * .52, height))


def drums(width, height, one, fill):
    """The drums of a mechanical counter behind its numbers, each so high, over the whole length of a strip."""
    return "".join(rect(1.2, at * one, width - 2.4, one, fill=fill) for at in range(round(height / one)))


def arrow(name, half, **look):
    """The sign of an indicator around (0, 0)."""
    return path("M24 0L-4 -19V-8H-24V8H-4V19Z", transform=f"scale({(-1 if name == 'left' else 1) * half / 24:.3f} {half / 24:.3f})", **look)


def door_places(across, down):
    """The middles of six panes around (0, 0): the front above, the back below."""
    return {name: ((at % 3 - 1) * across, (at // 3 - .5) * down) for at, name in enumerate(DOOR_SIGNS)}


def door_panes(places, size, fill, ink):
    """Each pane with its sign, by its door."""
    (wide, high), room = size, 2
    return {name: rect(x - wide / 2 + room, y - high / 2 + room, wide - 2 * room, high - 2 * room, fill=fill, rx=2) + type_(DOOR_SIGNS[name], (x, y + .5), high * .58, ink, 700, 100) for name, (x, y) in places.items()}
