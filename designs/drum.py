"""Builds the drum look, after European cars of the 1970s, into build/drum/ui: numbers on turning drums behind lenses, in a pod of soft plastic over caramel leather."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, icon, kilowatts_at, light, path, rect, shining, type_
from drawn_look import LAMP_COLOURS, Bars, Column, DrawnLook, Layout
from forge import SHADE, Forge, Real, brighter, kind, v2
from number_drums import NumberDrums
from round_window import Scene

WHEELS = Wheels("drum", {"speed": (84, 164), "panel_speed": (62, 122), "value": (32, 62), "panel_value": (23, 45), "small": (17, 33), "panel": (14, 27), "limit": (17, 33), "panel_limit": (14, 27)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .42)})
LAMPS = "low", "side", "high", "fog", "hold", "wheel", "belt", "brake"
DOORS = dict(zip(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"), ("FL", "F", "FR", "RL", "T", "RR")))
PANE, STEPS = (48, 52), 7
RED = "#ff3a22"


@dataclass
class Drum:
    """A drum behind its lens: left, width, and the side its scale stands at, 1 for the left one."""
    left: int
    width: int
    side: int


@dataclass
class Drums:
    """The drums of one screen, and what their scales are drawn with."""
    speed: Drum
    power: Drum
    battery: Drum
    middle: tuple
    half: tuple
    scale: tuple
    size: int
    line: int


DRUMS = {"full": Drums(Drum(556, 488, 1), Drum(262, 238, 1), Drum(1100, 238, -1), (306, 306), (120, 120), (2.7, 3.8, 4.3), 29, 24),
         "panel": Drums(Drum(42, 492, 1), Drum(42, 236, 1), Drum(298, 236, -1), (176, 350), (86, 52), (2.2, 2.6, 3.0), 22, 17)}
CELL = {"full": (76, 38), "panel": (44, 32)}
SATELLITE = {"full": (90, 66), "panel": (74, 57)}
DAY = dict(light1="-.45,-.72,.60", size1=".55,.18", colour1="5.2,5.1,5.0", light2=".94,-.05,.55", size2=".09,.6", colour2="2.8,3.0,3.4", room=".040,.042,.048", ceiling=".55,.56,.58", eye="900.", soft="true")
NIGHT = brighter(dict(light1="-.45,-.72,.60", size1=".55,.10", colour1=".75,.85,1.05", light2=".94,-.05,.55", size2=".07,.6", colour2=".7,.8,1.1", room=".010,.011,.015", ceiling=".05,.055,.07", eye="900.", soft="true"), 2.4)
THEMES = {"Day": dict(lit="#fff1dc", quiet="#b9aa98", tenth="#1a1008", drum="#2a2a2f", drum_tenth="#efe3cc", orange="#ff8a1e", pointer="#ff8a1e", lamp_off="#8d7f74", shines=False),
          "Night": dict(lit="#ff8a1e", quiet="#b86a2e", tenth="#1a0c02", drum="#211a14", drum_tenth="#e07a1c", orange="#ff8a1e", pointer="#fff1dc", lamp_off="#7d6450", shines=True)}


class TurningDrum(NumberDrums, Real, DrawnLook):
    sidebar_trim, tile_view = "satin", (540, 170, 500)
    name, title, fonts, themes, wheels = "drum", "TURNING DRUM", {"Saira": "saira.ttf"}, THEMES, WHEELS
    room_for_light = 5
    front, quiet, mark = "#fff1dc", "#f0d9bb", "#ff8a1e"
    full = Layout("full", FULL, WHEELS.places(Speed=((806, 306), "speed"), SpeedLimit=((988, 307), "limit"), PowerCounter=((434, 306), "value"), Battery=((1168, 306), "value"), Odometer=((360, 490), "small"), TripCounter=((524, 490), "small"), RangeCounter=((1054, 490), "small"), Outside=((1150, 490), "small"), Clock=((1254, 490), "small")),
                  {name: (800 + round((at - 3.5) * 94) + (10 if at > 3 else -10), 134) for at, name in enumerate(LAMPS)}, 20, {"left": (367, 134), "right": (1233, 134)}, 20,
                  (948, 266, 80, 80), (676, 464, 62, 50), ((1500, 310), 66), (100, 310))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((304, 176), "panel_speed"), SpeedLimit=((472, 177), "panel_limit"), PowerCounter=((210, 350), "panel_value"), Battery=((366, 350), "panel_value"), TripCounter=((223, 558), "panel"), Outside=((306, 558), "panel"), RangeCounter=((371, 558), "panel")),
                   {name: (288 + round((at - 3.5) * 51) + (4 if at > 3 else -4), 52) for at, name in enumerate(LAMPS)}, 16, {"left": (55, 52), "right": (521, 52)}, 16,
                   (437, 142, 70, 70), (188, 464, 50, 42), ((496, 520), 57), (80, 520))

    def shapes(self, theme):
        return "<defs>" + light("weak", 2.4) + SHADOW + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def materials(self):
        return {"hide": kind("#a0622c", 0, .46, .25, more="m.colour*=.80+.38*cloud(p.xy*.04);"), "soft": kind("#3b4049", 0, .56, .12, more="m.colour*=.92+.16*cloud(p.xy*.03);"), "deep": kind("#08080a", 0, .30, .4, painted=True),
                "roll": kind("#141416", 0, .50, .18, painted=True), "bezel": kind("#15161a", 0, .26, .6), "cell": kind("#0d0c0d", 0, .20, .7, painted=True)}

    def forged(self, theme, layout):
        full, night, drums = layout.name == "full", theme["shines"], DRUMS[layout.name]
        s = Forge(layout.size, self.light(theme), self.materials(), 1.0 if night else 0, 1.3 if night else 1.7)
        s.board("hide", "noise(q*.6)*.9+cloud(q*.05)*1.6")
        if full:
            s.seam((-300, 14, 2200, 572), 60)
            shell = "smax(box(q-vec2(800.,310.),vec2(600.,266.),120.),length(q-vec2(800.,2500.))-2466.,70.)"
            hollow = "smax(box(q-vec2(800.,314.),vec2(564.,230.),90.),length(q-vec2(800.,2500.))-2430.,50.)"
            s.parts.append(("pod", "box", (200, 44, 1200, 532)))
        else:
            shell, hollow = "box(q-vec2(288.,218.),vec2(282.,212.),52.)", "box(q-vec2(288.,218.),vec2(266.,196.),38.)"
            s.parts.append(("pod", "box", (6, 6, 564, 424)))
        s.code.append(f"{{ float d=max({shell},-({hollow})); h=U(h,vec2(ext(d,p.z,-20.,{54 if full else 34}.,{20 if full else 11}.),{s.of('soft')}.)); h=U(h,vec2(ext({hollow}-2.,p.z,-20.,4.,1.),{s.of('deep')}.)); }}")
        wide, tall = CELL[layout.name]
        for x, y in (*layout.lamps.values(), *layout.turns.values()):
            self.cell(s, x, y, wide, tall, 5 if full else 2)
        for drum, middle, half in ((drums.speed, drums.middle[0], drums.half[0]), (drums.power, drums.middle[1], drums.half[1]), (drums.battery, drums.middle[1], drums.half[1])):
            self.roll(s, drum, middle, half, 12 if full else 8)
        for name, title in (("Speed", "KM/H"), ("PowerCounter", "POWER KW"), ("Battery", "BATTERY %")):
            x, y, w, h = layout.counters[name][1]
            s.print(type_(title, (x + w / 2, y + h / 2 + (102 if full else 72 if name == "Speed" else 37)), (14 if name == "Speed" else 12) if full else 10.5, theme["quiet"], 600, 112), shines=night)
        if not full:
            s.box(164, 444, 248, 148, -20, 30, "soft", 26, 10)
            s.box(174, 454, 228, 128, -20, 31, "deep", 18, 1)
            s.parts.append(("tray", "box", (164, 444, 248, 148)))
        for name, title, room in (("Odometer", "TOTAL KM", 168), ("TripCounter", "TRIP KM", 104 if full else 86), ("RangeCounter", "RANGE KM" if full else "RANGE", 76 if full else 50), ("Outside", "OUTSIDE \u00b0C" if full else "\u00b0C", 76 if full else 50), ("Clock", "CLOCK", 92)):
            if name in layout.counters:
                x, y, w, h = layout.counters[name][1]
                at = x + w / 2, y + h / 2
                self.cell(s, *at, room, 36 if full else 30, 5 if full else 2, 0 if full else 31)
                s.print(type_(title, (at[0], at[1] - (34 if full else 25)), 11.5 if full else 10.5, theme["quiet"], 600, 112), shines=night)
        left, top, step, high = layout.gears
        for at in range(4):
            self.cell(s, left + (at + .5) * step, top + high / 2, step - 14 if full else step - 6, high - 10 if full else high - 8, 5 if full else 2, 0 if full else 31)
        for (x, y), names in ((layout.doors, DOORS), (layout.window[0], ())):
            outer, inner = SATELLITE[layout.name]
            k = layout.window[1] / 100
            s.disc(x, y, outer, -20, 62 if full else 44, "soft", 22 if full else 15)
            s.disc(x, y, inner, -20, 63 if full else 45, "deep", 2)
            s.parts.append((f"satellite at {x}", "circle", (x, y, outer)))
            s.print(type_("DOORS" if names else "GAP", (x, y + 76 * k), 17 * k if full else 19 * k, theme["quiet"], 700, 112), shines=night)
        return s

    def cell(self, s, x, y, wide, tall, edge, low=0):
        """A small dark pane in its frame."""
        s.box(x - wide / 2 - edge, y - tall / 2 - edge, wide + 2 * edge, tall + 2 * edge, low, low + 14, "bezel", 6, 3)
        s.box(x - wide / 2, y - tall / 2, wide, tall, low, low + 15, "cell", 4, .6)

    def roll(self, s, drum, middle, half, edge):
        """A drum that lies across, with its lens around it. Its front stands a little behind the frame."""
        x, w = drum.left, drum.width
        around = half * 1.22
        s.box(x - edge, middle - half - edge, w + 2 * edge, 2 * half + 2 * edge, 0, 30, "bezel", 16, 8 if edge > 8 else 5)
        s.code.append(f"h.x=max(h.x,-ext(box(q-{v2(x + w / 2, middle)},{v2(w / 2, half)},8.),p.z,-90.,60.,1.));")
        s.code.append(f"{{ float d=max(length(vec2(q.y-{middle}.,p.z+{around - 18:.1f}))-{around:.1f},abs(q.x-{x + w / 2:.1f})-{w / 2 + 1:.1f}); h=U(h,vec2(max(d,abs(q.y-{middle}.)-{half + 1}.),{s.of('roll')}.)); }}")

    def columns(self, layout, theme):
        """The numbers of each drum pass a fixed orange line. Towards the edges they turn away into the dark."""
        drums = DRUMS[layout.name]
        signed = lambda place: str(kilowatts_at(place)) if place % 20 == 0 else ""
        hot = lambda value: RED if value >= 140 else theme["lit"]
        low = lambda value: RED if value <= 15 else theme["lit"]
        free = lambda value: "#4be08a" if value < 0 else theme["lit"]
        wide = drums.line + round(drums.size * 2.3)
        found = {}
        for name, drum, middle, half, scale, numbers, colour in (("SpeedTape", drums.speed, drums.middle[0], drums.half[0], drums.scale[0], [(value, str(value) if value % 20 == 0 else "") for value in range(0, 241, 5)], hot),
                                                                 ("PowerTape", drums.power, drums.middle[1], drums.half[1], drums.scale[1], [(value, signed(value)) for value in range(-80, 81, 5)], free),
                                                                 ("BatteryTape", drums.battery, drums.middle[1], drums.half[1], drums.scale[2], [(value, str(value) if value % 10 == 0 else "") for value in range(0, 101, 5)], low)):
            highest, lowest = numbers[-1][0], numbers[0][0]
            length = round((highest - lowest) * scale) + 2 * half
            side, edge = drum.side, 4 if drum.side > 0 else wide - 4
            drawn = ""
            for value, title in numbers:
                y, long, thick = half + (highest - value) * scale, drums.line if title else drums.line * .58, 3.4 if title else 2
                drawn += rect(edge if side > 0 else edge - long, y - thick / 2, long, thick, fill=colour(value))
                if title:
                    drawn += type_(title, (edge + side * (drums.line + 8), y + 1), drums.size, colour(value), 600, 82, anchor="start" if side > 0 else "end")
            dark = lambda name, a, b: f'<linearGradient id="{name}" x1="0" x2="0" y1="{a}" y2="{b}"><stop offset="0" stop-color="#050506" stop-opacity=".85"/><stop offset=".4" stop-color="#050506" stop-opacity=".40"/><stop offset="1" stop-color="#050506" stop-opacity="0"/></linearGradient>'
            tip, tall = edge + side * (drums.line + 4), drums.size * .30
            front = f'<defs>{dark("above", 0, 1)}{dark("below", 1, 0)}</defs>' + rect(0, 0, wide, half * .52, fill="url(#above)") + rect(0, 2 * half - half * .52, wide, half * .52, fill="url(#below)")
            front += path(f"M{edge - 4 * side} {half}H{tip}", stroke="#000", stroke_opacity=.6, stroke_width=8) + path(f"M{edge - 4 * side} {half}H{tip}M{edge - 4 * side} {half - tall:.1f}L{edge + side * tall * 1.2:.1f} {half}L{edge - 4 * side} {half + tall:.1f}Z", stroke=theme["pointer"], stroke_width=3.6, fill=theme["pointer"])
            left = drum.left + 8 if side > 0 else drum.left + drum.width - 8 - wide
            found[name] = Column((left, middle - half, wide, 2 * half), length, drawn, front)
        return found

    def bars(self, layout, theme):
        """The frame around the drum of the speed gets a red rim while the car is too fast."""
        drums = DRUMS[layout.name]
        edge = 12 if layout.name == "full" else 8
        x, y, w, h = drums.speed.left - edge, drums.middle[0] - drums.half[0] - edge, drums.speed.width + 2 * edge, 2 * drums.half[0] + 2 * edge
        return {"TooFastSign": Bars([((x - 6, y - 6, w + 12, h + 12), "too_fast")], {"too_fast": shining(rect(6 + edge / 2, 6 + edge / 2, w - edge, h - edge, fill="none", stroke="#ff2a18", stroke_width=edge * .5, rx=12))})}

    def lamp_size(self, radius):
        full = radius == self.full.lamp_radius
        wide, tall = CELL["full" if full else "panel"]
        room = self.room_for_light if full else self.room_for_light - 2
        return wide + 2 * room, tall + 2 * room

    def lamp(self, name, radius, theme, on):
        wide, tall = CELL["full" if radius == self.full.lamp_radius else "panel"]
        pane = shining(rect(1 - wide / 2, 1 - tall / 2, wide - 2, tall - 2, fill=LAMP_COLOURS[name], rx=4)) if on else ""
        return pane + icon(name, (0, 0), radius * 1.45, "#100806" if on else theme["lamp_off"])

    def gear(self, letter, width, height, theme, chosen):
        inside = (width - 14, height - 10) if width > 55 else (width - 6, height - 8)
        pane = shining(rect(1 - inside[0] / 2, 1 - inside[1] / 2, inside[0] - 2, inside[1] - 2, fill=theme["orange"], rx=4)) if chosen else ""
        return pane + type_(letter, (0, 1), height * .56, "#1a0c02" if chosen else theme["quiet"], 700, 100)

    def limit(self, width, height, theme, known):
        line = width * .075
        return f'<circle r="{width / 2 - line / 2 - 2:.1f}" fill="#0b0b0c" stroke="{RED if known else "#3a2420"}" stroke-width="{line:.1f}"/>'

    def number(self, sign, width, height, theme, face):
        return type_("\u2212" if sign == "-" else sign, (0, height * .02), round(width * 1.84, 1), theme["tenth" if face == "tenth" else "lit"], 600, 84)

    def scene(self, theme):
        """Six panes that light up red for an open door, and seven bars that get shorter towards the car ahead."""
        places = {name: ((at % 3 - 1) * 55, (at // 3 - .5) * 58 - 14) for at, name in enumerate(DOORS)}
        pane = lambda at, fill: rect(at[0] - PANE[0] / 2, at[1] - PANE[1] / 2, *PANE, fill=fill, rx=6)
        sign = lambda name, colour: type_(DOORS[name], (places[name][0], places[name][1] + 2), 27, colour, 600, 86)
        bar = lambda step, fill: rect(-(56 - step * 5), 42 - step * 18, 2 * (56 - step * 5), 12, fill=fill, rx=4)
        return Scene(self.shapes(theme), "".join(bar(step, "#2c2018") for step in range(STEPS)), "".join(pane(at, "#1b1716") + sign(name, theme["quiet"]) for name, at in places.items()),
                     {name: shining(pane(at, RED)) + sign(name, "#ffffff") for name, at in places.items()}, [shining(bar(step, theme["orange"])) for step in range(STEPS)], area=(-64, -74, 128, 136), doors_area=(-86, -74, 172, 136))


if __name__ == "__main__":
    TurningDrum().main(*sys.argv[1:])
