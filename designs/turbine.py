"""Builds the turbine look, after a show car with three deep tubes: brushed metal, blue light far inside, and an arc that follows the speed, into build/turbine/ui from the maker's own screens.

Usage: python designs/turbine.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import rect, shining, ticks, type_
from drawn_look import Layout
from forge import Forge, brighter, kind, made_hand, stops, v2
from lit_screen import POWER_MARKS, SPEED_MARKS, LitScreen, evenly, pieces_of_an_arc, studio
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, light="#eaf6ff", quiet="#8fc4ff", dim="#6d86b8", red="#ff3a26", pane="#16203a", mark="#7f93c4", gap="#8fc4ff", lamp_off="#5d6d94", line="#dbe9ff", arc="#ff4fb0"),
    "Night": dict(shines=True, light="#b9cfe2", quiet="#5f8fc6", dim="#46587c", red="#e02c1e", pane="#101729", mark="#53628a", gap="#6ea3dc", lamp_off="#3c4762", line="#a9bede", arc="#d23c8e"),
}
WHEELS = Wheels("turbine", {"speed": (45, 72), "panel_speed": (35, 56), "side": (22, 38), "panel_side": (14, 25), "text": (15, 26), "panel_text": (14, 25), "clock": (17, 30), "limit": (12, 22), "panel_limit": (11, 20)}, {}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
SPEED_TURN, SIDE_TURN = 280, 260
speed_on, side_on = (lambda share: SPEED_TURN * (share - .5)), (lambda share: SIDE_TURN * (share - .5))
# The tube of the speed with its radius, then those of power and battery.
TUBES = {"full": (((800, 256), 226), ((408, 366), (1192, 366)), 150), "panel": (((288, 176), 150), ((96, 338), (480, 338)), 78)}
# How much of the tube the dark glass in its middle covers, and where the numbers of the speed stand.
MIDDLE = {"full": (.47, .63), "panel": (.56, .675)}
DAY = studio("4.6,4.7,5.0", "2.8,3.0,3.6")
NIGHT = brighter(DAY, .34)
HAND = {"hand": kind("#eaf2ff", 0, .2, .5, more="m.shine=vec3(.7,.85,1.2);")}
BARS_OF_GLASS = {"full": ((500, 508, 600, 82), (18, 500, 244, 82), (1338, 500, 244, 82), (24, 26, 412, 60), (1164, 26, 412, 60)), "panel": ((196, 348, 184, 88), (20, 446, 536, 82), (20, 540, 536, 50))}


class Turbine(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "turbine", "TURBINE", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {SPEED_TURN} power -80 80 {SIDE_TURN} battery 0 100 {SIDE_TURN}"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 238), "speed"), SpeedLimit=((800, 318), "limit"), PowerCounter=((408, 366), "side"), Battery=((1192, 366), "side"), Odometer=((188, 523), "text"), TripCounter=((203, 558), "text"), RangeCounter=((1512, 523), "text"), Outside=((1512, 558), "text"), Clock=((880, 550), "clock")),
                  {name: (75 + side * 1140 + at * 62, 56) for side, group in ((0, ("fog", "high", "side", "low")), (1, ("", "", "hold", "wheel", "belt", "brake"))) for at, name in enumerate(group) if name}, 22, {"left": (500, 110), "right": (1100, 110)}, 26, (773, 291, 54, 54),
                  (674, 529, 34, 42), ((1012, 546), 100), (588, 549), gear_sign=(738, 164, 124, 38), warnings={"snow": (323, 56), "battery": (385, 56), "cup": (1215, 56), "tire": (1277, 56)}, needles={"PowerNeedle": ((408, 366), side_on(0)), "BatteryNeedle": ((1192, 366), side_on(0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 256), speed_on(0)))})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 152), "panel_speed"), SpeedLimit=((288, 214), "panel_limit"), PowerCounter=((96, 338), "panel_side"), Battery=((480, 338), "panel_side"), TripCounter=((322, 366), "panel_text"), RangeCounter=((338, 393), "panel_text"), Outside=((338, 420), "panel_text")),
                   {name: (46 + 44 * at, 565) for at, name in enumerate(("low", "side", "high", "fog", "", "", "", "", "hold", "wheel", "belt", "brake")) if name}, 18, {"left": (52, 52), "right": (524, 52)}, 26, (264, 190, 48, 48),
                   (206, 466, 41, 42), ((466, 484), 100), (110, 487), gear_sign=(247, 102, 82, 22), warnings={name: (222 + 44 * at, 565) for at, name in enumerate(("snow", "battery", "cup", "tire"))}, needles={"PowerNeedle": ((96, 338), side_on(0)), "BatteryNeedle": ((480, 338), side_on(0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 176), speed_on(0)))})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        ((middle, large), sides, small), full, night = TUBES[layout.name], layout is self.full, theme["shines"]
        deep = .55 if night else 1
        s = Forge(layout.size, self.light(theme), {"flow": kind("#8b9098", 1, .34, grain=3, amount=.04), "brush": kind("#c8c6c2", 1, .24, grain=1, amount=.09), "polish": kind("#dfe1e4", 1, .07), "deep": kind("#04050c", 0, .30, .4, painted=True),
            "lens": kind("#2f6dff", 0, .1, 1, more=f"float d=length(p.xy-m.centre); m.shine=vec3(.10,.30,1.5)*{deep:.2f}*(.08+.55*smoothstep({small * .13:.1f},{small * .36:.1f},d));", grain=1), "blue ring": kind("#8fc4ff", 0, .3, more=f"m.shine=vec3(.10,.28,1.25)*{deep:.2f};"),
            "spoke": kind("#dfe6ff", 1, .12), "smoked": kind("#060709", 0, .06, 1)}, glows=.6 if night else .95)
        # Long slats that flow across, as sand does in the wind.
        s.board("flow", "-(.5+.5*sin((q.y+40.*sin(q.x*.0036+1.))*.085))*2.6")
        for side in sides:
            s.code.append(f"{{ vec2 a={v2(*middle)},b={v2(*side)}; float k=clamp(dot(q-a,b-a)/dot(b-a,b-a),0.,1.); float d=length(q-mix(a,b,k))-{small * .49:.1f}; d=max(d,max({large:.1f}-length(q-a),{small:.1f}-length(q-b))); h=U(h,vec2(ext(d,p.z,-26.,{large * .16:.1f},{small * .2:.1f}),{s.of('brush')}.)); }}")
        for c, r, high in ((middle, large, large * .345), *((side, small, small * .4) for side in sides)):
            s.holes.append((*c, r * .93))
            s.ring(*c, r * .90, r * 1.10, -30, high, "brush", r * .031)
            s.ring(*c, r * .90, r * .925, -30, high + 2, "polish", 2)
            s.disc(*c, r * .91, -60, -40, "deep", .4)
        glass, _ = MIDDLE[layout.name]
        s.ring(*middle, large * .845, large * .862, -40, -18, "blue ring", 1)
        s.disc(*middle, large * glass, -40, -14, "smoked", 3)
        s.ring(*middle, large * (glass - .005), large * (glass + .02), -40, -8, "polish", 2)
        for side in sides:
            s.ring(*side, small * .85, small * .87, -40, -14, "blue ring", 1)
            s.disc(*side, small * .36, -40, -26, "lens", 8 if full else 5)
            for angle in range(0, 360, 45):
                s.rod(side, angle + 22.5, small * .38, small * .52, 1.6 if full else 1, -28, "spoke")
        s.print(self.printed(theme, layout), shines=True)
        for x, y, width, height in BARS_OF_GLASS[layout.name]:
            s.box(x, y, width, height, -10, 22 if full else 14, "smoked", min(26, height / 2 - 1), 5)
        for x, y in layout.turns.values():
            s.disc(x, y, 34, -10, 14, "smoked", 5)
        return s

    def printed(self, theme, layout):
        ((middle, large), sides, small), full = TUBES[layout.name], layout is self.full
        blue, line = theme["quiet"], theme["line"]
        number = lambda value, c, reach, angle, size: type_(value, point(c, reach, angle), size, theme["light"], 600, 112 if full else 95)
        _, reach = MIDDLE[layout.name]
        drawn = ticks(middle, large * .83, large * .77, [speed_on(at / 96) for at in range(97)], 1.7 if full else 1.2, blue) + ticks(middle, large * .84, large * .75, [speed_on(value / 240) for value in range(0, 241, 10)], 2.6 if full else 1.8, line) + ticks(middle, large * .84, large * .73, [speed_on(value / 240) for value in SPEED_MARKS], 5 if full else 3.4, line)
        drawn += "".join(number(value, middle, large * reach, speed_on(value / 240), 20 if full else 15) for value in SPEED_MARKS) + type_("km/h", point(middle, large * .70, 180), 17 if full else 14, blue, 600, 105)
        marks = POWER_MARKS if full else [value if at % 2 == 0 else "" for at, value in enumerate(POWER_MARKS)]
        for c, names, parts, word in ((sides[0], marks, 32, "kW"), (sides[1], (0, 25, 50, 75, 100) if full else (0, "", 50, "", 100), 20, "%")):
            last = len(names) - 1
            drawn += ticks(c, small * .83, small * .76, [side_on(at / parts) for at in range(parts + 1)], 1.8 if full else 1.2, blue) + ticks(c, small * .84, small * .73, [side_on(at / last) for at in range(last + 1)], 4 if full else 2.6, line)
            drawn += "".join(number(value, c, small * (.625 if full else .60), side_on(at / last), 17 if full else 13.5) for at, value in enumerate(names)) + type_(word, (c[0], c[1] + small * .70), 16 if full else 13, blue, 600, 105)
        return drawn

    def background(self, theme, layout):
        word = lambda text, at, size=13, anchor="start": type_(text, at, size, theme["quiet"], 600, 108, anchor=anchor)
        if layout is self.full:
            drawn = word("TOTAL", (38, 524)) + word("TRIP", (38, 559)) + word("RANGE", (1358, 524)) + word("OUTSIDE", (1358, 559)) + word("km", (1538, 524), 15) + word("\u00b0C", (1538, 559), 15) + word("GAP", (1012, 579), 11, "middle")
        else:
            drawn = word("TRIP", (210, 367)) + word("RANGE", (210, 394)) + word("OUT \u00b0C", (210, 421)) + word("GAP", (466, 518), 11, "middle")
        return super().background(theme, layout) + drawn + self.closed_doors(theme, layout) + self.closed_gap(theme, layout)

    def gear_sign(self, text, width, height, theme, colour):
        size = height * .42
        wide, tall = size * (1.4 + .78 * len(text)), size * 1.65
        return shining(rect(-wide / 2, -tall / 2, wide, tall, fill="none", stroke=colour, stroke_width=size * .12, rx=tall / 2) + type_(text, (0, size * .04), size, colour, 700, 105, size * .07))

    def hands(self, layout, theme):
        ((_, large), _, small), light, full = TUBES[layout.name], self.light(theme), layout is self.full

        def bright(r, start):
            """It floats over the scale, without a hub."""
            thick = max(1.8, r * .0106)
            return made_hand(f"turbine-{r}-{theme['shines']}", light, 6, round(r * .84) + 3, 4, HAND, lambda s, hub: s.rod(hub, 0, r * start, r * .84, thick, 6, "hand"))
        side = bright(small, .40)
        return {"SpeedNeedle": bright(large, MIDDLE[layout.name][0] + .02), "PowerNeedle": side, "BatteryNeedle": side} | stops(round(large * .91), light, "#c22418", "chrome")

    def bars(self, layout, theme):
        (middle, large), _, _ = TUBES[layout.name]
        return {"SpeedBar": pieces_of_an_arc("SpeedBar", middle, large * .88, large * .03, evenly(speed_on(0), speed_on(1), 48), lambda number: theme["arc"])}

    tile_view, front, quiet, mark, sidebar_board = (600, 40, 400), "#eaf6ff", "#8fc4ff", "#ff4fb0", "flow"


if __name__ == "__main__":
    Turbine().main(*sys.argv[1:])
