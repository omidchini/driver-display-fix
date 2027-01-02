"""Builds the space capsule look, after the first manned spacecraft of 1961, into build/capsule/ui: a small globe under glass shows how far the battery reaches, beside black dials in grey panels and a board of lit windows."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, door_places
from drawing import circle, icon, path, rect, shining
from drawn_look import LAMP_COLOURS, WARNING_PARTS, Column, Layout
from earth import globe
from forge import hand, kind, stops, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("capsule", {"speed": (42, 69), "panel_speed": (30, 50), "value": (27, 42), "power": (23, 36), "small": (23, 37), "limit": (19, 35), "panel": (18, 30), "panel_small": (15, 25), "panel_limit": (15, 30)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
AMBER, RED, GREEN, STEPS = "#ffb640", "#ff3a22", "#37d070", 7
ROOM = 6  # Around what shines, for its light.
THEMES = {
    "Day": dict(paper="#0c0d0e", ink="#f1efe6", label="#1a1f1c", digit="#f4f1e8", digit_tenth="#ffffff", drum="#1c1d1f", drum_tenth="#b3200f", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#a3ada7", lamp_off="#7d8781", cell="#2b312e", unlit="#43201c", off="#332b16", case="#a3adb0", padding="#c9bfa6",
                earth="earth_day.jpg", earth_shines=.35, air=.55, paper_glows=0, shines=False),
    "Night": dict(paper="#0c0d0e", ink="#f6efd0", label="#f3ecd2", digit="#f6ecc8", digit_tenth="#ffffff", drum="#18191a", drum_tenth="#a31d0e", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#7d8881", lamp_off="#58615c", cell="#171a19", unlit="#3a1a17", off="#2c2512", case="#788286", padding="#8a8068",
                  earth="earth_night.jpg", earth_shines=1, air=.30, paper_glows=0, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
HAMMERED = "{ float c=cells(p.xy*.085); m.colour*=.78+.34*c; }"
# Both ends of the battery lie beside its number, so only their lines stand there.
IN_QUARTERS = [(share, value if 0 < share < 1 else "") for share, value in CHARGES]
# The middle of the globe, and how many circles there are from an empty battery to a full one.
IN_THE_MIDDLE, CIRCLES = (47, 13), 11


@dataclass
class Cabin:
    """The cases and the black boards on them as (left, top, width, height), the globe as (place, radius, width of its ring), the dials, and the cells for a door, a lamp, a turn signal, a step of the distance and a warning as (width, height)."""
    cases: list
    boards: list
    globe: tuple
    dials: list
    rim: int
    door: tuple
    lamp: tuple
    turn: tuple
    gap: tuple
    warning: tuple


CABINS = {
    "full": Cabin([(30, 30, 470, 540), (518, 14, 564, 572), (1100, 30, 470, 540)], [(1126, 344, 418, 202), (184, 466, 162, 40)], ((265, 186), 124, 26),
                  [Dial((800, 212), 176, SPEEDS, 48, size=26, title=("KM / H", -.34)), Dial((1335, 184), 124, POWERS, 32, size=23, title=("POWER KW", -.30)), Dial((108, 488), 54, HOURS, 60, sweep=180, size=17, written_at=.64), Dial((422, 488), 54, IN_QUARTERS, 8, size=15, written_at=.64, red=(0, .15))],
                  13, (58, 32), (42, 38), (66, 66), (15, 20), (96, 40)),
    "panel": Cabin([(4, 4, 568, 592)], [(16, 474, 544, 46), (16, 530, 172, 58), (388, 530, 172, 58)], ((104, 368), 70, 16),
                   [Dial((288, 150), 128, SPEEDS, 48, size=20, written_at=.71, title=("KM / H", -.34)), Dial((472, 368), 76, [POWERS[at] for at in (0, 2, 4, 6, 8)], 16, size=17, written_at=.70, title=("KW", -.30))],
                   10, (52, 24), (44, 34), (34, 34), (16, 15), (44, 38)),
}


class Capsule(Bench):
    name, title, fonts, themes, wheels = "capsule", "SPACE CAPSULE", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 battery 0 100 260"
    front, quiet, mark, behind_chosen = "#15201a", "#26312b", "#b5300c", "#10201830"
    sidebar_trim, tile_view, sidebar_board = "ribbed", (560, 20, 480), "case"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 273), "speed"), SpeedLimit=((800, 347), "limit"), PowerCounter=((1335, 244), "power"), RangeCounter=((180, 382), "value"), Outside=((350, 382), "value"), Battery=((422, 517), "panel_small"), Odometer=((654, 444), "small"), TripCounter=((946, 444), "small")),
                  {name: (1155 + at % 4 * 47, 463 + at // 4 * 48) for at, name in enumerate(LOW + HIGH)}, 17, {"left": (1381, 394), "right": (1485, 394)}, 33, (765, 312, 70, 70), (680, 502, 60, 62), ((265, 485), 100), (1225, 394),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 212), -130)), "PowerNeedle": ((1335, 184), -130), "BatteryNeedle": ((422, 488), -130), "HourHand": ((108, 488), 0), "MinuteHand": ((108, 488), 0)}, warnings={"battery": (1382, 463), "snow": (1484, 463), "tire": (1382, 511), "cup": (1484, 511)}, warning_radius=20)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 190), "panel_speed"), SpeedLimit=((288, 248), "panel_limit"), PowerCounter=((472, 406), "panel_small"), RangeCounter=((288, 340), "panel"), Battery=((288, 404), "panel"), TripCounter=((510, 180), "panel_small"), Outside=((66, 180), "panel")),
                   {name: (288 + round((at - 3.5) * 54), 497) for at, name in enumerate(LOW + HIGH)}, 16, {"left": (45, 497), "right": (531, 497)}, 17, (259, 219, 58, 58), (198, 534, 45, 50), ((474, 559), 100), (102, 559),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 150), -130)), "PowerNeedle": ((472, 368), -130)}, warnings={"battery": (43, 104), "snow": (93, 104), "tire": (483, 104), "cup": (533, 104)}, warning_radius=18)

    def materials(self, theme):
        return {"case": kind(theme["case"], .15, .40, .3, painted=True, more=HAMMERED), "ribbed": kind("#c3c8c6", 1, .28, grain=4, amount=.05), "black": kind("#17181a", 0, .46, .25), "padding": kind(theme["padding"], 0, .85, painted=True),
                "globe": kind("#123a5c", 0, .25, .8, painted=True, more=f"m.shine=m.colour*{.16 if theme['shines'] else .05};")}

    def forged(self, theme, layout):
        full, cabin = layout.name == "full", CABINS[layout.name]
        high = 26
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.3))
        s.board("padding", "(4.*sqrt(abs(sin(q.x*.0261799)*sin(q.y*.0261799))+.05)+noise(q*.5)*.5-5.)")
        for x, y, wide, tall in cabin.cases:
            s.box(x, y, wide, tall, 0, high, "case", 30 if full else 22, 8 if full else 6)
            for a in (20, wide - 20) if full else (15, wide - 15):
                for b in (20, tall - 20) if full else (15, ):
                    s.screw(x + a, y + b, 7 if full else 5, high, "ribbed", (a * 5 + b) % 180)
        for dial in cabin.dials:
            s.sink(dial, theme, self.write, "black", cabin.rim if dial.radius > 60 else 8, 12, 8, high)
        self.earth(s, theme, cabin, high)
        for box in cabin.boards:
            s.parts.append((f"board at {box[0]}", "box", box))
            s.box(*box, high - 6, high + 8, "black", 9, 3)
        self.counter_windows(s, layout, "black", 3, lambda name: high - (5 if name in ("Speed", "PowerCounter") else 0))
        left, top, wide, tall = layout.gears
        for at in range(4):
            s.box(left + at * wide + 2, top, wide - 4, tall, high - 4, high + 8, "black", 7, 3)
        s.over += "".join(self.cells(theme, layout, cabin, full)) + "".join(self.labels(theme, layout, full))
        return s

    def earth(self, s, theme, cabin, high):
        """The globe turns behind glass, in a ring with screws and under an engraved cross."""
        at, r, ring = cabin.globe
        (x, y), k = at, r / 132
        s.parts.append(("globe", "circle", (x, y, r + ring)))
        s.ring(x, y, r + 4 * k, r + ring, 10, high + 16, "black", 5)
        for turn in range(0, 360, 30):
            s.screw(*point(at, r + ring * .60, turn), 3.2 * max(k, .75), high + 16, "ribbed", turn * 3)
        s.code.append(f"h.x=max(h.x,-ext(disc(q-{v2(x, y)},{r + 4 * k:.1f}),p.z,6.,200.,.5));")
        s.add(f"ball(vec3(q-{v2(x, y)},p.z+{58 * k:.1f}),{r + 20 * k:.1f})", "globe")
        edge = r + 3
        drawn = f'<image href="{globe(theme["earth"], *IN_THE_MIDDLE, round(2 * edge))}" x="{x - edge}" y="{y - edge}" width="{2 * edge}" height="{2 * edge}"/>'
        s.print(drawn)
        s.over += f'<g style="mix-blend-mode:screen" opacity="{theme["earth_shines"]}">{drawn}</g>'
        s.over += f'<defs><radialGradient id="air"><stop offset=".80" stop-color="#7cc4ff" stop-opacity="0"/><stop offset=".97" stop-color="#7cc4ff" stop-opacity="{theme["air"]}"/><stop offset="1" stop-color="#7cc4ff" stop-opacity="0"/></radialGradient></defs>' + circle(x, y, edge, fill="url(#air)")
        near = 12 * k
        s.over += path(f"M{x} {y - r}V{y - near}M{x} {y + near}V{y + r}M{x - r} {y}H{x - near}M{x + near} {y}H{x + r}", stroke="#fff", stroke_width=1.4, opacity=.7)

    def cells(self, theme, layout, cabin, full):
        """The dark windows of the boards, which wait for their light."""
        cell = lambda x, y, wide, tall, colour="cell": rect(x - wide / 2, y - tall / 2, wide, tall, fill=theme[colour], rx=3)
        yield "".join(cell(*at, *cabin.lamp) for at in layout.lamps.values()) + "".join(cell(*at, *cabin.turn) for at in layout.turns.values())
        yield "".join(cell(layout.doors[0] + x, layout.doors[1] + y, *cabin.door, "unlit") for x, y in self.door_places(cabin).values())
        yield "".join(cell(*at, *cabin.warning) for at in layout.warnings.values())
        x, y = layout.window[0]
        yield "".join(cell(x + at, y + self.gap_down(full), *cabin.gap, "off") for at in self.steps(cabin))

    def door_places(self, cabin):
        return door_places(cabin.door[0] + 4, cabin.door[1] + 4)

    def steps(self, cabin):
        return [(at - 3) * (cabin.gap[0] + 6) for at in range(STEPS)]

    def gap_down(self, full):
        return 0 if full else 9

    def labels(self, theme, layout, full):
        names = {"RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C", "Odometer": "TOTAL KM", "TripCounter": "TRIP KM"} if full else {"RangeCounter": "RANGE KM", "Battery": "BATTERY %", "TripCounter": "TRIP KM", "Outside": "OUTSIDE \u00b0C"}
        for name, text in names.items():
            x, y, w, h = layout.counters[name][1]
            yield self.label(text, (x + w / 2, y + h + (16 if full else 13)), theme["label"], 13 if full else 12)
        x, y = layout.window[0]
        if full:
            yield self.label("BATTERY %", (422, 555), theme["label"], 12)
        yield self.label("GAP AHEAD", (x, y + (34 if full else -14)), theme["label"] if full else theme["quiet"], 14 if full else 12)

    def columns(self, layout, theme):
        """A red circle grows on the globe with the battery."""
        (x, y), r, _ = CABINS[layout.name].globe
        half = round(r * .84)
        drawn = ""
        for at in range(CIRCLES):
            reach = half * (.13 + .83 * at / (CIRCLES - 1))
            dash = 6.2832 * reach / max(8, round(reach * .42))
            drawn += circle(half, half * (2 * at + 1), round(reach, 1), fill="#ff4a30", fill_opacity=.10, stroke="#ff4a30", stroke_width=3.4 if r > 100 else 2.6, stroke_dasharray=f"{dash * .62:.2f} {dash * .38:.2f}")
        return {"BatteryPictures": Column((x - half, y - half, 2 * half, 2 * half), 2 * half * CIRCLES, drawn)}

    def size_of_lamp(self, name, radius):
        """A warning lights up its whole window."""
        if name not in WARNING_PARTS:
            return super().size_of_lamp(name, radius)
        return tuple(size + 2 * ROOM for size in self.window_of_warning(radius))

    def window_of_warning(self, radius):
        return CABINS["full" if radius == self.full.warning_radius else "panel"].warning

    def lamp(self, name, radius, theme, on):
        """A turn signal fills its window with green, and a warning with its own colour behind dark signs."""
        if name in WARNING_PARTS and on:
            wide, high = self.window_of_warning(radius)
            return shining(rect(-wide / 2, -high / 2, wide, high, fill=LAMP_COLOURS[name], rx=3)) + icon(name, (0, 0), radius * 1.5, "#140b04", 3.6)
        if name not in ("left", "right") or not on:
            return super().lamp(name, radius, theme, on)
        return rect(-radius, -radius, 2 * radius, 2 * radius, fill="#123a20", rx=4) + super().lamp(name, radius * .80, theme, on)

    def gear(self, letter, width, height, theme, chosen):
        back = rect(7 - width / 2, 5 - height / 2, width - 14, height - 10, fill=AMBER if chosen else theme["cell"], rx=4)
        return (shining(back) if chosen else back) + self.write(letter, (0, 2), height * .60, "#1a0d02" if chosen else theme["quiet"], 700, 95)

    def hands(self, layout, theme):
        light, night, name = self.light(theme), theme["shines"], layout.name
        speed, power, *small = (dial.radius for dial in CABINS[name].dials)
        white = lambda part, length, wide, hub, tail=.18: hand(f"capsule-{name}-{part}-{night}", length, wide, hub, light, "#f6f1de", "black", .62 if night else .05, tail, .4)
        found = stops(speed, light, "#c8281a", "steel") | {"SpeedNeedle": white("speed", speed * .88, speed * .045, speed * .10), "PowerNeedle": white("power", power * .88, power * .055, power * .11)}
        if small:
            found |= {"HourHand": white("hour", small[0] * .52, 6, 7, .14), "MinuteHand": white("minute", small[0] * .82, 4.6, 7, .14), "BatteryNeedle": white("battery", small[1] * .86, 4.6, 7)}
        return found

    def scene_for(self, layout, theme):
        """An open door lights its window, and the distance a row of them."""
        full, cabin = layout.name == "full", CABINS[layout.name]
        (wide, tall), (across, high) = cabin.door, cabin.gap
        places, down = self.door_places(cabin), self.gap_down(full)
        size = 21 if full else 18
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + 1), size, colour, 700, 95)
        lit = lambda name: shining(rect(places[name][0] - wide / 2, places[name][1] - tall / 2, wide, tall, fill=RED, rx=3)) + sign(name, "#ffffff")
        step = lambda x: shining(rect(x - across / 2, down - high / 2, across, high, fill=AMBER, rx=3))
        reach = 3.5 * (across + 6) + 3
        return Scene(self.shapes(theme), "", "".join(sign(name, "#b0675c") for name in places), {name: lit(name) for name in places}, [step(x) for x in self.steps(cabin)],
                     area=(-reach, down - high / 2 - 6, 2 * reach, high + 12), doors_area=(-1.5 * wide - 10, -tall - 8, 3 * wide + 20, 2 * tall + 16))


if __name__ == "__main__":
    Capsule().main(*sys.argv[1:])
