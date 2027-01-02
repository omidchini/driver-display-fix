"""Builds the diodes look, after a British luxury car of 1976, into build/diodes/ui: a wedge of smoked glass on cream leather, black until red diodes shine through it. White takes the part red has elsewhere."""
import sys

from assembly import FULL, PANEL, Wheels
from bench import MOST_SPEED, LitBench, door_places
from drawing import circle, icon, path, rect, shining
from drawn_look import Bars, Layout
from forge import kind
from round_window import Number, Scene
from segments import DIGIT, digit, dots
from too_fast import LIMIT_LINES, inked
from vintage_pictures import point

WHEELS = Wheels("diodes", {"speed": (78, 138), "panel_speed": (56, 98), "value": (31, 56), "small": (20, 36), "panel_value": (22, 40), "limit": (18, 35), "panel_limit": (14, 28)},
                {"SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36), "Clock": (2, "colon", .46)}, fades=True)
RED, WHITE, SWEEP, STEPS, GHOST = "#ff2a1e", "#fff4ea", 125, 7, .05
# What warns is a white sign on a red field. The gear is orange, so that it is not taken for a warning.
ON_RED, ORANGE = ("belt", "brake", "battery", "tire", "flat", "snow", "cup"), "#ff8420"
THEMES = {
    "Day": dict(main=RED, dark="#3a0d0a", label="#ece6da", quiet="#7d554d", lamp_off="#7a726a", hide="#c9a877", sign_paper="#0d0a0a", sign_ink="#fff4ea", ink="#ece6da", paper="#0d0a0a", paper_glows=0, shines=False),
    "Night": dict(main="#f02a1e", dark="#300a08", label="#cfc7b8", quiet="#6b4841", lamp_off="#675f58", hide="#8f7650", sign_paper="#0d0a0a", sign_ink="#efe3d6", ink="#cfc7b8", paper="#0d0a0a", paper_glows=0, shines=True),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
RINGS = {"full": ((800, 264), 192, 6.2), "panel": ((288, 190), 152, 4.9)}
GLASS = {"full": [(82, 30), (1518, 30), (1552, 466), (48, 466)], "panel": [(22, 12), (554, 12), (566, 470), (10, 470)]}
# The rows of bars, as the left edge, the middle and the height of each, and how far it is from one to the next.
BARS = {"full": {"PowerBar": (308, 116, 36, 11.5), "BatteryBar": (308, 226, 36, 11.5 * 16 / 15), "TemperatureBar": (1302, 116, 36, 11.5)},
        "panel": {"PowerBar": (130, 361, 26, 7.6), "BatteryBar": (420, 361, 26, 7.6 * 16 / 15)}}
SCALES = {"PowerBar": ("80", "0", "80"), "BatteryBar": ("0", "50", "100"), "TemperatureBar": ("\u221240", "0", "40")}
READY = (308, 304, 184, 52)


class Diodes(LitBench):
    name, title, fonts, themes, wheels = "diodes", "RED GLASS", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, label_size = "main", 15
    front, quiet, mark, behind_chosen, sidebar_board = "#2b1d10", "#54402a", "#c21a10", "#00000022", "hide"
    sidebar_trim, tile_view = "trim", (520, 40, 560)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 258), "speed"), SpeedLimit=((800, 404), "limit"), PowerCounter=((158, 120), "value"), Battery=((158, 230), "value"), RangeCounter=((158, 340), "value"), Odometer=((182, 430), "small"), Outside=((1142, 120), "value"), Clock=((1164, 340), "value"), TripCounter=((1149, 430), "small")),
                  {name: (first + at * 64, 532) for first, names in ((346, LOW), (1062, HIGH)) for at, name in enumerate(names)}, 23, {"left": (560, 92), "right": (1040, 92)}, 40, (764, 368, 72, 72), (640, 505, 80, 54), ((1290, 230), 100), (1394, 334), gear_sign=READY,
                  warnings={"snow": (218, 532), "battery": (282, 532), "cup": (1318, 532), "tire": (1382, 532)}, warning_radius=23)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 184), "panel_speed"), SpeedLimit=((288, 290), "panel_limit"), PowerCounter=((66, 361), "panel_value"), Battery=((360, 361), "panel_value"), Outside=((72, 58), "panel_value"), RangeCounter=((488, 58), "panel_value"), TripCounter=((290, 436), "small")),
                   {name: (288 + side * (33 + at * 66), 513) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 18, {"left": (64, 276), "right": (512, 276)}, 32, (259, 261, 58, 58), (176, 543, 56, 38), ((468, 430), 70), (106, 430),
                   warnings={"snow": (58, 564), "battery": (110, 564), "cup": (466, 564), "tire": (518, 564)}, warning_radius=18)

    def materials(self, theme):
        return {"hide": kind(theme["hide"], 0, .5, .25, more="m.colour*=.86+.28*cloud(p.xy*.03);"), "trim": kind("#d9dbdd", 1, .16), "smoked": kind("#0d0a0a", 0, .14, .7), "brush": kind("#a7a9ab", 1, .30, grain=4, amount=.05)}

    def forged(self, theme, layout):
        full = layout.name == "full"
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("hide", "noise(q*.5)*.6+cloud(q*.05)*1.6")
        if full:
            s.seam((14, 12, 1572, 576), 40)
        glass, edge = GLASS[layout.name], 11 if full else 7
        middle = layout.size[0] / 2
        wider = [(x + (edge if x > middle else -edge), y + (edge if y > 100 else -edge)) for x, y in glass]
        s.poly(wider, 0, 22, "trim", 18, 5)
        s.poly(glass, 0, 24, "smoked", 14, 2)
        self.touch_keys(s, layout, full)
        s.over += self.darkness(glass) + self.ring(theme, layout) + self.rows(theme, layout, full)
        return s

    def darkness(self, glass):
        """Keeps the glass black by day, when it would mirror the sky."""
        corners = "L".join(f"{x} {y}" for x, y in glass)
        return path(f"M{corners}Z", fill="#0b0707", stroke="#0b0707", stroke_width=6, stroke_linejoin="round", opacity=.72)

    def touch_keys(self, s, layout, full):
        """Round keys without any travel, on a bar of brushed metal."""
        x, y, w, h, corner = (160, 486, 1280, 92, 46) if full else (12, 481, 552, 112, 28)
        s.box(x, y, w, h, 0, 18, "trim", corner, 5)
        s.box(x + 7, y + 7, w - 14, h - 14, 0, 20, "brush", corner - 7, 2)
        for u, v in (layout.lamps | layout.warnings).values():
            s.disc(u, v, layout.lamp_radius + 5, 0, 22, "trim", 2)
            s.disc(u, v, layout.lamp_radius + 2, 0, 23, "smoked", 1)
        left, top, wide, high = layout.gears
        s.box(left - 16, top - 3, 4 * wide + 32, high + 6, 0, 22, "trim", high / 2 + 3, 3)
        s.box(left - 12, top + 1, 4 * wide + 24, high - 2, 0, 23, "smoked", high / 2 - 1, 1)

    def angle(self, speed):
        return -SWEEP + 2 * SWEEP * speed / MOST_SPEED

    def diode(self, layout, speed):
        """Where the diode for a speed sits, and how large it is. Every fourth is larger."""
        at, r, size = RINGS[layout.name]
        return point(at, r, self.angle(speed)), size * (1.25 if speed % 20 == 0 else 1)

    def ring(self, theme, layout):
        at, r, size = RINGS[layout.name]
        full = layout.name == "full"
        drawn = "".join(circle(round(x, 1), round(y, 1), round(dot, 2), fill=theme["dark"]) for (x, y), dot in (self.diode(layout, speed) for speed in range(0, MOST_SPEED + 1, 5)))
        return drawn + "".join(self.write(speed, point(at, r - (35 if full else 27), self.angle(speed)), 20 if full else 16, theme["label"]) for speed in range(0, MOST_SPEED + 1, 20))

    def bar(self, layout, name, at):
        left, middle, high, step = BARS[layout.name][name]
        x, wide = left + at * step, step * .62
        return round(x), middle - high // 2, round(x + wide) - round(x), high

    def rows(self, theme, layout, full):
        found = ""
        for name, (left, middle, high, step) in BARS[layout.name].items():
            count = 15 if name == "BatteryBar" else 16
            found += "".join(rect(*self.bar(layout, name, at), fill=theme["dark"], rx=2) for at in range(count))
            found += "".join(self.write(text, (left + share * (count * step - step * .38), middle + high / 2 + (14 if full else 11)), 14 if full else 12, theme["label"]) for share, text in zip((0, .5, 1), SCALES[name]))
        units = {"PowerCounter": ("power", "kW"), "Battery": ("battery", "%"), "RangeCounter": ("range", "km"), "Odometer": ("total", "km"), "Outside": ("outside", "\u00b0C"), "Clock": ("time", ""), "TripCounter": ("trip", "km")}
        for name, (text, unit) in units.items():
            if name not in layout.counters:
                continue
            x, y, w, h = layout.counters[name][1]
            small = name in ("Odometer", "TripCounter")
            if small and full:
                found += self.write(f"{text} {unit}", (x + w + 12, y + h - 12), 15, theme["label"], anchor="start")
                continue
            size = 15 if full else 12.5
            found += self.label(text, (x + 3, y - (9 if full else 8)), theme["label"], size - 1).replace('text-anchor="middle"', 'text-anchor="start"') if not small else self.label(f"{text} {unit}", (x + w / 2, y - 8), theme["label"], size - 1)
            if unit and not small:
                found += self.write(unit, (x + w + 4, y + h - size * .9), size, theme["label"], anchor="start")
        x, y, w, h = layout.counters["Speed"][1]
        return found + self.write("km/h", (x + w / 2, y + h + (19 if full else 14)), 16 if full else 13, theme["label"])

    def number(self, sign, width, height, theme, face):
        return self.write(sign, (0, height * .03), height * .98, theme["sign_ink"], 600, 88) if face == "sign" else digit(sign, height * DIGIT, theme["main"], GHOST)

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["main"])

    def warned(self, number, box, colour):
        """Everything here is red, so a number that warns turns white."""
        return inked(number, box, WHITE)

    def lamp(self, name, radius, theme, on):
        if on and name in ON_RED:
            return shining(circle(0, 0, radius * .86, fill=ORANGE if name == "tire" else RED)) + icon(name, (0, 0), radius * 1.15, WHITE, 3.6)
        return super().lamp(name, radius, theme, on)

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width / 2 - 5, fill="none", stroke=theme["main"], stroke_width=round(width * .085, 1), opacity=1 if known else .22)
        return shining(ring) if known else ring

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 1), height * .74, ORANGE if chosen else theme["quiet"], 700, 100)
        return shining(drawn) if chosen else drawn

    def gear_sign(self, text, width, height, theme, colour):
        return shining(self.write(text, (0, 2), 34, colour, 700, 100))

    def bars(self, layout, theme):
        """Every speed has its diode. A white one stands where the car is too fast, and two rows of white ones close in on the numbers once it is."""
        found, drawn, places = {}, {}, []
        for speed in range(5, MOST_SPEED + 1, 5):
            (x, y), dot = self.diode(layout, speed)
            half = round(dot + 5)
            places.append(((round(x) - half, round(y) - half, 2 * half, 2 * half), f"speed_{speed}"))
            drawn[f"speed_{speed}"] = shining(circle(round(half + x - round(x), 2), round(half + y - round(y), 2), round(dot, 2), fill=theme["main"]))
        found["SpeedBar"] = Bars(places, drawn)
        lines, drawn = [], {}
        for value in LIMIT_LINES:
            (x, y), dot = self.diode(layout, value)
            half = round(dot * 1.4 + 6)
            lines.append(((round(x) - half, round(y) - half, 2 * half, 2 * half), f"limit_{value}"))
            drawn[f"limit_{value}"] = shining(circle(round(half + x - round(x), 2), round(half + y - round(y), 2), round(dot * 1.35, 2), fill=WHITE))
        found["LimitLine"] = Bars(lines, drawn)
        for name in BARS[layout.name]:
            boxes = [self.bar(layout, name, at) for at in range(15 if name == "BatteryBar" else 16)]
            pictures = [f"{name}_{box[2]}" for box in boxes]
            found[name] = Bars(list(zip(boxes, pictures)), {picture: rect(0, 0, *box[2:], fill=theme["main"], rx=2) for picture, box in zip(pictures, boxes)})
            warns, count = {"BatteryBar": ("LowBatteryBar", 3), "TemperatureBar": ("FrostBar", 9)}.get(name, ("", 0))
            if warns:
                found[warns] = Bars([(box, f"white_{picture}") for box, picture in zip(boxes[:count], pictures)], {f"white_{picture}": rect(0, 0, *box[2:], fill=WHITE, rx=2) for picture, box in zip(pictures[:count], boxes)})
        x, y, w, h = layout.counters["Speed"][1]
        dot, step = (3.4, 17) if layout.name == "full" else (2.6, 13)
        across = round(w / step)
        edge = 8
        spots = [(edge + w * at / across, v) for at in range(1, across) for v in (edge, edge + h)]
        found["TooFastSign"] = Bars([((x - edge, y - edge, w + 2 * edge, h + 2 * edge), "too_fast")], {"too_fast": shining("".join(circle(round(u, 1), round(v, 1), dot, fill=WHITE) for u, v in spots))})
        return found

    def scene_for(self, layout, theme):
        full, k = layout.name == "full", layout.window[1] / 100
        places = door_places(*((62, 38) if full else (46 / k, 31 / k)))
        size = 27 if full else 22 / k
        wide, high = (56, 32) if full else (41 / k, 26 / k)
        signs = dict(zip(places, ("FL", "F", "FR", "RL", "T", "RR")))
        sign = lambda name, colour: self.write(signs[name], (places[name][0], places[name][1] + 1), size, colour, 700, 100)
        across = (lambda step: 20 + step * 27) if full else (lambda step: (step - 3) * 24 / k)
        dot = lambda step, colour: circle(round(across(step), 1), -4 if full else 0, 8.6 if full else 7.4 / k, fill=colour)
        behind = "".join(dot(step, theme["dark"]) for step in range(STEPS)) + (self.label("gap ahead", (-191, -47), theme["label"], 14).replace('text-anchor="middle"', 'text-anchor="start"') if full else self.label("gap ahead", (0, -24 / k), theme["label"], 11.5 / k))
        wheel = WHEELS.sizes["value"]
        number = Number((-178, 0), wheel, lambda sign_: digit(sign_, wheel[1] * DIGIT, theme["main"], GHOST), True) if full else None
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["quiet"]) for name in places), {name: shining(rect(places[name][0] - wide / 2, places[name][1] - high / 2, wide, high, fill=RED, rx=high * .14)) + sign(name, WHITE) for name in places}, [shining(dot(step, theme["main"])) for step in range(STEPS)], number=number,
                     area=(-200, -58, 404, 98) if full else (-92 / k, -33 / k, 184 / k, 52 / k), doors_area=(-92, -40, 184, 80) if full else (-76 / k, -34 / k, 152 / k, 68 / k))


if __name__ == "__main__":
    Diodes().main(*sys.argv[1:])
