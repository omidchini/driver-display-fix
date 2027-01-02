"""Builds the bead look, after American cars of the late 1930s, into build/bead/ui: no hand for the speed but a bead of clear glass that runs around the dial and takes the colour of the band below it, with half round dials in butterscotch plastic."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DEGREES, DOORS, MOST_SPEED, POWERS, SPEEDS, Bench, Dial, bent, door_places
from drawing import circle, rect, shining, ticks
from drawn_look import Layout
from forge import Hand, hand, kind, made_hand, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("bead", {"speed": (42, 66), "panel_speed": (30, 47), "value": (25, 40), "small": (22, 36), "limit": (16, 34), "panel": (18, 29), "panel_limit": (12, 26)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
GREEN, AMBER, RED = "#35b552", "#ffa61e", "#f2371c"
STEPS = 7
DOOR_PLACES = door_places(56, 40)
THEMES = {
    "Day": dict(paper="#f0e3c4", ink="#3a2413", label="#f0e3c4", on_ledge="#2c1a0c", digit="#3a2413", digit_tenth="#8a1d10", drum="#f0e3c4", drum_tenth="#f6efdc", sign_paper="#f6efdc", sign_ink="#2a170a", quiet="#b39c74", lamp_off="#75695a", lacquer="#5d1a20", plastic="#c9a86a", bead_off="#3a2a18", band=.80, paper_glows=0, shines=False),
    "Night": dict(paper="#dcbd84", ink="#2a170a", label="#ecd9ae", on_ledge="#f0dcae", digit="#2a170a", digit_tenth="#8a1d10", drum="#dcbd84", drum_tenth="#e6d2a4", sign_paper="#e6d2a4", sign_ink="#2a170a", quiet="#a8926a", lamp_off="#6a5f50", lacquer="#3b0f14", plastic="#8f6f3c", bead_off="#2c2012", band=.85, paper_glows=.52, shines=True),
}
HOURS = [((hour / 12 + .5) % 1, hour or 12) for hour in (0, 3, 6, 9)]
SWEEP, FAN = 135, 88
TRACK, BEAD = 196, 18
BANDS = (0, 50, GREEN), (50, 130, AMBER), (130, MOST_SPEED, RED)


@dataclass
class Dashboard:
    """The large dial as its hub and scale, the half round ones as the middle between both hubs, how far they stand from it, and their scale, and where the ledge begins."""
    hub: tuple
    scale: float
    halves: tuple
    away: int
    half_scale: float
    ledge: int


DASHBOARDS = {"full": Dashboard((800, 264), 1, (800, 264), 440, 1, 498), "panel": Dashboard((288, 172), .66, (288, 380), 184, .60, 516)}
CLOCK, THERMOMETER = (104, 264), (1496, 264)
SPEED_DIAL = Dial((0, 0), 1, SPEEDS, 48, sweep=SWEEP)
# The red scale: where the lines and the numbers stand, as shares of the radius of the paper.
PAPER, LINES, WRITTEN_AT = 224, (.790, .7455, .7188), .589
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


def strung(step):
    """The beads for the distance hang on a wire."""
    return (step - 3) * 27, 12


def glass_bead(x, y, r, colour, lit):
    """What lies over a bead that shines: a light spot in the glass."""
    return circle(x, y, r, fill=colour) + circle(x - r * .3, y - r * .34, r * .30, fill="#fff8e0" if lit else "#fff", opacity=.75 if lit else .14)


class Bead(Bench):
    name, title, fonts, themes, wheels = "bead", "BEAD", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, label_size = "Josefin", 700, 14
    limit_to_the_end = True
    dials = f"speed 0 {MOST_SPEED} {2 * SWEEP} power -80 80 {2 * FAN} battery 0 100 {2 * FAN} temperature -20 40 260"
    front, quiet, mark, behind_chosen = "#f4e6c6", "#dcc69a", "#ffb640", "#00000058"
    sidebar_trim, tile_view = "chrome", (560, 20, 480)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 239), "speed"), SpeedLimit=((800, 319), "limit"), PowerCounter=((360, 408), "value"), Battery=((1240, 408), "value"), Odometer=((246, 66), "small"), TripCounter=((474, 66), "small"), RangeCounter=((1126, 66), "small"), Outside=((1354, 66), "small")),
                  {name: (first + at * 56, 552) for first, names in ((392, LOW), (1040, HIGH)) for at, name in enumerate(names)}, 21, {"left": (624, 552), "right": (976, 552)}, 23, (765, 284, 70, 70), (680, 516, 60, 72), ((1408, 550), 116), (192, 550),
                  {"SpeedNeedle": ((800, 264), -SWEEP), "PowerNeedle": ((360, 264), -FAN), "BatteryNeedle": ((1240, 264), -FAN), "TemperatureNeedle": (THERMOMETER, -130), "HourHand": (CLOCK, 0), "MinuteHand": (CLOCK, 0)}, warnings={"cup": (262, 408), "tire": (458, 408), "battery": (1142, 408), "snow": (1338, 408)}, warning_radius=23)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 153), "panel_speed"), SpeedLimit=((288, 208), "panel_limit"), PowerCounter=((104, 440), "panel"), Battery=((472, 440), "panel"), TripCounter=((288, 404), "panel"), RangeCounter=((60, 54), "panel"), Outside=((516, 54), "panel")),
                   {name: (288 + side * (32 + at * 64), 488) for side, names in ((-1, LOW[::-1]), (1, HIGH)) for at, name in enumerate(names)}, 19, {"left": (48, 190), "right": (528, 190)}, 23, (262, 182, 52, 52), (200, 528, 44, 62), ((490, 559), 86), (86, 559),
                   {"SpeedNeedle": ((288, 172), -SWEEP), "PowerNeedle": ((104, 380), -FAN), "BatteryNeedle": ((472, 380), -FAN)}, warnings={"cup": (34, 118), "tire": (84, 118), "battery": (492, 118), "snow": (542, 118)}, warning_radius=19)

    def materials(self, theme):
        return {"lacquer": kind(theme["lacquer"], 0, .10, 1, painted=True, more="m.colour*=.6+.7*exp(-pow((p.y-240.)/240.,2.));"), "plastic": kind(theme["plastic"], 0, .14, .9, more="float w=cloud(p.xy*.012); m.colour*=.75+.5*w;")}

    def forged(self, theme, layout):
        full, board, size = layout.name == "full", DASHBOARDS[layout.name], layout.size
        s = self.board_for(theme, layout, self.materials(theme), glows=1.05, exposure=(1.5, 1.3))
        s.board("lacquer")
        (x, y), k = board.hub, board.scale
        if full:
            # Five lines of chrome run from the clock to the thermometer, and every hand turns on the third.
            for at in range(-2, 3):
                first = CLOCK[0] + math.sqrt(72 ** 2 - (at * 24) ** 2)
                s.box(first, y + at * 24 - 4, 2 * (x - first), 8, 0, 11, "chrome", 4, 4)
        self.large_dial(s, theme, board.hub, k)
        for side, labels, minor, zones in ((-1, POWERS, 32, ((0, .5, GREEN), (.5, 1, AMBER))), (1, CHARGES, 20, ((0, .15, RED), (.15, 1, GREEN)))):
            self.half_dial(s, theme, (board.halves[0] + side * board.away, board.halves[1]), board.half_scale, labels, minor, zones)
        if full:
            s.sink(Dial(CLOCK, 65, HOURS, 60, sweep=180, size=19, written_at=.68), theme, self.write, "chrome", 13, 20)
            s.sink(Dial(THERMOMETER, 65, DEGREES, 12, size=15, written_at=.68, title=("\u00b0C", .46), blue=(0, 23 / 60)), theme, self.write, "chrome", 13, 20)
        s.box(-20, board.ledge + 8, size[0] + 40, 130, 0, 16, "plastic", 8, 8)
        s.box(-20, board.ledge, size[0] + 40, 8, 0, 20, "chrome", 3, 3)
        on_dial, on_half = ("Speed",), ("PowerCounter", "Battery")
        self.counter_windows(s, layout, "chrome", 3 if full else 2.4, lambda name: 36 if name in on_dial else 0)
        left, top, wide, high = layout.gears
        for at in range(4):
            x = left + (at + .5) * wide
            s.disc(x, top + high / 2, wide * .47, 0, 26, "chrome", 6)
            s.disc(x, top + high / 2, wide * .37, 0, 28, "cell", 2)
        self.lamp_holes(s, layout, "chrome", 5 if full else 4, 16)
        self.beads_in(s, layout)
        for name, text in {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C", "PowerCounter": "POWER KW", "Battery": "BATTERY %"}.items():
            if name in layout.counters:
                x, y, w, h = layout.counters[name][1]
                below = name not in on_half and not (name == "TripCounter" and not full)
                if full or name not in on_half:
                    s.over += self.label(text, (x + w / 2, y + h + 17 if below else y - 14), theme["label"], 14 if full else 13)
                else:
                    s.over += self.label(text.split()[-1], (x - 24 if x > 288 else x + w + 24, y + h / 2 + 1), theme["label"], 16)
        return s

    def large_dial(self, s, theme, hub, k):
        """A band in three colours runs around it between two rings of chrome, and the bead on top of it."""
        x, y = hub
        for r, high, name, soft in ((258, 24, "chrome", 12), (240, 26, "plastic", 3), (230, 29, "chrome", 4), (224, 31, "paper", 1)):
            s.disc(x, y, r * k, 0, high, name, soft)
        angle = lambda speed: SPEED_DIAL.angle(speed / MOST_SPEED)
        s.lit_paper(circle(x, y, 225 * k, fill=theme["paper"]), theme)
        s.print(f'<g opacity="{theme["band"]}">{"".join(bent(hub, TRACK * k, angle(first), angle(last), 32 * k, colour) for first, last, colour in BANDS)}</g>', shines=True)
        drawn = "".join(self.write(speed, point(hub, 132 * k, angle(speed)), max(30 * k, 20), theme["ink"]) for _, speed in SPEEDS)
        drawn += ticks(hub, 177 * k, 167 * k, [angle(speed) for speed in range(0, MOST_SPEED + 1, 5)], max(1.8 * k, 1.5), theme["ink"]) + ticks(hub, 177 * k, 161 * k, [angle(speed) for speed in range(0, MOST_SPEED + 1, 20)], max(3.6 * k, 2.6), theme["ink"])
        s.print(drawn, shines=True)
        for r in (TRACK - 18, TRACK + 18):
            s.add(f"torus(vec3(q-{v2(x, y)},p.z-32.),{r * k:.1f},{2.4 * k + .4:.1f})", "chrome")
        s.disc(x, y, 104 * k, 28, 36, "chrome", 5)
        s.disc(x, y, 96 * k, 28, 38, "plastic", 2)
        s.over += self.write("KM / H", (x, y - 76 * k), max(15 * k, 12), theme["on_ledge"])

    def half_dial(self, s, theme, hub, k, labels, minor, zones):
        """Like the scale of a radio: the upper half of a dial, with its hub near the straight edge."""
        x, y = hub
        angle = lambda share: FAN * (2 * share - 1)
        half = lambda r, cut, low, high, soft, name: s.code.append(f"h=U(h,vec2(ext(smax(length(q-{v2(x, y)})-{r * k:.1f},q.y-{y + cut * k:.1f},{10 * k:.1f}),p.z,{low:.1f},{high:.1f},{soft:.1f})*.8,{s.of(name)}.));")
        half(166, 62, 0, 20, 9, "chrome"); half(154, 52, 0, 23, 4, "plastic"); half(140, 40, 0, 26, 1, "paper")
        name = f"half{round(x)}"
        s.lit_paper(f'<defs><clipPath id="{name}">{rect(x - 150 * k, y - 150 * k, 300 * k, 191 * k)}</clipPath></defs><g clip-path="url(#{name})">{circle(x, y, 142 * k, fill=theme["paper"])}</g>', theme)
        s.print(f'<g opacity="{theme["band"]}">{"".join(bent(hub, 127 * k, angle(first), angle(last), 13 * k, colour) for first, last, colour in zones)}</g>', shines=True)
        s.print(ticks(hub, 118 * k, 110 * k, [angle(at / minor) for at in range(minor + 1)], max(1.6 * k, 1.2), theme["ink"]) + ticks(hub, 118 * k, 105 * k, [angle(share) for share, _ in labels], max(2.6 * k, 2), theme["ink"])
                + "".join(self.write(text, point(hub, (84 if k == 1 else 80) * k, angle(share)), max(24 * k, 17), theme["ink"]) for share, text in labels), shines=True)

    def beads_in(self, s, layout):
        """Every bead for a door or for the distance sits in a ring of chrome."""
        k = layout.window[1] / 100
        (x, y), (u, v) = layout.doors, layout.window[0]
        s.rod((u, v + 12 * k), 90, -92 * k, 92 * k, 2.2 * k, 21, "chrome")
        for places, (mx, my), r in ((DOOR_PLACES.values(), (x, y), 15.2), (map(strung, range(STEPS)), (u, v), 11)):
            for across, down in places:
                s.ring(mx + across * k, my + down * k, r * k - .5, (r + 2.4) * k, 10, 26, "chrome", 1.8)
                s.disc(mx + across * k, my + down * k, r * k, 0, 18, "cell", 1)

    def gear(self, letter, width, height, theme, chosen):
        drawn = self.write(letter, (0, height * .02), width * .54, AMBER if chosen else theme["quiet"])
        return shining(drawn) if chosen else drawn

    def hands(self, layout, theme):
        light, night, board, name = self.light(theme), theme["shines"], DASHBOARDS[layout.name], layout.name
        k = board.scale
        red = lambda part, length, wide, hub, tail=.15: hand(f"bead-{name}-{part}-{night}", length, wide, hub, light, "#a82416" if night else "#8a1d12", "chrome", .5 if night else None, tail, .35)
        found = {"SpeedNeedle": self.bead(f"{name}-{night}", k, light)}
        for part in ("Power", "Battery"):
            found[f"{part}Needle"] = red("half", 122 * board.half_scale, 8 * board.half_scale + 1, 15 * board.half_scale + 1)
        if name == "full":
            found |= {"HourHand": red("hour", 36, 6, 7, .12), "MinuteHand": red("minute", 54, 4.6, 7, .12), "TemperatureNeedle": red("outside", 54, 4.6, 7)}
        return found

    def bead(self, name, k, light):
        """Clear glass in a ring of chrome: the band below shines through it."""
        r = BEAD * k
        side, above, tall = round(r * 1.3) + 3, round(TRACK * k + r * 1.3) + 3, round(r * 2.6) + 6
        ring = made_hand(f"bead-{name}", light, side, above, tall - above, {}, lambda s, hub: s.ring(hub[0], hub[1] - TRACK * k, r, r * 1.27, 0, 12, "chrome", r * .13), 90)
        glass = '<defs><radialGradient id="glass"><stop offset="0" stop-color="#fffbe4" stop-opacity=".92"/><stop offset=".34" stop-color="#fff3c0" stop-opacity=".55"/><stop offset=".72" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#200" stop-opacity=".42"/></radialGradient></defs>'
        return Hand(glass + circle(0, round(-TRACK * k, 1), round(r, 1), fill="url(#glass)") + ring.drawn, ring.side, ring.above, 2)

    def bars(self, layout, theme):
        """The scale above the limit in red."""
        board = DASHBOARDS[layout.name]
        k = board.scale
        return {"LimitLine": self.red_scale(Dial(board.hub, PAPER * k, SPEEDS, 48, sweep=SWEEP, size=max(30 * k, 20), written_at=WRITTEN_AT), LINES[:2], LINES[2], (max(1.8 * k, 1.5), max(3.6 * k, 2.6)), "#c4160a")}

    def scene(self, theme):
        places = DOOR_PLACES
        sign = lambda name, colour: self.write(DOORS[name], (places[name][0], places[name][1] + 1.5), 18, colour)
        bead = lambda step, colour, lit: glass_bead(*strung(step), 10.6, colour, lit)
        behind = "".join(bead(step, theme["bead_off"], False) for step in range(STEPS)) + self.label("GAP AHEAD", (0, -20), theme["on_ledge"], 15)
        car = "".join(glass_bead(*places[name], 14.8, theme["bead_off"], False) + sign(name, theme["quiet"]) for name in places)
        doors = {name: shining(circle(*places[name], 14.8, fill=RED) + circle(places[name][0], places[name][1], 10, fill="#ff6a4c", opacity=.8)) + sign(name, "#ffffff") for name in places}
        return Scene(self.shapes(theme), behind, car, doors, [shining(bead(step, AMBER, True)) for step in range(STEPS)], area=(-95, -40, 190, 80))


if __name__ == "__main__":
    Bead().main(*sys.argv[1:])
