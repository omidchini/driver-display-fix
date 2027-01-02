"""Builds the floating look, after the dial of a Swedish sports car: a ring of lights for the power around two scales with open hands, over carbon and orange leather, into build/floating/ui from the maker's own screens.

Usage: python designs/floating.py <the display's own ui folder> <Chrome program>
"""
import math
import sys
from dataclasses import replace

from assembly import FULL, PANEL, Wheels
from bench import CHARGE, FREEZING, HARDEST, HEALTHY, ICE, MOST_SPEED, SOFTEST, SPEEDS, TOO_SOFT, USE, Dial, bent, sector
from carbon import WEAVE
from drawing import path, placed, shining, ticks, type_
from drawn_look import Bars, Layout, moved
from forge import Forge, brighter, kind, made_hand, v2
from lit_screen import POWER_MARKS, LitScreen, studio
from segments import DOOR_SIGNS
from vintage_pictures import point

THEMES = {
    "Day": dict(shines=False, light="#f4f1ea", quiet="#b9b6b0", dim="#8d8a8a", red="#ff3a26", pane="#56545a", mark="#b3afb2", lamp_off="#777b80"),
    "Night": dict(shines=True, light="#d0c9bc", quiet="#87837b", dim="#565353", red="#e02c1e", pane="#38363b", mark="#837f83", lamp_off="#474a4e"),
}
WHEELS = Wheels("floating", {"speed": (36, 56), "panel_speed": (45, 66), "battery": (17, 30), "text": (17, 29), "limit": (17, 34)}, {}, {"Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)
SPEED_TURN, POWER_TURN, BATTERY_TURN, SMALL_TURN = 330, 300, 280, 220
speed_on, power_on, battery_on, small_on = ((lambda share, turn=turn: turn * (share - .5)) for turn in (SPEED_TURN, POWER_TURN, BATTERY_TURN, SMALL_TURN))
# The large dial and its radius, the two pods beside it and theirs, and how large the three dials in a pod are.
DIAL = {"full": ((800, 240), 222), "panel": ((288, 160), 148)}
PODS = {"full": (((356, 300), (1244, 300)), 160), "panel": (((99, 362), (477, 362)), 93)}
SMALL = {"full": 69, "panel": 40.5}
# How large the numbers of the speed are, and where they and the outer end of their lines stand, as a share of the radius.
NUMBERS, WRITTEN_AT, LINES_AT = {"full": 22, "panel": 14.5}, .565, .72
# The ring of lights for the power: how many on each side of 0, how much of its place each fills, and its two edges.
LIGHTS, LIT, RING = 32, .78, (.928, .965)


def light_corners(at, r, number):
    """The corners of one light, counted from the end for the highest charge."""
    first, last = (power_on((number + side) / (2 * LIGHTS)) for side in ((1 - LIT) / 2, (1 + LIT) / 2))
    return sector(at, [r * share for share in RING], (first, last))


def outline(corners, left=0, top=0):
    return "M" + "L".join(f"{x - left:.2f} {y - top:.2f}" for x, y in corners) + "Z"


def ring_of_lights(at, r, room=6):
    """The lights that come on with each step of the power: two while the car charges, where a step is twice as wide, and one while it uses power."""
    places, drawn = [], {}
    for step, lights in enumerate([(2 * step, 2 * step + 1) for step in range(LIGHTS // 2)] + [(LIGHTS + step,) for step in range(LIGHTS)]):
        shapes = [light_corners(at, r, light) for light in lights]
        corners = [corner for shape in shapes for corner in shape]
        left, top = (math.floor(min(side)) - room for side in zip(*corners))
        right, foot = (math.ceil(max(side)) + room for side in zip(*corners))
        places.append(((left, top, right - left, foot - top), f"power_{step}"))
        drawn[f"power_{step}"] = shining(path("".join(outline(shape, left, top) for shape in shapes), fill=CHARGE if step < LIGHTS // 2 else USE))
    return Bars(places, drawn)


def small_dials(form):
    """The middle of each small dial: one above, two below, in both pods."""
    r = SMALL[form]
    around = (0, -1.217 * r), (-1.058 * r, .609 * r), (1.058 * r, .609 * r)
    places = [(round(x + across), round(y + down)) for x, y in PODS[form][0] for across, down in around]
    return dict(zip(("tires", "warmth", "gap", "clock", "range", "doors"), places))


SMALLS = {form: small_dials(form) for form in SMALL}
# Where the hand of each door points to. Shut, all of them rest below the hub, one on top of the other.
DOOR_TURNS, SHUT = {"left_back": -120, "left_front": -72, "hood": -24, "trunk": 24, "right_front": 72, "right_back": 120}, 180


def hands_at(form):
    large, small = DIAL[form][0], SMALLS[form]
    return ({"BatteryNeedle": (large, battery_on(0))} | {name: (small[dial], small_on(0)) for name, dial in (("TemperatureNeedle", "warmth"), ("TireNeedle", "tires"), ("RangeNeedle", "range"))}
            | dict.fromkeys(("HourHand", "MinuteHand"), (small["clock"], 0)) | {"SpeedNeedle": (large, speed_on(0))})


def between(form, high):
    """A place beside the upper small dial of each pod, on both sides, for a lamp."""
    places = [(round(x + side * high * .866), round(y - high * .5)) for x, y in PODS[form][0] for side in (-1, 1)]
    return dict(zip(("snow", "tire", "battery", "cup"), places))


DAY = studio("4.4,4.4,4.3", "2.6,2.8,3.1")
NIGHT = brighter(DAY, .46)
HANDS = {"white": kind("#f4f1ea", 0, .25, .5, more="m.shine=vec3(.35);"), "red": kind("#ff3a26", 0, .25, .5, more="m.shine=vec3(.9,.05,.02);"), "gloss": kind("#070709", 0, .05, 1)}
PLATES = {"full": ((580, 482, 440, 80, 42), (24, 493, 200, 58, 24), (1376, 493, 200, 58, 24)), "panel": ((212, 319, 152, 150, 30), (16, 472, 174, 62, 18), (201, 472, 174, 62, 18), (386, 472, 174, 62, 18))}


class Floating(LitScreen):
    sidebar_trim = "gloss"
    name, title, fonts, themes, wheels = "floating", "FLOATING DIAL", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 240 {SPEED_TURN} battery 0 100 {BATTERY_TURN} temperature -20 40 {SMALL_TURN} distance 1 7 {SMALL_TURN} tire {SOFTEST} {HARDEST} {SMALL_TURN} range 0 600 {SMALL_TURN}"
    weight, stretch, limit_to_the_end = 600, 112, True
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 522), "speed"), SpeedLimit=((897, 522), "limit"), Battery=((966, 522), "battery"), Odometer=((124, 530), "text"), TripCounter=((1476, 530), "text")),
                  {name: (800 + side * (250 + 44 * at), 522) for side, group in ((-1, ("low", "side", "high", "fog")), (1, ("hold", "wheel", "belt", "brake"))) for at, name in enumerate(group)}, 18, {"left": (360, 522), "right": (1240, 522)}, 26, (859, 484, 76, 76),
                  (604, 504, 27, 36), (SMALLS["full"]["gap"], 58), SMALLS["full"]["doors"], hands_at("full"), warnings=between("full", 111), warning_radius=20)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 354), "panel_speed"), SpeedLimit=((288, 427), "limit"), Battery=((103, 511), "text"), TripCounter=((473, 511), "text")),
                   {name: (64 + 64 * at, 568) for at, name in enumerate(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"))}, 20, {"left": (40, 46), "right": (536, 46)}, 24, (251, 390, 74, 74),
                   (216, 484, 36, 40), (SMALLS["panel"]["gap"], 34), SMALLS["panel"]["doors"], hands_at("panel"), warnings=between("panel", 66), warning_radius=14)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        (c, r), smalls, little, full, night = DIAL[layout.name], SMALLS[layout.name], SMALL[layout.name], layout is self.full, theme["shines"]
        s = Forge(layout.size, self.light(theme), HANDS | {"carbon": kind("#565a61", .6, .32, .8, more=WEAVE.replace("PITCH", "10.")), "orange hide": kind("#d63a12", 0, .46, .25, more="m.colour*=.80+.34*cloud(p.xy*.025);"), "stitch": kind("#1a1412", 0, .6),
            "face": kind("#2b2c30", 0, .44, .2, painted=True), "step": kind("#3d3f45", 0, .42, .25, painted=True), "inner step": kind("#51545b", 0, .40, .25, painted=True), "edge": kind("#b9bcc2", .7, .28)}, glows=.75 if night else .85)
        s.board("carbon", "cloud(q*.012)*3.-3.4")
        if full:
            # An arch of leather that grows broader towards its feet.
            s.code.append(f"{{ vec2 e=(q-vec2(800.,640.))/vec2(1.16,1.); float l=length(e); float wide=mix(44.,96.,smoothstep(520.,0.,-e.y)); float d=abs(l-590.)-wide; h=U(h,vec2(ext(d,p.z,-20.,12.,12.),{s.of('orange hide')}.));"
                          f" float g=mod(atan(e.x,-e.y)*590.,15.)-7.5; h=U(h,vec2(length(vec3(max(abs(g)-4.6,0.),abs(abs(l-590.)-wide+13.),p.z-12.5))-1.5,{s.of('stitch')}.)); }}")
        else:
            # A belt of leather that holds the dial.
            s.code.append(f"{{ float a=abs(q.y-160.)-42.; h=U(h,vec2(ext(a,p.z,-20.,10.,9.),{s.of('orange hide')}.)); float g=mod(q.x,15.)-7.5; h=U(h,vec2(length(vec3(max(abs(g)-4.6,0.),abs(a+10.),p.z-10.5))-1.4,{s.of('stitch')}.)); }}")
        self.dials_of(s, layout)
        for at in smalls.values():
            s.ring(*at, little, little + (2 if full else 1.5), 0, 30 if full else 24, "edge", .8)
            s.disc(*at, little, 0, 28.6 if full else 23, "step", .4)
        for share, high, name in ((.745, 31, "step"), (.455, 34, "inner step")):
            s.disc(*c, r * share, 0, high, name, 1)
            s.ring(*c, r * share, r * share + (2 if full else 1.5), 0, high + .6, "edge", .7)
        s.print(self.printed(theme, layout), shines=True)
        for at in layout.warnings.values():
            s.ring(*at, layout.warning_radius, layout.warning_radius + (3.5 if full else 2.5), 0, 36 if full else 28, "gloss", 1.6)
            s.disc(*at, layout.warning_radius, 0, 32 if full else 25, "face", .4)
        for x, y, width, height, high in PLATES[layout.name]:
            s.box(x, y, width, height, 0, high, "gloss", min(26, height / 2 - 1), 8 if high > 24 else 6)
        for radius, places in ((layout.lamp_radius, layout.lamps), (layout.turn_radius, layout.turns)):
            for at in places.values():
                s.ring(*at, radius, radius + 4, 0, 22 if full else 14, "gloss", 2)
                s.disc(*at, radius, 0, 18 if full else 10, "face", .4)
        return s

    def rimmed(self, s, c, r, high, face):
        s.ring(*c, r * .975, r * 1.055, -4, high, "gloss", 5)
        s.add(f"torus(vec3(q-{v2(*c)},p.z-{high}.),{r * 1.015:.1f},{r * .036:.1f})", "gloss")
        s.disc(*c, r * .98, -4, face, "face", .5)

    def dials_of(self, s, layout):
        """The rims of all three dials, and the pipes that carry the pods."""
        full, (pods, radius) = layout is self.full, PODS[layout.name]
        arms = (((190, 110), (340, 200)), 12, 2), (((170, 300), (310, 330)), 16, 2)
        if not full:
            arms = (((132, 176), (222, 292)), 7, 12), (((60, 286), (120, 352)), 8, 6)
        for side in (-1, 1):
            for points, thick, high in arms:
                s.pipe([(DIAL[layout.name][0][0] + side * across, down) for across, down in points], thick, "gloss", high, 5)
        for pod in pods:
            self.rimmed(s, pod, radius, 48 if full else 34, 28 if full else 22)
        self.rimmed(s, *DIAL[layout.name], 48 if layout is self.full else 36, 28)

    def printed(self, theme, layout):
        (c, r), smalls, little, full = DIAL[layout.name], SMALLS[layout.name], SMALL[layout.name], layout is self.full
        light, quiet = theme["light"], theme["quiet"]
        fine = 1 if full else .72
        lines = lambda at, outside, inside, angles, width: ticks(at, outside, inside, angles, width * fine, light)
        number = lambda value, at, size, wide=112: type_(value, at, size, light, 600, wide)
        word = lambda text, at, size=11: type_(text, at, size, quiet, 600, 112)
        drawn = path("".join(outline(light_corners(c, r, light)) for light in range(2 * LIGHTS)), fill="#060607", stroke=theme["dim"], stroke_width=.6)
        drawn += lines(c, r * .912, r * .892, [power_on(at / 32) for at in range(33)], 1.6) + lines(c, r * .912, r * .88, [power_on(at / 8) for at in range(9)], 2.8) + "".join(number(value, point(c, r * .812, power_on(at / 8)), 16 if full else 11.5) for at, value in enumerate(POWER_MARKS)) + word("kW", (c[0], c[1] + r * .85), 15 if full else 12)
        drawn += lines(c, r * LINES_AT, r * .695, [speed_on(value / 240) for value in range(0, 241, 5)], 1.8) + lines(c, r * LINES_AT, r * .675, [speed_on(value / 240) for value in range(0, 241, 10)], 2.4) + lines(c, r * LINES_AT, r * .655, [speed_on(value / 240) for value in range(0, 241, 20)], 3.4)
        drawn += "".join(self.scale_number(value, point(c, r * WRITTEN_AT, speed_on(share)), NUMBERS[layout.name], light) for share, value in SPEEDS) + word("km/h", point(c, r * .675, 180), 13 if full else 10)
        drawn += bent(c, r * .427, battery_on(0), battery_on(.15), r * .027, theme["red"]) + lines(c, r * .427, r * .40, [battery_on(at / 20) for at in range(21)], 1.4) + lines(c, r * .427, r * .375, [battery_on(at / 4) for at in range(5)], 2.4) + "".join(number(value, point(c, r * .295, battery_on(value / 100)), 15 if full else 11) for value in (0, 50, 100)) + word("%", (c[0], c[1] + r * .25), 14 if full else 11)
        size, wide = (14, 112) if full else (9.6, 96)

        def small(name, title, fine, coarse, numbers, warns=(), colour=""):
            """One line for each part of the scale, longer ones at the coarse parts. numbers gives what is written at which part, warns the part of the scale that has a colour."""
            at, turn = smalls[name], lambda part: small_on(part / fine)
            written = "".join(number(value, point(at, little * (.56 if full else .53), turn(part)), size, wide) for part, value in numbers.items())
            zone = bent(at, little * .90, *map(small_on, warns), little * .10, colour) if warns else ""
            return zone + lines(at, little * .90, little * .82, map(turn, range(fine + 1)), 1.6) + lines(at, little * .90, little * .77, map(turn, range(0, fine + 1, fine // coarse)), 2.6) + written + word(title, (at[0], at[1] + little * .58), 11.5 if full else 8.4)
        drawn += small("tires", "TIRES", 8, 4, {0: SOFTEST, 4: HEALTHY, 8: HARDEST}, TOO_SOFT, theme["red"])
        drawn += small("warmth", "\u00b0C", 12, 6, {0: -20, 4: 0, 8: 20, 12: 40} if full else {0: -20, 6: 10, 12: 40}, FREEZING, ICE)
        drawn += small("gap", "GAP", 6, 6, {step: step + 1 for step in range(0, 7, 1 if full else 3)})
        drawn += small("range", "RANGE", 12, 6, {2 * step: step for step in range(0, 7, 1 if full else 3)})
        if full:
            drawn += word("bar", (smalls["tires"][0], smalls["tires"][1] + little * .77), 9.5)
            drawn += word("x100 km", (smalls["range"][0], smalls["range"][1] + little * .77), 9.5)
        at = smalls["clock"]
        drawn += lines(at, little * .90, little * .75, range(0, 360, 30), 2.6) + "".join(number(hour, point(at, little * .56, hour * 30), size + 1, wide) for hour in (12, 3, 6, 9))
        at = smalls["doors"]
        drawn += lines(at, little * .90, little * .79, DOOR_TURNS.values(), 2.6) + "".join(number(DOOR_SIGNS[door], point(at, little * .60, turned), size - (1.5 if full else .8), wide - 14) for door, turned in DOOR_TURNS.items()) + word("DOORS", (at[0], at[1] + little * .72), 10.5 if full else 8)
        return drawn

    def background(self, theme, layout):
        word = lambda text, at, size=11: type_(text, at, size, theme["quiet"], 600, 112)
        titles = {"TOTAL KM": (124, 506), "TRIP KM": (1476, 506), "%": (1002, 524)} if layout is self.full else {"BATTERY %": (103, 485), "TRIP KM": (473, 485)}
        drawn = "".join(word(*title) for title in titles.items())
        return super().background(theme, layout) + drawn + self.closed_doors(theme, layout)

    def open_hand(self, name, r, start, end, tip, half, wire, colour, theme, hub_size=0):
        """A stem, a long loop of wire and a tip, which is red on a white hand."""
        reach = r * tip

        def build(s, hub):
            s.rod(hub, 0, hub_size * .5, r * start, wire * 1.1, 9, colour)
            s.loop(hub, 0, r * start + half, r * end, reach, half, wire, 9, colour)
            s.rod(hub, 0, r * end + half + wire, reach, wire * 1.15, 10, "red")
            if hub_size:
                s.disc(*hub, hub_size, 0, 15, "gloss", hub_size * .24)
                s.ring(*hub, hub_size * .60, hub_size * .74, 0, 16, "white", .6)
        side = round(max(hub_size, half + wire)) + 4
        return made_hand(f"floating-{name}-{round(r)}-{theme['shines']}", self.light(theme), side, round(reach) + 3, round(hub_size) + 4, HANDS, build)

    def small_hand(self, layout, theme, tip=.76, name="small"):
        r = SMALL[layout.name]
        return self.open_hand(name, r, .25, tip * .68, tip, r * .07, r * .024, "white", theme, r * .13)

    def door_hand(self, layout, theme, turned, colour="white"):
        r = SMALL[layout.name]
        return placed(self.open_hand(f"door-{colour}", r, .13, .34, .46, r * .055, r * .026, colour, theme, r * .13).drawn, 0, 0, 1, turned)

    def closed_doors(self, theme, layout):
        return moved(self.door_hand(layout, theme, SHUT), layout.doors)

    def red_field(self, layout, theme, door, turned):
        r, small = SMALL[layout.name], layout is self.panel
        corners = "L".join(f"{x:.2f} {y:.2f}" for x, y in sector((0, 0), (r * .47, r * .93), (turned - 22, turned + 22)))
        return path(f"M{corners}Z", fill=theme["red"]) + type_(DOOR_SIGNS[door], point((0, 0), r * .68, turned), 10.5 if small else 15, "#fff", 700, 96)

    def scene_for(self, layout, theme):
        size, r = 100 / layout.window[1], SMALL[layout.name]
        doors = {door: placed(self.red_field(layout, theme, door, turned) + self.door_hand(layout, theme, turned, "red"), 0, 0, size) for door, turned in DOOR_TURNS.items()}
        return replace(super().scene_for(layout, theme), doors=doors, doors_area=(-r * size, -r * size, 2 * r * size, 2 * r * size))

    def distance_hand(self, layout, theme):
        return self.small_hand(layout, theme, .68, "gap"), small_on(0)

    def hands(self, layout, theme):
        (_, r) = DIAL[layout.name]
        wire = r * .009
        small = self.small_hand(layout, theme)
        found = {"SpeedNeedle": self.open_hand("speed", r, .20, .53, .71, r * .046, wire, "white", theme, r * .075), "BatteryNeedle": self.open_hand("battery", r, .12, .26, .395, r * .030, wire, "white", theme), "HourHand": self.small_hand(layout, theme, .50, "hour"), "MinuteHand": self.small_hand(layout, theme, .80, "minute")} | dict.fromkeys(("TemperatureNeedle", "TireNeedle", "RangeNeedle"), small)
        return found

    def bars(self, layout, theme):
        c, r = DIAL[layout.name]
        dial = Dial(c, r, SPEEDS, 48, SPEED_TURN / 2, NUMBERS[layout.name], WRITTEN_AT)
        return {"LimitLine": self.red_scale(dial, (LINES_AT, .695), .655, (2.4, 3.4) if layout is self.full else (1.7, 2.4), theme["red"], band=(LINES_AT, r * .022)), "PowerStep": ring_of_lights(c, r)}

    tile_view, front, quiet, mark, sidebar_board = (590, 60, 420), "#f4f1ea", "#d8d2c8", "#ff5a26", "carbon"


if __name__ == "__main__":
    Floating().main(*sys.argv[1:])
