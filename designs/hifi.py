"""Builds the hi-fi look, after amplifiers of the 1970s, into build/hifi/ui: lit meters behind glass, piano keys and a thick knob in brushed metal, with walnut at the sides."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BOTH_SIDES, SPEEDS, Dial, RedScale
from drawing import SHADOW, icon, kilowatts_at, light, path, rect, shining, ticks, written
from drawn_look import LAMP_COLOURS, Bars, DrawnLook, Layout
from forge import SHADE, Forge, Real, brighter, far_hand, hand, kind, v2
from number_drums import NumberDrums
from round_window import Scene
from segments import DIGIT, digit
from vintage_pictures import point, walnut

# The kilometres stand on drums, as on a tape deck. Everything else glows in tubes, as on a tuner.
WHEELS = Wheels("hifi", {"speed": (42, 76), "panel_speed": (29, 48), "value": (21, 36), "panel_value": (18, 30), "drum": (20, 33), "panel_drum": (17, 27), "panel": (18, 30), "limit": (21, 34), "panel_limit": (19, 32)},
                {"Odometer": dict.fromkeys(range(6), "drum") | {6: "tenth"}, "TripCounter": dict.fromkeys(range(4), "drum") | {4: "tenth"}}, {"Odometer": (6, "dot", .40), "TripCounter": (4, "dot", .40)}, fades=True, turning=("Odometer", "TripCounter"))
DOORS = dict(zip(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"), ("FL", "F", "FR", "RL", "T", "RR")))
SPEED, SMALL, OUTSIDE, MOST_SPEED, STEPS = 52.5, 37, 130, 240, 7
# The rows of lamps with the warnings below them, on both sides of the wide screen.
LAMP_ROWS = 434, 488, 542
RED, GREEN, AMBER = "#ff2c1c", "#35e07a", "#ffae3c"


@dataclass
class Meter:
    """Its glass as left, top, width and height, the hub its needle turns around, the radius of the scale, and that of the black cover the needle comes out from."""
    glass: tuple
    hub: tuple
    scale: int
    cover: int
    edge: int
    size: int


METERS = {"full": dict(speed=Meter((530, 36, 540, 250), (800, 400), 276, 204, 16, 23), power=Meter((98, 56, 372, 210), (284, 350), 224, 158, 16, 20), battery=Meter((1130, 56, 372, 210), (1316, 350), 224, 158, 16, 20)),
          "panel": dict(speed=Meter((40, 24, 496, 216), (288, 318), 238, 190, 12, 20), power=Meter((36, 273, 232, 115), (152, 452), 142, 102, 10, 14), battery=Meter((308, 273, 232, 115), (424, 452), 142, 102, 10, 14))}
CELLS = {"full": ((62, 40), (64, 42)), "panel": ((38, 30), (48, 34))}
KEY = {"full": (62, 104), "panel": (44, 46)}
ROUND = 96
DAY = BOTH_SIDES | dict(size1=".40,.18", colour1="3.6,3.55,3.5", size2=".40,.18", colour2="3.6,3.55,3.5", room=".040,.042,.048", ceiling=".55,.56,.58", eye="900.")
NIGHT = brighter(BOTH_SIDES | dict(size1=".40,.12", colour1=".55,.62,.78", size2=".40,.12", colour2=".55,.62,.78", room=".010,.011,.015", ceiling=".05,.055,.07", eye="900."), 2.4)
THEMES = {"Day": dict(paper=("#fff3cf", "#f4e3b4", "#dcc184"), ink="#231d14", red="#d8281a", hot="#ff3a24", lit="#74f5dd", ghost=.07, on_drum="#f3e9d4", tenth="#14110c", drum="#24262a", drum_tenth="#efe6d2", label="#14171a", letter="#17191b", lamp_off="#62696e", wood=(150, 92, 52), shines=False),
          "Night": dict(paper=("#5cc8ff", "#1595d6", "#0a5f95"), ink="#e9f7ff", red="#ff3a1c", hot="#ff3a1c", lit="#74f5dd", ghost=.05, on_drum="#e2eef4", tenth="#0d1216", drum="#1a1f24", drum_tenth="#a9bcc6", label="#9fb6c4", letter="#dfe8f2", lamp_off="#62696e", wood=(104, 62, 36), shines=True)}


def words(text, at, size, colour, weight=700, turned=0, anchor="middle"):
    return written(text, at, size, colour, "Josefin", weight, turned=turned, anchor=anchor)


def bent(at, r, a, b, wide, colour):
    """A band that follows a circle around a point, from a to b degrees."""
    (x1, y1), (x2, y2) = point(at, r, a), point(at, r, b)
    return path(f"M{x1:.1f} {y1:.1f}A{r:.1f} {r:.1f} 0 0 1 {x2:.1f} {y2:.1f}", fill="none", stroke_width=round(wide, 2), stroke=colour)


PANEL_PLACES = {name: (171 + at % 6 * 47, 541 + 38 * (at // 6)) for at, name in enumerate(("snow", "low", "side", "high", "fog", "cup", "battery", "hold", "wheel", "belt", "brake", "tire"))}
PANEL_WARNINGS = {name: PANEL_PLACES.pop(name) for name in ("snow", "battery", "cup", "tire")}
PANEL_LAMPS = PANEL_PLACES


class HiFi(RedScale, NumberDrums, Real, DrawnLook):
    sidebar_trim, tile_view, sidebar_board = "chrome", (530, 20, 540), "walnut"
    name, title, fonts, themes, wheels = "hifi", "HI-FI AMPLIFIER", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED:.0f} power -80 80 {2 * SMALL} battery 0 100 {2 * SMALL} temperature -20 40 {2 * OUTSIDE}"
    room_for_light, limit_to_the_end = 4, True
    front, quiet, mark = "#fff1dc", "#f0d9bb", "#ffb45a"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 247), "speed"), SpeedLimit=((800, 357), "limit"), PowerCounter=((284, 218), "value"), Battery=((1274, 232), "value"), RangeCounter=((1358, 232), "value"), Odometer=((376, 357), "drum"), TripCounter=((1224, 357), "drum")),
                  {name: (800 + side * 424 + (84 * (at % 2) - 42), LAMP_ROWS[at // 2]) for side, names in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(names)}, 21, {"left": (624, 356), "right": (976, 356)}, 25,
                  (744, 330, 112, 52), (660, 431, 70, 108), ((1044, 485), 74), (556, 485),
                  {"SpeedNeedle": ((800, 400), -SPEED), "PowerNeedle": ((284, 350), -SMALL), "BatteryNeedle": ((1316, 350), -SMALL), "TemperatureNeedle": ((1416, 436), -OUTSIDE), "HourHand": ((184, 436), 0), "MinuteHand": ((184, 436), 0)},
                  warnings={name: (800 + side * 424 + away, LAMP_ROWS[2]) for side, names in ((-1, ("snow", "battery")), (1, ("cup", "tire"))) for name, away in zip(names, (-42, 42))})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 163), "panel_speed"), SpeedLimit=((288, 214), "panel_limit"), PowerCounter=((152, 371), "panel_value"), Battery=((424, 371), "panel_value"), TripCounter=((288, 501), "panel_drum"), Outside=((70, 569), "panel"), RangeCounter=((506, 569), "panel")),
                   PANEL_LAMPS, 16, {"left": (74, 54), "right": (502, 54)}, 20,
                   (252, 193, 72, 42), (192, 410, 48, 50), ((488, 466), 62), (88, 466),
                   {"SpeedNeedle": ((288, 318), -SPEED), "PowerNeedle": ((152, 452), -SMALL), "BatteryNeedle": ((424, 452), -SMALL)}, warnings=PANEL_WARNINGS)

    def shapes(self, theme):
        return "<defs>" + light("weak", 2.4) + SHADOW + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), {"front": kind("#dcdde0", 1, .42, grain=4, amount=.05, painted=True), "walnut": kind("#7a5236", 0, .34, .7, painted=True), "paper": kind(theme["paper"][1], 0, .6, .25, painted=True), "frame": kind("#101113", 0, .25, .6),
            "knob": kind("#d4d6d8", 1, .22, grain=1, amount=.12), "key": kind("#d4d6d8", 1, .26, grain=3, amount=.10), "knurl": kind("#a9abae", 1, .26), "window": kind("#08090a", 0, .18, .8, painted=True), "push": kind("#1a1b1d", 0, .24, .6, painted=True)}, .75 if night else .10, 1.2 if night else 1.75)
        s.board("front")
        cheek = 46 if full else 13
        for x in (0, width - cheek):
            s.box(x - 8, -20, cheek + 16, height + 40, -20, 40 if full else 24, "walnut", 8, 8 if full else 5)
            s.print(f'<g transform="translate({x + cheek} 0) rotate(90)">{walnut(theme["wood"], height, cheek)}</g>')
        if full:
            for x in (74, 1526):
                for y in (28, 572):
                    s.screw(x, y, 9, 0, "steel", 30)
        meters = METERS[layout.name]
        even = lambda count: [at / count for at in range(count + 1)]
        self.meter(s, theme, meters["speed"], SPEED, [(value / MOST_SPEED, value) for value in range(0, MOST_SPEED + 1, 20)], even(48), [], "KM / H")
        self.meter(s, theme, meters["power"], SMALL, [(at / 8, kilowatts_at(at * 20 - 80)) for at in range(9)], even(32), [], "POWER KW" if full else "")
        self.meter(s, theme, meters["battery"], SMALL, [(value / 100, value) for value in range(0, 101, 20)], even(20), [(0, .15)], "BATTERY" if full else "")
        for places, (wide, tall) in zip((layout.lamps | layout.warnings, layout.turns), CELLS[layout.name]):
            for x, y in places.values():
                edge = 5 if full else 3
                lift = 0 if full or places is not layout.turns else -6
                s.box(x - wide / 2 - edge, y - tall / 2 - edge, wide + 2 * edge, tall + 2 * edge, lift - 4, lift + 7, "chrome", 8 if full else 6, 3 if full else 2)
                s.box(x - wide / 2, y - tall / 2, wide, tall, lift - 4, lift + 8, "window", 5, .5)
        for _, (x, y), room, tall in self.windows(layout):
            s.slot((x - room / 2, y - tall / 2 - 1, room, tall), "chrome", 4 if full else 3, 5, 5, "window", 5)
        self.keys(s, layout, theme)
        k = layout.window[1] / 100
        for x, y in (layout.doors, layout.window[0]):
            s.box(x - 100 * k, y - 82 * k, 200 * k, 164 * k, -4, 8, "frame", 10 if full else 8, 4 if full else 3)
        for at in self.door_places().values():
            s.box(layout.doors[0] + (at[0] - 27) * k, layout.doors[1] + (at[1] - 31) * k, 54 * k, 62 * k, 0, 15, "push", 5, 3)
        if full:
            self.round_dials(s, theme)
        return s

    def windows(self, layout):
        """The counters in windows of their own, as (title, middle, width, height)."""
        full = layout.name == "full"
        for name, title, room in (("Odometer", "TOTAL KM", 172), ("TripCounter", "TRIP KM", 172 if full else 124), ("Outside", "\u00b0C", 72), ("RangeCounter", "RANGE KM", 72)):
            if name in layout.counters and not (full and name == "RangeCounter"):
                x, y, w, h = layout.counters[name][1]
                yield title, (x + w / 2, y + h / 2), room, h + (9 if full else 4)

    def background(self, theme, layout):
        """With the writing on metal and on the covers, which stays sharp this way, and with the dark panes of the arrows that stand in the meter."""
        full = layout.name == "full"
        label = lambda title, at: words(title, at, 13 if full else 11, theme["label"])
        titles = "".join(label(title, (x, y - tall / 2 - (15 if full else 8))) for title, (x, y), _, tall in self.windows(layout))
        if full:
            titles += label("DOORS", (layout.doors[0], 408)) + label("GAP AHEAD", (layout.window[0][0], 408)) + label("CLOCK", (184, 561)) + label("OUTSIDE \u00b0C", (1416, 561))
            titles += words("KW", (284, 250), 15, theme["lit"], 600) + words("%", (1274, 257), 13, theme["lit"], 600) + words("KM", (1358, 257), 13, theme["lit"], 600)
        else:
            wide, tall = CELLS["panel"][1]
            titles += "".join(rect(x - wide / 2, y - tall / 2, wide, tall, fill="#0b0c0e", rx=5) for x, y in layout.turns.values())
        return super().background(theme, layout) + titles

    def meter(self, s, theme, meter, reach, marks, minor, hot, title):
        """A lit paper scale behind glass. The black cover at its foot hides the hub, and the numbers stand on it."""
        x, y, w, h = meter.glass
        (cx, cy), r, k = meter.hub, meter.scale, meter.scale / 276 if reach > 40 else meter.scale / 224
        e, ink, paper = meter.edge, theme["ink"], theme["paper"]
        s.parts.append((f"meter at {cx}", "box", (x - e, y - e, w + 2 * e, h + 2 * e)))
        s.box(x - e, y - e, w + 2 * e, h + 2 * e, -10, 20 if e > 12 else 14, "frame", 14 if e > 12 else 10, e / 2)
        s.code.append(f"h.x=max(h.x,-ext(box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},6.),p.z,-40.,60.,1.));")
        s.box(x - 2, y - 2, w + 4, h + 4, -20, -6, "paper", 4, .4)
        on = lambda share: -reach + 2 * reach * share
        lamp = f'<radialGradient id="p{cx}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{y + h * .95}" r="{w * .62}"><stop offset="0" stop-color="{paper[0]}"/><stop offset=".55" stop-color="{paper[1]}"/><stop offset="1" stop-color="{paper[2]}"/></radialGradient>'
        s.print(f"<defs>{lamp}</defs>" + rect(x - 3, y - 3, w + 6, h + 6, fill=f"url(#p{cx})"), shines=True)
        drawn = bent(meter.hub, r, on(0), on(1), 3 * k, ink) + "".join(bent(meter.hub, r + 8 * k, on(a), on(b), 9 * k, theme["red"]) for a, b in hot)
        drawn += ticks(meter.hub, r + 12 * k, r, [on(share) for share in minor], 1.8 * k, ink) + ticks(meter.hub, r + 20 * k, r, [on(share) for share, _ in marks], 3.6 * k, ink)
        drawn += "".join(words(value, point(meter.hub, r + 37 * k, on(share)), meter.size, ink if theme["shines"] or not any(a <= share <= b for a, b in hot) else theme["red"], turned=on(share)) for share, value in marks)
        if title:
            drawn += words(title, (cx, cy - (r + meter.cover) / 2), 15, ink, 600)
        s.print(drawn)
        s.glow += drawn
        s.add(f"ext(max(disc(q-{v2(*meter.hub)},{meter.cover}.),box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2 - 1, h / 2)},6.)),p.z,-20.,{15 if e > 12 else 9}.,4.)", "frame", meter.hub)

    def keys(self, s, layout, theme):
        """Piano keys for the gears, a little tilted."""
        left, top, step, tall = layout.gears
        wide, high = KEY[layout.name]
        edge = 8 if layout.name == "full" else 5
        s.box(left - edge, top - edge + 1, 4 * step + 2 * edge, tall + 2 * edge - 2, -4, 8, "frame", 10, 4 if edge > 5 else 3)
        for at in range(4):
            x, y = left + (at + .5) * step, top + tall / 2
            s.code.append(f"{{ vec3 c=vec3(q-{v2(x, y)},p.z); c.z+=c.y*-.12; h=U(h,vec2(ext(box(c.xy,{v2(wide / 2, high / 2)},5.),c.z,0.,{24 if edge > 5 else 16}.,4.)*.95,{s.of('key', (x, y))}.)); }}")

    def round_dials(self, s, theme):
        ivory, shines = "#f0e6cf", dict(shines=True)
        clock, outside = self.full.needles["HourHand"][0], self.full.needles["TemperatureNeedle"][0]
        on = lambda value: -OUTSIDE + 2 * OUTSIDE * (value + 20) / 60
        for at in (clock, outside):
            s.ring(*at, ROUND, ROUND + 9, -4, 9, "chrome", 3)
            s.disc(*at, ROUND, -4, 5, "window", .5)
            s.parts.append((f"dial at {at[0]}", "circle", (*at, ROUND + 9)))
        s.print(ticks(clock, 91, 82, range(0, 360, 6), 1.6, ivory) + ticks(clock, 91, 76, range(0, 360, 30), 4, ivory) + "".join(words(hour, point(clock, 60, hour * 30), 23, ivory) for hour in range(1, 13)), **shines)
        s.print(ticks(outside, 93, 86, [on(value) for value in range(-20, 41, 5)], 2.4, ivory) + "".join(words(str(value).replace("-", "\u2212"), point(outside, 72, on(value)), 18, ivory) for value in range(-20, 41, 10)), **shines)
        s.code.append(f"{{ vec2 e=q-{v2(*outside)}; float a=atan(e.y,e.x); float d=length(e)-54.-1.1*cos(a*60.); h=U(h,vec2(ext(d,p.z,0.,34.,4.)*.8,{s.of('knurl')}.)); }}")
        s.disc(*outside, 47, 0, 38, "knob", 2)

    def finish_sidebar(self, board, width, height):
        board.print(f'<g transform="translate({width} 0) rotate(90)">{walnut(self.themes["Day"]["wood"], height, width)}</g>')

    def scale_number(self, text, at, size, colour):
        """Red numbers would be hard to read on the blue paper at night."""
        return words(text, at, size, THEMES["Night"]["ink"] if colour == THEMES["Night"]["hot"] else colour)

    def bars(self, layout, theme):
        """The red zone of a level meter begins where the car is too fast, and the frame of the meter gets a red rim once it is."""
        meter, power = METERS[layout.name]["speed"], METERS[layout.name]["power"]
        k, small, r = meter.scale / 276, power.scale / 224, meter.scale
        zone = self.red_scale(Dial(meter.hub, r, SPEEDS, 48, SPEED, meter.size, (r + 37 * k) / r, turned=True), (1, (r + 12 * k) / r), (r + 20 * k) / r, (1.8 * k, 3.6 * k), theme["hot"], band=(1 + 1.5 * k / r, 7 * k))
        (x, y, w, h), e = meter.glass, meter.edge
        x, y, w, h = x - e, y - e, w + 2 * e, h + 2 * e
        return {"LimitLine": zone, "TooFastSign": Bars([((x - 5, y - 5, w + 10, h + 10), "too_fast")], {"too_fast": shining(rect(5 + e / 2, 5 + e / 2, w - e, h - e, fill="none", stroke="#ff2a18", stroke_width=e * .45, rx=10))})}

    def cell_of(self, name, radius):
        """Arrows and lamps have panes of their own size on each screen."""
        layout = "full" if radius in (self.full.lamp_radius, self.full.turn_radius) else "panel"
        return CELLS[layout][name in ("left", "right")]

    def lamp_size(self, radius):
        wide, tall = self.cell_of("left" if radius in (self.full.turn_radius, self.panel.turn_radius) else "low", radius)
        room = self.room_for_light if radius > 17 else 3
        return wide + 2 * room, tall + 2 * room

    def lamp(self, name, radius, theme, on):
        mark = icon(name, (0, 0), radius * 1.42, LAMP_COLOURS[name] if on else theme["lamp_off"])
        return shining(mark) if on else mark

    def gear(self, letter, width, height, theme, chosen):
        """The chosen key is pressed down, so it lies in the shadow of the others, and its small lamp shines."""
        wide, high = KEY["full" if height > 80 else "panel"]
        foot = high / 2 - high * .14
        bar = rect(-wide * .24, foot, wide * .48, max(4, high * .06), fill=AMBER if chosen else "#2a2c2e", rx=2)
        shade = rect(-wide / 2, -high / 2, wide, high, fill="#0b0c0e", opacity=.72, rx=5) if chosen else ""
        return shade + (shining(bar) if chosen else bar) + words(letter, (0, -high * .05), high * (.38 if height > 80 else .52), "#ffc98a" if chosen else theme["letter"])

    def limit(self, width, height, theme, known):
        line = 7 if width > 80 else 4
        return rect(line / 2 + 1 - width / 2, line / 2 + 1 - height / 2, width - line - 2, height - line - 2, fill="#08090a", stroke=RED if known else "#3a2420", stroke_width=line, rx=7)

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return words(sign, (0, height * .05), round(height * .92, 1), theme["on_drum" if face == "drum" else face])
        return digit(sign, height * DIGIT, theme["lit"], theme["ghost"])

    def between(self, sign, kind, width, height, theme):
        return words(sign, (0, height * .05), round(height * .92, 1), theme["on_drum"])

    def wheel(self, width, height, theme, face):
        return super().wheel(width, height, theme, face) if face else ""

    def hands(self, layout, theme):
        meters, night, light_ = METERS[layout.name], theme["shines"], self.light(theme)
        red = kind("#c8281a", 0, .4, more="m.shine=vec3(1.2,.10,.03);" if night else "")
        plain = kind("#1a1410" if not night else "#ffffff", 0, .4, more="m.shine=vec3(.8,.9,1.);" if night else "")
        rod = lambda name, inner, outer, half, enamel: far_hand(f"hifi-{layout.name}-{name}-{night}", inner, outer, half, light_, enamel)
        speed, power = meters["speed"], meters["power"]
        found = {"SpeedNeedle": rod("speed", speed.cover + 2, speed.scale + 14, 2.4, red), "PowerNeedle": rod("small", power.cover + 2, power.scale + (12 if layout.name == "full" else 8), 1.9 if layout.name == "full" else 1.5, plain)}
        found["BatteryNeedle"] = found["PowerNeedle"]
        if layout.name == "full":
            one = lambda name, length, wide: hand(f"hifi-{name}-{night}", length, wide, 11, light_, "#e0341f", "chrome", .8 if night else None, .0, .5)
            found |= {"HourHand": one("hour", 46, 8), "MinuteHand": one("minute", 76, 6), "TemperatureNeedle": rod("outside", 16, 44, 2.6, red)}
        return found

    def door_places(self):
        return {name: ((at % 3 - 1) * 62, (at // 3 - .5) * 72) for at, name in enumerate(DOORS)}

    def scene(self, theme):
        """Square keys that light up red for an open door, and the bars of a level meter for the distance, the near ones in amber."""
        places = self.door_places()
        sign = lambda name, colour: words(DOORS[name], (places[name][0], places[name][1] + 3), 26, colour)
        lit = lambda name: shining(rect(places[name][0] - 22, places[name][1] - 26, 44, 52, fill=RED, rx=5)) + sign(name, "#ffffff")
        bar = lambda step, fill: rect(-78, 57 - step * 21, 156, 14, fill=fill, rx=3)
        return Scene(self.shapes(theme), "".join(bar(step, "#24282b") for step in range(STEPS)), "".join(sign(name, "#a9adb0") for name in DOORS), {name: lit(name) for name in DOORS},
                     [shining(bar(step, AMBER if step < 2 else GREEN)) for step in range(STEPS)], area=(-92, -76, 184, 152))


if __name__ == "__main__":
    HiFi().main(*sys.argv[1:])
