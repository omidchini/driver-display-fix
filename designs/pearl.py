"""Builds the pearl look, after German open cars of the 1930s, into build/pearl/ui: a panel of mother-of-pearl in the shape of a bow, set into walnut, with tan dials that have hearts of dark brass, and knobs of ivory. Battery and tires share the dial in the middle.

Usage: python designs/pearl.py <the display's own ui folder> <Chrome program>
"""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BARS, CHARGES, DEGREES, HOURS, DOORS, FREEZING, HARDEST, MOST_SPEED, POWERS, SOFTEST, SPEEDS, TOO_SOFT, Bench, Dial, TurnedDial
from drawing import circle, path, placed, rect, shining
from drawn_look import Layout
from forge import far_hand, hand, kind
from number_drums import drum_behind, turned_away
from round_window import Number, Scene
from vintage_pictures import point, walnut

WHEELS = Wheels("pearl", {"speed": (33, 50), "panel_speed": (26, 39), "panel_value": (18, 29), "middle": (24, 38), "range": (20, 32), "small": (16, 26), "total": (14, 22), "trip": (13, 21), "limit": (17, 35), "gap": (26, 40)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
RED, TOO_FAST = "#ff3b24", "#a30f06"
THEMES = {
    "Day": dict(paper="#d99c60", ink="#1a130c", label="#33291a", on_heart="#1d1913", digit="#f4ead2", digit_tenth="#8e1b12", drum="#16130f", drum_tenth="#efe7d2", sign_paper="#f6f0e0", sign_ink="#1d1a16", letter="#3a2c18", lamp_off="#5d584d",
                wood=(104, 52, 28), ivory="#ece0c0", pearl="#bdb18c", paper_glows=0, shines=False),
    "Night": dict(paper="#ee9f4e", ink="#170c04", label="#d9c79c", on_heart="#e8dcc0", digit="#ffe9c0", digit_tenth="#8e1b12", drum="#14110d", drum_tenth="#e0cda0", sign_paper="#e8d6ac", sign_ink="#1d1a16", letter="#120c05", lamp_off="#4e4a40",
                  wood=(70, 34, 18), ivory="#fbf0cf", pearl="#d0bb8c", paper_glows=.62, shines=True),
}
# Flakes of shell in lacquer: uneven pieces in two sizes, each of them flat, so that it catches the light as a whole.
FLAKES = ("float s=0.,b=0.; for(int k=0;k<2;k++){ vec2 f=(p.xy+22.*vec2(cloud(p.xy*.02),cloud(p.xy*.02+40.)))*(k==0?vec2(.040,.085):vec2(.120,.070))+float(k)*31.; vec2 i=floor(f); float near=9.,v=0.;"
          " for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=i+vec2(x,y); float d=length(g+vec2(hash(g),hash(g+31.))-f); if(d<near){ near=d; v=hash(g+57.); } } s+=.5*v; b=max(b,smoothstep(.80,1.,v)*(1.-.5*near)); }"
          " m.colour*=.78+.34*s+.20*cloud(p.xy*.05); m.colour=mix(m.colour,vec3(.97,.94,.85),.66*b);")
# Brushed in circles, so that the light stands on it like two fans.
BRUSHED = "vec2 f=normalize(p.xy-m.centre+.001); m.colour*=.34+1.5*pow(abs(f.y),9.)+.28*pow(abs(f.x),14.);"
HALF, MIDDLE_HALF = 130, 58
HEART = .575


@dataclass
class Bow:
    """The panel: its upper edge at the middle and how fast that falls to the sides, and the half egg below it as (middle, its two radii, how square it is)."""
    top: float
    falls: float
    egg: tuple

    def shape(self):
        (x, y), (across, down), power = self.egg
        return f"smax((pow(pow(abs(q.x-{x}.)/{across}.,{power:.1f})+pow(max(q.y-{y}.,0.)/{down}.,{power:.1f}),{1 / power:.4f})-1.)*{down * .7:.1f},{self.top:.1f}+{self.falls:.7f}*(q.x-{x}.)*(q.x-{x}.)-q.y,24.)"

    def reach(self, x, y):
        """The same, for one point."""
        (middle, height), (across, down), power = self.egg
        egg = (((abs(x - middle) / across) ** power + (max(y - height, 0) / down) ** power) ** (1 / power) - 1) * down * .7
        line = self.top + self.falls * (x - middle) ** 2 - y
        near = max(24 - abs(egg - line), 0) / 24
        return max(egg, line) + near * near * 24 * .25

    def outline(self, size):
        """Everything but the panel, as a path."""
        (x, y), (across, down), _ = self.egg
        inside, corners = (x, y + down * .4), []
        for turn in range(0, 360, 2):
            near, far = 0, across + down
            for _ in range(24):
                middle = (near + far) / 2
                near, far = (middle, far) if self.reach(*point(inside, middle, turn)) < 0 else (near, middle)
            corners.append(point(inside, near, turn))
        return f"M0 0H{size[0]}V{size[1]}H0Z" + "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in corners) + "Z"


@dataclass
class Dashboard:
    """The panel, the two large dials, the small ones, and the middle and radius of both round signs: the limit and the distance."""
    bow: Bow
    speed: Dial
    power: Dial
    small: list
    signs: tuple
    knob: int


def battery_dial(at, radius, size):
    return Dial(at, radius, CHARGES[::2], 20, MIDDLE_HALF, size, .78, red=(0, .15))


DASHBOARDS = {
    "full": Dashboard(Bow(40, 7.5e-5, ((800, 66), (778, 506), 2.4)), Dial((452, 262), 164, SPEEDS, 48, HALF, 27, .81, edge=.695), Dial((1148, 262), 164, POWERS, 32, HALF, 29, .815, edge=.695),
                      [battery_dial((800, 262), 126, 20), TurnedDial((800, 262), 126, BARS[::2], 20, -MIDDLE_HALF, 20, .78, red=TOO_SOFT, turned_by=180),
                       Dial((168, 262), 76, DEGREES[::2], 12, HALF, 17, .72, title=("\u00b0C", -.34), blue=FREEZING), Dial((1432, 262), 76, HOURS, 60, 180, 15, .76)], (((628, 424), (972, 424)), 38), 19),
    "panel": Dashboard(Bow(12, 1.2e-4, ((288, 20), (281, 566), 6)), Dial((288, 182), 128, SPEEDS, 48, HALF, 21, .81, edge=.695), Dial((92, 432), 70, POWERS[::2], 32, HALF, 15, .72),
                       [battery_dial((484, 432), 70, 15)], (((414, 320), (162, 320)), 36), 18),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class Pearl(Bench):
    name, title, fonts, themes, wheels = "pearl", "MOTHER OF PEARL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    stretch, weight, label_size, limit_to_the_end, digits_grow, lamps_reach = 78, 600, 12, True, 1.12, 1.2
    dials = f"speed 0 {MOST_SPEED} {2 * HALF} power -80 80 {2 * HALF} battery 0 100 {2 * MIDDLE_HALF} tire {SOFTEST} {HARDEST} {-2 * MIDDLE_HALF} temperature -20 40 {2 * HALF}"
    front, quiet, mark, behind_chosen = "#2c2010", "#5a4c34", "#8e1b12", "#ffffff40"
    sidebar_trim, tile_view, sidebar_board = "chrome", (250, 60, 420), "pearl"
    full = Layout("full", FULL, WHEELS.places(Speed=((452, 305), "speed"), Odometer=((452, 218), "total"), PowerCounter=((1148, 305), "speed"), TripCounter=((1148, 218), "total"), Battery=((800, 238), "middle"), RangeCounter=((800, 284), "range"),
                                              Outside=((168, 309), "small"), SpeedLimit=((628, 424), "limit")),
                  {name: (800 + side * (26 + at * 48), 86) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 17, {"left": (576, 88), "right": (1024, 88)}, 20, (590, 386, 76, 76), (692, 426, 54, 52), ((972, 424), 100), (800, 520),
                  {"SpeedNeedle": ((452, 262), -HALF), "PowerNeedle": ((1148, 262), -HALF), "BatteryNeedle": ((800, 262), -MIDDLE_HALF), "TireNeedle": ((800, 262), 180 + MIDDLE_HALF), "TemperatureNeedle": ((168, 262), -HALF), "HourHand": ((1432, 262), 0), "MinuteHand": ((1432, 262), 0)},
                  warnings={"snow": (414, 480), "battery": (504, 492), "tire": (1096, 492), "cup": (1186, 480)}, warning_radius=20)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 216), "panel_speed"), TripCounter=((288, 148), "trip"), PowerCounter=((92, 477), "small"), Battery=((484, 477), "small"), Outside=((66, 128), "panel_value"), RangeCounter=((510, 128), "panel_value"), SpeedLimit=((414, 320), "limit")),
                   {name: (222 + at * 44, y) for y, names in ((446, LOW), (494, HIGH)) for at, name in enumerate(names)}, 17, {"left": (44, 48), "right": (532, 48)}, 20, (378, 284, 72, 72), (204, 372, 42, 42), ((162, 320), 100), (288, 556),
                   {"SpeedNeedle": ((288, 182), -HALF), "PowerNeedle": ((92, 432), -HALF), "BatteryNeedle": ((484, 432), -MIDDLE_HALF)}, warnings={"snow": (40, 192), "cup": (92, 192), "tire": (484, 192), "battery": (536, 192)}, warning_radius=18)

    def materials(self, theme):
        return {"walnut": kind("#5a2b14", 0, .10, 1, painted=True), "pearl": kind(theme["pearl"], 0, .13, .9, painted=True, more=FLAKES), "ivory": kind(theme["ivory"], 0, .20, .7), "heart": kind("#a9a59a", 1, .32, grain=2, amount=.10, more=BRUSHED)}

    def scale_number(self, text, at, size, colour, turned=0):
        """Every second number is larger."""
        return self.write(text, at, size * (1.14 if int(text) % 40 == 0 else .86), colour, turned=turned)

    def forged(self, theme, layout):
        full, board, (width, height) = layout.name == "full", DASHBOARDS[layout.name], layout.size
        s = self.board_for(theme, layout, self.materials(theme), glows=1.0, exposure=(1.45, 1.25))
        s.board("walnut")
        bow = board.bow.shape()
        s.print(f'<clipPath id="around"><path d="{board.bow.outline(layout.size)}" clip-rule="evenodd"/></clipPath><g clip-path="url(#around)">{walnut(theme["wood"], width, height)}</g>')
        s.code.append(f"h=U(h,vec2(ext({bow}-{11 if full else 8}.,p.z,-10.,12.,11.)*.6,{s.of('walnut')}.)); h=U(h,vec2(ext({bow},p.z,-10.,14.,1.5)*.6,{s.of('chrome')}.)); h=U(h,vec2(ext({bow}+2.5,p.z,-10.,14.6,.5)*.6,{s.of('pearl')}.));")
        for dial in (board.speed, board.power, *board.small):
            if not isinstance(dial, TurnedDial):
                self.dial(s, dial, theme, full)
        for dial in board.small:
            if isinstance(dial, TurnedDial):
                s.scale_of(dial, theme, self.write)
        self.counter_windows(s, layout, "chrome", 2, lambda name: 1)
        (limit, gap), r = board.signs
        for x, y in (limit, gap):
            s.ring(x, y, r, r + 6, 0, 25, "chrome", 3)
            s.disc(x, y, r, 0, 17, "ivory", .5)
        x, y, wide, high = layout.gears
        s.slot((x - 5, y - 5, 4 * wide + 10, high + 10), "chrome", 3, 20, 7, "cell", 2)
        for at in range(4):
            s.box(x + at * wide + 2.5, y + 2, wide - 5, high - 4, 0, 24, "ivory", 7, 3.5)
        for across, down in self.knobs(layout).values():
            at = layout.doors[0] + across, layout.doors[1] + down
            s.ring(*at, board.knob, board.knob + 4, 0, 23, "chrome", 2)
            s.disc(*at, board.knob, 0, 27, "ivory", 7)
        self.lamp_holes(s, layout, "chrome", 5 if full else 4, 14)
        s.over += "".join(self.words(layout, board, theme, full))
        return s

    def dial(self, s, dial, theme, full):
        (x, y), r = dial.at, dial.radius
        write = self.scale_number if dial.marks is SPEEDS else self.write
        s.sink(dial, theme, write, "chrome", max(7, r * .07), 10, 6, 14)
        if r > 100 or not full:
            s.disc(x, y, r * (HEART if r > 126 else .56), 0, 9.2, "heart", .4)

    def knobs(self, layout):
        pitch = 62
        return {name: ((at - 2.5) * pitch, 0) for at, name in enumerate(DOORS)}

    def words(self, layout, board, theme, full):
        """Names on the hearts of the dials, and on the panel where a window stands alone."""
        (x, y), (u, v) = board.speed.at, board.power.at
        k, dark, light = board.speed.radius / 164, theme["label"], theme["on_heart"]
        yield self.label("KM/H", (x, y + 79 * k + (0 if full else 1)), light, 12 if full else 11)
        yield self.label("TOTAL KM" if full else "TRIP KM", (x, y - 68 * k), light, 11.5 if full else 11)
        yield from (self.write(text, (gap[0], gap[1] - 25), 12, theme["letter"], 700, 100) for gap, text in ((board.signs[0][1], "GAP"),))
        if full:
            yield self.label("KW", (u, v + 79), light, 12)
            yield self.label("TRIP KM", (u, v - 68), light, 11.5)
            (a, b) = board.small[0].at
            yield from (self.label(text, (a, b + down), colour, size) for text, down, colour, size in (("BATTERY %", -77, theme["ink"], 11), ("TIRES BAR", 77, theme["ink"], 11), ("RANGE KM", 51, light, 10)))
        else:
            for name, text in (("Outside", "OUTSIDE \u00b0C"), ("RangeCounter", "RANGE KM")):
                left, top, wide, _ = layout.counters[name][1]
                yield self.label(text, (left + wide / 2, top - 14), dark)
            for dial, text in ((board.power, "KW"), (board.small[0], "BATTERY %")):
                yield self.label(text, (dial.at[0], dial.at[1] - 22), light, 10)

    def gear(self, letter, width, height, theme, chosen):
        lamp = rect(-width / 2 + 4, -height / 2 + 4, width - 8, height - 8, fill="#ffbe48", rx=6)
        return (shining(lamp) if chosen else "") + self.write(letter, (0, height * .03), height * .60, theme["letter"], 700, 100)

    def hands(self, layout, theme):
        light, night, board, name = self.light(theme), theme["shines"], DASHBOARDS[layout.name], layout.name
        lacquer = kind("#0e0c0a", 0, .22, .7)
        black = lambda part, length, wide, hub, tail=.13: hand(f"pearl-{name}-{part}-{night}", length, wide, hub, light, "#0e0c0a", "brass", None, tail, .30)
        r = board.speed.radius
        found = {"SpeedNeedle": black("speed", r * .71, 8 * r / 164 + 1, 11 * r / 164 + 1), "PowerNeedle": black("power", board.power.radius * (.71 if layout.name == "full" else .90), 8 * board.power.radius / 164 + 1.5, 11 * board.power.radius / 164 + 1)}
        if layout.name == "panel":
            return found | {"BatteryNeedle": found["PowerNeedle"]}
        short = far_hand(f"pearl-battery-{night}", 84, 114, 2.8, light, lacquer)
        return found | {"BatteryNeedle": short, "TireNeedle": short, "TemperatureNeedle": black("outside", 66, 5, 7), "HourHand": black("hour", 42, 6.5, 7, .2), "MinuteHand": black("minute", 62, 5, 7, .2)}

    def bars(self, layout, theme):
        dial, power = DASHBOARDS[layout.name].speed, DASHBOARDS[layout.name].power
        r = dial.radius
        return {"LimitLine": self.red_scale(dial, (dial.edge, dial.edge - .055), dial.edge - .10, (max(1.3, r * .009), max(2.4, r * .020)), TOO_FAST, band=(.968, 5 * r / 164))}

    def scene_for(self, layout, theme):
        places, r = self.knobs(layout), DASHBOARDS[layout.name].knob
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + 1), 19, colour, 700, 92)
        doors = {name: shining(circle(*places[name], r - .5, fill=RED)) + sign(name, "#ffffff") for name in places}
        wheel = WHEELS.sizes["gap"]
        drum = lambda text: placed(drum_behind(*wheel, theme["drum"]), -wheel[0] / 2, -wheel[1] / 2) + self.number(text, *wheel, theme, "")
        reach = places["right_back"][0] + r + 6
        return Scene(self.shapes(theme), rect(-wheel[0] / 2 - 2, 8 - wheel[1] / 2 - 2, wheel[0] + 4, wheel[1] + 4, fill="#0c0b0a", rx=3), "".join(sign(name, theme["letter"]) for name in places), doors,
                     number=Number((0, 8), wheel, drum, False, turned_away), area=(-20, -22, 40, 54), doors_area=(-reach, -r - 6, 2 * reach, 2 * r + 12))


if __name__ == "__main__":
    Pearl().main(*sys.argv[1:])
