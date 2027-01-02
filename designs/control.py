"""Builds the control look, after the control rooms of old power stations, into build/control/ui: riveted panels of dark green enamel whose one lit diagram leads from the battery over the gears to the wheels."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import AMBER, CHARGES, DEGREES, FREEZING, ICE, MOST_SPEED, POWERS, RED, SPEEDS, Bench, Dial, Meter, door_places, numbered
from drawing import circle, path, placed, rect, shining
from drawn_look import Bars, Column, Hand, Layout, moved
from forge import hand, kind
from number_drums import drum_behind, turned_away
from round_window import Number, Scene, Strip
from vintage_pictures import point

WHEELS = Wheels("control", {"speed": (42, 67), "panel_speed": (30, 48), "value": (22, 36), "small": (19, 30), "panel_small": (15, 25), "total": (18, 28), "clock": (25, 40), "panel": (18, 29), "limit": (28, 52), "panel_limit": (21, 39)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .42)})
LIVE, CHARGING, SAFE = "#ffc45e", "#4fe07a", "#4fe07a"
STATES = {"Ready": "#4fe07a", "Running": "#4fe07a", "Neutral": AMBER, "Reverse": "#fff0d2"}
# Enamel that was wiped for decades: cloudy, with faint runs downwards.
ENAMEL = "float w=cloud(p.xy*.012); m.colour*=.86+.28*w; m.rough+=.12*w; m.colour*=1.-.20*smoothstep(.52,.8,cloud(p.xy*vec2(.05,.012)+9.)); m.colour*=.96+.08*noise(p.xy*.9);"
MOST_RANGE, CELLS, STEPS = 600, 15, 7
RANGES = [(value / MOST_RANGE, value) for value in range(0, MOST_RANGE + 1, 200)]
GAPS = [(step / (STEPS - 1), step + 1) for step in range(STEPS)]
DOOR_KEY, DOOR_STEP = 38, 46
THEMES = {
    "Day": dict(paper="#f3f1e4", ink="#15191a", label="#eef0d8", digit="#f6edd8", digit_tenth="#8a1d10", drum="#26262a", drum_tenth="#f6ecd0", sign_paper="#f3f1e4", sign_ink="#15191a", quiet="#8fa097", lamp_off="#62676c", duct="#3b4a42", paper_glows=0, shines=False),
    "Night": dict(paper="#e9d6a4", ink="#15130c", label="#eef0d8", digit="#ffe2a6", digit_tenth="#8a1d10", drum="#1d1c1a", drum_tenth="#e9d6a4", sign_paper="#c9b27c", sign_ink="#15130c", quiet="#8a9a8e", lamp_off="#62676c", duct="#2c3a33", paper_glows=.42, shines=True),
}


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
    # The signs for the states: the middle of all, how many stand in a row, and each one's width and height.
    states: tuple


DIAGRAMS = {
    "full": Diagram(Dial((800, 212), 172, SPEEDS, 48, title=("km/h", -.34)), Dial((500, 200), 88, POWERS, 32, size=17, written_at=.71, title=("kW", -.26)), (1100, 200), 75, (440, 336, 120, 84), (1040, 336, 120, 84), (350, 446, 114, 108), (1190, 500), 50, 500,
                    ((478, 690), (910, 1124)), ((534, 586, 638), (954, 1006, 1058)), 1.0, (500, 1100), (306, 494), 15, 6, ((800, 569), 4, 76, 26)),
    "panel": Diagram(Dial((288, 148), 122, SPEEDS, 48, size=16, title=("km/h", -.36)), Dial((74, 126), 54, [(0, ""), POWERS[2], POWERS[4], POWERS[6], (1, "")], 16, size=15, written_at=.60), (502, 126), 50, (26, 200, 96, 56), (454, 200, 96, 56), (36, 284, 76, 72), (502, 320), 30, 320,
                     ((122, 198), (378, 456)), ((144, 172), (404, 432)), .72, (74, 502), (188, 280), 11, 5, ((288, 451), 2, 66, 21)),
}
METERS = {
    "full": {"BatteryColumn": Meter("BATTERY", (1476, 74, 64, 250), CHARGES, 20, zone=(0, .15, RED)), "RangeColumn": Meter("RANGE", (1338, 74, 64, 250), RANGES, 24), "TemperatureColumn": Meter("OUTSIDE", (198, 74, 64, 250), DEGREES, 12, zone=(*FREEZING, ICE)), "gap": Meter("GAP AHEAD", (60, 74, 64, 250), GAPS, 6)},
    "panel": {"gap": Meter("GAP AHEAD", (404, 464, 148, 54), GAPS, 6, 16)},
}
UNITS = {"RangeCounter": "km", "Battery": "%", "Outside": "\u00b0C"}
LOW, HIGH, WARNINGS = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake"), ("snow", "battery", "cup", "tire")


class Control(Bench):
    name, title, fonts, themes, wheels = "control", "CONTROL ROOM", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 temperature -20 40 1 range 0 {MOST_RANGE} 1"
    front, quiet, mark, behind_chosen = "#f2f3e0", "#c9d4c0", "#ffad33", "#05100a60"
    tile_view, sidebar_trim = (436, 30, 728), "trim"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 306), "speed"), PowerCounter=((500, 255), "small"), SpeedLimit=((1100, 201), "limit"), Outside=((230, 368), "value"), RangeCounter=((1370, 368), "value"), Battery=((1508, 368), "value"), Odometer=((654, 428), "total"), TripCounter=((946, 428), "total"), Clock=((230, 487), "clock")),
                  {name: (1361 + 52 * at, y) for names, y in ((LOW, 446), (HIGH, 494)) for at, name in enumerate(names)}, 18, {"left": (374, 62), "right": (1226, 62)}, 28, (1025, 125, 150, 150), (696, 473, 52, 54), ((92, 200), 100), (92, 487),
                  {"SpeedNeedle": ((800, 212), -130), "PowerNeedle": ((500, 200), -130), "RollingWheel": ((1190, 500), 0)}, warnings={name: (1361 + 52 * at, 542) for at, name in enumerate(WARNINGS)}, warning_radius=18)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 217), "panel_speed"), PowerCounter=((74, 158), "panel_small"), SpeedLimit=((502, 127), "panel_limit"), Battery=((74, 384), "panel"), TripCounter=((288, 391), "panel"), RangeCounter=((502, 384), "panel"), Outside=((288, 518), "panel")),
                   {name: (288 + round((at - 3.5) * 45), 564) for at, name in enumerate(LOW + HIGH)}, 16, {"left": (34, 34), "right": (542, 34)}, 21, (452, 76, 100, 100), (208, 299, 40, 42), ((478, 491), 100), (98, 490),
                   {"SpeedNeedle": ((288, 148), -130), "PowerNeedle": ((74, 126), -130), "RollingWheel": ((502, 320), 0)}, warnings={name: (288 + round(away * 45), 564) for name, away in zip(WARNINGS, (-5.5, -4.5, 4.5, 5.5))}, warning_radius=16)

    def materials(self, theme):
        return {"panel": kind("#2b6450" if theme["shines"] else "#1f4a3a", 0, .30, .7, painted=True, more=ENAMEL), "lid": kind("#17191a", 0, .3, .5), "trim": kind("#c9ccce", 1, .28, grain=3, amount=.05), "duct": kind("#14201a", 0, .5, .2, painted=True)}

    def forged(self, theme, layout):
        full, d, label = layout.name == "full", DIAGRAMS[layout.name], theme["label"]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.45, 1.2))
        s.board("panel")
        if full:
            for x in (322, 1278):
                s.box(x - 3, -10, 6, 620, -6, 4, "trim", 1, 1)
        for y in (11, layout.size[1] - 11) if full else ():
            s.rivets(y, 0, 40, 3.2, "trim")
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
        for box in (d.signs, d.switch, self.around_the_states(d)):
            self.housing(s, box)
        self.battery_and_wheels(s, d)
        for name, (x, y, wide, high) in self.state_boxes(d).items():
            s.over += rect(x, y, wide, high, fill="#1c2620", rx=3) + self.state(name, (x + wide / 2, y + high / 2), high, "#647f6a")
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

    def state_boxes(self, d):
        """The lit signs READY, RUNNING, NEUTRAL and REVERSE as (left, top, width, height)."""
        (x, y), columns, wide, high = d.states
        rows, gap = len(STATES) // columns, 4
        return {name: (x + (at % columns - columns / 2) * (wide + gap) + gap / 2, y + (at // columns - rows / 2) * (high + gap) + gap / 2, wide, high) for at, name in enumerate(STATES)}

    def around_the_states(self, d):
        (x, y), columns, wide, high = d.states
        width, height = columns * (wide + 4) + 12, len(STATES) // columns * (high + 4) + 12
        return x - width / 2, y - height / 2, width, height

    def state(self, name, at, high, colour):
        return self.write(name.upper(), (at[0], at[1] + 1), high * .56, colour, 700, 95)

    def shining_signs(self, layout, theme):
        """A state lights its sign, and in N the line to the wheels is open."""
        d, found = DIAGRAMS[layout.name], {}
        for name, (x, y, wide, high) in self.state_boxes(d).items():
            drawn, box = shining(rect(x, y, wide, high, fill=STATES[name], rx=3)) + self.state(name, (x + wide / 2, y + high / 2), high, "#10160f"), (x - 3, y - 3, wide + 6, high + 6)
            more, reach = self.open_line(d) if name == "Neutral" else ("", box)
            drawn, box = drawn + more, self.around_both(box, reach)
            found[name] = box, moved(drawn, (-box[0] - box[2] / 2, -box[1] - box[3] / 2))
        return found

    def around_both(self, one, other):
        left, top = (math.floor(min(one[axis], other[axis])) for axis in (0, 1))
        right, bottom = (math.ceil(max(one[axis] + one[axis + 2], other[axis] + other[axis + 2])) for axis in (0, 1))
        return left, top, right - left, bottom - top

    def open_line(self, d):
        """A switch that stands open on the line between the gears and the wheels."""
        k, x, y = d.arrow, d.arrows[1][len(d.arrows[1]) // 2], d.line
        drawn = circle(x, y, 19 * k, fill="#0b0c0e", stroke=AMBER, stroke_width=3 * k) + path(f"M{x - 15 * k} {y}H{x - 8 * k}L{x + 6 * k} {y - 10 * k}M{x + 8 * k} {y}H{x + 15 * k}", fill="none", stroke=AMBER, stroke_width=3.4 * k, stroke_linecap="round")
        return shining(drawn), (x - 24 * k, y - 24 * k, 48 * k, 48 * k)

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
        s.over += self.rim_of_the_wheel(d, "#4a5650")

    def cells(self, d):
        x, y, w, h = d.cells
        step = (w - 24) / CELLS
        return [(round(x + 12 + at * step), y + 15, round(step) - 1, h - 30) for at in range(CELLS)]

    def rim_of_the_wheel(self, d, colour):
        return circle(*d.wheel, d.wheel_radius * .82, fill="none", stroke=colour, stroke_width=d.wheel_radius * .14)

    def spokes(self, d):
        """What turns inside the rim with the car. One colour serves for driving and charging, because the picture of a needle cannot change."""
        r = d.wheel_radius * .72
        spoke = path(f"M{-r * .10:.1f} 0L{-r * .15:.1f} {-r:.1f}H{r * .15:.1f}L{r * .10:.1f} 0Z", fill="#dfe6da")
        half = math.ceil(r) + 2
        return Hand("".join(placed(spoke, 0, 0, 1, turned) for turned in range(0, 360, 72)) + circle(0, 0, r * .28, fill="#dfe6da") + circle(0, 0, r * .12, fill="#1a201d"), half, half, half)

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

    def around_the_alarm(self, d):
        (x, y), r = d.limit, d.power.radius + d.rim + 4
        return x - r, y - r, 2 * r, d.tap[1] - y + r

    def alarm(self, d):
        """Too fast: the switch opens, the line above it turns red, the one below goes out, and the limit gets a red rim."""
        left, top, width, _ = self.around_the_alarm(d)
        x, y, wide, high = d.switch
        line = lambda first, last, colour: rect(d.taps[1] - d.wide / 2, first, d.wide, last - first, fill=colour)
        rim = circle(*d.limit, d.power.radius + d.rim / 2 - 2, fill="none", stroke="#ff3a26", stroke_width=d.rim * .36)
        return moved(shining(rim + line(d.tap[0], y, "#ff3a26")) + line(y + high, d.tap[1], "#33423a") + moved(self.switch(wide, high, closed=False), (x, y)), (-left, -top))

    def meter(self, s, meter, theme):
        x, y, w, h = meter.box
        ink, lies = theme["ink"], meter.lies()
        s.slot(meter.box, "lid", 11 if not lies else 8, 15, 5, "paper", 16)
        s.lit_paper(rect(x - 1, y - 1, w + 2, h + 2, fill=theme["paper"]), theme)
        drawn = ""
        if meter.zone:
            first, last = meter.at(meter.zone[0]), meter.at(meter.zone[1])
            drawn += rect(x + w * .86, last, w * .14, first - last, fill=meter.zone[2])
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
            pictures[f"{kind_}1"] = whole(self.energy(d, colour) + self.arrows(d, 0, colour, back) + self.rim_of_the_wheel(d, colour)) + f'<g transform="translate({-left} {-top})">{shining(rect(x, y, wide, high, fill=lit, rx=4))}{self.write(text, (x + wide / 2, y + high / 2 + 1), high * .56, "#1a0c02", 700, 90)}</g>'
            places.append((box, f"{kind_}1"))
            for number in rows[1:]:
                pictures[f"{kind_}{number + 1}"] = alone(self.arrows(d, number, colour, back))
                places.append((beside, f"{kind_}{number + 1}"))
        cells = [((cx - 3, cy - 3, cw + 6, ch + 6), "cell") for cx, cy, cw, ch in self.cells(d)]
        cell = lambda colour: shining(rect(3, 3, cells[0][0][2] - 6, cells[0][0][3] - 6, fill=colour, rx=1))
        return {"PowerBar": numbered(charging[::-1] + driving, pictures, 16, 9 - len(charging)), "BatteryBar": Bars(cells, {"cell": cell(CHARGING)}), "LowBatteryBar": Bars([(box, "low_cell") for box, _ in cells[:3]], {"low_cell": cell("#ff3a26")}), "LimitLine": self.limit_marks(d.speed, 9 if layout.name == "full" else 8),
                "TooFastSign": Bars([(self.around_the_alarm(d), "too_fast")], {"too_fast": self.alarm(d)})}

    def limit(self, width, height, theme, known):
        """The ring of the sign is dull, so that the bright rim around it stands out once the car is too fast."""
        r = width / 2 - 2
        return circle(0, 0, r * .92, fill=theme["sign_paper"]) + circle(0, 0, r * .92, fill="none", stroke=("#8e2b1f" if theme["shines"] else "#a8382a") if known else "#77706a", stroke_width=round(r * .15, 1))

    def gear(self, letter, width, height, theme, chosen):
        back = shining(rect(5 - width / 2, 2 - height / 2, width - 10, height - 4, fill=AMBER, rx=4)) if chosen else ""
        return back + self.write(letter, (0, 2), height * .62, "#1a0c02" if chosen else theme["quiet"], 700, 95)

    def hands(self, layout, theme):
        night, d = theme["shines"], DIAGRAMS[layout.name]
        one = lambda name, r, wide, hub: hand(f"control-{layout.name}-{name}-{night}", r * .88, wide, hub, self.light(theme), "#c8281a", "black", .9 if night else None, .17, .35)
        return {"SpeedNeedle": one("speed", d.speed.radius, d.speed.radius * .045, d.speed.radius * .11), "PowerNeedle": one("power", d.power.radius, d.power.radius * .06, d.power.radius * .12), "RollingWheel": self.spokes(d)}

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
