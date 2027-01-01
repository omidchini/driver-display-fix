"""Builds the column look, after European saloons around 1960, into build/column/ui: the speed climbs in a tall column between shoulders of chrome, yellow in town, then orange, and red at last, with stripes between them, with thinner columns beside it."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, MOST_SPEED, POWERS, Bench, Dial, door_places
from drawing import circle, path, placed, rect, shining
from drawn_look import Bars, Column, Layout
from forge import hand, kind, v2
from number_drums import drum_behind, turned_away
from round_window import Number, Scene
from too_fast import LIMIT_LINES
from vintage_pictures import walnut

WHEELS = Wheels("column", {"speed": (46, 72), "panel_speed": (34, 54), "value": (25, 40), "small": (22, 36), "limit": (13, 27), "panel": (18, 29), "panel_limit": (11, 22)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
YELLOW, ORANGE, RED, AMBER, GREEN, LIT = "#ffd22e", "#ff8a1a", "#ff3a1e", "#ffb02e", "#6fd06a", "#f4f1e6"
# Each colour begins with stripes at the first speed, and is whole from the second on.
COLOURS = (50, 90, ORANGE), (130, 170, RED)
STRIPES = 3
DOOR_PLACES = door_places(58, 39)
STEPS = 7
THEMES = {
    "Day": dict(paper="#121314", ink="#f4f1e6", label="#f4e6c8", digit="#f4f1e6", digit_tenth="#a3180f", drum="#26262a", drum_tenth="#f4f1e6", sign_paper="#f4f1e6", sign_ink="#1b1712", quiet="#9a9184", lamp_off="#6a655e", empty="#2b2723", gear="#2a1a0e", door="#8c8375",
                wood=(126, 66, 30), leather="#7a1a18", ivory="#efe8d4", paper_glows=0, shines=False),
    "Night": dict(paper="#0d0e10", ink="#ffe3ac", label="#ecd3a0", digit="#ffe3ac", digit_tenth="#a3180f", drum="#17171a", drum_tenth="#e0c68e", sign_paper="#e0c68e", sign_ink="#1b1712", quiet="#8a7c62", lamp_off="#5f584c", empty="#211d1a", gear="#20130a", door="#85775e",
                  wood=(92, 46, 20), leather="#5f1412", ivory="#d8c79c", paper_glows=0, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]
READY = (1312, 524, 224, 48)
GAPS = [(at / STEPS, at) for at in range(STEPS + 1)]
RANGES = [(value / 400, value) for value in range(0, 401, 100)]
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


@dataclass
class Shrine:
    """A frame of chrome with black glass: its middle, top, width and height, and the top, foot and width of the column in it."""
    middle: int
    top: int
    wide: int
    high: int
    first: int
    foot: int
    column: int
    beside: int = 0

    def at(self, share):
        return self.foot - (self.foot - self.first) * share

    def box(self, lower=0, upper=1):
        return round(self.middle - self.beside - self.column / 2), round(self.at(upper)), self.column, round(self.at(lower)) - round(self.at(upper))


SPEEDS = {"full": Shrine(800, 26, 336, 456, 62, 350, 40), "panel": Shrine(288, 16, 246, 354, 42, 274, 32)}
SMALL = {"full": {"power": Shrine(530, 86, 136, 316, 114, 372, 22, 22), "battery": Shrine(1070, 86, 136, 316, 114, 372, 22, 22), "gap": Shrine(366, 86, 124, 316, 114, 372, 22, 20), "range": Shrine(1234, 86, 124, 316, 114, 372, 22, 20)},
         "panel": {"power": Shrine(82, 92, 120, 246, 114, 314, 22, 20), "battery": Shrine(494, 92, 120, 246, 114, 314, 22, 20)}}


def gap_bar(number, wide, high, colour):
    """One of the seven pieces of the column for the distance."""
    return rect(0, high * (1 - number / STEPS) + 1.5, wide, high / STEPS - 3, fill=colour, rx=2)


class ColumnLook(Bench):
    name, title, fonts, themes, wheels = "column", "COLUMN", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, label_size = "Josefin", 14
    dials = "temperature -20 40 260 range 0 400 1"
    front, quiet, mark, behind_chosen = "#f4e6c8", "#d9c29a", "#ffd22e", "#00000058"
    sidebar_trim, tile_view = "chrome", (600, 30, 400)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 430), "speed"), SpeedLimit=((922, 430), "limit"), PowerCounter=((530, 444), "value"), Battery=((1070, 444), "value"), RangeCounter=((1234, 444), "small"), Odometer=((148, 400), "small"), TripCounter=((1452, 400), "small")),
                  {name: (first + at * 56, 548) for first, names in ((376, LOW), (1056, HIGH)) for at, name in enumerate(names)}, 21, {"left": (610, 548), "right": (990, 548)}, 24, (892, 400, 60, 60), (668, 516, 66, 66), ((366, 444), 100), (176, 548),
                  {"TemperatureNeedle": ((1452, 184), -130), "HourHand": ((148, 184), 0), "MinuteHand": ((148, 184), 0)}, gear_sign=READY)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 328), "panel_speed"), SpeedLimit=((376, 328), "panel_limit"), PowerCounter=((82, 372), "panel"), Battery=((494, 372), "panel"), TripCounter=((288, 430), "panel"), RangeCounter=((494, 438), "panel"), Outside=((82, 438), "panel")),
                   {name: (288 + side * (32 + at * 64), 488) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 19, {"left": (42, 32), "right": (534, 32)}, 20, (354, 306, 44, 44), (196, 528, 46, 58), ((486, 557), 84), (90, 557))

    def materials(self, theme):
        return {"walnut": kind("#6b3a1a", 0, .12, 1, painted=True), "ivory": kind(theme["ivory"], 0, .20, .7), "hide": kind(theme["leather"], 0, .42, .3, more="m.colour*=.8+.35*cloud(p.xy*.03);")}

    def forged(self, theme, layout):
        full, (width, height) = layout.name == "full", layout.size
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("walnut")
        s.print(walnut(theme["wood"], width, height))
        ledge = 500 if full else 518
        s.box(-30, ledge, width + 60, 140, 0, 26, "hide", 30, 20)
        s.box(-30, ledge - 9, width + 60, 7, 0, 12, "chrome", 3, 3)
        if full:
            s.box(-30, -46, width + 60, 64, 0, 30, "hide", 30, 20)
        self.shrine(s, SPEEDS[layout.name], 36)
        for at in SMALL[layout.name].values():
            self.shrine(s, at, 24)
        s.over += self.tall_scale(SPEEDS[layout.name], theme, full) + "".join(self.small_scale(name, at, theme, full) for name, at in SMALL[layout.name].items())
        if full:
            s.sink(Dial((148, 184), 92, HOURS, 60, sweep=180, size=23, written_at=.68), theme, self.write, "chrome", 14, 20)
            s.sink(Dial((1452, 184), 92, DEGREES, 12, size=19, written_at=.68, title=("\u00b0C", .46)), theme, self.write, "chrome", 14, 20)
        self.counter_windows(s, layout, "chrome", 3 if full else 2.4, lambda name: 8 if name == "Speed" else 0)
        left, top, wide, high = layout.gears
        for at in range(4):
            x = left + (at + .5) * wide
            s.box(x - wide * .45, top, wide * .90, high, 16, 38, "chrome", 9, 4)
            s.box(x - wide * .38, top + wide * .07, wide * .76, high - wide * .14, 16, 42, "ivory", 6, 4)
        self.lamp_holes(s, layout, "chrome", 5 if full else 4, 0 if not full else 27)
        self.keys_for_the_doors(s, layout)
        names = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM"} if full else {"TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C"}
        for name, text in names.items():
            x, y, w, h = layout.counters[name][1]
            s.over += self.label(text, (x + w / 2, y - 15), theme["label"], 14 if full else 13)
        if full:
            x, y, w, h = READY
            s.box(x - 7, y - 7, w + 14, h + 14, 16, 38, "chrome", (h + 14) / 2, 5)
            s.box(x, y, w, h, 16, 40, "cell", h / 2, 1)
            s.over += placed("".join(self.waiting(text, w, theme["lamp_off"]) for text in ("NEUTRAL", "READY")), x + w / 2, y + h / 2)
            self.gap_window(s, layout)
        return s

    def shrine(self, s, at, high):
        x, y = at.middle, at.top + at.high / 2
        s.parts.append((f"column at {x}", "box", (x - at.wide / 2 - 16, at.top - 16, at.wide + 32, at.high + 32)))
        s.code.append(f"{{ float d=box(q-{v2(x, y)},{v2(at.wide / 2, at.high / 2)},{min(at.wide * .24, 44):.1f}); h=U(h,vec2(ext(abs(d-7.)-8.,p.z,-10.,{high}.,6.)*.8,{s.of('chrome')}.)); h=U(h,vec2(ext(d,p.z,-10.,8.,.5),{s.of('cell')}.)); }}")

    def speed_colours(self, at, offset=(0, 0)):
        """The whole column as it shines: a dark strip covers what the speed has not reached."""
        x, top, wide, _ = at.box()
        x, move = x - offset[0], offset[1]
        y = lambda speed: at.at(speed / MOST_SPEED) - move
        slope, name = wide * .30, f"column{round(x)}"
        drawn = rect(x, y(MOST_SPEED), wide, y(0) - y(MOST_SPEED), fill=YELLOW)
        for first, last, colour in COLOURS:
            step = (y(first) - y(last)) / STRIPES
            drawn += "".join(path(f"M{x} {low:.1f}l{wide} {-slope:.1f}v{-step / 2:.1f}l{-wide} {slope:.1f}Z", fill=colour) for low in (y(first) - at_stripe * step for at_stripe in range(STRIPES)))
            drawn += path(f"M{x} {y(last):.1f}l{wide} {-slope:.1f}V{y(MOST_SPEED) - slope:.1f}H{x}Z", fill=colour)
        return f'<defs><clipPath id="{name}">{rect(x, y(MOST_SPEED), wide, y(0) - y(MOST_SPEED))}</clipPath></defs><g clip-path="url(#{name})">{drawn}</g>'

    def tall_scale(self, at, theme, full):
        """Long lines every 20 km/h, and the numbers on both sides in turn."""
        half, long, size = at.column / 2, 24 if full else 18, 28 if full else 23
        drawn = self.speed_colours(at) + path(f"M{at.middle - half - 3} {at.first - 5}V{at.foot + 2}M{at.middle + half + 3} {at.first - 5}V{at.foot + 2}", stroke="#c9ccce", stroke_width=3, fill="none")
        for speed in range(0, MOST_SPEED + 1, 5):
            reach = long if not speed % 20 else long * .6 if not speed % 10 else long * .36
            y = at.at(speed / MOST_SPEED)
            drawn += "".join(rect(at.middle + side * (half + 11) - (0 if side > 0 else reach), y - 1.2, reach, 2.4, fill=theme["ink"]) for side in (-1, 1))
            if not speed % 20:
                drawn += "".join(self.write(speed, (at.middle + side * (half + long + (40 if full else 33)), y + 1), size, theme["ink"]) for side in (-1, 1))
        return drawn + self.write("KM/H", (at.middle - (122 if full else 88), (430 if full else 328) + 1), 17 if full else 14, theme["quiet"])

    def small_scale(self, name, at, theme, full):
        labels, text = {"power": (POWERS if full else POWERS[::2], "POWER KW"), "battery": (CHARGES, "BATTERY %"), "gap": (GAPS[1:], "GAP AHEAD"), "range": (RANGES, "RANGE KM")}[name]
        x, top, wide, high = at.box()
        left = at.middle - at.wide / 2
        drawn = rect(x, top, wide, high, fill=theme["empty"]) if name != "gap" else "".join(f'<g transform="translate({x} {top})">{gap_bar(number, wide, high, theme["empty"])}</g>' for number in range(1, STEPS + 1))
        shift = .5 / STEPS if name == "gap" else 0
        for share, text_ in labels:
            y = at.at(share - shift)
            drawn += rect(x + wide + 6, y - 1.2, 10, 2.4, fill=theme["ink"]) + self.write(text_, (x + wide + (38 if full else 34), y + 1), 20 if full else 18, theme["ink"])
        if name == "battery":
            drawn += rect(x - 9, at.at(.15), 5, at.foot - at.at(.15), fill=RED)
        if name == "power":
            drawn += rect(x - 12, at.at(.5) - 1.5, 9, 3, fill=theme["ink"])
        return drawn + self.label(text, (at.middle, at.top - (28 if full else 24)), theme["label"], 14 if full else 13)

    def gap_window(self, s, layout):
        (x, y), _ = layout.window
        wide, high = WHEELS.sizes["small"]
        s.drum_window((x - wide / 2, y - high / 2, wide, high), "chrome")

    def gear_sign(self, text, width, height, theme, colour):
        """Each has its own half of the window, where its word waits unlit."""
        return shining(self.waiting(text, width, colour))

    def waiting(self, text, width, colour):
        return self.write(text, (width * (.27 if text == "READY" else -.22), 2), 21, colour, 700)

    def keys_for_the_doors(self, s, layout):
        """Six round buttons lie as the doors do."""
        k, (x, y) = self.door_size(layout)
        for across, down in DOOR_PLACES.values():
            s.disc(x + across * k, y + down * k, 17.4 * k, 20, 36, "chrome", 4)
            s.disc(x + across * k, y + down * k, 14.2 * k, 20, 38, "cell", 1)

    def door_size(self, layout):
        return (1.16 if layout.name == "full" else 1), layout.doors

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, height * .02), width * .56, theme["gear"], 700)
        lamp = rect(-width * .34, -height / 2 + width * .11, width * .68, height - width * .22, fill="#ffcf62", rx=5)
        return (shining(lamp) if chosen else "") + drawn

    def hands(self, layout, theme):
        if layout.name != "full":
            return {}
        light, night = self.light(theme), theme["shines"]
        cream = lambda part, length, wide, tail=.15: hand(f"column-{part}-{night}", length, wide, 8, light, "#ffdf9c" if night else "#f2ecd8", "chrome", .8 if night else None, tail, .35)
        return {"HourHand": cream("hour", 50, 7, .12), "MinuteHand": cream("minute", 76, 5.4, .12), "TemperatureNeedle": cream("outside", 76, 5.4)}

    def columns(self, layout, theme):
        """What covers the speed is dark above and clear below. In the thin columns the lit half of a strip rises from below."""
        speed, small = SPEEDS[layout.name], SMALL[layout.name]
        box, found = speed.box(), {}
        found["SpeedColumn"] = Column(box, 2 * box[3], rect(0, 0, box[2], box[3], fill=theme["empty"]))

        def rising(at, colour, lower=0, upper=1):
            left, top, wide, high = at.box(lower, upper)
            return Column((left, top, wide, high), 2 * high, rect(0, 0, wide, high, fill=theme["empty"]) + rect(0, high, wide, high, fill=colour))

        found |= {"UsingColumn": rising(small["power"], AMBER, .5, 1), "BatteryColumn": rising(small["battery"], GREEN)}
        left, top, wide, high = small["power"].box(0, .5)
        found["ChargingColumn"] = Column((left, top, wide, high), 2 * high, rect(0, 0, wide, high, fill=GREEN) + rect(0, high, wide, high, fill=theme["empty"]))
        if "range" in small:
            found["RangeColumn"] = rising(small["range"], LIT)
        return found

    def bars(self, layout, theme):
        """Two red marks stand at the column where the car is too fast, and a red frame shines around the numbers once it is."""
        at, places, drawn = SPEEDS[layout.name], [], {}
        half = at.column // 2 + 24
        for value in LIMIT_LINES:
            places.append(((at.middle - half, round(at.at(value / MOST_SPEED)) - 9, 2 * half, 18), "limit_mark"))
        mark = "".join(f'<g transform="translate({half} 9) scale({side} 1)">{path(f"M{at.column // 2 + 6} 0L{half - 1} -8V8Z", fill=RED, stroke="#1a0403", stroke_width=1)}</g>' for side in (-1, 1))
        x, y, w, h = layout.counters["Speed"][1]
        frame = rect(5, 5, w + 8, h + 8, fill="none", stroke=RED, stroke_width=5, rx=7)
        return {"LimitLine": Bars(places, {"limit_mark": mark}), "TooFastSign": Bars([((x - 9, y - 9, w + 18, h + 18), "too_fast")], {"too_fast": shining(frame)})}

    def scene_for(self, layout, theme):
        k, _ = self.door_size(layout)
        unit, full = layout.window[1] / 100, layout.name == "full"
        places = {name: (across * k / unit, down * k / unit) for name, (across, down) in DOOR_PLACES.items()}
        size, r = 18 * k / unit, 13.7 * k / unit
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + size * .07), size, colour, 700)
        doors = {name: shining(circle(*places[name], r, fill=RED)) + sign(name, "#ffffff") for name in places}
        doors_area = (-82 * k / unit, -40 * k / unit, 164 * k / unit, 80 * k / unit)
        if full:
            (x, y), at = layout.window[0], SMALL["full"]["gap"]
            left, top, wide, high = at.box()
            mark = lambda number: f'<g transform="translate({left - x} {top - y})">{shining(gap_bar(number, wide, high, LIT))}</g>'
            wheel = WHEELS.sizes["small"]
            drum = lambda text: placed(drum_behind(*wheel, theme["drum"]), -wheel[0] / 2, -wheel[1] / 2) + self.number(text, *wheel, theme, "")
            return Scene(self.shapes(theme), rect(-1, -1, 2, 2, fill="none"), "".join(sign(name, theme["door"]) for name in places), doors, [mark(number) for number in range(1, STEPS + 1)],
                         number=Number((0, 0), wheel, drum, False, turned_away), area=(left - x - 14, top - y - 6, 2 * (x - left + 14), y - top + 6 + wheel[1] / 2 + 2), doors_area=doors_area)
        bar = lambda step, colour: rect(-76 + step * 22.4, 30 - 16 - step * 5.2, 17, 16 + step * 5.2, fill=colour, rx=3)
        behind = "".join(bar(step, theme["empty"]) for step in range(STEPS)) + self.label("GAP", (-54, -18), theme["label"], 17)
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["door"]) for name in places), doors, [shining(bar(step, LIT)) for step in range(STEPS)], area=(-90, -40, 180, 80), doors_area=doors_area)


if __name__ == "__main__":
    ColumnLook().main(*sys.argv[1:])
