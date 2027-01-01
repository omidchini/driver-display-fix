"""Builds the control look, after the control rooms of old power stations, into build/control/ui: pale green panels whose one lit diagram leads from the battery over the gears to the wheels."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import AMBER, CHARGES, DEGREES, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, door_places, numbered
from drawing import circle, path, rect, shining
from drawn_look import Bars, Column, Layout
from forge import hand, kind
from number_drums import drum_behind, turned_away
from round_window import Number, Scene, Strip
from vintage_pictures import point

WHEELS = Wheels("control", {"speed": (35, 56), "panel_speed": (28, 45), "value": (22, 36), "small": (19, 30), "panel_small": (15, 25), "total": (18, 28), "clock": (25, 40), "panel": (18, 29), "limit": (28, 52), "panel_limit": (21, 39)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .42)})
LIVE, CHARGING, SAFE = "#ffc45e", "#4fe07a", "#4fe07a"
MOST_RANGE, CELLS, STEPS = 600, 15, 7
RANGES = [(value / MOST_RANGE, value) for value in range(0, MOST_RANGE + 1, 200)]
GAPS = [(step / (STEPS - 1), step + 1) for step in range(STEPS)]
DOOR_KEY, DOOR_STEP = 38, 46
THEMES = {
    "Day": dict(paper="#f3f1e4", ink="#15191a", label="#1d2c25", digit="#f6edd8", digit_tenth="#8a1d10", drum="#26262a", drum_tenth="#f6ecd0", sign_paper="#f3f1e4", sign_ink="#15191a", quiet="#8fa097", lamp_off="#62676c", duct="#3b4a42", paper_glows=0, shines=False),
    "Night": dict(paper="#e9d6a4", ink="#15130c", label="#d9e8c9", digit="#ffe2a6", digit_tenth="#8a1d10", drum="#1d1c1a", drum_tenth="#e9d6a4", sign_paper="#c9b27c", sign_ink="#15130c", quiet="#8a9a8e", lamp_off="#62676c", duct="#2c3a33", paper_glows=.42, shines=True),
}


@dataclass
class Meter:
    """An edgewise meter: the window, and how far the mark keeps away from both ends. A wide one runs from left to right."""
    title: str
    box: tuple
    marks: list
    minor: int
    size: int = 17
    margin: int = 12

    def lies(self):
        return self.box[2] > self.box[3]

    def way(self):
        return max(self.box[2:]) - 2 * self.margin

    def at(self, share):
        left, top, width, height = self.box
        return left + self.margin + share * self.way() if self.lies() else top + height - self.margin - share * self.way()

    def strip(self):
        """The mark stands once on a strip that is longer than the window by the way it runs: in a tall one at its foot, in a lying one at its right end."""
        width, height = self.box[2:]
        if self.lies():
            x = width - self.margin
            return (width + self.way(), height), pointer(f"M{x} {height * .96:.1f}V{height * .58:.1f}", f"M{x - 6} {height}H{x + 6}L{x} {height * .60:.1f}Z")
        y = height - self.margin
        return (width, height + self.way()), pointer(f"M{width * .96:.1f} {y}H{width * .58:.1f}", f"M{width} {y - 7}V{y + 7}L{width * .56:.1f} {y}Z")


@dataclass
class Diagram:
    """Where the parts of the lit diagram stand: three dials and signs above, and the line below. Boxes are left, top, width and height."""
    speed: Dial
    power: Dial
    limit: tuple
    limit_radius: int
    signs: tuple
    switch: tuple
    cells: tuple
    wheel: tuple
    wheel_radius: int
    line: int
    # Each piece of the line from left to right, and the arrows on it.
    pieces: tuple
    arrows: tuple
    arrow: float
    # The taps to the power and to the limit stand here, and run from and to these heights.
    taps: tuple
    tap: tuple
    rim: int
    wide: int


def pointer(shadow, shape):
    return path(shadow, fill="none", stroke="#000", stroke_width=7, opacity=".28", transform="translate(2 3)") + path(shape, fill="#d0281a", stroke="#7d130a", stroke_width=.8)


DIAGRAMS = {
    "full": Diagram(Dial((800, 212), 172, SPEEDS, 48, title=("km/h", -.34)), Dial((500, 200), 88, POWERS, 32, size=17, written_at=.68, title=("kW", -.26)), (1100, 200), 75, (440, 336, 120, 84), (1040, 336, 120, 84), (350, 446, 114, 108), (1190, 500), 50, 500,
                    ((478, 690), (910, 1124)), ((534, 586, 638), (954, 1006, 1058)), 1.0, (500, 1100), (306, 494), 15, 6),
    "panel": Diagram(Dial((288, 168), 138, SPEEDS, 48, title=("km/h", -.36)), Dial((82, 138), 58, [(0, ""), POWERS[2], POWERS[4], POWERS[6], (1, "")], 16, size=15, written_at=.60), (494, 138), 54, (30, 224, 104, 62), (442, 224, 104, 62), (40, 314, 84, 76), (494, 352), 32, 352,
                     ((134, 196), (380, 456)), ((154, 178), (400, 424)), .72, (82, 494), (210, 312), 11, 5),
}
METERS = {
    "full": {"BatteryColumn": Meter("BATTERY", (1476, 74, 64, 250), CHARGES, 20), "RangeColumn": Meter("RANGE", (1338, 74, 64, 250), RANGES, 24), "TemperatureColumn": Meter("OUTSIDE", (198, 74, 64, 250), DEGREES, 12), "gap": Meter("GAP AHEAD", (60, 74, 64, 250), GAPS, 6)},
    "panel": {"gap": Meter("GAP AHEAD", (404, 469, 148, 58), GAPS, 6, 16)},
}
UNITS = {"RangeCounter": "km", "Battery": "%", "Outside": "\u00b0C"}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class Control(Bench):
    name, title, fonts, themes, wheels = "control", "CONTROL ROOM", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 temperature -20 40 1 range 0 {MOST_RANGE} 1"
    front, quiet, mark, behind_chosen = "#15231c", "#22342b", "#b5301a", "#10201830"
    tile_view, sidebar_trim = (436, 30, 728), "trim"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 302), "speed"), PowerCounter=((500, 250), "small"), SpeedLimit=((1100, 201), "limit"), Outside=((230, 368), "value"), RangeCounter=((1370, 368), "value"), Battery=((1508, 368), "value"), Odometer=((654, 428), "total"), TripCounter=((946, 428), "total"), Clock=((230, 487), "clock")),
                  {name: (1367 + 48 * at, y) for names, y in ((LOW, 462), (HIGH, 512)) for at, name in enumerate(names)}, 19, {"left": (372, 62), "right": (1228, 62)}, 23, (1025, 125, 150, 150), (696, 473, 52, 54), ((92, 200), 100), (92, 487),
                  {"SpeedNeedle": ((800, 212), -130), "PowerNeedle": ((500, 200), -130)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 244), "panel_speed"), PowerCounter=((82, 172), "panel_small"), SpeedLimit=((494, 139), "panel_limit"), Battery=((74, 411), "panel"), TripCounter=((288, 425), "panel"), RangeCounter=((486, 411), "panel"), Outside=((288, 492), "panel")),
                   {name: (288 + round((at - 3.5) * 54), 564) for at, name in enumerate(LOW + HIGH)}, 17, {"left": (36, 36), "right": (540, 36)}, 17, (440, 84, 108, 108), (204, 330, 42, 44), ((478, 498), 100), (98, 497),
                   {"SpeedNeedle": ((288, 168), -130), "PowerNeedle": ((82, 138), -130)})

    def materials(self, theme):
        return {"panel": kind("#a9c2ae", 0, .34, .45, painted=True), "lid": kind("#17191a", 0, .3, .5), "trim": kind("#c9ccce", 1, .28, grain=3, amount=.05), "duct": kind("#14201a", 0, .5, .2, painted=True)}

    def forged(self, theme, layout):
        full, d, label = layout.name == "full", DIAGRAMS[layout.name], theme["label"]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.45, 1.2))
        s.board("panel")
        if full:
            for x in (322, 1278):
                s.box(x - 3, -10, 6, 620, -6, 4, "trim", 1, 1)
        for x in (18, 304, 340, 1260, 1296, 1582) if full else (14, 562):
            for y in (18, 582) if full else (586,):
                s.screw(x, y, 6 if full else 4.5, 0, "trim", (x + y) % 180)
        self.line(s, d)
        s.sink(d.speed, theme, self.write, "lid", d.rim, 18)
        s.sink(d.power, theme, self.write, "lid", d.rim - 3, 18)
        x, y = d.limit
        s.disc(x, y, d.power.radius + d.rim - 3, -10, 18, "lid", 4)
        s.disc(x, y, d.power.radius - 2, -10, 20, "cell", 1)
        s.parts.append(("limit", "circle", (x, y, d.power.radius + d.rim - 3)))
        for box in (d.signs, d.switch):
            self.housing(s, box)
        self.battery_and_wheels(s, d)
        left, top, step, high = layout.gears
        s.box(left - 6, top - 9, 4 * step + 12, high + 18, 0, 14, "lid", 9, 3)
        for at in range(4):
            s.key(left + (at + .5) * step, top + high / 2, step - 6, high, "lid", 18)
        for meter in METERS[layout.name].values():
            self.meter(s, meter, theme)
        self.counter_windows(s, layout, "lid")
        self.lamp_holes(s, layout, "lid", 5 if full else 4)
        for across, down in self.door_places(layout).values():
            s.key(layout.doors[0] + across, layout.doors[1] + down, DOOR_KEY, DOOR_KEY, "lid", 8)
        if full:
            x, y = self.gap_number()
            s.drum_window((x - 11, y - 18, 22, 36), "lid")
            s.over += self.label("STEPS", (x, y + 35), label, 13)
        for name, at in self.titles(layout):
            s.over += self.label(name, at, label)
        return s

    def line(self, s, d):
        """The dark duct the energy runs in, with arrows that wait for it, and the tap to the limit, which shines while the car is slow enough."""
        w = d.wide
        for x, y, wide, high in ((d.pieces[0][0], d.line, d.pieces[1][1] - d.pieces[0][0], 0), *((x, d.tap[0], 0, d.tap[1] - d.tap[0]) for x in d.taps), *self.joints(d)):
            s.box(x - w - 1, y - w - 1, wide + 2 * w + 2, high + 2 * w + 2, -4, 5, "duct", w + 1, 2)
        s.print(self.energy(d, "#33423a") + "".join(self.arrows(d, number, "#33423a") for number in range(len(d.arrows[0]))))
        s.over += shining(rect(d.taps[1] - w / 3, d.tap[0], w * .67, d.tap[1] - d.tap[0], fill=SAFE, opacity=".8"))
        x, y, wide, high = d.switch
        s.over += f'<g transform="translate({x} {y})">{self.switch(wide, high, closed=True)}</g>'
        for (x, y, wide, high), (text, _) in zip(self.sign_boxes(d), self.SIGNS):
            s.over += rect(x, y, wide, high, fill="#1c2620", rx=4) + self.write(text, (x + wide / 2, y + high / 2 + 1), high * .56, "#55705b", 700, 90)

    def joints(self, d):
        """The short ducts from the dial of the speed to its neighbours, from rim to rim."""
        (middle, _), y, far, near = d.speed.at, d.power.at[1], d.speed.radius + d.rim, d.power.radius + d.rim - 3
        for first, last in ((d.power.at[0] + near, middle - far), (middle + far, d.limit[0] - near)):
            if last > first:
                yield first, y, last - first, 0

    SIGNS = ("DRIVING", AMBER), ("CHARGING", CHARGING)

    def sign_boxes(self, d):
        x, y, wide, high = d.signs
        each = (high - 20) / 2
        return [(x + 10, y + 8 + row * (each + 4), wide - 20, each) for row in (0, 1)]

    def housing(self, s, box):
        x, y, w, h = box
        s.parts.append((f"box at {x}", "box", box))
        s.box(x, y, w, h, 0, 14, "lid", 8, 3)
        s.box(x + 6, y + 6, w - 12, h - 12, 0, 15, "cell", 5, 1)

    def battery_and_wheels(self, s, d):
        x, y, w, h = d.cells
        s.parts.append(("battery", "box", d.cells))
        s.box(x, y, w, h, 0, 12, "lid", 9, 3)
        s.box(x + 7, y + 7, w - 14, h - 14, 0, 13, "cell", 5, 1)
        s.box(x + w, d.line - 15, 9, 30, 0, 12, "lid", 3, 2)
        for cx, cy, cw, ch in self.cells(d):
            s.over += rect(cx, cy, cw, ch, fill="#1b2f22", rx=1)
        (x, y), r = d.wheel, d.wheel_radius
        s.parts.append(("wheel", "circle", (x, y, r + 11)))
        s.disc(x, y, r + 11, 0, 14, "lid", 5)
        s.disc(x, y, r, 0, 15, "cell", 1)
        s.over += self.wheel_sign(d, "#4a5650")

    def cells(self, d):
        x, y, w, h = d.cells
        step = (w - 24) / CELLS
        return [(round(x + 12 + at * step), y + 15, round(step) - 1, h - 30) for at in range(CELLS)]

    def wheel_sign(self, d, colour):
        r = d.wheel_radius
        return circle(*d.wheel, r * .80, fill="none", stroke=colour, stroke_width=r * .14) + circle(*d.wheel, r * .18, fill=colour) + "".join(path("M{} {}L{:.1f} {:.1f}".format(*d.wheel, *point(d.wheel, r * .78, turned)), stroke=colour, stroke_width=r * .08) for turned in range(0, 360, 72))

    def energy(self, d, colour):
        """What runs from the battery to the wheels, and up to the dial of the power. The sign in between stays free."""
        w = d.wide
        drawn = "".join(rect(first, d.line - w / 2, last - first, w, fill=colour, rx=w / 2) for first, last in d.pieces)
        return drawn + "".join(rect(d.taps[0] - w / 3, first, w * .67, last - first, fill=colour) for first, last in ((d.tap[0], d.signs[1]), (d.signs[1] + d.signs[3], d.tap[1])))

    def arrows(self, d, number, colour, back=False):
        """One arrow on either side of the gears. They point to the battery while it is charged."""
        rows = [row[::-1] if back else row for row in d.arrows]
        way = -1 if back else 1
        return "".join(path("M-11 -14L12 0L-11 14Z", fill=colour, transform=f"translate({row[number]} {d.line}) scale({way * d.arrow:.2f} {d.arrow:.2f})") for row in rows)

    def switch(self, wide, high, closed):
        """A knife switch as it is drawn in a diagram: closed in green, and open in red once the car is too fast."""
        x, top, foot = wide / 2, high * .26, high * .74
        k, colour = high / 84, SAFE if closed else "#ff3a26"
        blade = f"M{x} {foot}V{top}" if closed else f"M{x} {foot}L{x + 30 * k:.1f} {top + 8 * k:.1f}"
        drawn = path(f"M{x} 8V{top}M{x} {foot}V{high - 8}{blade}", fill="none", stroke=colour, stroke_width=round(7 * k, 1), stroke_linecap="round") + "".join(circle(x, y, 7.5 * k, fill=colour) for y in (top, foot))
        return rect(6, 6, wide - 12, high - 12, fill="#0b0c0e", rx=5) + shining(drawn)

    def meter(self, s, meter, theme):
        x, y, w, h = meter.box
        ink, lies = theme["ink"], meter.lies()
        s.slot(meter.box, "lid", 11 if not lies else 8, 15, 5, "paper", 16)
        s.lit_paper(rect(x - 1, y - 1, w + 2, h + 2, fill=theme["paper"]), theme)
        drawn = ""
        for at in range(meter.minor + 1):
            place = meter.at(at / meter.minor)
            drawn += rect(place - .7, y + h * .74, 1.5, h * .16, fill=ink) if lies else rect(x + w * .74, place - .7, w * .19, 1.5, fill=ink)
        for share, text in meter.marks:
            place = meter.at(share)
            drawn += rect(place - 1.4, y + h * .64, 2.8, h * .26, fill=ink) if lies else rect(x + w * .63, place - 1.4, w * .30, 2.8, fill=ink)
            drawn += self.write(text, (place, y + h * .36) if lies else (x + w * .32, place), meter.size, ink)
        s.print(drawn, shines=True)
        s.over += self.label(meter.title, (x + w / 2, y - 32 if not lies else y - 23), theme["label"], 15 if not lies else self.label_size)

    def titles(self, layout):
        full, d = layout.name == "full", DIAGRAMS[layout.name]
        for name, text in UNITS.items():
            x, y, w, h = layout.counters[name][1]
            if full:
                yield text, (x + w / 2, y + h + 17)
            else:
                yield text, (x + w + 17, y + h / 2 + 1)
        x, y = layout.doors
        yield "DOORS", (x, y + 61 if full else y - 52)
        for name, text in (("Odometer", "TOTAL KM"), ("TripCounter", "TRIP KM"), ("Clock", "TIME")) if full else (("TripCounter", "TRIP KM"), ("Outside", "OUTSIDE")):
            bx, by, bw, bh = layout.counters[name][1]
            yield text, (bx + bw / 2, by - 13)
        if full:
            yield "BATTERY", (d.cells[0] + d.cells[2] / 2, 574)
            yield "WHEELS", (d.wheel[0], 574)

    def columns(self, layout, theme):
        return {name: Column(meter.box, meter.strip()[0], meter.strip()[1]) for name, meter in METERS[layout.name].items() if name != "gap"}

    def bars(self, layout, theme):
        """The line shines amber while the car takes power and green while it gives it back, and the more power, the more arrows."""
        d = DIAGRAMS[layout.name]
        left, top = min(d.signs[0], d.cells[0]), d.tap[0]
        box = left, top, d.wheel[0] + d.wheel_radius + 4 - left, max(d.line + d.wheel_radius + 4, self.sign_boxes(d)[1][1] + 40) - top
        whole = lambda drawn: f'<g transform="translate({-left} {-top})">{shining(drawn)}</g>'
        rows, first = range(len(d.arrows[0])), d.arrows[0][0] - 20
        beside = first, d.line - 20, d.arrows[1][-1] + 20 - first, 40
        alone = lambda drawn: f'<g transform="translate({-beside[0]} {-beside[1]})">{shining(drawn)}</g>'
        pictures, driving, charging = {}, [], []
        for places, kind_, colour, back, sign in ((driving, "drive", LIVE, False, 0), (charging, "charge", CHARGING, True, 1)):
            (x, y, wide, high), (text, lit) = self.sign_boxes(d)[sign], self.SIGNS[sign]
            pictures[f"{kind_}1"] = whole(self.energy(d, colour) + self.arrows(d, 0, colour, back) + self.wheel_sign(d, colour)) + f'<g transform="translate({-left} {-top})">{shining(rect(x, y, wide, high, fill=lit, rx=4))}{self.write(text, (x + wide / 2, y + high / 2 + 1), high * .56, "#1a0c02", 700, 90)}</g>'
            places.append((box, f"{kind_}1"))
            for number in rows[1:]:
                pictures[f"{kind_}{number + 1}"] = alone(self.arrows(d, number, colour, back))
                places.append((beside, f"{kind_}{number + 1}"))
        x, y, wide, high = d.switch
        cells = [((cx - 3, cy - 3, cw + 6, ch + 6), "cell") for cx, cy, cw, ch in self.cells(d)]
        cell = shining(rect(3, 3, cells[0][0][2] - 6, cells[0][0][3] - 6, fill=CHARGING, rx=1))
        return {"PowerBar": numbered(charging[::-1] + driving, pictures, 16, 9 - len(charging)), "BatteryBar": Bars(cells, {"cell": cell}), "LimitLine": self.limit_marks(d.speed, 9 if layout.name == "full" else 8),
                "TooFastSign": Bars([(d.switch, "too_fast")], {"too_fast": self.switch(wide, high, closed=False)})}

    def gear(self, letter, width, height, theme, chosen):
        back = shining(rect(5 - width / 2, 2 - height / 2, width - 10, height - 4, fill=AMBER, rx=4)) if chosen else ""
        return back + self.write(letter, (0, 2), height * .62, "#1a0c02" if chosen else theme["quiet"], 700, 95)

    def hands(self, layout, theme):
        night, d = theme["shines"], DIAGRAMS[layout.name]
        one = lambda name, r, wide, hub: hand(f"control-{layout.name}-{name}-{night}", r * .88, wide, hub, self.light(theme), "#c8281a", "black", .9 if night else None, .17, .35)
        return {"SpeedNeedle": one("speed", d.speed.radius, d.speed.radius * .045, d.speed.radius * .11), "PowerNeedle": one("power", d.power.radius, d.power.radius * .06, d.power.radius * .12)}

    def door_places(self, layout):
        return door_places(DOOR_STEP, DOOR_STEP if layout.name == "full" else DOOR_STEP - 2)

    def gap_number(self):
        x, y, w, _ = METERS["full"]["gap"].box
        return x + w / 2, 368

    def scene_for(self, layout, theme):
        """The distance stands on a meter like all the others. Its window holds nothing but the mark and, on the wide screen, the number."""
        meter, (x, y) = METERS[layout.name]["gap"], layout.window[0]
        left, top, width, height = meter.box
        box = left - x, top - y, width, height
        size, drawn = meter.strip()
        strip = Strip(box, size, f'<g transform="translate({box[0]} {box[1]})">{drawn}</g>')
        car, doors = self.key_signs(self.door_places(layout), DOOR_KEY, DOOR_KEY, 19, theme["quiet"])
        doors_area = -70, -46, 140, 92
        if meter.lies():
            return Scene(self.shapes(theme), "", car, doors, strips={"DistancePulse": strip}, area=box, doors_area=doors_area)
        at = self.gap_number()
        wide, high = 22, 36
        number = Number((at[0] - x, at[1] - y), (wide, high), lambda sign: f'<g transform="translate({-wide / 2} {-high / 2})">{drum_behind(wide, high, theme["drum"])}</g>' + self.number(sign, wide, high, theme, ""), False, turned_away)
        return Scene(self.shapes(theme), "", car, doors, strips={"DistanceTape": strip}, number=number, area=(-36, -128, 72, 318), doors_area=doors_area)


if __name__ == "__main__":
    Control().main(*sys.argv[1:])
