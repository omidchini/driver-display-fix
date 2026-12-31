"""Builds the steel look, after an Italian sports car made like a piece of jewellery: faces of turned steel, white strokes that shine, and a speed hand that turns to the left, into build/steel/ui from the maker's own screens.

Usage: python designs/steel.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import linear, path, placed, rect, type_, written
from drawn_look import Layout
from forge import Forge, brighter, kind, made_hand, stops, v2
from lit_screen import POWER_MARKS, SPEED_MARKS, LitScreen, studio
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, light="#ffffff", quiet="#9fd4ff", dim="#cfe8ff", red="#ff3324", pane="#26282c", mark="#9aa0a8", lamp_off="#7d8289", ink="#ffffff", glass=("#58bcff", "#0f55a8", "#3aa0ee"), core="#020408"),
    "Night": dict(shines=True, light="#cfd8e2", quiet="#6f9cc4", dim="#7fa3c2", red="#e02c1e", pane="#191a1d", mark="#5f646b", lamp_off="#4b4f55", ink="#dcd6ff", glass=("#235a80", "#08284f", "#174c74"), core="#010203"),
}
WHEELS = Wheels("steel", {"speed": (43, 74), "panel_speed": (46, 76), "text": (13, 23), "clock": (12, 21), "limit": (13, 25), "panel_limit": (14, 27)}, {}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
START, TURN, FAST = 178, 262, 135
CROWDED = 140, 180, 220  # Speeds with a line but no number, because three wide numbers side by side touch each other.
# The dials: middle, radius, and which side of the car it stands on. Those on the right are the mirror of those on the left, so their hands turn to the left.
DIALS = {"full": (((460, 254), 188, -1), ((1140, 254), 188, 1), ((244, 486), 98, -1), ((1356, 486), 98, 1)), "panel": (((138, 146), 121, -1), ((438, 146), 121, 1), ((78, 392), 64, -1), ((498, 392), 64, 1))}
SCREEN = {"full": (684, 78, 232, 330), "panel": (164, 308, 248, 172)}
DAY = studio("5.6,5.6,5.7", "3.0,3.3,3.9")
NIGHT = brighter(DAY, .30)
METALS = {"polish": kind("#dfe1e4", 1, .07), "rod": kind("#f4f5f6", 1, .20), "red line": kind("#ff3324", 0, .3, more="m.shine=vec3(1.9,.05,.03);"), "lacquer": kind("#050506", 0, .05, 1)}


def on(side, share):
    return side * (START - TURN * share)


def small_marks(side):
    return (0, 25, 50, 75, 100) if side < 0 else range(1, 8)


def holes(c, r, side):
    """The quarter no hand comes to: places for the arrow and four lamps."""
    return [(round(c[0] - side * across * r), round(c[1] + down * r)) for across, down in ((.745, .285), (.51, .285), (.6275, .52), (.3925, .52), (.275, .755))]


HOLES = [holes(*dial) for dial in DIALS["full"][:2]]
ARROW = .50  # Beside the phone, the arrow has that quarter for itself.


class Steel(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "steel", "TURNED STEEL", {"Saira": "saira.ttf", "Garamond": "garamond.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {-TURN} power -80 80 {TURN} battery 0 100 {TURN} distance 1 7 {-TURN}"
    stretch = 88
    full = Layout("full", FULL, WHEELS.places(Speed=((772, 162), "speed"), SpeedLimit=((872, 162), "limit"), RangeCounter=((874, 240), "text"), TripCounter=((858, 268), "text"), Odometer=((845, 296), "text"), Clock=((732, 101), "clock"), Outside=((848, 101), "clock")),
                  {**dict(zip(("low", "side", "high", "fog"), HOLES[0][1:])), **dict(zip(("hold", "wheel", "belt", "brake"), HOLES[1][1:]))}, 18, {"left": HOLES[0][0], "right": HOLES[1][0]}, 18, (842, 132, 60, 60),
                  (715, 354, 42, 40), (DIALS["full"][3][0], 98), (800, 553), {"PowerNeedle": (DIALS["full"][0][0], on(-1, 0)), "BatteryNeedle": (DIALS["full"][2][0], on(-1, 0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (DIALS["full"][1][0], on(1, 0)))})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((250, 354), "panel_speed"), SpeedLimit=((364, 354), "panel_limit"), RangeCounter=((244, 440), "text"), Outside=((344, 440), "text"), TripCounter=((288, 463), "text")),
                   {name: (38 + 44 * at + 192 * (at > 3), 531) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 18, {"left": (199, 207), "right": (377, 207)}, 24, (332, 322, 64, 64),
                   (208, 394, 40, 34), (DIALS["panel"][3][0], 64), (288, 531), {"PowerNeedle": (DIALS["panel"][0][0], on(-1, 0)), "BatteryNeedle": (DIALS["panel"][2][0], on(-1, 0)), **dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (DIALS["panel"][1][0], on(1, 0)))})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night, dials = layout is self.full, theme["shines"], DIALS[layout.name]
        s = Forge(layout.size, self.light(theme), METALS | {"hide": kind("#232326", 0, .50, .3), "satin": kind("#9b9ea3", 1, .27, grain=4, amount=.05), "face": kind("#c3c6cb", 1, .27, grain=1, amount=.20, painted=True), "hole": kind("#050506", 0, .5),
            "halo": kind("#dcd6ff", 0, .4, more="m.shine=vec3(.30,.26,.62)" + ("*.6;" if night else ";")), "hub hide": kind("#17120f", 0, .55, .25, more="m.colour*=.8+.4*cloud(p.xy*.04);"), "gem": kind("#6a55c8", 0, .04, 1, more="m.shine=vec3(.05,.03,.16);")}, glows=1.0 if night else 1.45)
        s.board("hide", "noise(q*.5)*.5+cloud(q*.05)*1.5")
        if full:
            self.around_the_dials(s)
        for c, r, side in dials:
            large = r == dials[0][1]
            self.dial(s, c, r, large, 1 if full else .7)
            s.print(self.printed(theme, c, r, side, large), shines=True)
        for (c, r, side), spots in zip(dials, HOLES if full else ([layout.turns["left"]], [layout.turns["right"]])):
            # A sheet of metal with punched holes. The lamps shine in them.
            s.add(f"ext(max(length(q-{v2(*c)})-{r * .925:.1f},max({r * .135:.1f}-(q.x-{c[0]:.1f})*{-side}.,{r * .115:.1f}-(q.y-{c[1]:.1f}))),p.z,-20.,-2.,1.2)", "satin")
            self.punched(s, spots, layout.lamp_radius if full else layout.turn_radius, -2)
        x, y, width, height = SCREEN[layout.name]
        thick = 1 if full else .6
        s.box(x - 26 * thick, y - 26 * thick, width + 52 * thick, height + 54 * thick, -20, 34, "lacquer", 46 * thick, 12 * thick)
        s.box(x - 12 * thick, y - 12 * thick, width + 24 * thick, height + 24 * thick, -10, 44, "polish", 46 * thick, 8 * thick)
        s.box(x, y, width, height, -10, 45, "lacquer", 36 * thick, .6)
        if full:
            hub = v2(800, 800)
            s.add(f"(length(vec2(length(q-{hub})-318.,p.z-30.))-26.)", "polish")
            s.add(f"ext(disc(q-{hub},296.),p.z,-20.,30.,18.)", "hub hide")
            s.box(716, 516, 168, 74, 20, 36, "polish", 16, 5)
            s.box(722, 522, 156, 62, 20, 37, "lacquer", 11, 1)
        else:
            s.box(6, 490, 564, 82, -10, 12, "satin", 24, 6)
            s.box(206, 494, 164, 74, 0, 18, "polish", 14, 4)
            s.box(212, 500, 152, 62, 0, 19, "lacquer", 10, 1)
            self.punched(s, layout.lamps.values(), layout.lamp_radius, 12)
        return s

    def punched(self, s, spots, r, high):
        for at in spots:
            s.ring(*at, r + 1, r + 3.5, high - 2, high + .8, "polish", .6)
            s.disc(*at, r + 1, high - 2, high + .4, "hole", .3)

    def around_the_dials(self, s):
        """Wings of metal that run on past the edge, hoods of lacquer, and the spokes of the steering wheel."""
        for (c, r, side), (little, small, _) in zip(DIALS["full"][:2], DIALS["full"][2:]):
            leaf = f"vec2 e=q-{v2(800 + side * 640, 250)}; float d=max(length(e-vec2(0.,560.))-664.,length(e+vec2(0.,560.))-664.); float cut=max({r * 1.10:.1f}-length(q-{v2(*c)}),{small * 1.12:.1f}-length(q-{v2(*little)}));"
            s.code.append(f"{{ {leaf} h=U(h,vec2(ext(max(d,cut),p.z,-30.,30.,30.),{s.of('satin')}.)); h=U(h,vec2(max(length(vec2(d+2.,p.z-4.))-4.,cut),{s.of('polish')}.)); }}")
            s.screw(800 + side * 752, 250, 7, 29, "polish", 40)
            s.add(f"ext(max(ring(q-{v2(*c)},{r * 1.11:.1f},{r * 1.33:.1f}),q.y-{c[1] - 30}.),p.z,-20.,58.,8.)", "lacquer")
            s.code.append(f"{{ vec2 a={v2(800 + side * 250, 590)},b={v2(800 + side * 392, 548)}; float t=clamp(dot(q-a,b-a)/dot(b-a,b-a),0.,1.); float d=length(q-mix(a,b,t))-mix(46.,20.,t); h=U(h,vec2(ext(d,p.z,0.,40.,14.),{s.of('polish')}.)); }}")
            s.ring(800 + side * 372, 554, 11, 15, 30, 47, "polish", 2)
            s.add(f"ball(vec3(q-{v2(800 + side * 372, 554)},p.z-38.),13.)", "gem")
        s.box(520, -60, 560, 74, -20, 54, "lacquer", 36, 20)
        s.box(726, 28, 148, 30, -10, 42, "polish", 9, 5)
        s.box(735, 34, 130, 18, -10, 43, "hole", 4, .5)

    def dial(self, s, c, r, large, deep):
        s.holes.append((*c, r))
        s.ring(*c, r * .985, r * 1.115, -20, 24 * deep, "polish", (10 if large else 7) * deep)
        s.add(f"torus(vec3(q-{v2(*c)},p.z-{26 * deep:.1f}),{r * 1.05:.1f},{r * .05:.1f})", "polish")
        s.ring(*c, r * .955, r * .985, -20, 8 * deep, "lacquer", 2)
        s.ring(*c, r * .940, r * .955, -20, -3, "halo", 1)
        s.disc(*c, r * .94, -20, -6, "face", .4)

    def printed(self, theme, c, r, side, large):
        """Strokes that taper towards the middle, and leaning numbers."""
        names = (POWER_MARKS if side < 0 else SPEED_MARKS) if large else small_marks(side)
        parts = 48 if large else 20 if side < 0 else 12
        every = parts // (len(names) - 1)
        warns = (lambda share: side > 0 and share > FAST / 240) if large else (lambda share: side < 0 and share < .2)

        def stroke(number):
            far, near, half = r * .915, r * (.775 if number % every == 0 else .845), r * (.015 if number % every == 0 else .0095)
            return placed(path(f"M{-half:.2f} {-far:.2f}L{half:.2f} {-far:.2f}L{half * .32:.2f} {-near:.2f}L{-half * .32:.2f} {-near:.2f}Z", fill=theme["red"] if warns(number / parts) else theme["ink"]), *c, 1, on(side, number / parts))
        drawn = "".join(map(stroke, range(parts + 1)))
        size = r * (.155 if r > 150 else .165) if large else max(r * .21, 15)
        drawn += "".join(self.leaning(value, point(c, r * (.655 if large else .57), on(side, at / (len(names) - 1))), size, theme) for at, value in enumerate(names) if not (large and side > 0 and value in CROWDED))
        word = ("kW" if side < 0 else "km/h") if large else "%" if side < 0 else "gap"
        return drawn + self.leaning(word, point(c, r * .36, on(side, .60)), max(r * (.12 if large else .18), 15), theme)

    def leaning(self, text, at, size, theme):
        return placed(f'<g transform="skewX(-14)">{written(text, (0, 0), size, theme["ink"], "Garamond", 700)}</g>', *at)

    def background(self, theme, layout):
        x, y, width, height = SCREEN[layout.name]
        blue = theme["quiet"]
        word = lambda text, at, size=14, anchor="start": type_(text, at, size, blue, 600, 100, anchor=anchor)
        drawn = f'<defs>{linear("deep", *theme["glass"])}</defs>'
        if layout is self.full:
            drawn += rect(x + 5, y + 5, width - 10, height - 10, fill="url(#deep)", rx=32) + path(f"M{x + 14} {y + 42}Q800 {y + 30} {x + width - 14} {y + 42}Q{x + width - 7} 230 {x + width - 15} {y + 244}Q800 {y + 232} {x + 15} {y + 244}Q{x + 7} 230 {x + 14} {y + 42}Z", fill=theme["core"])
            drawn += type_("\u00b0C", (870, 102), 15, theme["light"], 600, 100, anchor="start") + word("km/h", (772, 210), 14, "middle") + word("Range", (706, 241)) + word("Trip", (706, 269)) + word("Total", (706, 297))
        else:
            drawn += rect(x + 4, y + 4, width - 8, height - 8, fill="url(#deep)", rx=19) + path(f"M{x + 10} {y + 14}Q288 {y + 6} {x + width - 10} {y + 14}V{y + 82}Q288 {y + 90} {x + 10} {y + 82}Z", fill=theme["core"]) + rect(x + 10, y + 121, width - 20, 45, fill=theme["core"], rx=14)
            drawn += word("Range", (180, 441), 13.5) + word("Out", (290, 441), 13.5) + word("\u00b0C", (366, 441), 13.5) + word("Trip", (220, 463), 13.5) + word("km", (328, 463), 13.5)
        return super().background(theme, layout) + drawn + self.closed_doors(theme, layout)

    def gear(self, letter, width, height, theme, chosen):
        """The chosen one stands in a dark arch."""
        half, top, foot = width * .52, -height * .5, height * .5
        arch = path(f"M{-half} {foot}L{-half * .72:.1f} {top * .3:.1f}Q0 {top * 1.7:.1f} {half * .72:.1f} {top * .3:.1f}L{half} {foot}Z", fill=theme["core"], stroke=theme["light"], stroke_width=1.6) if chosen else ""
        return arch + written(letter, (0, height * .06), height * (.86 if chosen else .68), theme["light" if chosen else "dim"], "Garamond", 700)

    def hand_of(self, r, theme):
        def build(s, hub):
            s.rod(hub, 0, 0, r * .80, r * .040, 8, "rod")
            s.rod(hub, 0, r * .14, r * .89, r * .016, 8 + r * .036, "red line")
            s.disc(*hub, r * .15, 0, 8, "lacquer", 3)
            s.add(f"ball(vec3(q-{v2(*hub)},p.z-6.),{r * .125:.1f})", "polish", hub)
        side = round(r * .15) + 4
        return made_hand(f"steel-{r}-{theme['shines']}", self.light(theme), side, round(r * .906) + 2, side, METALS, build)

    def distance_hand(self, layout, theme):
        return self.hand_of(DIALS[layout.name][3][1], theme), on(1, 0)

    def hands(self, layout, theme):
        (_, r, _), _, (_, small, _), _ = DIALS[layout.name]
        large = self.hand_of(r, theme)
        return {"SpeedNeedle": large, "PowerNeedle": large, "BatteryNeedle": self.hand_of(small, theme)} | stops(round(r * .985), self.light(theme), "#c22418", "chrome")

    tile_view, front, quiet, mark, sidebar_board = (930, 40, 430), "#ffffff", "#d6d2ea", "#ff5a46", "hide"


if __name__ == "__main__":
    Steel().main(*sys.argv[1:])
