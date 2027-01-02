"""Builds the dome look, after an American luxury car of 1960, into build/dome/ui: every instrument under one dome of glass, in turquoise padding, with push buttons and rows of paddles."""
import math
import sys

from assembly import FULL, PANEL, Wheels
from bench import ICE, sectors
from drawing import SHADOW, circle, light, path, point, rect, shining, ticks, type_
from drawn_look import Bars, DrawnLook, Layout
from forge import SHADE, Forge, Real, brighter, far_hand, hand, kind, v2
from number_drums import NumberDrums
from round_window import Scene
from too_fast import LIMIT_LINES

WHEELS = Wheels("dome", {"speed": (44, 78), "panel_speed": (31, 54), "total": (18, 29), "small": (15, 25), "limit": (28, 44), "panel_limit": (20, 35), "tiny": (13, 21), "panel": (20, 32)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "TireCounter": (1, "dot", .42)})
# The middle of the dome and the radius of its glass. Everything under it is measured for the large one.
DOMES, DRAWN_FOR = {"full": ((800, 500), 462), "panel": ((288, 296), 262)}, 462
SPEED, MOST_SPEED = 84, 240
WINDOW, WINDOW_TURNED, OUTSIDE, CLOCK_RADIUS = 24, 55, 120, 104
CLOCK, OUTSIDE_AT = (144, 456), (1456, 456)
DOORS, DISTANCES = ("FL", "F", "FR", "RL", "T", "RR"), tuple("1234567")
OPEN = "left_front", "hood", "right_front", "left_back", "trunk", "right_back"
PADDLES, PADDLE_HIGH, GLASS = 224, 70, 4.5
HUB = {"full": 112, "panel": 126}
BUTTON = {"full": (42, 38), "panel": (39, 40)}
SIDES = -1, 1
RED = "#ff3b24"
DAY = dict(light1="-.45,-.72,.60", size1=".55,.18", colour1="5.2,5.1,5.0", light2=".94,-.05,.55", size2=".09,.6", colour2="2.8,3.0,3.4", room=".040,.042,.048", ceiling=".55,.56,.58", eye="900.", soft="true")
NIGHT = brighter(dict(light1="-.45,-.72,.60", size1=".55,.10", colour1=".75,.85,1.05", light2=".94,-.05,.55", size2=".07,.6", colour2=".7,.8,1.1", room=".010,.011,.015", ceiling=".05,.055,.07", eye="900.", soft="true"), 2.4)
THEMES = {
    "Day": dict(lit="#f4f3ec", ink="#17191b", pane="#eceadd", chosen="#ffd27a", bowl="#aeb2b6", quiet="#9fb2b3", hand="#f2efe4", tenth="#8a1d10", drum="#2b3034", drum_tenth="#e9e3d2", lamp_off="#6f787a", shines=False),
    "Night": dict(lit="#7dfbe6", ink="#06211f", pane="#4fb8a8", chosen="#7dfbe6", bowl="#26383c", quiet="#8ab8b4", hand="#8ff5e2", tenth="#06211f", drum="#152426", drum_tenth="#4fb8a8", lamp_off="#59656a", shines=True),
}


def on_speed(value):
    return -SPEED + 2 * SPEED * value / MOST_SPEED


def on_window(side, share):
    return side * WINDOW_TURNED - WINDOW + 2 * WINDOW * share


def on_outside(value):
    return -OUTSIDE + 2 * OUTSIDE * (value + 20) / 60


def bent(at, r, a, b, wide, colour):
    """A band that follows a circle around a point, from a to b degrees."""
    (x1, y1), (x2, y2) = point(at, r, a), point(at, r, b)
    return path(f"M{x1:.1f} {y1:.1f}A{r:.1f} {r:.1f} 0 {int(b - a > 180)} 1 {x2:.1f} {y2:.1f}", fill="none", stroke_width=round(wide, 2), stroke=colour)


def paddle(names, number):
    """The middle and the width of one paddle in its row, which is drawn around (0, 0)."""
    step = PADDLES / len(names)
    return -PADDLES / 2 + (number + .5) * step, step - 5


def sign_on_a_paddle(names, number, colour):
    return type_(names[number], (paddle(names, number)[0], 1), 17, colour, 600, 88)


def glass_of_a_paddle(names, number, colour):
    middle, width = paddle(names, number)
    return rect(middle - width / 2 + GLASS, GLASS - PADDLE_HIGH / 2, width - 2 * GLASS, PADDLE_HIGH - 2 * GLASS, fill=colour, rx=3)


def lit_paddle(names, number, pane, ink):
    return shining(glass_of_a_paddle(names, number, pane)) + sign_on_a_paddle(names, number, ink)


def dark_paddles(names):
    return "".join(glass_of_a_paddle(names, number, "#101214") + sign_on_a_paddle(names, number, "#8f9a9c") for number in range(len(names)))


class Dome(NumberDrums, Real, DrawnLook):
    sidebar_trim, tile_view = "chrome", (430, 20, 740)
    name, title, fonts, themes, wheels = "dome", "GLASS DOME", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -80 80 {2 * WINDOW} battery 0 100 {2 * WINDOW} temperature -20 40 {2 * OUTSIDE}"
    room_for_light, limit_to_the_end = 4, True
    front, quiet, mark = "#f4f3ec", "#cfe3e4", "#ffd27a"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 476), "speed"), SpeedLimit=((800, 355), "limit"), Odometer=((800, 236), "total"), TripCounter=((800, 540), "small"), RangeCounter=((946, 466), "small"), TireCounter=((654, 466), "small"), PowerCounter=((654, 408), "small"), Battery=((946, 408), "small")),
                  {name: (800 + side * (258 + 54 * at), 546) for side, names in zip(SIDES, (("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(names)}, 19, {"left": (144, 112), "right": (1456, 112)}, 30,
                  (737, 325, 126, 60), (706, 270, 47, 40), ((1456, 263), 100), (144, 263),
                  {"SpeedNeedle": ((800, 500), -SPEED), "PowerNeedle": ((800, 500), -WINDOW_TURNED - WINDOW), "BatteryNeedle": ((800, 500), WINDOW_TURNED - WINDOW), "TemperatureNeedle": (OUTSIDE_AT, -OUTSIDE), "HourHand": (CLOCK, 0), "MinuteHand": (CLOCK, 0)},
                  warnings={"tire": (650, 546), "cup": (596, 546), "battery": (950, 546), "snow": (1004, 546)}, warning_radius=19)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 284), "panel_speed"), SpeedLimit=((288, 158), "panel_limit"), TripCounter=((288, 329), "tiny"), PowerCounter=((234, 214), "tiny"), Battery=((342, 214), "tiny"), Outside=((84, 556), "panel"), RangeCounter=((492, 556), "panel")),
                   {name: (288 + side * (100 + 44 * at), 328) for side, names in zip(SIDES, (("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(names)}, 17, {"left": (32, 32), "right": (544, 32)}, 20,
                   (240, 134, 96, 48), (200, 533, 44, 40), ((432, 428), 105), (144, 428),
                   {"SpeedNeedle": ((288, 296), -SPEED), "PowerNeedle": ((288, 296), -WINDOW_TURNED - WINDOW), "BatteryNeedle": ((288, 296), WINDOW_TURNED - WINDOW)}, warnings={"tire": (32, 80), "cup": (32, 126), "battery": (544, 80), "snow": (544, 126)}, warning_radius=17)

    def shapes(self, theme):
        return "<defs>" + light("weak", 2.4) + SHADOW + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def materials(self, theme):
        night = theme["shines"]
        return {"hide": kind("#0f5866", 0, .42, .30, more="m.colour*=.82+.35*cloud(p.xy*.05);"), "band": kind("#0b0c0d" if not night else "#05090a", 0, .22, .55, painted=True), "bowl": kind(theme["bowl"], 1, .36 if night else .30, grain=1, amount=.05, painted=True),
                "pane": kind(theme["pane"], 0, .35, .6, painted=True), "brushed": kind("#b9bcc0", 1, .27, grain=4, amount=.07, painted=True), "key": kind("#0c0d0e", 0, .14, .8, painted=True), "hub": kind("#08090a", 0, .18, .9, painted=True), "dial": kind("#0b0c0d", 0, .30, .5, painted=True)}

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        C, R = DOMES[layout.name]
        k = R / DRAWN_FOR
        lit, pane, shines = theme["lit"], theme["pane"], dict(shines=night)
        s = Forge(layout.size, self.light(theme), self.materials(theme), 1.0 if night else 0, 1.15 if night else 1.65)
        s.board("hide", f"noise(q*.7)*.5-10.*(1.-sqrt(abs(sin((q.x-{C[0]}.)*.0505))))*step({360 if full else 290}.,{'abs(q.x-800.)' if full else 'q.y'})")
        ends = 640 if full else C[1] + 74
        def half(inner, outer, low, high, name, soft, below):
            s.add(f"ext(max(ring(q-{v2(*C)},{inner:.1f},{outer:.1f}),q.y-{below:.1f}),p.z,{low:.1f},{high:.1f},{soft:.1f})", name, C)
        half(R + 14 * k, R + 56 * k if full else R + 22, -20, 46 * k, "hide", 24 * k, ends)
        half(R, R + 14 * k, -20, 40 * k, "chrome", 5 * k, ends)
        # Beside the phone there are other parts below the dome, so there it stands on the padding instead of in it.
        up = 0 if full else 10
        if full:
            s.holes.append((*C, R))
        s.parts.append(("dome", "circle", (*C, R)))
        s.add(f"ext(max(disc(q-{v2(*C)},{R + 1}.),q.y-{C[1]}.),p.z,-20.,{up - 8}.,1.)", "band", C)
        bowl, high = 322 * k, 46 * k
        ball = (bowl * bowl + high * high) / (2 * high)
        s.add(f"max(max(length(vec3(q-{v2(*C)},p.z-({high - ball - 8 + up:.1f})))-{ball:.1f},-p.z-40.),q.y-{C[1]}.)", "bowl", C)
        half(bowl, bowl + 7 * k, -20, 3 + up, "chrome", 2.4, C[1])
        s.print("".join(type_(value, point(C, 410 * k, on_speed(value)), round(62 * k, 1), lit, 500, 50, turned=on_speed(value)) for value in range(0, MOST_SPEED + 1, 20))
                + ticks(C, 362 * k, 342 * k, [on_speed(value) for value in range(0, MOST_SPEED + 1, 5)], 2.2 * k, lit) + ticks(C, 368 * k, 338 * k, [on_speed(value) for value in range(0, MOST_SPEED + 1, 10)], 4.2 * k, lit), **shines)
        for side, word, names in zip(SIDES, ("POWER", "BATTERY"), ((80, 20, 0, 20, 80), (0, 25, 50, 75, 100))):
            self.curved_window(s, C, k, side, word if full else "", names if full else (names[0], names[2], names[4]), theme)
        self.middle(s, C, k, theme, layout)
        self.strip(s, C, R, k, layout)
        for side in SIDES:
            self.paddles(s, side, theme, layout)
        if full:
            self.small_dials(s, theme)
        else:
            self.lower_plate(s, theme, layout)
        return s

    def curved_window(self, s, C, k, side, word, names, theme):
        """White glass along the dome, with a scale and, in front of it, a needle that turns with the large one."""
        ink, pane, middle, reach = theme["ink"], theme["pane"], side * WINDOW_TURNED, math.radians(WINDOW + 2)
        s.code.append(f"{{ vec2 e=turn({-middle}.)*(q-{v2(*C)}); float d=max(ring(e,{228 * k:.1f},{300 * k:.1f}),dot(vec2(abs(e.x),-e.y),vec2({math.cos(reach):.4f},{-math.sin(reach):.4f}))); h=U(h,vec2(ext(abs(d)-{3.5 * k:.1f},p.z,-20.,{42 * k:.1f},{2.4 * k:.1f}),{s.of('chrome')}.)); h=U(h,vec2(ext(d,p.z,-20.,{36 * k:.1f},.6),{s.of('pane')}.)); }}")
        s.print(bent(C, 264 * k, middle - WINDOW - 2, middle + WINDOW + 2, 70 * k, pane), shines=theme["shines"])
        drawn = ticks(C, 296 * k, 278 * k, [on_window(side, at / 16) for at in range(17)], 2 * k, ink) + ticks(C, 296 * k, 272 * k, [on_window(side, at / 4) for at in range(5)], 4 * k, ink)
        size, last = (23, len(names) - 1) if word else (17, len(names) - 1)
        drawn += "".join(type_(value, point(C, (259 if word else 250) * k, on_window(side, .055 + .89 * at / last if word else .10 + .80 * at / last)), size if word else 14, ink, 600, 80, turned=on_window(side, at / last)) for at, value in enumerate(names))
        if word:
            drawn += type_(word, point(C, 238 * k, middle), 13, ink, 600, 112, turned=middle)
        if side > 0:
            drawn += bent(C, 292 * k, on_window(side, 0), on_window(side, .15), 7 * k, "#d8301a")
        s.print(drawn)
        if theme["shines"]:
            s.glow += drawn

    def middle(self, s, C, k, theme, layout):
        """The counters on a black wedge, the push buttons for the gears, and the speed on the hub."""
        full = layout.name == "full"
        wedge = [(C[0] + x, C[1] - y) for x, y in ((-106, 300), (106, 300), (98, 182), (-98, 182))] if full else [(C[0] - 62, 127), (C[0] + 62, 127), (C[0] + 56, 190), (C[0] - 56, 190)]
        s.poly(wedge, -10, 44 * k, "hub", 10 * k, 3 * k)
        for name, title in {"Odometer": "TOTAL KM", "PowerCounter": "KW", "TireCounter": "TIRES BAR", "Battery": "%", "RangeCounter": "RANGE KM"}.items() if full else {"PowerCounter": "", "Battery": ""}.items():
            x, y, w, h = layout.counters[name][1]
            on_the_wedge = name == "Odometer"
            s.slot((x - 5, y - 1, w + 10, h + 2), "chrome", 3, 48 * k if on_the_wedge else 40 * k if full else 36, 3, "key", 5)
            if on_the_wedge:
                s.print(type_(title, (x + w / 2, y - 10), 11, theme["quiet"], 600, 112), shines=theme["shines"])
            elif title:
                self.label(s, title, (x + w / 2, y - 12), 76, theme, 43 * k)
        x, y, w, h = layout.limit
        s.box(x - 5, y - 5, w + 10, h + 10, -10, 50 * k, "chrome", h / 2 + 5, 4)
        s.box(x, y, w, h, -10, 51 * k, "key", h / 2, 1)
        if full:
            self.buttons(s, layout, 54)
        hub = HUB[layout.name] * k
        s.disc(*C, hub, -10, 60 * k, "chrome", 12 * k)
        s.disc(*C, hub - 16 * k, -10, 62 * k, "hub", 3 * k)
        s.parts.append(("hub", "circle", (*C, hub)))
        trip = layout.counters["TripCounter"][1]
        for word, y in (("KM/H", C[1] - (76 if full else 86) * k), ("TRIP KM", trip[1] + trip[3] + (10 if full else 8))):
            s.print(type_(word, (C[0], y), 13 if full and word == "KM/H" else 10.5 if full else 10, theme["quiet"], 600, 112), shines=theme["shines"])

    def buttons(self, s, layout, high):
        left, top, step, tall = layout.gears
        wide, tall_ = BUTTON[layout.name]
        for at in range(4):
            x, y = left + (at + .5) * step - wide / 2, top + tall / 2 - tall_ / 2
            s.box(x, y, wide, tall_, high - 34, high, "chrome", 7, 5)
            s.box(x + 6, y + 6, wide - 12, tall_ - 12, high - 34, high + 1.5, "key", 4, 1)

    def strip(self, s, C, R, k, layout):
        """Brushed metal below the dome, with the lamps in chrome rings."""
        full = layout.name == "full"
        for side in SIDES:
            if full:
                x = C[0] + side * 271
                s.box(x - 229, 504, 458, 114, -10, 22, "brushed", 10, 4)
            else:
                s.add(f"ext(max(max(disc(q-{v2(*C)},{R}.),box(q-{v2(C[0] + side * 150, C[1] + 34)},vec2(116.,31.),6.)),{C[1] + 4}.-q.y),p.z,-10.,14.,3.)", "brushed")
        for places, radius in layout.lamp_groups():
            for at in places.values():
                edge, high = (6, 32) if full else (3, 24)
                s.ring(*at, radius, radius + edge, 0, high, "chrome", edge * .6)
                s.disc(*at, radius, 0, high - 7, "key", .6)

    def paddles(self, s, side, theme, layout):
        """A row of chrome paddles with dark glass in each: six for the doors, seven for the distance."""
        full, names = layout.name == "full", DOORS if side < 0 else DISTANCES
        (x, y), k = (layout.doors, layout.window[1] / 100) if side < 0 else (layout.window[0], layout.window[1] / 100)
        box = (x - 132, 196, 264, 388) if full else (x - 134, y - 58, 268, 134)
        s.parts.append((f"plate at {x}", "box", box))
        s.box(*box, -10, 20, "chrome", 20 if full else 16, 7 if full else 5)
        s.box(box[0] + 8, box[1] + 8, box[2] - 16, box[3] - 16, -10, 22, "brushed", 14 if full else 10, 2)
        s.box(x - 120 * k, y - 47 * k, 240 * k, 94 * k, 0, 26, "key", 8, 3)
        for number in range(len(names)):
            middle, width = paddle(names, number)
            wide, high = width * k, PADDLE_HIGH * k
            s.box(x + middle * k - wide / 2, y - high / 2, wide, high, 0, 32, "chrome", 5, 3.5)
            s.box(x + middle * k - wide / 2 + GLASS * k, y - high / 2 + GLASS * k, wide - 2 * GLASS * k, high - 2 * GLASS * k, 0, 33, "key", 3, .6)
        self.label(s, "DOORS" if side < 0 else "GAP AHEAD", (x, y + (64 if full else 59)), 104, theme)

    def label(self, s, title, at, width, theme, high=24):
        """Writing on a small black plate."""
        x, y = at
        s.box(x - width / 2, y - 7.5, width, 15, 0, high, "key", 3, .8)
        s.print(type_(title, (x, y + .5), 11.5, theme["lit"], 600, 112), shines=theme["shines"])

    def small_dials(self, s, theme):
        lit, shines = theme["lit"], dict(shines=theme["shines"])
        for (x, y) in (CLOCK, OUTSIDE_AT):
            s.parts.append((f"dial at {x}", "circle", (x, y, CLOCK_RADIUS + 12)))
            s.ring(x, y, CLOCK_RADIUS, CLOCK_RADIUS + 12, 0, 40, "chrome", 6)
            s.disc(x, y, CLOCK_RADIUS, 0, 27, "dial", .6)
        s.print(ticks(CLOCK, 97, 88, range(0, 360, 6), 1.8, lit) + ticks(CLOCK, 97, 82, range(0, 360, 30), 4.4, lit) + "".join(type_(hour, point(CLOCK, 66, hour * 30), 25, lit, 600, 80) for hour in range(1, 13)), **shines)
        s.print(ticks(OUTSIDE_AT, 97, 88, [on_outside(value) for value in range(-20, 41, 2)], 1.8, lit) + ticks(OUTSIDE_AT, 97, 82, [on_outside(value) for value in range(-20, 41, 10)], 4.4, lit) + bent(OUTSIDE_AT, 100, on_outside(-20), on_outside(3), 5, ICE)
                + "".join(type_(str(value).replace("-", "\u2212"), point(OUTSIDE_AT, 65, on_outside(value)), 23, lit, 600, 80) for value in range(-20, 41, 10)) + type_("OUTSIDE \u00b0C", (OUTSIDE_AT[0], OUTSIDE_AT[1] + 72), 12, lit, 600, 112), **shines)

    def lower_plate(self, s, theme, layout):
        """Beside the phone, the push buttons stand between two counters at the bottom."""
        s.box(10, 508, 556, 86, -10, 20, "chrome", 16, 5)
        s.box(18, 515, 540, 72, -10, 22, "brushed", 10, 2)
        self.buttons(s, layout, 36)
        for name, title in (("Outside", "OUTSIDE \u00b0C"), ("RangeCounter", "RANGE KM")):
            x, y, w, h = layout.counters[name][1]
            s.slot((x - 7, y - 2, w + 14, h + 4), "chrome", 4, 28, 4, "key", 6)
            self.label(s, title, (x + w / 2, y - 14.5), 96, theme)

    def background(self, theme, layout):
        """The glass shows only as a soft light along its upper edge."""
        C, R = DOMES[layout.name]
        a, b, k = point(C, R - 6, -74), point(C, R - 6, 8), R / DRAWN_FOR
        glass = (f'<defs><linearGradient id="dome" x1="0" x2=".25" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{.05 if theme["shines"] else .20}"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
                 + path(f"M{a[0]:.0f} {a[1]:.0f}A{R - 6} {R - 6} 0 0 1 {b[0]:.0f} {b[1]:.0f}Q{C[0] - 240 * k:.0f} {C[1] - 380 * k:.0f} {a[0]:.0f} {a[1]:.0f}Z", fill="url(#dome)"))
        return super().background(theme, layout) + glass

    def bars(self, layout, theme):
        """The edge of the glass is red from where the car is too fast, and the hub gets a red rim once it is."""
        C, R = DOMES[layout.name]
        k = R / DRAWN_FOR
        until = [MOST_SPEED if value == LIMIT_LINES[-1] else value + 5 for value in LIMIT_LINES]
        edge = sectors(C, (444 * k, 457 * k), [(on_speed(value), on_speed(last)) for value, last in zip(LIMIT_LINES, until)], [RED] * len(LIMIT_LINES), "limit")
        hub = HUB[layout.name] * k
        rim = round(hub) + 8
        return {"LimitLine": edge, "TooFastSign": Bars([((C[0] - rim, C[1] - rim, 2 * rim, 2 * rim), "too_fast")], {"too_fast": shining(circle(rim, rim, hub - 11 * k, fill="none", stroke="#ff2a18", stroke_width=6 * k))})}

    def number(self, sign, width, height, theme, face):
        return type_("\u2212" if sign == "-" else sign, (0, height * .03), round(height * .96, 1), theme["tenth" if face == "tenth" else "lit"], 600, 84)

    def limit(self, width, height, theme, known):
        return rect(2 - width / 2, 2 - height / 2, width - 4, height - 4, fill="none", stroke=RED if known else "#3a2420", stroke_width=4 if width > 70 else 3, rx=height / 2 - 2)

    def gear(self, letter, width, height, theme, chosen):
        if not chosen:
            return type_(letter, (0, 1), 21, "#7c8789", 600, 100)
        wide, tall = (side - 13 for side in BUTTON["full" if width == self.full.gears[2] else "panel"])
        return shining(rect(-wide / 2, -tall / 2, wide, tall, fill=theme["chosen"], rx=4)) + type_(letter, (0, 1), 23, "#14181a", 700, 100)

    def hands(self, layout, theme):
        light_, night, k = self.light(theme), theme["shines"], DOMES[layout.name][1] / DRAWN_FOR
        enamel = kind("#f03a1e", 0, .35, .4, more="m.shine=vec3(1.1,.06,.02);" if night else "")
        short = lambda name, inner, outer, half: far_hand(f"dome-{layout.name}-{name}-{night}", inner, outer, half, light_, enamel)
        found = {"SpeedNeedle": short("speed", 334 * k, 446 * k, max(2.6, 3.6 * k)), "PowerNeedle": short("window", 226 * k, 298 * k, max(1.8, 2.4 * k))}
        found["BatteryNeedle"] = found["PowerNeedle"]
        if layout.name == "full":
            glow = .8 if night else None
            one = lambda name, length, wide, colour: hand(f"dome-{name}-{night}", length, wide, 14, light_, colour, "chrome", glow, .0, .45)
            found |= {"HourHand": one("hour", 52, 9, theme["hand"]), "MinuteHand": one("minute", 82, 7, theme["hand"]), "TemperatureNeedle": one("outside", 82, 6.5, "#f03a1e")}
        return found

    def scene(self, theme):
        doors = {name: lit_paddle(DOORS, number, RED, "#ffffff") for number, name in enumerate(OPEN)}
        marks = [lit_paddle(DISTANCES, number, theme["chosen"], "#14181a") for number in range(len(DISTANCES))]
        return Scene(self.shapes(theme), dark_paddles(DISTANCES), dark_paddles(DOORS), doors, marks, area=(-120, -47, 240, 94))


if __name__ == "__main__":
    Dome().main(*sys.argv[1:])
