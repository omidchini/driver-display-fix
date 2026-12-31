"""Builds the tourer look, after the dials of a large British saloon: pale faces with a cut pattern and golden hands beside a dark screen, into build/tourer/ui from the maker's own screens.

Usage: python designs/tourer.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import arc, path, type_
from drawn_look import Layout
from forge import Forge, brighter, kind, made_hand, stops, v2
from lit_screen import POWER_MARKS, SPEED_MARKS, LitScreen, evenly, fine_lines, pieces_of_an_arc, studio
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, light="#ffffff", quiet="#c9c4b8", dim="#6d6a66", red="#ff3324", pane="#26282c", mark="#8d9299", gap="#e2a94c", lamp_off="#6d6a66", ink="#1b1713", fast="#b0170d", track="#a79f90", filled="#8a5a14", line="#cfcac0", dial="#1b1713"),
    "Night": dict(shines=True, light="#d8d2c6", quiet="#8f897d", dim="#4b4844", red="#e02c1e", pane="#191a1d", mark="#5c5f64", gap="#c08a36", lamp_off="#454340", ink="#eadfc6", fast="#ff5a3c", track="#4a443a", filled="#e0a03c", line="#7d786e", dial="#eadfc6"),
}
WHEELS = Wheels("tourer", {"speed": (82, 134), "panel_speed": (57, 92), "dial": (13, 24), "panel_dial": (12, 21), "text": (15, 27), "clock": (17, 30), "small": (13, 24), "range": (13, 22), "limit": (12, 24), "panel_limit": (12, 23)},
                {name: dict.fromkeys(range(3), "dial") for name in ("Battery", "Outside")}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
TURN, FAST = 270, 135
on = lambda share: TURN * (share - .5)
# The middles of the dials for power and speed, their radius, and the board as its middle, half of what is straight, and the radius of its corners.
DIALS = {"full": (((300, 292), (1300, 292)), 206, ((800, 292), (538, 30), 232)), "panel": (((150, 152), (426, 152)), 112, ((288, 298), (138, 146), 118))}
DAY = studio("7.4,7.2,6.9", "4.0,4.1,4.3")
NIGHT = brighter(DAY, .30)
CUT = "vec2 k=abs(fract(vec2(p.x+p.y,p.x-p.y)/{step})-.5); float e=min(k.x,k.y); m.colour*=.62+.62*smoothstep(0.,.42,e); m.rough=.34;"
GOLD = {"gold": kind("#e2a94c", 1, .16, more="m.shine=vec3(.16,.08,.01);"), "lit gold": kind("#e2a94c", 1, .16, more="m.shine=vec3(1.0,.52,.10);"), "ink": kind("#0b0b0c", 0, .12, .8)}


class Tourer(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "tourer", "GRAND TOURER", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {TURN} power -80 80 {TURN}"
    weight = 500
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 268), "speed"), SpeedLimit=((800, 408), "limit"), Outside=((290, 230), "dial"), Battery=((1290, 230), "dial"), TripCounter=((300, 392), "small"), RangeCounter=((288, 422), "range"), Odometer=((626, 494), "text"), Clock=((998, 494), "clock")),
                  {name: (800 + side * (37 + 78 * at), 146) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 20, {"left": (586, 236), "right": (1014, 236)}, 22, (766, 374, 68, 68),
                  (1250, 351, 25, 100), ((998, 418), 100), (610, 418), {"PowerNeedle": ((300, 292), on(0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((1300, 292), on(0)))})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 326), "panel_speed"), SpeedLimit=((432, 326), "panel_limit"), Outside=((145, 118), "panel_dial"), Battery=((421, 118), "panel_dial"), TripCounter=((156, 492), "small"), RangeCounter=((392, 492), "small")),
                   {name: (113 + 50 * at, 540) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 19, {"left": (74, 326), "right": (502, 326)}, 21, (400, 294, 64, 64),
                   (212, 410, 38, 42), ((462, 430), 100), (114, 430), {"PowerNeedle": ((150, 152), on(0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((426, 152), on(0)))})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        centres, r, ((x, y), (across, down), corner) = DIALS[layout.name]
        night, full = theme["shines"], layout is self.full
        pale = "#6a6353" if night else "#dcd8cf"
        s = Forge(layout.size, self.light(theme), GOLD | {"hide": kind("#6b3a1c", 0, .52, .2, more="m.colour*=.80+.34*cloud(p.xy*.02);"), "gloss": kind("#050506", 0, .05, 1, painted=True), "polish": kind("#e6e6e4", 1, .07),
            "cut": kind(pale, .75, .32, more=CUT.format(step="9." if full else "7."), painted=True), "plain": kind(pale, .45, .26, grain=1, amount=.16, painted=True), "window": kind("#0b0b0c", 0, .12, .8, painted=True)}, glows=1.0 if night else 0, exposure=.95)
        s.board("hide", "noise(q*.5)*.5-1.2")
        rim, inner = (18, 4) if full else (15, 4)
        board = lambda more: f"(length(max(abs(q-{v2(x, y)})-{v2(across, down)},0.))-{corner + more}.)"
        s.add(f"ext({board(rim)},p.z,-20.,24.,8.)", "polish")
        s.code.append(f"{{ float d={board(inner)}; h.x=max(h.x,-ext(d,p.z,2.,99.,.5)); h=U(h,vec2(ext(d,p.z,-20.,3.,.5),{s.of('gloss')}.)); }}")
        for c, marks in zip(centres, (POWER_MARKS, SPEED_MARKS)):
            s.ring(*c, r * .985, r * 1.045, 0, 20 if full else 14, "polish", 4 if full else 3)
            s.disc(*c, r * .985, 0, 8, "cut", .4)
            s.ring(*c, r * .70, r * .97, 0, 8.8, "plain", .4)
            s.disc(*c, r * .60, 0, 9.6, "plain", .6)
            s.print(self.printed(theme, c, r, marks, full), shines=night)
            if full:
                window = c[0], c[1] + r * .53
                s.ring(*window, 50, 55, 0, 14, "polish", 2)
                s.disc(*window, 50, 0, 10.4, "window", .4)
        return s

    def printed(self, theme, c, r, marks, full):
        speed, last = marks is SPEED_MARKS, len(marks) - 1
        ink = theme["ink"]
        drawn = fine_lines(c, r * .965, (.045, .06, .095), on, 48, 4 if speed else 6, ink, 1.8 if full else 1.3)
        drawn += "".join(type_(value, point(c, r * .785, on(at / last)), 25 if full else 16.5, theme["fast"] if speed and value > FAST else ink, 600, 105 if full else 88) for at, value in enumerate(marks))
        if speed:
            drawn += arc(c, r * .955, on(140 / 240), on(1), r * .02, theme["fast"])
        top, reach, wide = self.small_scale(c, r)
        drawn += arc(top, reach, -52, 52, wide, theme["track"])
        drawn += type_("%" if speed else "\u00b0C", (c[0] + (26 if full else 25), c[1] - (61 if full else 33)), 19 if full else 14, ink, 500, 90, anchor="start") + type_("km/h" if speed else "kW", (c[0], c[1] + (35 if full else 48)), 17 if full else 14, ink, 500, 95)
        return drawn

    def small_scale(self, c, r):
        """Its hub, radius and width."""
        return (c[0], c[1] - r * .115), r * .38, r * .045

    def background(self, theme, layout):
        light, quiet = theme["light"], theme["quiet"]
        word = lambda text, at, size, anchor="middle": type_(text, at, size, quiet, 600, 105, anchor=anchor)
        drawn = self.closed_doors(theme, layout) + self.closed_gap(theme, layout)
        if layout is self.full:
            drawn += path("M488 122L520 178H1080L1112 122", fill="none", stroke=theme["line"], stroke_width=3) + word("km/h", (800, 352), 20) + word("GAP", (998, 456), 12) + word("km", (686, 495), 19, "start") + word("TRIP", (300, 371), 12) + word("km", (311, 423), 17, "start") + path("M266 407H334", stroke=quiet, stroke_width=1.4)
        else:
            drawn += word("km/h", (288, 385), 17) + word("GAP", (462, 466), 12) + word("TRIP km", (198, 493), 14, "start") + word("RANGE km", (418, 493), 14, "start")
        return super().background(theme, layout) + drawn

    def gear(self, letter, width, height, theme, chosen):
        """On the wide screen only the chosen one shows, large, in the middle of the place for all four."""
        if height < 2 * width:
            return super().gear(letter, width, height, theme, chosen)
        return type_(letter, ((1.5 - "PRND".index(letter)) * width, 2), 54, theme["light"], 500, 100) if chosen else ""

    def hands(self, layout, theme):
        r, light = DIALS[layout.name][1], self.light(theme)
        gold = "lit gold" if theme["shines"] else "gold"

        def golden(s, hub):
            s.rod(hub, 0, 0, r * .885, max(2, r * .0145), 9, gold)
            s.disc(*hub, r * .078, 0, 15, gold, r * .024)
            s.disc(*hub, r * .044, 0, 17, "ink", r * .01)
        side = round(r * .078) + 4
        one = made_hand(f"golden-{r}-{theme['shines']}", light, side, round(r * .885) + 6, side, GOLD, golden)
        return {"SpeedNeedle": one, "PowerNeedle": one} | stops(round(r * .985), light, "#c22418", "chrome")

    def bars(self, layout, theme):
        centres, r, _ = DIALS[layout.name]
        filled = lambda number: theme["filled"]
        return {name: pieces_of_an_arc(name, *self.small_scale(c, r), evenly(-52, 52, count), filled) for name, c, count in (("TemperatureBar", centres[0], 16), ("BatteryBar", centres[1], 15))}

    tile_view, front, quiet, mark = (1070, 60, 460), "#fff3dc", "#f0dcc4", "#e2a94c"
    sidebar_board = "hide"


if __name__ == "__main__":
    Tourer().main(*sys.argv[1:])
