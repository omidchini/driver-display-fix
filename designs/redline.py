"""Builds the redline look, after the dashboard of a sports car of 2004, into build/redline/ui: five dials in silver rims, pushed deep behind each other, on carbon above a silver dashboard. Every warning shines in the dial of its value. The display in the middle has the shape of a lens, and at night everything shines green."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BARS, RED, CHARGES, DEGREES, DOORS, FREEZING, HARDEST, MOST_SPEED, POWERS, SOFTEST, SPEEDS, TOO_SOFT, Dial, LitBench, TurnedDial, door_places
from carbon import THREAD, WEAVE
from drawing import circle, placed, rect, shining, ticks
from drawn_look import Layout
from forge import hand, kind, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("redline", {"speed": (52, 75), "panel_speed": (36, 51), "value": (26, 46), "small": (16, 28), "limit": (21, 39), "panel_limit": (20, 33), "panel": (16, 28)},
                between={"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .46)}, fades=True)
ACID, STEPS = "#b6f21c", 7
THEMES = {
    "Day": dict(paper="#0b0c0d", face="#3c3f43", window="#050606", ink="#f2f4f1", label="#aab0b5", digit="#c3f23c", sign_paper="#101113", sign_ink="#ffffff", quiet="#7d8388", lamp_off="#565b60", off="#2b3018", paper_glows=0, shines=False),
    "Night": dict(paper="#08090a", face="#08090a", window="#121c06", ink="#c9f25a", line="#9fd626", label="#8fae45", digit="#c9f25a", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#5f7036", lamp_off="#4d5254", off="#22280f", paper_glows=0, shines=True),
}
# The scales avoid the side that stands behind the next dial, and those on the right run the other way around.
HALF, ASIDE = 100, 66
OUTER, OUTER_ASIDE = 62, 90
# How far the speed turns to each side. The display lies below its scale.
TURN = 112
# An arch parts the face of the large dial from the silver below it: its radius, and how far its middle lies below the hub, in radii of the dial.
ARCH, ARCH_BELOW = 3.16, 3.45
LENS_BELOW, LENS_WIDE = .36, .66


@dataclass
class Board:
    """The small dials as (dial, height), the last ones in front, the large dial with its height, the panel of the lamps as (middle of its upper edge, half width, lowest point, curve),
    the windows in the silver as (left, top, width, height), where the silver begins in the middle with its curve, and half the height of the lens as a share of the large dial."""
    dials: list
    large: Dial
    high: int
    lamps: tuple
    windows: list
    silver: tuple
    lens: float


BOARDS = {
    "full": Board([(TurnedDial((252, 314), 142, DEGREES, 12, OUTER, 22, .70, blue=FREEZING, turned_by=-OUTER_ASIDE), 0), (TurnedDial((1348, 314), 142, BARS, 20, -OUTER, 22, .70, red=TOO_SOFT, turned_by=OUTER_ASIDE), 0),
                   (TurnedDial((468, 290), 176, POWERS, 32, HALF, 27, .69, turned_by=-ASIDE), 26), (TurnedDial((1132, 290), 176, CHARGES, 20, -HALF, 27, .69, red=(0, .15), turned_by=ASIDE), 26)],
                  Dial((800, 258), 224, SPEEDS, 48, sweep=TURN, size=31, written_at=.72), 54, ((800, 434), 528, 594, 4600), [(52, 508, 184, 72), (1364, 508, 184, 72)], (566, 8200), .52),
    "panel": Board([(TurnedDial((98, 348), 82, [POWERS[at] for at in (0, 2, 4, 6, 8)], 16, HALF, 18, .66, turned_by=-ASIDE), 0), (TurnedDial((478, 348), 82, CHARGES, 20, -HALF, 18, .64, red=(0, .15), turned_by=ASIDE), 0)],
                   Dial((288, 176), 148, SPEEDS, 48, sweep=TURN, size=21, written_at=.715), 30, ((288, 438), 274, 508, 4200), [(12, 520, 168, 70), (194, 520, 188, 70), (396, 520, 168, 70)], (524, 2600), .58),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


def lamp_line(name, x):
    """The panel bends down in the middle, and its lamps with it."""
    (middle, _), _, lowest, curve = BOARDS[name].lamps
    return round(lowest - (41 if name == "full" else 31) - (x - middle) ** 2 / curve)


def along_the_line(name, places):
    return {lamp: (x, lamp_line(name, x)) for lamp, x in places}


class Redline(LitBench):
    name, title, fonts, themes, wheels = "redline", "REDLINE", {"Saira": "saira.ttf"}, THEMES, WHEELS
    weight, lamps_reach = 500, 1.5
    dials = f"speed 0 {MOST_SPEED} {2 * TURN} power -80 80 {2 * HALF} battery 0 100 -{2 * HALF} temperature -20 40 {2 * OUTER} tire {SOFTEST} {HARDEST} -{2 * OUTER}"
    limit_to_the_end = True
    front, quiet, mark, behind_chosen = "#f2f4f1", "#a6abaf", ACID, "#00000060"
    sidebar_trim, tile_view = "satin", (560, 30, 480)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 364), "speed"), SpeedLimit=((800, 425), "limit"), PowerCounter=((500, 380), "value"), Battery=((1100, 380), "value"), Outside=((248, 258), "small"), TireCounter=((1352, 258), "small"), Clock=((1240, lamp_line("full", 1240) - 14), "small"), Odometer=((144, 541), "small"), TripCounter=((1456, 541), "small"), RangeCounter=((1228, lamp_line("full", 1240) + 15), "small")),
                  along_the_line("full", [(name, first + at * 49) for first, names in ((474, LOW), (980, HIGH)) for at, name in enumerate(names)]), 20, {"left": (604, 64), "right": (996, 64)}, 17, (761, 403, 78, 44), (700, 519, 50, 66), ((800, 258), 100), (360, lamp_line("full", 360) + 1),
                  {"SpeedNeedle": ((800, 258), -TURN), "PowerNeedle": ((468, 290), -HALF - ASIDE), "BatteryNeedle": ((1132, 290), HALF + ASIDE), "TemperatureNeedle": ((252, 314), -OUTER - OUTER_ASIDE), "TireNeedle": ((1348, 314), OUTER + OUTER_ASIDE)},
                  warnings={"snow": (248, 374), "cup": (520, 256), "battery": (1080, 256), "tire": (1352, 374)}, warning_radius=19)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 245), "panel_speed"), SpeedLimit=((288, 290), "panel_limit"), PowerCounter=((130, 382), "panel"), Battery=((446, 382), "panel"), Clock=((288, 366), "panel"), TripCounter=((480, 548), "panel"), RangeCounter=((277, 396), "panel"), TireCounter=((54, 42), "panel"), Outside=((522, 42), "panel")),
                   along_the_line("panel", [(name, 288 + side * (32 + at * 62)) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)]), 18, {"left": (62, 168), "right": (514, 168)}, 17, (251, 272, 74, 36), (204, 522, 42, 66), ((288, 176), 66), (96, 556),
                   {"SpeedNeedle": ((288, 176), -TURN), "PowerNeedle": ((98, 348), -HALF - ASIDE), "BatteryNeedle": ((478, 348), HALF + ASIDE)},
                   warnings={"tire": (54, 98), "snow": (522, 98), "cup": (138, 334), "battery": (438, 334)}, warning_radius=15)

    def materials(self, theme):
        return {"carbon": kind("#1d1e20", .55, .34, .55, more=WEAVE), "titan": kind("#b9bdc1", 1, .30, grain=2, amount=.05), "silver": kind("#c0c4c8", 1, .36, grain=2, amount=.04), "lip": kind("#d5d8da", 1, .16),
                "soft": kind("#16171a", 0, .5, .2), "pit": kind("#08090a", 0, .6, .05)}

    def forged(self, theme, layout):
        full, board = layout.name == "full", BOARDS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.6, 1.25))
        s.board("carbon", f"(mod(floor(q.x/{THREAD})+floor(q.y/{THREAD}),4.)<1.5?.12:0.)")
        self.dashboard(s, layout, board)
        for dial, high in board.dials:
            s.sink(dial, theme, self.write, "titan", dial.radius * .12, 26, 14, high)
            self.lip(s, dial, high + 25)
            self.dull_wall(s, dial, high + 24)
        self.large_dial(s, theme, board.large, board.high, board.lens)
        for name in ("PowerCounter", "Battery"):
            x, y, wide, tall = layout.counters[name][1]
            s.print(rect(x - 7, y - 2, wide + 14, tall + 4, fill=theme["window"], rx=tall * .28), shines=theme["shines"])
        s.over += "".join(self.labels(layout, theme, full))
        return s

    def lip(self, s, dial, z):
        s.add(f"torus(vec3(q-{v2(*dial.at)},p.z-{z}.),{dial.radius * 1.10:.1f},{3.2 if dial.radius > 100 else 2.4})", "lip")

    def dull_wall(self, s, dial, high):
        """Around the face, where polished metal would mirror the shining scale as a broken line."""
        s.ring(*dial.at, dial.radius - 2, dial.radius + 4, high - 54, high, "pit", 1)

    def dashboard(self, s, layout, board):
        """The silver, the curved panel of the lamps in front of it, the windows, and a small pod for each turn signal."""
        begins, bend = board.silver
        ((middle, top), half, lowest, curve), across = board.lamps, f"(q.x-{layout.size[0] // 2}.)*(q.x-{layout.size[0] // 2}.)"
        s.code.append(f"h=U(h,vec2(ext({begins}.-{across}/{bend}.-q.y,p.z,-10.,20.,16.)*.7,{s.of('silver')}.));")
        panel = f"smax(box(q-vec2({middle}.,{top + 86}.),vec2({half}.,86.),{44 if layout.name == 'full' else 26}.),q.y-({lowest}.-{across}/{curve}.),40.)"
        s.parts.append(("lamps", "box", (middle - half, top, 2 * half, lowest - top)))
        for smaller, high, name in ((0, 24, "soft"), (6, 25, "cell")):
            s.code.append(f"h=U(h,vec2(ext({panel}+{smaller}.,p.z,-10.,{high}.,{4 if name == 'soft' else 1}.)*.7,{s.of(name)}.));")
        for x, y, wide, tall in board.windows:
            s.parts.append((f"window at {x}", "box", (x, y, wide, tall)))
            s.box(x, y, wide, tall, 0, 28, "titan", 18, 5)
            s.box(x + 7, y + 7, wide - 14, tall - 14, 0, 29, "cell", 12, 1)
        for x, y in layout.turns.values():
            s.parts.append((f"pod at {x}", "circle", (x, y, 30)))
            s.disc(x, y, 30, -10, 44, "soft", 7)
            s.ring(x, y, 22, 25, 40, 47, "titan", 1.2)
            s.disc(x, y, 22, 0, 45, "pit", .5)

    def large_dial(self, s, theme, dial, z, lens_high):
        """The face with the scale ends at an arch. Below it lies silver, and in that a dark display with the shape of a lens."""
        (x, y), r = dial.at, dial.radius
        k, hub = r / 224, v2(x, y)
        s.code.append(f"h.x=max(h.x,-ext(disc(q-{hub},{r}.),p.z,{z - 14}.,200.,.5));")
        s.holes.append((x, y, r))
        s.parts.append(("large dial", "circle", (x, y, r * 1.12)))
        s.ring(x, y, r - 1, r * 1.13, z - 30, z + 26, "titan", 11 * k)
        self.lip(s, dial, z + 24)
        self.dull_wall(s, dial, z + 24)
        s.disc(x, y, r, z - 30, z - 12, "silver", .5)
        arch, deep, across, tall, down = ARCH * r, y + ARCH_BELOW * r, LENS_WIDE * r, lens_high * r, y + LENS_BELOW * r
        from_the_arch = f"length(q-vec2({x}.,{deep:.1f}))"
        face = f"smax(length(q-{hub})-{r * .965:.1f},{arch:.1f}-{from_the_arch},{6 * k:.1f})"
        lens = f"smax((length((q-vec2({x}.,{down:.1f}))/vec2({across:.1f},{tall:.1f}))-1.)*{tall:.1f},{from_the_arch}-{arch - 12 * k:.1f},{9 * k:.1f})"
        for shape, high, soft, name in ((face, 9, 1.5, "paper"), (f"{lens}-{5 * k:.1f}", 7, 3, "titan"), (lens, 6, 1, "cell")):
            s.code.append(f"h=U(h,vec2(ext({shape},p.z,{z - 34}.,{z - high}.,{soft:.1f})*.7,{s.of(name)}.));")
        s.print(circle(x, y, r, fill=theme["face"]))
        if theme["shines"]:
            s.print(f'<clipPath id="arch"><circle cx="{x}" cy="{deep:.1f}" r="{arch - 15 * k:.1f}"/></clipPath><ellipse clip-path="url(#arch)" cx="{x}" cy="{down:.1f}" rx="{across - 3 * k:.1f}" ry="{tall - 3 * k:.1f}" fill="{theme["window"]}"/>', shines=True)
        line = theme.get("line", theme["ink"])
        s.print(ticks(dial.at, r * .945, r * .88, [dial.angle(at / dial.minor) for at in range(dial.minor + 1)], max(1.6, 2.4 * k), line) + ticks(dial.at, r * .945, r * .845, [dial.angle(share) for share, _ in dial.marks], 4.6 * k, line)
                + "".join(self.write(text, point(dial.at, r * dial.written_at, dial.angle(share)), dial.size, theme["ink"]) for share, text in dial.marks), shines=True)

    def labels(self, layout, theme, full):
        """What every number means stands below it, or beside the speed."""
        names = {"PowerCounter": "kW", "Battery": "%", "Outside": "\u00b0C", "Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "TireCounter": "bar"}
        for name in names.keys() & layout.counters.keys():
            x, y, wide, tall = layout.counters[name][1]
            yield self.write(names[name], (x + wide / 2, y + tall + (14 if full and name in ("PowerCounter", "Battery") else 9)), 13, theme["label"], 600, 100)
        x, y, wide, tall = layout.counters["Speed"][1]
        yield self.write("km/h", (x + wide + (22 if full else 15), y + tall * .52), 16 if full else 11, theme["label"], 600, 100)
        x, y, wide, tall = layout.counters["RangeCounter"][1]
        yield self.write("km", (x + wide + 14, y + tall * .58), 15, theme["label"], 600, 100)

    def lamp(self, name, radius, theme, on):
        """The signs stand on faint round discs, as in the original."""
        sign = super().lamp(name, radius, theme, on)
        return sign if name in ("left", "right") else circle(0, 0, radius * .95, fill="#ffffff", opacity=.10 if on else .07) + sign

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, 2), height * (.60 if chosen else .46), ACID if chosen else theme["quiet"], 600)
        return shining(drawn) if chosen else drawn

    def number(self, sign, width, height, theme, face):
        """The speed fills its place, because the limit stands right below it, and so does the limit beside the phone."""
        larger = 1.17 if width in (self.wheels.sizes[name][0] for name in ("speed", "panel_speed", "panel_limit")) else 1
        return placed(super().number(sign, width, height, theme, face), 0, 0, larger)

    def hands(self, layout, theme):
        light, night, name, board = self.light(theme), theme["shines"], layout.name, BOARDS[layout.name]
        acid = lambda part, length, wide, hub, tail=.16: hand(f"redline-{name}-{part}-{night}", length, wide, hub, light, ACID, "satin", .75 if night else .12, tail, .35)
        speed, radius = board.large.radius, {dial.at: dial.radius for dial, _ in board.dials}
        found = {"SpeedNeedle": acid("speed", speed * .89, speed * .048, speed * .11)}
        for part in ("Power", "Battery", "Temperature", "Tire"):
            if f"{part}Needle" in layout.needles:
                r = radius[layout.needles[f"{part}Needle"][0]]
                found[f"{part}Needle"] = acid(f"{round(r)}", r * .87, r * .05, r * .12)
        return found

    def limit(self, width, height, theme, known):
        """A red frame around the number, below the speed."""
        frame = rect(3 - width / 2, 3 - height / 2, width - 6, height - 6, fill=theme["window"], stroke=RED if known else theme["off"], stroke_width=2.6, rx=6)
        return shining(frame) if known and theme["shines"] else frame

    def bars(self, layout, theme):
        dial = BOARDS[layout.name].large
        k = dial.radius / 224
        return {"LimitLine": self.red_scale(dial, (.945, .88), .845, (max(1.6, 2.4 * k), 4.6 * k), "#ff3a28")}

    def scene_for(self, layout, theme):
        """The distance is a row of rising bars beside the speed, and the doors are letters in the panel of the lamps, or in a window."""
        full, unit = layout.name == "full", layout.window[1] / 100
        k = BOARDS[layout.name].large.radius / 224 / unit
        bar = lambda at, colour: rect(*(round(value * k, 1) for value in (-137 + at * 7, 108 - at * 3.2, 5, 9 + at * 3.2)), fill=colour, rx=round(1.4 * k, 1))
        places = door_places(*((38, 29) if full else (68, 44)))
        sign = lambda name, colour: self.write(DOORS[name], places[name], 21 if full else 33, colour, 700)
        return Scene(self.shapes(theme), "".join(bar(at, theme["off"]) for at in range(STEPS)), "".join(sign(name, theme["quiet"]) for name in places), {name: self.alarm(DOORS[name], places[name], (36, 27) if full else (64, 41)) for name in places},
                     [shining(bar(at, ACID)) for at in range(STEPS)], area=tuple(round(value * k) for value in (-140, 84, 58, 38)), doors_area=(-58, -30, 116, 60) if full else (-106, -46, 212, 92))


if __name__ == "__main__":
    Redline().main(*sys.argv[1:])
