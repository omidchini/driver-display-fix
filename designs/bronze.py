"""Builds the bronze look, after sports cars that show their mechanics like a watch: thick glasses in pale metal, discs of bronze and small wheels that turn along, into build/bronze/ui from the maker's own screens.

Usage: python designs/bronze.py <the display's own ui folder> <Chrome program>
"""
import sys
from functools import reduce

from assembly import FULL, PANEL, Wheels
from bench import FREEZING, HARDEST, HEALTHY, MOST_SPEED, SOFTEST, SPEEDS, TOO_SOFT, Dial, bent
from drawing import circle, path, placed, shining, ticks, type_, written
from drawn_look import Layout, doors, moved
from forge import Forge, brighter, kind, made_hand, v2
from lit_screen import POWER_MARKS, LitScreen, fine_lines, studio
from round_window import Scene
from vintage_pictures import RED, point

THEMES = {
    "Day": dict(shines=False, light="#fff6e6", quiet="#c9b99c", dim="#7d7568", red="#ff3324", lamp_off="#77716a", ink="#0e0b09", face="#d3cdc1", lit=""),
    "Night": dict(shines=True, light="#d9ceba", quiet="#94876f", dim="#565046", red="#e02c1e", lamp_off="#4a4640", ink="#0e0b09", face="#d3cdc1", lit="#857c6a"),
}
WHEELS = Wheels("bronze", {"speed": (74, 120), "panel_speed": (48, 78), "text": (11, 20), "clock": (16, 28), "large": (21, 38), "panel_large": (19, 34), "panel_trip": (15, 28), "limit": (17, 34), "panel_limit": (16, 32)}, {}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
TURN, SMALL_TURN = 262, 240
START = -TURN // 2
on = lambda share: START + TURN * share
small_on = lambda share: SMALL_TURN * (share - .5)
# The middles of the dials for power and speed and their radius, then those of the small ones.
DIALS = {"full": (((352, 246), (1248, 246)), 200), "panel": (((143, 142), (433, 142)), 116)}
SMALLS = {"full": ([(500 + at * 200, 510) for at in range(4)], 62), "panel": ([(81 + at * 138, 508) for at in range(4)], 48)}
# The blue for frost, dark enough for a light dial.
COLD = "#2f94cc"
# What the small dials show: the name, the numbers, and the part of the scale that warns, with its colour.
SMALL_FACES = ("outside \u00b0C", (-20, 0, 20, 40), FREEZING, COLD), ("battery %", (0, 50, 100), (0, .15), RED), ("tires bar", (SOFTEST, HEALTHY, HARDEST), TOO_SOFT, RED), ("gap", (1, 3, 5, 7), (), "")
SCREENS = {"full": (648, 36, 304, 292), "panel": (108, 275, 360, 110)}
# The car that takes the place of the speed while something is open: how large it is drawn, and half the width and height of its picture.
CARS = {"full": (.64, 118, 76), "panel": (.34, 74, 41)}
# How far the small wheels turn while the hand crosses its dial, against it.
WHEEL_TURN = -2 * TURN
DAY = studio("4.6,4.5,4.3", "2.6,2.7,2.9")
NIGHT = brighter(DAY, .30)
METALS = {"polish": kind("#e4e3e0", 1, .07), "red line": kind("#ff3324", 0, .3, more="m.shine=vec3(1.6,.05,.03);"), "wheel": kind("#d9c7a4", 1, .22, grain=1, amount=.08), "car glass": kind("#140b06", 0, .06, .9), "pearl": kind("#fff4dc", 0, .2, .6)}


def small_car(theme, light):
    """A model of a car from above, polished like the rims, with dark glass."""
    def build(s, hub):
        x, y = hub
        part = lambda across, top, foot, low, high, metal, corner, edge: s.box(x - across, y + top, 2 * across, foot - top, low, high, metal, corner, edge)
        wings = reduce(lambda found, wing: f"min({found},{wing})", (f"length(q-{v2(x + side * across, y + down)})-{size}" for side in (-1, 1) for across, down, size in ((27, -60, 13.5), (28, 62, 14.))))
        s.add(f"ext(smin(smin(box(q-{v2(x, y - 56)},vec2(35.,49.),24.),box(q-{v2(x, y + 56)},vec2(37.,50.),20.),18.),{wings},5.),p.z,-4.,13.,9.)", "polish")
        part(27, -38, 60, 0, 25, "car glass", 15, 11)
        part(20, -10, 36, 0, 28, "polish", 9, 5)
        for side in (-1, 1):
            s.disc(x + side * 25, y - 92, 4.6, 0, 12, "pearl", 2)
            s.box(x + side * 22 - 9, y + 99, 18, 4, 0, 13, "red line", 2, 1)
            s.disc(x + side * 39, y - 24, 3.6, 0, 14, "polish", 2)
        # The gaps around the lids and the doors.
        away, down = f"abs(q.x-{x:.1f})", f"(q.y-{y:.1f})"
        for gap in (f"min(.9-abs({down}+46.),24.-{away})", f"min(.9-abs({away}-24.),min(-46.-{down},{down}+84.))", f"min(.9-abs({down}-68.),25.-{away})", f"min(.9-min(abs({down}+26.),abs({down}-28.)),{away}-27.)"):
            s.code.append(f"h.x=max(h.x,{gap});")
    return made_hand(f"bronze-car-{theme['shines']}", light, 48, 116, 116, METALS, build).drawn


def open_parts(theme):
    red = lambda shape: shining(path(shape, fill=theme["red"], stroke="#ffd9d0", stroke_width=1.4, stroke_linejoin="round"))
    return doors(red("M-35 -26L-66 -12L-63 -6L-37 -14Z"), red("M-23 -47H23V-82Q0 -96 -23 -82Z"), red("M-24 69H24L22 97H-22Z"), 36)


def wheel_at(c, r):
    """Where the small wheel turns, in the part of the dial no hand comes to."""
    return c[0], round(c[1] + r * .69)


class Bronze(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "bronze", "BRONZE", {"Saira": "saira.ttf", "Garamond": "garamond.ttf"}, THEMES, WHEELS
    limit_to_the_end = True
    dials = f"speed 0 {MOST_SPEED} {TURN} power -80 80 {TURN} temperature -20 40 {SMALL_TURN} battery 0 100 {SMALL_TURN} tire {SOFTEST} {HARDEST} {SMALL_TURN} distance 1 7 {SMALL_TURN} powerwheel1 -80 80 {WHEEL_TURN} speedwheel1 0 240 {WHEEL_TURN}"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 196), "speed"), SpeedLimit=((800, 391), "limit"), Battery=((706, 302), "large"), TripCounter=((860, 302), "large"), Clock=((800, 61), "clock")),
                  {name: (800 + side * (562 + 54 * at), 548) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 19, {"left": (594, 88), "right": (1006, 88)}, 24, (757, 348, 86, 86),
                  (712, 82, 44, 42), (SMALLS["full"][0][3], SMALLS["full"][1]), (800, 203),
                  {"PowerWheel1": (wheel_at(DIALS["full"][0][0], 200), 0), "SpeedWheel1": (wheel_at(DIALS["full"][0][1], 200), 0), "PowerNeedle": (DIALS["full"][0][0], START), "SpeedNeedle": (DIALS["full"][0][1], START),
                   **{name: (SMALLS["full"][0][at], -SMALL_TURN / 2) for at, name in enumerate(("TemperatureNeedle", "BatteryNeedle", "TireNeedle"))}},
                  warnings={name: (800 + side * at, 391) for side, names in ((-1, ("snow", "battery")), (1, ("cup", "tire"))) for name, at in zip(names, (152, 92))}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((268, 318), "panel_speed"), SpeedLimit=((288, 424), "panel_limit"), Battery=((411, 308), "panel_large"), TripCounter=((396, 351), "panel_trip")),
                   {name: (288 + side * (88 + 48 * at), 424) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 17, {"left": (66, 336), "right": (510, 336)}, 21, (251, 387, 74, 74),
                   (141, 283, 36, 23), (SMALLS["panel"][0][3], SMALLS["panel"][1]), (268, 318),
                   {"PowerWheel1": (wheel_at(DIALS["panel"][0][0], 116), 0), "SpeedWheel1": (wheel_at(DIALS["panel"][0][1], 116), 0), "PowerNeedle": (DIALS["panel"][0][0], START), "SpeedNeedle": (DIALS["panel"][0][1], START),
                    **{name: (SMALLS["panel"][0][at], -SMALL_TURN / 2) for at, name in enumerate(("TemperatureNeedle", "BatteryNeedle", "TireNeedle"))}}, upright=True,
                   warnings={name: (288 + side * 21, y) for name, side, y in (("snow", -1, 27), ("battery", 1, 27), ("cup", -1, 247), ("tire", 1, 247))}, warning_radius=14)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        (centres, r), (smalls, little), full, night = DIALS[layout.name], SMALLS[layout.name], layout is self.full, theme["shines"]
        face = kind(theme["face"], .25, .32, grain=1, amount=.10, painted=True)
        ring = lambda c, inner, outer: circle(*c, (inner + outer) / 2, fill="none", stroke=theme["lit"], stroke_width=outer - inner) if night else ""
        s = Forge(layout.size, self.light(theme), METALS | {"hide": kind("#5a1a14", 0, .5, .25, more="m.colour*=.8+.35*cloud(p.xy*.02);"), "pale": kind("#a5a29c", 1, .34, more="m.colour*=.93+.12*hash(floor(p.xy*.8));"), "outer": face,
            "bronze": kind("#c98a52", 1, .24, grain=1, amount=.18, painted=True), "well": kind("#1a1512", .3, .45), "small face": face, "black glass": kind("#040507", 0, .05, .9, painted=True)}, glows=1.0 if night else .55)
        s.board("hide", "noise(q*.5)*.5-1.2")
        bored = "".join(f"d=max(d,{radius:.1f}-length(q-{v2(*c)}));" for c, radius in (*((c, r) for c in centres), *((c, little) for c in smalls)))
        body = (f"smin(smin(min(length(q-vec2(352.,238.))-252.,length(q-vec2(1248.,238.))-252.),box(q-vec2(800.,250.),vec2(420.,236.),40.),60.),box(q-vec2(800.,516.),vec2(440.,70.),40.),50.)" if full
                else "box(q-vec2(288.,300.),vec2(278.,290.),60.)")
        s.code.append(f"{{ float d={body}; {bored} float ribs=(.5+.5*sin(d*{1.15 if full else 1.5}))*{1.1 if full else .8}*smoothstep({-34 if full else -18}.,{-30 if full else -15}.,d); h=U(h,vec2(ext(d,p.z,-20.,16.-ribs,7.)*.8,{s.of('pale')}.)); }}")
        for c, marks in zip(centres, (POWER_MARKS, [value for _, value in SPEEDS])):
            thick = r * .22
            s.holes.append((*c, r))
            s.ring(*c, r * .985, r * 1.10, -20, thick, "polish", r * .045)
            s.add(f"torus(vec3(q-{v2(*c)},p.z-{thick:.1f}),{r * 1.045:.1f},{r * .05:.1f})", "polish")
            s.disc(*c, r, -30, -16, "well", .4)
            s.ring(*c, r * .60, r * .985, -30, -4, "outer", 1)
            s.ring(*c, r * .575, r * .605, -30, 1, "polish", 2)
            s.disc(*c, r * .575, -30, -10, "bronze", .5)
            hole = wheel_at(c, r)
            s.code.append(f"h.x=max(h.x,{r * .215:.1f}-length(q-{v2(*hole)}));")
            s.disc(*hole, r * .22, -30, -16, "well", .4)
            s.ring(*hole, r * .205, r * .235, -30, 2, "polish", 2)
            speed, last = marks is not POWER_MARKS, len(marks) - 1
            s.glow += ring(c, r * .60, r * .985)
            s.print(fine_lines(c, r * .965, (.045, .055, .085), on, 48, 4 if speed else 6, theme["ink"], 1.8 if full else 1.3)
                    + "".join(type_(value, point(c, r * .775, on(at / last)), r * .142, theme["ink"], 700, 66, turned=on(at / last)) for at, value in enumerate(marks))
                    + self.word("km/h" if speed else "kW", point(c, r * .345, 180), r * .13, "#fff0d4"), shines=True)
        self.add_screen(s, layout)
        for c, (name, values, warns, colour) in zip(smalls, SMALL_FACES):
            s.holes.append((*c, little))
            s.ring(*c, little * .97, little * 1.13, -20, 28, "polish", 5)
            s.disc(*c, little, -20, -4, "small face", .4)
            s.glow += ring(c, 0, little)
            s.print(ticks(c, little * .92, little * .80, [small_on(at / 12) for at in range(13)], 1.8 if full else 1.4, theme["ink"])
                    + "".join(type_(value, point(c, little * .58, small_on(at / (len(values) - 1))), 16.5 if full else 14, theme["ink"], 700, 70) for at, value in enumerate(values)) + self.word(name, (c[0], c[1] + little * .60), 14 if full else 12.5, theme["ink"])
                    + (bent(c, little * .87, *map(small_on, warns), little * .07, colour) if warns else ""), shines=True)
        return s

    def add_screen(self, s, layout):
        """The screen between the dials, the round plate for the limit below it, and the glasses of the lamps."""
        full = layout is self.full
        s.slot(SCREENS[layout.name], "polish", 7 if full else 5, 24, 16 if full else 12, "black glass", 5)
        for spots, radius in ((layout.lamps, layout.lamp_radius), (layout.warnings, layout.warning_radius), (layout.turns, layout.turn_radius + 3)):
            for at in spots.values():
                s.ring(*at, radius, radius + 5, -10, 24, "polish", 3)
                s.disc(*at, radius, -10, 19, "black glass", .5)
        left, top, wide, _ = layout.limit
        middle, high = (left + wide / 2, top + wide / 2), 27 if full else 24
        s.ring(*middle, wide / 2, wide / 2 + (7 if full else 5), -10, high, "polish", 3)
        s.disc(*middle, wide / 2, -10, high - 7, "black glass", .5)

    def scale_number(self, text, at, size, colour):
        return type_(text, at, size, colour, 700, 66)

    def word(self, text, at, size, colour):
        return written(text, at, size, colour, "Garamond", 700)

    def background(self, theme, layout):
        words = (("km/h", (800, 262), 15), ("%", (754, 305), 17), ("km", (936, 305), 16)) if layout is self.full else (("%", (452, 311), 14), ("km", (452, 354), 13))
        return super().background(theme, layout) + "".join(type_(text, at, size, theme["quiet"], 600, 100) for text, at, size in words)

    def gear(self, letter, width, height, theme, chosen):
        return written(letter, (0, 0), height * (.86 if chosen else .62), theme["light" if chosen else "dim"], "Garamond", 700)

    def small_hand(self, layout, theme):
        r = SMALLS[layout.name][1]

        def build(s, hub):
            s.rod(hub, 0, 0, r * .84, 2 * r / 62, 8, "polish")
            s.rod(hub, 0, r * .3, r * .88, 1.3 * r / 62, 10.4, "red line")
            s.add(f"ball(vec3(q-{v2(*hub)},p.z-4.),{r * .145:.1f})", "polish", hub)
        side = round(r * .145) + 4
        return made_hand(f"bronze-small-{r}-{theme['shines']}", self.light(theme), side, round(r * .885) + 2, side, METALS, build)

    def distance_hand(self, layout, theme):
        return self.small_hand(layout, theme), -SMALL_TURN / 2

    def scene_for(self, layout, theme):
        """The car lies over the speed, on a piece of the same screen."""
        hand, rests_at = self.distance_hand(layout, theme)
        size, across, down = CARS[layout.name]
        larger, (x, y) = 100 / layout.window[1], layout.doors
        lies = lambda content: placed(content, 0, 0, size * larger)
        screen = placed(moved(super().background(theme, layout), (-x, -y)), 0, 0, larger)
        return Scene(self.shapes(theme), "", screen + lies(small_car(theme, self.light(theme))), {name: lies(drawn) for name, drawn in open_parts(theme).items()}, hand=placed(hand.drawn, 0, 0, larger), hand_rests_at=rests_at,
                     hand_reach=tuple(round(reach * larger, 6) - 1e-5 for reach in (hand.side, hand.above, hand.below)), doors_area=tuple(reach * larger for reach in (-across, -down, 2 * across, 2 * down)), doors_over_the_speed=True)

    def hands(self, layout, theme):
        r, light, night = DIALS[layout.name][1], self.light(theme), theme["shines"]

        def large(s, hub):
            s.rod(hub, 0, r * .10, r * .86, r * .017, 10, "polish")
            s.rod(hub, 0, r * .30, r * .90, r * .011, 14, "red line")
            s.loop(hub, 180, r * .18, r * .27, r * .28, r * .045, r * .013, 10, "polish")
            s.add(f"ball(vec3(q-{v2(*hub)},p.z-2.),{r * .15:.1f})", "polish", hub)

        def wheel(s, hub):
            size = r * .195
            s.code.append(f"h=U(h,vec2(ext(gear(q-{v2(*hub)},{size:.1f},22.,5.,.2),p.z,-4.,6.,.8),{s.of('wheel', hub)}.));")
            s.disc(*hub, size * .23, 0, 10, "polish", 2)
            s.add(f"ball(vec3(q-{v2(*hub)},p.z-7.),{size * .16:.1f})", "polish", hub)
        needle = made_hand(f"bronze-{r}-{night}", light, round(r * .15) + 4, round(r * .92) + 3, round(r * .34) + 4, METALS, large)
        half = round(r * .195) + 3
        turning = made_hand(f"bronze-wheel-{r}-{night}", light, half, half, half, METALS, wheel)
        small = self.small_hand(layout, theme)
        return {"PowerNeedle": needle, "SpeedNeedle": needle, "PowerWheel1": turning, "SpeedWheel1": turning, "TemperatureNeedle": small, "BatteryNeedle": small, "TireNeedle": small}

    def bars(self, layout, theme):
        (power, speed), r = DIALS[layout.name]
        thick = 1 if layout is self.full else .7
        return {"LimitLine": self.red_scale(Dial(speed, r, SPEEDS, 48, TURN / 2, r * .142, .775, turned=True), (.965, .92), .88, (1.8 * thick, 3.6 * thick), theme["red"], band=(.968, 6 * thick))}

    tile_view, front, quiet, mark, sidebar_board = (1030, 40, 440), "#fff6e6", "#ecd9c0", "#ffb06a", "hide"


if __name__ == "__main__":
    Bronze().main(*sys.argv[1:])
