"""Builds the tram look, after the driver's place of an old tram, into build/tram/ui: a brass controller whose crank runs over contacts for the power, white enamel dials, and enamel signs on varnished wood."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, FREEZING, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, bent, door_places
from drawing import rect, shining, ticks
from drawn_look import Layout
from forge import Forge, hand, kind, made_hand, shown, v2
from round_window import Scene
from vintage_pictures import point, walnut

WHEELS = Wheels("tram", {"speed": (42, 64), "panel_speed": (30, 48), "value": (24, 38), "battery": (28, 46), "total": (20, 32), "range": (24, 38), "limit": (21, 40), "panel": (19, 30), "panel_small": (17, 27), "panel_limit": (17, 33)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
GEARS, STEPS, CONTACTS = "PRND", 7, 17
LIT = "#ffc45e"
THEMES = {
    "Day": dict(hot="#d3231a", paper="#f6f0df", ink="#1b1712", label="#3c3423", on_wood="#f6e2b4", enamel_ink="#f7ead0", plate_ink="#2b1c08", digit="#f4ead0", digit_tenth="#8a1d10", drum="#26262a", drum_tenth="#f4ead0", sign_paper="#f6f0df", sign_ink="#1b1712", quiet="#8fa396", lamp_off="#62676c", bar="#33503f", wood=(134, 82, 40), paper_glows=0, shines=False),
    "Night": dict(hot="#c01c12", paper="#e2c48c", ink="#1c1208", label="#d9b878", on_wood="#d9b878", enamel_ink="#ffdf9c", plate_ink="#ffdf9c", digit="#ffe0a4", digit_tenth="#8a1d10", drum="#1c1a18", drum_tenth="#d8b884", sign_paper="#d8bd88", sign_ink="#1c1208", quiet="#728578", lamp_off="#62676c", bar="#2c4437", wood=(96, 56, 26), paper_glows=.42, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]


@dataclass
class Place:
    """The dial of the speed, and the two castings beside it: the controller and the voltmeter for the battery, as large as scale says. The gears stand on a round plate whose middle lies below the screen. ledge is where the wood begins."""
    speed: Dial
    controller: tuple
    voltmeter: Dial
    scale: float
    plate: float
    numbers: list
    size: int
    ledge: int
    gears: tuple
    gear_plate: int
    gear_ring: int
    rim: int


PLACES = {
    "full": Place(Dial((800, 236), 180, SPEEDS, 48, size=27, title=("KM / H", -.34)), (290, 238), Dial((1310, 238), 166, CHARGES, 20, size=29, title=("BATTERY %", -.36), red=(0, .15)), 1.0, 116, POWERS, 27, 448, (800, 640), 158, 122, 18),
    "panel": Place(Dial((288, 148), 122, SPEEDS, 48, size=17, title=("KM / H", -.34)), (104, 312), Dial((472, 312), 76, CHARGES[::2], 20, size=15, written_at=.70, title=("%", -.38), red=(0, .15)), .46, 98, [POWERS[0], POWERS[2], POWERS[4], POWERS[6], POWERS[8]], 17, 424, (288, 640), 134, 102, 13),
}
CLOCK, OUTSIDE = Dial((538, 376), 50, HOURS, 60, sweep=180, size=17, written_at=.62), Dial((1062, 376), 50, DEGREES[::2], 12, size=17, written_at=.58, blue=FREEZING)
TURNED = 26
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
SIGN = -100, -55, 200, 110


def on_controller(share):
    return -130 + 260 * share


class Tram(Bench):
    name, title, fonts, themes, wheels = "tram", "OLD TRAM", {"Rokkitt": "rokkitt.ttf"}, THEMES, WHEELS
    family, weight, label_size, limit_to_the_end = "Rokkitt", 700, 13, True
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 battery 0 100 260 temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#2b2315", "#40361f", "#a32a16", "#2b231526"
    sidebar_trim, tile_view = "brass", (86, 34, 408)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 326), "speed"), PowerCounter=((290, 384), "value"), Battery=((1310, 322), "battery"), RangeCounter=((538, 92), "range"), Odometer=((425, 562), "total"), TripCounter=((1175, 562), "total"), SpeedLimit=((1062, 94), "limit")),
                  {name: (first + at * 54, 482) for first, names in ((290, LOW), (1148, HIGH)) for at, name in enumerate(names)}, 20, {"left": (538, 206), "right": (1062, 206)}, 28, (1016, 48, 92, 92), (700, 500, 50, 100), ((1464, 525), 100), (136, 525),
                  {"SpeedNeedle": ((800, 236), -130), "PowerNeedle": ((290, 238), -130), "BatteryNeedle": ((1310, 238), -130), "TemperatureNeedle": ((1062, 376), -130), "HourHand": ((538, 376), 0), "MinuteHand": ((538, 376), 0)},
                  warnings={"snow": (506, 482), "battery": (560, 482), "cup": (1040, 482), "tire": (1094, 482)}, warning_radius=20)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 214), "panel_speed"), PowerCounter=((104, 372), "panel_small"), Battery=((472, 364), "panel_small"), RangeCounter=((60, 62), "panel"), TripCounter=((288, 330), "panel"), Outside=((288, 392), "panel"), SpeedLimit=((516, 60), "panel_limit")),
                   {name: (288 + side * (112 + at * 44), 456) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 17, {"left": (60, 142), "right": (516, 142)}, 24, (477, 21, 78, 78), (202, 500, 43, 100), ((494, 540), 68), (82, 540),
                   {"SpeedNeedle": ((288, 148), -130), "PowerNeedle": ((104, 312), -130), "BatteryNeedle": ((472, 312), -130)},
                   warnings={"battery": (264, 456), "snow": (220, 456), "cup": (312, 456), "tire": (356, 456)}, warning_radius=17)

    def materials(self, theme):
        return {"cream": kind("#d9cfae", 0, .28, .6, more="m.colour*=.93+.12*cloud(p.xy*.01);"), "oak": kind("#7a4a22", 0, .32, .6, painted=True), "cast": kind("#b8893f", 1, .34, more="float w=cloud(p.xy*.05); m.colour*=.6+.55*w; m.rough+=.14*w;"),
                "enamel": kind("#10271f", 0, .10, 1, painted=True), "turned": kind("#d8ab58", 1, .20, grain=1, amount=.10), "sign": kind("#10271f", 0, .14, 1), "copper": kind("#c8743a", 1, .22)}

    def forged(self, theme, layout):
        full, place = layout.name == "full", PLACES[layout.name]
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("cream")
        self.wood(s, place, theme, layout.size, full)
        self.controller(s, place, theme)
        s.sink(place.speed, theme, self.write, "brass", place.rim, 24 if full else 17)
        self.casting(s, place.voltmeter.at, place.scale)
        s.sink(place.voltmeter, theme, self.write, "brass", 14 * place.scale, 12 * max(place.scale, .6), 8, 26 * place.scale)
        if full:
            for dial in (CLOCK, OUTSIDE):
                s.sink(dial, theme, self.write, "brass", 8, 16)
        high = {"PowerCounter": 33 * place.scale, "Battery": 20 * place.scale, "Odometer": 14, "TripCounter": 14 if full else 0}
        self.counter_windows(s, layout, "brass", 3 if full else 2.4, lambda name: high.get(name, 0))
        self.gear_plate(s, place)
        self.lamp_holes(s, layout, "brass", 5 if full else 4, 14)
        if not full:
            # Above the ledge the board lies lower.
            for x, y in layout.turns.values():
                s.code.append(f"h.x=max(h.x,-ext(disc(q-{v2(x, y)},{layout.turn_radius - .5}),p.z,9.,60.,.5));")
        k = layout.window[1] / 100
        for x, y in (layout.doors, layout.window[0]):
            left, top, wide, high = x + SIGN[0] * k, y + SIGN[1] * k, SIGN[2] * k, SIGN[3] * k
            s.parts.append((f"sign at {x}", "box", (left, top, wide, high)))
            s.box(left, top, wide, high, 0, 24, "brass", 12 * k, 4 * k)
            s.box(left + 7 * k, top + 7 * k, wide - 14 * k, high - 14 * k, 0, 26, "sign", 8 * k, 1)
        for name, at, colour in self.titles(layout):
            s.over += self.label(name, at, theme[colour], self.label_size if full else 12)
        return s

    def wood(self, s, place, theme, size, full):
        """The ledge below, and on the wide screen a strip above."""
        width, height = size
        boards = [(place.ledge, height - place.ledge)] + ([(0, 28)] if full else [])
        for top, high in boards:
            s.box(-20, top - (20 if not top else 0), width + 40, high + 18 if not top else high + 24, -10, 14, "oak", 6, 6)
        shape = "".join(rect(0, top, width, high) for top, high in boards)
        s.print(f'<defs><clipPath id="wood">{shape}</clipPath></defs><g clip-path="url(#wood)">{walnut(theme["wood"], width, height)}</g>')

    def casting(self, s, at, k):
        """Heavy brass with a lug for every bolt."""
        s.parts.append((f"casting at {at[0]}", "circle", (*at, 196 * k)))
        for turned in range(30, 390, 60):
            x, y = point(at, 194 * k, turned)
            s.disc(x, y, 24 * k, 0, 20 * k, "cast", 6 * k)
            s.screw(x, y, 11 * k, 20 * k, "brass", turned)
        s.disc(*at, 196 * k, 0, 26 * k, "cast", 9 * k)

    def controller(self, s, place, theme):
        """An enamel ring, along whose edge a band grows with the power, and a plate with a copper contact for every step of the crank."""
        C, k = place.controller, place.scale
        self.casting(s, C, k)
        s.ring(*C, 176 * k, 186 * k, 0, 33 * k, "brass", 4 * k)
        s.disc(*C, 177 * k, 0, 29 * k, "enamel", 1)
        light = theme["enamel_ink"]
        drawn = bent(C, 168 * k, on_controller(0), on_controller(1), 9 * k, theme["bar"])
        outer, ring = 161 * k, place.plate * k + (161 - place.plate) * k * .47
        drawn += "".join(self.write(text, point(C, ring, on_controller(share)), place.size, light, turned=on_controller(share)) for share, text in place.numbers)
        drawn += ticks(C, outer, outer - 8 * max(k, .6), [on_controller(at / 32) for at in range(33)], 2.4 * max(k, .6), light)
        s.print(drawn, shines=True)
        inner = place.plate / 116 * k
        s.ring(*C, 110 * inner, 116 * inner, 0, 36 * k, "brass", 2 * k)
        s.disc(*C, 111 * inner, 0, 33 * k, "turned", 1)
        for at in range(CONTACTS):
            x, y = point(C, 95 * inner, on_controller(at / (CONTACTS - 1)))
            with s.near(x, y, 10 * inner):
                s.disc(x, y, 7.2 * inner, 30 * k, 41 * k, "copper", 3 * k)
        s.code.append(f"{{ vec2 e=q-{v2(*C)}; float a=atan(e.y,e.x); h=U(h,vec2(ext(length(e)-{60 * inner:.1f}-{3 * inner:.1f}*clamp(cos(a*20.)*1.6,-1.,1.),p.z,{20 * k:.1f},{42 * k:.1f},2.)*.7,{s.of('cast')}.)); }}")
        s.disc(*C, 46 * inner, 30 * k, 56 * k, "turned", 5 * k)
        s.over += self.write("KW", point(C, 86 * inner, 180), max(20 * inner, 12), theme["plate_ink"])

    def gear_plate(self, s, place):
        r = place.gear_plate
        s.disc(*place.gears, r, 0, 26, "cast", 6)
        s.disc(*place.gears, r - 10, 0, 28, "sign", 1)

    def titles(self, layout):
        names = (("RangeCounter", "RANGE KM", "label"), ("TripCounter", "TRIP KM", "on_wood" if layout.name == "full" else "label")) + ((("Odometer", "TOTAL KM", "on_wood"),) if layout.name == "full" else (("Outside", "OUTSIDE \u00b0C", "label"),))
        for name, text, colour in names:
            x, y, w, _ = layout.counters[name][1]
            yield text, (x + w / 2, y - 14), colour

    def gear(self, letter, width, height, theme, chosen):
        """The letters stand in an arc on the plate, and a brass lever points to the chosen one. Its hub lies below the screen."""
        full = width > 45
        place, at = PLACES["full" if full else "panel"], GEARS.index(letter) - 1.5
        turned, hub = at * TURNED, place.gears[1] - (self.full if full else self.panel).gears[1] - height / 2
        x, y = point((-at * width, hub), place.gear_ring, turned)
        sign = self.write(letter, (x, y), 44 if full else 36, LIT if chosen else theme["quiet"], turned=turned)
        if not chosen:
            return sign
        size = 4 * int(width), int(height)
        s = Forge(size, dict(self.light(theme), eye="700."), exposure=1.05)
        middle, reach = (size[0] / 2, hub + height / 2), place.gear_ring - (26 if full else 22)
        along = lambda far, beside: (point(middle, far, turned)[0] + beside * math.cos(math.radians(turned)), point(middle, far, turned)[1] + beside * math.sin(math.radians(turned)))
        s.poly([along(0, -9), along(reach, -5), along(reach, 5), along(0, 9)], 0, 12, "brass", 2, 3)
        s.disc(*along(reach - 6, 0), 9, 0, 16, "brass", 5)
        lever = shown(s.picture(f"tram-lever-{'full' if full else 'panel'}-{letter}-{theme['shines']}", 60, cut=True), 0, 0, *size)
        return f'<g transform="translate({-size[0] / 2 - at * width} {-height / 2})">{lever}</g>' + shining(sign)

    def hands(self, layout, theme):
        light, night, place, name = self.light(theme), theme["shines"], PLACES[layout.name], layout.name
        red = lambda part, length, wide, hub, tail=.17: hand(f"tram-{name}-{part}-{night}", length, wide, hub, light, "#c8281a", "brass", .9 if night else None, tail, .35)
        speed, battery = place.speed.radius, place.voltmeter.radius
        found = {"SpeedNeedle": red("speed", speed * .88, speed * .045, speed * .085), "BatteryNeedle": red("battery", battery * .86, battery * .048, battery * .09), "PowerNeedle": self.crank(place, light, f"tram-{name}-crank-{night}")}
        if name == "full":
            found |= {"HourHand": red("hour", 27, 4.6, 4.4, .12), "MinuteHand": red("minute", 42, 3.6, 4.4, .12), "TemperatureNeedle": red("outside", 42, 3.4, 4.6)}
        return found

    def bars(self, layout, theme):
        place, full = PLACES[layout.name], layout.name == "full"
        dial, k = place.speed, place.scale
        red = self.red_scale(dial, (dial.edge, dial.edge - .055), dial.edge - .10, (1.6, 3.6) if full else (1.2, 2.6), theme["hot"], band=(.972, dial.radius * .05))
        return {"LimitLine": red}

    def crank(self, place, light, name):
        """A flat arm of brass with a pointer, and an upright handle of turned wood."""
        k = place.scale * place.plate / 116
        reach = 161 * place.scale - 15 * k

        def build(s, hub):
            x, y = hub
            s.poly([(x - 17 * k, y + 40 * k), (x - 11 * k, y - 112 * k), (x + 11 * k, y - 112 * k), (x + 17 * k, y + 40 * k)], 0, 14 * k, "brass", 5 * k, 5 * k)
            s.poly([(x - 9 * k, y - 108 * k), (x - 1.2, y - reach), (x + 1.2, y - reach), (x + 9 * k, y - 108 * k)], 0, 10 * k, "brass", .8, 2 * k)
            s.disc(x, y, 25 * k, -2, 22 * k, "brass", 6 * k)
            s.screw(x, y, 13 * k, 22 * k, "steel", 30)
            s.disc(x, y - 92 * k, 30 * k, 2, 20 * k, "brass", 5 * k)
            s.disc(x, y - 92 * k, 26 * k, 12 * k, 52 * k, "knob", 18 * k)
            s.ring(x, y - 92 * k, 9 * k, 13 * k, 42 * k, 53 * k, "brass", 1.5 * k)
        return made_hand(name, light, math.ceil(30 * k) + 4, math.ceil(reach) + 4, math.ceil(40 * k) + 4, {"knob": kind("#4a1d0e", 0, .10, 1)}, build)

    def scene(self, theme):
        """Two enamel signs: letters for the doors, and seven bars that rise with the distance."""
        places = door_places(60, 44)
        sign = lambda name, colour: self.write(DOORS[name], places[name], 31, colour)
        bar = lambda step, colour: rect(-82 + step * 24.5, 23 - 22 - step * 5, 16, 22 + step * 5, fill=colour, rx=2)
        behind = "".join(bar(step, theme["bar"]) for step in range(STEPS)) + self.label("GAP AHEAD", (0, 36), theme["on_wood"], 14)
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["quiet"]) for name in places), {name: self.alarm(DOORS[name], places[name], (54, 39)) for name in places}, [shining(bar(step, LIT)) for step in range(STEPS)], area=(-90, -46, 180, 92))


if __name__ == "__main__":
    Tram().main(*sys.argv[1:])
