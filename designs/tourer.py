"""Builds the tourer look, after the dials of a large British saloon: light dials cut like a diamond file, with golden hands, beside a dark screen, into build/tourer/ui from the maker's own screens.

Usage: python designs/tourer.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from bench import FREEZING, MOST_SPEED, SPEEDS, Dial, bent
from drawing import circle, path, placed, rect, type_
from drawn_look import Layout, moved
from forge import Forge, brighter, kind, made_hand, v2
from jet_car import TurnedCamera, drawn, opened
from lit_screen import POWER_MARKS, LitScreen, evenly, pieces_of_an_arc, studio
from round_window import Number, Scene
from vintage_pictures import ICE, point

THEMES = {
    "Day": dict(shines=False, light="#ffffff", quiet="#c9c4b8", dim="#77736d", red="#ff3324", scale="#9a2a20", pane="#26282c", mark="#a5aab1", gap="#e9ab6c", lamp_off="#6d6a66", ink="#1b1713", track="#37322b", line="#cfcac0", lit="", sign="#f4f2ec", on_sign="#15120e"),
    "Night": dict(shines=True, light="#d8d2c6", quiet="#968f83", dim="#57534e", red="#e02c1e", scale="#8e1f17", pane="#191a1d", mark="#6d7076", gap="#cc8d52", lamp_off="#454340", ink="#1b1713", track="#2a2620", line="#7d786e", lit="#857f72", sign="#cfc8ba", on_sign="#120f0b"),
}
WHEELS = Wheels("tourer", {"speed": (82, 134), "panel_speed": (57, 92), "degrees": (14, 25), "panel_degrees": (12, 21), "large": (25, 46), "panel_large": (21, 38), "small": (14, 25), "range": (11, 20), "limit": (18, 36)},
                {"SpeedLimit": dict.fromkeys(range(3), "on_sign")}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
HALF_TURN = 135
# The dials for speed and power, and the board as its middle, half of what is straight, and the radius of its corners.
DIALS = {"full": (Dial((300, 292), 206, SPEEDS, 48, HALF_TURN, 25, .775), Dial((1300, 292), 206, list(enumerate(POWER_MARKS)), 48, HALF_TURN, 25, .775), ((800, 292), (538, 30), 232)),
         "panel": (Dial((150, 152), 112, SPEEDS, 48, HALF_TURN, 16, .755), Dial((426, 152), 112, list(enumerate(POWER_MARKS)), 48, HALF_TURN, 16, .755), ((288, 298), (138, 146), 118))}
# The two small rings on each dial, as shares of its radius: how far the middle lies above or below the hub, and the radius.
UPPER, LOWER, PANEL_LOWER = (-.40, .26), (.53, .27), (.50, .325)
# The short scale in the upper ring: how far it turns to both sides, and its width as a share of the ring.
ARC, ARC_WIDE = 118, .16
DAY = studio("7.4,7.2,6.9", "4.0,4.1,4.3")
NIGHT = brighter(DAY, .30)
CUT = "vec2 k=abs(fract(vec2(p.x+p.y,p.x-p.y)/{step})-.5); float e=min(k.x,k.y); m.colour*=.62+.62*smoothstep(0.,.42,e); m.rough=.34;"
GOLD = {"gold": kind("#e9b184", 1, .18, more="m.shine=vec3(.20,.10,.04);"), "lit gold": kind("#e9b184", 1, .18, more="m.shine=vec3(.95,.48,.17);"), "ink": kind("#0b0b0c", 0, .12, .8)}
LAMPS, WARNINGS = ("low", "side", "high", "fog", "hold", "wheel"), ("battery", "snow", "tire", "cup")
# Seat belt and brake warn too, so they stand at both ends of the row of warnings.
OUTER_WARNINGS = ("belt", "brake")
# What stands in place of the speed and its unit for a while: half its width, how far it reaches above and below the middle of the speed, and how long a metre of the car is there.
OVER_THE_SPEED = {"full": (130, 71, 95, 41), "panel": (96, 46, 71, 29)}
STEPS = 7


def ring_of(dial, ring):
    (x, y), (down, share) = dial.at, ring
    return (x, y + dial.radius * down), dial.radius * share


class Tourer(LitScreen):
    sidebar_trim = "polish"
    name, title, fonts, themes, wheels = "tourer", "GRAND TOURER", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * HALF_TURN} power -80 80 {2 * HALF_TURN}"
    weight, limit_to_the_end = 500, True
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 262), "speed"), SpeedLimit=((800, 414), "limit"), Battery=((624, 496), "large"), RangeCounter=((958, 496), "large"), Clock=((800, 498), "small"), Outside=((1300, 212), "degrees"), TripCounter=((1300, 394), "range"), Odometer=((1300, 418), "range")),
                  {name: (800 + (1 if at > 2 else -1) * (104 + 66 * (at - 3 if at > 2 else 2 - at)), 414) for at, name in enumerate(LAMPS)} | {name: (800 + side * 215, 142) for side, name in zip((-1, 1), OUTER_WARNINGS)}, 24, {"left": (592, 262), "right": (1008, 262)}, 32, (758, 372, 84, 84),
                  (266, 367, 68, 68), ((800, 262), 100), (800, 262), {"PowerNeedle": ((1300, 292), -HALF_TURN), "SpeedNeedle": ((300, 292), -HALF_TURN)}, one_gear=True,
                  warnings={name: (671 + 86 * at, 142) for at, name in enumerate(WARNINGS)}, warning_radius=24)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((276, 334), "panel_speed"), SpeedLimit=((420, 334), "limit"), Battery=((124, 510), "panel_large"), RangeCounter=((424, 510), "panel_large"), Outside=((426, 109), "panel_degrees"), TripCounter=((426, 210), "range")),
                   {name: (98 + 76 * at, 444) for at, name in enumerate(LAMPS)} | {name: (288 + side * 66, 265) for side, name in zip((-1, 1), OUTER_WARNINGS)}, 18, {"left": (76, 334), "right": (500, 334)}, 28, (378, 292, 84, 84),
                   (212, 489, 38, 42), ((276, 334), 100), (276, 334), {"PowerNeedle": ((426, 152), -HALF_TURN), "SpeedNeedle": ((150, 152), -HALF_TURN)},
                   warnings={name: (288 + side * 22, y) for name, side, y in (("battery", -1, 52), ("snow", 1, 52), ("tire", -1, 265), ("cup", 1, 265))}, warning_radius=18)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        *dials, ((x, y), (across, down), corner) = DIALS[layout.name]
        night, full = theme["shines"], layout is self.full
        s = Forge(layout.size, self.light(theme), GOLD | {"hide": kind("#6b3a1c", 0, .52, .2, more="m.colour*=.80+.34*cloud(p.xy*.02);"), "gloss": kind("#050506", 0, .05, 1, painted=True), "polish": kind("#e6e6e4", 1, .07),
            "cut": kind("#dcd8cf", .75, .32, more=CUT.format(step="9." if full else "7."), painted=True), "plain": kind("#dcd8cf", .45, .26, grain=1, amount=.16, painted=True), "window": kind("#0b0b0c", 0, .12, .8, painted=True)}, glows=1.0 if night else .25, exposure=.95)
        s.board("hide", "noise(q*.5)*.5-1.2")
        rim, inner = (18, 4) if full else (15, 4)
        board = lambda more: f"(length(max(abs(q-{v2(x, y)})-{v2(across, down)},0.))-{corner + more}.)"
        s.add(f"ext({board(rim)},p.z,-20.,24.,8.)", "polish")
        s.code.append(f"{{ float d={board(inner)}; h.x=max(h.x,-ext(d,p.z,2.,99.,.5)); h=U(h,vec2(ext(d,p.z,-20.,3.,.5),{s.of('gloss')}.)); }}")
        for dial in dials:
            c, r = dial.at, dial.radius
            s.ring(*c, r * .985, r * 1.045, 0, 20 if full else 14, "polish", 4 if full else 3)
            s.disc(*c, r * .985, 0, 5, "cut", .4)
            s.ring(*c, r * .68, r * .985, 0, 5.8, "plain", .4)
            s.disc(*c, r * .58, 0, 6.6, "plain", .6)
            if night:
                s.glow += circle(*c, r * .985, fill=theme["lit"]) + circle(*c, r * .63, fill="none", stroke="#000", stroke_width=r * .10, opacity=.38)
            for ring in (UPPER, LOWER) if full else (UPPER, PANEL_LOWER) if dial is dials[1] else (UPPER,):
                at, size = ring_of(dial, ring)
                s.glow += circle(*at, size, fill="#000")
                s.disc(*at, size, 0, 7.5, "window", .4)
                s.ring(*at, size * .97, size * 1.03, 0, 10, "polish", 1)
            s.print(self.printed(theme, dial, full), shines=True)
        return s

    def printed(self, theme, dial, full):
        c, r, ink = dial.at, dial.radius, theme["ink"]
        speed = dial.marks is SPEEDS
        at = [dial.angle(number / dial.minor) for number in range(dial.minor + 1)]
        every = 4 if speed else 6
        line = lambda angle, inner, wide, colour: path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point(c, r * .985, angle), *point(c, r * inner, angle)), stroke=colour, stroke_width=wide)
        k = 1 if full else .7
        drawn = "".join(line(angle, .895 if number % every == 0 else .945, (4.2 if number % every == 0 else 1.6) * k, ink) for number, angle in enumerate(at))
        last = len(dial.marks) - 1
        drawn += "".join(type_(value, point(c, r * dial.written_at, dial.angle(share if speed else number / last)), dial.size, ink, 600, self.scale_stretch) for number, (share, value) in enumerate(dial.marks))
        hub, size = self.small_scale(dial)
        low = (ARC * 2 * FREEZING[1] - ARC, ICE) if not speed else (ARC * 2 * .15 - ARC, theme["red"])
        drawn += bent(hub, size, -ARC, ARC, size * ARC_WIDE, theme["track"]) + bent(hub, size * (1 + ARC_WIDE), -ARC, low[0], 1.6 * k + .6, low[1])
        return drawn

    def scale_number(self, text, at, size, colour):
        """The numbers stay dark: in red, they would shout on the light dial."""
        return ""

    def small_scale(self, dial):
        """The hub and the radius of the short scale in the upper ring."""
        at, size = ring_of(dial, UPPER)
        return at, size * .78

    def background(self, theme, layout):
        light, quiet, full = theme["light"], theme["quiet"], layout is self.full
        speed, power, _ = DIALS[layout.name]
        word = lambda text, at, size, anchor="middle": type_(text, at, size, quiet, 600, 105, anchor=anchor)
        (x, y), _ = self.small_scale(speed)
        drawn = path("M-9 -5.5H7V-2.5H10V2.5H7V5.5H-9Z", fill="none", stroke=quiet, stroke_width=1.8, stroke_linejoin="round", transform=f"translate({x:.1f} {y:.1f})") if not full else type_("BATTERY", (x, y + 1), 13, quiet, 600, 92)
        (x, y), _ = self.small_scale(power)
        drawn += word("\u00b0C", (x, y + (23 if full else 17)), 13 if full else 11)
        drawn += "".join(type_(unit, (dial.at[0], dial.at[1] + dial.radius * down), 16 if full else 13, theme["ink"], 600, 105) for unit, dial, down in (("km/h", speed, .895 if full else .80), ("kW", power, .895 if full else .905)))
        if full:
            drawn += path("M488 122L520 178H1080L1112 122", fill="none", stroke=theme["line"], stroke_width=3) + word("km/h", (800, 343), 18)
            drawn += type_("%", (669, 499), 24, quiet, 500, 95, anchor="start") + type_("km", (1003, 499), 24, quiet, 500, 95, anchor="start") + word("TRIP km", (1300, 374), 11) + word("TOTAL km", (1300, 438), 11) + path("M1262 406H1338", stroke=quiet, stroke_width=1.2)
        else:
            drawn += word("km/h", (276, 392), 16) + word("TRIP km", (426, 195), 10) + type_("%", (162, 512), 20, quiet, 500, 95, anchor="start") + type_("km", (462, 512), 20, quiet, 500, 95, anchor="start")
        return super().background(theme, layout) + drawn

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width * .42, fill=theme["sign"] if known else "none", stroke=theme["red"], stroke_width=width * .085)
        return ring if known else f'<g opacity=".16">{ring}</g>'

    def gear(self, letter, width, height, theme, chosen):
        """On the wide screen only the chosen one shows, large."""
        if width < 60:
            return super().gear(letter, width, height, theme, chosen)
        return type_(letter, (0, 3), 62, theme["light"], 500, 100) if chosen else ""

    def road_ahead(self, theme):
        """A road that narrows towards the car ahead. One field lights up for each step of the distance."""
        y = lambda share: 64 - 92 * share ** .72
        half = lambda share: 58 - 42 * share ** .72
        field = lambda step, colour: path("M{:.1f} {:.1f}H{:.1f}L{:.1f} {:.1f}H{:.1f}Z".format(-half(step / STEPS) * .74, y(step / STEPS), half(step / STEPS) * .74, half((step + .72) / STEPS) * .74, y((step + .72) / STEPS), -half((step + .72) / STEPS) * .74), fill=colour)
        edges = "".join(path(f"M{side * half(0):.1f} {y(0)}L{side * half(1):.1f} {y(1):.1f}", stroke=theme["quiet"], stroke_width=2) for side in (-1, 1))
        car = path("M-11 -46Q-9 -58 -6 -59H6Q9 -58 11 -46L16 -43V-32H10V-35H-10V-32H-16V-43Z", fill=theme["light"]) + path("M-8 -47L-5.5 -55H5.5L8 -47Z", fill="#0b0b0c") + "".join(rect(x, -42, 5, 3, fill=theme["red"]) for x in (-14, 9))
        return edges + "".join(field(step, theme["pane"]) for step in range(STEPS)) + car, [field(step, theme["gap"]) for step in range(STEPS)]

    def scene_for(self, layout, theme):
        """Open doors take turns with the speed, on a piece of the same glass, and the distance stands there for a moment after it was set."""
        across, above, below, metre = OVER_THE_SPEED[layout.name]
        (x, y), size, lower = layout.doors, (above + below) / 150, (below - above) / 2
        glass = moved(super().background(theme, layout), (-x, -y))
        camera, line = TurnedCamera(35, 30, 11, metre), 2.2 * size
        road, fields = self.road_ahead(theme)
        placed_ahead = lambda content: placed(content, 0, lower, size)
        middle = lambda content: moved(content, (0, lower))
        tall = 74 * size
        number = Number((88 * size, lower), (round(tall * .62), round(tall)), lambda sign: type_(sign, (0, tall * .04), tall, theme["light"], self.weight, self.stretch), True)
        whole = -across, -above, 2 * across, above + below
        return Scene(self.shapes(theme), glass + placed_ahead(road) + type_("GAP", (-88 * size, lower), 20 * size, theme["quiet"], 600, 105), glass + middle(drawn(camera, theme["light"], "#0b0b0c", line)), {name: middle(door) for name, door in opened(camera, theme["red"], line).items()}, [placed_ahead(field) for field in fields],
                     only_while_set=True, number=number, area=whole, doors_area=whole, doors_over_the_speed=True, distance_over_the_speed=True)

    def hands(self, layout, theme):
        r, light = DIALS[layout.name][0].radius, self.light(theme)
        gold = "lit gold" if theme["shines"] else "gold"

        def golden(s, hub):
            s.rod(hub, 0, -r * .12, r * .90, max(2, r * .0145), 9, gold)
            s.disc(*hub, r * .070, 0, 15, gold, r * .024)
            s.disc(*hub, r * .040, 0, 17, "ink", r * .01)
        side = round(r * .078) + 4
        one = made_hand(f"bronze-{r}-{theme['shines']}", light, side, round(r * .90) + 6, round(r * .12) + 8, GOLD, golden)
        return {"SpeedNeedle": one, "PowerNeedle": one}

    def bars(self, layout, theme):
        speed, power, _ = DIALS[layout.name]
        thick = 1 if layout is self.full else .7

        def short(name, dial, count, colour, pieces=None):
            hub, size = self.small_scale(dial)
            return pieces_of_an_arc(name, hub, size, size * ARC_WIDE, evenly(-ARC, ARC, count)[:pieces], lambda number: colour)
        return {"TemperatureBar": short("TemperatureBar", power, 16, theme["gap"]), "FrostBar": short("FrostBar", power, 16, ICE, 5), "BatteryBar": short("BatteryBar", speed, 15, theme["gap"]), "LowBatteryBar": short("LowBatteryBar", speed, 15, theme["red"], 3),
                "LimitLine": self.red_scale(speed, (.985, .945), .895, (1.6 * thick, 4.2 * thick), theme["scale"], band=(1.0, 3.6 * thick))}

    tile_view, front, quiet, mark = (70, 60, 460), "#fff3dc", "#f0dcc4", "#e2a94c"
    sidebar_board = "hide"


if __name__ == "__main__":
    Tourer().main(*sys.argv[1:])
