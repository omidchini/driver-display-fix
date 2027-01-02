"""Builds the jet look, after a sports car of 1990 whose dashboard came from a fighter jet, into build/jet/ui: one amber screen with thin plotted letters, sunk into brushed metal between keys and round breakers, and a car whose doors open."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import BARS, DEGREES, HARDEST, POWERS, SOFTEST, LitBench
from drawing import icon, light, path, rect, shining
from drawn_look import LAMP_COLOURS, Bars, Column, Layout, moved, with_flat_tire
from forge import kind, v2
from jet_car import TurnedCamera, drawn, opened
from number_drums import drum_behind, turned_away
from plotted import plotted
from round_window import Scene

WHEELS = Wheels("jet", {"speed": (68, 92), "panel_speed": (54, 64), "power": (19, 26), "panel_power": (14, 20), "value": (16, 22), "panel_value": (15, 20), "limit": (22, 30), "panel_limit": (19, 27), "drum": (21, 33)},
                {"Odometer": {at: "tenth" if at == 6 else "drum" for at in range(7)}, "TripCounter": {at: "tenth" if at == 4 else "drum" for at in range(5)}},
                {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .60)}, fades=True, turning=("Odometer", "TripCounter"))
RED, GREEN, STEPS = "#ff4a24", "#45d070", 7
POWER_STEPS, STEPS_BELOW = 48, 16
THEMES = {
    "Day": dict(main="#ffae3a", screen="#4a2904", dim="#8a5212", on_light="#3a1f03", label="#d8dad8", quiet="#8d8f8e", lamp_off="#7d8180", drum="#17181a", drum_ink="#efece2", tenth="#efece2", paper="#0a0705", sign_paper="#4a2904", sign_ink="#ffae3a", paper_glows=0, shines=False),
    "Night": dict(main="#ee9a30", screen="#331b02", dim="#6b3f0d", on_light="#2a1602", label="#b9bab6", quiet="#9a5f22", lamp_off="#5f6362", drum="#131416", drum_ink="#e2d8c0", tenth="#e2d8c0", paper="#0a0705", sign_paper="#331b02", sign_ink="#ee9a30", paper_glows=0, shines=True),
}
LIGHTS, SIGNS, WARNINGS = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake"), ("tire", "snow", "battery", "cup")
WORDS = {"low": "HEAD", "side": "PARK", "high": "HIGH", "fog": "FOG", "hold": "HOLD", "wheel": "STEER", "belt": "BELT", "brake": "BRAKE"}
STATES = "READY", "RUNNING", "NEUTRAL", "REVERSE"
CAMERAS = {"full": TurnedCamera(35, 30, 11, 41), "panel": TurnedCamera(35, 30, 11, 38)}


@dataclass
class Scale:
    """A thin upright line with marks to its left and an arrow that climbs on its right: its place, its foot and its top, the marks as (share, text), and the unit above it."""
    x: int
    foot: int
    top: int
    marks: list
    unit: str

    def at(self, share):
        return self.foot - (self.foot - self.top) * share


@dataclass
class Cockpit:
    """What one form has: the screen, its frame line as (top, foot, left, right), the scales, the rail of the power as (x, foot, top), the size of its flag, the gap as (x, foot, step, width), the size of the writing,
    the words as (text, at, height, anchor), and half the width and height of each key."""
    screen: tuple
    lines: tuple
    scales: dict
    power: tuple
    flag: tuple
    gap: tuple
    size: float
    words: list
    keys: dict


PERCENT = [(at / 5, 20 * at) for at in range(6)]
COCKPITS = {
    "full": Cockpit((356, 76, 888, 392), (116, 426, 422, 1178), {"BatteryColumn": Scale(500, 366, 166, PERCENT, "%"), "TemperatureColumn": Scale(606, 366, 166, DEGREES, "DEG C"), "TireColumn": Scale(712, 366, 166, BARS, "BAR")},
                    (1060, 404, 160), (92, 40), (1194, 388, 38, 34), 14.5,
                    [("KM", (558, 97), 15, "middle"), ("BATTERY", (490, 389), 12, "middle"), ("OUTSIDE", (596, 389), 12, "middle"), ("TIRES", (702, 389), 12, "middle"), ("KM/H", (866, 225), 11, "middle"), ("MAX", (788, 258), 14, "middle"), ("KW", (1060, 136), 13, "middle"), ("GAP", (1211, 138), 12, "middle")],
                    {"lamp": (56, 50), "warning": (56, 29), "turn": (114, 32)}),
    "panel": Cockpit((16, 14, 544, 364), (46, 342, 68, 508), {}, (404, 322, 84), (82, 34), (518, 316, 36, 30), 12,
                     [("KM", (166, 31), 12, "middle"), ("KM/H", (160, 138), 10, "middle"), ("MAX", (290, 78), 11, "middle"), ("KW", (404, 62), 11, "middle"), ("GAP", (533, 62), 9.5, "middle"), ("BATTERY", (112, 326), 9, "middle"), ("OUTSIDE", (208, 326), 9, "middle"), ("TIRES", (306, 326), 9, "middle"),
                      ("%", (140, 303), 11, "middle"), ("C", (236, 303), 11, "middle"), ("BAR", (332, 303), 8.5, "middle")],
                     {"lamp": (31, 27), "warning": (43, 24), "turn": (46, 24)}),
}


def side_by_side(names, middle, step, y, in_a_row=8, down=0):
    return {name: (round(middle + (at % in_a_row - (min(in_a_row, len(names)) - 1) / 2) * step), y + at // in_a_row * down) for at, name in enumerate(names)}


class Jet(LitBench):
    name, title, fonts, themes, wheels = "jet", "AFTERBURNER", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"temperature -20 40 1 tire {SOFTEST} {HARDEST} 1"
    speed_ink, lamps_reach = "main", 1.35
    front, quiet, mark, behind_chosen, sidebar_board = "#e4e6e0", "#a9aca6", "#ffae3a", "#ffae3a20", "hood"
    sidebar_trim, tile_view = "collar", (356, 70, 712)
    full = Layout("full", FULL, WHEELS.places(Speed=((866, 169), "speed"), SpeedLimit=((866, 258), "limit"), PowerCounter=((1112, 282), "power"), Battery=((490, 410), "value"), Outside=((596, 410), "value"), TireCounter=((702, 410), "value"), RangeCounter=((504, 97), "value"), Clock=((1068, 97), "value"),
                                              Odometer=((163, 542), "drum"), TripCounter=((1437, 542), "drum")),
                  side_by_side(LIGHTS, 163, 126, 166, 2, 120) | side_by_side(SIGNS, 1437, 126, 166, 2, 120), 30, {"left": (163, 438), "right": (1437, 438)}, 30, (822, 237, 88, 42), (359, 119, 62, 76), ((1211, 274), 130), (868, 350),
                  upright=True, from_above=True, warnings=side_by_side(WARNINGS, 800, 138, 530), warning_radius=24)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((160, 96), "panel_speed"), SpeedLimit=((290, 104), "panel_limit"), PowerCounter=((450, 203), "panel_power"), Battery=((106, 303), "panel_value"), Outside=((202, 303), "panel_value"), TireCounter=((294, 303), "panel_value"), RangeCounter=((126, 31), "panel_value"),
                                                 Clock=((438, 31), "panel_value"), TripCounter=((288, 556), "drum")),
                   side_by_side(LIGHTS + SIGNS, 288, 70, 424), 20, {"left": (58, 492), "right": (518, 492)}, 20, (252, 85, 76, 38), (18, 48, 48, 73), ((533, 206), 120), (226, 210), upright=True, from_above=True, warnings=side_by_side(WARNINGS, 288, 92, 492), warning_radius=18)

    def shapes(self, theme):
        return super().shapes(theme) + light("fine", 1.3)

    def materials(self, theme):
        return {"hood": kind("#26282b", 0, .55, .22), "panel": kind("#5b6167", 1, .44, grain=3, amount=.08), "side": kind("#1d1f21", 0, .5, .3), "key": kind("#101113", 0, .34, .5), "rim": kind("#0c0d0e", 0, .4, .3), "knob": kind("#17181a", .3, .34, .4), "collar": kind("#8b8f93", 1, .30)}

    def forged(self, theme, layout):
        full, place = layout.name == "full", COCKPITS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.3))
        s.board("side", "noise(q*.7)*.3")
        x, y, w, h = place.screen
        if full:
            s.code.append(f"h=U(h,vec2(ext(q.y-26.,p.z,-10.,40.,24.)*.7,{s.of('hood')}.));")
            for left, wide, metal in ((10, 306, "side"), (326, 948, "panel"), (1284, 306, "side")):
                s.box(left, 46, wide, 544, -6, 8, metal, 4, 2)
                for a in (left + 14, left + wide - 14):
                    for b in (62, 574):
                        s.screw(a, b, 8, 8, "dark steel", (a * 7 + b) % 180)
        else:
            s.box(4, 4, 568, 592, -6, 8, "panel", 6, 2)
        s.code.append(f"h.x=max(h.x,-ext(box(q-vec2({x + w / 2:.1f},{y + h / 2:.1f}),vec2({w / 2 + 6:.1f},{h / 2 + 6:.1f}),12.),p.z,-10.,90.,3.));")
        s.box(x - 6, y - 6, w + 12, h + 12, -14, -8, "rim", 12, 1)
        self.keys(s, layout, place, full)
        for name in {"Odometer", "TripCounter"} & layout.counters.keys():
            s.drum_window(layout.counters[name][1], "collar", 3, 8)
        s.over += self.on_the_screen(theme, layout, place) + self.beside_it(theme, layout, place, full)
        return s

    def keys(self, s, layout, place, full):
        """The lights have square keys. What else shines has round breakers on the wide screen."""
        for group, places in (("lamp", layout.lamps), ("warning", layout.warnings), ("turn", layout.turns)):
            half_wide, half_high = place.keys[group]
            for name, (x, y) in places.items():
                if full and name in SIGNS:
                    s.disc(x, y, 47, 0, 14, "collar", 3)
                    s.code.append(f"{{ vec2 e=q-{v2(x, y)}; float a=atan(e.y,e.x); h=U(h,vec2(ext(length(e)-38.-1.1*cos(a*36.),p.z,0.,30.,4.)*.7,{s.of('knob')}.)); }}")
                else:
                    s.key(x, y, 2 * half_wide - 6, 2 * half_high - 6, "rim", 18, "key")

    def on_the_screen(self, theme, layout, place):
        """What never changes: the lines, the scales, and every sign that is off."""
        amber, dim, (x, y, w, h), (top, foot, left, right) = theme["main"], theme["dim"], place.screen, place.lines
        found = f'<defs><radialGradient id="amber" cx=".42" cy=".45" r=".75"><stop offset="0" stop-color="{theme["screen"]}"/><stop offset="1" stop-color="{theme["screen"]}" stop-opacity=".72"/></radialGradient></defs>' + rect(x, y, w, h, fill="#0d0601", rx=9) + rect(x, y, w, h, fill="url(#amber)", rx=9)
        drawn = f"M{x + 3} {top}H{x + w - 3}M{left} {top}V{foot}M{right} {top}V{foot}M{x + 3} {foot}H{x + w - 3}"
        writing = "".join(plotted(text, at, size, amber, anchor=anchor) for text, at, size, anchor in place.words)
        for scale in place.scales.values():
            drawn += f"M{scale.x} {scale.top}V{scale.foot}" + "".join(f"M{scale.x - 11} {scale.at(share):.1f}H{scale.x}" for share, _ in scale.marks)
            writing += plotted(scale.unit, (scale.x - 10, 139), 13, amber) + "".join(plotted(text, (scale.x - 17, scale.at(share)), 13.5, amber, anchor="end") for share, text in scale.marks)
        rail, low, high = place.power
        at = lambda share: low - (low - high) * share
        drawn += f"M{rail} {high}V{low}" + "".join(f"M{rail} {at(step / 16):.1f}h{-16 if step % 2 == 0 else -8}" for step in range(17))
        writing += "".join(plotted(text, (rail - 22, at(share)), place.size - 1, amber, anchor="end") for share, text in POWERS)
        found += shining(path(drawn, fill="none", stroke=amber, stroke_width=2.2, stroke_linecap="square") + writing, "fine")
        return found + "".join(self.state(text, layout, dim) for text in STATES)

    def state_box(self, text, layout):
        """The four states stand in a row at the foot of the screen."""
        (x, y, w, h), foot = COCKPITS[layout.name].screen, COCKPITS[layout.name].lines[1]
        step = w // len(STATES)
        return x + STATES.index(text) * step, foot + 2, step, y + h - foot - 3

    def state(self, text, layout, colour):
        x, y, w, h = self.state_box(text, layout)
        slope = h * .68
        return path(f"M{x + 6 + slope:.1f} {y + h - 4}V{y + 2}L{x + 6} {y + h - 4}Z", fill=colour) + plotted(text, (x + 12 + slope, y + h / 2), h * (.42 if layout.name == "full" else .36), colour, anchor="start")

    def shining_signs(self, layout, theme):
        lit = {text.title(): (self.state_box(text, layout), self.middle_of(self.state_box(text, layout), self.state(text, layout, self.warning(theme) if text == "NEUTRAL" else theme["main"]))) for text in STATES}
        return super().shining_signs(layout, theme) | lit | {"PowerFlag": (self.flag_box(layout), self.flag(layout, theme))}

    def middle_of(self, box, content):
        x, y, w, h = box
        return moved(shining(content, "fine"), (-x - w / 2, -y - h / 2))

    def flag_box(self, layout):
        """Around the number of the power. The helper moves both along the rail."""
        rail, low, high = COCKPITS[layout.name].power
        wide, tall = COCKPITS[layout.name].flag
        return rail, (low + high - tall) // 2, wide, tall

    def flag(self, layout, theme):
        wide, tall = COCKPITS[layout.name].flag
        x, y = wide / 2 - 4, tall / 2 - 4
        return shining(path(f"M{4 - wide / 2} 0l{y} {-y}H{x}V{y}H{4 - wide / 2 + y}Z", fill=theme["screen"], stroke=theme["main"], stroke_width=2.6), "fine")

    def rails(self, layout):
        rail, low, high = COCKPITS[layout.name].power
        return {"PowerRail": (rail, high, 1, low - high)}

    def beside_it(self, theme, layout, place, full):
        ink, found = theme["label"], ""
        labels = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM"}
        for name in labels.keys() & layout.counters.keys():
            x, y, w, h = layout.counters[name][1]
            found += self.label(labels[name], (x + w / 2, y + h + 13), ink, 12)
        for name, x in (("LIGHTS", 163), ("SYSTEMS", 1437)) if full else ():
            half, y = len(name) * 5.4 + 8, 88
            found += path(f"M{x - 127} {y + 7}V{y}H{x - half}M{x + half} {y}H{x + 127}V{y + 7}", fill="none", stroke=ink, stroke_width=1.5) + self.write(name, (x, y), 13.5, ink, 600, 104)
        return found

    def lit(self, sign, height, colour, size, weight):
        """A single stroke is no area, and only on an area can light lie."""
        return shining(rect(-height / 2, -height / 2, height, height, opacity=0) + plotted(sign, (0, 0), height * size, colour, height * weight), "fine")

    def number(self, sign, width, height, theme, face):
        if face in ("drum", "tenth"):
            return self.write(sign, (0, height * .03), height * .80, theme["drum_ink"], 600, 92)
        large = height > 60
        return self.lit(sign, height, theme["main"], *((.84, .075) if large else (.72, .085)))

    def wheel(self, width, height, theme, face):
        return drum_behind(width, height, theme["drum"]) if face in ("drum", "tenth") else ""

    def between(self, sign, kind_, width, height, theme):
        return self.write(sign, (0, height * .03), height * .80, theme["drum_ink"], 600, 92) if height == WHEELS.sizes["drum"][1] else self.lit(sign, height, theme["main"], .72, .10)

    def roundness(self, width, height):
        return turned_away(width, height)

    def limit(self, width, height, theme, known):
        frame = rect(3 - width / 2, 3 - height / 2, width - 6, height - 6, fill=theme["screen"], stroke=RED if known else theme["dim"], stroke_width=2.8)
        return shining(frame, "fine") if known else frame

    def form_of(self, name, radius):
        """The group of a lamp and the form it belongs to, told by its radius."""
        for form in ("full", "panel"):
            layout = getattr(self, form)
            for group, places, size in (("lamp", layout.lamps, layout.lamp_radius), ("warning", layout.warnings, layout.warning_radius), ("turn", layout.turns, layout.turn_radius)):
                if name in with_flat_tire(places) and size == radius:
                    return form, group
        raise KeyError(name)

    def lamp(self, name, radius, theme, on):
        """The keys carry a sign, and those on the wide screen a word above it."""
        form, group = self.form_of(name, radius)
        colour = LAMP_COLOURS[name] if on else theme["lamp_off"]
        if group != "lamp" or form == "panel":
            return super().lamp(name, radius * (1.05 if group == "turn" else 1), theme, on)
        size, down = (17, 15) if name in LIGHTS else (11.5, 8)
        sign = self.write(WORDS[name], (0, -24 if name in LIGHTS else -18), size, colour if on else theme["quiet"], 700, 96) + icon(name, (0, down), 46 if name in LIGHTS else 36, colour)
        return shining(sign) if on else sign

    def gear(self, letter, width, height, theme, chosen):
        sign = lambda colour: plotted(letter, (0, 0), height * .43, colour, height * .045)
        return shining(rect(-width / 2 + 1, -height / 2 + 1, width - 2, height - 2, fill=theme["main"]), "fine") + sign(theme["on_light"]) if chosen else shining(sign(theme["main"]), "fine")

    def columns(self, layout, theme):
        """An arrow on a strip, which slides along each scale."""
        found, room, wide = {}, 14, 26
        for name, scale in COCKPITS[layout.name].scales.items():
            way = scale.foot - scale.top
            tall, y = way + 2 * room, way + room
            found[name] = Column((scale.x + 3, scale.top - room, wide, tall), tall + way, shining(path(f"M{wide - 7} {y - 9}L7 {y}L{wide - 7} {y + 9}", fill="none", stroke=theme["main"], stroke_width=4, stroke_linejoin="round"), "fine"))
        return found

    def bars(self, layout, theme):
        """The rail of the power fills from zero, green while the car charges."""
        rail, low, high = COCKPITS[layout.name].power
        room, middle, half, places, drawn = 5, (low + high) / 2, (low - high) / 2, [], {}
        for step in range(POWER_STEPS):
            near, far = ((STEPS_BELOW - step) / STEPS_BELOW, (STEPS_BELOW - step - 1) / STEPS_BELOW) if step < STEPS_BELOW else (-(step - STEPS_BELOW + 1) / (POWER_STEPS - STEPS_BELOW), -(step - STEPS_BELOW) / (POWER_STEPS - STEPS_BELOW))
            top, foot = sorted((middle + half * near, middle + half * far))
            first, last = math.floor(top) - room, math.ceil(foot) + room
            places.append(((rail - 4 - room, first, 8 + 2 * room, last - first), f"power_{step}"))
            drawn[f"power_{step}"] = shining(rect(room, round(top - first, 2), 8, round(foot - top, 2), fill=GREEN if step < STEPS_BELOW else theme["main"]), "fine")
        return {"PowerStep": Bars(places, drawn)}

    def scene_for(self, layout, theme):
        """The car stands on the screen, and the distance is a small ladder beside the lines."""
        place, camera, k = COCKPITS[layout.name], CAMERAS[layout.name], layout.window[1] / 100
        line = 1.8 if layout.name == "full" else 1.5
        scaled = lambda content: f'<g transform="scale({1 / k:.4f})">{content}</g>'
        doors = {name: scaled(leaf) for name, leaf in opened(camera, RED, line * 1.1).items()}
        (middle, height), (left, foot, step, wide) = layout.window[0], place.gap
        rung = lambda at, colour: scaled(rect(left - middle, foot - at * step - 6 - height, wide, 11, fill=colour, rx=1))
        room = (-118, -70, 236, 141) if layout.name == "full" else (-118, -62, 236, 130)
        tall = STEPS * step
        return Scene(self.shapes(theme), "".join(rung(at, theme["dim"]) for at in range(STEPS)), scaled(drawn(camera, theme["main"], theme["screen"], line)), doors, [shining(rung(at, theme["main"]), "fine") for at in range(STEPS)],
                     area=tuple(size / k for size in (-wide / 2 - 4, -tall / 2, wide + 8, tall)), doors_area=tuple(size / k for size in room))


if __name__ == "__main__":
    Jet().main(*sys.argv[1:])
