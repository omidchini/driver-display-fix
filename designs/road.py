"""Builds the road look, after the liquid crystal dashboards of coupes of the mid 1980s, into build/road/ui: power and charge lie as slabs beside a road that runs to the horizon, the distance as bars across it, and the numbers stand in the sky."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import LitBench
from drawing import circle, path, rect, shining, type_
from drawn_look import Bars, Layout
from forge import kind
from round_window import Scene
from segments import DIGIT, arrow, digit, dots, drums
from wire_car import DOORS, HOOD, HOOD_OPENS, TRUNK, TRUNK_OPENS, Camera, door, lifted, mirrored, swung

WHEELS = Wheels("road", {"speed": (66, 108), "panel_speed": (50, 82), "value": (36, 60), "panel_value": (27, 44), "small": (27, 45), "outside": (21, 35), "panel_small": (19, 31), "limit": (13, 30), "panel_limit": (10, 23), "drum": (22, 34)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}, "TripCounter": {at: "tenth" if at == 4 else "drum" for at in range(5)}, "SpeedLimit": dict.fromkeys(range(3), "sign"), "Battery": dict.fromkeys(range(3), "green"), "RangeCounter": dict.fromkeys(range(3), "green")},
                {"Clock": (2, "colon", .36)}, fades=True, turning=("Odometer", "TripCounter"))
AMBER, GREEN, RED, STEPS = "#ffa02a", "#3be381", "#ff3a1e", 7
THEMES = {
    "Day": dict(main=AMBER, digit=AMBER, green=GREEN, ghost=.09, line="#a9601c", road="#ffd9a8", label="#d3a06a", ink="#ffe3bd", ink_green="#c8f5d6", sign_paper="#0a0705", sign_ink="#ffffff", quiet="#a9adb3", lamp_off="#6a625b", paper="#0a0705", drum="#1d1f20", plastic="#33353a", paper_glows=0, shines=False),
    "Night": dict(main="#f0922a", digit="#f0922a", green="#35c973", ghost=.07, line="#8a4c18", road="#e6bd8a", label="#b38756", ink="#e9c79c", ink_green="#aeddbd", sign_paper="#0a0705", sign_ink="#ffffff", quiet="#8d9197", lamp_off="#58514b", paper="#0a0705", drum="#1d1f20", plastic="#2b2d31", paper_glows=0, shines=True),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
# The lanes, in parts of half the width of the picture: the power, the charging beside it, and the battery.
USING, CHARGING, CHARGE, KERB = (-.97, -.71), (-.68, -.54), (.54, .97), .31
ROOM = 6  # Around a slab, for its light.


@dataclass
class Ground:
    """The ground as the display shows it: where the horizon is, half its width at the lower edge, and that edge."""
    horizon: tuple
    half: int
    low: int
    DEPTH = 2.6

    def at(self, x, far):
        """A place on the ground: x from -1 on the left to 1 on the right, far from 0 at the lower edge to 1 at the horizon."""
        size, least = 1 / (1 + self.DEPTH * far), 1 / (1 + self.DEPTH)
        return self.horizon[0] + x * self.half * size, self.horizon[1] + (self.low - self.horizon[1]) * (size - least) / (1 - least)

    def shape(self, places, move=(0, 0), **style):
        return path("M" + "L".join(f"{x - move[0]:.1f} {y - move[1]:.1f}" for x, y in (self.at(*place) for place in places)) + "Z", **style)

    def slab(self, lane, near, far, move=(0, 0), **style):
        return self.shape([(lane[0], near), (lane[1], near), (lane[1], far), (lane[0], far)], move, **style)

    def box(self, lane, near, far):
        """Where the picture of a slab lies, with room for its light."""
        places = [self.at(x, k) for x in lane for k in (near, far)]
        left, top = (math.floor(min(place[axis] for place in places)) - ROOM for axis in (0, 1))
        right, bottom = (math.ceil(max(place[axis] for place in places)) + ROOM for axis in (0, 1))
        return left, top, right - left, bottom - top


GROUNDS = {"full": Ground((800, 178), 730, 446), "panel": Ground((288, 196), 262, 436)}
SCREENS = {"full": ([(150, 16), (1450, 16), (1580, 486), (20, 486)], [(176, 36), (1424, 36), (1548, 466), (52, 466)]), "panel": ([(34, 4), (542, 4), (570, 458), (6, 458)], [(44, 14), (532, 14), (558, 447), (18, 447)])}
# Our own car on the road, seen from behind and above: how steeply, from how many metres, and how long a metre is on each screen.
CAMERAS = {"full": Camera(22, 9, 64), "panel": Camera(22, 9, 46)}
# The car in few lines, from its corners on the right, in metres as in wire_car: front and back of the roof, the trunk, the tail, the bumper, and the line below the windows.
ROOF_FRONT, ROOF_BACK, SILL = (.56, .28, 1.42), (.56, -.78, 1.42), (.90, .10, .98)
TRUNK_FRONT, TRUNK_BACK, TAIL, BUMPER = (.90, -1.60, 1.0), (.92, -2.28, .98), (.92, -2.3, .60), (.92, -2.3, .34)
RIGHT = [(.52, -2.3, .34), (.84, -2.3, .34), (.84, -2.2, 0), (.52, -2.2, 0)], [ROOF_FRONT, ROOF_BACK, TRUNK_FRONT, SILL], [(.44, -2.3, .66), (.84, -2.3, .66), (.84, -2.3, .90), (.44, -2.3, .90)]
EDGES = (ROOF_FRONT, ROOF_BACK), (ROOF_BACK, TRUNK_FRONT), (TRUNK_FRONT, TRUNK_BACK), (TRUNK_BACK, TAIL), (TAIL, BUMPER)


def step(at, count):
    """From where to where one of so many steps lies on the ground."""
    return at / count + .007, (at + 1) / count - .012


def across_the_road(at):
    return .40 + at * .083, .40 + at * .083 + .053


class Road(LitBench):
    name, title, fonts, themes, wheels = "road", "1985 ROAD", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, label_size = "main", 15
    front, quiet, mark, behind_chosen, sidebar_board = "#ffd9a8", "#b9a48c", AMBER, "#ffa02a1a", "slab"
    sidebar_trim, tile_view = "trim", (480, 30, 640)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 98), "speed"), SpeedLimit=((985, 88), "limit"), PowerCounter=((456, 92), "value"), Battery=((1144, 92), "value"), Clock=((266, 92), "small"), RangeCounter=((1334, 92), "small"), Odometer=((160, 536), "drum"), TripCounter=((1392, 536), "drum"), Outside=((1516, 536), "outside")),
                  {name: (first + at * 66, 536) for first, names in ((314, LOW), (1088, HIGH)) for at, name in enumerate(names)}, 21, {"left": (590, 536), "right": (1010, 536)}, 24, (953, 56, 64, 64), (676, 504, 62, 64), ((800, 236), 100), (800, 342))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 68), "panel_speed"), SpeedLimit=((316, 139), "panel_limit"), PowerCounter=((98, 142), "panel_value"), Battery=((478, 142), "panel_value"), Outside=((98, 50), "panel_small"), RangeCounter=((478, 50), "panel_small"), TripCounter=((90, 546), "drum"), Clock=((490, 546), "panel_small")),
                   {name: (92 + 56 * at, 484) for at, name in enumerate(LOW + HIGH)}, 17, {"left": (36, 484), "right": (540, 484)}, 17, (292, 115, 48, 48), (184, 520, 52, 54), ((288, 246), 100), (288, 361))

    def materials(self, theme):
        return {"plastic": kind(theme["plastic"], 0, .62, painted=True), "trim": kind("#1c1d20", 0, .35, .4), "slab": kind(theme["paper"], 0, .50, .06, painted=True), "grey key": kind("#4a4d52", 0, .5)}

    def forged(self, theme, layout):
        full, (hood, screen) = layout.name == "full", SCREENS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.2))
        s.board("plastic", "noise(q*.8)*.7-.8")
        s.poly(hood, 0, 34, "trim", 26 if full else 22, 9 if full else 5)
        s.poly(screen, 0, 36, "slab", 14, 1)
        for places, r in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for x, y in places.values():
                s.key(x, y, 2 * r + 12, 2 * r + 4, "trim", 12, "slab")
        x, y, wide, high = layout.gears
        for at in range(4):
            s.box(x + at * wide + 3, y + 2, wide - 6, high - 4, 0, 16, "grey key", 5, 4)
        for name in ("Odometer", "TripCounter"):
            if name in layout.counters:
                s.drum_window(layout.counters[name][1], "trim", 4)
        for name in ("Outside",) if full else ("Clock",):
            x, y, w, h = layout.counters[name][1]
            s.key(x + w / 2, y + h / 2, w + 16, h + 12, "trim", 12, "slab")
        s.over += "".join(self.drawn_ground(theme, layout)) + "".join(self.writing(theme, layout, full))
        return s

    def drawn_ground(self, theme, layout):
        ground = GROUNDS[layout.name]
        line = lambda *places, wide, colour: path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (ground.at(*place) for place in places)), stroke=colour, stroke_width=wide, fill="none")
        yield "".join(line((side * x, 0), (side * x, 1), wide=1.4, colour=theme["line"]) for side in (-1, 1) for x in (.50, 1))
        yield line((-1, 1), (1, 1), wide=2.4, colour=theme["line"])
        left, top, wide, high = layout.limit
        yield rect(left + wide / 2 - 2, top + high - 4, 4, GROUNDS[layout.name].horizon[1] - top - high + 4, fill=theme["label"])
        yield "".join(ground.slab((side * KERB - .007, side * KERB + .007), 0, 1, fill=theme["road"]) for side in (-1, 1))
        for lane, count, colour in ((USING, 8, theme["main"]), (CHARGING, 8, theme["green"]), (CHARGE, 15, theme["green"])):
            yield f'<g opacity="{theme["ghost"] * 1.7:.2f}">' + "".join(ground.slab(lane, *step(at, count), fill=colour) for at in range(count)) + "</g>"
        for at in range(STEPS):
            yield ground.slab((-.25, .25), *across_the_road(at), fill=theme["main"], opacity=theme["ghost"] * 1.7)

    def writing(self, theme, layout, full):
        """The numbers of the scales stand on the ground beside them, smaller towards the horizon."""
        ground, size = GROUNDS[layout.name], 24 if full else 17
        for side, colour, values in ((-1, theme["ink"], (0, 10, 20, 40, 80)), (1, theme["ink_green"], (0, 25, 50, 75, 100))):
            for at, value in enumerate(values):
                if at == 3:
                    continue  # So near the horizon there is no room, and the last one stands above it.
                last = at == 4
                x, y = ground.at(side * (.74 if last else .425), at / 4)
                yield self.write(value, (x, y - (12 if last else size * .32)), size * (.74 if last else 1 - .09 * at), colour, 600, 84)
        names = {"Speed": "km/h", "PowerCounter": "kW", "Battery": "%", "RangeCounter": "km"} if full else {"Speed": "km/h", "PowerCounter": "kW", "Battery": "%"}
        for name, text in names.items():
            x, y, w, h = layout.counters[name][1]
            yield self.write(text, (x + w + (26 if name == "Speed" else 15) * (1 if full else .85), y + h - 11), 17 if full else 14, theme["label"], 600, 100)
        below = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "Outside": "\u00b0C"} if full else {"TripCounter": "TRIP KM", "Clock": "TIME", "Outside": "OUTSIDE \u00b0C", "RangeCounter": "RANGE KM"}
        for name, text in below.items():
            x, y, w, h = layout.counters[name][1]
            on_plastic = full or name in ("TripCounter", "Clock")
            yield self.label(text, (x + w / 2, y + h + (16 if on_plastic else 11)), "#b9b4ae" if on_plastic else theme["label"], 13)

    def number(self, sign, width, height, theme, face):
        if face == "sign":
            size = height * .68
            drawn = digit(sign, size, theme["sign_ink"], 0)
            aside = .22 if sign == "1" else .08  # They lean, and the bars of a 1 stand at the right edge.
            return f'<g transform="translate({-size * aside:.1f} 0)">{drawn}</g>'
        if face in ("drum", "tenth"):
            return type_(sign, (0, 1), height * .76, "#141414" if face == "tenth" else "#ece7db", 600, 100)
        return digit(sign, height * DIGIT, theme["green"] if face == "green" else theme["main"], theme["ghost"])

    def limit(self, width, height, theme, known):
        """A road sign on a post at the horizon, made of the glass of the display: its ring stays faintly visible while there is no limit."""
        ring = circle(0, 0, width / 2 - 5, fill="none", stroke=RED, stroke_width=round(width * .075, 1), opacity=1 if known else .22)
        return circle(0, 0, width / 2 - 4, fill=theme["paper"]) + (shining(ring) if known else ring)

    def wheel(self, width, height, theme, face):
        return drums(width, height, WHEELS.sizes["drum"][1], theme["drum"] if face == "drum" else "#e9e4d8") if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["main"])

    def lamp(self, name, radius, theme, on):
        if name in ("left", "right"):
            return shining(arrow(name, radius * .9, fill="#35d067")) if on else arrow(name, radius * .9, fill=theme["lamp_off"])
        return super().lamp(name, radius, theme, on)

    def gear(self, letter, width, height, theme, chosen):
        side = min(width, height) * .62
        key = rect(-side / 2, -side / 2, side, side, fill=theme["main"] if chosen else "#2f3236", rx=3)
        return (shining(key) if chosen else key) + self.write(letter, (0, 1), side * .80, "#1a0d04" if chosen else theme["quiet"], 700)

    def bars(self, layout, theme):
        ground, found = GROUNDS[layout.name], {}
        for name, lanes in (("PowerBar", [(CHARGING, at, 8, "green") for at in reversed(range(8))] + [(USING, at, 8, "main" if at < 6 else "red") for at in range(8)]), ("BatteryBar", [(CHARGE, at, 15, "green") for at in range(15)])):
            places, drawn = [], {}
            for number, (lane, at, count, colour) in enumerate(lanes):
                box = ground.box(lane, *step(at, count))
                places.append((box, f"{name}{number}"))
                drawn[f"{name}{number}"] = shining(ground.slab(lane, *step(at, count), box[:2], fill=RED if colour == "red" else theme[colour]))
            found[name] = Bars(places, drawn)
        x, y = ground.at(-1, 1)
        long = round(ground.at(1, 1)[0] - x)
        found["TooFastSign"] = Bars([((round(x) - ROOM, round(y) - 8, long + 2 * ROOM, 16), "horizon")], {"horizon": shining(rect(ROOM, 6, long, 4, fill=RED))})
        return found

    def scene_for(self, layout, theme):
        """The distance are bars across the road ahead of our car, whose doors and lids open."""
        ground, full = GROUNDS[layout.name], layout.name == "full"
        ahead = layout.window[0]
        camera, line = CAMERAS[layout.name], 3 if full else 2.4
        wires = lambda spots, colour, glass=0: path(camera.outline(spots), fill=colour, fill_opacity=glass, stroke=colour, stroke_width=line, stroke_linejoin="round")
        wheel, flank, lamp = RIGHT
        across = [[mirrored([start])[0], start, end, mirrored([end])[0]] for start, end in EDGES]
        car = "".join(wires(spots, theme["road"]) for spots in (wheel, mirrored(wheel), flank, mirrored(flank), *across, lamp, mirrored(lamp)))
        leaves = {name: swung(door(*where), where[0]) for name, where in DOORS.items()} | {"hood": lifted(HOOD, HOOD_OPENS), "trunk": lifted(TRUNK, TRUNK_OPENS)}
        doors = {name: shining(wires(leaf, RED, .22)) for name, leaf in leaves.items()}
        marks = [shining(ground.slab((-.25, .25), *across_the_road(at), ahead, fill=theme["main"])) for at in range(STEPS)]
        box = lambda near, far, wide, middle: (-wide, ground.at(0, far)[1] - middle[1] - 4, 2 * wide, ground.at(0, near)[1] - ground.at(0, far)[1] + 8)
        return Scene(self.shapes(theme), "", car, doors, marks, area=box(.40, .951, ground.at(.27, .40)[0] - ahead[0], ahead), doors_area=(-141, -80, 282, 184) if full else (-102, -62, 204, 137))


if __name__ == "__main__":
    Road().main(*sys.argv[1:])
