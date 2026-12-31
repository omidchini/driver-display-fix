"""Builds the floating look, after the dial of a Swedish sports car: three scales one inside the other with three open hands, over carbon and orange leather, into build/floating/ui from the maker's own screens.

Usage: python designs/floating.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from carbon import WEAVE
from drawing import ticks, type_
from drawn_look import Layout
from forge import Forge, brighter, kind, made_hand, stops, v2
from lit_screen import POWER_MARKS, SPEED_MARKS, LitScreen, studio
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, light="#f4f1ea", quiet="#b9b6b0", dim="#8d8a8a", red="#ff3a26", pane="#56545a", mark="#b3afb2", lamp_off="#777b80"),
    "Night": dict(shines=True, light="#d0c9bc", quiet="#87837b", dim="#565353", red="#e02c1e", pane="#38363b", mark="#837f83", lamp_off="#474a4e"),
}
WHEELS = Wheels("floating", {"speed": (35, 52), "panel_speed": (45, 66), "window": (25, 42), "panel_window": (22, 38), "text": (17, 29), "limit": (12, 22), "panel_limit": (14, 26)}, {}, {"Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
SPEED_TURN, TURN, SMALL_TURN = 330, 280, 220
speed_on, on, small_on = ((lambda share, turn=turn: turn * (share - .5)) for turn in (SPEED_TURN, TURN, SMALL_TURN))
# The large dial and its radius, then the small ones by what they show, and theirs.
DIAL = {"full": ((800, 268), 246), "panel": ((288, 172), 156)}
SMALLS = {"full": (dict(clock=(344, 262), warmth=(271, 388), gap=(417, 388), doors=(1256, 262), range=(1183, 388), battery=(1329, 388)), 69), "panel": (dict(warmth=(64, 66), range=(512, 66), gap=(64, 288), battery=(512, 288)), 56)}
PODS = ((344, 346), (1256, 346)), 160
DAY = studio("4.4,4.4,4.3", "2.6,2.8,3.1")
NIGHT = brighter(DAY, .46)
HANDS = {"white": kind("#f4f1ea", 0, .25, .5, more="m.shine=vec3(.35);"), "orange": kind("#ff5a26", 0, .25, .5, more="m.shine=vec3(.9,.10,.015);"), "gloss": kind("#070709", 0, .05, 1)}
PLATES = {"full": ((620, 528, 360, 66, 42), (24, 534, 200, 58, 24), (1376, 534, 200, 58, 24)), "panel": ((98, 356, 380, 84, 30), (20, 452, 180, 78, 18), (376, 452, 180, 78, 18))}


class Floating(LitScreen):
    sidebar_trim = "gloss"
    name, title, fonts, themes, wheels = "floating", "FLOATING DIAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {SPEED_TURN} power -80 80 {TURN} battery 0 100 {TURN} temperature -20 40 {SMALL_TURN} distance 1 7 {SMALL_TURN}"
    weight, stretch = 600, 112
    pane_size = {"full": (32, 24), "panel": (40, 24)}
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 561), "speed"), SpeedLimit=((916, 561), "limit"), Battery=((1329, 392), "window"), RangeCounter=((1183, 392), "window"), Odometer=((124, 571), "text"), TripCounter=((1476, 571), "text")),
                  {name: (800 + side * (206 + 48 * at), 568) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 18, {"left": (396, 568), "right": (1204, 568)}, 24, (889, 534, 54, 54),
                  (638, 543, 25, 36), ((417, 388), 58), (1256, 266), {"BatteryNeedle": ((800, 268), on(0)), "PowerNeedle": ((800, 268), on(0)), "TemperatureNeedle": ((271, 388), small_on(0)), "HourHand": ((344, 262), 0), "MinuteHand": ((344, 262), 0),
                                                              **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 268), speed_on(0)))})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((310, 398), "panel_speed"), SpeedLimit=((430, 398), "panel_limit"), Battery=((512, 292), "panel_window"), RangeCounter=((512, 70), "panel_window"), TripCounter=((466, 499), "text")),
                   {name: (113 + 50 * at, 566) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 19, {"left": (52, 566), "right": (524, 566)}, 23, (398, 366, 64, 64),
                   (112, 379, 29, 40), ((64, 288), 47), (110, 491), {"BatteryNeedle": ((288, 172), on(0)), "PowerNeedle": ((288, 172), on(0)), "TemperatureNeedle": ((64, 66), small_on(0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 172), speed_on(0)))})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        (c, r), (smalls, little), full, night = DIAL[layout.name], SMALLS[layout.name], layout is self.full, theme["shines"]
        s = Forge(layout.size, self.light(theme), HANDS | {"carbon": kind("#565a61", .6, .32, .8, more=WEAVE.replace("PITCH", "10.")), "orange hide": kind("#d63a12", 0, .46, .25, more="m.colour*=.80+.34*cloud(p.xy*.025);"), "stitch": kind("#1a1412", 0, .6),
            "face": kind("#2b2c30", 0, .44, .2, painted=True), "step": kind("#3d3f45", 0, .42, .25, painted=True), "inner step": kind("#51545b", 0, .40, .25, painted=True), "edge": kind("#b9bcc2", .7, .28)}, glows=.75 if night else .85)
        s.board("carbon", "cloud(q*.012)*3.-3.4")
        if full:
            # An arch of leather that grows broader towards its feet.
            s.code.append(f"{{ vec2 e=(q-vec2(800.,640.))/vec2(1.16,1.); float l=length(e); float wide=mix(44.,96.,smoothstep(520.,0.,-e.y)); float d=abs(l-590.)-wide; h=U(h,vec2(ext(d,p.z,-20.,12.,12.),{s.of('orange hide')}.));"
                          f" float g=mod(atan(e.x,-e.y)*590.,15.)-7.5; h=U(h,vec2(length(vec3(max(abs(g)-4.6,0.),abs(abs(l-590.)-wide+13.),p.z-12.5))-1.5,{s.of('stitch')}.)); }}")
        else:
            # A belt of leather that holds the dial.
            s.code.append(f"{{ float a=abs(q.y-178.)-44.; h=U(h,vec2(ext(a,p.z,-20.,10.,9.),{s.of('orange hide')}.)); float g=mod(q.x,15.)-7.5; h=U(h,vec2(length(vec3(max(abs(g)-4.6,0.),abs(a+10.),p.z-10.5))-1.4,{s.of('stitch')}.)); }}")
        self.dials_of(s, layout)
        for at in smalls.values():
            if full:
                s.ring(*at, little, little + 2, 0, 30, "edge", .8)
                s.disc(*at, little, 0, 28.6, "step", .4)
            else:
                self.rimmed(s, at, little, 24, 16)
        for share, high, name in ((.735, 31, "step"), (.44, 34, "inner step")):
            s.disc(*c, r * share, 0, high, name, 1)
            s.ring(*c, r * share, r * share + (2 if full else 1.5), 0, high + .6, "edge", .7)
        s.print(self.printed(theme, layout), shines=True)
        for x, y, width, height, high in PLATES[layout.name]:
            s.box(x, y, width, height, 0, high, "gloss", min(26, height / 2 - 1), 8 if high > 24 else 6)
        for radius, places in ((18, layout.lamps), (24, layout.turns)):
            for at in places.values():
                s.ring(*at, radius, radius + 4, 0, 22 if full else 14, "gloss", 2)
                s.disc(*at, radius, 0, 18 if full else 10, "face", .4)
        return s

    def rimmed(self, s, c, r, high, face):
        s.ring(*c, r * .975, r * 1.055, -4, high, "gloss", 5)
        s.add(f"torus(vec3(q-{v2(*c)},p.z-{high}.),{r * 1.015:.1f},{r * .036:.1f})", "gloss")
        s.disc(*c, r * .98, -4, face, "face", .5)

    def dials_of(self, s, layout):
        """The rims, and on the wide screen the two pods and the pipes that carry them."""
        if layout is self.full:
            pods, radius = PODS
            for side in (-1, 1):
                s.pipe([(800 + side * 200, 120), (800 + side * 380, 232)], 12, "gloss", 2, 5)
                s.pipe([(800 + side * 200, 330), (800 + side * 330, 372)], 16, "gloss", 2, 5)
            for pod in pods:
                self.rimmed(s, pod, radius, 48, 28)
        self.rimmed(s, *DIAL[layout.name], 48 if layout is self.full else 36, 28)

    def printed(self, theme, layout):
        (c, r), (smalls, little), full = DIAL[layout.name], SMALLS[layout.name], layout is self.full
        light, quiet = theme["light"], theme["quiet"]
        fine = 1 if full else .72
        lines = lambda at, outside, inside, angles, width: ticks(at, outside, inside, angles, width * fine, light)
        number = lambda value, at, size, wide=112: type_(value, at, size, light, 600, wide)
        word = lambda text, at, size=11: type_(text, at, size, quiet, 600, 112)
        drawn = lines(c, r * .955, r * .925, [speed_on(value / 240) for value in range(0, 241, 5)], 1.8) + lines(c, r * .955, r * .90, [speed_on(value / 240) for value in range(0, 241, 10)], 2.4) + lines(c, r * .955, r * .885, [speed_on(value / 240) for value in SPEED_MARKS], 3.4)
        drawn += "".join(number(value, point(c, r * (.80 if value in (40, 60, 180, 200) else .815), speed_on(value / 240)), 25 if full else 17, 112 if full else 95) for value in SPEED_MARKS) + word("km/h", point(c, r * .85, 180), 15 if full else 12)
        drawn += lines(c, r * .70, r * .67, [on(at / 32) for at in range(33)], 1.6) + lines(c, r * .70, r * .652, [on(at / 8) for at in range(9)], 2.8) + "".join(number(value, point(c, r * .565, on(at / 8)), 18 if full else 13) for at, value in enumerate(POWER_MARKS)) + word("kW", (c[0], c[1] + r * .60), 14 if full else 12)
        drawn += lines(c, r * .40, r * .35, [on(at / 4) for at in range(5)], 2.4) + "".join(number(value, point(c, r * .275, on(value / 100)), 14 if full else 11.5) for value in (0, 50, 100)) + word("%", (c[0], c[1] + r * .20), 14 if full else 12)
        at = smalls["warmth"]
        drawn += lines(at, little * .90, little * .82, [small_on(step / 12) for step in range(13)], 1.6) + lines(at, little * .90, little * .77, [small_on(step / 6) for step in range(7)], 2.6) + "".join(number(value, point(at, little * .56, small_on((value + 20) / 60)), 14) for value in (-20, 0, 20, 40)) + word("\u00b0C", (at[0], at[1] + little * .56), 14)
        at = smalls["gap"]
        drawn += lines(at, little * .90, little * .77, [small_on(step / 6) for step in range(7)], 2.6) + "".join(number(step + 1, point(at, little * .58, small_on(step / 6)), 15) for step in range(7)) + word("GAP", (at[0], at[1] + little * .56), 12)
        if full:
            at = smalls["clock"]
            drawn += lines(at, little * .90, little * .75, range(0, 360, 30), 2.6) + "".join(number(hour, point(at, little * .58, hour * 30), 15) for hour in (12, 3, 6, 9))
        for name, text in (("range", "RANGE KM"), ("battery", "BATTERY %")):
            drawn += word(text, (smalls[name][0], smalls[name][1] - little * .38), 11.5 if full else 11)
        return drawn

    def background(self, theme, layout):
        word = lambda text, at, size=11: type_(text, at, size, theme["quiet"], 600, 112)
        drawn = word("TOTAL KM", (124, 547)) + word("TRIP KM", (1476, 547)) if layout is self.full else word("TRIP KM", (466, 470), 12)
        return super().background(theme, layout) + drawn + self.closed_doors(theme, layout)

    def open_hand(self, name, r, start, end, tip, half, wire, colour, theme, hub_size=0):
        """A stem, a long loop of wire and a tip."""
        reach = r * tip

        def build(s, hub):
            s.rod(hub, 0, hub_size * .5, r * start, wire * 1.1, 9, colour)
            s.loop(hub, 0, r * start + half, r * end, reach, half, wire, 9, colour)
            if hub_size:
                s.disc(*hub, hub_size, 0, 15, "gloss", hub_size * .24)
                s.ring(*hub, hub_size * .60, hub_size * .74, 0, 16, "white", .6)
        side = round(max(hub_size, half + wire)) + 4
        return made_hand(f"floating-{name}-{round(r)}-{theme['shines']}", self.light(theme), side, round(reach) + 3, round(hub_size) + 4, HANDS, build)

    def small_hand(self, layout, theme, tip=.76, name="small"):
        r = SMALLS[layout.name][1]
        return self.open_hand(name, r, .25, tip * .68, tip, r * .07, r * .024, "white", theme, r * .13)

    def distance_hand(self, layout, theme):
        return self.small_hand(layout, theme, .68, "gap"), small_on(0)

    def hands(self, layout, theme):
        (_, r), light = DIAL[layout.name], self.light(theme)
        wire = r * .009
        small = self.small_hand(layout, theme)
        found = {"SpeedNeedle": self.open_hand("speed", r, .26, .72, .905, r * .053, wire, "white", theme, r * .085), "PowerNeedle": self.open_hand("power", r, .24, .53, .655, r * .037, wire, "orange", theme), "BatteryNeedle": self.open_hand("battery", r, .14, .225, .335, r * .02, wire, "white", theme), "TemperatureNeedle": small}
        if layout is self.full:
            found |= {"HourHand": self.small_hand(layout, theme, .50, "hour"), "MinuteHand": self.small_hand(layout, theme, .80, "minute")}
        return found | stops(round(r * .985), light, "#c22418", "chrome")

    tile_view, front, quiet, mark, sidebar_board = (590, 60, 420), "#f4f1ea", "#d8d2c8", "#ff5a26", "carbon"


if __name__ == "__main__":
    Floating().main(*sys.argv[1:])
