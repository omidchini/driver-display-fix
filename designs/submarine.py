"""The submarine with real light: painted steel, copper pipes, black gauges, red light at night."""
import sys
from assembly import FULL, PANEL, Wheels
from bench import SPEEDS, Dial, RedScale
from door_windows import hatch_plate
from drawing import SHADOW, arc, circle, light, linear, path, placed, radial, rect, shining, ticks, type_
from drawn_look import DrawnLook, LAMP_COLOURS, Layout, two_rows
from forge import Forge, Real, SHADE, brighter, hand, kind
from round_window import Scene
from scope import beam, echo, glass_of, noise, own_ship
from too_fast import in_a_bright_window
from vintage_pictures import point

NIGHT = brighter(dict(light1="-.45,-.75,.62", size1=".55,.18", colour1="1.9,.20,.10", light2=".95,.05,.55", size2=".10,.6", colour2=".9,.08,.03", room=".020,.003,.002", ceiling=".20,.022,.012", eye="900."), 1.7)
DAY = dict(light1="-.45,-.75,.62", size1=".55,.18", colour1="7.0,7.1,6.9", light2=".95,.05,.55", size2=".10,.6", colour2="2.6,2.9,3.0", room=".06,.07,.075", ceiling=".60,.63,.64", eye="900.")
HULL = "m.colour*=.80+.40*cloud(p.xy*.012); float c=cloud(p.xy*.09+4.); float e=cloud(p.xy*.5); if(c>.74&&e>.42){ m.colour=mix(vec3(.10,.045,.025),vec3(.20,.20,.19),step(.80,c)); m.coat=0.; m.rough=.6; }"
EXTRA = {"hull": kind("#7d8d85", 0, .42, .35, more=HULL), "rim paint": kind("#8f9c95", 0, .38, .45, more="float c=cloud(p.xy*.13+1.); m.colour*=.85+.3*c; if(c>.76){ m.colour=vec3(.30,.30,.29); m.metal=1.; m.coat=0.; m.rough=.35; }")}


def along(reach, share):
    return -reach + 2 * reach * share


SPEED, POWER, BATTERY = 135, 90, 90
MOST_SPEED = 240
FULL_TAGS = {"RANGE KM": (1142, 416, 150, 74), "OUTSIDE °C": (1142, 502, 150, 74)}
PANEL_TAGS = {"TRIP KM": (212, 457, 152, 50), "RANGE KM": (14, 516, 116, 66), "OUTSIDE °C": (446, 516, 116, 66)}
THEMES = {
    "Day": dict(hot="#ff3a26", steel="#8b9a94", low="#4c5853", shade=0, pipe=("#dfe6e2", "#7f8d87", "#c2ccc7", "#4b5651"), copper=("#ffd9b0", "#a5602c", "#e7a877", "#5e3114"), rim=("#eef2f0", "#7a8580", "#c9d1cd", "#454e4a", "#a5afaa"), dial=("#23282a", "#0b0e0f"), ink="#f4f1e2", quiet="#b9b8a8", red="#ff4a36", amber="#ffb43c", green="#5fd38a",
                plate="#15191a", plate_ink="#efe9d2", valve=("#d8382a", "#7c140c"), sonar=("#0f3a2a", "#041009"), ping="#7dffb0", glass=".30", shines=False, enamel="#f3eed8", enamel_ink="#15191a", hand="#fff4d8"),
    "Night": dict(hot="#ffb648", steel="#2a1412", low="#0b0403", shade=.45, pipe=("#6a2a22", "#2a0e0b", "#4a1c17", "#120504"), copper=("#7a2e1c", "#30100a", "#5a2014", "#150605"), rim=("#6e2c25", "#250c0a", "#4d1c18", "#120504", "#3a1512"), dial=("#170605", "#050101"), ink="#ff5a40", quiet="#a8301f", red="#ff2414", amber="#ff8a3c", green="#ff6a4c",
                  plate="#0a0202", plate_ink="#ff5a40", valve=("#5a120c", "#200504"), sonar=("#2a0705", "#080101"), ping="#ff6a4c", glass=".10", shines=True, enamel="#c8402c", enamel_ink="#120302", hand="#ff7a5c"),
}
WHEELS = Wheels("submarine", {"speed": (52, 82), "panel_speed": (36, 56), "drum": (26, 42), "tag": (27, 40), "limit": (26, 42), "tiny": (15, 24), "panel": (18, 28), "panel_tag": (24, 36), "panel_limit": (21, 35)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})
DEPTH, BALLAST, CELLS = ((800, 296), 250), ((346, 200), 136), ((1254, 200), 136)
PANEL_DEPTH, PANEL_BALLAST, PANEL_CELLS = ((288, 206), 172), ((86, 424), 68), ((490, 424), 68)


def sonar(theme):
    """The echo comes down from the ship ahead to the own bow. The further it is ahead, the more of its steps shine."""
    ping, foot = theme["ping"], 128
    drawn = circle(0, 0, 100, fill="url(#sonar)") + "".join(path("M0 {}L{:.1f} {:.1f}".format(foot, *point((0, foot), 260, angle)), stroke=ping, stroke_width=.8, opacity=.25) for angle in range(-40, 41, 10))
    drawn += "".join(arc((0, foot), radius, -50, 50, .8, ping, 'opacity=".28"') for radius in range(50, 225, 21))
    drawn += shining(path("M-26 -74L-20 -64H20L26 -74H12V-82H4V-90H-3V-82H-11V-74Z", fill=ping)) + path("M-9 100V80Q0 62 9 80V100Z", fill=ping, opacity=.9)
    steps = [shining(arc((0, foot), 61 + step * 18.6, -34, 34, 9, ping, 'stroke-dasharray="3 5"')) for step in range(7)]
    return f'<clipPath id="scope"><circle r="99"/></clipPath><g clip-path="url(#scope)">{drawn}</g>', [f'<clipPath id="scope"><circle r="94"/></clipPath><g clip-path="url(#scope)">{step}</g>' for step in steps]


HATCHES = {"left_front": (-62, -14), "right_front": (62, -14), "left_back": (-62, 32), "right_back": (62, 32), "hood": (0, -64), "trunk": (0, 68)}


def christmas_tree(theme):
    """The board that says which hatches are shut: a bar for shut, a broad red ring for open."""
    line = dict(fill="none", stroke=theme["quiet"])
    drawn = ""
    for x, y in HATCHES.values():
        drawn += circle(x, y, 16, fill="#050707", stroke=theme["quiet"], stroke_width=1.6) + shining(rect(x - 10, y - 3, 20, 6, fill=theme["green"], rx=1.5))
    return drawn


def hatch_open(theme):
    return {name: shining(circle(x, y, 17, fill="#ff3a24")) + circle(x, y, 8, fill="#2a0503") for name, (x, y) in HATCHES.items()}


def bolt(x, y, size, turned=20):
    six = "M" + "L".join("{:.1f} {:.1f}".format(*point((0, 0), size, step * 60)) for step in range(6)) + "Z"
    return placed(circle(1, 2, size * 1.25, fill="#0006") + circle(0, 0, size * 1.2, fill="url(#other_rim)") + path(six, fill="url(#rim)", stroke="#0006", stroke_width=.6), x, y, 1, turned)


def hull(size, frames, theme):
    width, height = size
    drawn = rect(0, 0, width, height, fill=theme["steel"]) + rect(0, 0, width, height, filter="url(#paint)", style="mix-blend-mode:multiply") + rect(0, 0, width, height, fill="url(#fall)")
    for x in frames:
        drawn += rect(x - 17, 0, 34, height, fill="url(#frame)", stroke="#0006") + "".join(bolt(x, y, 5, y) for y in range(26, height, 58))
    return drawn


def gauge(dial, bolts, theme):
    (x, y), radius = dial
    drawn = circle(x, y, radius * 1.13, fill="url(#rim)", filter="url(#shadow)") + circle(x, y, radius * 1.12, fill="none", stroke="#fff", stroke_opacity=.35, stroke_width=1.2)
    drawn += "".join(bolt(*point((x, y), radius * 1.072, (number + .5) * 360 / bolts), radius * .026 + 1.6, number * 47) for number in range(bolts))
    return drawn + circle(x, y, radius * 1.02, fill="url(#other_rim)") + circle(x, y, radius, fill="url(#dial)") + circle(x, y, radius * .995, fill="none", stroke="#000", stroke_width=3)


def lit(content, theme):
    return shining(content) if theme["shines"] else content


class Submarine(RedScale, Real, DrawnLook):
    sidebar_trim = "steel"
    name, title, fonts, themes, wheels = "submarine", "SUBMARINE", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -80 80 {2 * POWER} battery 0 100 {2 * BATTERY}"
    room_for_light, limit_to_the_end = 6, True
    limit_is_printed = True
    front, quiet, mark, behind_chosen = "#17221d", "#26332d", "#a3231a", "#ffffff80"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 396), "speed"), PowerCounter=((346, 266), "drum"), Battery=((1254, 266), "drum"), RangeCounter=((1217, 460), "tag"), Odometer=((384, 523), "panel"), TripCounter=((402, 556), "panel"), Outside=((1217, 546), "tag"), SpeedLimit=((800, 497), "limit")),
                  {"low": (1348, 446), "side": (1408, 446), "high": (1468, 446), "fog": (1528, 446), "hold": (1348, 526), "wheel": (1408, 526), "belt": (1468, 526), "brake": (1528, 526)}, 21, {"left": (509, 462), "right": (1091, 462)}, 31, (738, 450, 124, 86),
                  (222, 419, 58, 68), ((1505, 178), 80), (95, 178), {"SpeedNeedle": (DEPTH[0], -SPEED), "PowerNeedle": (BALLAST[0], -POWER), "BatteryNeedle": (CELLS[0], -BATTERY)},
                  warnings={"snow": (100, 446), "battery": (160, 446), "cup": (100, 526), "tire": (160, 526)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 272), "panel_speed"), PowerCounter=((86, 452), "tiny"), Battery=((490, 452), "tiny"), TripCounter=((288, 491), "panel"), RangeCounter=((72, 556), "panel_tag"), Outside=((504, 556), "panel_tag"), SpeedLimit=((288, 346), "panel_limit")),
                   two_rows(288, 534, 50, 45), 16, {"left": (59, 158), "right": (517, 158)}, 24, (242, 312, 92, 62), (208, 408, 40, 36), ((512, 64), 54), (64, 64),
                   {"SpeedNeedle": (PANEL_DEPTH[0], -SPEED), "PowerNeedle": (PANEL_BALLAST[0], -POWER), "BatteryNeedle": (PANEL_CELLS[0], -BATTERY)},
                   warnings={"snow": (163, 534), "battery": (163, 579), "cup": (413, 534), "tire": (413, 579)}, warning_radius=16)
    instruments = {"full": (DEPTH, BALLAST, CELLS), "panel": (PANEL_DEPTH, PANEL_BALLAST, PANEL_CELLS)}

    def shapes(self, theme):
        paint = ('<filter id="paint" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".05 .07" numOctaves="4" seed="4" result="n"/><feDiffuseLighting in="n" surfaceScale="1.3" diffuseConstant="1.05" lighting-color="#fff"><feDistantLight azimuth="235" elevation="62"/></feDiffuseLighting></filter>')
        fall = f'<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="{theme["shade"] * .5}"/><stop offset="1" stop-color="{theme["low"]}" stop-opacity=".9"/></linearGradient>'
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        frame = '<linearGradient id="frame" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".2" stop-color="#fff" stop-opacity=".05"/><stop offset=".85" stop-color="#000" stop-opacity=".15"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>'
        rounded = '<linearGradient id="round" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset=".3" stop-color="#000" stop-opacity="0"/><stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/></linearGradient>'
        return (f'<style>:root{{}}</style><defs>' + linear("rim", *theme["rim"], to="x2='.6' y2='1'") + linear("other_rim", *reversed(theme["rim"]), to="x2='.6' y2='1'") + radial("dial", (0, theme["dial"][0], 1), (1, theme["dial"][1], 1)) + radial("sonar", (0, theme["sonar"][0], 1), (1, theme["sonar"][1], 1), at="cx='.5' cy='.8' r='.9'")
                + linear("valve", *theme["valve"]) + light("weak", 2.4) + SHADOW + paint + fall + glass + frame + rounded + "</defs>") + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        s = Forge(layout.size, NIGHT if night else DAY, EXTRA, 1.5 if night else 0, 1.0)
        if layout.name == "panel":
            s.lamp_glass = "black dial"
        width, height = layout.size
        s.board("hull", "cloud(q*.05)*1.6+noise(q*.45)*.35")
        ink, red = (theme["ink"], theme["red"]) if night else ("#f1ede0", "#e2331f")
        lit = dict(shines=night)
        if full:
            for x in (0, 1600):
                s.box(x - 26, -20, 52, height + 40, -2, 9, "hull", 3, 3)
                s.rivets(x + (13 if not x else -13), 8, 46, 4.2, "rim paint", 9, True)
            s.rivets(588, 48, 46, 4.0, "rim paint")
            s.rivets(404, 48, 46, 4.0, "rim paint")
            for way in ([(-20, 21), (640, 21), (640, -20)], [(1620, 21), (960, 21), (960, -20)]):
                s.pipe(way, 10, "rim paint", 12, 22)
            for x in (150, 400, 1200, 1450):
                s.box(x - 9, 4, 18, 34, 0, 25, "steel", 2, 3)
                s.screw(x, 8, 3.2, 25)
                s.screw(x, 34, 3.2, 25)
            s.pipe([(-20, 392), (509, 392), (509, 21)], 9, "copper", 15)
            s.pipe([(1620, 392), (1091, 392), (1091, 21)], 9, "copper", 15)
            for x in (120, 1480):
                s.nut(x, 392, 26, 20, False, z=14)
            for x in (509, 1091):
                s.nut(x, 48, 28, 20, True, z=14)
            s.pipe([(509, 392), (509, 640)], 8, "copper", 13, 5)
            s.pipe([(1091, 392), (1091, 640)], 8, "copper", 13, 5)
            s.valve(509, 552, 35, True, 8, 13, 5, 12)
            s.valve(1091, 552, 35, True, 8, 13, 5, 40)
        else:
            s.pipe([(-20, 136), (20, 136), (20, 330), (-20, 330)], 6, "copper", 10, 18)
            s.pipe([(596, 136), (556, 136), (556, 330), (596, 330)], 6, "copper", 10, 18)
            for x in (20, 556):
                s.nut(x, 212, 18, 14, True, z=9)
            s.handwheel(20, 268, 17, turned=10, z=16)
            s.handwheel(556, 268, 17, turned=30, z=16)
            s.rivets(592, 10, 40, 3, "rim paint")
        speed, power, battery = self.instruments[layout.name]
        for ((x, y), r), screws in ((speed, 16), (power, 8), (battery, 8)):
            s.gauge(x, y, r, "rim paint", "black dial", .12, screws, 14, lip="satin")
        for (x, y) in (layout.window[0], layout.doors):
            s.gauge(x, y, layout.window[1] * 1.01, "rim paint", "black dial", .15, 8, 8, lip="satin")
        m, r = speed
        on = lambda v: along(SPEED, v / MOST_SPEED)
        say = lambda text, at, size, colour=ink, weight=600, spacing=0: type_(text, at, size, colour, weight, 90, spacing)
        s.print(ticks(m, r * .94, r * .89, [on(v) for v in range(0, 241, 5)], r * .007, ink) + ticks(m, r * .94, r * .84, [on(v) for v in range(0, 241, 20)], r * .015, ink)
                + "".join(say(v, point(m, r * .715, on(v)), r * .112) for v in range(0, 241, 20)) + say("KM/H", (m[0], m[1] - r * .38), r * .07, ink, 500, 1.5), **lit)
        for (m, r), reach, numbers, name, bands in ((power, POWER, ("80", "20", "0", "20", "80"), "POWER", ((0, 1, "#3a4240" if not night else "#4a140c"),)), (battery, BATTERY, ("0", "25", "50", "75", "100"), "BATTERY %", ((0, .15, red if not night else theme["hot"]), (.15, 1, "#4fd39a" if not night else "#8a2a18")))):
            large = r > 100
            s.print("".join(arc(m, r * .955, along(reach, a), along(reach, b), r * .036, colour) for a, b, colour in bands) + ticks(m, r * .92, r * .85, [along(reach, i / (32 if large else 16)) for i in range(33 if large else 17)], r * .009, ink) + ticks(m, r * .92, r * .79, [along(reach, i / 4) for i in range(5)], r * .02, ink)
                    + "".join(say(t, point(m, r * .60, along(reach, i / 4)), r * (.13 if large else .20)) for i, t in enumerate(numbers) if large or i in (0, 4)) + say(name, (m[0], m[1] + r * (.72 if large else .80)), r * (.085 if large else .125), ink, 500, .8), **lit)
        for name, box in (FULL_TAGS if full else PANEL_TAGS).items():
            if box[3]:
                x, y, w, h = box
                s.plate(box, "plate", "satin", 5, ((x + 10, y + 12, 3), (x + w - 10, y + 12, 3)) if full else ())
                s.print(say(name, (x + w / 2, y + 14), 11 if full else 10, ink, 600, 1.2), **lit)
        for name in ("Speed", "PowerCounter", "Battery"):
            s.slot(layout.counters[name][1], "satin", 5 if full or name == "Speed" else 3, -6, 3, "black", 7)
        left, top, step, tall = layout.gears
        s.slot((left - 3, top - 2, 4 * step + 6, tall + 4), "satin", 6, 7, 5)
        x, y, w, h = layout.limit
        s.plate((x + 3, y + 3, w - 6, h - 6), "print", None, -9, (), 5, 0)
        s.print(rect(x + 3, y + 3, w - 6, h - 6, fill="#e9dfc4" if not night else "#1d0704") + rect(x + 7, y + 7, w - 14, h - 14, fill="none", rx=3, stroke="#b3201a" if not night else "#ff4a30", stroke_width=2.4) + say("DO NOT EXCEED", (x + w / 2, y + h * .21), h * .12, "#1a1410" if not night else "#c8402c", 600), **lit)
        if full:
            s.plate((1310, 412, 256, 164), "plate", "satin", 5, ((1322, 424, 3), (1554, 424, 3), (1322, 564, 3), (1554, 564, 3)), relief=0)
            s.plate((56, 412, 148, 164), "plate", "satin", 5, ((68, 424, 3), (192, 424, 3), (68, 564, 3), (192, 564, 3)), relief=0)
            s.print("".join(say(name, (x, y + 33), 9, ink, 500, .5) for (x, y), name in zip((*layout.lamps.values(), *layout.warnings.values()), ("LOW", "SIDE", "HIGH", "FOG", "HOLD", "STEER", "BELT", "BRAKE", "FROST", "BATTERY", "BREAK", "TIRE"))), **lit)
            s.plate((218, 502, 240, 74), "plate", "satin", 5)
            s.print(say("TOTAL KM", (264, 523), 12.5) + say("TRIP KM", (264, 556), 12.5), **lit)
            for name, (x, y) in (("HATCHES", (95, 288)), ("SONAR", (1505, 288))):
                s.plate((x - 42, y - 10, 84, 20), "plate", None, 4, (), 4)
                s.print(say(name, (x, y + 1), 11.5, ink, 600, 2), **lit)
        for places, r in layout.lamp_groups():
            turns = places is layout.turns
            for x, y in places.values():
                s.well(x, y, r - 1, "satin" if turns else "steel", (26 if turns else 9) if full else 6, 5 if turns else 3.5)
                s.print(circle(x, y, r, fill="#0a0d0d" if not night else "#0c0202"))
        return s

    def scale_number(self, text, at, size, colour):
        return type_(text, at, size, colour, 600, 90)

    def bars(self, layout, theme):
        (main, r), (left, small), _ = self.instruments[layout.name]
        red = self.red_scale(Dial(main, r, SPEEDS, 48, SPEED, r * .112, .715), (.94, .89), .84, (r * .007, r * .015), theme["hot"], band=(.968, r * .036))
        return {"LimitLine": red}

    def warned(self, number, box, colour):
        return in_a_bright_window(number, box, colour)

    def echo(self, theme, step):
        return echo(*self.phosphor(theme), step)

    def phosphor(self, theme):
        return ("#ff4a26", "#ffd0b4") if theme["shines"] else ("#3dff8c", "#e4ffee")

    def scene(self, theme):
        colour, hot = self.phosphor(theme)
        behind = glass_of(f"sonar-{'Night' if theme['shines'] else 'Day'}", self.light(theme), colour, .42) + noise(colour, 5, 420) + own_ship(hot)
        return Scene(self.shapes(theme), behind, hatch_plate(self.light(theme), theme["shines"]) + christmas_tree(theme), hatch_open(theme), echoes=[self.echo(theme, step) for step in range(1, 8)], beam=beam(colour, hot))

    def lamp(self, name, radius, theme, on):
        if theme["shines"]:
            theme = theme | {"lamps": dict.fromkeys(LAMP_COLOURS, "#ff7a4a") | {name: LAMP_COLOURS[name] for name in ("left", "right", "brake", "belt", "snow", "battery", "cup", "tire", "flat")}, "lamp_off": "#2a0f0b"}
        return super().lamp(name, radius, theme, on)

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def gear(self, letter, width, height, theme, chosen):
        sign = type_(letter, (0, 1), height * .62, theme["amber"] if chosen else "#59605e" if not theme["shines"] else "#6a241a", 600, 90)
        return shining(sign) if chosen else sign

    def number(self, sign, width, height, theme, face):
        return type_("\u2212" if sign == "-" else sign, (0, height * (.12 if face == "sign" else .02)), height * (.80 if face == "sign" else .88), {"tenth": theme["amber"], "sign": "#1a1410" if not theme["shines"] else "#ff8a6a"}.get(face, theme["ink"]), 600, 90)

    def hands(self, layout, theme):
        night = theme["shines"]
        light = NIGHT if night else DAY
        speed, power, battery = (dial[1] for dial in self.instruments[layout.name])
        one = lambda r, share: hand(f"submarine-{layout.name}-{r}-{night}", r * share, r * .062, r * .075, light, "#f3ead0" if not night else "#ff7a5c", "dark steel", 1.3 if night else None)
        return {"SpeedNeedle": one(speed, .87), "PowerNeedle": one(power, .80), "BatteryNeedle": one(battery, .80)}


if __name__ == "__main__":
    Submarine().main(*sys.argv[1:])
