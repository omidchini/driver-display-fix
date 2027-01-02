"""Builds the road look, after the liquid crystal dashboards of coupes of the mid 1980s, into build/road/ui: power and charge lie as slabs beside a road that runs to the horizon, the distance as bars across it, and the numbers stand in the sky."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import LitBench
from drawing import circle, icon, path, rect, shining, type_
from drawn_look import LAMP_COLOURS, WARNING_PARTS, Bars, Layout
from forge import kind
from round_window import Scene
from segments import DIGIT, arrow, digit, dots, drums
from too_fast import ICE_NUMBERS
from wire_car import HOOD, HOOD_OPENS, TRUNK, TRUNK_OPENS, Camera, lifted, mirrored, turned

WHEELS = Wheels("road", {"speed": (66, 108), "panel_speed": (50, 82), "value": (36, 60), "panel_value": (27, 44), "small": (27, 45), "outside": (21, 35), "panel_small": (19, 31), "limit": (18, 34), "panel_limit": (14, 27), "drum": (22, 34)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}, "TripCounter": {at: "tenth" if at == 4 else "drum" for at in range(5)}, "SpeedLimit": dict.fromkeys(range(3), "sign")},
                {"Clock": (2, "colon", .36), "TireCounter": (1, "dot", .36)}, fades=True, turning=("Odometer", "TripCounter"))
ORANGE, RED, STEPS = "#ffa02a", "#ff3a1e", 7
THEMES = {
    "Day": dict(main="#f6f29a", digit="#f6f29a", using=ORANGE, lane="#1d6d73", filled="#5fd6cf", glass="#1f7f70", sky="#3f9dc0", road="#17563f", ghost=.10, line="#b9671f", label="#e9e6c4", ink="#f4f1d2", sign_paper="#0a0705", lid="#174f45", sign_ink="#ffffff", quiet="#a9adb3", lamp_off="#6a625b", paper="#0a0705", drum="#1d1f20", plastic="#33353a", paper_glows=0, shines=False),
    "Night": dict(main="#e9e48a", digit="#e9e48a", using="#f0922a", lane="#14505a", filled="#49b9b4", glass="#186a5d", sky="#2f7d9c", road="#114431", ghost=.08, line="#9a5318", label="#cfcba6", ink="#dcd8b4", sign_paper="#0a0705", lid="#123e36", sign_ink="#ffffff", quiet="#8d9197", lamp_off="#58514b", paper="#0a0705", drum="#1d1f20", plastic="#2b2d31", paper_glows=0, shines=True),
}
WARNINGS = "snow", "cup", "battery", "tire"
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
CAMERAS = {"full": Camera(17, 9, 74), "panel": Camera(17, 9, 52)}
# The car in few lines, from its corners on the right, in metres as in wire_car: front and back of the roof, the trunk, the tail, the bumper, and the line below the windows.
ROOF_FRONT, ROOF_BACK, SILL = (.56, .28, 1.42), (.56, -.78, 1.42), (.90, .10, .98)
TRUNK_FRONT, TRUNK_BACK, TAIL, BUMPER = (.90, -1.60, 1.0), (.92, -2.28, .98), (.92, -2.3, .60), (.92, -2.3, .34)
RIGHT = [(.52, -2.3, .34), (.84, -2.3, .34), (.84, -2.2, 0), (.52, -2.2, 0)], [ROOF_FRONT, ROOF_BACK, TRUNK_FRONT, SILL], [(.44, -2.3, .66), (.84, -2.3, .66), (.84, -2.3, .90), (.44, -2.3, .90)]
# Where the doors hang on its right side and where they end, and how far each swings out.
DOORS, SIDE, FLOOR, TOP = {"front": (.35, -.60, 68), "back": (-.62, -1.50, 52)}, .91, .34, 1.34
EDGES = (ROOF_FRONT, ROOF_BACK), (ROOF_BACK, TRUNK_FRONT), (TRUNK_FRONT, TRUNK_BACK), (TRUNK_BACK, TAIL), (TAIL, BUMPER)


@dataclass
class Block:
    """A block of glass with a liquid in it, beside the road: its left corner, the line it stands on, and its height. side is -1 on the left.
    Its outer face looks at the driver, the other one leads away to the horizon, and its edges lean like the frame of the screen."""
    left: int
    foot: int
    high: int
    side: int
    OUTER, INNER, LEANS, RISES, DROPS = .50, .62, .09, .25, .14

    @property
    def width(self):
        return self.high * (self.OUTER + self.INNER + self.LEANS)

    def at(self, across, share):
        """A spot on the faces: across from 0 at the outer edge to 1 at the edge between them and to 2 at the far one, share from 0 at the foot to 1 at the top."""
        far = max(0, across - 1)
        x = self.high * (self.OUTER * min(1, across) + self.INNER * far + self.LEANS * share)
        near, away = share, self.RISES + share * (1 + self.DROPS - self.RISES)
        return self.left + (x if self.side < 0 else self.width - x), self.foot - self.high * (near + (away - near) * far)

    def faces(self, low, high, colours, move=(0, 0)):
        """What lies between two heights, in the colours of both faces."""
        return "".join(path("M" + "L".join(f"{x - move[0]:.1f} {y - move[1]:.1f}" for x, y in (self.at(*spot) for spot in ((first, low), (first, high), (first + 1, high), (first + 1, low)))) + "Z", fill=colour) for first, colour in enumerate(colours))

    def lid(self, colour):
        near, middle, far = (self.at(across, 1) for across in range(3))
        back = far[0] - (middle[0] - near[0]) * .8, far[1]
        return path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (near, back, far, middle)) + "Z", fill=colour)

    def box(self, low, high):
        spots = [self.at(across, share) for across in range(3) for share in (low, high)]
        left, top = (math.floor(min(spot[axis] for spot in spots)) - ROOM for axis in (0, 1))
        right, foot = (math.ceil(max(spot[axis] for spot in spots)) + ROOM for axis in (0, 1))
        return left, top, right - left, foot - top


BLOCKS = {"full": {"TemperatureBar": Block(158, 292, 102, -1), "TireBar": Block(1319, 292, 102, 1)},
          "panel": {"TemperatureBar": Block(56, 254, 50, -1), "TireBar": Block(460, 254, 50, 1)}}
# How many steps the liquid has, and what stands at the top, in the middle and at the foot. A step of the temperature stands for 5 degrees, and the helper counts them from -40.
LEVELS = {"TemperatureBar": (12, ("40", "10", "-20")), "TireBar": (10, ("4", "3", "2"))}
COLDEST_STEP, FREEZING_STEPS = 4, 5


# The lit glass behind the numbers, as left, top, width and height.
GLASS = {"full": ((354, 44, 892, 108), (186, 52, 152, 92), (1262, 52, 152, 92)), "panel": ((42, 22, 492, 150),)}


def step(at, count):
    """From where to where one of so many steps lies on the ground."""
    return at / count + .007, (at + 1) / count - .012


def swung_open(front, back, degrees):
    """The panel and the window of a door on the right side, as (corners, how solid)."""
    def place(y, z, inwards=0):
        x, away = turned(-inwards, y - front, degrees)
        return SIDE + x, front + away, z
    return ((place(front, FLOOR), place(front, .96), place(back, .96), place(back, FLOOR)), .9), ((place(front, .96), place(front - .35, TOP, .12), place(back + .1, TOP, .12), place(back, .96)), .25)


def across_the_road(at):
    return .40 + at * .083, .40 + at * .083 + .053


class Road(LitBench):
    name, title, fonts, themes, wheels = "road", "1985 ROAD", {"Saira": "saira.ttf"}, THEMES, WHEELS
    speed_ink, label_size = "main", 15
    dials = ""
    front, quiet, mark, behind_chosen, sidebar_board = "#f4f1d2", "#9fb8ad", ORANGE, "#5fd6cf1a", "slab"
    sidebar_trim, tile_view = "trim", (480, 30, 640)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 98), "speed"), SpeedLimit=((992, 93), "limit"), PowerCounter=((456, 92), "value"), Battery=((1144, 92), "value"), Clock=((262, 98), "small"), RangeCounter=((1328, 98), "small"), Odometer=((160, 536), "drum"), TripCounter=((1440, 536), "drum"), Outside=((208, 335), "outside"), TireCounter=((1386, 335), "outside")),
                  {name: (first + at * 66, 536) for first, names in ((314, LOW), (1088, HIGH)) for at, name in enumerate(names)}, 21, {"left": (590, 536), "right": (1010, 536)}, 24, (954, 55, 76, 76), (676, 504, 62, 64), ((800, 236), 100), (800, 346),
                  warnings={"cup": (322, 204), "snow": (390, 204), "battery": (1210, 204), "tire": (1278, 204)}, warning_radius=27)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 68), "panel_speed"), SpeedLimit=((288, 142), "panel_limit"), PowerCounter=((98, 142), "panel_value"), Battery=((470, 142), "panel_value"), Outside=((98, 50), "panel_small"), RangeCounter=((474, 50), "panel_small"), TripCounter=((90, 546), "drum"), Clock=((490, 546), "panel_small")),
                   {name: (92 + 56 * at, 484) for at, name in enumerate(LOW + HIGH)}, 17, {"left": (36, 484), "right": (540, 484)}, 17, (259, 113, 58, 58), (184, 520, 52, 54), ((288, 246), 100), (288, 364),
                   warnings={"cup": (62, 278), "snow": (106, 278), "battery": (470, 278), "tire": (514, 278)}, warning_radius=18)

    def shapes(self, theme):
        return super().shapes(theme) + '<defs><linearGradient id="glass_light" x1="0" y1="0" x2="1" y2=".4"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-opacity=".16"/></linearGradient></defs>'

    def materials(self, theme):
        return {"plastic": kind(theme["plastic"], 0, .62, painted=True), "trim": kind("#1c1d20", 0, .35, .4), "slab": kind(theme["paper"], 0, .50, .06, painted=True), "grey key": kind("#4a4d52", 0, .5)}

    def forged(self, theme, layout):
        full, (hood, screen) = layout.name == "full", SCREENS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.2))
        s.board("plastic", "noise(q*.8)*.7-.8")
        s.poly(hood, 0, 34, "trim", 26 if full else 22, 9 if full else 5)
        s.poly(screen, 0, 36, "slab", 14, 1)
        for places, r in layout.lamp_groups():
            for x, y in places.values():
                s.key(x, y, 2 * r + 12, 2 * r + 4, "trim", 12, "slab")
        x, y, wide, high = layout.gears
        for at in range(4):
            s.box(x + at * wide + 3, y + 2, wide - 6, high - 4, 0, 16, "grey key", 5, 4)
        for name in ("Odometer", "TripCounter"):
            if name in layout.counters:
                s.drum_window(layout.counters[name][1], "trim", 4)
        if not full:
            x, y, w, h = layout.counters["Clock"][1]
            s.key(x + w / 2, y + h / 2, w + 16, h + 12, "trim", 12, "slab")
        s.over += "".join(self.drawn_ground(theme, layout)) + "".join(self.writing(theme, layout, full))
        return s

    def drawn_ground(self, theme, layout):
        ground = GROUNDS[layout.name]
        line = lambda *places, wide, colour: path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (ground.at(*place) for place in places)), stroke=colour, stroke_width=wide, fill="none")
        for left, top, wide, high in GLASS[layout.name]:
            yield shining(rect(left, top, wide, high, fill=theme["glass"], rx=3)) + rect(left, top, wide, high, fill="url(#glass_light)", rx=3)
        yield ground.slab((-KERB, KERB), 0, 1, fill=theme["road"])
        yield "".join(line((side * x, 0), (side * x, 1), wide=1.4, colour=theme["line"]) for side in (-1, 1) for x in (.50, 1))
        yield line((-1, 1), (1, 1), wide=2.4, colour=theme["line"])
        left, top, wide, high = layout.limit
        yield rect(left + wide / 2 - 2, top + high - 4, 4, GROUNDS[layout.name].horizon[1] - top - high + 4, fill=theme["label"])
        yield "".join(ground.slab((side * KERB - .007, side * KERB + .007), 0, 1, fill=theme["label"]) for side in (-1, 1))
        for lane, count in ((USING, 8), (CHARGING, 8), (CHARGE, 15)):
            yield "".join(ground.slab(lane, *step(at, count), fill=theme["lane"]) for at in range(count))
        for at in range(STEPS):
            yield ground.slab((-.25, .25), *across_the_road(at), fill=theme["filled"], opacity=.16)

    def liquids(self, layout, theme):
        """What is in the blocks: yellow on the outer face, orange on the other one, and ice blue on both while it freezes."""
        for name, scale, colours in (("TemperatureBar", "TemperatureBar", (theme["main"], theme["using"])), ("FrostBar", "TemperatureBar", ("#e3f6ff", "#8fcdf2")), ("TireBar", "TireBar", (theme["main"], theme["using"]))):
            block, (count, _) = BLOCKS[layout.name][scale], LEVELS[scale]
            places, drawn = [None] * COLDEST_STEP if scale == "TemperatureBar" else [], {}
            for step in range(FREEZING_STEPS if name == "FrostBar" else count):
                ends = (step + .06) / count, (step + .97) / count
                box = block.box(*ends)
                places.append((box, f"{name}{step}"))
                drawn[f"{name}{step}"] = block.faces(*ends, colours, box[:2])
            yield name, Bars(places, drawn)

    def beside_the_blocks(self, theme, layout, full):
        """The empty blocks and the ends of each scale, with a red mark where it gets hot or where a tire is dangerously soft."""
        size = 17 if full else 12
        for name, block in BLOCKS[layout.name].items():
            yield block.faces(0, 1, (theme["sky"], theme["glass"])) + block.lid(theme["lid"])
            x = lambda share, away: block.at(0, share)[0] + block.side * away
            for share, text in zip((1, .5, 0), LEVELS[name][1]):
                yield self.write(text, (x(share, size * .7), block.at(0, share)[1] + size * (.32 - .64 * (1 - share))), size, theme["ink"], 600, 90, anchor="end" if block.side < 0 else "start")
            ends = (11 / 12, 1) if block.side < 0 else (0, .15)
            yield path("M" + "L".join(f"{x(share, away):.1f} {block.at(0, share)[1]:.1f}" for share, away in ((ends[0], 3), (ends[1], 3), (ends[1], 6), (ends[0], 6))) + "Z", fill=RED)

    def writing(self, theme, layout, full):
        """The numbers of the scales stand on the ground beside them, smaller towards the horizon."""
        ground, size = GROUNDS[layout.name], 24 if full else 17
        for side, colour, values in ((-1, theme["ink"], (0, 10, 20, 40, 80)), (1, theme["ink"], (0, 25, 50, 75, 100))):
            for at, value in enumerate(values):
                if at == 3:
                    continue  # So near the horizon there is no room, and the last one stands above it.
                last = at == 4
                x, y = ground.at(side * (.74 if last else .425), at / 4)
                yield self.write(value, (x, y - (12 if last else size * .32)), size * (.74 if last else 1 - .09 * at), colour, 600, 84)
        yield from self.beside_the_blocks(theme, layout, full)
        names = {"Speed": "km/h", "PowerCounter": "kW", "Battery": "%", "RangeCounter": "km", "Outside": "\u00b0C", "TireCounter": "bar"} if full else {"Speed": "km/h", "PowerCounter": "kW", "Battery": "%"}
        for name, text in names.items():
            x, y, w, h = layout.counters[name][1]
            yield self.write(text, (x + w + (26 if name == "Speed" else 15) * (1 if full else .85), y + h - 11), (15 if name in ("Outside", "TireCounter") else 17) if full else 14, theme["label"], 600, 100)
        below = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM"} if full else {"TripCounter": "TRIP KM", "Clock": "TIME", "Outside": "OUTSIDE \u00b0C", "RangeCounter": "RANGE KM"}
        for name, text in below.items():
            x, y, w, h = layout.counters[name][1]
            on_plastic = full or name in ("TripCounter", "Clock")
            yield self.label(text, (x + w / 2, y + h + (16 if on_plastic else 11)), "#b9b4ae" if on_plastic else theme["label"], 13)

    def number(self, sign, width, height, theme, face):
        if face == "sign":
            return self.write(sign, (0, height * .03), height * .98, theme["sign_ink"], 600, 86)
        if face in ("drum", "tenth"):
            return type_(sign, (0, 1), height * .76, "#141414" if face == "tenth" else "#ece7db", 600, 100)
        dark = rect(-width / 2, -height / 2, width, height, fill=theme["paper"]) if sign == "N" else ""
        return dark + digit(sign, height * DIGIT, theme["main"], theme["ghost"])

    def warned(self, number, box, colour):
        """Red and blue signs would be lost on the lit glass, so the glass behind them changes its colour instead."""
        return rect(*box, fill="#1d6fb4" if colour == ICE_NUMBERS else "#c8200f") + number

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
        if name in WARNING_PARTS:
            window = lambda **style: rect(-radius, -radius * .74, 2 * radius, radius * 1.48, rx=radius * .14, **style)
            return shining(window(fill=LAMP_COLOURS[name])) + icon(name, (0, 0), radius * 1.3, "#140a06", 3.8) if on else window(fill="none", stroke=theme["lamp_off"], stroke_width=1.4, opacity=.6) + icon(name, (0, 0), radius * 1.2, theme["lamp_off"])
        return super().lamp(name, radius, theme, on)

    def gear(self, letter, width, height, theme, chosen):
        side = min(width, height) * .62
        key = rect(-side / 2, -side / 2, side, side, fill=theme["using"] if chosen else "#2f3236", rx=3)
        return (shining(key) if chosen else key) + self.write(letter, (0, 1), side * .80, "#1a0d04" if chosen else theme["quiet"], 700)

    def bars(self, layout, theme):
        ground, found = GROUNDS[layout.name], {}
        for name, lanes in (("PowerBar", [(CHARGING, at, 8, "filled") for at in reversed(range(8))] + [(USING, at, 8, "using") for at in range(8)]), ("BatteryBar", [(CHARGE, at, 15, "filled") for at in range(15)]), ("LowBatteryBar", [(CHARGE, at, 15, "red") for at in range(3)])):
            places, drawn = [], {}
            for number, (lane, at, count, colour) in enumerate(lanes):
                box = ground.box(lane, *step(at, count))
                places.append((box, f"{name}{number}"))
                drawn[f"{name}{number}"] = shining(ground.slab(lane, *step(at, count), box[:2], fill=RED if colour == "red" else theme[colour]))
            found[name] = Bars(places, drawn)
        found |= dict(self.liquids(layout, theme))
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
        solid = lambda spots, colour: path(camera.outline(spots), fill=colour, stroke=theme["road"], stroke_width=line, stroke_linejoin="round")
        wheel, flank, lamp = RIGHT
        across = [[mirrored([start])[0], start, end, mirrored([end])[0]] for start, end in EDGES]
        car = "".join(wires(spots, theme["main"]) for spots in (wheel, mirrored(wheel))) + "".join(solid(spots, theme["main"]) for spots in across) + "".join(solid(spots, theme["road"]) for spots in (flank, mirrored(flank), lamp, mirrored(lamp)))
        # What opens at the sides and in front stands behind the car, so it ends where the car begins.
        outline = "".join(path(camera.outline(spots), fill="#000", stroke="#000", stroke_width=line) for spots in across + [wheel, mirrored(wheel), flank, mirrored(flank)])
        behind = lambda leaf: f'<mask id="beside" maskUnits="userSpaceOnUse" x="-300" y="-300" width="600" height="600"><rect x="-300" y="-300" width="600" height="600" fill="#fff"/>{outline}</mask><g mask="url(#beside)">{leaf}</g>'
        doors = {f"{side}_{name}": behind("".join(wires(spots if side == "right" else mirrored(spots), RED, glass) for spots, glass in swung_open(*where))) for name, where in DOORS.items() for side in ("left", "right")}
        doors = {name: shining(leaf) for name, leaf in (doors | {"hood": behind(wires(lifted(HOOD, HOOD_OPENS), RED, .9)), "trunk": wires(lifted(TRUNK, TRUNK_OPENS), RED, .9)}).items()}
        marks = [shining(ground.slab((-.25, .25), *across_the_road(at), ahead, fill=theme["filled"])) for at in range(STEPS)]
        box = lambda near, far, wide, middle: (-wide, ground.at(0, far)[1] - middle[1] - 4, 2 * wide, ground.at(0, near)[1] - ground.at(0, far)[1] + 8)
        return Scene(self.shapes(theme), "", car, doors, marks, area=box(.40, .951, ground.at(.27, .40)[0] - ahead[0], ahead), doors_area=(-170, -84, 340, 184) if full else (-120, -62, 240, 137))


if __name__ == "__main__":
    Road().main(*sys.argv[1:])
