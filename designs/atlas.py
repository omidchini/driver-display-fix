"""Builds the atlas look, after old star charts by day and the night sky by night, into build/atlas/ui from the maker's own screens.
A small sun travels around the ring with the speed, and the moon fills up with the battery.

Usage: python designs/atlas.py <the display's own ui folder> <Chrome program>
"""
import math
import sys

from assembly import FULL, Wheels
from drawing import SHADOW, arc, circle, icon, kilowatts_at, light, linear, path, placed, point, radial, rect, scattered, shining, sidebar_board, ticks, written
from drawn_look import LAMP_COLOURS, Column, DrawnLook, Hand, Layout, doors, two_rows
from round_window import Scene
from vintage_pictures import RED

SERIF, SUN_INK, RIM = "Garamond", "#3a1c04", "#8a5c17"
THEMES = {
    "Day": dict(paper=("#f6ecd4", "#e6d5ae"), ink="#22305c", soft="#5a6791", gold=("#f7dd96", "#b07d28", "#eccb74", "#8a5c17"), sky=("#2c4181", "#101a45"), star="#fff4d0", line="#e7c46b", digit="#fff4d8",
                sun=("#ffe28a", "#f0a82e", "#d97b16"), accent="#b5341f", moon=("#fffdf2", "#d9d2bd"), dark="#1a2550", value="#22305c", off="#cdbb8f", mark="#8d7a4c", dial="#f6ecd4", card="#f6ecd4", shines=False),
    "Night": dict(paper=("#0c1230", "#04060f"), ink="#d9b765", soft="#d9b765", gold=("#d9b765", "#5f4316", "#b8924a", "#3c290c"), sky=("#0e1638", "#03050f"), star="#fff0c8", line="#b8924a", digit="#ffe9b4",
                  sun=("#ffd873", "#e8932a", "#a8500f"), accent="#ff6a45", moon=("#f6efdb", "#b3ab95"), dark="#070b1c", value="#ffe0a0", off="#2a2a3a", mark="#6b6350", dial="url(#sky)", card="#070b1e", shines=True),
}
SPEED, POWER, BATTERY = (-135, 270), 118, (-120, 240)
MOST_SPEED, MOST_POWER = 240, 80
PHASES = 21
MOON = .50
WHEELS = Wheels("atlas", {"speed": (84, 140), "panel_speed": (55, 94), "total": (19, 40), "small": (17, 36), "clock": (21, 44), "limit": (19, 40), "panel_limit": (14, 30), "panel": (13, 28), "tiny": (11, 24)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "Speed": dict.fromkeys(range(3), "sky"), "Battery": dict.fromkeys(range(3), "sky"), "SpeedLimit": dict.fromkeys(range(3), "sky"), "PowerCounter": dict.fromkeys(range(3), "sun")}, {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)}, fades=True)

RING, SUN_DIAL, MOON_DIAL = ((800, 298), 254), ((246, 218), 172), ((1354, 218), 172)
PANEL_RING, PANEL_SUN_DIAL, PANEL_MOON_DIAL = ((288, 204), 168), ((98, 456), 72), ((478, 456), 72)
FULL_CARDS = {"TOTAL KM": (310, 458, 166, 68), "TRIP KM": (310, 538, 140, 68), "CLOCK": (1290, 458, 140, 68), "RANGE KM": (1290, 538, 140, 68), "OUTSIDE \u00b0C": (1108, 70, 104, 64)}
PANEL_CARDS = {"TRIP KM": (288, 420, 150, 54), "OUTSIDE \u00b0C": (98, 562, 104, 46), "RANGE KM": (478, 562, 104, 46)}

# Real constellations, each in its own small box: stars with their size, and the lines between them.
CONSTELLATIONS = {
    "bear": ([(0, 38, 3), (38, 30, 2.6), (66, 40, 2.6), (96, 48, 2.2), (108, 78, 2.8), (158, 72, 3), (152, 36, 3.2)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
    "hunter": ([(20, 0, 3.6), (78, 8, 2.8), (38, 62, 2.6), (50, 58, 2.6), (62, 54, 2.6), (28, 118, 2.6), (88, 112, 3.8), (50, -22, 1.8)], [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 7), (7, 1), (0, 1), (5, 6)]),
    "swan": ([(60, 0, 3.6), (56, 38, 3), (20, 54, 2.6), (-16, 74, 2.2), (92, 26, 2.6), (126, 8, 2.2), (48, 78, 2), (40, 118, 2.8)], [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (1, 6), (6, 7)]),
}
CRATERS = (.25, -.45, .17), (.52, .05, .13), (.12, .18, .21), (.42, .5, .12), (-.12, -.18, .13), (-.02, .62, .10), (.62, -.32, .08), (-.22, .36, .09), (.06, -.72, .08)
BODY = (-22, -82), (22, -82), (33, -54), (33, 58), (23, 84), (-23, 84), (-33, 58), (-33, -54)
ROOF = (-23, -34), (23, -34), (23, 48), (-23, 48)


def type_(text, at, size, colour, spacing=0, turned=0, extra=""):
    return written(text, at, size, colour, SERIF, 700, spacing, turned, extra=extra)


def on_speed(value):
    return SPEED[0] + value * SPEED[1] / MOST_SPEED


def on_power(value):
    return value / MOST_POWER * POWER


def on_battery(share):
    return BATTERY[0] + share * BATTERY[1]


def star(x, y, radius, colour):
    return path("M" + "L".join("{:.1f} {:.1f}".format(*point((x, y), radius * (1 if spike % 2 == 0 else .36), spike * 45)) for spike in range(8)) + "Z", fill=colour)


def constellation(name, x, y, scale, line, dot, seen):
    stars, between = CONSTELLATIONS[name]
    drawn = "".join(path(f"M{stars[one][0]} {stars[one][1]}L{stars[other][0]} {stars[other][1]}", stroke=line, stroke_width=1.1 / scale ** .5) for one, other in between)
    return placed(drawn + "".join(star(left, top, size * 2.3, dot) for left, top, size in stars), x, y, scale, extra=f'opacity="{seen}"')


def sun(x, y, radius, rays=16):
    ray = lambda number: path(f"M{-radius * .17} {-radius * 1.06}L0 {-radius * (1.75 if number % 2 == 0 else 1.42)}L{radius * .17} {-radius * 1.06}Z", fill="url(#gold)")
    return "".join(placed(ray(number), x, y, 1, number * 360 / rays) for number in range(rays)) + circle(x, y, radius, fill="url(#sun)", stroke=RIM, stroke_width=1)


def lit_part(x, y, radius, share):
    """The lit part of a moon, from new to full."""
    bow = 1 - 2 * share
    return f"M{x} {y - radius}A{radius} {radius} 0 0 1 {x} {y + radius}A{abs(bow) * radius:.2f} {radius} 0 0 {0 if bow > 0 else 1} {x} {y - radius}Z"


def moon(x, y, radius, share, theme):
    drawn = circle(x, y, radius, fill=theme["dark"], stroke=theme["star"], stroke_opacity=.35)
    if not share:
        return drawn
    name, lit = f"phase{share * 100:.0f}", lit_part(x, y, radius, share)
    craters = "".join(circle(x + across * radius, y + down * radius, size * radius, fill="#8f8870", opacity=.3)
                      + circle(x + across * radius + size * radius * .15, y + down * radius + size * radius * .18, size * radius * .82, fill="#fffdf0", opacity=.28) for across, down, size in CRATERS)
    return drawn + f'<clipPath id="{name}"><path d="{lit}"/></clipPath>' + shining(path(lit, fill="url(#moon)"), "weak") + f'<g clip-path="url(#{name})">{craters}</g>'


def waiting_moon(away, radius, theme):
    """A dark moon waits on the ring a little above the limit."""
    return circle(0, -away, radius * 1.12, fill=theme["dark"], stroke="url(#gold)", stroke_width=radius * .22) + path(lit_part(0, -away, radius * .95, .16), fill=theme["moon"][0])


def eclipse(away, radius):
    """Once the sun has passed the moon, a red light shines around it."""
    glow = '<defs><radialGradient id="corona"><stop offset=".40" stop-color="#ff2a16"/><stop offset=".62" stop-color="#ff2a16" stop-opacity=".55"/><stop offset="1" stop-color="#ff2a16" stop-opacity="0"/></radialGradient></defs>'
    return glow + circle(0, -away, radius * 2.45, fill="url(#corona)") + circle(0, -away, radius * 1.12, fill="#1a0503", stroke="#ffb39a", stroke_width=radius * .2)


def rim(dial, inside):
    (x, y), radius = dial
    return circle(x, y, radius * 1.05, fill="url(#gold)", filter="url(#shadow)") + circle(x, y, radius * 1.02, fill=inside)


def stars_in(x, y, radius, count, theme, seed):
    return placed(scattered(2 * radius, 2 * radius, count, theme["star"], seed, lambda left, top: math.hypot(left - radius, top - radius) < radius * .96), x - radius, y - radius)


def paper(size, theme, middle):
    """An old chart by day, and the night sky itself by night."""
    width, height = size
    drawn = rect(0, 0, width, height, fill="url(#paper)") + rect(0, 0, width, height, filter="url(#milky)" if theme["shines"] else "url(#stained)", opacity=.8 if theme["shines"] else .5)
    if theme["shines"]:
        drawn += scattered(width, height, width * height // 2600, theme["star"], 3)
    net = "".join(circle(*middle, radius) for radius in range(330, 1000, 95)) + "".join(path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point(middle, 300, angle), *point(middle, 1000, angle))) for angle in range(0, 360, 15))
    drawn += f'<g opacity="{.20 if theme["shines"] else .26}" stroke="{theme["ink"]}" fill="none">{net}</g>'
    return drawn + "".join(rect(edge, edge, width - 2 * edge, height - 2 * edge, fill="none", rx=2, stroke=theme["ink"], stroke_width=line) for edge, line in ((10, 2.4), (17, 1)))


def ring(dial, theme):
    """The graduated circle of an old instrument, on which the sun travels, around a piece of sky."""
    (x, y), radius = dial
    middle, inner = (x, y), radius * .82
    drawn = circle(x, y, radius * 1.07, fill="url(#gold)", filter="url(#shadow)") + circle(x, y, radius * 1.03, fill=theme["dial"])
    drawn += ticks(middle, radius * 1.015, radius * .975, [on_speed(value) for value in range(0, 241, 2)], 1, theme["ink"]) + ticks(middle, radius * 1.015, radius * .955, [on_speed(value) for value in range(0, 241, 10)], 2, theme["ink"])
    for value in range(0, 241, 20):
        angle = on_speed(value)
        drawn += type_(value, point(middle, radius * .895, angle), radius * .095, theme["accent"] if value > 130 else theme["ink"], turned=angle + (180 if abs(angle) > 100 else 0))
    drawn += arc(middle, radius, on_speed(130), on_speed(240), radius * .012, theme["accent"]) + circle(x, y, inner * 1.02, fill="url(#gold)") + circle(x, y, inner, fill="url(#sky)")
    drawn += stars_in(x, y, inner, round(inner * 1.1), theme, 11)
    sphere = circle(x, y, inner * .86) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{inner * across}" ry="{inner * down}" transform="rotate({turned} {x} {y})"/>' for across, down, turned in ((.86, .34, 0), (.34, .86, 0), (.86, .30, -23.5)))
    return drawn + f'<g fill="none" stroke="{theme["line"]}" opacity=".30">{sphere}</g>'


def sun_dial(dial, theme):
    """The red hand leans right to drive and left to charge."""
    (x, y), radius = dial
    middle, ink = (x, y), theme["ink"]
    drawn = rim(dial, theme["dial"]) + "".join(circle(x, y, radius * share, fill="none", stroke=ink) for share in (.80, .77))
    drawn += ticks(middle, radius * .97, radius * .92, [on_power(value) for value in range(-80, 81, 4 if radius > 100 else 10)], 1.1, ink) + ticks(middle, radius * .97, radius * .89, [on_power(value) for value in range(-80, 81, 20)], 2.4, ink)
    drawn += arc(middle, radius * .995, on_power(-80), on_power(-1), radius * .028, "#3c8a5c") + arc(middle, radius * .995, on_power(1), on_power(80), radius * .028, "#d98a1c")
    drawn += "".join(type_(kilowatts_at(value), point(middle, radius * .655, on_power(value)), radius * .13, ink) for value in range(-80, 81, 40)) if radius > 100 else ""
    size = sun_of(radius)
    flame = lambda number: path(f"M{-size * .20} {-size * .97}Q{-size * .07} {-size * 1.40} {size * .07 * (number % 2)} {-size * (1.45 if number % 2 else 1.67)}Q{size * .1} {-size * 1.33} {size * .20} {-size * .97}Z", fill="url(#gold)")
    drawn += "".join(placed(flame(number), x, y, 1, number * 20) for number in range(18)) + circle(x, y, size, fill="url(#sun)", stroke=RIM)
    return drawn + (type_("POWER", (x, y + radius * .86), radius * .10, ink, 2) if radius > 100 else "")


def sun_of(radius):
    """The number needs more room on a small dial."""
    return radius * (.24 if radius > 100 else .34)


def moon_dial(dial, theme):
    (x, y), radius = dial
    drawn = rim(dial, "url(#sky)") + stars_in(x, y, radius, round(radius * .5), theme, 7) + arc((x, y), radius * .80, on_battery(0), on_battery(1), 1, theme["line"], 'opacity=".7"')
    for step in range(9):
        left, top = point((x, y), radius * .80, on_battery(step / 8))
        drawn += circle(left, top, radius * .088, fill=theme["dark"], stroke=theme["line"]) + (path(lit_part(left, top, radius * .088, step / 8), fill=theme["moon"][0]) if step else "")
    return drawn + (type_("BATTERY %", (x, y + radius * .89), radius * .09, theme["line"], 1.5) if radius > 100 else "")


def card(name, box, theme):
    """A cartouche as in the corner of an old chart."""
    x, y, width, height = box
    left, top, right, low, notch = x - width / 2, y - height / 2, x + width / 2, y + height / 2, 8
    edge = (f"M{left + notch} {top}H{right - notch}Q{right - notch} {top + notch} {right} {top + notch}V{low - notch}Q{right - notch} {low - notch} {right - notch} {low}H{left + notch}"
            f"Q{left + notch} {low - notch} {left} {low - notch}V{top + notch}Q{left + notch} {top + notch} {left + notch} {top}Z")
    return path(edge, fill=theme["card"], stroke=theme["ink"], stroke_width=2) + type_(name, (x, y - height * .29), max(10, height * .16), theme["soft"], 1.8)


def sky_window(seed, count, theme, room=lambda x: True):
    return circle(0, 0, 100, fill="url(#sky)") + placed(scattered(200, 200, count, theme["star"], seed, lambda x, y: math.hypot(x - 100, y - 100) < 96 and room(x - 100)), -100, -100)


def tail(step):
    """A piece of the comet's tail, wider the further it is from the comet."""
    y = -41 + step * 20
    return arc((0, -70), y + 70, 159, 201, 12.5, "#f2b04a", f'stroke-linecap="round" opacity="{.95 - step * .05:.2f}"') + star(0, y, 6.6 + step * .5, "#fff3cf")


def comet(theme):
    behind = sky_window(23, 70, theme, lambda x: abs(x) > 26) + "".join(f'<g opacity=".15">{tail(step)}</g>' for step in range(7))
    return behind + circle(0, -70, 28, fill="url(#halo)") + shining(circle(0, -70, 10.5, fill="url(#sun)")), [shining(tail(step)) for step in range(7)]


def car_of_stars(theme):
    outline = "M" + "L".join(f"{x} {y}" for x, y in BODY) + "Z"
    inside = "M-23 -34L23 -34L20 -10V26L23 48H-23L-20 26V-10ZM-33 -12L-20 -10M33 -12L20 -10M-33 20L-20 22M33 20L20 22"
    return (sky_window(29, 80, theme) + path(outline, fill="none", stroke=theme["line"], stroke_width=2) + path(inside, fill="none", stroke=theme["line"], stroke_width=1.3, opacity=.8)
            + "".join(star(x, y, 8, theme["star"]) for x, y in BODY) + "".join(star(x, y, 5, theme["star"]) for x, y in ROOF))


def red_stars(corners, tip):
    drawn = path("M" + "L".join(f"{x} {y}" for x, y in corners) + "Z", fill="#ff5a3c", fill_opacity=.28, stroke="#ff5a3c", stroke_width=3)
    return shining(drawn + star(*tip, 15, "#ff8a65") + "".join(star(x, y, 8, "#ff8a65") for x, y in corners if (x, y) != tip))


def open_doors():
    return doors(red_stars([(-33, -30), (-76, -6), (-33, 6)], (-76, -6)), red_stars([(-22, -82), (22, -82), (0, -46)], (0, -46)), red_stars([(-22, 84), (22, 84), (0, 56)], (0, 56)), 40)


class Atlas(DrawnLook):
    name, title, fonts, themes, wheels = "atlas", "STAR ATLAS", {SERIF: "garamond.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {SPEED[1]} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {BATTERY[1]}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 300), "speed"), PowerCounter=(SUN_DIAL[0], "small"), Battery=((1354, 338), "small"), Odometer=((310, 467), "total"), TripCounter=((310, 548), "small"),
                                              Clock=((1290, 467), "clock"), RangeCounter=((1290, 548), "total"), Outside=((1108, 80), "small"), SpeedLimit=((800, 173), "limit")),
                  {"low": (432, 470), "side": (486, 470), "high": (432, 526), "fog": (486, 526), "hold": (1114, 470), "wheel": (1168, 470), "belt": (1114, 526), "brake": (1168, 526)}, 19, {"left": (566, 540), "right": (1034, 540)}, 22,
                  (752, 124, 96, 96), (684, 410, 58, 72), ((1462, 498), 78), (138, 498),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (RING[0], SPEED[0])), "PowerNeedle": (SUN_DIAL[0], -POWER), "BatteryNeedle": (MOON_DIAL[0], BATTERY[0])})
    panel = Layout("panel", (576, 600), WHEELS.places(Speed=((288, 200), "panel_speed"), PowerCounter=(PANEL_SUN_DIAL[0], "tiny"), Battery=((478, 506), "tiny"), TripCounter=((288, 427), "panel"),
                                                      RangeCounter=((478, 569), "panel"), Outside=((98, 569), "panel"), SpeedLimit=((288, 114), "panel_limit")),
                   two_rows(288, 480, 46, 50), 16,
                   {"left": (38, 150), "right": (538, 150)}, 16, (254, 80, 68, 68), (212, 274, 38, 48), ((512, 64), 50), (64, 64),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_RING[0], SPEED[0])), "PowerNeedle": (PANEL_SUN_DIAL[0], -POWER), "BatteryNeedle": (PANEL_MOON_DIAL[0], BATTERY[0])})
    instruments = {"full": (RING, SUN_DIAL, MOON_DIAL, FULL_CARDS), "panel": (PANEL_RING, PANEL_SUN_DIAL, PANEL_MOON_DIAL, PANEL_CARDS)}

    def shapes(self, theme):
        old = '<feTurbulence type="fractalNoise" baseFrequency=".012 .016" numOctaves="5" seed="14"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .28  0 0 0 0 .08  1.5 0 0 0 -.62"/>'
        milky = '<feTurbulence type="fractalNoise" baseFrequency=".005 .012" numOctaves="5" seed="8"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .50  0 0 0 0 .85  1.9 0 0 0 -.92"/>'
        whole = 'x="0" y="0" width="100%" height="100%"'
        return ("<defs>" + radial("paper", (0, theme["paper"][0], 1), (1, theme["paper"][1], 1), at="cx='.5' cy='.45' r='.75'") + linear("gold", *theme["gold"], to="x2='.7' y2='1'")
                + radial("sky", (0, theme["sky"][0], 1), (1, theme["sky"][1], 1)) + radial("sun", (0, theme["sun"][0], 1), (.6, theme["sun"][1], 1), (1, theme["sun"][2], 1))
                + radial("moon", (0, theme["moon"][0], 1), (.75, theme["moon"][0], 1), (1, theme["moon"][1], 1), at="cx='.45' cy='.42' r='.6'") + radial("halo", (0, theme["star"], .55), (1, theme["star"], 0))
                + light("weak", 2.2) + light("strong", 5) + SHADOW + f'<filter id="stained" {whole}>{old}</filter><filter id="milky" {whole}>{milky}</filter></defs>')

    def background(self, theme, layout):
        speed, power, battery, cards = self.instruments[layout.name]
        drawn = paper(layout.size, theme, speed[0])
        if layout.name == "full":
            drawn += constellation("bear", 446, 44, .62, theme["ink"], theme["ink"], .5) + constellation("hunter", 448, 250, .72, theme["ink"], theme["ink"], .5) + constellation("swan", 1094, 250, .55, theme["ink"], theme["ink"], .5)
        drawn += sun_dial(power, theme) + moon_dial(battery, theme) + ring(speed, theme) + "".join(card(name, box, theme) for name, box in cards.items())
        (x, y), radius = speed
        drawn += type_("KM / H", (x, y + radius * (.36 if layout.name == "full" else .33)), radius * .066, theme["line"], 3.5)
        radius = layout.window[1]
        return drawn + "".join(circle(x, y, radius + 6, fill="url(#gold)", filter="url(#shadow)") + circle(x, y, radius, fill="url(#sky)") for x, y in (layout.window[0], layout.doors))

    def lamp(self, name, radius, theme, on):
        glass = circle(0, 0, radius, fill=LAMP_COLOURS[name] if on else theme["off"])
        ink = theme["mark"] if not on else "#fff" if LAMP_COLOURS[name] == RED else "#0d1330"
        return circle(0, 0, radius + 3.5, fill="url(#gold)") + (shining(glass) if on and theme["shines"] else glass) + icon(name, (0, 1), radius * 1.3, ink)

    def gear(self, letter, width, height, theme, chosen):
        size = min(width * .55, height * .48)
        return shining(sun(0, 0, size * .60)) + type_(letter, (0, 1), size, SUN_INK) if chosen else type_(letter, (0, 1), size, theme["star"], extra='opacity=".55"')

    def limit(self, width, height, theme, known):
        """A crescent that holds the number, the same moon that waits on the ring."""
        radius = width * .48
        crescent = path(f"M{-radius * .80:.1f} {-radius * .60:.1f}A{radius:.1f} {radius:.1f} 0 1 0 {radius * .80:.1f} {-radius * .60:.1f}A{radius * .86:.1f} {radius * .86:.1f} 0 1 1 {-radius * .80:.1f} {-radius * .60:.1f}Z", fill="url(#gold)", opacity=1 if known else .35)
        return crescent + type_("MAX", (0, -radius * .56), radius * .28, theme["moon"][0], 1.5, extra="" if known else 'opacity=".35"')

    def number(self, sign, width, height, theme, face):
        colour = {"sky": theme["digit"], "sun": SUN_INK, "tenth": theme["accent"]}.get(face, theme["value"])
        # In the middle of the sun, a number that is a little low stands out.
        low = {"-": -.11, "+": -.11}.get(sign, -.055) if face == "sun" else .03
        return type_("\u2212" if sign == "-" else sign, (0, height * low), width * 2.05, colour)

    def hands(self, layout, theme):
        (_, speed), (_, power), (_, battery) = self.instruments[layout.name][:3]
        size, side = speed * .052, round(speed * .13)
        start = sun_of(power) * 1.05
        hand = path(f"M{-power * .022} {-start}L{-power * .012} {-power * .80}L0 {-power * .90}L{power * .012} {-power * .80}L{power * .022} {-start}Z", fill=theme["accent"])
        return {"SpeedNeedle": Hand(circle(0, -speed * .99, side, fill="url(#halo)") + shining(sun(0, -speed * .99, size)), side, round(speed * .99 + side), 2),
                "LimitStop": Hand(waiting_moon(speed * .99, size, theme), side, round(speed * .99 + side), 2), "LitStop": Hand(eclipse(speed * .99, size), side, round(speed * .99 + side), 2),
                "PowerNeedle": Hand(hand, round(power * .05) + 2, round(power * .92), 2),
                "BatteryNeedle": Hand(path(f"M0 {-battery * .90}L{-battery * .055} {-battery}H{battery * .055}Z", fill=theme["accent"]), round(battery * .07) + 1, round(battery), 2)}

    def columns(self, layout, theme):
        (x, y), radius = self.instruments[layout.name][2]
        half = round(radius * MOON) + 6
        drawn = "".join(placed(moon(half, half, half - 6, phase / (PHASES - 1), theme), 0, 2 * half * phase) for phase in range(PHASES))
        return {"BatteryPictures": Column((x - half, round(y - radius * .06) - half, 2 * half, 2 * half), 2 * half * PHASES, drawn)}

    def scene(self, theme):
        behind, marks = comet(theme)
        return Scene(self.shapes(theme), behind, car_of_stars(theme), open_doors(), marks)

    def tile(self, theme):
        sky = rect(0, 0, 106, 60, fill="url(#sky)") + scattered(106, 60, 34, theme["star"], 5)
        return sky + arc((40, 34), 22, -135, 135, 3, theme["line"]) + sun(*point((40, 34), 22, -40), 5) + moon(82, 28, 13, .72, theme)

    def sidebar(self, theme):
        return {"back": sidebar_board(paper((178, 600), theme, (89, 300)), (1.5, 3, theme["ink"]), (6, 1, theme["accent"])), "front": theme["ink"], "quiet": theme["ink"], "tile": "#22305c22", "mark": theme["accent"]}


if __name__ == "__main__":
    Atlas().main(*sys.argv[1:])
