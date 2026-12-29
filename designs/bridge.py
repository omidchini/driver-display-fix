"""Builds the bridge look, after the wheelhouse of an old ship with brass, teak and an engine telegraph, into build/bridge/ui from the maker's own screens.

Usage: python designs/bridge.py <the display's own ui folder> <Chrome program>
"""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, linear, path, placed, point, radial, rect, shining, ticks, wedge, written
from drawn_look import CAR, CAR_LINES, CAR_WINDOWS, DrawnLook, Hand, Layout, doors, glass_lamp, reflection, stops, two_rows
from round_window import Scene
from too_fast import cap

SERIF, GEOMETRIC = "Garamond", "Josefin"
THEMES = {
    "Day": dict(steel="#1f3d57", low="#0f2436", light=1.0, shade=0, rivet="#4c6b84", shine=.35, brass=("#fff3bf", "#a8792c", "#f3d683", "#6e4a14", "#dcb65c"), wood=("#b9793f", "#9c602d", "#7d481d"), dial=("#fffdf4", "#e9e2cc"), bright=.72, ink="#15202b",
                red="#c21f1c", green="#1c7a4c", charge="#1c7a4c", drive="#c21f1c", engraved="#3b2607", enamel="#3b2607", hand="#15202b", ivory="#fff8e6", card="#15202b", card_ink="#fff8e6", sky=("#7fb6cf", "#cfe6e6"), sea=("#2f6f8a", "#123f57"), glint="#fff2b8", sun=.8, glass=".5", body="#ffffff", shines=False),
    "Night": dict(steel="#0a141d", low="#04090e", light=.42, shade=.55, rivet="#1a2a38", shine=.12, brass=("#8a7440", "#3a2a10", "#7a6231", "#1f1507", "#5d4820"), wood=("#33200f", "#24160a", "#160d05"), dial=("#d2954a", "#54300f"), bright=.55, ink="#1a0d03",
                  red="#8d0f0c", green="#0f4a2c", charge="#1a0d03", drive="#1a0d03", engraved="#0f0903", enamel="#ffc06a", hand="#1a0d03", ivory="#e6a650", card="#0c0805", card_ink="#ffc06a", sky=("#0a1626", "#15283c"), sea=("#0a1a2a", "#040a12"), glint="#ffd98a", sun=.95, glass=".16", body="#d99a48", shines=True),
}
TENTH, SIGNAL = "#ff6a4a", "#d3201c"
SPEED, POWER, BATTERY = 132, 130, 120
MOST_SPEED, MOST_POWER = 240, 84
SPEED_DIAL, TELEGRAPH, BATTERY_DIAL, CLOCK = ((800, 268), 228), ((256, 212), 170), ((1344, 212), 170), ((1282, 508), 56)
PANEL_SPEED_DIAL, PANEL_TELEGRAPH, PANEL_BATTERY_DIAL = ((288, 196), 158), ((92, 412), 66), ((484, 412), 66)
# Brass plates by their box, and the upper and lower edge of the teak with the seams between the steel plates above it.
FULL_PLATES = {"TOTAL KM": (155, 439, 214, 62), "TRIP KM": (155, 515, 214, 62), "OUTSIDE \u00b0C": (1352, 475, 96, 66)}
PANEL_PLATES = {"TRIP KM": (213, 438, 150, 54), "OUTSIDE \u00b0C": (32, 517, 108, 58), "RANGE KM": (436, 517, 108, 58)}
WALLS = {"full": ((424, 600), (24, 488, 1112, 1576)), "panel": ((500, 600), (12, 564))}
ORDERS = (22, 58, 94, 130), ("SLOW", "HALF", "FULL")
WHEELS = Wheels("bridge", {"speed": (45, 70), "panel_speed": (31, 48), "drum": (24, 40), "plate": (23, 34), "outside": (24, 36), "limit": (22, 34), "tiny": (13, 23), "panel": (17, 26), "panel_plate": (21, 32), "panel_limit": (15, 25)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)})


def serif(text, at, size, colour, turned=0):
    return written(text, at, size, colour, SERIF, 700, turned=turned)


def capitals(text, at, size, colour, spacing=1.0, turned=0):
    """The capitals of this font stand high in their line."""
    return placed(written(text, (0, size * .09), size, colour, GEOMETRIC, 700, spacing), *at, 1, turned)


def along(reach, share):
    return -reach + 2 * reach * share


def on_speed(value):
    return along(SPEED, value / MOST_SPEED)


def rivet(x, y, theme):
    return circle(x + 1, y + 2, 7, fill="#0007") + circle(x, y, 6, fill=theme["rivet"]) + circle(x - 2, y - 2, 2.5, fill="#fff", opacity=theme["shine"])


def wall(size, rail, seams, theme):
    """Painted steel plates with rivets, and teak with its dark seams."""
    width, height = size
    drawn = rect(0, 0, width, height, fill=theme["steel"]) + rect(0, 0, width, height, filter="url(#paint)", style="mix-blend-mode:multiply") + rect(0, 0, width, height, fill="url(#fall)") + rect(0, 0, width, height, fill="#02060a", opacity=theme["shade"])
    for x in seams:
        drawn += path(f"M{x} 0V{height}", stroke="#0009", stroke_width=3) + path(f"M{x + 2.5} 0V{height}", stroke="#fff", opacity=.12) + "".join(rivet(x + side * 15, y, theme) for side in (-1, 1) for y in range(20, height, 44))
    top, bottom = rail
    drawn += rect(0, top, width, bottom - top, fill="url(#wood)") + rect(0, top, width, bottom - top, filter="url(#grain)")
    drawn += "".join(path(f"M0 {y}H{width}", stroke="#120a04", stroke_width=3.4) + path(f"M0 {y + 2.4}H{width}", stroke="#fff", stroke_width=.8, opacity=.14) for y in range(top + 44, bottom - 10, 44))
    return drawn + rect(0, top - 9, width, 10, fill="url(#brass)", filter="url(#shadow)")


def housing(dial, bolts, turned, face="url(#dial)"):
    (x, y), radius = dial
    drawn = circle(x, y, radius * 1.13, fill="url(#brass)", filter="url(#shadow)") + circle(x, y, radius * 1.113, fill="none", stroke="#fff", stroke_opacity=.35, stroke_width=1.5)
    size = radius * .032 + 1.6
    bolt = circle(0, 0, size + 1, fill="#0007") + circle(0, 0, size, fill="url(#other_brass)") + path(f"M{-size * .6} {-size * .2}L{size * .6} {size * .2}", stroke="#0009", stroke_width=1.4)
    drawn += "".join(placed(bolt, *point((x, y), radius * 1.077, turned + number * 360 / bolts)) for number in range(bolts))
    return drawn + circle(x, y, radius * 1.025, fill="url(#other_brass)") + circle(x, y, radius, fill=face) + circle(x, y, radius, fill="none", stroke="#000", stroke_opacity=.5, stroke_width=2)


def drum(box, theme):
    left, top, width, height = box
    return rect(left - 12, top - 6, width + 24, height + 12, fill="url(#brass)", rx=6, filter="url(#shadow)") + rect(left - 6, top, width + 12, height, fill=theme["card"], rx=3)


def plate(name, box, theme):
    left, top, width, height = box
    drawn = rect(left, top, width, height, fill="url(#brass)", rx=7, filter="url(#shadow)") + "".join(circle(x, y, 3, fill=theme["engraved"], opacity=.75) for x in (left + 9, left + width - 9) for y in (top + 9, top + height - 9))
    return drawn + capitals(name, (left + width / 2, top + 12), 11.5 if width > 100 else 10, theme["engraved"], 1.5 if width > 100 else .5) + rect(left + 11, top + 21, width - 22, height - 28, fill=theme["card"], rx=3)


def speed_dial(dial, theme):
    (x, y), radius = dial
    middle, ink, size = (x, y), theme["ink"], 30 if radius > 200 else 20
    drawn, rose = housing(dial, 12, 15), ""
    for wind in range(8):
        tip = -radius * (.44 if wind % 2 == 0 else .30)
        rose += placed(path(f"M0 {tip}L{radius * .045} {-radius * .06}L0 0Z", fill=ink) + path(f"M0 {tip}L{-radius * .045} {-radius * .06}L0 0Z", fill="none", stroke=ink), x, y, 1, wind * 45)
    drawn += f'<g opacity=".17">{rose}' + "".join(circle(x, y, radius * ring, fill="none", stroke=ink) for ring in (.34, .47)) + "</g>" + "".join(circle(x, y, radius * ring, fill="none", stroke=ink, stroke_width=1.4) for ring in (.965, .89))
    drawn += "".join(wedge(middle, radius * .89, radius * .965, on_speed(value), on_speed(value + 5), ink if value < 130 else theme["red"]) for value in range(0, 240, 10)) + ticks(middle, radius * .965, radius * .85, [on_speed(value) for value in range(0, 241, 20)], radius * .012, ink)
    drawn += "".join(serif(value, point(middle, radius * .745, on_speed(value)), size, theme["red"] if value > 130 else ink) for value in range(0, 241, 20))
    return drawn + capitals("KM / H", (x, y - radius * .36), size * .52, ink, 2)


def telegraph(dial, theme):
    """The engine order telegraph. Its lever stands on the power, right to drive and left to charge."""
    (x, y), radius = dial
    middle, ink = (x, y), theme["ink"]
    edges, names = ORDERS
    drawn = housing(dial, 8, 22.5) + wedge(middle, radius * .50, radius * .955, -edges[0], edges[0], ink)
    for side in (-1, 1):
        for name, inner, outer in zip(names, edges, edges[1:]):
            start, end = sorted((side * inner, side * outer))
            most, turned = name == "FULL", (start + end) / 2
            drawn += wedge(middle, radius * .50, radius * .955, start, end, "none" if not most else theme["red"] if side > 0 else theme["green"], f'stroke="{ink}" stroke-width="{2 if radius > 100 else 1.2}"')
            drawn += capitals(name, point(middle, radius * .74, turned), radius * .125, theme["ivory"] if most else ink, radius * .008, turned + (180 if abs(turned) > 95 else 0))
    drawn += capitals("STOP", point(middle, radius * .74, 0), radius * .13, theme["ivory"], radius * .006) + circle(x, y, radius * .50, fill="url(#brass)", stroke=ink, stroke_width=2) + circle(x, y, radius * .43, fill="url(#other_brass)", opacity=.8)
    if radius > 100:
        drawn += capitals("CHARGE", (x - radius * .475, y + radius * .72), radius * .075, theme["charge"]) + capitals("DRIVE", (x + radius * .475, y + radius * .72), radius * .075, theme["drive"])
    return drawn


def battery_dial(dial, theme):
    (x, y), radius = dial
    middle, ink, large = (x, y), theme["ink"], radius > 100
    on = lambda share: along(BATTERY, share)
    drawn = housing(dial, 8, 22.5) + arc(middle, radius * .91, on(0), on(.15), radius * .07, theme["red"]) + arc(middle, radius * .91, on(.15), on(1), radius * .07, ink, 'opacity=".16"')
    drawn += ticks(middle, radius * .95, radius * .875, [on(step / 50) for step in range(51)] if large else [], 1.2, ink) + ticks(middle, radius * .95, radius * .83, [on(step / 10) for step in range(11)], 3 if large else 1.6, ink)
    drawn += "".join(serif(value, point(middle, radius * .69, on(value / 100)), radius * (.135 if large else .19), ink if value else theme["red"]) for value in range(0, 101, 20 if large else 50))
    return drawn + capitals("BATTERY %", (x, y - radius * .33), radius * (.08 if large else .115), ink, 1.5 if large else .3) + (capitals("RANGE KM", (x, y + radius * .59), radius * .065, ink) if large else "")


def clock_dial(dial, theme):
    (x, y), radius = dial
    ink = theme["ink"]
    return (housing(dial, 6, 0) + ticks((x, y), radius * .96, radius * .90, range(0, 360, 6), 1, ink) + ticks((x, y), radius * .96, radius * .84, range(0, 360, 30), 2.4, ink)
            + "".join(serif(hour, point((x, y), radius * .64, hour * 30), 20, ink) for hour in (12, 3, 6, 9)))


def leaf(length, wide, colour, hub=0):
    """A blued hand with a leaf, as on old ship's clocks."""
    tail = length * .26
    drawn = path(f"M{-wide * .35} {tail}L{-wide * .22} {-length * .58}Q{-wide * 1.5} {-length * .72} 0 {-length}Q{wide * 1.5} {-length * .72} {wide * .22} {-length * .58}L{wide * .35} {tail}Z", fill=colour) + circle(0, tail, wide * .9, fill=colour)
    return Hand(drawn + (circle(0, 0, hub, fill="url(#brass)", stroke="#0008") if hub else ""), round(max(hub, wide)) + 3, round(length) + 2, round(tail + wide) + 2)


def lever(radius):
    drawn = path(f"M{-radius * .055} 0L{-radius * .03} {-radius * .80}L0 {-radius * .95}L{radius * .03} {-radius * .80}L{radius * .055} 0Z", fill="url(#brass)", stroke="#0009", stroke_width=1.2)
    drawn += rect(-radius * .05, -radius * .70, radius * .10, radius * .24, fill="#5a2412", rx=radius * .05, stroke="#0008") + rect(-radius * .03, -radius * .68, radius * .025, radius * .20, fill="#fff", rx=2, opacity=.25)
    return Hand(drawn + circle(0, 0, radius * .11, fill="url(#brass)", stroke="#0008"), round(radius * .11) + 2, round(radius * .95) + 2, round(radius * .11) + 2)


def ship_ahead(theme):
    """The light on the water reaches from the ship towards the driver."""
    drawn = rect(-100, -100, 200, 84, fill="url(#sky)") + rect(-100, -18, 200, 120, fill="url(#sea)") + circle(0, -50, 17, fill=theme["glint"], opacity=theme["sun"])
    drawn += path("M-26 -30H26L20 -16H-20ZM-14 -42H12V-30H-14ZM-6 -56H2V-42H-6Z", fill="#101a22") + rect(-6, -52, 8, 4, fill="#c21f1c")
    waves = []
    for step in range(7):
        y, half = -8 + step * 14.5, 13 + step * 7.5
        waves.append(path(f"M{-half} {y}Q{-half / 2} {y - 5} 0 {y}T{half} {y}Q{half / 2} {y + 6.5} 0 {y + 4.5}T{-half} {y}Z", fill=theme["glint"]))
    return f'<clipPath id="porthole"><circle r="100"/></clipPath><g clip-path="url(#porthole)">{drawn}<g opacity=".16">{"".join(waves)}</g></g>', [shining(wave) for wave in waves]


def car_on_a_chart(theme):
    line = dict(fill="none", stroke=theme["ink"])
    drawn = circle(0, 0, 100, fill="url(#dial)") + "".join(path(f"M-100 {at}H100M{at} -100V100", stroke_width=.6, opacity=.18, **line) for at in range(-80, 81, 20)) + circle(0, 0, 92, stroke_width=1.2, opacity=.5, **line)
    return drawn + path(CAR, fill=theme["body"], stroke=theme["ink"], stroke_width=3) + path(CAR_WINDOWS, stroke_width=2, **line) + path(CAR_LINES, stroke_width=1.4, opacity=.7, **line)


def signal_flags():
    """A red pennant flies from every open door."""
    flag = lambda line: path(line, fill=SIGNAL, stroke="#5c0606", stroke_width=1.6)
    pole = path("M-34 -28V6", stroke="#6e4a14", stroke_width=4)
    return doors(pole + flag("M-36 -28H-84L-72 -15L-84 -2H-36Z"), flag("M-24 -84H24L31 -46L0 -56L-31 -46Z"), flag("M-31 54L0 64L31 54L24 87H-24Z"), 36)


class Bridge(DrawnLook):
    name, title, fonts, themes, wheels = "bridge", "SHIP'S BRIDGE", {SERIF: "garamond.ttf", GEOMETRIC: "josefin.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {2 * BATTERY}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 382), "speed"), PowerCounter=((256, 330), "drum"), Battery=((1344, 274), "drum"), RangeCounter=((1344, 344), "plate"), Odometer=((262, 477), "plate"),
                                              TripCounter=((262, 553), "plate"), Outside=((1400, 514), "outside"), SpeedLimit=((800, 467), "limit")),
                  {"low": (410, 476), "side": (468, 476), "high": (410, 540), "fog": (468, 540), "hold": (1090, 476), "wheel": (1148, 476), "belt": (1090, 540), "brake": (1148, 540)}, 20, {"left": (612, 552), "right": (988, 552)}, 22, (738, 434, 124, 66),
                  (694, 532, 53, 56), ((1522, 508), 60), (78, 508), {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (SPEED_DIAL[0], -SPEED)), "PowerNeedle": (TELEGRAPH[0], -POWER), "BatteryNeedle": (BATTERY_DIAL[0], -BATTERY), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 275), "panel_speed"), PowerCounter=((92, 455), "tiny"), Battery=((484, 446), "tiny"), TripCounter=((288, 472), "panel"), Outside=((86, 554), "panel_plate"),
                                                 RangeCounter=((490, 554), "panel_plate"), SpeedLimit=((288, 339), "panel_limit")),
                   two_rows(288, 523, 48, 48), 16, {"left": (50, 142), "right": (526, 142)}, 17, (246, 314, 84, 50), (208, 389, 40, 42), ((516, 58), 40), (60, 58),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_SPEED_DIAL[0], -SPEED)), "PowerNeedle": (PANEL_TELEGRAPH[0], -POWER), "BatteryNeedle": (PANEL_BATTERY_DIAL[0], -BATTERY)})
    instruments = {"full": (SPEED_DIAL, TELEGRAPH, BATTERY_DIAL, FULL_PLATES), "panel": (PANEL_SPEED_DIAL, PANEL_TELEGRAPH, PANEL_BATTERY_DIAL, PANEL_PLATES)}

    def shapes(self, theme):
        whole = 'x="0" y="0" width="100%" height="100%"'
        paint = (f'<filter id="paint" {whole}><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="9" result="n"/><feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="{theme["light"]}" lighting-color="#fff">'
                 '<feDistantLight azimuth="235" elevation="62"/></feDiffuseLighting></filter>')
        grain = f'<filter id="grain" {whole}><feTurbulence type="fractalNoise" baseFrequency=".006 .16" numOctaves="4" seed="21"/><feColorMatrix values="0 0 0 0 .10  0 0 0 0 .04  0 0 0 0 .01  2.6 0 0 0 -1.05"/></filter>'
        fall = f'<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="{theme["low"]}" stop-opacity=".8"/></linearGradient>'
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        brass = theme["brass"]
        return ("<defs>" + linear("brass", *brass, to="x2='.6' y2='1'") + linear("other_brass", *reversed(brass), to="x2='.6' y2='1'") + radial("dial", (0, theme["dial"][0], 1), (theme["bright"], theme["dial"][0], 1), (1, theme["dial"][1], 1))
                + linear("wood", *theme["wood"]) + linear("sky", *theme["sky"]) + linear("sea", *theme["sea"]) + light("weak", 2.4) + SHADOW + paint + grain + fall + glass + "</defs>")

    def background(self, theme, layout):
        speed, power, battery, plates = self.instruments[layout.name]
        full = layout.name == "full"
        drawn = wall(layout.size, *WALLS[layout.name], theme) + telegraph(power, theme) + battery_dial(battery, theme) + speed_dial(speed, theme) + "".join(plate(name, box, theme) for name, box in plates.items())
        drawn += "".join(drum(layout.counters[name][1], theme) for name in ("Speed", "PowerCounter", "Battery") + (("RangeCounter",) if full else ())) + housing(layout.window, 8, 0, theme["sea"][1]) + housing((layout.doors, layout.window[1]), 8, 0)
        dials = [speed, power, battery]
        if full:
            drawn += clock_dial(CLOCK, theme)
            dials.append(CLOCK)
        left, top, step, height = layout.gears
        drawn += "".join(reflection(dial, "url(#glass)") for dial in dials) + rect(left - 12, top, 4 * step + 24, height, fill="url(#brass)", rx=8, filter="url(#shadow)")
        return drawn

    def lamp(self, name, radius, theme, on):
        return glass_lamp(name, radius, on, "url(#brass)", theme["shines"], "#14191d", "#8d8a7c")

    def gear(self, letter, width, height, theme, chosen):
        radius = height * .39
        knob = circle(0, 0, radius, fill="#ffb53a" if chosen else theme["card"])
        return circle(0, 0, radius + 2.5, fill=theme["engraved"]) + (shining(knob) if chosen else knob) + written(letter, (0, 1), height * .52, "#1a0d03" if chosen else theme["card_ink"], SERIF, 700, extra="" if chosen else 'opacity=".55"')

    def limit(self, width, height, theme, known):
        """An engraved brass plate, held by two screws."""
        band, side = height * .22, width * .18
        drawn = rect(1 - width / 2, 1 - height / 2, width - 2, height - 2, fill="url(#brass)", rx=6, stroke="#0007", stroke_width=1.5)
        for x in (side * .52 - width / 2, width / 2 - side * .52):
            drawn += circle(x, 0, side * .27, fill="url(#other_brass)", stroke=theme["engraved"], stroke_width=1) + path(f"M{x - side * .17:.1f} {side * .1:.1f}L{x + side * .17:.1f} {-side * .1:.1f}", stroke=theme["engraved"], stroke_width=1.6)
        drawn += rect(side - width / 2, band - height / 2, width - 2 * side, height - 2 * band, fill=theme["ivory"], rx=3, stroke=theme["red"] if known else theme["engraved"], stroke_width=2)
        return drawn + "".join(capitals(text, (0, at * (height - band) / 2), band * .62, theme["enamel"], 1.5) for text, at in (("MAX", -1), ("KM/H", 1)))

    def wheel(self, width, height, theme, face):
        return "" if face == "sign" else rect(0, 0, width, height, fill=theme["card"])

    def number(self, sign, width, height, theme, face):
        return serif("\u2212" if sign == "-" else sign, (0, -height * .01), width * 1.66, {"tenth": TENTH, "sign": theme["ink"]}.get(face, theme["card_ink"]))

    def roundness(self, width, height):
        return rect(0, 0, width, height * .14, fill="#000", opacity=.28) + rect(0, height * .90, width, height * .10, fill="#000", opacity=.28)

    def hands(self, layout, theme):
        speed, power, battery = (dial[1] for dial in self.instruments[layout.name][:3])
        found = {"SpeedNeedle": leaf(speed * .88, speed * .042, theme["red"], speed * .06), "PowerNeedle": lever(power), "BatteryNeedle": leaf(battery * .80, battery * .045, theme["hand"], battery * .065)}
        clamp = path("M-15 -203H21L15 -180H-9Z", fill="url(#brass)", stroke="#0009", stroke_width=1.2) + cap("url(#other_brass)", theme["engraved"])
        found |= stops(speed, clamp, theme["red"])
        return found | ({"HourHand": leaf(29, 4.2, theme["hand"]), "MinuteHand": leaf(46, 3.1, theme["hand"], 4.5)} if layout.name == "full" else {})

    def scene(self, theme):
        behind, waves = ship_ahead(theme)
        return Scene(self.shapes(theme), behind, car_on_a_chart(theme), signal_flags(), waves)

    def tile(self, theme):
        dial = (53, 30), 22
        return wall((106, 60), (44, 60), (), theme) + housing(dial, 6, 0) + ticks(*((dial[0], 21, 16)), range(0, 360, 30), 2, theme["ink"]) + placed(leaf(17, 2.6, theme["red"], 3).drawn, *dial[0], 1, 45)

    def sidebar(self, theme):
        return {"back": wall((178, 600), (560, 600), (), theme), "front": "#f3d683", "quiet": "#dcb65c", "tile": "#00000040", "mark": "#ff6a4a"}


if __name__ == "__main__":
    Bridge().main(*sys.argv[1:])
