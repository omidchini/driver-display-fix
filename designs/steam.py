"""The driver's side of a steam engine with real light: cast iron, worn copper, brass gauges and the fire."""
import sys
from dataclasses import dataclass
from assembly import FULL, PANEL, Wheels
from bench import SPEEDS, Dial, RedScale
from door_windows import taps
from drawing import SHADOW, circle, icon, kilowatts_at, light, linear, placed, radial, rect, shining, ticks, written
from drawn_look import Column, DrawnLook, LAMP_COLOURS, Layout, two_rows
from forge import Forge, Real, SHADE, brighter, hand, kind, shown
from liquid import tube
from round_window import Scene
from vintage_pictures import point

MOST_SPEED = 240
SPEED, POWER, BATTERY, OUTSIDE = 132, 115, 115, 115
HALF, QUARTER, UPPER, LOWER = 84, 64, -.12, .31
NIGHT = brighter(dict(light1="-.45,-.72,.66", size1=".50,.14", colour1="3.0,1.75,.75", light2=".94,-.05,.58", size2=".10,.5", colour2=".55,.62,.85", room=".014,.010,.008", ceiling=".24,.13,.055", eye="900."), 2.9)
DAY = dict(light1="-.45,-.72,.66", size1=".60,.22", colour1="6.0,5.7,5.1", light2=".94,-.05,.58", size2=".12,.6", colour2="2.3,2.5,2.8", room=".055,.05,.045", ceiling=".60,.57,.50", eye="900.")
KIND = """vec4 l=lump(bend(p.xy)); float heat=HEAT(p.xy); float own=clamp(heat*1.05+(l.w-.80)*1.5,0.,1.); float ash=smoothstep(.34,.70,cloud(p.xy*.12+l.z*9.)+.25*(1.-l.x)-.10);
m.colour=mix(vec3(.022,.020,.019),vec3(.24,.225,.21),ash*(.35+.65*own)); float deep=smoothstep(.45,1.0,l.x); float hot=clamp(own*(1.-ash*.80)*(.45+.75*cloud(p.xy*.055+3.))*(.55+.6*deep)+deep*deep*heat*(.25+.75*cloud(p.xy*.03+15.))*.62,0.,1.2);
m.shine=mix(mix(vec3(.0),vec3(.30,.014,.0005),smoothstep(.06,.34,hot)),vec3(1.15,.24,.014),smoothstep(.30,.74,hot))+vec3(.9,.75,.16)*smoothstep(.74,1.05,hot);"""
SLAB = "Rokkitt"
MAIN, LEFT, RIGHT = ((800, 252), 214), ((348, 176), 100), ((1252, 176), 100)
P_MAIN, P_LEFT, P_RIGHT = ((288, 190), 158), ((80, 424), 70), ((496, 424), 70)
TOOLS = """vec4 lump(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; vec2 id=vec2(0.),at=vec2(0.); for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y),o=(.5+.38*(vec2(hash(i+g),hash(i+g+31.))*2.-1.)); vec2 v=g+o-f; float s=.80+.45*hash(i+g+77.); float d=max(length(v),.88*max(abs(v.x+v.y*.5),abs(v.y-v.x*.35)))/s; if(d<a){ b=a; a=d; id=i+g; at=v; } else if(d<b) b=d; } return vec4(a,b-a,hash(id+5.),hash(id+19.)); }
vec2 bend(vec2 q){ return (q+7.*vec2(cloud(q*.035),cloud(q*.035+8.)))*SCALE; }
float BED(vec2 q){ vec4 l=lump(bend(q)); return 26.*sqrt(max(0.,1.-l.x*l.x*.98))*(.7+.5*l.z)+cloud(q*.22)*4.+cells(q*.16)*2.5-52.; }
float HEAT(vec2 q){ return clamp(cloud(q*.013+SEED)*1.7-.27,0.,1.); }
"""


def tools(scale=.034, seed=2.0):
    return TOOLS.replace("SCALE", f"{scale:.4f}").replace("SEED", f"{seed:.1f}")


def toned_ticks(middle, outer, inner, at, values, width, tone):
    """The lines of a dial, each in the colour of its value, as the numbers have it."""
    return "".join(ticks(middle, outer, inner, [at(v) for v in values if tone(v) == colour], width, colour) for colour in sorted({tone(v) for v in values}))


INK, RED, BLUE = "#17120b", "#a81c12", "#24598c"


def say_on_dial(text, at, size, colour=INK, weight=600, spacing=0):
    return written(text, (at[0], at[1] + size * .04), size, colour, SLAB, weight, spacing)


def shared_face(above, below):
    """The face of a gauge with two hands, 100 points in radius: one scale over the upper stem, one under the lower."""
    top, bottom = (0, 100 * UPPER), (0, 100 * LOWER)
    share = lambda half, v: 2 * (v - half.low) / (half.high - half.low) - 1
    over, under = lambda v: HALF * share(above, v), lambda v: 180 - QUARTER * share(below, v)
    values = lambda half, large: [v for v in range(half.low, half.high + 1, half.lines[large]) if large or (v - half.low) % half.lines[1]]
    signed = lambda v: str(v).replace("-", "\u2212") if above.name != "POWER" else str(kilowatts_at(v))
    drawn = toned_ticks(top, 78, 69, over, values(above, 0), 2, above.tone) + toned_ticks(top, 78, 64, over, values(above, 1), 3.6, above.tone)
    drawn += toned_ticks(bottom, 46, 39, under, values(below, 0), 1.8, below.tone) + toned_ticks(bottom, 46, 36, under, values(below, 1), 2.8, below.tone)
    drawn += "".join(say_on_dial(signed(v), point(top, 49, over(v)), 22, above.tone(v), 700) for v in above.numbers) + "".join(say_on_dial(v, point(bottom, 55 + 6 * (v >= 100), under(v)), 16, below.tone(v), 700) for v in below.numbers)
    return drawn + say_on_dial(above.name, (0, -34), 10.5, spacing=.8) + say_on_dial(below.name, (0, 15), 11, spacing=.8)


@dataclass(frozen=True)
class Half:
    """One half of a gauge with two hands: its scale, the numbers on it, and the colour of a value."""
    low: int
    high: int
    lines: tuple
    numbers: tuple
    tone: object
    name: str = ""


POWER_HALF = Half(-80, 80, (10, 40), (-80, -40, 0, 40, 80), lambda v: BLUE if v < 0 else RED if v >= 60 else INK, "POWER")
BATTERY_HALF = Half(0, 100, (10, 50), (0, 50, 100), lambda v: RED if v <= 15 else BLUE if v >= 80 else INK, "BATTERY")
HEAT_HALF = Half(-20, 40, (5, 10), (-20, 0, 20, 40), lambda v: BLUE if v <= 3 else RED if v >= 35 else INK)
AHEAD_HALF = Half(1, 7, (1, 1), (1, 4, 7), lambda v: RED if v < 3 else BLUE if v > 5 else INK, "AHEAD")


def type_and_turn(say, text, middle, reach, turned, size):
    x, y = point(middle, reach, turned)
    return say(text, (x, y), size, weight=700)


TUBES = {"full": (1056, 84, 26, 232), "panel": (485, 212, 22, 106)}


def slab(text, at, size, colour, spacing=0, weight=700, anchor="middle"):
    return written(text, (at[0], at[1] + size * .04), size, colour, SLAB, weight, spacing, anchor=anchor)


THEMES = {
    "Day": dict(hot="#cf1d17", plate=("#4a4743", "#24221f"), rust=.22, brass=("#fff0bd", "#b07d2c", "#f0cf7f", "#7c5417"), copper=("#ffc9a0", "#a4532a", "#e08a58", "#6b3115"), bolt=("#8f8a82", "#2c2a27"), face=("#fffaf0", "#e6dcc4"), ink="#17140f", red="#b8241a", needle="#17140f", sky=("#a9d3ea", "#e6f3f8"), ground="#58654a", ahead="#ffb43c", window="#7a1512", window_ink="#ffe9ad", tenth="#ffffff", sign_ink="#17140f", speed_ink="#fbf2d8", tag="#ffe3a0", fire=.85, warm=.10, glass=".40", shines=False, water=("#d8fff4", "#3fb8a0"), paint="#1f5a3c", off="#2b1512", mark="#8d7a66"),
    "Night": dict(hot="#a90f08", plate=("#2b2119", "#0c0806"), rust=.26, brass=("#e0ae5a", "#5a3711", "#a97a34", "#33200a"), copper=("#e08a55", "#5a2810", "#a8552a", "#341406"), bolt=("#6b5038", "#160e08"), face=("#ffdf9d", "#c9823a"), ink="#1a0d04", red="#8f130c", needle="#1a0d04", sky=("#0b1326", "#25304a"), ground="#10130f", ahead="#ffa02e", window="#3c0b08", window_ink="#ffd28a", tenth="#fff3da", sign_ink="#1a0d04", speed_ink="#ffe4b0", tag="#eab766", fire=1, warm=.42, glass=".10", shines=True, water=("#a9ffe6", "#1f8a74"), paint="#123a26", off="#1a0b08", mark="#6d553f"),
}
WHEELS = Wheels("steam", {"speed": (48, 70), "panel_speed": (35, 52), "plate": (22, 36), "limit": (28, 42), "small": (16, 25), "panel": (20, 32), "panel_limit": (19, 29)},
                {"Speed": dict.fromkeys(range(3), "speed"), "SpeedLimit": dict.fromkeys(range(3), "sign"), "Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "PowerCounter": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})


def stem(dial, share):
    """Where one of the two hands of a shared gauge turns: above or below the middle, as a share of the radius."""
    (x, y), radius = dial
    return round(x), round(y + radius * share)


class Steam(RedScale, Real, DrawnLook):
    sidebar_trim = "old brass"
    room_for_light, limit_to_the_end = 7, True
    limit_is_printed = True
    metal = ("#f4f5f6", "#8d9196", "#d6d9dc", "#6a6e73")

    def common(self, theme, *more):
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        return "<defs>" + linear("metal", *theme.get("metal", self.metal), to="x2='.7' y2='1'") + radial("bolt", (0, theme["bolt"][0], 1), (1, theme["bolt"][1], 1), at="cx='.35' cy='.3' r='.8'") + linear("outside", *theme["sky"]) + radial("well", (0, "#23282c", 1), (1, "#0a0c0d", 1)) + light("weak", 2.6) + SHADOW + glass + "".join(more) + "</defs>"

    def key(self, name, radius, on, off, mark, ink="#0a0c0d", square=True):
        colour = LAMP_COLOURS[name]
        shape = (lambda size, fill, **more: rect(-size, -size * .88, 2 * size, 1.76 * size, fill=fill, rx=size * .2, **more)) if square else (lambda size, fill, **more: circle(0, 0, size, fill=fill, **more))
        face = shape(radius * .92, colour if on else off)
        drawn = shape(radius + 3, "#000", opacity=.85) + (shining(face) if on else face) + shape(radius * .92, "none", stroke="#fff", stroke_opacity=.35 if on else .16, stroke_width=1.2)
        return drawn + icon(name, (0, 0), radius * 1.15, ("#fff" if name in ("brake", "belt") else ink) if on else mark)
    name, title, themes, wheels = "steam", "STEAM", THEMES, WHEELS
    fonts = {SLAB: "rokkitt.ttf", "Saira": "saira.ttf"}
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 354), "speed"), PowerCounter=((1140, 380), "plate"), Odometer=((220, 380), "plate"), TripCounter=((446, 380), "plate"), Battery=((1238, 380), "plate"), Outside=((1336, 380), "plate"), RangeCounter=((1434, 380), "plate"), SpeedLimit=((800, 428), "limit")),
                  {name: (first + 58 * at, 500) for first, names in ((112, ("low", "side", "high", "fog")), (1314, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(names)}, 21, {"left": (522, 510), "right": (1078, 510)}, 31, (750, 402, 100, 54),
                  (676, 516, 62, 50), ((1482, 176), 97), (118, 176), {"SpeedNeedle": (MAIN[0], -SPEED), "TemperatureNeedle": ((1482, 164), -84), "PowerNeedle": (stem(LEFT, UPPER), -HALF), "BatteryNeedle": (stem(LEFT, LOWER), 180 + QUARTER), "HourHand": (RIGHT[0], 0), "MinuteHand": (RIGHT[0], 0)},
                  warnings={"snow": (344, 500), "battery": (402, 500), "cup": (1198, 500), "tire": (1256, 500)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 258), "panel_speed"), PowerCounter=((41, 562), "panel"), Battery=((120, 562), "panel"), TripCounter=((288, 472), "panel"), Outside=((456, 562), "panel"), RangeCounter=((535, 562), "panel"), SpeedLimit=((288, 312), "panel_limit")),
                   two_rows(288, 528, 42, 44), 14, {"left": (36, 166), "right": (540, 166)}, 24, (252, 292, 72, 40), (208, 384, 40, 38), ((496, 63), 55), (80, 63),
                   {"SpeedNeedle": (P_MAIN[0], -SPEED), "TemperatureNeedle": ((496, 56), -84), "PowerNeedle": (stem(P_LEFT, UPPER), -HALF), "BatteryNeedle": (stem(P_LEFT, LOWER), 180 + QUARTER), "HourHand": (P_RIGHT[0], 0), "MinuteHand": (P_RIGHT[0], 0)},
                   warnings={"snow": (183, 528), "battery": (183, 572), "cup": (393, 528), "tire": (393, 572)}, warning_radius=14)

    def shapes(self, theme):
        rough = '<filter id="rough" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="11"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .22  0 0 0 0 .08  1.6 0 0 0 -.72"/></filter><filter id="cast" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="3" result="n"/><feDiffuseLighting in="n" surfaceScale="1.1" diffuseConstant="1.1" lighting-color="#fff"><feDistantLight azimuth="235" elevation="55"/></feDiffuseLighting></filter>'
        return self.common(theme, rough, radial("plate", (0, theme["plate"][0], 1), (1, theme["plate"][1], 1), at="cx='.5' cy='.35' r='.8'"), linear("brass", *theme["brass"], to="x2='.6' y2='1'"), linear("copper", *theme["copper"], to="x2='.3' y2='1'"), radial("face", (0, theme["face"][0], 1), (.6, theme["face"][0], 1), (1, theme["face"][1], 1)),
                           radial("fire", (0, "#fffbe0", 1), (.35, "#ffe05a", 1), (.75, "#ff8a1b", 1), (1, "#c83205", 1), at="cx='.5' cy='.7' r='.75'"), radial("warm", (0, "#ff8a2b", theme["warm"] * 1.6), (.5, "#ff6a1b", theme["warm"] * .6), (1, "#ff5a10", 0)), linear("water", *theme["water"])) + SHADE
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -80 80 {2 * HALF} battery 0 100 {-2 * QUARTER} temperature -20 40 {2 * HALF} distance 1 7 -128"
    hand_at = (0, 100 * LOWER)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), {"fire": kind("#000000", 0, .9, more=KIND)}, .8 if night else 0)
        s.board("cast iron", "cloud(q*.015)*2.2+noise(q*.8)*.16+noise(q*.27)*.22")
        ink, red, tag = "#17120b", "#a81c12", "#f3dfae"
        say = lambda text, at, size, colour=ink, weight=600, spacing=0: written(text, (at[0], at[1] + size * .04), size, colour, SLAB, weight, spacing)
        main, left, right = (MAIN, LEFT, RIGHT) if full else (P_MAIN, P_LEFT, P_RIGHT)
        if full:
            s.wet = [(22 + 44 * at, 24, 15) for at in (1, 4, 9, 13, 24, 27, 31, 35)] + [(22 + 44 * at, 592, 16) for at in (0, 3, 8, 12, 25, 30, 33)]
            for y in (22,):
                s.rivets(y, 0, 44, 5, "cast iron")
            s.box(-20, 452, 1640, 200, -4, 5, "cast iron", 2, 3)
            s.rivets(590, 0, 44, 5, "cast iron", 5)
            x, y, w, h = 598, 512, 404, 130
            s.windows.append((x, y, w, h, 2))
            s.code[-2] = s.code[-2].replace("h=U(h,vec2(ext(", "h=U(h,vec2(max(-box(q-vec2(800.,577.),vec2(200.,63.),44.),ext(", 1).replace("),", ")),", 0)
            s.code[-2] = f"h=U(h,vec2(max(ext(box(q-vec2(800.,552.),vec2(820.,100.),2.),p.z,-4.,5.,3.),max(HO(q),-box(q-vec2(800.,577.),vec2(200.,63.),44.))),{s.of('cast iron')}.));"
            s.add("ext(max(box(q-vec2(800.,577.),vec2(212.,75.),52.),-box(q-vec2(800.,577.),vec2(196.,59.),42.)),p.z,-40.,13.,4.)", "cast iron")
            s.folds = tools(.046, 5.0)
            s.add("max(box(q-vec2(800.,577.),vec2(200.,63.),42.),(p.z-BED(q))*.42)", "fire")
            for a in (640, 960):
                s.rivet(a, 507, 5, 13, "cast iron")
            s.pipe([(-20, 438), (545, 438), (545, -20)], 9, "copper", 17, 46)
            s.pipe([(1620, 438), (1069, 438), (1069, 340)], 9, "copper", 17, 40)
            s.pipe([(1069, 70), (1069, -20)], 9, "copper", 17)
            s.pipe([(-20, 56), (52, 56), (52, -20)], 8, "copper", 13, 26)
            s.pipe([(1620, 56), (1548, 56), (1548, -20)], 8, "copper", 13, 26)
            for line in ([(118, -20), (118, 66)], [(118, 286), (118, 438)], [(348, -20), (348, 66)], [(348, 286), (348, 438)], [(545, 252), (558, 252)], [(1482, -20), (1482, 66)], [(1482, 282), (1482, 300), (1538, 300)]):
                s.pipe(line, 6, "copper", 6, 14)
            for x_, y_ in ((118, 52), (118, 300), (348, 52), (348, 300), (1482, 52)):
                s.nut(x_, y_, 22, 13, True, z=8)
            s.joint(545, 252, "ud", 9, 16)
            for a in (118, 348):
                s.joint(a, 438, "ulr", 9, 16)
            for a in (1240,):
                s.nut(a, 438, 28, 22, False, z=16)
            s.pipe([(62, 438), (62, 300), (-20, 300)], 8, "copper", 17, 30)
            s.pipe([(1538, 438), (1538, 300), (1620, 300)], 8, "copper", 17, 30)
            s.valve(545, 86, 49, True, 11, 17, 5, 8)
            s.valve(62, 368, 46, True, 9, 17, 5, 20)
            s.valve(1538, 368, 46, True, 9, 17, 5, 50)
        else:
            s.wet = [(17 + 34 * at, 364, 12) for at in (0, 3, 13, 15)] + [(17 + 34 * at, 10, 12) for at in (5, 11)]
            s.rivets(362, 0, 34, 4, "cast iron")
            s.rivets(8, 0, 34, 4, "cast iron")
            s.pipe([(-20, 208), (80, 208), (110, 208)], 5.5, "copper", 6, 1)
            s.pipe([(80, 129), (80, 344)], 7, "copper", 12)
            s.pipe([(496, 127), (496, 344)], 7, "copper", 12)
            s.valve(80, 278, 37, True, 8, 12, 5, 20)
            for x_, y_ in ((80, 137), (80, 337), (496, 135)):
                s.nut(x_, y_, 22, 14, True, z=12)
            s.joint(80, 208, "udlr", 7, 12)
            s.nut(105, 208, 18, 9, False, z=7)
        small = (layout.window[0], layout.window[1] * 1.01)
        for ((x, y), r), n_ in ((main, 12), (left, 8), (right, 8), (small, 8)):
            s.gauge(x, y, r, "brass", "white dial", .12, n_, 12, screw="old brass")
            if night:
                s.print(f'<circle cx="{x}" cy="{y}" r="{r * .98}" fill="#c08a4a"/>', shines=True)
        lit = dict(shines=night)
        def scale(dial, reach, low, high, small, large, size, name, at, warns=lambda v: False):
            (m, r), on = dial, lambda v: -reach + 2 * reach * (v - low) / (high - low)
            tone = lambda v: red if warns(v) else ink
            every = lambda step: range(low, high + 1, step)
            s.print(f'<circle cx="{m[0]}" cy="{m[1]}" r="{r * .93}" fill="none" stroke="{ink}" stroke-width="{r * .006:.1f}"/>' + toned_ticks(m, r * .93, r * .885, on, [v for v in every(small) if (v - low) % large], max(1, r * .006), tone) + toned_ticks(m, r * .93, r * .84, on, every(large), max(1.8, r * .015), tone)
                    + "".join(say(abs(v), point(m, r * .70, on(v)), r * size, tone(v), 700) for v in every(large)) + say(name, (m[0], m[1] + r * at), r * (.085 if r > 130 else .115), ink, 500, 1), **lit)
        scale(main, SPEED, 0, MOST_SPEED, 5, 20, .128, "KM/H", -.34, lambda v: False)
        s.print(placed(shared_face(POWER_HALF, BATTERY_HALF), *left[0], left[1] / 100) + placed(shared_face(HEAT_HALF, AHEAD_HALF) + say_on_dial("\u00b0C", (0, -34), 12), *small[0], small[1] / 100), **lit)
        m, r = right
        s.print(ticks(m, r * .93, r * .88, range(0, 360, 6), r * .011, ink) + ticks(m, r * .93, r * .83, range(0, 360, 30), r * .029, ink) + "".join(type_and_turn(say, name, m, r * .67, at * 30, r * .185) for at, name in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")) if at % 3 == 0), **lit)
        a, top, wide, tall = TUBES[layout.name]
        c, nut, across = a + wide / 2, 26 if full else 20, 42 if full else 34
        s.slot((a, top, wide, tall), "brass", 6 if full else 5, 12, 8, "glass", 10)
        for y in (top - nut * .77, top + tall + nut * .77):
            s.nut(c, y, wide + 20 if full else wide + 16, nut, True, z=14)
        for share, name in ((0, "0"), (.5, "50"), (1, "100")):
            y = top + tall * (1 - share)
            s.box(a + wide + 8, y - 11, across, 22, -4, 5, "red enamel", 3)
            s.print(say(name, (a + wide + 8 + across / 2, y), 15, tag, 600), **lit)
        if full:
            names = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "PowerCounter": "POWER", "Battery": "BATTERY %", "Outside": "OUTSIDE °C", "RangeCounter": "RANGE KM"}
            for at in (257, 1343):
                s.plate((at - 178, 468, 356, 64), "plate", "brass", 24, (), 30, 0)
        else:
            names = {"TripCounter": "TRIP KM", "PowerCounter": "POWER", "Battery": "BATTERY %", "Outside": "OUTSIDE °C", "RangeCounter": "RANGE KM"}
        for name, text in names.items():
            x, y, w, h = layout.counters[name][1]
            e = 8 if full else 5
            s.plate((x - e, y - e - 13, w + 2 * e, h + 2 * e + 11), "red enamel", "brass", 6, (), 5, .8)
            s.print(say(text, (x + w / 2, y - e - 1), 12.5 if w > 90 else 10.5, tag, 600, .6), raised=True, **lit)
            s.slot((x - 1, y + 2, w + 2, h - 4), "brass", 2.5, 8, 3, "black", 6)
            s.print(rect(x - 1, y + 2, w + 2, h - 4, fill="#0d0b09", rx=3))
        for name in ("Speed",):
            s.slot(layout.counters[name][1], "brass", 6, -4, 3, "black", 7)
        for (x, y) in (layout.doors,):
            s.gauge(x, y, layout.window[1] * 1.01, "brass", "black dial", .16, 8, 8, screw="old brass")
        a, top, step, tall = layout.gears
        s.slot((a - 4, top - 2, 4 * step + 8, tall + 4), "brass", 7, 24 if full else 8, 6, "black", 6)
        x, y, w, h = layout.limit
        s.plate((x + 3, y + 3, w - 6, h - 6), "sign", None, -4, (), 6, 0)
        s.print(rect(x + 7, y + 7, w - 14, h - 14, fill="none", rx=4, stroke=red, stroke_width=h * .06), **lit)
        if night:
            s.glow += rect(x + 3, y + 3, w - 6, h - 6, fill="#b98a4c", rx=6) + rect(x + 7, y + 7, w - 14, h - 14, fill="none", rx=4, stroke=red, stroke_width=h * .06)
        for places, r in layout.lamp_groups():
            turns = places is layout.turns
            for x, y in places.values():
                s.well(x, y, r - 1, "brass", 12 if turns else 28 if full else 8, 5 if turns else 3.5)
                s.print(circle(x, y, r, fill="#0d0b09"))
        return s

    def scale_number(self, text, at, size, colour):
        return slab(text, at, size, colour)

    def bars(self, layout, theme):
        """From the limit on, the edge of the dial turns red, like the mark for the highest pressure on a boiler."""
        (main, r), (left, small) = (MAIN, LEFT) if layout.name == "full" else (P_MAIN, P_LEFT)
        red = self.red_scale(Dial(main, r, SPEEDS, 48, SPEED, r * .128, .70), (.93, .885), .84, (r * .006, r * .015), theme["hot"], band=(.962, r * .05))
        return {"LimitLine": red}

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def lamp(self, name, radius, theme, on):
        return super().lamp(name, radius, theme | {"lamp_off": "#4a3b28" if not theme["shines"] else "#33261a"}, on)

    def gear(self, letter, width, height, theme, chosen):
        sign = slab(letter, (0, 0), height * .82, "#ffc65a" if chosen else "#6d5a3e")
        return shining(sign) if chosen else sign

    def number(self, sign, width, height, theme, face):
        return slab("\u2212" if sign == "-" else sign, (0, height * (-.03 if face == "sign" and height in (42, 29) else .02)), height * .94, theme["sign_ink"] if face == "sign" and width >= 19 and height in (42, 29) else {"tenth": "#ff9a3c"}.get(face, "#f6e7bf"))

    def hands(self, layout, theme):
        night, light = theme["shines"], self.light(theme)
        main, left, right = (dial[1] for dial in ((MAIN, LEFT, RIGHT) if layout.name == "full" else (P_MAIN, P_LEFT, P_RIGHT)))
        one = lambda name, r, share, wide=.055: hand(f"steam-{name}-{r}-{night}", r * share, r * wide, r * .075, light, "#1c1a18", "old brass")
        lower = lambda name, r: hand(f"steam-{name}-{r}-{night}", r * .40, r * .06, r * .06, light, RED, "old brass", tail=.1)
        return {"SpeedNeedle": one("speed", main, .87), "PowerNeedle": one("power", left, .62, .08), "BatteryNeedle": lower("battery", left), "TemperatureNeedle": one("heat", layout.window[1], .62, .08),
                "HourHand": one("hour", right, .52, .10), "MinuteHand": one("minute", right, .80, .065)}

    def columns(self, layout, theme):
        """Water in a gauge glass, with slanted lines behind it that turn over below the water."""
        box = _, _, wide, tall = TUBES[layout.name]
        water = lambda colour: Column(box, 2 * tall, shown(tube(wide, 2 * tall, tall, colour, self.light(theme) | {"eye": "1."}, theme["shines"], stripes=True), 0, 0, wide, 2 * tall), "")
        return {"BatteryColumn": water("water"), "LowBatteryColumn": water("red")}

    def scene(self, theme):
        """A brass-framed gauge for the distance, and six taps on copper pipes for the doors: a tap across its pipe is an open door."""
        light, night = self.light(theme), theme["shines"]
        car, opened = taps(light, night)
        return Scene(self.shapes(theme), "", car, opened, hand=placed(hand(f"steam-ahead-{night}", 40, 6, 6, light, "#a81c12", "old brass", tail=.1).drawn, 0, 0, 1, 180), hand_rests_at=QUARTER, hand_reach=(12, 13, 46), hand_at=(0, 100 * LOWER))


if __name__ == "__main__":
    Steam().main(*sys.argv[1:])
