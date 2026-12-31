"""A 1990s supercar: carbon weave, satin silver dials that leave their right side open, and green liquid crystal displays."""
import sys
from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, rect, shining, ticks, type_
from drawn_look import Bars, DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, hand, kind, stops, v2
from lit_lens import BRIGHT_RING, REACH, lit_lens
from round_window import Scene
from vintage_pictures import point

THEMES = {"Day": dict(shines=False, lamp_off="#59595b"), "Night": dict(shines=True, lamp_off="#2c2d2f")}
WHEELS = Wheels("carbon", {"speed": (42, 56), "panel_speed": (30, 40), "lcd": (18, 24), "panel": (15, 20)}, {}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)}, fades=True)
TURN, SMALL_TURN, MOST_SPEED = 270, 136, 240
SPEED_AT, CLOCK_AT, SMALLS_AT = ((800, 276), 236), ((1236, 306), 180), ((364, 306), 180)
BATTERY_AT, OUTSIDE_AT, POWER_AT = ((364, 226), 74), ((286, 368), 62), ((442, 368), 62)
P_SPEED, P_CLOCK, P_SMALLS = ((288, 174), 152), ((458, 444), 106), ((118, 444), 106)
P_BATTERY, P_OUTSIDE, P_POWER = ((118, 394), 48), ((70, 480), 42), ((166, 480), 42)
NIGHT = brighter(dict(light1="-.45,-.74,.62", size1=".50,.10", colour1="2.2,2.3,2.5", light2=".94,-.05,.58", size2=".06,.6", colour2="1.4,1.6,2.0", room=".015,.016,.020", ceiling=".20,.21,.24", eye="900."), 1.9)
GREEN_FROM_ABOVE = NIGHT | dict(light1="0.,-.80,.60", colour1="1.0,7.0,2.0")
DAY = dict(light1="-.45,-.74,.62", size1=".60,.18", colour1="5.6,5.6,5.6", light2=".94,-.05,.58", size2=".10,.6", colour2="2.6,2.8,3.0", room=".045,.047,.05", ceiling=".70,.71,.73", eye="900.")
THREAD = 7.0
WEAVE = f"vec2 g=floor(p.xy/{THREAD}); float t=mod(g.x+g.y*1.,4.); bool warp=t<1.5; vec2 c=fract(p.xy/{THREAD})-.5; m.grain=warp?3:4; m.amount=.20; m.colour*=(warp?1.15:.75)*(.8+.4*hash(g))*(1.-.5*dot(c,c));"


def words(text, at, size, colour="#0d0e0f", weight=600, spacing=0, stretch=68, anchor="middle"):
    return type_(text, at, size, colour, weight, stretch, spacing, anchor=anchor)


# At night a green bar above the dials lights them. It hangs out of sight, so only its light is drawn: (middle, half its width, how far down it hangs, how far its light reaches).
LIGHT_BAR = {"full": (800, 290, 17, 255), "panel": (288, 128, 5, 175)}
BAR_LIGHT = "vec3(.10,1.,.20)"


def lit_from_above(bar, strength):
    """What falls on a surface: most right below the bar, less further down and to the sides."""
    x, half, down, reach = bar
    return f"{{ float b=0.; for(int i=-2;i<3;i++){{ float e=length(p.xy-vec2({x}.+float(i)*{half * .4:.1f},{down}.))/{reach}.; b+=.2/(1.+e*e); }} m.shine+=m.colour*{BAR_LIGHT}*b*{strength}; }}"


round_ = lambda low, high, reach=TURN, start=135: (lambda v: start + reach * (v - low) / (high - low))
FULL_LCDS, PANEL_LCDS = ((28, 522, 366, 62), (1206, 522, 366, 62), (866, 226, 142, 100)), ((190, 545, 196, 48), (241, 424, 94, 48), (314, 136, 104, 80))
DOTS = {letter: rows.split() for letter, rows in {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11111 00010 00100 00010 00001 10001 01110", "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "+": "00000 00100 00100 11111 00100 00100 00000", "-": "00000 00000 00000 11111 00000 00000 00000", "T": "11111 00100 00100 00100 00100 00100 00100", "O": "01110 10001 10001 10001 10001 10001 01110", "A": "01110 10001 10001 11111 10001 10001 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "R": "11110 10001 10001 11110 10100 10010 10001", "I": "01110 00100 00100 00100 00100 00100 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "N": "10001 11001 10101 10011 10001 10001 10001", "G": "01110 10001 10000 10111 10001 10001 01111", "E": "11111 10000 10000 11110 10000 10000 11111",
    "B": "11110 10001 10001 11110 10001 10001 11110", "W": "10001 10001 10001 10101 10101 11011 10001", "U": "10001 10001 10001 10001 10001 10001 01110", "M": "10001 11011 10101 10101 10001 10001 10001", "X": "10001 10001 01010 00100 01010 10001 10001", "D": "11110 10001 10001 10001 10001 10001 11110", " ": "00000 00000 00000 00000 00000 00000 00000"}.items()}


def dotted(text, left, top, wide, colour="#10180a"):
    """Signs made of dots, as on a display of the 1990s."""
    pitch, size = wide / 6, wide / 6 * .86
    return "".join(rect(round(left + (at * 6 + x + .5) * pitch, 2), round(top + (y + .5) * pitch, 2), round(size, 2), round(size, 2), fill=colour) for at, sign in enumerate(text) for y, row in enumerate(DOTS[sign]) for x, lit in enumerate(row) if lit == "1")


DOOR_LIGHTS = {name: ((at % 3 - 1) * 63, -17.5 + at // 3 * 35) for at, name in enumerate(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"))}
# The car's wheel is pressed to the left for a larger distance, so the lamps light up that way too.
GAP_LIGHTS = [((3 - at) * 27.6, 0) for at in range(7)]
LIGHT_SIZE, LIGHT_PANEL, LED = (58, 29), (100, 41), 11.2
DOOR_SIGNS = dict(zip(DOOR_LIGHTS, ("FL", "F", "FR", "RL", "T", "RR")))
door_sign = lambda name, colour, k=1, at=(0, 0): words(DOOR_SIGNS[name], (at[0] + DOOR_LIGHTS[name][0] * k, at[1] + (DOOR_LIGHTS[name][1] + .5) * k), 17 * k, colour, 700, 0, 75)
BRAKE_PAIR = {"full": ((600, 1000), 484, 17), "panel": ((192, 384), 326, 12)}
# Every lamp is a round lens with its sign below. They lie as far above and below the place of the lamp.
APART, LENS = .71, .36
# How far a lamp may shine up and down without reaching the next one, for each radius.
ROOM_ABOVE = {18: 10, 20: 8, 21: 15, 25: 15}


class Carbon(Real, DrawnLook):
    sidebar_trim = "dark steel"
    name, title, fonts, themes, wheels = "carbon", "CARBON", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {TURN} power -80 80 {SMALL_TURN} battery 0 100 {SMALL_TURN} temperature -20 40 {SMALL_TURN}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((937, 258), "speed"), SpeedLimit=((969, 306), "lcd"), Odometer=((317, 566), "lcd"), TripCounter=((335, 539), "lcd"), RangeCounter=((1347, 539), "lcd"), PowerCounter=((1347, 566), "lcd"), Battery=((1527, 539), "lcd"), Outside=((1527, 566), "lcd")),
                  {**{name: (238 + 58 * at, 69) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1188 + 58 * at, 69) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 21, {"left": (490, 66), "right": (1110, 66)}, 25, (938, 291, 62, 30),
                  (720, 534, 40, 38), ((1107, 553), 75), (493, 553), {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (SPEED_AT[0], 135)), "PowerNeedle": (POWER_AT[0], -SMALL_TURN / 2), "BatteryNeedle": (BATTERY_AT[0], -SMALL_TURN / 2), "TemperatureNeedle": (OUTSIDE_AT[0], -SMALL_TURN / 2), "HourHand": (CLOCK_AT[0], 0), "MinuteHand": (CLOCK_AT[0], 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((366, 162), "panel_speed"), SpeedLimit=((388, 200), "panel"), TripCounter=((340, 558), "panel"), RangeCounter=((358.5, 580), "panel"), PowerCounter=((310, 459), "panel"), Battery=((310, 437), "panel")),
                   {name: (x, y) for name, x, y in (("low", 34, 115), ("side", 84, 115), ("high", 34, 172), ("fog", 84, 172), ("hold", 492, 115), ("wheel", 542, 115), ("belt", 492, 172), ("brake", 542, 172))}, 18, {"left": (59, 229), "right": (517, 229)}, 20, (362, 187, 52, 26), (222, 344, 33, 31), ((496, 47), 68), (80, 47),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (P_SPEED[0], 135)), "PowerNeedle": (P_POWER[0], -SMALL_TURN / 2), "BatteryNeedle": (P_BATTERY[0], -SMALL_TURN / 2), "TemperatureNeedle": (P_OUTSIDE[0], -SMALL_TURN / 2), "HourHand": (P_CLOCK[0], 0), "MinuteHand": (P_CLOCK[0], 0)})

    def lamp_size(self, radius):
        return 2 * (radius + self.room_for_light), 2 * (radius + ROOM_ABOVE[radius])

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return SHADE + SHADOW + light("weak", 2.2) + light("strong", 5)

    def forged(self, theme, layout):
        full, night, bar = layout.name == "full", theme["shines"], LIGHT_BAR[layout.name]
        lcd = "float x=smoothstep(-1.,1.,sin(p.x*3.1416/1.5)*sin(p.y*3.1416/1.5)); m.shine=vec3(.34,.46,.045)*LEVEL*(.95+.05*x); m.shine*=1.-F(p.xy).a*.95;".replace("LEVEL", ".95" if not night else ".30")
        s = Forge(layout.size, self.light(theme), {"carbon": kind("#1d1e20", .55, .34, .55, more=WEAVE + lit_from_above(bar, 1.6) * night), "silver": kind("#83867f", .55, .42, 0, 3, .07, painted=True, worn=lit_from_above(bar, 2.3)) if night else kind("#c3c5c6", .62, .40, 0, 3, .07, painted=True), "rim": kind("#0a0b0c", 0, .10, 1), "lcd": kind("#26330a", 0, .3, .5, painted=True, more=lcd), "unlit": kind("#3d0b08", 0, .22, .7, painted=True), "red lens": kind("#5a0906", 0, .10, .9), "bright ring": BRIGHT_RING, "smoked": kind("#2b2d2e", 0, .16, .8), "suede": kind("#1b1c1e", 0, .95, more="m.colour*=.55+.9*cloud(p.xy*.02)*cloud(p.xy*.6+3.)*2.;")}, .75 if night else 0)
        s.board("carbon", f"(mod(floor(q.x/{THREAD})+floor(q.y/{THREAD}),4.)<1.5?.12:0.)")
        ink = "#0b0c0d"
        s.add(f"ext(q.y-{14 if full else 0}.,p.z,-20.,30.,12.)", "suede")
        def face(m, r):
            s.gauge(*m, r, "rim", "silver", 0, 0, 9, lip="rim")
            s.ring(*m, r * 1.03, r * 1.045, -20, 11, "dark steel", 1)
        def dial(at, on, numbers, fine, coarse, size, reach, name, name_at, last, band=None):
            (m, r) = at
            face(m, r)
            low, high = numbers[0], numbers[-1]
            s.print(arc(m, r * .915, on(low), on(high), r * .009, ink) + arc(m, r * .865, on(low if band is None else band), on(high), max(.9, r * .006), ink) + ticks(m, r * .915, r * .865, [on(v) for v in fine], max(1, r * .007), ink) + ticks(m, r * .955, r * .845, [on(v) for v in coarse], max(1.4, r * .012), ink)
                    + "".join(words(abs(v), point(m, r * reach, on(v)), r * size, ink, 700, 0, 66) for v in numbers) + words(name, (m[0], m[1] + r * name_at), r * .115, ink, 700, 0, 70) + "".join(arc(m, r * .890, on(a), on(b), r * .05, ink) for a, b in last), shines=night)
            s.disc(*point(m, r * .80, on(low) - 17), max(2.2, r * .022), -12, 8, "black", 1.5)
        speed, clock = (SPEED_AT, CLOCK_AT) if full else (P_SPEED, P_CLOCK)
        dial(speed, round_(0, MOST_SPEED), range(0, 241, 20), range(0, 241, 5), range(0, 241, 20), .142, .735, "km/h", .26, ((130, 132.5),), 130)
        (m, r) = clock
        face(m, r)
        s.print(ticks(m, r * .915, r * .865, range(0, 360, 6), max(1, r * .007), ink) + ticks(m, r * .955, r * .815, range(0, 360, 30), max(1.6, r * .016), ink) + "".join(words(h, point(m, r * .69, h * 30), r * .17, ink, 700, 0, 66) for h in range(1, 13)), shines=night)
        def small(at, low, high, numbers, name, size=.23, ring=False):
            (m, r), on = at, round_(low, high, SMALL_TURN, -SMALL_TURN / 2)
            step = (high - low) / 20
            s.print("".join(arc(m, r * at_, -SMALL_TURN / 2, SMALL_TURN / 2, max(1.1, r * .02), ink) for at_ in (.92, .77)) + ticks(m, r * .92, r * .77, [on(low + step * i) for i in range(21)], max(1, r * .015), ink) + (circle(*m, r * 1.06, fill="none", stroke=ink, stroke_width=1.2) if ring else "")
                    + "".join(words("\u2212" + str(-v) if v < 0 and name != "power" else abs(v), point(m, r * .56, on(v)), r * (size if full else .25), ink, 700, 0, 66) for v in numbers) + words(name, (m[0], m[1] + r * .52), r * (.22 if full else .25), ink, 700, 0, 70), shines=night)
        smalls, battery, outside, power = (SMALLS_AT, BATTERY_AT, OUTSIDE_AT, POWER_AT) if full else (P_SMALLS, P_BATTERY, P_OUTSIDE, P_POWER)
        face(*smalls)
        small(battery, 0, 100, (0, 50, 100), "battery %", ring=True)
        small(outside, -20, 40, (-20, 10, 40), "outside \u00b0C")
        small(power, -80, 80, (-80, 0, 80), "power")
        for box in FULL_LCDS if full else PANEL_LCDS:
            s.slot(box, "rim", 5 if full else 4, 4, 3, "lcd", 6)
        text = [("TOTAL", 40, 554, 18), ("TRIP", 40, 527, 18), ("RANGE", 1217, 527, 18), ("POWER", 1217, 554, 18), ("BAT", 1433, 527, 18), ("OUT", 1433, 554, 18), ("MAX", 873, 297, 18)] if full else [("TRIP", 195, 550, 13), ("RANGE", 195, 572, 13), ("BAT", 246, 429, 12), ("PWR", 246, 451, 12), ("MAX", 318, 192, 13)]
        if night:
            x, y, w, h = (FULL_LCDS if full else PANEL_LCDS)[2]
            s.print(rect(x - 1, y - 1, w + 2, h + 2, fill="#7fa01c"), shines=True)
        s.print("".join(dotted(*line) for line in text), shines=night)
        k = layout.window[1] / 100
        for (x, y), lights, label in ((layout.doors, DOOR_LIGHTS.values(), "doors"), (layout.window[0], GAP_LIGHTS, "distance")):
            s.slot((x - LIGHT_PANEL[0] * k, y - LIGHT_PANEL[1] * k, 2 * LIGHT_PANEL[0] * k, 2 * LIGHT_PANEL[1] * k), "rim", 5 if full else 4, 4, 3, "black dial", 5)
            for a, b in lights:
                if label == "doors":
                    s.box(x + (a - LIGHT_SIZE[0] / 2) * k, y + (b - LIGHT_SIZE[1] / 2) * k, LIGHT_SIZE[0] * k, LIGHT_SIZE[1] * k, -6, 2, "unlit", 2, 1.5)
                else:
                    s.ring(x + a * k, y + b * k, LED * k, (LED + 1.7) * k, -6, 2, "bright ring", .6)
                    s.disc(x + a * k, y + b * k, LED * k, -6, 1.5, "smoked", 2.5)
        s.print("".join(door_sign(name, "#e9dcd9", k, layout.doors) for name in DOOR_LIGHTS), shines=night)
        sides, y, r = BRAKE_PAIR[layout.name]
        for x in sides:
            s.ring(x, y, r, r * 1.24, -6, 5, "chrome", 1.6)
            s.add(f"length(vec3(q-{v2(x, y)},(p.z+{r * .45:.1f})*1.35))-{r * 1.02:.1f}", "red lens", (x, y))
        for places, r in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for x, y in places.values():
                y, lens = y - r * APART, LENS * r
                s.ring(x, y, lens, lens + 1.8, -6, 2.5, "rim", 1)
                s.disc(x, y, lens, -6, 1.5, "smoked", 2.2)
        a, top, step, tall = layout.gears
        s.slot((a - 4, top - 2, 4 * step + 8, tall + 4), "rim", 5 if full else 4, 4, 3)
        return s

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def lamp(self, name, radius, theme, on):
        sign = moved(Real.lamp(self, name, radius * 1.18, theme | {"lamp_off": "#8b8e90" if not theme["shines"] else "#45484b"}, on), (0, radius * APART))
        colour = {"high": "blue", "wheel": "blue", "hold": "red", "belt": "red", "brake": "red", "fog": "amber"}.get(name, "green")
        return sign + (lit_lens(0, -radius * APART, radius * LENS, colour, "black", reach=min(REACH, round((radius * (1 - APART) + ROOM_ABOVE[radius]) / (radius * LENS) - 1, 1))) if on else "")

    def limit(self, width, height, theme, known):
        return rect(1.5 - width / 2, 1.5 - height / 2, width - 3, height - 3, fill="none", stroke="#10180a", stroke_width=2.4) if known else ""

    def gear(self, letter, width, height, theme, chosen):
        dot = min(width * .143, height * .84 / 7)
        sign = dotted(letter, -2.93 * dot, -3.93 * dot, 6 * dot, "#ff3a26" if chosen else "#3a3c3f")
        return shining(sign) if chosen else sign

    speed_stands_on_light = True

    def number(self, sign, width, height, theme, face):
        return dotted(sign, -width / 2, -height / 2, width)

    def between(self, sign, kind_, width, height, theme):
        return rect(-1.4, height * .33 - 1.4, 2.8, 2.8, fill="#10180a")

    def hands(self, layout, theme):
        full, light = layout.name == "full", GREEN_FROM_ABOVE if theme["shines"] else DAY
        one = lambda name, r, share, wide, hub, tail=.10: hand(f"carbonflat-{name}-{r}-{theme['shines']}", r * share, wide, hub, light, "#070708", "steel", None, tail, .80, cap="flat")
        speed, power = (SPEED_AT[1], POWER_AT[1]) if full else (P_SPEED[1], P_POWER[1])
        found = {"SpeedNeedle": one("speed", speed, .90, speed * .050, speed * .082), "PowerNeedle": one("smallpower", power, .86, 4.2 if full else 3.3, 8.4 if full else 6.6)} | stops(speed, light, "#c22418", "black")
        battery, outside, clock = (BATTERY_AT[1], OUTSIDE_AT[1], CLOCK_AT[1]) if full else (P_BATTERY[1], P_OUTSIDE[1], P_CLOCK[1])
        k = 1 if full else .78
        return found | {"BatteryNeedle": one("battery", battery, .86, 4.6 * k, 9 * k), "TemperatureNeedle": one("outside", outside, .86, 4.2 * k, 8.4 * k), "HourHand": one("hour", clock, .52, clock * .070, clock * .088, .1), "MinuteHand": one("minute", clock, .84, clock * .050, clock * .088, .1)}

    def bars(self, layout, theme):
        """Two more brake lights, one on each side of the speed."""
        sides, y, r = BRAKE_PAIR[layout.name]
        room = round((1 + REACH) * r)
        return {"MoreBrakeLight": Bars([((x - room, y - room, 2 * room, 2 * room), "more_brake") for x in sides], {"more_brake": lit_lens(room, room, r, "red")})}

    def scene(self, theme):
        """Lights: red for an open door, and from red to green for the distance."""
        colours = ["red"] * 2 + ["amber"] * 2 + ["green"] * 3
        return Scene(self.shapes(theme), "", "", {name: lit_lens(*at, LIGHT_SIZE[1] / 2, "red", wide=LIGHT_SIZE[0] / LIGHT_SIZE[1]) + door_sign(name, "#2a0400") for name, at in DOOR_LIGHTS.items()}, [lit_lens(*at, LED, colour) for at, colour in zip(GAP_LIGHTS, colours)], only_while_set=True, area=(-100, -45, 200, 90))


if __name__ == "__main__":
    Carbon().main(*sys.argv[1:])
