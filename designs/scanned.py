"""Letters as a picture tube writes them: dots on a grid five wide and seven high, joined along every line of the beam, as on the screens of early computers."""
from drawing import rect

WIDE, HIGH, STEP = 5, 7, 6
DOTS = {letter: rows.split() for letter, rows in {
    "0": "01110 10001 10001 10001 10001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "11110 00001 00001 01110 10000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "10001 10001 10001 11111 00001 00001 00001", "5": "11111 10000 10000 11110 00001 00001 11110", "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00001 00010 00100 00100 00100",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110", "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110", "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10101 10011 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "W": "10001 10001 10001 10101 10101 11011 10001", "Y": "10001 10001 01010 00100 00100 00100 00100", "+": "00000 00100 00100 11111 00100 00100 00000",
    "-": "00000 00000 00000 11111 00000 00000 00000", "/": "00001 00001 00010 00100 01000 10000 10000", "%": "11001 11001 00010 00100 01000 10011 10011", ".": "00000 00000 00000 00000 00000 01100 01100",
    ":": "00000 01100 01100 00000 01100 01100 00000", "\u00b0": "01100 10010 01100 00000 00000 00000 00000", " ": "00000 " * 7}.items()}


def width_of(text, height, narrower=1):
    return (len(text) * STEP - STEP + WIDE) * height / HIGH * narrower


def scanned(text, at, height, colour, anchor="middle", narrower=1):
    """Large letters show two lines of the beam in every row."""
    text = str(text).replace("\u2212", "-")
    dot, across = height / HIGH, height / HIGH * narrower
    left = at[0] - {"middle": .5, "start": 0, "end": 1}[anchor] * width_of(text, height, narrower)
    lines = 2 if height > 30 else 1
    thick = dot / lines
    drawn = ""
    for number, letter in enumerate(text):
        for row, dots in enumerate(DOTS[letter]):
            for first, last in runs(dots):
                x, wide = left + (number * STEP + first) * across, (last - first) * across
                drawn += "".join(rect(round(x, 2), round(at[1] - height / 2 + row * dot + line * thick, 2), round(wide, 2), round(thick * .80, 2), fill=colour, rx=round(thick * .3, 2)) for line in range(lines))
    return drawn


def runs(dots):
    """Neighbouring dots as (first, one after the last)."""
    edges = [at for at in range(len(dots) + 1) if (dots[at - 1:at] or "0") != (dots[at:at + 1] or "0")]
    return zip(edges[::2], edges[1::2])
