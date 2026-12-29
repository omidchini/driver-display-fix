"""Numbers drawn after dials of the late 1960s: tall, narrow and light, with straight sides.

Every sign is one line, given as (width, path) in a box 100 high. The line's own thickness is added by whoever draws it.
"""
HEIGHT, GAP = 100, 9
TURNED_SIX = '<g transform="rotate(180 18 50)">{}</g>'
SIX = "M30 26V18A12 12 0 0 0 6 18V82A12 12 0 0 0 30 82V58A12 12 0 0 0 6 58"
DEGREE = "M6 14A7 8 0 0 1 20 14A7 8 0 0 1 6 14"
SHAPES = {
    "0": (36, "M6 18A12 12 0 0 1 30 18V82A12 12 0 0 1 6 82Z"),
    "1": (26, "M5 24Q15 19 17 5V95"),
    "2": (36, "M6 30V18A12 12 0 0 1 30 18V28C30 50 6 66 6 94H31"),
    "3": (36, "M6 28V18A12 12 0 0 1 30 18V36Q30 47 17 48Q30 49 30 61V82A12 12 0 0 1 6 82V72"),
    "4": (38, "M27 95V7L5 70H35"),
    "5": (36, "M29 6H9V48C13 40 30 40 30 55V82A12 12 0 0 1 6 82V73"),
    "6": (36, SIX),
    "7": (34, "M4 6H29C22 40 15 62 14 95"),
    "8": (36, "M7 18A11 12 0 0 1 29 18V36A11 11 0 0 1 7 36ZM6 60A12 12 0 0 1 30 60V82A12 12 0 0 1 6 82Z"),
    "9": (36, SIX),
    " ": (14, ""),
    ":": (16, "M8 26V38M8 70V82"),
    ".": (14, "M7 84V95"),
    "-": (26, "M4 54H22"),
    "%": (68, "M6 16A8 10 0 0 1 22 16V34A8 10 0 0 1 6 34ZM46 66A8 10 0 0 1 62 66V84A8 10 0 0 1 46 84ZM50 6L18 94"),
    "k": (34, "M6 6V95M29 40L7 70M14 61L31 95"),
    "m": (56, "M6 95V38M6 52A11 13 0 0 1 28 52V95M28 52A11 13 0 0 1 50 52V95"),
    "i": (12, "M6 40V95M6 18V22"),
    "b": (36, "M6 6V95M6 52A12 12 0 0 1 30 52V82A12 12 0 0 1 6 82"),
    "a": (36, "M7 50A11 12 0 0 1 29 50V95M29 64H18Q6 64 6 76V82A11 12 0 0 0 29 82"),
    "r": (26, "M6 95V38M6 56Q8 40 24 40"),
    "\u2103": (60, DEGREE + "M54 28V18A12 12 0 0 0 30 18V82A12 12 0 0 0 54 82V72"),
    "\u2109": (58, DEGREE + "M54 6H31V95M31 49H49"),
}
CAR_SIGNS = {chr(sign.encode()[-1]): sign for sign in "\u2103\u2109"}


def advance(sign, height):
    return round((SHAPES[sign][0] + GAP) * height / HEIGHT)


def written(text, middle, height, colour, turned=0, thickness=11):
    """The text around its middle, turned with the dial."""
    scale = height / HEIGHT
    width = sum(SHAPES[sign][0] + GAP for sign in text) - GAP
    left, lines = 0, ""
    for sign in text:
        path = f'<path d="{SHAPES[sign][1]}"/>'
        lines += f'<g transform="translate({left} 0)">{TURNED_SIX.format(path) if sign == "9" else path}</g>'
        left += SHAPES[sign][0] + GAP
    x, y = middle
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({turned:.1f}) scale({scale:.4f}) translate({-width / 2} {-HEIGHT / 2})" fill="none" '
            f'stroke="{colour}" stroke-width="{thickness}" stroke-linejoin="round">{lines}</g>')
