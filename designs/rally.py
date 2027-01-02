"""Builds the rally look, after the cars of the 1970s rallies, into build/rally/ui: matte black, trip meters in aluminium, orange needles, and a switch for every door and every light that stands up while its lamp shines."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, FREEZING, HOURS, MOST_SPEED, POWERS, SPEEDS, Bench, Dial
from drawing import circle, path, rect, shining
from drawn_look import Bars, Layout, moved
from forge import hand, kind, shown, v2
from round_window import Scene

WHEELS = Wheels("rally", {"speed": (37, 58), "panel_speed": (30, 47), "trip": (33, 52), "value": (17, 27), "range": (25, 40), "limit": (19, 35), "panel": (18, 29), "panel_small": (15, 23), "small": (14, 22)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .36), "TripCounter": (4, "dot", .36)})
GEARS, STEPS = "PRND", 7
LIT, OPEN, OPEN_TAPE = "#ffc34a", "#ff2c1c", "#e0230f"
THEMES = {
    "Day": dict(paper="#101112", ink="#f3f1e6", label="#d9d7cc", on_metal="#15171a", hot="#ff4a30", digit="#f3f1e6", digit_tenth="#15120a", drum="#26262a", drum_tenth="#f2b233", sign_paper="#0c0d0e", sign_ink="#ffffff", quiet="#a9a79c", lamp_off="#62676c", glass="#2a2b2d", tape="#1a1b1e", paper_glows=0, shines=False),
    "Night": dict(paper="#101112", ink="#ffdf9e", label="#ffcf85", on_metal="#ffcf85", hot="#ff5a3c", digit="#ffe6b4", digit_tenth="#15120a", drum="#1c1c1e", drum_tenth="#dc9f2c", sign_paper="#0c0d0e", sign_ink="#ffe9c2", quiet="#c99b56", lamp_off="#62676c", glass="#242526", tape="#17181b", paper_glows=0, shines=True),
}
LIGHTS = {"low": "DIP", "side": "SIDE", "high": "MAIN", "fog": "FOG"}


# Around its pivot, a switch and its shadow reach this far in both positions.
SWITCH_REACH = 42


@dataclass
class Switches:
    """Where the switches stand. lamp, pivot and tape give how far down each stands, and large the size of a switch."""
    doors: list
    lights: list
    lamp: int
    pivot: int
    tape: int
    bulb: int
    large: float
    tape_high: int
    light_tape: int

    def light_box(self, radius):
        """Around a lamp and its switch: the height of the middle, and the whole size."""
        top, bottom = self.lamp - radius - 4, self.pivot + round(SWITCH_REACH * self.large)
        return (top + bottom) // 2, (2 * (radius + 4), 2 * ((bottom - top) // 2))


@dataclass
class Cockpit:
    """plates are the aluminium sheets, boxes the black trip meters on them, each as left, top, width and height."""
    speed: Dial
    power: Dial
    battery: Dial
    rims: tuple
    plates: list
    boxes: list
    twins: tuple
    switches: Switches
    spots: list
    spot: int
    tapes: list
    words: list


COCKPITS = {
    "full": Cockpit(Dial((800, 214), 184, SPEEDS, 48, size=29, title=("km/h", -.36)), Dial((508, 146), 84, POWERS, 32, size=18, written_at=.68, title=("kW", -.28)), Dial((1092, 146), 84, CHARGES, 20, size=18, written_at=.68, title=("%", -.28), red=(0, .15)), (18, 13),
                    [(20, 24, 384, 552), (1196, 24, 384, 552)], [(54, 56, 316, 262)], (Dial((1296, 158), 74, HOURS, 60, 180, 17, .74), Dial((1480, 158), 74, DEGREES, 12, size=15, written_at=.66, title=("\u00b0C", -.30), blue=FREEZING)), Switches([62 + at * 60 for at in range(6)], [1262 + at * 84 for at in range(4)], 388, 458, 528, 11, 1, 24, 74),
                    [(614 + at * 62, 448) for at in range(STEPS)], 24, [("POWER", (508, 264)), ("BATTERY", (1092, 264)), ("RANGE KM", (1092, 392)), ("TIME", (1296, 272)), ("OUTSIDE", (1480, 272))],
                    [("GAP AHEAD", (800, 484), "label", 13), ("DOORS", (212, 348), "on_metal", 15), ("LIGHTS", (1388, 348), "on_metal", 15)]),
    "panel": Cockpit(Dial((288, 176), 148, SPEEDS, 48, title=("km/h", -.36)), Dial((70, 72), 56, [POWERS[at] for at in (0, 2, 4, 6, 8)], 16, size=14, written_at=.66, title=("kW", -.28)), Dial((506, 72), 56, CHARGES[::2], 20, size=14, written_at=.64, title=("%", -.28), red=(0, .15)), (14, 9),
                     [(8, 346, 276, 152), (292, 346, 276, 152)], [], (), Switches([41 + at * 42 for at in range(6)], [334 + at * 64 for at in range(4)], 372, 424, 474, 9, .72, 19, 54),
                     [(177 + at * 37, 522) for at in range(STEPS)], 15, [], [("GAP", (134, 523), "label", 12), ("AHEAD", (446, 523), "label", 12)]),
}
WARNINGS = "hold", "wheel", "belt", "brake"


def lamps_of(cockpit, radius, warnings, down):
    """A light and its switch are one sign, so its place is the middle of both."""
    switches = cockpit.switches
    return dict(zip(LIGHTS, ((x, switches.light_box(radius)[0]) for x in switches.lights))) | dict(zip(WARNINGS, ((x, down) for x in warnings)))


def doors_at(cockpit):
    return round(sum(cockpit.switches.doors) / 6), (cockpit.switches.lamp + cockpit.switches.tape) // 2


class Rally(Bench):
    name, title, fonts, themes, wheels = "rally", "RALLY CAR", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials, limit_within, limit_to_the_end = f"speed 0 {MOST_SPEED} 260 power -80 80 260 battery 0 100 260 temperature -20 40 260", 200, True
    front, quiet, mark, behind_chosen = "#f3f1e6", "#c9c7bc", "#ff8a2e", "#ffffff14"
    sidebar_trim, tile_view = "satin", (580, 14, 440)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 302), "speed"), PowerCounter=((508, 199), "value"), Battery=((1092, 199), "value"), RangeCounter=((1092, 346), "range"), Odometer=((212, 136), "trip"), TripCounter=((212, 250), "trip"), Outside=((1480, 212), "small"), SpeedLimit=((508, 349), "limit")),
                  lamps_of(COCKPITS["full"], 21, (444, 504, 1096, 1156), 530), 21, {"left": (612, 530), "right": (988, 530)}, 26, (462, 303, 92, 92), (676, 499, 62, 62), ((800, 448), 100), doors_at(COCKPITS["full"]),
                  {**dict.fromkeys(("SpeedNeedle", ), ((800, 214), -130)), "PowerNeedle": ((508, 146), -130), "BatteryNeedle": ((1092, 146), -130), "TemperatureNeedle": ((1480, 158), -130), "HourHand": ((1296, 158), 0), "MinuteHand": ((1296, 158), 0)},
                  warnings={"cup": (444, 464), "tire": (504, 464), "battery": (1096, 464), "snow": (1156, 464)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 248), "panel_speed"), PowerCounter=((70, 158), "panel_small"), Battery=((506, 158), "panel_small"), RangeCounter=((506, 232), "panel"), TripCounter=((70, 306), "panel"), Outside=((506, 306), "panel"), SpeedLimit=((70, 226), "limit")),
                   lamps_of(COCKPITS["panel"], 17, (34, 82, 494, 542), 570), 17, {"left": (152, 570), "right": (424, 570)}, 19, (27, 182, 86, 86), (196, 548, 46, 44), ((288, 522), 100), doors_at(COCKPITS["panel"]),
                   {**dict.fromkeys(("SpeedNeedle", ), ((288, 176), -130)), "PowerNeedle": ((70, 72), -130), "BatteryNeedle": ((506, 72), -130)},
                   warnings={"cup": (34, 522), "tire": (82, 522), "battery": (494, 522), "snow": (542, 522)}, warning_radius=17)

    def materials(self, theme):
        night = theme["shines"]
        return {"panel": kind("#54575f" if night else "#2a2b2f", 0, .72, more="m.colour*=.85+.3*noise(p.xy*.7);"), "rim": kind("#3d4047" if night else "#141517", 0, .5, .3), "sheet": kind("#b9bcbf", 1, .36, grain=3, amount=.10, painted=True)}

    def forged(self, theme, layout, all_up=False):
        """With all switches up, this is where the pictures of those that stand up are cut from."""
        full, cockpit, switches = layout.name == "full", COCKPITS[layout.name], COCKPITS[layout.name].switches
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.35))
        s.board("panel")
        for left, top, wide, high in cockpit.plates:
            s.box(left, top, wide, high, 0, 7, "sheet", 12 if full else 9, 2)
            for x in (left + 20, left + wide - 20) if full else (left + 11, left + wide - 11):
                for y in (top + 18, top + high - 18) if full else (top + high - 11,):
                    s.screw(x, y, 7 if full else 4, 7, "dark steel", (3 * x + y) % 180)
        for box in cockpit.boxes:
            self.trip_meter(s, *box)
        for dial, rim in zip((cockpit.speed, cockpit.power, cockpit.battery), (cockpit.rims[0], *cockpit.rims[1:] * 2)):
            s.sink(dial, theme, self.write, "rim", rim, 26 if full else 18)
        for dial in cockpit.twins:
            self.knurled(s, dial, theme)
        x, y, wide, _ = layout.limit
        s.ring(x + wide / 2, y + wide / 2, wide / 2 - 2, wide / 2 + (8 if full else 5), 0, 20 if full else 14, "rim", 4)
        s.disc(x + wide / 2, y + wide / 2, wide / 2 - 2, -6, 2, "cell", .5)
        self.counter_windows(s, layout, "steel", 3 if full else 2.6, lambda name: 32 if full and name in ("Odometer", "TripCounter") else 0)
        for x in switches.doors:
            s.round_hole(x, switches.lamp, switches.bulb, "steel", 4 if full else 3, 7)
            self.toggle(s, x, switches.pivot, all_up, switches.large)
        for x in switches.lights:
            s.round_hole(x, switches.lamp, layout.lamp_radius, "steel", 5 if full else 3.5, 7)
            self.toggle(s, x, switches.pivot, all_up, switches.large)
        for places, radius in (({name: layout.lamps[name] for name in WARNINGS} | layout.warnings, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for x, y in places.values():
                s.round_hole(x, y, radius, "dark steel", 5 if full else 3.5)
        left, top, wide, high = layout.gears
        for at in range(len(GEARS)):
            s.round_hole(left + (at + .5) * wide, top + high / 2, high * .42, "dark steel", 4 if full else 3)
        for x, y in cockpit.spots:
            s.parts.append((f"spot at {x}", "circle", (x, y, cockpit.spot)))
            s.disc(x, y, cockpit.spot, 0, 18, "steel", cockpit.spot * .3)
            s.disc(x, y, cockpit.spot * .76, 0, 20, "cell", 3)
        self.write_on(s, theme, layout, cockpit)
        return s

    def knurled(self, s, dial, theme):
        """One of two instruments that are screwed side by side onto the sheet, in a knurled black ring with a crown on top."""
        (x, y), r = dial.at, dial.radius
        s.box(x - 7, y - r - 24, 14, 18, 7, 24, "steel", 3, 2)
        s.sink(dial, theme, self.write, "rim", 8, 26, 2, 7)
        s.code.append(f"{{ vec2 e=q-{v2(x, y)}; h=U(h,vec2(ext(ring(e,{r + 6:.1f},{r + 12:.1f}+.8*sin(atan(e.y,e.x)*90.)),p.z,0.,27.,2.)*.7,{s.of('black')}.)); }}")

    def trip_meter(self, s, left, top, wide, high):
        """A black box with two knurled knobs on the side towards the driver."""
        s.box(left, top, wide, high, 0, 30, "black", 14, 5)
        x = left + wide + 10 if left < 800 else left - 10
        for y in (136, 250):
            s.code.append(f"{{ vec2 e=q-{v2(x, y)}; h=U(h,vec2(ext(box(e,vec2(9.,24.),3.),p.z,0.,18.+.8*cos(e.y*1.6),2.)*.7,{s.of('steel')}.)); }}")

    def toggle(self, s, x, y, up, k):
        """A switch with a round tip that stands up or hangs down."""
        way, low = -k if up else k, 7
        with s.near(x, y, 36 * k):
            s.ring(x, y, 6 * k, 15 * k, low - 4, low + 9 * k, "chrome", 2 * k)
            s.add(f"pipe(vec3(q,p.z-{low + 15 * k:.2f}),{v2(x, y)},{v2(x, y + 21 * way)},{5.5 * k:.2f})", "chrome")
            s.add(f"(length(vec3(q-{v2(x, y + 24 * way)},p.z-{low + 17 * k:.2f}))-{8.5 * k:.2f})", "chrome")

    def write_on(self, s, theme, layout, cockpit):
        switches, full = cockpit.switches, layout.name == "full"
        for x, text in zip(switches.doors, DOORS.values()):
            s.over += self.tape(text, (x, switches.tape), switches.tape_high, theme["tape"], 42 if full else 34)
        for x, text in zip(switches.lights, LIGHTS.values()):
            s.over += self.tape(text, (x, switches.tape), switches.tape_high, theme["tape"], switches.light_tape)
        for text, at in cockpit.tapes:
            s.over += self.tape(text, at, 21, theme["tape"])
        for text, at, colour, size in cockpit.words:
            s.over += self.label(text, at, theme[colour], size)
        names = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM"} if full else {"RangeCounter": "RANGE KM", "TripCounter": "TRIP KM", "Outside": "OUTSIDE \u00b0C"}
        for name, text in names.items():
            x, y, w, _ = layout.counters[name][1]
            s.over += self.label(text, (x + w / 2, y - (18 if full else 13)), theme["label"], 14 if full else 12)

    def tape(self, text, at, high, colour, wide=None):
        """A label from an embossing machine: white letters pressed into coloured plastic."""
        wide = wide or len(text) * high * .60 + high * .7
        left, top = at[0] - wide / 2, at[1] - high / 2
        strip = rect(left + 1.5, top + 2.5, wide, high, fill="#000", opacity=".45", rx=2) + rect(left, top, wide, high, fill=colour, rx=2) + rect(left, top, wide, 2, fill="#fff", opacity=".25")
        return strip + "".join(self.write(letter, (at[0] + (place - (len(text) - 1) / 2) * high * .60, at[1] + 1), high * .70, "#f4efe6", 700, 90) for place, letter in enumerate(text))

    def standing_up(self, layout, theme, x, wide, at):
        """The piece of the board around a switch as it stands up, drawn around the point at."""
        switches, size = COCKPITS[layout.name].switches, layout.size
        whole = self.forged(theme, layout, all_up=True).picture(f"rally-{layout.name}-{'Night' if theme['shines'] else 'Day'}-up", self.passes, tuple(self.fonts.values()))
        half = SWITCH_REACH * switches.large
        name = f"{layout.name}{round(x)}"
        soft = f'<filter id="soft-{name}"><feGaussianBlur stdDeviation="2"/></filter><mask id="switch-{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="600">' + rect(x - wide / 2 + 5, switches.pivot - half + 5, wide - 10, 2 * half - 10, fill="#fff", filter=f"url(#soft-{name})") + "</mask>"
        return f'<svg x="{x - wide / 2 - at[0]}" y="{switches.pivot - half - at[1]}" width="{wide}" height="{2 * half}" viewBox="{x - wide / 2} {switches.pivot - half} {wide} {2 * half}">{soft}<g mask="url(#switch-{name})">{shown(whole, 0, 0, *size)}</g></svg>'

    def size_of_lamp(self, name, radius):
        return COCKPITS[self.layout_of(radius).name].switches.light_box(radius)[1] if name in LIGHTS else super().size_of_lamp(name, radius)

    def lamp(self, name, radius, theme, on):
        drawn = super().lamp(name, radius, theme, on)
        if name not in LIGHTS:
            return drawn
        layout = self.layout_of(radius)
        switches, at = COCKPITS[layout.name].switches, layout.lamps[name]
        return moved(drawn, (0, switches.lamp - at[1])) + (self.standing_up(layout, theme, at[0], 2 * radius + 8, at) if on else "")

    def gear(self, letter, width, height, theme, chosen):
        sign = self.write(letter, (0, height * .03), height * .52, "#1a0c02" if chosen else theme["quiet"], 700, 95)
        return (shining(circle(0, 0, height * .42 - 1.5, fill="#ff9a2e")) if chosen else "") + sign

    def hands(self, layout, theme):
        light, night, cockpit, name = self.light(theme), theme["shines"], COCKPITS[layout.name], layout.name
        slim = lambda part, length, wide: hand(f"rally-{part}-{night}", length, wide, 7, light, theme["ink"], "satin", .9 if night else None, .18, .45)
        twins = {"TemperatureNeedle": hand(f"rally-outside-{night}", 62, 5, 7, light, "#ff8a1e" if night else "#ff6a14", "satin", .9 if night else None, .18, .45), "HourHand": slim("hour", 42, 6.5), "MinuteHand": slim("minute", 62, 5)} if cockpit.twins else {}
        orange = lambda part, r, wide: hand(f"rally-{name}-{part}-{night}", r * .88, r * wide, r * .10, light, "#ff8a1e" if night else "#ff6a14", "satin", .9 if night else None, .18, .45)
        return twins | {"SpeedNeedle": orange("speed", cockpit.speed.radius, .045), "PowerNeedle": orange("power", cockpit.power.radius, .062), "BatteryNeedle": orange("battery", cockpit.battery.radius, .062)}

    def bars(self, layout, theme):
        """The scale turns red from where the car is too fast, and the window with the speed gets a red frame once it is."""
        cockpit, k = COCKPITS[layout.name], 1 if layout.name == "full" else .8
        dial, power = cockpit.speed, cockpit.power
        x, y, w, h = layout.counters["Speed"][1]
        edge = 9 * k
        return {"LimitLine": self.red_scale(dial, (dial.edge, dial.edge - .055), dial.edge - .10, (1.6 * k, 3.6 * k), theme["hot"], band=(.975, 5 * k)),
                "TooFastSign": Bars([((x - 14, y - 14, w + 28, h + 28), "too_fast")], {"too_fast": shining(rect(14 - edge, 14 - edge, w + 2 * edge, h + 2 * edge, fill="none", stroke="#ff2a18", stroke_width=round(6 * k, 1), rx=6))})}

    def scene_for(self, layout, theme):
        """Seven rally lamps for the distance. An open door lights its lamp, its switch stands up, and its name turns red."""
        cockpit, full = COCKPITS[layout.name], layout.name == "full"
        switches, (middle, down), r = cockpit.switches, layout.window[0], cockpit.spot * .70
        cross = lambda x: path(f"M{x - r + 1} 0H{x + r - 1}M{x} {-r + 1}V{r - 1}", stroke="#0007", stroke_width=2 if full else 1.5)
        spot = lambda x, colour: circle(x, 0, r, fill=colour)
        spots = [x - middle for x, _ in cockpit.spots]
        at = layout.doors
        lamp = lambda x: shining(circle(x - at[0], switches.lamp - at[1], switches.bulb - .5, fill=OPEN))
        tape = lambda name, x: shining(self.tape(DOORS[name], (x - at[0], switches.tape - at[1]), switches.tape_high, OPEN_TAPE, 42 if full else 34))
        found = {name: lamp(x) + self.standing_up(layout, theme, x, 56 * switches.large, at) + tape(name, x) for name, x in zip(DOORS, switches.doors)}
        high = max(at[1] - switches.lamp + switches.bulb + 6, switches.tape - at[1] + switches.tape_high / 2 + 8)
        wide = switches.doors[-1] - switches.doors[0] + 58 * switches.large
        return Scene(self.shapes(theme), "".join(spot(x, theme["glass"]) + cross(x) for x in spots), "", found, [shining(spot(x, LIT)) + cross(x) for x in spots],
                     area=(spots[0] - cockpit.spot - 4, -cockpit.spot - 4, spots[-1] - spots[0] + 2 * cockpit.spot + 8, 2 * cockpit.spot + 8), doors_area=(-wide / 2, -high, wide, 2 * high))


if __name__ == "__main__":
    Rally().main(*sys.argv[1:])
