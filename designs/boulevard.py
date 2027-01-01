"""Builds the boulevard look, after American luxury cars of the late 1930s, into build/boulevard/ui: metal turned in small circles, cream dials with black rings, and red lacquer."""
import sys

from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, kilowatts_at, light, linear, path, placed, point, rect, shining, ticks, written
from drawn_look import DrawnLook, Layout, doors
from forge import SHADE, Forge, Real, brighter, hand, kind, medal, stops, v2
from number_drums import NumberDrums
from round_window import Scene

GEOMETRIC, SLAB = "Josefin", "Rokkitt"
WHEELS = Wheels("boulevard", {"speed": (44, 68), "panel_speed": (31, 48), "total": (21, 36), "small": (19, 32), "limit": (22, 34), "tiny": (13, 23), "panel": (18, 30), "panel_plate": (19, 30), "panel_limit": (15, 25)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42)})
SPEED, POWER, BATTERY, OUTSIDE, DISTANCE = 130, 120, 120, 110, 62
MOST_SPEED = 240
SPEED_DIAL, POWER_DIAL, BATTERY_DIAL, CLOCK, OUTSIDE_DIAL = ((800, 266), 222), ((284, 212), 152), ((1316, 212), 152), ((512, 440), 54), ((1088, 440), 54)
PANEL_SPEED_DIAL, PANEL_POWER_DIAL, PANEL_BATTERY_DIAL = ((288, 200), 156), ((96, 412), 64), ((480, 412), 64)
FULL_PLATES, PANEL_PLATES = {"TOTAL KM": (238, 442, 194, 68), "TRIP KM": (1168, 442, 194, 68)}, {"TRIP KM": (217, 446, 142, 56), "OUTSIDE \u00b0C": (39, 510, 114, 56), "RANGE KM": (423, 510, 114, 56)}
# The block of red lacquer that holds the lamps and the gears: left, top, width, height.
BLOCKS = {"full": (474, 509, 652, 68), "panel": (190, 508, 196, 72)}
SHEET = {"full": (22, 22, 1556, 556), "panel": (14, 14, 548, 572)}
NIGHT = brighter(dict(light1="-.56,-.62,.62", size1=".36,.14", colour1="1.25,1.0,.70", light2=".56,-.62,.62", size2=".36,.14", colour2="1.25,1.0,.70", room=".011,.011,.013", ceiling=".11,.09,.07", eye="900."), 1.9)
DAY = dict(light1="-.56,-.62,.62", size1=".40,.24", colour1="3.6,3.5,3.35", light2=".56,-.62,.62", size2=".40,.24", colour2="3.6,3.5,3.35", room=".055,.056,.058", ceiling=".70,.70,.70", eye="900.")
THEMES = {
    "Day": dict(cream="#f3e6c2", ink="#1a120c", ring_ink="#f7ecd0", red="#b5201a", black="#0c0b0b", card="#0d0c0c", digit="#f9efd6", tenth="#b3201c", drum="#26221e", drum_tenth="#f3e6c2", drum_sign="#f3e6c2", green="#2f7d4f", amber="#c97a14", shines=False),
    "Night": dict(cream="#d8ac74", ink="#170c04", ring_ink="#ffd08a", red="#8e130d", black="#0a0808", card="#0a0808", digit="#ffd99c", tenth="#8a1208", drum="#1b140e", drum_tenth="#d8ac74", drum_sign="#d8ac74", green="#1f5a38", amber="#8a4a08", shines=True),
}
# Every small circle was pressed over the one before it, so of all that reach a point the last one shows.
TURNED = ("vec2 cell=floor(p.xy/vec2(PITCH)); float best=-1e9; vec2 mid=m.centre; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 k=cell+vec2(float(i),float(j)); vec2 c=(k+.5)*PITCH; float when=k.y*997.+k.x; if(length(p.xy-c)<PITCH*.76&&when>best){ best=when; mid=c; } }"
          " float out_=length(p.xy-mid); m.centre=mid; m.colour*=.90+.16*hash(mid)-.20*smoothstep(PITCH*.62,PITCH*.76,out_)+.10*smoothstep(3.2,0.,out_); m.colour*=.90+.18*cloud(p.xy*.008);")


def capitals(text, at, size, colour, spacing=1.0, turned=0):
    """The capitals of this font stand high in their line."""
    return placed(written(text, (0, size * .09), size, colour, GEOMETRIC, 700, spacing), *at, 1, turned)


def slab(text, at, size, colour, turned=0):
    return written(text, at, size, colour, SLAB, 600, turned=turned)


def along(reach, share):
    return -reach + 2 * reach * share


def on_speed(value):
    return along(SPEED, value / MOST_SPEED)


def on_power(value):
    return value / 80 * POWER


def levers(s, opened):
    """Six small levers of chrome on black plates. Each points up while its door is closed, and down on a red plate when it is open."""
    for x, y, letters in LEVERS:
        s.box(x + 79, y + 73, 42, 54, 0, 8, "chrome", 7, 2)
        s.box(x + 81.5, y + 75.5, 37, 49, 0, 9, "shining slot" if opened else "slot", 5, 1)
        s.box(x + 94, y + 100, 12, 21, 0, 9.6, "ring", 6, .4)
        s.disc(x + 100, y + (116 if opened else 105), 6.4, 8, 20, "chrome", 4)


def letters_of_the_levers(colour):
    return "".join(written(letters, (x, y - 11), 24, colour, SLAB, 700) for x, y, letters in LEVERS)


LEVERS = [(-45, -29, "FL"), (0, -29, "F"), (45, -29, "FR"), (-45, 29, "RL"), (0, 29, "T"), (45, 29, "RR")]
DOOR_OF_THE_LEVER = "left_front", "hood", "right_front", "left_back", "trunk", "right_back"


class Boulevard(NumberDrums, Real, DrawnLook):
    sidebar_trim, passes = "chrome", 130
    name, title, fonts, themes, wheels = "boulevard", "BOULEVARD", {GEOMETRIC: "josefin.ttf", SLAB: "rokkitt.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -80 80 {2 * POWER} battery 0 100 {2 * BATTERY} temperature -20 40 {2 * OUTSIDE} distance 1 7 {2 * DISTANCE}"
    room_for_light = 6
    front, quiet, mark, behind_chosen = "#1a120c", "#1a120c", "#b5201a", "#1a120c30"
    needles = {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (SPEED_DIAL[0], -SPEED)), "PowerNeedle": (POWER_DIAL[0], -POWER), "BatteryNeedle": (BATTERY_DIAL[0], -BATTERY), "TemperatureNeedle": (OUTSIDE_DIAL[0], -OUTSIDE), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0)}
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 338), "speed"), PowerCounter=((284, 266), "small"), Battery=((1316, 254), "small"), RangeCounter=((1316, 341), "small"), Odometer=((335, 485), "total"), TripCounter=((1265, 485), "total"), SpeedLimit=((800, 444), "limit")),
                  {name: (x, 543) for name, x in zip(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"), (506, 558, 610, 662, 938, 990, 1042, 1094))}, 20, {"left": (556, 64), "right": (1044, 64)}, 22, (738, 412, 124, 64), (704, 518, 48, 50),
                  ((1470, 484), 74), (130, 484), needles)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 250), "panel_speed"), PowerCounter=((96, 436), "tiny"), Battery=((480, 436), "tiny"), TripCounter=((288, 481), "panel"), Outside=((96, 545), "panel_plate"), RangeCounter=((480, 545), "panel_plate"), SpeedLimit=((288, 329), "panel_limit")),
                  {name: (x, y) for name, x, y in zip(("low", "side", "high", "fog", "hold", "wheel", "belt", "brake"), (216, 264, 312, 360) * 2, (525,) * 4 + (565,) * 4)}, 14, {"left": (44, 160), "right": (532, 160)}, 17, (244, 305, 88, 48), (208, 380, 40, 42),
                  ((512, 72), 52), (64, 72), {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_SPEED_DIAL[0], -SPEED)), "PowerNeedle": (PANEL_POWER_DIAL[0], -POWER), "BatteryNeedle": (PANEL_BATTERY_DIAL[0], -BATTERY)})
    instruments = {"full": (SPEED_DIAL, POWER_DIAL, BATTERY_DIAL, FULL_PLATES), "panel": (PANEL_SPEED_DIAL, PANEL_POWER_DIAL, PANEL_BATTERY_DIAL, PANEL_PLATES)}

    def shapes(self, theme):
        return "<defs>" + linear("chrome", "#ffffff", "#7d8388", "#f0f2f4", "#4d5257") + light("weak", 2.4) + SHADOW + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def materials(self, theme):
        night = theme["shines"]
        return {"turned": kind("#c9c7c1", 1, .26, grain=1, amount=.13, painted=True, more=TURNED.replace("PITCH", "19.")), "lacquer": kind("#8f0d0f", 0, .16, 1, painted=True, more="m.colour*=.80+.35*cloud(p.xy*.02);"),
                "ivory": kind(theme["cream"], 0, .40, .25, painted=True, more="m.colour*=.92+.14*cloud(p.xy*.03);"), "ring": kind(theme["black"], 0, .24, .5, painted=True), "card": kind(theme["card"], 0, .5, painted=True),
                "slot": kind("#0b0a0a", 0, .5), "shining slot": kind("#ff2a18", 0, .4, more="m.shine=vec3(1.5,.03,.01);"), "brow": kind("#8f0d0f", 0, .18, 1, more="m.colour*=.75+.4*cloud(p.xy*.02);")}

    def dial(self, s, place, theme, ring):
        """A cream disc inside a black ring, under a bead of chrome."""
        (x, y), r = place
        shines = dict(shines=theme["shines"])
        s.gauge(x, y, r, "chrome", "ring", .05 if r > 100 else .07, 0, 7, lip="chrome")
        s.print(circle(x, y, r, fill=theme["black"]))
        if ring:
            s.print(circle(x, y, r * ring, fill=theme["cream"]), **shines)
            s.print(circle(x, y, r * ring, fill="none", stroke=theme["ink"], stroke_width=1.2) + circle(x, y, r * (ring - .025), fill="none", stroke=theme["ink"], stroke_width=.7), **shines)

    def scale(self, dial, reach, steps, longer, colour):
        middle, r = dial
        return ticks(middle, r * .955, r * .90, [along(reach, at / steps) for at in range(steps + 1)], max(1, r * .009), colour) + ticks(middle, r * .955, r * .86, [along(reach, at / longer) for at in range(longer + 1)], max(1.6, r * .018), colour)

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        speed, power, battery, plates = self.instruments[layout.name]
        cream, ink, ring_ink, red, shines = theme["cream"], theme["ink"], theme["ring_ink"], theme["red"], dict(shines=night)
        s = Forge(layout.size, self.light(theme), self.materials(theme), 1.0 if night else 0)
        s.board("brow", "cloud(q*.02)*.6")
        x, y, w, h = SHEET[layout.name]
        s.box(x - 5, y - 5, w + 10, h + 10, -10, 5, "chrome", 34 if full else 26, 3)
        s.box(x, y, w, h, -10, 6, "turned", 30 if full else 22, .8)
        for sx in (x + 18, x + w - 18):
            for sy in ((y + 18, y + h - 18) if full else (y + h - 14,)):
                s.screw(sx, sy, 5 if full else 3.6, 6, "chrome", sx * 7 % 180)
        for place, ring in ((speed, .66), (power, .72), (battery, .72)):
            self.dial(s, place, theme, ring)
        middle, r = speed
        s.print(ticks(middle, r * .965, r * .925, [on_speed(v) for v in range(0, 241, 5)], r * .007, ring_ink) + ticks(middle, r * .965, r * .905, [on_speed(v) for v in range(0, 241, 10)], r * .010, ring_ink) + ticks(middle, r * .965, r * .885, [on_speed(v) for v in range(0, 241, 20)], r * .016, ring_ink)
                + "".join(slab(v, point(middle, r * .775, on_speed(v)), r * .125, ring_ink if v < 140 else "#ff7a5a") for v in range(0, 241, 20)), **shines)
        s.print(capitals("KM/H", (middle[0], middle[1] - r * .40), r * .070, ink, 2), **shines)
        middle, r = power
        s.print(self.scale(power, POWER, 32 if full else 16, 4, ring_ink) + arc(middle, r * .80, -POWER, -1, r * .030, "#3fa56a") + arc(middle, r * .80, 1, POWER, r * .030, "#e08a1c"), **shines)
        s.print("".join(slab(kilowatts_at(v), point(middle, r * .56, on_power(v)), r * (.15 if full else .19), ink) for v in ((-80, -40, 0, 40, 80) if full else (0,))) + (capitals("POWER", (middle[0], middle[1] - r * .33), r * .085, ink, 1.5) if full else ""), **shines)
        middle, r = battery
        s.print(self.scale(battery, BATTERY, 20 if full else 10, 4 if full else 2, ring_ink) + arc(middle, r * .80, along(BATTERY, 0), along(BATTERY, .15), r * .030, "#d8281c"), **shines)
        s.print("".join(slab(v, point(middle, r * .56, along(BATTERY, v / 100)), r * (.15 if full else .19), ink if v else red) for v in (range(0, 101, 25) if full else (50,))) + (capitals("BATTERY %", (middle[0], middle[1] - r * .33), r * .078, ink, 1) + capitals("RANGE KM", (middle[0], middle[1] + r * .52), r * .062, ink, .5) if full else ""), **shines)
        if full:
            for place in (CLOCK, OUTSIDE_DIAL):
                self.dial(s, place, theme, .97)
            c, r = CLOCK
            s.print(ticks(c, r * .92, r * .86, range(0, 360, 6), .8, ink) + ticks(c, r * .92, r * .80, range(0, 360, 30), 2, ink) + "".join(slab(number, point(c, r * .62, number * 30), r * .29, ink) for number in (12, 3, 6, 9)), **shines)
            c, r = OUTSIDE_DIAL
            s.print(ticks(c, r * .92, r * .84, [along(OUTSIDE, at / 12) for at in range(13)], .9, ink) + ticks(c, r * .92, r * .78, [along(OUTSIDE, at / 3) for at in range(4)], 2.2, ink) + "".join(slab(str(v).replace("-", "\u2212"), point(c, r * .57, along(OUTSIDE, (v + 20) / 60)), r * .27, ink) for v in (-20, 0, 20, 40)) + capitals("\u00b0C", (c[0], c[1] + r * .60), r * .22, ink), **shines)
        x, y, w, h = BLOCKS[layout.name]
        s.parts.append(("block", "box", (x, y, w, h)))
        s.box(x - 3, y - 3, w + 6, h + 6, -4, 9, "chrome", 17 if full else 13, 2)
        s.box(x, y, w, h, -4, 14, "lacquer", 14 if full else 10, 6 if full else 4)
        for name, (x, y, w, h) in plates.items():
            s.parts.append((f"plate at {x},{y}", "box", (x, y, w, h)))
            s.box(x, y, w, h, -4, 11, "chrome", 9, 2.4)
            s.box(x + 4, y + 4, w - 8, h - 8, -4, 11.8, "lacquer", 6, 1)
            s.print(capitals(name, (x + w / 2, y + h * .20), 11 if full else 9, cream if not night else "#ffd08a", 1.5), **shines)
        for name in ("Speed", "PowerCounter", "Battery", "RangeCounter", "Odometer", "TripCounter", "Outside"):
            if name not in layout.counters:
                continue
            x, y, w, h = layout.counters[name][1]
            edge = 5 if name == "Speed" and full else 3.4 if full else 2.6
            s.slot((x - 3, y, w + 6, h), "chrome", edge, 14 if name in ("Odometer", "TripCounter", "Outside") or name == "RangeCounter" and not full else 6, 3, "card", 8)
            s.print(rect(x - 4, y - 1, w + 8, h + 2, fill=theme["card"]))
            s.glow += rect(x - 4, y - 1, w + 8, h + 2, fill="#000") if night else ""
        x, y, w, h = layout.limit
        s.parts.append(("limit", "box", (x, y, w, h)))
        s.box(x + 1, y + 1, w - 2, h - 2, -20, 7, "chrome", 8, 2)
        s.box(x + 4, y + 4, w - 8, h - 8, -20, 8, "brow", 5, 1)
        side, band = w * .20, h * .20
        s.box(x + side, y + band, w - 2 * side, h - 2 * band, -20, 8.8, "ivory", 3, .5)
        s.print(rect(x + side, y + band, w - 2 * side, h - 2 * band, fill=cream), **shines)
        for sx in (x + side * .54, x + w - side * .54):
            s.screw(sx, y + h / 2, side * .20, 8, "chrome", 20)
        a, top, step, tall = layout.gears
        s.slot((a - 4, top, 4 * step + 8, tall), "chrome", 3.5 if full else 2.6, 17 if full else 9, 8, "card", 6)
        s.print(rect(a - 5, top - 1, 4 * step + 10, tall + 2, fill=theme["card"]))
        for places, r in ((layout.lamps, layout.lamp_radius), (layout.turns, layout.turn_radius)):
            for at in places.values():
                s.well(*at, r - 1, "chrome", 17 if places is layout.lamps else 10, 3.6 if full else 2.6)
                s.print(circle(*at, r, fill="#0b0b0c"))
        return s

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#55504a"}, on)

    def limit(self, width, height, theme, known):
        side, band = width * .20, height * .20
        return rect(side - width / 2 + 1, band - height / 2 + 1, width - 2 * side - 2, height - 2 * band - 2, fill="none", rx=3, stroke="#c3141c", stroke_width=2) if known else ""

    def gear(self, letter, width, height, theme, chosen):
        back = placed(rect(-width / 2 + 3, -height / 2 + 5, width - 6, height - 10, fill=theme["cream"], rx=4), 0, 0) if chosen else ""
        return (shining(back) if chosen and theme["shines"] else back) + slab(letter, (0, 1), height * .58, theme["ink"] if chosen else theme["digit"]) if chosen else f'<g opacity=".5">{slab(letter, (0, 1), height * .58, theme["digit"])}</g>'

    def number(self, sign, width, height, theme, face):
        return slab("\u2212" if sign == "-" else sign, (0, height * .02), width * 1.78, {"tenth": theme["tenth"], "sign": theme["ink"]}.get(face, theme["digit"]))

    def hands(self, layout, theme):
        light, night, full = self.light(theme), theme["shines"], layout.name == "full"
        speed, power, battery = (dial[1] for dial in self.instruments[layout.name][:3])

        def one(name, length, wide, hub, colour, tail=.20, tip=.25):
            return hand(f"boulevard-{layout.name}-{name}-{night}", length, wide, hub, light, colour, "chrome", None, tail, tip)
        scarlet = "#c01a12" if not night else "#ff4a30"
        lit_hand = lambda name, length, wide, hub: hand(f"boulevard-{layout.name}-{name}-{night}", length, wide, hub, light, scarlet, "chrome", .8 if night else None, .20, .25)
        found = stops(speed, light, "#b3201c", "chrome") | {"SpeedNeedle": lit_hand("speed", speed * .88, speed * .050, speed * .075), "PowerNeedle": lit_hand("power", power * .84, power * .055, power * .085), "BatteryNeedle": lit_hand("battery", battery * .84, battery * .055, battery * .085)}
        if full:
            found |= {"HourHand": one("hour", 27, 5.5, 4.5, theme["ink"]), "MinuteHand": one("minute", 42, 4.4, 4.5, theme["ink"]), "TemperatureNeedle": lit_hand("outside", 41, 4, 5)}
        return found

    def scene(self, theme):
        night, light = theme["shines"], self.light(theme)
        name = "Night" if night else "Day"
        cream, ink = theme["cream"], theme["ink"]
        turned = lambda step: along(DISTANCE, (step - 1) / 6)

        def fan(radius):
            corners = [point((0, 0), radius, angle) for angle in range(-DISTANCE - 9, DISTANCE + 10, 6)]
            return "M0 22L" + "L".join(f"{x:.2f} {y + 22:.2f}" for x, y in corners) + "Z"
        lift = lambda content: placed(content, 0, 22)
        drawn = circle(0, 0, 100, fill=cream) + rect(-35, 51, 70, 24, fill="#8f0d0f") + path(fan(112), fill=theme["black"]) + path(fan(106), fill=cream) + lift(ticks((0, 0), 101, 90, [turned(step) for step in range(1, 8)], 3, ink) + ticks((0, 0), 101, 95, [turned(1 + step / 2) for step in range(13)], 1.5, ink) + "".join(slab(step, point((0, 0), 74, turned(step)), 24, ink) for step in range(1, 8))
                                                                                            + arc((0, 0), 47, turned(1), turned(2), 5, theme["red"]) + arc((0, 0), 47, turned(2), turned(3), 5, theme["amber"]) + arc((0, 0), 47, turned(3), turned(7), 5, theme["green"]))

        def cover(s):
            s.ring(100, 100, 92, 100, 0, 9, "chrome", 3)
            s.box(66, 152, 68, 22, 0, 7, "lacquer", 6, 2)
            s.disc(100, 122, 14, 0, 9, "chrome", 3)
        behind = self.window_medal(f"fan-{name}", light, "ivory", drawn, cover, theme, night)
        closed, opened = (self.window_medal(f"levers-{name}-{state}", light, "lacquer", circle(0, 0, 100, fill="#8f0d0f"), lambda s, state=state: (s.ring(100, 100, 92, 100, 0, 9, "chrome", 3), levers(s, state)), theme, night) + letters_of_the_levers("#ffffff" if state else theme["digit"]) for state in (False, True))
        lit = {door: f'<clipPath id="lever_{door}">{rect(x - 21, y - 27, 42, 54, rx=7)}</clipPath><g clip-path="url(#lever_{door})">{opened}</g>' for door, (x, y, _) in zip(DOOR_OF_THE_LEVER, LEVERS)}
        pointer = placed(path("M-3.4 8L-1.2 -84H1.2L3.4 8Z", fill="#c01a12" if not night else "#ff4a30") + circle(0, 0, 8, fill="url(#chrome)"), 0, 0)
        return Scene(self.shapes(theme), behind + capitals("GAP", (0, 63), 14, "#fff1cf", 2), closed, lit, hand=pointer, hand_rests_at=-DISTANCE, hand_at=(0, 22), hand_reach=(11, 86, 11))

    def window_medal(self, name, light, ground, printed, more, theme, night):
        s = Forge((200, 200), dict(light, eye="900."), self.materials(theme), 1.0 if night else 0)
        s.board(ground)
        s.print(f'<g transform="translate(100 100)">{printed}</g>', shines=night and ground == "ivory")
        more(s)
        where = s.picture(f"boulevard-{name}", 110, tuple(self.fonts.values()))
        return f'<clipPath id="whole_{name}"><circle r="100"/></clipPath><g clip-path="url(#whole_{name})"><image href="{where.as_uri()}" x="-100" y="-100" width="200" height="200"/></g>'


if __name__ == "__main__":
    Boulevard().main(*sys.argv[1:])
