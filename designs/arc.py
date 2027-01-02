"""Builds the orange arc look, after the digital dashboard of a roadster of 1999, into build/arc/ui from the maker's own screens.

Usage: python designs/arc.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BOTH_SIDES, STUDIO, LitBench
from drawing import MOST_SPEED, circle, kilowatts_at, path, placed, rect, shining
from drawn_look import Bars, Layout
from forge import brighter, kind
from round_window import Scene
from segments import DIGIT, DOOR_SIGNS, digit, dots
from too_fast import LIMIT_LINES

THEMES = {
    "Day": dict(shines=False, amber="#ffa030", orange="#ff6a1a", green="#45c46a", field="#22150e", red="#ff3a22", ink="#f4f4f2", quiet="#b9bcc0", lamp_off="#43474b", key="#9a9ea2", paper="#0a0b0c"),
    "Night": dict(shines=True, amber="#e88c28", orange="#e05c16", green="#37a557", field="#1a0f0a", red="#ec3320", ink="#c9c9c6", quiet="#85888c", lamp_off="#2e3134", key="#5c6063", paper="#0a0b0c"),
}
ROOM = 6  # Around what shines, for its light.
STEPS, CELLS, CHARGING = 48, 15, 16
COLUMNS = 2 * STEPS
WARM = 40  # So many columns from amber to orange.
WHEELS = Wheels("arc", {"speed": (68, 112), "panel_speed": (44, 74), "value": (17, 28), "panel_value": (16, 27), "limit": (20, 33), "panel_limit": (19, 32)}, {},
                {"Clock": (2, "colon", .36), "Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36), "TireCounter": (1, "dot", .36)}, fades=True)


@dataclass
class Sweep:
    """The speed along an ellipse: its middle, the two radii of its outer and of its inner edge, the size of its numbers, and where it begins and how far it turns in degrees, from the left, and how many km/h lie between two numbers."""
    middle: tuple
    outer: tuple
    inner: tuple
    size: int
    begins: int
    turns: int
    every: int

    def angle(self, share):
        return math.radians(self.begins + self.turns * share)

    def at(self, share, out):
        """out is 0 on the inner edge and 1 on the outer one."""
        angle, (x, y) = self.angle(share), self.middle
        across, up = (near + (far - near) * out for near, far in zip(self.inner, self.outer))
        return x - across * math.cos(angle), y - up * math.sin(angle)

    def line(self, first, last, out):
        parts = max(1, round((last - first) * COLUMNS / 2))
        return [self.at(first + (last - first) * part / parts, out) for part in range(parts + 1)]

    def piece(self, first, last, low, high, **look):
        return path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in self.line(first, last, high) + self.line(first, last, low)[::-1]) + "Z", **look)

    def columns(self, number, colours):
        """The two columns of light that make one step."""
        return "".join(self.piece((column + .14) / COLUMNS, (column + .80) / COLUMNS, 0, 1, fill=colours(column)) for column in (2 * number, 2 * number + 1))

    def scale(self, write, first, last, colour):
        """The line below the light, short marks every 10 km/h, and broad ones with the numbers."""
        broad = self.every * STEPS // MOST_SPEED
        drawn = path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in self.line(first / STEPS, last / STEPS, -.07)), fill="none", stroke=colour, stroke_width=self.size * .12)
        for step in range(first + first % 2, last + 1, 2):
            (x, y), (far_x, far_y) = (self.at(step / STEPS, out) for out in (-.07, -.14 if step % broad else -.24))
            drawn += path(f"M{x:.1f} {y:.1f}L{far_x:.1f} {far_y:.1f}", stroke=colour, stroke_width=self.size * (.26 if step % broad else .38))
            if not step % broad:
                speed = step * MOST_SPEED // STEPS
                x, y = self.at(step / STEPS, -.54)
                drawn += write(speed, (x + math.cos(self.angle(step / STEPS)) * .22 * self.size * (len(str(speed)) - 1), y), self.size, colour)
        return drawn

    def box(self, first, last, low=0, room=ROOM):
        corners = self.line(first, last, 1) + self.line(first, last, low)
        return whole_box(corners, room)


@dataclass
class Fan:
    """A small half circle of light: its middle, and the radii of its two edges."""
    middle: tuple
    near: int
    far: int

    def at(self, share, radius):
        angle = math.radians(180 * share)
        return self.middle[0] - radius * math.cos(angle), self.middle[1] - radius * math.sin(angle)

    def corners(self, first, last):
        return [self.at(share, radius) for share, radius in ((first, self.far), ((first + last) / 2, self.far), (last, self.far), (last, self.near), ((first + last) / 2, self.near), (first, self.near))]

    def frame(self, colour, ends):
        """A thin half circle inside the light, with a thick mark at each end in its colour."""
        (x, y), r = self.middle, self.near - 6
        wide = self.far - self.near
        drawn = path(f"M{x - r} {y}A{r} {r} 0 0 1 {x + r} {y}", fill="none", stroke=colour, stroke_width=2) + rect(x - 1.5, y - r - 5, 3, 7, fill=colour)
        return drawn + "".join(rect(left, y - 1, wide + 6, 4, fill=end) for left, end in zip((x - self.far, x + r), ends))

    def cell(self, first, last, before, after, colour):
        """Between two shares, with a gap in degrees at each end."""
        corners = self.corners(first + before / 180, last - after / 180)
        return path("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z", fill=colour)

    def box(self, first, last):
        return whole_box(self.corners(first, last), ROOM)

    def power(self, step):
        """Where a step of the power lies: 16 on the way to zero, 32 above it, two of them in each cell."""
        if step < CHARGING:
            return step / 32, (step + 1) / 32, 1, 1
        above = step - CHARGING
        return .5 + above / 64, .5 + (above + 1) / 64, 0 if above % 2 else 1, 1 if above % 2 else 0


def whole_box(corners, room):
    left, top = (math.floor(min(corner[side] for corner in corners)) - room for side in (0, 1))
    return left, top, *(math.ceil(max(corner[side] for corner in corners)) + room - start for side, start in ((0, left), (1, top)))


@dataclass
class Cluster:
    """What one form has: the dome of dark glass as (middle, radii), the speed, the power, the battery, the box of the foot, the dark windows in it, the radii of its keys,
    how wide and how high the ladder of the distance is, and the words as (text, at, size)."""
    dome: tuple
    speed: Sweep
    power: Fan
    battery: Fan
    foot: tuple
    dark: list
    keys: tuple
    ladder: tuple
    words: list


LAMPS = "low", "side", "high", "fog", "snow", "battery", "tire", "cup", "wheel", "hold", "belt", "brake"
WARNINGS = "snow", "battery", "tire", "cup"


def row_of_lamps(middle, y, step):
    """All of them in one window, with the warnings in its middle, as (lamps, warnings)."""
    found = {name: (round(middle + (at - 5.5) * step), y) for at, name in enumerate(LAMPS)}
    return {name: at for name, at in found.items() if name not in WARNINGS}, {name: found[name] for name in WARNINGS}


CLUSTERS = {
    # The speed climbs from the lower left to the upper right, and the two small scales stand below its end.
    "full": Cluster(((800, 486), (776, 470)), Sweep((880, 468), (820, 398), (744, 334), 27, 7, 106, 20), Fan((1274, 318), 74, 102), Fan((1424, 458), 74, 102), (24, 486, 1552, 104), [(330, 502, 940, 62)], (18, 23), (13, 62),
                    [("km/h", (960, 328), 18), ("\u00b0C", (692, 401), 15), ("km", (984, 401), 15), ("km", (751, 441), 15), ("bar", (834, 441), 15), ("trip", (981, 441), 14)]),
    "panel": Cluster(((288, 436), (278, 424)), Sweep((312, 420), (292, 374), (252, 328), 19, 6, 106, 40), Fan((444, 264), 50, 68), Fan((472, 378), 50, 68), (8, 438, 560, 154), [(16, 445, 544, 42), (24, 493, 528, 38)], (15, 18), (10, 56),
                     [("km/h", (332, 292), 13), ("\u00b0C", (111, 468), 13), ("km", (243, 468), 13), ("bar", (363, 468), 13), ("trip", (519, 468), 12)]),
}


class Arc(LitBench):
    name, title, fonts, themes, wheels = "arc", "ORANGE ARC", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials, lamps_reach, limit_to_the_speed, speed_ink = "", 1.25, True, "amber"
    front, quiet, mark, behind_chosen, sidebar_board = "#ffb02e", "#b9bcc0", "#ff7a1c", "#ffb02e1f", "hide"
    sidebar_trim, tile_view = "foot", (250, 60, 1100)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 276), "speed"), SpeedLimit=((620, 292), "limit"), PowerCounter=((1274, 282), "value"), Battery=((1424, 422), "value"), Outside=((652, 396), "value"), Clock=((800, 396), "value"), RangeCounter=((942, 396), "value"),
                                              Odometer=((672, 440), "value"), TireCounter=((797, 440), "value"), TripCounter=((914, 440), "value")),
                  row_of_lamps(800, 533, 72)[0], 23, {"left": (506, 417), "right": (1094, 417)}, 24, (576, 248, 88, 88), (1318, 511, 62, 46), ((1046, 290), 100), (160, 534), warnings=row_of_lamps(800, 533, 72)[1], warning_radius=25)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((262, 240), "panel_speed"), SpeedLimit=((210, 342), "panel_limit"), Clock=((262, 412), "panel_value"), PowerCounter=((444, 237), "panel_value"), Battery=((472, 351), "panel_value"), Outside=((75, 466), "panel_value"), RangeCounter=((206, 466), "panel_value"),
                                                 TireCounter=((330, 466), "panel_value"), TripCounter=((461, 466), "panel_value")),
                   row_of_lamps(288, 512, 42)[0], 14, {"left": (40, 40), "right": (536, 40)}, 20, (172, 304, 76, 76), (332, 543, 58, 38), ((322, 342), 100), (133, 562), warnings=row_of_lamps(288, 512, 42)[1])

    def light(self, theme):
        return brighter(STUDIO | BOTH_SIDES | dict(eye="900."), .55) if not theme["shines"] else super().light(theme)

    def materials(self, theme):
        return {"hide": kind("#26282b", 0, .60, .10), "smoke": kind("#0a0b0c", 0, .20, .7, painted=True), "foot": kind("#3a3c42", 0, .42, .2), "key": kind("#191b1d", 0, .40, .3)}

    def key_places(self, layout):
        """The round keys of the doors, and those of the gears."""
        (x, y), step = layout.doors, self.key_step(layout)
        left, top, width, height = layout.gears
        return [(x + (at - 2.5) * step, y) for at in range(6)], [(left + (at + .5) * width, top + height / 2) for at in range(4)]

    def key_step(self, layout):
        return 44 if layout is self.full else 42

    def forged(self, theme, layout):
        cluster = CLUSTERS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.15, 1.1))
        s.board("hide", "noise(q*.6)*.5")
        (x, y), (across, up) = cluster.dome
        dome = f"max(length((q-vec2({x:.1f},{y:.1f}))/vec2({across:.1f},{up:.1f}))-1.,(q.y-{y:.1f})/{up:.1f})*{up:.1f}"
        rim = across / 78
        s.code.append(f"h=U(h,vec2(ext({dome}-{rim:.1f},p.z,-10.,16.,{rim * .9:.1f})*.55,{s.of('foot')}.)); h=U(h,vec2(ext({dome},p.z,-10.,17.,1.)*.55,{s.of('smoke')}.));")
        s.box(*cluster.foot, -6, 24, "foot", 46 if layout is self.full else 20, 9 if layout is self.full else 6)
        for left, top, width, height in cluster.dark:
            s.box(left, top, width, height, 0, 25, "smoke", min(height / 2 - 1, 30), 1)
        for places, radius in zip(self.key_places(layout), cluster.keys):
            for at in places:
                s.disc(*at, radius, 10, 32, "key", 5)
        s.over += self.behind_the_glass(theme, layout, cluster)
        return s

    def words(self, text, at, size, colour, **more):
        return self.write(text, at, size, colour, 600, 118, **more)

    def warmth(self, theme):
        """From amber to orange, as the light of the first columns changes."""
        ends = [[int(theme[name][at:at + 2], 16) for at in (1, 3, 5)] for name in ("amber", "orange")]
        return lambda column: "#" + "".join(f"{round(first + (last - first) * min(1, column / WARM)):02x}" for first, last in zip(*ends))

    def behind_the_glass(self, theme, layout, cluster):
        sweep, size = cluster.speed, 15 if layout is self.full else 12
        drawn = "".join(sweep.columns(number, lambda _: theme["field"]) for number in range(STEPS)) + sweep.scale(self.words, 0, STEPS, theme["ink"])
        for fan, ends, signs in ((cluster.power, (theme["ink"], theme["ink"]), (kilowatts_at(80), "KW", kilowatts_at(80))), (cluster.battery, (theme["red"], theme["ink"]), ("E", "%", "F"))):
            drawn += "".join(fan.cell(at / CELLS / 2, (at + 1) / CELLS / 2, 0, 0, theme["field"]) for at in range(2 * CELLS)) + fan.frame(theme["ink"], ends)
            drawn += "".join(self.words(text, (fan.middle[0] + side * (fan.near - 11 - size * .62 * len(str(text)) ** .5), fan.middle[1] - size * .25), size * (1 if side else .9), theme["ink" if side else "quiet"]) for side, text in zip((-1, 0, 1), signs))
        doors, _ = self.key_places(layout)
        drawn += "".join(self.door_sign(sign, at, layout, theme["key"]) for at, sign in zip(doors, DOOR_SIGNS.values()))
        return drawn + "".join(self.words(text, at, size, theme["amber"]) for text, at, size in cluster.words)

    def door_sign(self, sign, at, layout, colour):
        return self.write(sign, at, 19 if layout is self.full else 16, colour, 700, 92)

    def number(self, sign, width, height, theme, face):
        return digit(sign, height * DIGIT, theme["amber"], .07, glows=height > 40)

    def between(self, sign, kind_, width, height, theme):
        return dots(sign, height * DIGIT, theme["amber"])

    def limit(self, width, height, theme, known):
        ring = circle(0, 0, width * .43, fill="#0a0b0c", stroke=theme["red"] if known else theme["lamp_off"], stroke_width=width * .085)
        return shining(ring) if known else ring

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 1), height * .58, theme["amber"] if chosen else theme["key"], 700, 104)
        return shining(drawn) if chosen else drawn

    def bars(self, layout, theme):
        cluster = CLUSTERS[layout.name]
        sweep, warmth = cluster.speed, self.warmth(theme)
        shown = lambda drawn, box: placed(drawn, -box[0], -box[1])
        speeds = {f"speed_{number}": (sweep.box(number / STEPS, (number + 1) / STEPS), sweep.columns(number, warmth)) for number in range(STEPS)}
        limits = {}
        for value in LIMIT_LINES:
            first = value // 5
            last = STEPS if value == max(LIMIT_LINES) else first + 1
            drawn = shining("".join(sweep.columns(number, lambda _: theme["red"]) for number in range(first, last)) + sweep.piece(first / STEPS, last / STEPS, -.13, -.03, fill=theme["red"]))
            limits[f"limit_{value}"] = sweep.box(first / STEPS, last / STEPS, -.13), drawn
        power = {f"power_{step}": (cluster.power.box(*cluster.power.power(step)[:2]), cluster.power.cell(*cluster.power.power(step), theme["orange" if step >= CHARGING else "green"])) for step in range(STEPS)}
        cells = lambda name, colour, count: {f"{name}_{at}": (cluster.battery.box(at / CELLS, (at + 1) / CELLS), "".join(cluster.battery.cell((at + half / 2) / CELLS, (at + (half + 1) / 2) / CELLS, 1, 1, theme[colour]) for half in (0, 1))) for at in range(count)}
        made = lambda parts, lit=True: Bars([(box, name) for name, (box, _) in parts.items()], {name: shown(shining(drawn) if lit else drawn, box) for name, (box, drawn) in parts.items()})
        return {"SpeedBar": made(speeds), "LimitLine": made(limits, False), "PowerStep": made(power), "BatteryBar": made(cells("cell", "amber", CELLS)), "LowBatteryBar": made(cells("low_cell", "red", 3))}

    def scene_for(self, layout, theme):
        """The distance climbs a small ladder, and the letter of an open door lights up on its key."""
        half, high = CLUSTERS[layout.name].ladder
        step, radius = high / 7, CLUSTERS[layout.name].keys[0]
        rung = lambda at, colour: rect(-half, round(high / 2 - (at + 1) * step + 1.2, 1), 2 * half, round(step - 2.4, 1), fill=colour, rx=1)
        across = self.key_step(layout)
        doors = {name: shining(circle((at - 2.5) * across, 0, radius - 1, fill=theme["red"])) + self.door_sign(sign, ((at - 2.5) * across, 0), layout, "#ffffff") for at, (name, sign) in enumerate(DOOR_SIGNS.items())}
        whole = 3 * across
        return Scene(self.shapes(theme), "".join(rung(at, theme["field"]) for at in range(7)), "", doors, [shining(rung(at, theme["amber"])) for at in range(7)],
                     area=(-half - 5, -high / 2 - 4, 2 * half + 10, high + 8), doors_area=(-whole, -radius - 4, 2 * whole, 2 * radius + 8))


if __name__ == "__main__":
    Arc().main(*sys.argv[1:])
