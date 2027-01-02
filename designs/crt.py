"""Builds the crt look, after a British luxury car of 1986, into build/crt/ui: three picture tubes in burr walnut. The speed climbs a slanted scale, the power a curve, and the tube between them writes the gears, the doors and the warnings. Everything stands in the tubes."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import MOST_SPEED, POWERS, SPEEDS, LitBench
from drawing import circle, light, path, placed, rect, shining
from drawn_look import LAMP_COLOURS, Bars, Layout
from forge import kind
from round_window import Scene
from scanned import HIGH as ROWS, STEP as COLUMNS, scanned, width_of
from too_fast import LIMIT_LINES

LIME_COUNTERS = {name: dict.fromkeys(range(3), "lime") for name in ("Battery", "RangeCounter", "Outside")}
WHEELS = Wheels("crt", {"speed": (56, 84), "panel_speed": (39, 58), "power": (44, 64), "panel_power": (29, 45), "value": (26, 36), "panel_value": (18, 25), "small": (18, 25), "panel_small": (12, 17), "limit": (18, 25), "panel_limit": (14, 19)},
                LIME_COUNTERS, {"Odometer": (6, "dot", .50), "TripCounter": (4, "dot", .50), "Clock": (2, "colon", .60)}, fades=True)
RED, STEPS = "#ff4a36", 7
THEMES = {
    "Day": dict(main="#52f58c", lime="#cdf57e", charge="#2aa65c", faint="#1f5c3b", middle="#123524", edge="#050f0a", quiet="#5f7a3a", lamp_off="#1f5c3b", sign_paper="#06180f", sign_ink="#d8ffea", hide="#8d9296", paper="#03110b", paper_glows=0, shines=False),
    "Night": dict(main="#46d879", lime="#b6dc6e", charge="#238c4e", faint="#1a4d32", middle="#0c261a", edge="#030a06", quiet="#4e6630", lamp_off="#1a4d32", sign_paper="#051209", sign_ink="#c4efd8", hide="#62666a", paper="#020c07", paper_glows=0, shines=True),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
# The warnings are written one below the other on the wide screen.
WRITTEN, WORDS = 14, {"snow": "ICE", "battery": "LOW BATTERY", "tire": "CHECK TIRES", "flat": "LOW TIRE", "cup": "TAKE A BREAK"}


@dataclass
class Slope:
    """The scale of the speed: where it begins and ends, how wide the band beside it is, and how large its numbers are."""
    foot: tuple
    top: tuple
    band: int
    size: int

    def at(self, share, across=0):
        return tuple(low + (high - low) * share + shift for low, high, shift in zip(self.foot, self.top, (across, 0)))

    def piece(self, lower, upper):
        near, far = self.size * .5, self.size * .5 + self.band
        return [self.at(lower, near), self.at(upper, near), self.at(upper, far), self.at(lower, far)]


@dataclass
class Curve:
    """The scale of the power: a quarter circle around the lower left corner. Driving climbs it, charging falls."""
    hub: tuple
    radius: int
    band: int
    size: int

    def at(self, share, inwards=0):
        turned = math.radians(90 * (1 - share))
        return self.hub[0] + (self.radius - inwards) * math.sin(turned), self.hub[1] - (self.radius - inwards) * math.cos(turned)

    def piece(self, lower, upper):
        near, far, shares = self.size * .5, self.size * .5 + self.band, [lower + (upper - lower) * at / 4 for at in range(5)]
        return [self.at(share, near) for share in shares] + [self.at(share, far) for share in reversed(shares)]


@dataclass
class Comb:
    """A small scale of teeth at the foot of the middle tube: its left end, the line it stands on, how wide and how high it is."""
    left: int
    foot: int
    wide: int
    high: int

    def piece(self, lower, upper):
        x = lambda share: self.left + self.wide * share
        return [(x(lower), self.foot - self.high), (x(upper), self.foot - self.high), (x(upper), self.foot - 3), (x(lower), self.foot - 3)]


TUBES = {"full": {"left": (50, 46, 470, 508), "middle": (570, 126, 460, 428), "right": (1080, 46, 470, 508)}, "panel": {"left": (20, 20, 252, 358), "right": (304, 20, 252, 358), "middle": (20, 406, 536, 170)}}
SCALES = {"full": {"speed": Slope((150, 450), (352, 84), 38, 17), "power": Curve((1126, 450), 312, 38, 19), "battery": Comb(606, 484, 120, 24), "outside": Comb(874, 484, 120, 24)},
          "panel": {"speed": Slope((68, 310), (182, 66), 24, 13), "power": Curve((324, 310), 196, 24, 13), "battery": Comb(38, 508, 84, 14), "outside": Comb(454, 508, 84, 14)}}
COLDEST, WARMEST, DEGREES_IN_A_BAR = -20, 40, 5
# Burr walnut: the grain runs in swirls around small dark knots.
BURR = ("vec2 b=p.xy*.0085, w=vec2(cloud(b*1.9+3.),cloud(b*1.9+17.))*2.6-1.3; float near=9.; vec2 c=p.xy/38.; for(int a=-1;a<2;a++) for(int e=-1;e<2;e++){ vec2 i=floor(c)+vec2(a,e); float r=hash(i); if(r>.34&&cloud(i*.31+5.)>.50) near=min(near,length(c-i-vec2(hash(i+7.3),hash(i+3.1)))/(.35+r)); } "
        "float ring=cloud(b*2.6+w)*1.9+.55*exp(-near*3.); float line=.5+.5*sin(ring*46.+cloud(p.xy*.09)*2.5); float deep=cloud(b*1.3+w*.8+40.); "
        "m.colour=mix(vec3(.060,.017,.005),vec3(.36,.118,.026),clamp(.02+.30*line+1.5*(deep-.28),0.,1.)); m.colour*=1.-.72*smoothstep(.17,.05,near);")
TOO_FAST_AT = {"full": ((436, 140), 17), "panel": ((232, 88), 9)}


class PictureTubes(LitBench):
    name, title, fonts, themes, wheels = "crt", "GREEN SCREEN", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, stretch, label_size, limit_to_the_speed = "main", 92, 13, True
    front, quiet, mark, behind_chosen, sidebar_board = "#0e1113", "#2b3033", "#0d6b42", "#00000022", "hide"
    sidebar_trim, tile_view = "trim", (30, 24, 500)
    full = Layout("full", FULL, WHEELS.places(Speed=((420, 336), "speed"), SpeedLimit=((436, 210), "limit"), PowerCounter=((1206, 348), "power"), Battery=((666, 434), "value"), Outside=((934, 434), "value"), RangeCounter=((800, 434), "value"), Clock=((1472, 86), "small"), TripCounter=((129, 86), "small"), Odometer=((147, 146), "small")),
                  {name: (first + at * 100, 510) for first, names in ((135, LOW), (1165, HIGH)) for at, name in enumerate(names)}, 24, {"left": (620, 176), "right": (980, 176)}, 34, (400, 174, 72, 72), (700, 152, 50, 46), ((950, 306), 54), (647, 306),
                  warnings={name: (800, 258 + 32 * at) for at, name in enumerate(WORDS)}, warning_radius=WRITTEN)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((206, 236), "panel_speed"), SpeedLimit=((226, 138), "panel_limit"), PowerCounter=((374, 244), "panel_power"), Battery=((80, 476), "panel_value"), Outside=((496, 476), "panel_value"), RangeCounter=((176, 486), "panel_value"), Clock=((510, 48), "panel_small"), TripCounter=((68, 48), "panel_small")),
                   {name: (first + 60 * at, 350) for first, names in ((56, LOW), (340, HIGH)) for at, name in enumerate(names)}, 18, {"left": (50, 432), "right": (526, 432)}, 24, (198, 110, 56, 56), (200, 414, 44, 38), ((400, 502), 38), (288, 502),
                   warnings={"battery": (80, 551), "tire": (219, 551), "cup": (357, 551), "snow": (496, 551)}, warning_radius=18)

    def shapes(self, theme):
        return super().shapes(theme) + light("fine", 1.5)

    def materials(self, theme):
        return {"wood": kind("#6b3d1f", 0, .13, .85, more=BURR), "hide": kind(theme["hide"], 0, .55, .2, more="m.colour*=.86+.28*cloud(p.xy*.03);"), "frame": kind("#141416", 0, .4, .3), "trim": kind("#d8d2c4", 1, .20), "dark trim": kind("#4a3a30", .9, .20, .6)}

    def forged(self, theme, layout):
        full, (width, height) = layout.name == "full", layout.size
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("hide", "noise(q*.5)*.6+cloud(q*.05)*1.6")
        self.veneer(s, theme, (16, 12, width - 32, 576, 40) if full else (4, 4, width - 8, 592, 30))
        for tube in TUBES[layout.name].values():
            self.tube(s, theme, tube, 14 if full else 9)
        s.over += shining(self.scales(theme, SCALES[layout.name], full) + self.writing(theme, layout, full), "fine")
        return s

    def veneer(self, s, theme, board):
        x, y, w, h, corner = board
        s.box(x, y, w, h, -6, 14, "trim", corner, 5)
        s.box(x + 7, y + 7, w - 14, h - 14, -6, 16, "wood", corner - 6, 3)

    def tube(self, s, theme, box, edge):
        x, y, w, h = box
        s.box(x - edge, y - edge, w + 2 * edge, h + 2 * edge, 0, 30, "dark trim", 26 + edge, 4)
        s.box(x - edge + 3, y - edge + 3, w + 2 * edge - 6, h + 2 * edge - 6, 0, 32, "frame", 23 + edge, 6)
        s.code.append(f"h.x=max(h.x,-ext(box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2:.1f},{h / 2:.1f}),28.),p.z,14.,90.,2.));")
        s.box(x, y, w, h, 0, 15, "cell", 28, 6)
        name = f"glow{x}"
        s.over += f'<defs><radialGradient id="{name}"><stop offset="0" stop-color="{theme["middle"]}"/><stop offset="1" stop-color="{theme["edge"]}"/></radialGradient></defs>' + rect(x + 3, y + 3, w - 6, h - 6, fill=f"url(#{name})", rx=26) + "".join(rect(x + 7, line, w - 14, 1, fill="#000", opacity=".28") for line in range(y + 10, y + h - 8, 4))

    def scales(self, theme, scales, full):
        """Every number has a short line, with a dot below it for what lies between two of them."""
        green, lime, slope, curve = theme["main"], theme["lime"], scales["speed"], scales["power"]
        dash = lambda at, wide, high: rect(round(at[0] - wide / 2, 1), round(at[1] - high / 2, 1), wide, high, fill=green)
        drawn = ""
        for share, text in SPEEDS if full else SPEEDS[::2]:
            x, y = slope.at(share)
            drawn += scanned(text, (x - slope.size * .5, y), slope.size, green, "end") + dash((x, y), slope.size * .6, 2.6)
        drawn += "".join(dash(slope.at((at + .5) / 12), slope.size * .3, 2.6) for at in range(12))
        for at, (share, text) in enumerate(POWERS if full else POWERS[::2]):
            x, y = curve.at(share, -curve.size * (1.35 if 0 < share < 1 else 1.15))
            drawn += scanned(text, (x + (curve.size * .25 if share < 1 else 0), y), curve.size, green) + self.tooth(curve, share, curve.size * .55, green)
        drawn += "".join(self.tooth(curve, (at + .5) / 8, curve.size * .28, green) for at in range(8))
        for name, count in (("battery", 4), ("outside", 6)):
            comb = scales[name]
            drawn += rect(comb.left, comb.foot, comb.wide, 2.4, fill=lime) + "".join(rect(round(comb.left + (comb.wide - 2.4) * at / count, 1), comb.foot - comb.high * .55, 2.4, comb.high * .55, fill=lime) for at in range(count + 1))
        return drawn

    def tooth(self, curve, share, long, colour):
        (a, b), (c, d) = curve.at(share, -long / 2), curve.at(share, long / 2)
        return path(f"M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}", stroke=colour, stroke_width=2.6, fill="none")

    def writing(self, theme, layout, full):
        green, lime, scales = theme["main"], theme["lime"], SCALES[layout.name]
        box = lambda name: layout.counters[name][1]
        under = lambda name, text, gap, size, colour: scanned(text, (box(name)[0] + box(name)[2] / 2, box(name)[1] + box(name)[3] + gap), size, colour)
        small = 13 if full else 10
        found = under("Speed", "KM/H", 24 if full else 17, 20 if full else 14, green) + under("PowerCounter", "KW", 24 if full else 17, 20 if full else 14, green) + under("TripCounter", "TRIP KM", 12 if full else 9, small, green) + under("Clock", "TIME", 12 if full else 9, small, green)
        if full:
            found += under("Odometer", "TOTAL KM", 12, small, green)
        line = scales["battery"].foot + (18 if full else 14)
        for name, text in (("battery", "BATTERY %"), ("outside", "OUTSIDE \u00b0C")):
            found += scanned(text, (scales[name].left + scales[name].wide / 2, line), small, lime)
        return found + (scanned("RANGE KM", (800, line), small, lime) if full else scanned("RANGE KM", (176, line), small, lime))

    def number(self, sign, width, height, theme, face):
        in_lime = face == "lime" and theme["main"] in (THEMES[mode]["main"] for mode in THEMES)
        high = height * .94
        return shining(scanned(sign, (0, 0), high, theme["lime" if in_lime else "main"], narrower=min(1, width / COLUMNS / (high / ROWS))), "fine")

    def between(self, sign, kind_, width, height, theme):
        return self.number(sign, width, height, theme, "")

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width / 2 - 5, fill="none", stroke=RED, stroke_width=round(width * .085, 1), opacity=1 if known else .22)
        return shining(ring, "fine") if known else ring

    def size_of_lamp(self, name, radius):
        if name in WORDS and radius == WRITTEN:
            return 2 * round(width_of(WORDS[name], WRITTEN) / 2 + 6), 2 * round(WRITTEN * .9)
        return super().size_of_lamp(name, radius)

    def lamp(self, name, radius, theme, on):
        if name in WORDS and radius == WRITTEN:
            return shining(scanned(WORDS[name], (0, 0), WRITTEN, LAMP_COLOURS[name]), "fine") if on else ""
        return super().lamp(name, radius, theme, on)

    def gear(self, letter, width, height, theme, chosen):
        """The chosen one stands dark in a lit block."""
        block = rect(-width * .42, -height * .46, width * .84, height * .92, fill=theme["lime"])
        return (shining(block, "fine") if chosen else "") + scanned(letter, (0, 0), height * .62, "#101c06" if chosen else theme["quiet"])

    def bars(self, layout, theme):
        """What is lit beside the scales. A red mark stands where the car is too fast, grows with the speed, and the tube writes it."""
        scales, found = SCALES[layout.name], {}
        green, lime = theme["main"], theme["lime"]
        cold = range((0 - COLDEST) // DEGREES_IN_A_BAR)
        slices = (WARMEST - COLDEST) // DEGREES_IN_A_BAR
        wanted = (("SpeedBar", "speed", 48, 48, lambda at: green), ("PowerBar", "power", 16, 16, lambda at: green if at > 7 else theme["charge"]), ("BatteryBar", "battery", 15, 15, lambda at: lime), ("LowBatteryBar", "battery", 15, 3, lambda at: RED),
                  ("TemperatureBar", "outside", slices, slices, lambda at: lime), ("FrostBar", "outside", slices, len(cold) + 1, lambda at: LAMP_COLOURS["snow"]))
        for name, scale, steps, count, colour in wanted:
            pieces = {f"{name}{at}": self.cut(scales[scale].piece(at / steps, (at + .96) / steps), colour(at)) for at in range(count)}
            missing = [None] * (16 - slices) if scale == "outside" else []
            found[name] = Bars(missing + [(box, name_) for name_, (box, _) in pieces.items()], {name_: drawn for name_, (_, drawn) in pieces.items()})
        marks = {f"limit_{value}": self.cut(scales["speed"].piece(value / MOST_SPEED, 1 if value == max(LIMIT_LINES) else (value + 4.8) / MOST_SPEED), RED) for value in LIMIT_LINES}
        found["LimitLine"] = Bars([(box, name) for name, (box, _) in marks.items()], {name: drawn for name, (_, drawn) in marks.items()})
        (x, y), size = TOO_FAST_AT[layout.name]
        wide, high = round(width_of("TOO FAST", size)) + 8, round(size * 1.6)
        found["TooFastSign"] = Bars([((x - wide // 2, y - high // 2, wide, high), "too_fast")], {"too_fast": shining(scanned("TOO FAST", (wide / 2, high / 2), size, RED), "fine")})
        return found

    def cut(self, corners, colour):
        """A piece of light as a box and what it shows."""
        xs, ys = zip(*corners)
        left, top = math.floor(min(xs)) - 1, math.floor(min(ys)) - 1
        return (left, top, math.ceil(max(xs)) + 1 - left, math.ceil(max(ys)) + 1 - top), path("M" + "L".join(f"{x - left:.1f} {y - top:.1f}" for x, y in corners) + "Z", fill=colour)

    def scene(self, theme):
        """The distance are lines across a road that gets narrower ahead."""
        places = {name: ((at % 3 - 1) * 80, (at // 3 - .5) * 70) for at, name in enumerate(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"))}
        signs = dict(zip(places, ("FL", "F", "FR", "RL", "T", "RR")))
        sign = lambda name, colour: placed(scanned(signs[name], (0, 0), 36, colour), *places[name], 1)
        line = lambda step, colour: rect(step * 11 - 104, 49 - step * 18, 208 - step * 22, 10, fill=colour)
        return Scene(self.shapes(theme), "".join(line(step, theme["faint"]) for step in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in places), {name: shining(rect(places[name][0] - 38, places[name][1] - 29, 76, 58, fill=RED), "fine") + sign(name, "#1a0402") for name in places},
                     [shining(line(step, theme["lime"]), "fine") for step in range(STEPS)], area=(-118, -66, 236, 132))


if __name__ == "__main__":
    PictureTubes().main(*sys.argv[1:])
