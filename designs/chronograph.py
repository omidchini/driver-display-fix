"""Builds the chronograph look, after steel wrist watches with leather straps on a wooden table, into build/chronograph/ui from the maker's own screens.

Usage: python designs/chronograph.py <the display's own ui folder> <Chrome program>
"""
import math
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, linear, path, placed, point, radial, rect, shining, ticks, type_, wedge, written
from drawn_look import DrawnLook, Hand, Layout, glass_lamp, reflection, stops, two_rows
from round_window import Scene
from vintage_pictures import walnut

GEOMETRIC = "Josefin"
THEMES = {
    "Day": dict(table=(112, 76, 50), leather=("#9a5a2c", "#7a4320", "#54290f"), stitch="#f3dfb8", steel_ink="#16202c", steel=("#ffffff", "#8b929a", "#eef1f4", "#5c636b", "#d5dae0"), dial=("#fdfdfb", "#c9ced2"), sun="#fff", brushed=.55, ink="#16202c",
                sub=("#1d2b3f", "#0c1420"), sub_ink="#f3f5f7", sub_hand="#ffffff", needle="#d8232e", hand="#16202c", steel_hand="url(#steel)", window_ink="#16202c", ring=("#1a2738", "#0b121c"), ring_ink="#f3f5f7", grain=.75, closed="#0c1420", full="#2fae74", limit="#fdfdfb", shines=False),
    "Night": dict(table=(30, 20, 13), leather=("#2a1a10", "#1c1109", "#0e0804"), stitch="#6d5a3d", steel_ink="#a8b4b8", steel=("#565c63", "#1a1d21", "#484e55", "#0d0f12", "#33383e"), dial=("#0c1720", "#04090d"), sun="#5fd9d0", brushed=.10, ink="#8ffff0",
                  sub=("#071018", "#020507"), sub_ink="#8ffff0", sub_hand="#ff6a3a", needle="#ff6a3a", hand="#a8fff2", steel_hand="#1b2b30", window_ink="#a8fff2", ring=("#060b10", "#020406"), ring_ink="#5fd9cc", grain=.5, closed="#020507", full="#1f7a63", limit="#061014", shines=True),
}
# The shades of the steel around something turned: dark at its edges, bright a little above its middle.
BARREL = 3, 1, 4, 0, 2, 4, 1, 1, 3, 3
AMBER, CHARGING = "#d98a1c", "#2fae74"
SPEED, POWER, BATTERY, OUTSIDE = 130, 130, 112, 112
MOST_SPEED, MOST_POWER = 240, 84
# What has a hand gets a small dial, a number alone stands in a window like the date.
WATCH, POWER_DIAL, OUTSIDE_DIAL, SPEED_DIAL = ((800, 300), 268), ((690, 300), 70), ((910, 300), 70), ((800, 411), 79)
CLOCK, DISTANCE_DIAL, RESERVE, DOORS_DIAL = ((250, 300), 194), ((250, 404), 70), ((1350, 300), 194), ((1350, 404), 70)
PANEL_WATCH, PANEL_POWER, PANEL_OUTSIDE, PANEL_SPEED = ((288, 212), 176), ((208, 212), 52), ((368, 212), 52), ((288, 296), 53)
PANEL_DOORS, PANEL_DISTANCE, PANEL_RESERVE, PANEL_CLOCK = ((66, 64), 52), ((510, 64), 52), ((100, 486), 72), ((476, 486), 72)
DISTANCE = 120
# The car from above, and where its windows are.
BODY = "M-26 -84Q0 -93 26 -84Q37 -80 38 -62L39 -36L46 -34L46 -27L39 -26V60Q38 82 27 87Q0 94 -27 87Q-38 82 -39 60V-26L-46 -27L-46 -34L-39 -36L-38 -62Q-37 -80 -26 -84Z"
CAR_SCALE = .93
WINDOWS = {"left_front": (-19, -13), "right_front": (19, -13), "left_back": (-19, 22), "right_back": (19, 22), "hood": (0, -65), "trunk": (0, 70)}
WHEELS = Wheels("chronograph", {"speed": (45, 74), "panel_speed": (29, 46), "total": (17, 30), "limit": (23, 38), "power": (14, 24), "panel": (15, 26), "tiny": (12, 22), "panel_limit": (15, 25)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})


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


def table(size, theme):
    return walnut(theme["table"], *size) + rect(0, 0, *size, fill="url(#lamplight)")


def strap(watch, height, theme):
    """Padded leather that runs under the watch, and the four steel lugs that hold it."""
    (x, y), radius = watch
    half, edge = radius * .5, radius * .05
    drawn = rect(x - half, -20, 2 * half, height + 40, fill="url(#leather)") + rect(x - half, -20, 2 * half, height + 40, filter="url(#hide)", style="mix-blend-mode:multiply", opacity=theme["grain"])
    drawn += rect(x - half, -20, 2 * half, height + 40, fill="url(#padding)")
    for side in (-1, 1):
        seam = f"M{x + side * (half - edge - 3):.1f} 0V{height}"
        drawn += path(seam, stroke="#0008", stroke_width=4) + path(seam, stroke=theme["stitch"], stroke_width=2.4, stroke_dasharray="10 6", stroke_linecap="round")
    lug = path(f"M{half:.1f} {-radius * .8:.1f}L{half:.1f} {-radius * 1.17:.1f}Q{half + radius * .06:.1f} {-radius * 1.2:.1f} {half + radius * .12:.1f} {-radius * 1.15:.1f}L{radius * .78:.1f} {-radius * .7:.1f}Z", fill="url(#steel)", stroke="#000", stroke_opacity=.5, stroke_width=.8)
    lugs = "".join(f'<g transform="translate({x} {y}) scale({across} {down})">{lug}</g>' for across in (-1, 1) for down in (-1, 1))
    return f'<g filter="url(#shadow)">{drawn}</g><g filter="url(#shadow)">{lugs}</g>'


def crown(radius):
    """Turned steel with grooves for the fingers, seen from the side, so the grooves lie closer together towards its edges. It points to the right."""
    neck, foot, top, half = radius * 1.05, radius * 1.115, radius * 1.215, radius * .088
    drawn = rect(neck, -half * .62, foot - neck + 2, half * 1.24, fill="url(#barrel)") + rect(neck, -half * .62, foot - neck + 2, half * 1.24, fill="#000", opacity=.35)
    drawn += path(f"M{foot:.1f} {-half * .86:.1f}L{foot + half * .16:.1f} {-half:.1f}H{top - half * .2:.1f}L{top:.1f} {-half * .78:.1f}V{half * .78:.1f}L{top - half * .2:.1f} {half:.1f}H{foot + half * .16:.1f}L{foot:.1f} {half * .86:.1f}Z", fill="url(#barrel)", stroke="#000", stroke_opacity=.55, stroke_width=.8)
    grooves = [half * .97 * math.sin(math.radians(turned)) for turned in range(-75, 76, 15)]
    for shift, colour, seen in ((0, "#000", .55), (half * .05 + .4, "#fff", .4)):
        drawn += path("".join(f"M{foot + half * .24:.1f} {y + shift:.1f}H{top - half * .3:.1f}" for y in grooves), stroke=colour, stroke_opacity=seen, stroke_width=max(.6, half * .055), fill="none")
    return drawn


def pusher(radius):
    """A round button on its stem, seen from the side. It points upwards."""
    part = lambda half, low, high, rounded: rect(-radius * half, -radius * high, 2 * radius * half, radius * (high - low), fill="url(#upright_barrel)", rx=rounded, stroke="#000", stroke_opacity=.5, stroke_width=.8)
    drawn = part(.028, 1.05, 1.17, 0) + rect(-radius * .028, -radius * 1.17, radius * .056, radius * .12, fill="#000", opacity=.3) + part(.044, 1.05, 1.10, 1.5) + part(.052, 1.15, 1.212, radius * .012)
    return drawn + rect(-radius * .046, -radius * 1.209, radius * .092, radius * .012, fill="#fff", opacity=.35, rx=radius * .006)


def case(watch, buttons=False):
    """Polished steel with a crown and, on the chronograph, two buttons."""
    (x, y), radius = watch
    drawn = placed(crown(radius), x, y, 1, 0) + ("".join(placed(pusher(radius), x, y, 1, turned) for turned in (61, 119)) if buttons else "")
    return f'<g filter="url(#shadow)">{drawn}</g>' + circle(x, y, radius * 1.085, fill="url(#steel)", filter="url(#shadow)") + circle(x, y, radius * 1.05, fill="url(#other_steel)") + circle(x, y, radius * 1.005, fill="#000a")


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


def date_window(box):
    left, top, width, height = box
    return (rect(left - 9, top - 4, width + 18, height + 8, fill="url(#steel)", rx=5, stroke="#0005") + rect(left - 5, top, width + 10, height, fill="url(#sub)", rx=2)
            + rect(left - 5, top, width + 10, height * .16, fill="#0003", rx=2))


def sunk_dial(dial):
    (x, y), radius = dial
    return circle(x, y, radius + 3, fill="url(#other_steel)") + circle(x, y, radius, fill="url(#sub)") + "".join(circle(x, y, radius * ring / 20, fill="none", stroke="#fff", stroke_width=.5, opacity=.07) for ring in range(3, 20))


def minute_track(dial, theme):
    (x, y), radius = dial
    return lit(ticks((x, y), radius * .96, radius * .93, range(0, 360, 6), 1, theme["sub_ink"], 'opacity=".55"') + ticks((x, y), radius * .96, radius * .90, range(0, 360, 30), 1.8, theme["sub_ink"]), theme)


def power_dial(dial, theme):
    (x, y), radius = dial
    middle, ink, large = (x, y), theme["sub_ink"], radius > 60
    steps = 16 if large else 8
    drawn = ticks(middle, radius * .94, radius * .85, [along(POWER, step / steps) for step in range(steps + 1)], 1.2, ink) + ticks(middle, radius * .94, radius * .79, [along(POWER, step / 4) for step in range(5)], 2.4, ink)
    drawn += "".join(number_on(name, point(middle, radius * .62, along(POWER, at / 4)), radius * .19, ink) for at, name in enumerate(("80", "40", "0", "40", "80"))) if large else ""
    drawn = sunk_dial(dial) + lit(drawn, theme) + arc(middle, radius * .97, -POWER, -1, radius * .045, CHARGING) + arc(middle, radius * .97, 1, POWER, radius * .045, AMBER)
    return drawn + title("POWER", (x, y - radius * (.28 if large else .40)), radius * .125 if large else 7, ink, 1)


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
    drawn = case(watch) + sunburst(x, y, radius, theme) + lit(ticks((x, y), radius * .97, radius * .925, range(0, 360, 6), max(.8, radius * .008), theme["ink"]), theme)
    drawn += "".join(applied((x, y), radius * (.66 if hour % 3 == 0 else .71), radius * .90, radius * .026, hour * 30, theme) for hour in range(1, 12) if hour != 6)
    return drawn + "".join(applied((x + side * radius * .042, y), radius * .69, radius * .90, radius * .026, 0, theme) for side in (-1, 1))


def quarter_scale(watch, reach, bands, numbers, ink, theme):
    """From the lower left to the lower right, with coloured bands above. On a large watch it lies at the edge, so that the small dials fit inside."""
    (x, y), radius = watch
    middle, large = (x, y), radius > 100
    edge = 1.07 if large else 1
    drawn = "".join(arc(middle, round(radius * .87 * edge, 1), along(reach, start), along(reach, end), radius * (.055 if large else .083), colour) for start, end, colour in bands)
    scale = ticks(middle, radius * .81 * edge, radius * (.77 if large else .71), [along(reach, at / 4) for at in range(5)], 4 if large else 2.4, ink)
    if large:
        scale += ticks(middle, radius * .81 * edge, radius * .82, [along(reach, at / 20) for at in range(21)], 1.8, ink)
    scale += "".join(number_on(name, point(middle, radius * (.67 if large else .56), along(reach, at / (len(numbers) - 1))), radius * (.105 if large else .19), ink) for at, name in enumerate(numbers) if name)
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


def distance_counter(theme):
    """Counts to seven, as the small dial of a chronograph counts minutes."""
    ink, turned = theme["sub_ink"], lambda step: along(DISTANCE, (step - 1) / 6)
    scale = ticks((0, 0), 94, 88, [turned(1 + step / 5) for step in range(31)], 1.3, ink) + ticks((0, 0), 94, 80, [turned(step) for step in range(1, 8)], 3.2, ink)
    scale += "".join(number_on(step, point((0, 0), 62, turned(step)), 23, ink) for step in range(1, 8))
    return lit(scale, theme) + arc((0, 0), 97, turned(1), turned(2), 5, theme["needle"]) + arc((0, 0), 97, turned(2), turned(3), 5, AMBER) + arc((0, 0), 97, turned(3), turned(7), 5, theme["full"]) + title("GAP", (0, 66), 13, ink, 2)


def distance_hand(theme):
    drawn = path("M-3.6 24L-1.8 -82H1.8L3.6 24Z", fill=theme["sub_hand"])
    return lit(drawn, theme) + circle(0, 0, 8, fill="url(#steel)")


def round_window(at, colour):
    x, y = at
    return circle(x, y, 17, fill="url(#other_steel)") + circle(x, y, 13.8, fill="#000") + circle(x, y, 13, fill=colour) + f'<ellipse cx="{x - 1}" cy="{y - 6}" rx="7.5" ry="3.4" fill="#fff" opacity=".28"/>'


def car(theme):
    """Pressed from silver, with a round window for every door, like those that count down to the start of a sailing race."""
    body, glass = path(BODY, fill="url(#polished)", stroke="#fff", stroke_opacity=.55 if not theme["shines"] else .2, stroke_width=1.6), dict(fill="#05080d", opacity=.8)
    drawn = path(BODY, fill="#000", opacity=.5, transform="translate(3 5)") + body
    drawn += path("M-29 -36Q0 -52 29 -36L25 -30Q0 -43 -25 -30Z", **glass) + path("M-26 40Q0 49 26 40L29 46Q0 57 -29 46Z", **glass)
    return minute_track(((0, 0), 100), theme) + placed(drawn + "".join(round_window(at, theme["closed"]) for at in WINDOWS.values()), 0, 0, CAR_SCALE, 0)


def open_doors(theme):
    return {door: placed(shining(circle(*at, 13, fill="#ff3427")) + round_window(at, "#f32a20"), 0, 0, CAR_SCALE, 0) for door, at in WINDOWS.items()}


class Chronograph(DrawnLook):
    name, title, fonts, themes, wheels = "chronograph", "CHRONOGRAPH", {GEOMETRIC: "josefin.ttf", "Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {2 * BATTERY} temperature -20 40 {2 * OUTSIDE} distance 1 7 {2 * DISTANCE}"
    room_for_light = 6
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 408), "speed"), PowerCounter=((690, 341), "power"), RangeCounter=((1350, 236), "total"), Odometer=((250, 203), "total"),
                                              TripCounter=((250, 253), "total"), Outside=((910, 341), "power"), SpeedLimit=((800, 497), "limit")),
                  {"low": (474, 494), "side": (530, 494), "high": (474, 548), "fog": (530, 548), "hold": (1070, 494), "wheel": (1126, 494), "belt": (1070, 548), "brake": (1126, 548)}, 19, {"left": (578, 46), "right": (1022, 46)}, 19, (752, 456, 96, 80),
                  (732, 164, 34, 36), DISTANCE_DIAL, DOORS_DIAL[0], {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (WATCH[0], -SPEED)), "TemperatureNeedle": (OUTSIDE_DIAL[0], -OUTSIDE), "PowerNeedle": (POWER_DIAL[0], -POWER), "BatteryNeedle": (RESERVE[0], -BATTERY), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 294), "panel_speed"), PowerCounter=((208, 243), "tiny"), Outside=((368, 243), "tiny"), RangeCounter=((100, 522), "panel"),
                                                 TripCounter=((288, 140), "panel"), SpeedLimit=((288, 352), "panel_limit")),
                   two_rows(288, 510, 48, 46), 17, {"left": (44, 150), "right": (532, 150)}, 17, (256, 324, 64, 54), (200, 433, 44, 38), PANEL_DISTANCE, PANEL_DOORS[0],
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_WATCH[0], -SPEED)), "PowerNeedle": (PANEL_POWER[0], -POWER), "BatteryNeedle": (PANEL_RESERVE[0], -BATTERY), "TemperatureNeedle": (PANEL_OUTSIDE[0], -OUTSIDE), "HourHand": (PANEL_CLOCK[0], 0), "MinuteHand": (PANEL_CLOCK[0], 0)})

    def shapes(self, theme):
        steel = theme["steel"]
        hide = ('<filter id="hide" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="3" seed="5" result="n"/><feDiffuseLighting in="n" surfaceScale="2.2" diffuseConstant="1.05" lighting-color="#fff">'
                '<feDistantLight azimuth="225" elevation="55"/></feDiffuseLighting></filter>')
        glass = "<linearGradient id='glass' x1='0' y1='0' x2='.6' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.28'/><stop offset='.5' stop-color='#fff' stop-opacity='.04'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></linearGradient>"
        lamplight = "<radialGradient id='lamplight' cx='.5' cy='.35' r='.75'><stop offset='0' stop-color='#fff' stop-opacity='.07'/><stop offset='.5' stop-opacity='0'/><stop offset='1' stop-opacity='.45'/></radialGradient>"
        padding = "<linearGradient id='padding'><stop offset='0' stop-opacity='.5'/><stop offset='.16' stop-opacity='.08'/><stop offset='.35' stop-color='#fff' stop-opacity='.10'/><stop offset='.84' stop-opacity='.08'/><stop offset='1' stop-opacity='.5'/></linearGradient>"
        return ("<defs>" + lamplight + padding + linear("leather", *theme["leather"]) + linear("steel", *steel, to="x2='.7' y2='1'") + linear("other_steel", *reversed(steel), to="x2='.7' y2='1'") + linear("polished", *(steel[at] for at in (3, 1, 0, 2, 0, 1, 3)), to="x2='1' y2='0'") + linear("barrel", *(steel[at] for at in BARREL)) + linear("upright_barrel", *(steel[at] for at in BARREL), to="x2='1' y2='0'") + light("weak", 2.4) + SHADOW + hide + glass
                + "".join(radial(name, (0, theme[name][0], 1), (1, theme[name][1], 1)) for name in ("dial", "sub", "ring")) + "</defs>")

    def background(self, theme, layout):
        ink, sub_ink, full = theme["ink"], theme["sub_ink"], layout.name == "full"
        mild = [(0, 1 / 3, "#4b8dff"), (1 / 3, .75, theme["full"]), (.75, 1, "#c8202a")]
        reserve = [(0, .15, "#c8202a"), (.15, .3, AMBER), (.3, 1, theme["full"])]
        drawn = table(layout.size, theme) + "".join(strap(watch, layout.size[1], theme) for watch in ((CLOCK, WATCH, RESERVE) if full else (PANEL_WATCH,)))
        if full:
            drawn += watch_dial(WATCH, theme) + power_dial(POWER_DIAL, theme) + sunk_dial(SPEED_DIAL) + clock_dial(CLOCK, theme) + case(RESERVE) + sunburst(*RESERVE[0], RESERVE[1], theme)
            drawn += quarter_scale(RESERVE, BATTERY, reserve, ("", "25", "50", "75", ""), ink, theme) + "".join(lit(number_on(name, (1350 + side * 126, 396), 20, ink), theme) for name, side in (("0", -1), ("100", 1)))
            drawn += "".join(title(name, (x, y), 8.5, ink) for name, x, y in (("TOTAL KM", 250, 228), ("TRIP KM", 250, 277), ("BATTERY %", 1350, 201), ("RANGE KM", 1350, 261)))
            drawn += sunk_dial(OUTSIDE_DIAL) + quarter_scale(OUTSIDE_DIAL, OUTSIDE, mild, ("-20", "", "", "40"), sub_ink, theme) + title("OUTSIDE \u00b0C", (910, 280), 8, sub_ink, .5)
            watches = WATCH, CLOCK, RESERVE
        else:
            watches = PANEL_WATCH, PANEL_RESERVE, PANEL_DOORS, PANEL_DISTANCE, PANEL_CLOCK
            drawn += watch_dial(PANEL_WATCH, theme) + power_dial(PANEL_POWER, theme) + sunk_dial(PANEL_SPEED) + "".join(case(watch) for watch in watches[1:4]) + clock_dial(PANEL_CLOCK, theme)
            drawn += sunburst(*PANEL_RESERVE[0], PANEL_RESERVE[1], theme) + quarter_scale(PANEL_RESERVE, BATTERY, reserve, (), ink, theme)
            drawn += sunk_dial(PANEL_OUTSIDE) + quarter_scale(PANEL_OUTSIDE, OUTSIDE, mild, (), sub_ink, theme)
            drawn += "".join(title(name, at, size, colour, 1) for name, at, size, colour in (("TRIP KM", (288, 119), 8.5, ink), ("BATTERY %", (100, 459), 7.5, ink), ("RANGE KM", (100, 545), 7.5, ink), ("OUTSIDE \u00b0C", (368, 191), 6.5, sub_ink)))
        drawn += "".join(date_window(layout.counters[name][1]) for name in ("Odometer", "TripCounter", "RangeCounter") if name in layout.counters) + sunk_dial(layout.window) + sunk_dial((layout.doors, layout.window[1])) + "".join(reflection(watch, "url(#glass)") for watch in watches)
        left, top, step, height = layout.gears
        drawn += rect(left - 4, top - 4, 4 * step + 8, height + 8, fill="url(#steel)", rx=6, stroke="#0005") + rect(left, top, 4 * step, height, fill="url(#sub)", rx=3)
        return drawn

    def lamp(self, name, radius, theme, on):
        return glass_lamp(name, radius, on, "url(#steel)", theme["shines"], "#1a1510", "#8b8175", 4)

    def gear(self, letter, width, height, theme, chosen):
        return ((rect(2 - width / 2, 2 - height / 2, width - 4, height - 4, fill=theme["needle"], rx=3) if chosen else "")
                + type_(letter, (0, 1.5), round(height * .62), "#fff" if chosen else theme["sub_ink"], 600, 85, extra="" if chosen else 'opacity=".5"'))

    def limit(self, width, height, theme, known):
        """A steel plate with a window, like the one for the date."""
        band, side = height * .23, width * .09
        drawn = rect(1.5 - width / 2, 1.5 - height / 2, width - 3, height - 3, fill="url(#steel)", rx=height * .16, stroke="#0008", stroke_width=1.5)
        window = side - width / 2, band - height / 2, width - 2 * side, height - 2 * band
        drawn += rect(window[0] - 1.5, window[1] - 1.5, window[2] + 3, window[3] + 3, fill="url(#other_steel)", rx=4) + rect(*window, fill=theme["limit"], rx=3) + rect(window[0], window[1], window[2], window[3] * .14, fill="#0003", rx=3)
        colour = theme["steel_ink"]
        drawn += title("MAX", (0, 1.5 - (height - band) / 2), band * .66, theme["needle"] if known else colour, 1.5)
        return drawn + title("KM/H", (0, (height - band) / 2 - 1.5), band * .56, colour, 1)

    def number(self, sign, width, height, theme, face):
        colour = {"tenth": theme["needle"], "sign": theme["window_ink"]}.get(face, theme["sub_ink"])
        size = width * (1.72 if face == "sign" else 1.5)
        return lit(type_("\u2212" if sign == "-" else sign, (0, height * .03), round(size, 1), colour, 600 if face == "sign" else 500, 90), theme)

    def hands(self, layout, theme):
        clamp = path("M-13 -205H19Q22 -205 20.5 -202L5.6 -176Q3 -173 .4 -176L-14.5 -202Q-16 -205 -13 -205Z", fill=theme["needle"], stroke="url(#steel)", stroke_width=2.4) + circle(3, -195, 4.6, fill="#0008") + circle(3, -195, 3.8, fill="#eafff4")
        waiting = stops((WATCH if layout.name == "full" else PANEL_WATCH)[1], clamp, theme["needle"])
        if layout.name == "full":
            return waiting | {"SpeedNeedle": sweep(236, 9, theme), "PowerNeedle": self.small_hand(70, theme), "TemperatureNeedle": self.small_hand(70, theme), "BatteryNeedle": sweep(162, 8, theme), "HourHand": leaf(101, 18, theme), "MinuteHand": leaf(155, 14, theme, 9)}
        return waiting | {"SpeedNeedle": sweep(155, 6.5, theme), "PowerNeedle": self.small_hand(52, theme), "BatteryNeedle": sweep(53, 4, theme), "TemperatureNeedle": self.small_hand(52, theme), "HourHand": leaf(37, 7, theme), "MinuteHand": leaf(57, 5.5, theme, 4)}

    def small_hand(self, radius, theme):
        drawn = path(f"M{-radius * .035} {radius * .2}L{-radius * .018} {-radius * .78}H{radius * .018}L{radius * .035} {radius * .2}Z", fill=theme["sub_hand"])
        return Hand(drawn + circle(0, 0, radius * .075, fill="url(#steel)"), round(radius * .075) + 2, round(radius * .78) + 2, round(radius * .2) + 2)

    def scene(self, theme):
        return Scene(self.shapes(theme), distance_counter(theme), car(theme), open_doors(theme), hand=distance_hand(theme), hand_rests_at=-DISTANCE)

    def tile(self, theme):
        x, y, radius = 53, 30, 24
        hand = placed(path("M-1.6 5L-.8 -20H.8L1.6 5Z", fill=theme["needle"]), x, y, 1, 40)
        return leather((106, 60), theme) + circle(x, y, radius + 3, fill="url(#steel)") + sunburst(x, y, radius, theme) + ticks((x, y), radius * .92, radius * .72, range(0, 360, 30), 2, theme["ink"]) + hand + circle(x, y, 3, fill="url(#steel)")

    def sidebar(self, theme):
        return {"back": leather((178, 600), theme), "front": "#fff3dc", "quiet": theme["stitch"], "tile": "#00000040", "mark": "#ff5a4a"}


if __name__ == "__main__":
    Chronograph().main(*sys.argv[1:])
