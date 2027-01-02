"""Builds the speedboat look, after varnished motor boats of the 1960s, into build/speedboat/ui: a dashboard of golden wood with a chrome edge on the dark, polished side of a hull, turquoise dials, and a chrome gate with a red lever for the gears."""
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, FREEZING, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, door_places
from drawing import circle, rect, shining
from drawn_look import Layout
from forge import Forge, hand, kind, linear_colour, shown, v2
from round_window import Scene

WHEELS = Wheels("speedboat", {"speed": (42, 62), "panel_speed": (33, 50), "value": (24, 37), "small": (20, 31), "limit": (17, 31), "panel": (18, 29), "panel_small": (13, 21), "panel_limit": (15, 27)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
STEPS = 7
LIT = "#8ff2e4"
THEMES = {
    "Day": dict(paper="#128c97", ink="#ffffff", middle="#f4f0e2", on_middle="#123438", label="#fff3d6", on_wood="#fff0cc", digit="#f4f0e2", digit_tenth="#8a1d10", drum="#26262a", drum_tenth="#f4f0e2", sign_paper="#f4f0e2", sign_ink="#123438", quiet="#7d9292", lamp_off="#62706f", bar="#2f4b4c",
                wood=("#2c0c06", "#7c3216"), dashboard=("#5a230b", "#c8742a"), paper_glows=0, shines=False),
    "Night": dict(paper="#0c6f78", ink="#e8fbf6", middle="#8fc4bd", on_middle="#0a2427", label="#f0d9a8", on_wood="#e3c48e", digit="#e6f6ea", digit_tenth="#8a1d10", drum="#17191c", drum_tenth="#b9cfc4", sign_paper="#bcd9d0", sign_ink="#0a2427", quiet="#61797a", lamp_off="#62706f", bar="#243f41",
                  wood=("#200905", "#562310"), dashboard=("#4a1d0a", "#b0662a"), paper_glows=.40, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]


# Varnished mahogany: every plank has its own shade, with long fibres, short dark pores, and a narrow joint to the next one.
MAHOGANY = """float plank=floor((p.y+8.)/60.),across=mod(p.y+8.,60.); float fibre=noise(vec2(p.y*.9+plank*17.,p.x*.010+plank*5.))*.6+noise(vec2(p.y*2.1,p.x*.022+plank))*.4;
 float ribbon=noise(vec2(p.y*.07+plank*3.1,p.x*.022+plank*9.)),pore=smoothstep(.70,.92,noise(vec2(p.y*1.5+plank*7.,p.x*.055+plank*3.)));
 m.colour=mix(vec3(%s),vec3(%s),clamp(.18+.62*fibre+.34*(ribbon-.5)+.34*(hash(vec2(plank,7.))-.5),0.,1.))*(1.-.38*pore); if(min(across,60.-across)<1.) m.colour=vec3(%s);"""


def mahogany(dark, light):
    return kind(dark, 0, .12, .45, more=MAHOGANY % tuple(",".join(map(str, linear_colour(colour))) for colour in (dark, light, "#160604")))


# The dashboard is one broad sheet of golden wood without joints, under thick varnish.
VENEER = """float fibre=noise(vec2(p.y*.55,p.x*.006))*.55+noise(vec2(p.y*1.7+9.,p.x*.016))*.45,flame=cloud(vec2(p.x*.0045,p.y*.021)+3.);
 m.colour=mix(vec3(%s),vec3(%s),clamp(.30+.42*fibre+1.05*(flame-.5),0.,1.)); m.colour*=1.-.30*smoothstep(.72,.95,noise(vec2(p.y*1.3,p.x*.05)));"""


def veneer(dark, light):
    return kind(dark, 0, .07, 1, more=VENEER % tuple(",".join(map(str, linear_colour(colour))) for colour in (dark, light)))


@dataclass
class Dashboard:
    """Its dials, with the large one first, and its shape: a long board as (middle, half its width, half its height, corner), and the circle around the large dial, into which it swells."""
    dials: list
    board: tuple
    swell: int
    melt: int
    rim: int


@dataclass
class Gate:
    """The chrome frame around the gears: its middle, and half its width and height."""
    at: tuple
    half: tuple


DASHBOARDS = {
    "full": Dashboard([Dial((800, 250), 186, SPEEDS, 48, size=25, written_at=.69, edge=.96), Dial((424, 258), 132, POWERS, 32, size=22, written_at=.69, edge=.95), Dial((1176, 258), 132, CHARGES, 20, size=22, written_at=.69, red=(0, .15)),
                       Dial((156, 284), 82, HOURS, 60, sweep=180, size=18, written_at=.69), Dial((1444, 284), 82, DEGREES, 12, size=15, written_at=.69, blue=FREEZING)], ((800, 258), 752, 150, 120), 212, 60, 20),
    "panel": Dashboard([Dial((288, 176), 142, SPEEDS, 48, size=20, written_at=.69, edge=.96), Dial((98, 330), 66, [POWERS[at] for at in (0, 2, 4, 6, 8)], 16, size=14, written_at=.69), Dial((478, 330), 66, CHARGES, 20, size=14, written_at=.69, red=(0, .15))], ((288, 330), 274, 84, 78), 170, 40, 15),
}
GATES = {"full": Gate((800, 538), (160, 46)), "panel": Gate((288, 540), (112, 40))}
MIDDLE = .52
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")
SIGN = -100, -45, 200, 90
RAISED = 28


def gears_in(gate, step, high):
    return gate.at[0] - 2 * step, gate.at[1] - high // 2, step, high


class Speedboat(Bench):
    name, title, fonts, themes, wheels = "speedboat", "SPEEDBOAT", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, limit_to_the_end = "Josefin", 700, True
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 260 battery 0 100 260 temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#fff0cc", "#ecd9ae", "#5fe0d4", "#00000050"
    sidebar_trim, tile_view = "chrome", (580, 46, 440)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 306), "speed"), SpeedLimit=((800, 386), "limit"), PowerCounter=((424, 296), "value"), Battery=((1176, 296), "value"), TripCounter=((1380, 150), "small"), Odometer=((220, 150), "small"), RangeCounter=((1176, 342), "value")),
                  {name: (first + at * 58, 538) for first, names in ((296, LOW), (1130, HIGH)) for at, name in enumerate(names)}, 21, {"left": (520, 52), "right": (1080, 52)}, 29, (764, 350, 72, 72), gears_in(GATES["full"], 64, 72), ((1446, 538), 110), (154, 538),
                  {"SpeedNeedle": ((800, 250), -130), "PowerNeedle": ((424, 258), -130), "BatteryNeedle": ((1176, 258), -130), "TemperatureNeedle": ((1444, 284), -130), "HourHand": ((156, 284), 0), "MinuteHand": ((156, 284), 0)},
                  warnings={"snow": (528, 538), "battery": (586, 538), "cup": (1014, 538), "tire": (1072, 538)}, warning_radius=21)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 218), "panel_speed"), SpeedLimit=((288, 279), "panel_limit"), PowerCounter=((98, 376), "panel_small"), Battery=((478, 376), "panel_small"), TripCounter=((288, 384), "panel"), RangeCounter=((508, 70), "panel"), Outside=((68, 70), "panel")),
                   {name: (288 + side * (24 + at * 48), 456) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 17, {"left": (60, 158), "right": (516, 158)}, 26, (258, 249, 60, 60), gears_in(GATES["panel"], 44, 62), ((490, 540), 78), (86, 540),
                   {"SpeedNeedle": ((288, 176), -130), "PowerNeedle": ((98, 330), -130), "BatteryNeedle": ((478, 330), -130)},
                   warnings={"snow": (72, 456), "battery": (24, 456), "cup": (504, 456), "tire": (552, 456)}, warning_radius=17)

    def materials(self, theme):
        return {"hull": mahogany(*theme["wood"]), "dashboard": veneer(*theme["dashboard"])}

    def forged(self, theme, layout):
        full, dashboard = layout.name == "full", DASHBOARDS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.25))
        s.board("hull")
        self.dashboard(s, dashboard)
        for at, dial in enumerate(dashboard.dials):
            s.sink(dial, theme, self.write, "chrome", dashboard.rim if not at else dashboard.rim * .7, 17 if full else 13, 6, RAISED)
            s.lit_paper(circle(*dial.at, dial.radius * MIDDLE, fill=theme["middle"]), theme)
            s.print("".join(self.titles_in(dial, at, full, theme)), shines=True)
        on_wood = () if full else ("RangeCounter", "Outside")
        in_dials = ("Speed", "PowerCounter", "Battery") + (("RangeCounter",) if full else ())
        self.counter_windows(s, layout, "chrome", 3 if full else 2.4, lambda name: 0 if name in on_wood else RAISED - 6 if name in in_dials else RAISED)
        self.gate(s, GATES[layout.name])
        self.lamp_holes(s, layout, "chrome", 5 if full else 4)
        k = layout.window[1] / 100
        for x, y in (layout.doors, layout.window[0]):
            left, top, wide, high = x + SIGN[0] * k, y + SIGN[1] * k, SIGN[2] * k, SIGN[3] * k
            s.parts.append((f"sign at {x}", "box", (left, top, wide, high)))
            s.box(left, top, wide, high, 0, 18, "chrome", 18 * k, 6 * k)
            s.box(left + 10 * k, top + 10 * k, wide - 20 * k, high - 20 * k, 0, 20, "cell", 10 * k, 1.5)
        for name, text in {"TripCounter": "TRIP KM", "Odometer": "TOTAL KM", "RangeCounter": "" if full else "RANGE KM", "Outside": "OUTSIDE \u00b0C"}.items():
            if name in layout.counters:
                x, y, w, _ = layout.counters[name][1]
                s.over += self.label(text, (x + w / 2, y - 13), theme["on_wood" if name in on_wood else "label"], 12 if full else 13)
        return s

    def titles_in(self, dial, at, full, theme):
        x, y = dial.at
        if not at:
            yield self.write("KM / H", (x, y - dial.radius * .28), 17 if full else 14, theme["on_middle"])
        elif at < 3:
            yield self.write(("POWER", "BATTERY %")[at - 1] if full else ("KW", "%")[at - 1], (x, y - dial.radius * .32), 13 if full else 14, theme["on_middle"])
            if full:
                yield self.write(("KW", "RANGE KM")[at - 1], (x, y + (82, 117)[at - 1]), (17, 11)[at - 1], theme["ink"])
        elif at == 4:
            yield self.write("\u00b0C", (x, y + dial.radius * .36), 14, theme["on_middle"])

    def dashboard(self, s, board):
        """Golden wood with a chrome edge, which swells around the dial of the speed."""
        (middle, across, down, corner), hub = board.board, board.dials[0].at
        shape = lambda more: f"smin(box(q-{v2(*middle)},{v2(across + more, down + more)},{corner + more}.),length(q-{v2(*hub)})-{board.swell + more}.,{board.melt}.)"
        s.code.append(f"h=U(h,vec2(ext({shape(12)},p.z,0.,24.,9.)*.8,{s.of('chrome')}.)); h=U(h,vec2(ext({shape(0)},p.z,0.,{RAISED}.,8.)*.8,{s.of('dashboard')}.));")

    def gate(self, s, gate):
        (x, y), (wide, high) = gate.at, gate.half
        s.parts.append(("gate", "box", (x - wide, y - high, 2 * wide, 2 * high)))
        s.box(x - wide, y - high, 2 * wide, 2 * high, 0, 18, "chrome", high - 2, 8)
        s.box(x - wide + 12, y - high + 11, 2 * wide - 24, 2 * high - 22, 0, 20, "cell", high - 13, 2)
        s.box(x - wide * .78, y + high * .30, wide * 1.56, 8, 0, 23, "chrome", 4, 2)

    def gear(self, letter, width, height, theme, chosen):
        """A red ball on a chrome rail stands below the chosen letter."""
        sign = self.write(letter, (0, -height * .18), height * .46, LIT if chosen else theme["quiet"])
        if not chosen:
            return sign
        size, r = (int(width), int(height)), height * .20
        s = Forge(size, dict(self.light(theme), eye="700."), {"ball": kind("#c01a10", 0, .08, 1)}, exposure=1.2)
        hub = width / 2, height / 2 + GATES["full" if width > 50 else "panel"].half[1] * .30 + 4
        s.ring(*hub, r * .6, r * .95, 0, 14, "chrome", 3)
        s.add(f"length(vec3(q-{v2(*hub)},p.z-{r * 1.2:.1f}))-{r:.1f}", "ball")
        ball = shown(s.picture(f"speedboat-ball-{int(width)}-{theme['shines']}", 60, cut=True), 0, 0, *size)
        return f'<g transform="translate({-width / 2} {-height / 2})">{ball}</g>' + shining(sign)

    def hands(self, layout, theme):
        light, night, dashboard, name = self.light(theme), theme["shines"], DASHBOARDS[layout.name], layout.name
        red = lambda part, length, wide, hub, tail=.17: hand(f"speedboat-{name}-{part}-{night}", length, wide, hub, light, "#ff5a26" if night else "#d8281a", "chrome", .9 if night else None, tail, .35)
        speed, *others = (dial.radius for dial in dashboard.dials)
        found = {"SpeedNeedle": red("speed", speed * .88, speed * .045, speed * .085)}
        for part, r in zip(("Power", "Battery"), others):
            found[f"{part}Needle"] = red(part.lower(), r * .86, r * .05, r * .09)
        if name == "full":
            found |= {"HourHand": red("hour", 43, 5.6, 7, .12), "MinuteHand": red("minute", 67, 4.4, 7, .12), "TemperatureNeedle": red("outside", 68, 4.2, 7)}
        return found

    def scale_line(self, ends, wide, colour):
        """Red would flicker on turquoise, so from the limit on only the edge of the dial turns red."""
        return ""

    def scale_number(self, text, at, size, colour):
        return ""

    def bars(self, layout, theme):
        dial, power, *_ = DASHBOARDS[layout.name].dials
        wide = dial.radius * .058
        return {"LimitLine": self.red_scale(dial, (dial.edge, dial.edge - .055), dial.edge - .10, (1, 1), "#f0301c", band=(.972, wide))}

    def scene(self, theme):
        """Letters for the doors, and seven bars that rise with the distance, in two frames of the same size."""
        places = door_places(56, 34)
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + 3), 27, colour)
        bar = lambda step, colour: rect(-78 + step * 23, 27 - 14 - step * 5.6, 16, 14 + step * 5.6, fill=colour, rx=3)
        behind = "".join(bar(step, theme["bar"]) for step in range(STEPS)) + self.label("GAP", (-56, -18), LIT if theme["shines"] else "#cfeeea", 15)
        return Scene(self.shapes(theme), behind, "".join(sign(name, theme["quiet"]) for name in places), {name: self.alarm(DOORS[name], (places[name][0], places[name][1]), (50, 31)) for name in places}, [shining(bar(step, LIT)) for step in range(STEPS)], area=(-88, -34, 176, 68))


if __name__ == "__main__":
    Speedboat().main(*sys.argv[1:])
