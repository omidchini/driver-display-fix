"""Builds the steel look, after an Italian sports car made like a piece of jewellery: faces of turned steel, white strokes that shine, and a speed hand that turns to the left, into build/steel/ui from the maker's own screens.

Usage: python designs/steel.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import FREEZING, ICE, SPEEDS, Dial, bent
from drawing import linear, path, placed, rect, shining, type_, written
from drawn_look import Layout
from forge import Forge, brighter, kind, made_hand, v2
from lit_screen import POWER_MARKS, LitScreen, studio
from round_window import Scene
from vintage_pictures import point
from yellow import OPEN, small_car

THEMES = {
    "Day": dict(shines=False, light="#ffffff", quiet="#9fd4ff", dim="#cfe8ff", red="#ff3324", pane="#26282c", mark="#9aa0a8", lamp_off="#7d8289", ink="#ffffff", glass=("#58bcff", "#0f55a8", "#3aa0ee"), core="#020408"),
    "Night": dict(shines=True, light="#cfd8e2", quiet="#6f9cc4", dim="#7fa3c2", red="#e02c1e", pane="#191a1d", mark="#5f646b", lamp_off="#4b4f55", ink="#e9ebee", glass=("#235a80", "#08284f", "#174c74"), core="#010203"),
}
WHEELS = Wheels("steel", {"speed": (38, 69), "panel_speed": (44, 74), "text": (13, 23), "small": (11, 20), "large": (19, 34), "panel_large": (17, 30), "clock": (12, 21), "limit": (16, 34)}, {}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
START, TURN = 178, 262
CROWDED = 140, 180, 220  # Speeds with a line but no number, because three wide numbers side by side touch each other.
# The dials: middle, radius, and which side of the car it stands on. Those on the right are the mirror of those on the left, so their hands turn to the left.
DIALS = {"full": (((460, 254), 188, -1), ((1140, 254), 188, 1), ((244, 486), 98, -1), ((1356, 486), 98, 1)), "panel": (((138, 146), 121, -1), ((438, 146), 121, 1), ((78, 392), 64, -1), ((498, 392), 64, 1))}
SCREEN = {"full": (684, 78, 232, 330), "panel": (164, 304, 248, 200)}
DAY = studio("5.6,5.6,5.7", "3.0,3.3,3.9")
NIGHT = brighter(DAY, .30)
METALS = {"polish": kind("#dfe1e4", 1, .07), "rod": kind("#f4f5f6", 1, .20), "red line": kind("#ff3324", 0, .3, more="m.shine=vec3(1.9,.05,.03);"), "lacquer": kind("#050506", 0, .05, 1)}


# The two scales of a small dial lie across from each other, and the hands for both turn on one hub: where the left one begins, how far it turns, and how far the right one turns from the same height.
LEFT, TURNS = -152, 124
# What they show, for the left dial and the right one, as (numbers, unit, where the colour that warns lies, that colour).
SMALL = ((("-20", "0", "20", "40"), "\u00b0C", (0, FREEZING[1]), ICE), (("0", "50", "100"), "%", (0, .15), "")), ((("2", "3", "4"), "bar", (0, .15), ""), (("1", "4", "7"), "gap", (), ""))
# What the car over the speed covers, as half its width and height, and how large the car is.
CARS = {"full": (61, 52, .76), "panel": (66, 38, .57)}


def on(side, share):
    return side * (START - TURN * share)


@dataclass
class SpeedDial(Dial):
    """Its hand turns to the left."""
    def angle(self, share):
        return on(1, share)


def holes(c, r, side):
    """The quarter no hand comes to: places for the arrow, four lamps and two warnings."""
    return [(round(c[0] - side * across * r), round(c[1] + down * r)) for across, down in ((.71, .23), (.48, .23), (.595, .43), (.365, .43), (.48, .63), (.25, .23), (.25, .63))]


HOLES = [holes(*dial) for dial in DIALS["full"][:2]]
# Beside the phone, the arrow has that quarter for itself and two warnings.
FEW_HOLES = [[(round(c[0] - side * across * r), round(c[1] + down * r)) for across, down in ((.61, .33), (.275, .255), (.33, .62))] for c, r, side in DIALS["panel"][:2]]
# How far the arch over the chosen gear rises above the black bar, as a share of the gears' height, and how thick its line is.
ARCH_RISES, ARCH_LINE = .45, 1.8
WARNINGS = ("snow", "battery"), ("cup", "tire")


class Steel(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "steel", "TURNED STEEL", {"Saira": "saira.ttf", "Garamond": "garamond.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {-TURN} power -80 80 {TURN} battery 0 100 {-TURNS} temperature -20 40 {TURNS} distance 1 7 {-TURNS} tire 2 4 {TURNS}"
    stretch, limit_to_the_end = 88, True
    full = Layout("full", FULL, WHEELS.places(Speed=((758, 166), "speed"), SpeedLimit=((862, 166), "limit"), Battery=((838, 251), "large"), RangeCounter=((838, 290), "large"), TripCounter=((846, 334), "small"), Odometer=((834, 355), "small"), Clock=((732, 101), "clock"), Outside=((848, 101), "clock")),
                  {**dict(zip(("low", "side", "high", "fog"), HOLES[0][1:5])), **dict(zip(("hold", "wheel", "belt", "brake"), HOLES[1][1:5]))}, 16, {"left": HOLES[0][0], "right": HOLES[1][0]}, 16, (824, 128, 76, 76),
                  (708, 367, 46, 40), (DIALS["full"][3][0], 98), (758, 173), {"PowerNeedle": (DIALS["full"][0][0], on(-1, 0)), "BatteryNeedle": (DIALS["full"][2][0], -LEFT), "TemperatureNeedle": (DIALS["full"][2][0], LEFT), "TireNeedle": (DIALS["full"][3][0], LEFT), "SpeedNeedle": (DIALS["full"][1][0], on(1, 0))},
                  warnings={name: at for names, places in zip(WARNINGS, HOLES) for name, at in zip(names, places[5:])}, warning_radius=16)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((245, 348), "panel_speed"), SpeedLimit=((350, 348), "limit"), Battery=((222, 408), "panel_large"), RangeCounter=((338, 408), "panel_large"), Outside=((230, 440), "small"), TripCounter=((345, 440), "small")),
                   {name: (71 + 62 * at, 552) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 18, {"left": FEW_HOLES[0][0], "right": FEW_HOLES[1][0]}, 20, (312, 310, 76, 76),
                   (200, 463, 44, 40), (DIALS["panel"][3][0], 64), (245, 348), {"PowerNeedle": (DIALS["panel"][0][0], on(-1, 0)), "BatteryNeedle": (DIALS["panel"][2][0], -LEFT), "TemperatureNeedle": (DIALS["panel"][2][0], LEFT), "TireNeedle": (DIALS["panel"][3][0], LEFT), "SpeedNeedle": (DIALS["panel"][1][0], on(1, 0))},
                   warnings={name: at for names, places in zip(WARNINGS, FEW_HOLES) for name, at in zip(names, places[1:])}, warning_radius=13)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night, dials = layout is self.full, theme["shines"], DIALS[layout.name]
        s = Forge(layout.size, self.light(theme), METALS | {"hide": kind("#232326", 0, .50, .3), "satin": kind("#9b9ea3", 1, .27, grain=4, amount=.05), "face": kind("#85888d", 1, .27, grain=1, amount=.20, painted=True), "hole": kind("#050506", 0, .5),
            "hub hide": kind("#17120f", 0, .55, .25, more="m.colour*=.8+.4*cloud(p.xy*.04);")}, glows=1.0 if night else 1.45)
        s.board("hide", "noise(q*.5)*.5+cloud(q*.05)*1.5")
        if full:
            self.around_the_dials(s)
        for c, r, side in dials:
            large = r == dials[0][1]
            self.dial(s, c, r, large, 1 if full else .7)
            s.print(self.printed(theme, c, r, side, large), shines=True)
        for (c, r, side), (arrow, *spots) in zip(dials, HOLES if full else FEW_HOLES):
            # A sheet of metal with punched holes. The lamps shine in them.
            s.add(f"ext(max(length(q-{v2(*c)})-{r * .925:.1f},max({r * .135:.1f}-(q.x-{c[0]:.1f})*{-side}.,{r * .115:.1f}-(q.y-{c[1]:.1f}))),p.z,-20.,-2.,1.2)", "satin")
            self.punched(s, [arrow], layout.turn_radius, -2)
            self.punched(s, spots, layout.warning_radius, -2)
        x, y, width, height = SCREEN[layout.name]
        thick = 1 if full else .6
        s.box(x - 26 * thick, y - 26 * thick, width + 52 * thick, height + 54 * thick, -20, 34, "lacquer", 46 * thick, 12 * thick)
        s.box(x - 12 * thick, y - 12 * thick, width + 24 * thick, height + 24 * thick, -10, 44, "polish", 46 * thick, 8 * thick)
        s.box(x, y, width, height, -10, 45, "lacquer", 36 * thick, .6)
        if full:
            hub = v2(800, 800)
            s.add(f"(length(vec2(length(q-{hub})-318.,p.z-30.))-26.)", "polish")
            s.add(f"ext(disc(q-{hub},296.),p.z,-20.,30.,18.)", "hub hide")
        else:
            s.box(6, 524, 564, 56, -10, 12, "satin", 24, 6)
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
        s.box(520, -60, 560, 74, -20, 54, "lacquer", 36, 20)
        s.box(726, 28, 148, 30, -10, 42, "polish", 9, 5)
        s.box(735, 34, 130, 18, -10, 43, "hole", 4, .5)

    def dial(self, s, c, r, large, deep):
        s.holes.append((*c, r))
        s.ring(*c, r * .985, r * 1.115, -20, 24 * deep, "polish", (10 if large else 7) * deep)
        s.add(f"torus(vec3(q-{v2(*c)},p.z-{26 * deep:.1f}),{r * 1.05:.1f},{r * .05:.1f})", "polish")
        s.ring(*c, r * .940, r * .985, -20, 8 * deep, "lacquer", 2)
        s.disc(*c, r * .94, -20, -6, "face", .4)

    def printed(self, theme, c, r, side, large):
        """Strokes that taper towards the middle, and leaning numbers."""
        if not large:
            return self.small_scales(theme, c, r, side)
        names = POWER_MARKS if side < 0 else [value for _, value in SPEEDS]
        every = 48 // (len(names) - 1)
        drawn = "".join(self.stroke(theme, c, r, on(side, number / 48), number % every == 0) for number in range(49))
        drawn += "".join(self.leaning(value, point(c, r * .655, on(side, at / (len(names) - 1))), r * (.155 if r > 150 else .165), theme) for at, value in enumerate(names) if not (side > 0 and value in CROWDED))
        return drawn + self.leaning("kW" if side < 0 else "km/h", point(c, r * .36, on(side, .60)), max(r * .12, 15), theme)

    def stroke(self, theme, c, r, angle, long):
        far, near, half = r * .915, r * (.775 if long else .845), r * (.015 if long else .0095)
        return placed(path(f"M{-half:.2f} {-far:.2f}L{half:.2f} {-far:.2f}L{half * .32:.2f} {-near:.2f}L{-half * .32:.2f} {-near:.2f}Z", fill=theme["ink"]), *c, 1, angle)

    def small_scales(self, theme, c, r, side):
        """Two scales that climb on both sides of the hub."""
        drawn, size = "", max(r * .20, 15)
        for (names, unit, warns, colour), way in zip(SMALL[side > 0], (1, -1)):
            angle = lambda share: way * (LEFT + TURNS * share)
            parts = 2 * (len(names) - 1) * (2 if len(names) == 3 else 1)
            if warns:
                drawn += bent(c, r * .855, *sorted((angle(warns[0]), angle(warns[1]))), r * .12, colour or theme["red"])
            drawn += "".join(self.stroke(theme, c, r, angle(number / parts), number % (parts // (len(names) - 1)) == 0) for number in range(parts + 1))
            drawn += "".join(self.leaning(name, point(c, r * (.60 if len(name) < 3 else .57), angle(at / (len(names) - 1))), size, theme) for at, name in enumerate(names))
            drawn += self.leaning(unit, (c[0] - way * r * .25, c[1] + r * .29), max(r * .15, 12), theme)
        return drawn

    def leaning(self, text, at, size, theme, colour=""):
        return placed(f'<g transform="skewX(-14)">{written(text, (0, 0), size, colour or theme["ink"], "Garamond", 700)}</g>', *at)

    def scale_number(self, text, at, size, colour):
        return "" if text in CROWDED else self.leaning(text, at, size, {}, colour)

    def scale_line(self, ends, wide, colour):
        """It tapers towards the middle, as its white twin does."""
        (x1, y1), (x2, y2) = ends
        across = lambda half: ((y1 - y2) / math.dist(*ends) * half, (x2 - x1) / math.dist(*ends) * half)
        (a, b), (c, d) = across(wide / 2), across(wide * .16 + .4)
        return path(f"M{x1 - a:.2f} {y1 - b:.2f}L{x1 + a:.2f} {y1 + b:.2f}L{x2 + c:.2f} {y2 + d:.2f}L{x2 - c:.2f} {y2 - d:.2f}Z", fill=colour)

    def background(self, theme, layout):
        x, y, width, height = SCREEN[layout.name]
        blue = theme["quiet"]
        word = lambda text, at, size=14, anchor="start": type_(text, at, size, blue, 600, 100, anchor=anchor)
        drawn = f'<defs>{linear("deep", *theme["glass"])}</defs>'
        # The blue field ends above the gears, which stand on black glass at the foot of the screen.
        foot = self.foot_of(layout)
        glass = lambda edge, corner: path(f"M{x + edge} {foot}V{y + edge + corner}Q{x + edge} {y + edge} {x + edge + corner} {y + edge}H{x + width - edge - corner}Q{x + width - edge} {y + edge} {x + width - edge} {y + edge + corner}V{foot}Z", fill="url(#deep)")
        if layout is self.full:
            drawn += glass(5, 32) + self.gear_bar(theme, x, foot, width, y + height, 36) + path(f"M{x + 12} {y + 42}Q800 {y + 34} {x + width - 12} {y + 42}V{y + 240}Q800 {y + 232} {x + 12} {y + 240}Z", fill=theme["core"])
            drawn += type_("\u00b0C", (870, 102), 15, theme["light"], 600, 100, anchor="start") + word("km/h", (764, 218), 14, "middle") + word("Battery", (705, 252)) + word("%", (873, 253), 15) + word("Range", (705, 291)) + word("km", (873, 292), 15)
            drawn += "".join(type_(text, (at, line), 13, theme["light"], 600, 100, anchor="start") for line, text in ((335, "Trip"), (356, "Total")) for text, at in ((text, 705), ("km", 879)))
        else:
            drawn += glass(4, 19) + self.gear_bar(theme, x, foot, width, y + height, 20) + rect(x + 10, y + 5, width - 20, 80, fill=theme["core"], rx=10)
            drawn += "".join(type_(text, at, size, theme["light"], 600, 100, anchor="start") for text, at, size in (("%", (252, 410), 15), ("km", (368, 410), 15), ("Out", (181, 440), 12), ("\u00b0C", (250, 440), 12), ("Trip", (283, 440), 12), ("km", (378, 440), 12)))
        return super().background(theme, layout) + drawn

    def foot_of(self, layout):
        """Where the blue field of the screen ends. The arch of the chosen gear rises above it."""
        return layout.gears[1] + round(layout.gears[3] * ARCH_RISES)

    def gear_bar(self, theme, left, top, wide, foot, corner):
        """The black foot of the screen, as black as the arch, so that both are one shape under one line."""
        high = foot - top
        inside = corner - math.sqrt(corner ** 2 - (corner - high) ** 2) if high < corner else 0
        bend = f"A{corner} {corner} 0 0 1"
        return path(f"M{left + inside:.1f} {top}H{left + wide - inside:.1f}V{max(top, foot - corner)}{bend} {left + wide - corner} {foot}H{left + corner}{bend} {left + inside:.1f} {max(top, foot - corner)}Z", fill=theme["core"]) + path(f"M{left + 4} {top}H{left + wide - 4}", stroke=theme["light"], stroke_width=ARCH_LINE)

    def gear(self, letter, width, height, theme, chosen):
        """The line above the bar rises over the chosen one in an arch."""
        half, top, line = width * .5, 1 - height * .5, round(height * ARCH_RISES) - height * .5
        side, foot = half * .70, line - 5
        arch = path(f"M{-half} {line - 1}H{half}V{line + 1}H{-half}Z", fill=theme["core"]) + path(f"M{-half} {line}Q{-half * .78:.1f} {line} {-side:.1f} {foot}C{-side * .78:.1f} {top + 1} {-side * .4:.1f} {top} 0 {top}C{side * .4:.1f} {top} {side * .78:.1f} {top + 1} {side:.1f} {foot}Q{half * .78:.1f} {line} {half} {line}", fill=theme["core"], stroke=theme["light"], stroke_width=ARCH_LINE) if chosen else ""
        return arch + written(letter, (0, height * (.10 if chosen else .25)), height * (.70 if chosen else .48), theme["light" if chosen else "dim"], "Garamond", 700)

    def hand_of(self, r, theme):
        def build(s, hub):
            s.rod(hub, 0, 0, r * .80, r * .040, 8, "rod")
            s.rod(hub, 0, r * .14, r * .89, r * .016, 8 + r * .036, "red line")
            s.disc(*hub, r * .15, 0, 8, "lacquer", 3)
            s.add(f"ball(vec3(q-{v2(*hub)},p.z-6.),{r * .125:.1f})", "polish", hub)
        side = round(r * .15) + 4
        return made_hand(f"steel-{r}-{theme['shines']}", self.light(theme), side, round(r * .906) + 2, side, METALS, build)

    def distance_hand(self, layout, theme):
        return self.hand_of(DIALS[layout.name][3][1], theme), -LEFT

    def scene_for(self, layout, theme):
        """Open doors show on a car in the screen, in place of the speed."""
        hand, rests_at = self.distance_hand(layout, theme)
        across, down, size = CARS[layout.name]
        larger = 100 / layout.window[1]
        grown = lambda content, size=1: placed(content, 0, 0, size * larger)
        black = rect(-across, -down, 2 * across, 2 * down, fill=theme["core"])
        return Scene(self.shapes(theme), "", grown(black) + grown(small_car(theme["light"]), size), {name: grown(shining(path(shape, fill=theme["red"])), size) for name, shape in OPEN.items()}, hand=grown(hand.drawn), hand_rests_at=rests_at,
                     hand_reach=tuple(round(size * larger, 6) - 1e-5 for size in (hand.side, hand.above, hand.below)), doors_area=tuple(size * larger for size in (-across, -down, 2 * across, 2 * down)), doors_over_the_speed=True)

    def hands(self, layout, theme):
        (_, r, _), _, (_, small, _), _ = DIALS[layout.name]
        large = self.hand_of(r, theme)
        return {"SpeedNeedle": large, "PowerNeedle": large, **dict.fromkeys(("BatteryNeedle", "TemperatureNeedle", "TireNeedle"), self.hand_of(small, theme))}

    def bars(self, layout, theme):
        (power, r, side), (speed, *_), *_ = DIALS[layout.name]
        return {"LimitLine": self.red_scale(SpeedDial(speed, r, SPEEDS, 48, TURN / 2, r * (.155 if r > 150 else .165), .655), (.915, .845), .775, (r * .019, r * .030), theme["red"], band=(.947, r * .035))}

    tile_view, front, quiet, mark, sidebar_board = (930, 40, 430), "#ffffff", "#c9cdd3", "#ff5a46", "hide"


if __name__ == "__main__":
    Steel().main(*sys.argv[1:])
