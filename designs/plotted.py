"""Letters as a pen plotter draws them: straight lines, all equally wide, as on the first screens in cockpits."""
from drawing import path

# Each letter on a grid four wide and six high, as strokes through corners: "0246" goes from (0, 2) to (4, 6).
WIDE, HIGH, STEP = 4, 6, 5.7
STROKES = {
    "A": "0602204246 0444", "B": "003041423303 334445360600", "C": "4130100105163645", "D": "00204244260600", "E": "40000646 0333", "F": "400006 0333", "G": "41301001051636454323",
    "H": "0006 4046 0343", "I": "1030 2026 1636", "J": "4045361605", "K": "0006 4003 0346", "L": "000646", "M": "0600224046", "N": "06004640", "O": "103041453616050110",
    "P": "06003041423303", "R": "06003041423303 2346", "S": "413010010213334445361605", "T": "0040 2026", "U": "000516364540", "V": "002640", "W": "0016223640", "X": "0046 4006",
    "Y": "002340 2326", "Z": "00400646", "0": "103041453616050110", "1": "112026 1636", "2": "01103041420646", "3": "004022324345361605", "4": "36300444", "5": "400002324345361605",
    "6": "4130100105163645443303", "7": "004016", "8": "103041423313020110 1304051636454433", "9": "4313020110304145361605", ":": "2122 2425", ".": "2526", "+": "2125 0343", "-": "0343",
    "%": "4006 0010110100 36464535", "/": "0640",
}


def plotted(text, at, height, colour, weight=0, anchor="middle"):
    text = str(text).replace("\u2212", "-")
    unit = height / HIGH
    whole = (len(text) * STEP - STEP + WIDE) * unit
    left = at[0] - {"middle": whole / 2, "start": 0, "end": whole}[anchor]
    strokes = ("M" + "L".join(f"{left + (number * STEP + int(x)) * unit:.1f} {at[1] + (int(y) - HIGH / 2) * unit:.1f}" for x, y in zip(stroke[::2], stroke[1::2])) for number, letter in enumerate(text) for stroke in STROKES.get(letter, "").split())
    return path("".join(strokes), fill="none", stroke=colour, stroke_width=weight or round(height * .10, 2), stroke_linecap="round", stroke_linejoin="round")
