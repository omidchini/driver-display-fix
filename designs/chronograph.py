"""Builds the chronograph look, after steel wrist watches on stitched leather, into build/chronograph/ui from the maker's own screens.

Usage: python designs/chronograph.py <the display's own ui folder> <Chrome program>
"""
import math
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, linear, path, placed, point, radial, rect, shining, ticks, type_, wedge, written
from drawn_look import CAR, CAR_LINES, CAR_WINDOWS, DrawnLook, Hand, Layout, doors, glass_lamp, reflection, seven_lamps
from round_window import Number, Scene
from vintage_pictures import RED

GEOMETRIC = "Josefin"
THEMES = {
    "Day": dict(leather=("#9a5a2c", "#7a4320", "#54290f"), stitch="#f3dfb8", steel=("#ffffff", "#8b929a", "#eef1f4", "#5c636b", "#d5dae0"), dial=("#fdfdfb", "#c9ced2"), sun="#fff", brushed=.55, ink="#16202c",
                sub=("#1d2b3f", "#0c1420"), sub_ink="#f3f5f7", sub_hand="#ffffff", needle="#c8202a", hand="#16202c", steel_hand="url(#steel)", window="#ffffff", window_ink="#16202c", ring=("#1a2738", "#0b121c"), ring_ink="#f3f5f7", grain=.75, full="#2fae74", limit="#fdfdfb", shines=False),
    "Night": dict(leather=("#2a1a10", "#1c1109", "#0e0804"), stitch="#6d5a3d", steel=("#565c63", "#1a1d21", "#484e55", "#0d0f12", "#33383e"), dial=("#0c1720", "#04090d"), sun="#5fd9d0", brushed=.10, ink="#8ffff0",
                  sub=("#071018", "#020507"), sub_ink="#8ffff0", sub_hand="#ff6a3a", needle="#ff6a3a", hand="#a8fff2", steel_hand="#1b2b30", window="#061014", window_ink="#a8fff2", ring=("#060b10", "#020406"), ring_ink="#5fd9cc", grain=.5, full="#1f7a63", limit="#061014", shines=True),
}
AMBER, CHARGING = "#d98a1c", "#2fae74"
SPEED, POWER, BATTERY, OUTSIDE = 130, 130, 112, 112
MOST_SPEED, MOST_POWER = 240, 84
WATCH, CLOCK, RESERVE, POWER_DIAL = ((800, 300), 268), ((250, 300), 194), ((1350, 300), 194), ((686, 322), 70)
PANEL_WATCH, PANEL_RESERVE, PANEL_OUTSIDE, PANEL_POWER = ((288, 212), 176), ((100, 486), 72), ((476, 486), 72), ((208, 212), 52)
WHEELS = Wheels("chronograph", {"speed": (45, 74), "panel_speed": (29, 46), "small": (19, 34), "battery": (24, 40), "outside": (24, 44), "limit": (20, 38), "power": (14, 24), "panel": (15, 26), "tiny": (12, 22), "panel_limit": (14, 28)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "PowerCounter": dict.fromkeys(range(3), "sunk"), "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})


def title(text, at, size, colour, spacing=1.5):
    """The capitals of this font stand high in their line."""
    return written(text, (at[0], at[1] + size * .09), size, colour, GEOMETRIC, 700, spacing)


def number_on(text, at, size, colour, turned=0):
    return type_(text, at, round(size, 1), colour, 500, 85, turned=turned)


def on_speed(value):
    return -SPEED + value * 2 * SPEED / MOST_SPEED


def along(reach, share):
    return -reach + 2 * reach * share


def lit(content, theme):
    return shining(content) if theme["shines"] else content


def leather(size, theme):
    width, height = size
    drawn = rect(0, 0, width, height, fill="url(#leather)") + rect(0, 0, width, height, filter="url(#hide)", style="mix-blend-mode:multiply", opacity=theme["grain"])
    seam = lambda top, **stroke: rect(13, top, width - 26, height - 26, fill="none", rx=20, **stroke)
    return drawn + seam(13, stroke="#0007", stroke_width=5) + seam(12, stroke=theme["stitch"], stroke_width=3, stroke_dasharray="13 7", stroke_linecap="round")


def case(watch, buttons=False):
    """Polished steel with a crown and, on the chronograph, two buttons."""
    (x, y), radius = watch
    edge = dict(stroke="#0006")
    drawn = rect(x + radius * 1.06, y - radius * .10, radius * .13, radius * .20, fill="url(#steel)", rx=4, **edge)
    drawn += "".join(path(f"M{x + radius * 1.07:.1f} {y - radius * .10 + line * radius * .033:.1f}h{radius * .115:.1f}", stroke="#0007", stroke_width=1.4) for line in range(1, 6))
    if buttons:
        button = rect(-radius * .05, -radius * 1.20, radius * .10, radius * .18, fill="url(#steel)", rx=3, **edge) + rect(-radius * .075, -radius * 1.225, radius * .15, radius * .055, fill="url(#other_steel)", rx=4, **edge)
        drawn += "".join(placed(button, x, y, 1, turned) for turned in (62, 118))
    return drawn + circle(x, y, radius * 1.085, fill="url(#steel)", filter="url(#shadow)") + circle(x, y, radius * 1.05, fill="url(#other_steel)") + circle(x, y, radius * 1.005, fill="#000a")


def sunburst(x, y, radius, theme):
    """Fine rays from the middle, brighter in two directions, like brushed metal in the light."""
    drawn = circle(x, y, radius, fill="url(#dial)")
    for ray in range(120):
        light_on_it = max(0, math.cos(math.radians(2 * (ray * 3 - 35)))) ** 3 * theme["brushed"] + (.03 if ray % 2 else 0)
        drawn += wedge((x, y), .1, radius, ray * 3, ray * 3 + 3.1, theme["sun"] if light_on_it > .02 else "#000", f'opacity="{max(light_on_it, .012):.3f}"')
    return drawn


def applied(middle, inner, outer, wide, turned, theme):
    """A marker of steel with a line of colour on it."""
    line = theme["hand"] if theme["shines"] else theme["ink"]
    drawn = rect(-wide, -outer, 2 * wide, outer - inner, fill="url(#steel)", rx=1.5, stroke="#0007", stroke_width=.8) + rect(-wide * .42, -outer + wide, wide * .84, outer - inner - 2 * wide, fill=line, rx=1)
    return placed(lit(drawn, theme), *middle, 1, turned)


def date_window(box, theme):
    left, top, width, height = box
    return (rect(left - 9, top - 4, width + 18, height + 8, fill="url(#steel)", rx=5, stroke="#0005") + rect(left - 5, top, width + 10, height, fill=theme["window"], rx=2)
            + rect(left - 5, top, width + 10, height * .16, fill="#0003", rx=2))


def sunk_dial(dial):
    (x, y), radius = dial
    return circle(x, y, radius + 3, fill="url(#other_steel)") + circle(x, y, radius, fill="url(#sub)") + "".join(circle(x, y, radius * ring / 20, fill="none", stroke="#fff", stroke_width=.5, opacity=.07) for ring in range(3, 20))


def power_dial(dial, theme):
    (x, y), radius = dial
    middle, ink, large = (x, y), theme["sub_ink"], radius > 60
    steps = 16 if large else 8
    drawn = ticks(middle, radius * .94, radius * .85, [along(POWER, step / steps) for step in range(steps + 1)], 1.2, ink) + ticks(middle, radius * .94, radius * .79, [along(POWER, step / 4) for step in range(5)], 2.4, ink)
    drawn += "".join(number_on(name, point(middle, radius * .62, along(POWER, at / 4)), radius * .19, ink) for at, name in enumerate(("80", "40", "0", "40", "80"))) if large else ""
    drawn = sunk_dial(dial) + lit(drawn, theme) + arc(middle, radius * .97, -POWER, -1, radius * .045, CHARGING) + arc(middle, radius * .97, 1, POWER, radius * .045, AMBER)
    return drawn + title("POWER", (x, y - radius * (.28 if large else .40)), radius * .115 if large else 7, ink, 1)


def watch_dial(watch, theme):
    (x, y), radius = watch
    middle, ink = (x, y), theme["ring_ink"]
    scale = ticks(middle, radius * .985, radius * .955, [on_speed(value) for value in range(0, 241, 2)], 1, ink) + ticks(middle, radius * .985, radius * .93, [on_speed(value) for value in range(0, 241, 10)], 2, ink)
    scale += "".join(number_on(value, point(middle, radius * .865, on_speed(value)), radius * .082, ink, on_speed(value) + (0 if abs(on_speed(value)) < 100 else 180)) for value in range(0, 241, 20))
    drawn = case(watch, buttons=True) + circle(x, y, radius, fill="url(#ring)") + lit(scale, theme) + circle(x, y, radius * .80 + 2, fill="url(#other_steel)") + sunburst(x, y, radius * .80, theme)
    drawn += "".join(applied(middle, radius * .683, radius * .788, radius * .016, on_speed(value), theme) for value in range(0, 241, 20))
    return drawn + arc(middle, radius * .915, on_speed(130), on_speed(240), radius * .012, theme["needle"])


def clock_dial(watch, theme):
    (x, y), radius = watch
    drawn = case(watch) + sunburst(x, y, radius, theme) + lit(ticks((x, y), radius * .97, radius * .925, range(0, 360, 6), 1.6, theme["ink"]), theme)
    drawn += "".join(applied((x, y), radius * (.66 if hour % 3 == 0 else .71), radius * .90, 5, hour * 30, theme) for hour in range(12) if hour != 6)
    return drawn + title("12", (x, y - radius * .55), 28, theme["ink"], 0)


def quarter_dial(watch, reach, bands, numbers, theme):
    """A dial from the lower left to the lower right with coloured bands above its scale."""
    (x, y), radius = watch
    middle, ink, large = (x, y), theme["ink"], radius > 100
    drawn = case(watch) + sunburst(x, y, radius, theme) + "".join(arc(middle, radius * .86, along(reach, start), along(reach, end), radius * .062 if large else 6, colour) for start, end, colour in bands)
    scale = ticks(middle, radius * .80, radius * .70, [along(reach, at / 4) for at in range(5)], 4 if large else 2.4, ink)
    if large:
        scale += ticks(middle, radius * .80, radius * .75, [along(reach, at / 20) for at in range(21)], 1.8, ink)
    scale += "".join(number_on(name, point(middle, radius * .56, along(reach, at / (len(numbers) - 1))), radius * (.118 if large else .19), ink) for at, name in enumerate(numbers) if name)
    return drawn + lit(scale, theme)


def sweep(length, wide, theme):
    """The long hand with a round weight at its other end, which makes the light on it a little wider."""
    tail = length * .22
    drawn = path(f"M{-wide * .5} {tail}L{-wide * .22} {-length}H{wide * .22}L{wide * .5} {tail}Z", fill=theme["needle"]) + circle(0, tail * .9, wide * 1.5, fill=theme["needle"])
    return Hand(lit(drawn, theme) + circle(0, 0, wide * 2.1, fill="url(#steel)", stroke="#0008") + circle(0, 0, wide * .9, fill=theme["needle"]), round(wide * 2.1) + 5, round(length) + 5, round(tail + wide * 1.5) + 5)


def leaf(length, wide, theme, hub=0):
    drawn = path(f"M{-wide * .35} {wide}L{-wide * .5} {-length * .55}L0 {-length}L{wide * .5} {-length * .55}L{wide * .35} {wide}Z", fill=theme["steel_hand"], stroke="#0009")
    drawn += path(f"M{-wide * .18} {-length * .2}L{-wide * .26} {-length * .56}L0 {-length * .88}L{wide * .26} {-length * .56}L{wide * .18} {-length * .2}Z", fill=theme["hand"])
    return Hand(drawn + (circle(0, 0, hub, fill="url(#steel)", stroke="#0008") if hub else ""), round(max(wide / 2, hub)) + 2, round(length) + 2, round(max(wide, hub)) + 2)


def stopwatch(theme):
    """The seconds of a stopwatch fill up with the distance."""
    piece = lambda step, colour, extra="": wedge((0, 0), 60, 88, step * 360 / 7 + 3, (step + 1) * 360 / 7 - 3, colour, extra)
    behind = "".join(circle(0, 0, ring, fill="none", stroke="#fff", stroke_width=.7, opacity=.08) for ring in range(20, 100, 6)) + "".join(piece(step, theme["sub_ink"], 'opacity=".16"') for step in range(7))
    behind += circle(0, 0, 50, fill="none", stroke=theme["sub_ink"], stroke_width=1.6, opacity=.5) + title("GAP", (0, 29), 15, theme["sub_ink"], 2)
    return behind, [shining(piece(step, theme["needle"])) for step in range(7)]


def car(theme):
    line = dict(fill="none", stroke=theme["sub_ink"])
    return "".join(circle(0, 0, ring, fill="none", stroke="#fff", stroke_width=.7, opacity=.08) for ring in range(20, 100, 6)) + lit(path(CAR, stroke_width=2.6, **line) + path(CAR_WINDOWS, stroke_width=1.8, **line) + path(CAR_LINES, stroke_width=1.3, opacity=.7, **line), theme)


def open_doors(theme):
    red = lambda line: shining(path(line, fill=theme["needle"], stroke="#fff", stroke_width=1.4))
    return doors(red("M-33 -24L-72 2L-67 9L-34 12Z"), red("M-23 -84Q0 -91 23 -84Q30 -80 31 -64L30 -46Q0 -56 -30 -46L-31 -64Q-30 -80 -23 -84Z"), red("M-28 56Q0 62 28 56L32 66Q30 82 23 86Q0 91 -23 86Q-30 82 -32 66Z"), 36)


class Chronograph(DrawnLook):
    name, title, fonts, themes, wheels = "chronograph", "CHRONOGRAPH", {GEOMETRIC: "josefin.ttf", "Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {2 * BATTERY} temperature -20 40 {2 * OUTSIDE}"
    room_for_light = 6
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 432), "speed"), PowerCounter=((686, 364), "power"), Battery=((1350, 366), "battery"), RangeCounter=((1350, 434), "small"), Odometer=((250, 366), "small"),
                                              TripCounter=((250, 434), "small"), Outside=((1104, 74), "outside"), SpeedLimit=((500, 78), "limit")),
                  {"low": (474, 494), "side": (530, 494), "high": (474, 548), "fog": (530, 548), "hold": (1070, 494), "wheel": (1126, 494), "belt": (1098, 548)}, 19, {"left": (578, 46), "right": (1022, 46)}, 19, ((500, 78), 42),
                  (732, 164, 34, 36), ((914, 322), 70), {"SpeedNeedle": (WATCH[0], -SPEED), "PowerNeedle": (POWER_DIAL[0], -POWER), "BatteryNeedle": (RESERVE[0], -BATTERY), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0)},
                  (446, 172, 72, 32))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 294), "panel_speed"), PowerCounter=((208, 242), "tiny"), Battery=((100, 524), "panel"), Outside=((476, 524), "panel"), RangeCounter=((516, 62), "panel"),
                                                 TripCounter=((288, 140), "panel"), SpeedLimit=((56, 60), "panel_limit")),
                   seven_lamps(288, 510, 48, 46), 17, {"left": (44, 140), "right": (532, 140)}, 17, ((56, 60), 32), (200, 433, 44, 38), ((368, 212), 52),
                   {"SpeedNeedle": (PANEL_WATCH[0], -SPEED), "PowerNeedle": (PANEL_POWER[0], -POWER), "BatteryNeedle": (PANEL_RESERVE[0], -BATTERY), "TemperatureNeedle": (PANEL_OUTSIDE[0], -OUTSIDE)})

    def shapes(self, theme):
        steel = theme["steel"]
        hide = ('<filter id="hide" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="3" seed="5" result="n"/><feDiffuseLighting in="n" surfaceScale="2.2" diffuseConstant="1.05" lighting-color="#fff">'
                '<feDistantLight azimuth="225" elevation="55"/></feDiffuseLighting></filter>')
        glass = "<linearGradient id='glass' x1='0' y1='0' x2='.6' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.28'/><stop offset='.5' stop-color='#fff' stop-opacity='.04'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></linearGradient>"
        return ("<defs>" + linear("leather", *theme["leather"]) + linear("steel", *steel, to="x2='.7' y2='1'") + linear("other_steel", *reversed(steel), to="x2='.7' y2='1'") + light("weak", 2.4) + SHADOW + hide + glass
                + "".join(radial(name, (0, theme[name][0], 1), (1, theme[name][1], 1)) for name in ("dial", "sub", "ring")) + "</defs>")

    def background(self, theme, layout):
        ink, stitch, full = theme["ink"], theme["stitch"], layout.name == "full"
        reserve = [(0, .15, "#c8202a"), (.15, .3, AMBER), (.3, 1, theme["full"])]
        drawn = leather(layout.size, theme)
        if full:
            drawn += watch_dial(WATCH, theme) + power_dial(POWER_DIAL, theme) + clock_dial(CLOCK, theme) + quarter_dial(RESERVE, BATTERY, reserve, ("0", "25", "50", "75", "100"), theme)
            drawn += "".join(title(name, at, size, colour) for name, at, size, colour in (("KM/H", (800, 484), 13, ink), ("TOTAL KM", (250, 396), 11, ink), ("TRIP KM", (250, 463), 10, ink), ("RESERVE", (1350, 254), 11, ink), ("BATTERY %", (1350, 400), 11, ink),
                                                                                        ("RANGE KM", (1350, 463), 10, ink), ("OUTSIDE \u00b0C", (1104, 112), 11, stitch)))
            watches = WATCH, CLOCK, RESERVE
        else:
            drawn += watch_dial(PANEL_WATCH, theme) + power_dial(PANEL_POWER, theme) + quarter_dial(PANEL_RESERVE, BATTERY, reserve, (), theme)
            drawn += quarter_dial(PANEL_OUTSIDE, OUTSIDE, [(0, 1 / 3, "#4b8dff"), (1 / 3, .75, theme["full"]), (.75, 1, "#c8202a")], ("-20", "", "", "40"), theme)
            drawn += "".join(title(name, at, size, colour, 1) for name, at, size, colour in (("KM/H", (288, 328), 9, ink), ("TRIP KM", (288, 119), 8.5, ink), ("BATTERY %", (100, 547), 7.5, ink), ("OUTSIDE \u00b0C", (476, 547), 7.5, ink), ("RANGE KM", (516, 88), 9, stitch)))
            watches = PANEL_WATCH, PANEL_RESERVE, PANEL_OUTSIDE
        drawn += "".join(date_window(box, theme) for name, (_, box) in layout.counters.items() if name not in ("PowerCounter", "SpeedLimit")) + sunk_dial(layout.window) + "".join(reflection(watch, "url(#glass)") for watch in watches)
        left, top, step, height = layout.gears
        drawn += rect(left - 4, top - 4, 4 * step + 8, height + 8, fill="url(#steel)", rx=6, stroke="#0005") + rect(left, top, 4 * step, height, fill="url(#sub)", rx=3)
        (x, y), radius = layout.limit
        return drawn + circle(x, y, radius + 5, fill="url(#steel)", filter="url(#shadow)") + circle(x, y, radius, fill="#1a1510") + circle(x, y, radius * .77, fill=theme["limit"])

    def lamp(self, name, radius, theme, on):
        return glass_lamp(name, radius, on, "url(#steel)", theme["shines"], "#1a1510", "#8b8175", 4)

    def brake(self, width, height, theme, on):
        return (rect(-width / 2, -height / 2, width, height, fill="url(#steel)", rx=5) + rect(3 - width / 2, 3 - height / 2, width - 6, height - 6, fill=RED if on else "#35100f", rx=3)
                + title("BRAKE", (0, 0), height * .44, "#fff" if on else "#a2625c", 1))

    def gear(self, letter, width, height, theme, chosen):
        return ((rect(2 - width / 2, 2 - height / 2, width - 4, height - 4, fill=theme["needle"], rx=3) if chosen else "")
                + type_(letter, (0, 1.5), round(height * .62), "#fff" if chosen else theme["sub_ink"], 600, 85, extra="" if chosen else 'opacity=".5"'))

    def limit(self, radius, theme):
        return circle(0, 0, radius, fill="#c8202a") + circle(0, 0, radius * .77, fill=theme["limit"])

    def number(self, sign, width, height, theme, face):
        colour = {"tenth": theme["needle"], "sunk": theme["sub_ink"]}.get(face, theme["window_ink"])
        size = width * (1.72 if face == "sign" else 1.5)
        return lit(type_("\u2212" if sign == "-" else sign, (0, height * .03), round(size, 1), colour, 600 if face == "sign" else 500, 90), theme)

    def hands(self, layout, theme):
        if layout.name == "full":
            return {"SpeedNeedle": sweep(236, 9, theme), "PowerNeedle": self.small_hand(70, theme), "BatteryNeedle": sweep(147, 8, theme), "HourHand": leaf(101, 18, theme), "MinuteHand": leaf(155, 14, theme, 9)}
        return {"SpeedNeedle": sweep(155, 6.5, theme), "PowerNeedle": self.small_hand(52, theme), "BatteryNeedle": sweep(53, 4, theme), "TemperatureNeedle": sweep(53, 4, theme)}

    def small_hand(self, radius, theme):
        drawn = path(f"M{-radius * .035} {radius * .2}L{-radius * .018} {-radius * .78}H{radius * .018}L{radius * .035} {radius * .2}Z", fill=theme["sub_hand"])
        return Hand(drawn + circle(0, 0, radius * .075, fill="url(#steel)"), round(radius * .075) + 2, round(radius * .78) + 2, round(radius * .2) + 2)

    def scene(self, theme):
        behind, marks = stopwatch(theme)
        return Scene(self.shapes(theme), behind, car(theme), open_doors(theme), marks, number=Number((0, -8), (36, 52), lambda sign: type_(sign, (0, 2), 52, theme["sub_ink"], 500, 90), False))

    def tile(self, theme):
        x, y, radius = 53, 30, 24
        hand = placed(path("M-1.6 5L-.8 -20H.8L1.6 5Z", fill=theme["needle"]), x, y, 1, 40)
        return leather((106, 60), theme) + circle(x, y, radius + 3, fill="url(#steel)") + sunburst(x, y, radius, theme) + ticks((x, y), radius * .92, radius * .72, range(0, 360, 30), 2, theme["ink"]) + hand + circle(x, y, 3, fill="url(#steel)")

    def sidebar(self, theme):
        return {"back": leather((178, 600), theme), "front": "#fff3dc", "quiet": theme["stitch"], "tile": "#00000040", "mark": "#ff5a4a"}


if __name__ == "__main__":
    Chronograph().main(*sys.argv[1:])
