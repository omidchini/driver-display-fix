"""Builds the crt look, after a British luxury car of 1986, into build/crt/ui: three picture tubes in walnut, whose beam draws rings and numbers in thin green lines."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, MOST_SPEED, POWERS, SPEEDS, LitBench, bent
from drawing import circle, light, rect, shining, ticks
from drawn_look import Bars, Layout
from forge import kind
from number_drums import drum_behind, turned_away
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point, walnut

WHEELS = Wheels("crt", {"speed": (62, 100), "panel_speed": (46, 74), "value": (33, 56), "panel_value": (17, 30), "small": (17, 30), "panel_small": (14, 24), "limit": (14, 27), "panel_limit": (11, 21), "drum": (22, 36)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True, turning=("Odometer",))
RED, GREEN, STEPS = "#ff4a36", "#35d067", 7
THEMES = {
    "Day": dict(main="#6dffb0", faint="#2b6a4c", middle="#0f3a28", edge="#03110b", label="#cfc6b2", quiet="#2f7a55", lamp_off="#6d756f", drum="#17181a", drum_ink="#efece2", sign_paper="#06180f", sign_ink="#d8ffea", hide="#d8c7a4", wood=(112, 62, 30), paper="#03110b", paper_glows=0, shines=False),
    "Night": dict(main="#5fe39c", faint="#24583f", middle="#0c2f20", edge="#020c07", label="#b5ab95", quiet="#296a4a", lamp_off="#5c635e", drum="#131416", drum_ink="#e2d8c0", sign_paper="#051209", sign_ink="#c4efd8", hide="#a08f70", wood=(112, 62, 30), paper="#020c07", paper_glows=0, shines=True),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


@dataclass
class Ring:
    """A scale the beam draws: its middle, its radius, how far it turns to each side, how wide the band is that fills along it, and how large its numbers are."""
    at: tuple
    radius: int
    sweep: int
    band: int
    size: int

    def angle(self, share):
        return self.sweep * (2 * share - 1)

    def piece(self, lower, upper, colour, beyond=0):
        """A piece of the band as a box and what it shows. It reaches so far beyond the band, too."""
        middle, wide = self.radius + 4 + self.band / 2, self.band + 2 * beyond
        spots = [point(self.at, middle + side * wide / 2, self.angle(share)) for side in (-1, 1) for share in (lower, (lower + upper) / 2, upper)]
        left, top = (math.floor(min(spot[axis] for spot in spots)) - 2 for axis in (0, 1))
        right, bottom = (math.ceil(max(spot[axis] for spot in spots)) + 2 for axis in (0, 1))
        return (left, top, right - left, bottom - top), bent((self.at[0] - left, self.at[1] - top), middle, self.angle(lower), self.angle(upper) + .25, wide, colour)


RINGS = {"full": {"speed": Ring((800, 272), 184, 112, 11, 23), "power": Ring((273, 222), 126, 120, 10, 18), "battery": Ring((1327, 222), 126, 120, 10, 19)},
         "panel": {"speed": Ring((288, 184), 134, 112, 9, 18), "power": Ring((102, 428), 50, 120, 7, 0), "battery": Ring((474, 428), 50, 120, 7, 0)}}
TUBES = {"full": [(78, 72, 390, 366), (528, 54, 544, 402), (1132, 72, 390, 366)], "panel": [(34, 28, 508, 292), (34, 360, 232, 136), (310, 360, 232, 136)]}
WARNING = {"full": ((800, 166), 22), "panel": ((288, 109), 15)}


class PictureTubes(LitBench):
    name, title, fonts, themes, wheels = "crt", "GREEN SCREEN", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, stretch, label_size = "main", 92, 13
    front, quiet, mark, behind_chosen, sidebar_board = "#2b1a0c", "#4a3726", "#0d6b42", "#00000022", "hide"
    sidebar_trim, tile_view = "trim", (508, 34, 584)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 238), "speed"), SpeedLimit=((800, 346), "limit"), PowerCounter=((273, 214), "value"), Battery=((1327, 214), "value"), Outside=((180, 378), "small"), Clock=((366, 378), "small"), RangeCounter=((1234, 378), "small"), TripCounter=((1420, 378), "small"), Odometer=((800, 545), "drum")),
                  {name: (first + at * 100, 545) for first, names in ((260, LOW), (1040, HIGH)) for at, name in enumerate(names)}, 24, {"left": (590, 96), "right": (1010, 96)}, 23, (770, 316, 60, 60), (708, 394, 46, 44), ((984, 404), 50), (616, 404))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 160), "panel_speed"), SpeedLimit=((288, 238), "panel_limit"), PowerCounter=((102, 424), "panel_value"), Battery=((474, 424), "panel_value"), Outside=((211, 392), "panel_small"), Clock=((211, 446), "panel_small"), RangeCounter=((365, 392), "panel_small"), TripCounter=((365, 446), "panel_small")),
                   {name: (57 + 66 * at, 556) for at, name in enumerate(LOW + HIGH)}, 21, {"left": (70, 58), "right": (506, 58)}, 20, (264, 214, 48, 48), (200, 274, 44, 38), ((470, 286), 46), (106, 286))

    def shapes(self, theme):
        return super().shapes(theme) + light("fine", 1.5)

    def materials(self, theme):
        return {"wood": kind("#6b3d1f", 0, .16, .8, painted=True), "hide": kind(theme["hide"], 0, .55, .2, more="m.colour*=.86+.28*cloud(p.xy*.03);"), "frame": kind("#141416", 0, .4, .3), "trim": kind("#d8d2c4", 1, .20)}

    def forged(self, theme, layout):
        full, (width, height) = layout.name == "full", layout.size
        s = self.board_for(theme, layout, self.materials(theme))
        s.board("hide", "noise(q*.5)*.6+cloud(q*.05)*1.6")
        board = (24, 20, width - 48, 470, 40) if full else (6, 4, width - 12, 512, 34)
        self.veneer(s, theme, board)
        for tube in TUBES[layout.name]:
            self.tube(s, theme, tube, 20 if full else 15)
        x, y, w, h = (24, 506, width - 48, 78) if full else (6, 524, width - 12, 66)
        s.box(x, y, w, h, -6, 12, "trim", 20, 4)
        s.box(x + 5, y + 5, w - 10, h - 10, -6, 13, "frame", 16, 2)
        if full:
            s.drum_window(layout.counters["Odometer"][1], "trim", 4, 10)
        rings = RINGS[layout.name]
        drawn = "".join(self.scale(theme, rings[name], labels, minor) for name, labels, minor in (("speed", SPEEDS, 48), ("power", POWERS, 32 if full else 16), ("battery", CHARGES, 20)))
        s.over += shining(drawn + self.writing(theme, layout, full), "fine") + self.beside_the_drums(theme, full)
        return s

    def veneer(self, s, theme, board):
        x, y, w, h, corner = board
        s.box(x, y, w, h, -6, 14, "trim", corner, 5)
        s.box(x + 7, y + 7, w - 14, h - 14, -6, 16, "wood", corner - 6, 3)
        s.print(f'<defs><clipPath id="veneer">{rect(x + 7, y + 7, w - 14, h - 14, rx=corner - 6)}</clipPath></defs><g clip-path="url(#veneer)">{walnut(theme["wood"], *s.size)}</g>')

    def tube(self, s, theme, box, edge):
        x, y, w, h = box
        s.box(x - edge, y - edge, w + 2 * edge, h + 2 * edge, 0, 34, "trim", 26 + edge, 6)
        s.box(x - edge * .75, y - edge * .75, w + 1.5 * edge, h + 1.5 * edge, 0, 36, "frame", 26 + edge * .75, 9)
        s.code.append(f"h.x=max(h.x,-ext(box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2:.1f},{h / 2:.1f}),28.),p.z,14.,90.,2.));")
        s.box(x, y, w, h, 0, 15, "cell", 28, 6)
        name = f"glow{x}"
        s.over += f'<defs><radialGradient id="{name}"><stop offset="0" stop-color="{theme["middle"]}"/><stop offset="1" stop-color="{theme["edge"]}"/></radialGradient></defs>' + rect(x + 3, y + 3, w - 6, h - 6, fill=f"url(#{name})", rx=26) + "".join(rect(x + 7, line, w - 14, 1, fill="#000", opacity=".28") for line in range(y + 10, y + h - 8, 4))

    def scale(self, theme, ring, labels, minor):
        green, r = theme["main"], ring.radius
        drawn = bent(ring.at, r, -ring.sweep, ring.sweep, 2.2, green)
        drawn += ticks(ring.at, r, r - r * .06, [ring.angle(at / minor) for at in range(minor + 1)], 1.6, green) + ticks(ring.at, r, r - r * .11, [ring.angle(share) for share, _ in labels], 2.6, green)
        if ring.size:
            return drawn + "".join(self.write(text, point(ring.at, r - r * .09 - ring.size * 1.2, ring.angle(share)), ring.size, green, 500) for share, text in labels)
        ends = [point(ring.at, r, side * ring.sweep) for side in (-1, 1)]
        return drawn + "".join(self.write(text, (x + side * 3, y + 14), 14, green, 500) for (x, y), side, text in zip(ends, (-1, 1), (labels[0][1], labels[-1][1])))

    def writing(self, theme, layout, full):
        green = theme["main"]
        write = lambda text, at, size: self.write(text, at, size, green, 500)
        box = lambda name: layout.counters[name][1]
        under = lambda name, gap: (box(name)[0] + box(name)[2] / 2, box(name)[1] + box(name)[3] + gap)
        found = write("km/h", under("Speed", 11 if full else 5), 19 if full else 15)
        found += write("kW", under("PowerCounter", 14 if full else 7), 18 if full else 13) + write("%", under("Battery", 14 if full else 7), 18 if full else 13)
        return found + "".join(write(text, under(name, 11 if full else 8), 14 if full else 12) for name, text in {"Outside": "OUTSIDE \u00b0C", "Clock": "TIME", "RangeCounter": "RANGE KM", "TripCounter": "TRIP KM"}.items())

    def beside_the_drums(self, theme, full):
        return "".join(self.label(text, (x, 546), theme["label"]) for text, x in (("TOTAL", 685), ("KM", 901))) if full else ""

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return self.write(sign, (0, height * .03), height * .80, theme["drum_ink"], 600, 92)
        large = height > 50
        return shining(self.write("\u2212" if sign == "-" else sign, (0, height * .02), height * (1.10 if large else .98), theme["main"], 300 if large else 500, 92), "fine")

    def between(self, sign, kind_, width, height, theme):
        return self.number(sign, width, height, theme, "drum" if kind_ == "drum" else "")

    def wheel(self, width, height, theme, face):
        return drum_behind(width, height, theme["drum"]) if face in ("drum", "tenth") else ""

    def roundness(self, width, height):
        return turned_away(width, height)

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width / 2 - 5, fill="none", stroke=RED, stroke_width=round(width * .085, 1), opacity=1 if known else .22)
        return shining(ring, "fine") if known else ring

    def lamp(self, name, radius, theme, on):
        if on or name not in ("left", "right"):
            return super().lamp(name, radius, theme, on)
        return super().lamp(name, radius, theme | {"lamp_off": theme["faint"]}, on)

    def gear(self, letter, width, height, theme, chosen):
        box = rect(-width * .40, -height * .46, width * .80, height * .92, fill=theme["main"], rx=4)
        return (shining(box, "fine") if chosen else "") + self.write(letter, (0, 1), height * .74, "#04150d" if chosen else theme["quiet"], 600)

    def bars(self, layout, theme):
        """The bands fill along their rings, a red mark stands where the car is too fast, and the tube writes it once it is."""
        rings, found = RINGS[layout.name], {}
        for name, ring, count, colour in (("SpeedBar", rings["speed"], 48, lambda at: theme["main"]), ("PowerBar", rings["power"], 16, lambda at: theme["main"] if at > 7 else GREEN), ("BatteryBar", rings["battery"], 15, lambda at: RED if at < 2 else theme["main"])):
            pieces = {f"{name}{at}": ring.piece(at / count, (at + 1) / count, colour(at)) for at in range(count)}
            found[name] = Bars([(box, name_) for name_, (box, _) in pieces.items()], {name_: drawn for name_, (_, drawn) in pieces.items()})
        marks = {f"limit_{value}": rings["speed"].piece((value - .9) / MOST_SPEED, (value + .9) / MOST_SPEED, RED, 5) for value in LIMIT_LINES}
        found["LimitLine"] = Bars([(box, name) for name, (box, _) in marks.items()], {name: drawn for name, (_, drawn) in marks.items()})
        (x, y), size = WARNING[layout.name]
        wide, high = round(size * 6), round(size * 1.6)
        found["TooFastSign"] = Bars([((x - wide // 2, y - high // 2, wide, high), "too_fast")], {"too_fast": shining(self.write("TOO FAST", (wide / 2, high / 2 + 1), size, RED, 700, 100), "fine")})
        return found

    def scene(self, theme):
        """The distance are lines across a road that gets narrower ahead."""
        places = {name: ((at % 3 - 1) * 78, (at // 3 - .5) * 58) for at, name in enumerate(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"))}
        signs = dict(zip(places, ("FL", "F", "FR", "RL", "T", "RR")))
        sign = lambda name, colour: self.write(signs[name], (places[name][0], places[name][1] + 2), 46, colour, 700, 95)
        line = lambda step, colour: rect(step * 11 - 104, 49 - step * 18, 208 - step * 22, 10, fill=colour)
        return Scene(self.shapes(theme), "".join(line(step, theme["faint"]) for step in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in places), {name: shining(sign(name, RED), "fine") for name in places},
                     [shining(line(step, theme["main"]), "fine") for step in range(STEPS)], area=(-114, -66, 228, 132))


if __name__ == "__main__":
    PictureTubes().main(*sys.argv[1:])
