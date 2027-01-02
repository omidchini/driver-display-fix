"""Builds the rose gold look, after racing cars of the 1960s and the jewellery of their time, into build/rosegold/ui: knurled tubes of rose gold on quilted leather, ivory dials with a ring of engraved diamonds, and the gears as balls on a rod."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, FREEZING, HOURS, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, door_places
from drawing import circle, path, placed, rect, shining
from drawn_look import Layout
from forge import hand, kind, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("rosegold", {"speed": (41, 62), "panel_speed": (33, 50), "value": (25, 39), "small": (21, 34), "limit": (18, 34), "panel": (18, 29), "panel_small": (15, 24)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "TireCounter": (1, "dot", .42)})
STEPS, QUILT = 7, 100
GLOW = "#ffb27d"
NEEDLE = "#a8432a", "#ff6a3a"
ROSE_SATIN = kind("#dc9473", 1, .30, grain=2, amount=.10)
THEMES = {
    "Day": dict(paper="#efe3cd", ink="#3a1e14", heart="#2a1611", on_heart="#f0c3a6", cut=("#f3bd9c", "#b4684a"), hot="#b8140a", scale="#a8442e", label="#ffe2cf", digit="#3a1e14", digit_tenth="#8a1d10", drum="#efe3cd", drum_tenth="#f8f0e0", sign_paper="#f8f0e0", sign_ink="#2a130a", quiet="#9a7462", lamp_off="#6d564c", off="#4a2a20",
                hide="#5c2010", stitch="#d0946c", paper_glows=0, shines=False),
    "Night": dict(paper="#e6c396", ink="#2a130a", heart="#1c0e0a", on_heart="#e9b598", cut=("#d9a080", "#8a4c34"), hot="#b01208", scale="#96361f", label="#e9b598", digit="#2a130a", digit_tenth="#8a1d10", drum="#dcb98c", drum_tenth="#ead0aa", sign_paper="#ead0aa", sign_ink="#2a130a", quiet="#927060", lamp_off="#66504a", off="#3c221a",
                  hide="#5c200e", stitch="#a8704e", paper_glows=.46, shines=True),
}
# How far the collar of a dial reaches, and the dark disc in its middle, as shares of the radius.
COLLAR, HEART = 1.17, .50


@dataclass
class Tubes:
    """The tubes with the large one first, and the bars of black lacquer below them as (left, top, width, height)."""
    dials: list
    bars: list


BOARDS = {
    "full": Tubes([Dial((800, 222), 180, SPEEDS, 48, size=27, written_at=.745), Dial((422, 222), 130, POWERS, 32, size=23, written_at=.73), Dial((1178, 222), 130, CHARGES, 20, size=23, written_at=.73, red=(0, .25)),
                   Dial((146, 222), 88, HOURS, 60, sweep=180, size=17, written_at=.755), Dial((1454, 222), 88, DEGREES, 12, size=18, written_at=.73, blue=FREEZING)], [(40, 490, 322, 92), (442, 490, 716, 92), (1238, 490, 322, 92)]),
    "panel": Tubes([Dial((288, 160), 134, SPEEDS, 48, size=20, written_at=.745), Dial((90, 348), 73, [POWERS[at] for at in (0, 2, 4, 6, 8)], 16, size=15, written_at=.735), Dial((486, 348), 73, CHARGES, 20, size=15, written_at=.735, red=(0, .25))],
                   [(18, 444, 540, 54), (8, 510, 174, 82), (194, 510, 188, 82), (394, 510, 174, 82)]),
}
DIAMOND = "M0 -13l9.5 13l-9.5 13l-9.5 -13Z"
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


class RoseGold(Bench):
    name, title, fonts, themes, wheels = "rosegold", "ROSE GOLD", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, label_size, limit_to_the_end = "Josefin", 700, 13, True
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 battery 0 100 260 temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#f6d9c6", "#e0ab8c", "#ffb27d", "#00000058"
    sidebar_trim, tile_view = "thread", (560, 20, 480)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 278), "speed"), SpeedLimit=((800, 372), "limit"), PowerCounter=((422, 274), "value"), Battery=((1178, 274), "value"), Odometer=((584, 450), "small"), RangeCounter=((1016, 450), "small"), TireCounter=((288, 544), "small"), TripCounter=((1320, 544), "panel")),
                  {name: (first + at * 46, 536) for first, names in ((484, LOW), (978, HIGH)) for at, name in enumerate(names)}, 19, {"left": (402, 536), "right": (1198, 536)}, 23, (759, 331, 82, 82), (680, 500, 60, 72), ((1454, 536), 76), (142, 536),
                  {**dict.fromkeys(("SpeedNeedle", ), ((800, 222), -130)), "PowerNeedle": ((422, 222), -130), "BatteryNeedle": ((1178, 222), -130), "TemperatureNeedle": ((1454, 222), -130), "HourHand": ((146, 222), 0), "MinuteHand": ((146, 222), 0)},
                  warnings={"cup": (350, 436), "tire": (404, 436), "battery": (1196, 436), "snow": (1250, 436)}, warning_radius=19)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 201), "panel_speed"), SpeedLimit=((288, 272), "limit"), PowerCounter=((90, 396), "panel_small"), Battery=((486, 396), "panel_small"), TripCounter=((288, 394), "panel"), RangeCounter=((54, 40), "panel"), Outside=((522, 40), "panel")),
                   {name: (288 + side * (32 + at * 64), 471) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 18, {"left": (54, 138), "right": (522, 138)}, 23, (248, 232, 80, 80), (208, 518, 40, 66), ((481, 551), 72), (95, 551),
                   {**dict.fromkeys(("SpeedNeedle", ), ((288, 160), -130)), "PowerNeedle": ((90, 348), -130), "BatteryNeedle": ((486, 348), -130)},
                   warnings={"cup": (30, 208), "tire": (78, 208), "battery": (498, 208), "snow": (546, 208)}, warning_radius=17)

    def materials(self, theme):
        return {"hide": kind(theme["hide"], 0, .50, .18, painted=True, more="m.colour*=.75+.5*cloud(p.xy*.03);"), "rose": kind("#e39a78", 1, .13), "rose satin": ROSE_SATIN, "heart": kind(theme["heart"], .6, .34, painted=True), "thread": kind("#d99a74", 0, .7), "ball": kind("#c9502c", 0, .05, 1)}

    def forged(self, theme, layout):
        full, board = layout.name == "full", BOARDS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.55, 1.25))
        s.board("hide", "(4.*sqrt(abs(sin((q.x+q.y)*.0314159)*sin((q.x-q.y)*.0314159))+.05)+noise(q*.6)*.4-4.8)")
        names = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "TireCounter": "TIRES BAR", "Outside": "OUTSIDE \u00b0C"}
        written = []
        for name in names.keys() & layout.counters.keys():
            x, y, w, h = layout.counters[name][1]
            written.append((names[name], (x + w / 2, y - 13 if full or name == "TripCounter" else y + h + 15)))
        self.stitches(s, theme, *layout.size, [at for _, at in written])
        for at, dial in enumerate(board.dials):
            self.tube(s, theme, dial)
            title = ("KM / H", "KW", "%", "", "\u00b0C" if full else "")[at]
            if title:
                s.print(self.write(title, (dial.at[0], dial.at[1] + dial.radius * (.30 if at == 4 else -.30 if not at else -.25)), (16 if not at else 13) if full else 12, theme["on_heart"]), shines=theme["shines"])
        for x, y, wide, high in board.bars:
            s.parts.append((f"bar at {x}", "box", (x, y, wide, high)))
            s.box(x, y, wide, high, 0, 20, "rose", high / 2 - 1, 9 if high > 60 else 6)
            edge = 9 if high > 60 else 7
            s.box(x + edge, y + edge, wide - 2 * edge, high - 2 * edge, 0, 21, "cell", high / 2 - edge - 1, 1)
        in_bars = ("TireCounter", "TripCounter") if full else ()
        self.counter_windows(s, layout, "rose", 3 if full else 2.4, lambda name: 21 if name in in_bars else 0)
        self.rail(s, layout)
        for places, radius, rim in ((layout.turns, layout.turn_radius, 7), (layout.warnings, layout.warning_radius, 5)):
            for x, y in places.values():
                s.round_hole(x, y, radius, "rose", rim)
        x, y, wide, _ = layout.limit
        s.ring(x + wide / 2, y + wide / 2, wide / 2 - 3, wide / 2 + 5, 0, 34, "rose", 4)
        s.disc(x + wide / 2, y + wide / 2, wide / 2 - 3, -6, 24, "cell", .5)
        s.over += "".join(self.label(text, at, theme["label"]) for text, at in written)
        return s

    def stitches(self, s, theme, width, height, written=()):
        """The leather is sewn along the edges of its diamonds, but not through the writing."""
        free = "".join(rect(x - 42, y - 10, 84, 18, fill="#000", rx=6) for x, y in written)
        s.print(f'<mask id="sewn" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}">{rect(0, 0, width, height, fill="#fff")}{free}</mask><g mask="url(#sewn)">' + "".join(path(f"M{x} 0l{height} {height}M{x} 0l{-height} {height}", stroke=theme["stitch"], stroke_width=1.5, stroke_dasharray="6 5", fill="none", opacity=.6) for x in range(-height, width + height + 1, QUILT)) + "</g>")

    def finish_sidebar(self, board, width, height):
        self.stitches(board, self.themes["Day"], width, height)

    def tube(self, s, theme, dial):
        """A satin collar with one row of engraved diamonds around a dial with a dark disc in its middle."""
        (x, y), r = dial.at, dial.radius
        inner, outer = r * 1.02, r * COLLAR
        with s.near(x, y, outer + 6):
            s.ring(x, y, inner, outer, 0, 22, "rose satin", 5)
            s.code.append(f"{{ vec2 e=q-{v2(x, y)}; float a=atan(e.y,e.x)*{max(8, round(r * .078))}.,t=3.1416*(length(e)-{inner + 4:.1f})/{outer - inner - 8:.1f}; float w=min(abs(sin(a+t)),abs(sin(a-t))); h.x=max(h.x,min(h.x+.9*(1.-smoothstep(.0,.16,w)),h.x+.9*step({inner + 3:.1f},length(e))*step(length(e),{outer - 3:.1f}))); }}")
            s.add(f"torus(vec3(q-{v2(x, y)},p.z-24.),{r * 1.025:.1f},{r * .026:.1f})", "rose")
        s.sink(dial, theme, self.write, "rose", max(3, r * .02), 24, 10)
        s.disc(x, y, r * HEART, -18, -7, "heart", 1.5)
        s.print(circle(x, y, r * HEART, fill=theme["heart"]))
        s.glow += circle(x, y, r * HEART + 1, fill="#000")
        # Every diamond has a bright and a dark side, as if it were cut.
        count, ring, high = 30 if r > 100 else 24, r * .44, r * .038
        side = lambda way, colour: path(f"M0 {-high:.2f}L{way * high * .62:.2f} 0L0 {high:.2f}Z", fill=colour)
        s.print("".join(placed(side(-1, theme["cut"][0]) + side(1, theme["cut"][1]), *point((x, y), ring, turn), 1, turn) for turn in (360 * at / count for at in range(count))), shines=theme["shines"])

    def rail(self, s, layout):
        """The gears are balls on a polished rod, like the open linkage of a gear lever."""
        left, top, wide, high = layout.gears
        y, r = top + high * .74, wide * .10
        s.rod((left + 2 * wide, y), 90, -1.75 * wide, 1.75 * wide, wide * .07, 32, "rose")
        for at in range(4):
            s.add(f"ball(vec3(q-{v2(left + (at + .5) * wide, y)},p.z-32.),{r:.1f})", "rose")

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, -height * .14), height * .50, GLOW if chosen else theme["quiet"])
        if not chosen:
            return drawn
        y, r = height * .24, width * .17
        return shining(drawn + circle(0, y, r, fill="#ff7a48")) + circle(-r * .25, y - r * .3, r * .34, fill="#fff0dc", opacity=.9)

    def hands(self, layout, theme):
        light, night, name = self.light(theme), theme["shines"], layout.name
        speed, *others = (dial.radius for dial in BOARDS[name].dials)
        dark = lambda part, length, wide, hub, tail=.2: hand(f"rosegold-{name}-{part}-{night}", length, wide, hub, light, NEEDLE[night], "rose satin", .55 if night else None, tail, .32, cone=True, metals={"rose satin": ROSE_SATIN})
        found = {"SpeedNeedle": dark("speed", speed * .89, speed * .05, speed * .10)}
        for part, r in zip(("Power", "Battery"), others):
            found[f"{part}Needle"] = dark("side", r * .86, r * .055, r * .11)
        if name == "full":
            found |= {"HourHand": dark("hour", 44, 6, 8, .12), "MinuteHand": dark("minute", 66, 4.6, 8, .12), "TemperatureNeedle": dark("outside", 68, 4.6, 8)}
        return found

    def bars(self, layout, theme):
        speed, power = BOARDS[layout.name].dials[:2]
        k = speed.radius / 180
        return {"LimitLine": self.red_scale(speed, (speed.edge, speed.edge - .055), speed.edge - .10, (1.6 * k, 3.2 * k), theme["scale"], band=(.985, 3 * k))}

    def scale_number(self, text, at, size, colour):
        """The numbers stay dark: in red, they would shout on the ivory."""
        return ""

    def scene_for(self, layout, theme):
        full = layout.name == "full"
        places = door_places(46, 42)
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + 2), 32, colour)
        diamond = lambda step, colour: placed(path(DIAMOND, fill=colour), (step - 3) * 24.5, 12, 1.15)
        behind = "".join(diamond(step, theme["off"]) for step in range(STEPS)) + self.label("GAP AHEAD", (0, -24), theme["label"], 15 if full else 17)
        doors = {name: self.alarm(DOORS[name], places[name], (41, 36)) for name in places}
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["quiet"]) for name in places), doors, [shining(diamond(step, GLOW)) for step in range(STEPS)], area=(-90, -42, 180, 84))


if __name__ == "__main__":
    RoseGold().main(*sys.argv[1:])
