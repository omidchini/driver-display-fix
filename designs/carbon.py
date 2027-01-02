"""A 1990s supercar: carbon weave, and satin silver dials that shine green from behind at night, with liquid crystal displays let into a raised plate."""
import itertools
import math
import sys
from dataclasses import replace

from assembly import FULL, PANEL, Wheels
from bench import HARDEST, SOFTEST
from drawing import SHADOW, arc, circle, kilowatts_at, light, path, placed, rect, shining, ticks, type_
from drawn_look import Bars, DrawnLook, Layout, moved
from forge import Forge, Real, SHADE, brighter, kind, made_hand, v2
from lit_lens import BRIGHT_RING, REACH, lit_lens
from round_window import Scene
from too_fast import warning_ink
from vintage_pictures import point

THEMES = {"Day": dict(shines=False, lamp_off="#59595b", ink="#0b1204", digit="#11140f", shadow=.24), "Night": dict(shines=True, lamp_off="#2c2d2f", ink="#04120a", digit="#03120a", shadow=.16)}
WHEELS = Wheels("carbon", {"speed": (37, 50), "power": (29, 40), "limit": (17, 24), "lcd": (18, 24), "panel_speed": (23, 32), "panel_power": (16, 22), "panel_limit": (14, 20), "panel": (14, 19), "panel_clock": (16, 22)},
                {name: dict.fromkeys(range(3), "dial") for name in ("Speed", "SpeedLimit", "PowerCounter")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4), "Clock": (2, "colon", .4)}, fades=True)
TURN, SMALL_TURN, MOST_SPEED = 270, 136, 240
SPEED_AT, POWER_AT, SMALLS_AT = ((800, 276), 236), ((1236, 306), 180), ((364, 306), 180)
BATTERY_AT, OUTSIDE_AT, TIRES_AT = ((364, 226), 80), ((286, 368), 62), ((442, 368), 62)
P_SPEED, P_POWER, P_SMALLS = ((288, 174), 152), ((458, 444), 106), ((118, 444), 106)
P_BATTERY, P_OUTSIDE, P_TIRES = ((118, 394), 52), ((70, 480), 42), ((166, 480), 42)
NIGHT = brighter(dict(light1="-.45,-.74,.62", size1=".50,.10", colour1="2.2,2.3,2.5", light2=".94,-.05,.58", size2=".06,.6", colour2="1.4,1.6,2.0", room=".015,.016,.020", ceiling=".20,.21,.24", eye="900."), 1.9)
DAY = dict(light1="-.45,-.74,.62", size1=".60,.18", colour1="5.6,5.6,5.6", light2=".94,-.05,.58", size2=".10,.6", colour2="2.6,2.8,3.0", room=".045,.047,.05", ceiling=".70,.71,.73", eye="900.")
THREAD = 7.0
round_ = lambda low, high, reach=TURN, start=135: (lambda v: start + reach * (v - low) / (high - low))
WEAVE = f"vec2 g=floor(p.xy/{THREAD}); float t=mod(g.x+g.y*1.,4.); bool warp=t<1.5; vec2 c=fract(p.xy/{THREAD})-.5; m.grain=warp?3:4; m.amount=.20; m.colour*=(warp?1.15:.75)*(.8+.4*hash(g))*(1.-.5*dot(c,c));"


def words(text, at, size, colour="#0d0e0f", weight=600, spacing=0, stretch=68, anchor="middle"):
    return type_(text, at, size, colour, weight, stretch, spacing, anchor=anchor)


def side_plates(dial):
    """Two raised plates, one on each side of the small dial at the top."""
    (x, y), r = dial
    return [[*(point((x, y), r * .955, side * angle) for angle in range(33, 89, 5)), (x + side * .70 * r, y - .02 * r), (x + side * .52 * r, y - .22 * r)] for side in (-1, 1)]


# Every arch is a band of two thin lines, given in radii of its dial. A hand ends at the inner line, so it never covers a lamp in the band.
WIDE_BAND, BAND = (.960, .885), (.97, .84)
# The small dials: the values at both ends of the way of the hand. Those for the air and the tires go on beyond their numbers, as in a gauge for oil.
SMALL_SCALES = {"battery": (0, 100), "air": (-17, 57), "tires": (SOFTEST, HARDEST)}
# Black cells, so many degrees wide. The lamp for the speed sits in one shortly before the end of the scale, the one for the power behind its end.
WIDE_CELL, CELL = 5.6, 10
SPEED_CELL = 230


def small_scale(name):
    return round_(*SMALL_SCALES[name], SMALL_TURN, -SMALL_TURN / 2)


# Where the black cells with the lamps begin, in degrees.
LAMP_CELLS = {"speed": round_(0, MOST_SPEED)(SPEED_CELL), "power": 270 + TURN / 2, "battery": -SMALL_TURN / 2, "air": small_scale("air")(0) - CELL, "tires": small_scale("tires")(2) - CELL}


def lamp_of(name, dial):
    """The middle and the radius of the lamp in the arch of a dial."""
    (middle, r), wide = dial, name in ("speed", "power")
    band, cell = (WIDE_BAND, WIDE_CELL) if wide else (BAND, CELL)
    return point(middle, r * sum(band) / 2, LAMP_CELLS[name] + cell / 2), r * (.027 if wide else .054 if r > 55 else .060)


# What stands beside the hub of each small dial, around (0, 0) and 20 points high.
SYMBOLS = {"battery": "M-11 -6H11V7H-11ZM-7.5 -6V-9H-3.5V-6M3.5 -6V-9H7.5V-6M-7 .5H-2M2 .5H7M4.5 -2V3",
           "air": "M0 -10V10M-8.7 -5L8.7 5M-8.7 5L8.7 -5M-3 -9L0 -6L3 -9M-3 9L0 6L3 9M-9.2 -1.6L-5.4 -3L-6.3 -7M9.2 1.6L5.4 3L6.3 7M-9.2 1.6L-5.4 3L-6.3 7M9.2 -1.6L5.4 -3L6.3 -7",
           "tires": "M-7.5 9C-12 2 -11 -7 -6 -9M7.5 9C12 2 11 -7 6 -9M-7.5 9H7.5M0 -7V1M0 5V5.4"}


def plate(dial):
    """The raised part of a dial with nothing printed on it: from beside the hub out to the rim, between the ends of its scale."""
    (x, y), r = dial
    return [[(x + .31 * r, y - .17 * r), (x + .31 * r, y + .17 * r), *(point((x, y), r * .955, angle) for angle in range(124, 55, -4))]]


def lit_from_behind(plates):
    """Light through the dials at night. It is strongest along the rim and beside the plates, fades out between them, and is never quite even."""
    outside, found = Forge((1, 1), DAY, {}, 0).inside, ""
    for (middle, r), shapes in plates:
        distance = "max(0.," + ("min({},{})" if len(shapes) > 1 else "{}").format(*(outside(shape) for shape in shapes)) + ")"
        found += (f"{{ vec2 q=p.xy; float l=length(q-{v2(*middle)}); if(l<{r * 1.03:.1f}){{ float d={distance}, beside=d/{r * .20:.1f}, rim=max(0.,{r:.1f}-l)/{r * .15:.1f}, away=d/{r:.1f}; "
                  f"float bright=min(1.,exp(-beside*beside)*.95+exp(-rim*rim)*.95*(.30+.70*exp(-away*1.5))); "
                  f"m.shine+=smoothstep(.02,.14,t.r)*(.80+.42*cloud(p.xy*.013+{middle[0] * .37:.1f}))*(mix(vec3(.040,.175,.058)*(.50+.75*exp(-away*1.1)),vec3(.020,.430,.062),bright)+vec3(.05,.10,.05)*exp(-beside*beside*7.)); }} }}")
    return found


def away_from(shapes, x, y):
    """The direction from the nearest edge of these shapes to a point, 1 long."""
    def nearest(a, b):
        along = [q - p for p, q in zip(a, b)]
        share = max(0, min(1, sum((at - p) * d for at, p, d in zip((x, y), a, along)) / sum(d * d for d in along)))
        return [p + share * d for p, d in zip(a, along)]
    found = min((nearest(a, b) for shape in shapes for a, b in zip(shape, [*shape[1:], shape[0]])), key=lambda edge: math.dist(edge, (x, y)))
    far = math.dist(found, (x, y))
    return (x - found[0]) / far, (y - found[1]) / far


def shadow_of_a_pin(x, y, r, falls):
    """Longest where it is faintest. falls says in which direction and how far, in radii of the pin."""
    return "".join(path(f"M{x:.1f} {y:.1f}l{falls[0] * r * step:.1f} {falls[1] * r * step:.1f}", fill="none", stroke="#0b0c0d", stroke_width=round(r * (1.9 + .5 * step), 2), stroke_linecap="round", opacity=.055) for step in (at / 14 for at in range(1, 15)))


RED_LENS = kind("#5a0906", 0, .10, .9)
GRID = "vec2 g=abs(fract(p.xy/3.)-.5); "
SILVER = {False: ("#c3c5c6", .62, .40, 0, 3, .07), True: ("#83867f", .55, .42, 0, 3, .07)}
FULL_LCDS, PANEL_LCDS = ((28, 522, 366, 62), (1206, 522, 366, 62)), ((190, 545, 196, 48), (241, 424, 94, 48))
# What always stands on the displays: (text, left, top, width of a sign). In the dials these are the cells that do not shine, too, and the word for the limit.
WRITTEN = {"full": (("TRIP", 42, 530, 18), ("TOTAL", 42, 557, 18), ("RANGE", 1363, 530, 18), ("BATTERY", 1363, 557, 18)), "panel": (("TRIP", 198, 549, 14), ("RANGE", 198, 571, 14))}
MAX = {"full": (893, 293, 15), "panel": (345, 187, 9)}
DOTS = {letter: rows.split() for letter, rows in {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11111 00010 00100 00010 00001 10001 01110", "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "+": "00000 00100 00100 11111 00100 00100 00000", "-": "00000 00000 00000 11111 00000 00000 00000", "T": "11111 00100 00100 00100 00100 00100 00100", "O": "01110 10001 10001 10001 10001 10001 01110", "A": "01110 10001 10001 11111 10001 10001 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "R": "11110 10001 10001 11110 10100 10010 10001", "I": "01110 00100 00100 00100 00100 00100 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "N": "10001 11001 10101 10011 10001 10001 10001", "G": "01110 10001 10000 10111 10001 10001 01111", "E": "11111 10000 10000 11110 10000 10000 11111",
    "B": "11110 10001 10001 11110 10001 10001 11110", "W": "10001 10001 10001 10101 10101 11011 10001", "U": "10001 10001 10001 10001 10001 10001 01110", "M": "10001 11011 10101 10101 10001 10001 10001", "X": "10001 10001 01010 00100 01010 10001 10001", "D": "11110 10001 10001 10001 10001 10001 11110", "Y": "10001 10001 01010 00100 00100 00100 00100", "F": "11111 10000 10000 11110 10000 10000 10000", "H": "10001 10001 10001 11111 10001 10001 10001", "K": "10001 10010 10100 11000 10100 10010 10001", " ": "00000 00000 00000 00000 00000 00000 00000"}.items()}


def dotted(text, left, top, wide, colour):
    """Signs made of dots, as on a display of the 1990s."""
    pitch, size = wide / 6, wide / 6 * .86
    return "".join(rect(round(left + (at * 6 + x + .5) * pitch, 2), round(top + (y + .5) * pitch, 2), round(size, 2), round(size, 2), fill=colour) for at, sign in enumerate(text) for y, row in enumerate(DOTS[sign]) for x, lit in enumerate(row) if lit == "1")


def on_glass(text, left, top, wide, theme):
    """The signs in the dials lie a little above the paper of their display, and throw a shadow on it."""
    return f'<g transform="translate({wide * .065:.2f} {wide * .08:.2f})" opacity="{theme["shadow"]}">{dotted(text, left, top, wide, theme["digit"])}</g><g opacity=".96">{dotted(text, left, top, wide, theme["digit"])}</g>'


DOOR_LIGHTS = {name: ((at % 3 - 1) * 63, -17.5 + at // 3 * 35) for at, name in enumerate(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"))}
# The car's wheel is pressed to the left for a larger distance, so the lamps light up that way too.
GAP_TIRESS = [((3 - at) * 27.6, 0) for at in range(7)]
LIGHT_SIZE, LIGHT_PANEL, LED = (58, 29), (100, 41), 11.2
DOOR_SIGNS = dict(zip(DOOR_LIGHTS, ("FL", "F", "FR", "RL", "T", "RR")))
# On the wide screen the display at the left also says in words what is open, in place of the distances.
DOOR_WORDS, DOOR_WORD = dict(zip(DOOR_LIGHTS, ("L FRONT", "HOOD", "R FRONT", "L REAR", "TRUNK", "R REAR"))), 14
door_sign = lambda name, colour, k=1, at=(0, 0): words(DOOR_SIGNS[name], (at[0] + DOOR_LIGHTS[name][0] * k, at[1] + (DOOR_LIGHTS[name][1] + .5) * k), 17 * k, colour, 700, 0, 75)
BRAKE_PAIR = {"full": ((600, 1000), 484, 17), "panel": ((192, 384), 326, 12)}
# Every lamp is a round lens with its sign below. They lie as far above and below the place of the lamp.
APART, LENS = .71, .36
# How far a lamp may shine up and down without reaching the next one, for each radius.
ROOM_ABOVE = {18: 10, 20: 8, 21: 15, 25: 15}


class Carbon(Real, DrawnLook):
    sidebar_trim = "dark steel"
    name, title, fonts, themes, wheels = "carbon", "CARBON", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {TURN} power -80 80 {TURN} battery 0 100 {SMALL_TURN} temperature {SMALL_SCALES['air'][0]} {SMALL_SCALES['air'][1]} {SMALL_TURN} tire {SOFTEST} {HARDEST} {SMALL_TURN}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((946, 261), "speed"), SpeedLimit=((971, 303), "limit"), PowerCounter=((1350, 309), "power"), TripCounter=((332.5, 542), "lcd"), Odometer=((314.5, 569), "lcd"), Clock=((1259.5, 542), "lcd"), Outside=((1247, 569), "lcd"), RangeCounter=((1534, 542), "lcd"), Battery=((1534, 569), "lcd")),
                  {**{name: (238 + 58 * at, 69) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1188 + 58 * at, 69) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 21, {"left": (490, 66), "right": (1110, 66)}, 25, (),
                  (720, 534, 40, 38), ((1107, 553), 75), (493, 553), {"SpeedNeedle": (SPEED_AT[0], 135), "PowerNeedle": (POWER_AT[0], 270 - TURN / 2), "TireNeedle": (TIRES_AT[0], -SMALL_TURN / 2), "BatteryNeedle": (BATTERY_AT[0], -SMALL_TURN / 2), "TemperatureNeedle": (OUTSIDE_AT[0], -SMALL_TURN / 2)},
                  warnings={"snow": (122, 69), "battery": (180, 69), "cup": (1420, 69), "tire": (1478, 69)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((381, 162), "panel_speed"), SpeedLimit=((398, 193), "panel_limit"), PowerCounter=((523, 445), "panel_power"), Clock=((288, 448), "panel_clock"), TripCounter=((344, 558), "panel"), RangeCounter=((361, 580), "panel")),
                   {name: (x, y) for name, x, y in (("low", 34, 115), ("side", 84, 115), ("high", 34, 172), ("fog", 84, 172), ("hold", 492, 115), ("wheel", 542, 115), ("belt", 492, 172), ("brake", 542, 172))}, 18, {"left": (59, 229), "right": (517, 229)}, 20, (), (222, 344, 33, 31), ((496, 47), 68), (80, 47),
                   {"SpeedNeedle": (P_SPEED[0], 135), "PowerNeedle": (P_POWER[0], 270 - TURN / 2), "TireNeedle": (P_TIRES[0], -SMALL_TURN / 2), "BatteryNeedle": (P_BATTERY[0], -SMALL_TURN / 2), "TemperatureNeedle": (P_OUTSIDE[0], -SMALL_TURN / 2)},
                   warnings={"snow": (34, 286), "battery": (84, 286), "cup": (492, 286), "tire": (542, 286)})

    def lamp_size(self, radius):
        return 2 * (radius + self.room_for_light), 2 * (radius + ROOM_ABOVE[radius])

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return SHADE + SHADOW + light("weak", 2.2) + light("strong", 5)

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        speed, power, smalls = (SPEED_AT, POWER_AT, SMALLS_AT) if full else (P_SPEED, P_POWER, P_SMALLS)
        plates = (speed, plate(speed)), (power, plate(power)), (smalls, side_plates(smalls))
        lcd = "float x=smoothstep(-1.,1.,sin(p.x*3.1416/1.5)*sin(p.y*3.1416/1.5)); m.shine=PAPER*(.95+.05*x); m.shine*=1.-F(p.xy).a*.95;".replace("PAPER", "vec3(.036,.150,.044)" if night else "vec3(.235,.325,.020)*(1.-.55*smoothstep(.0,1.,length((p.xy-m.centre)/vec2(200.,40.))))")
        dial_lcd = GRID + ("m.shine=vec3(.026,.220,.054)*(.72+.5*cloud(p.xy*.022))*(.94+.12*step(g.x,.36)*step(g.y,.36));" if night else "m.colour*=.97+.06*step(g.x,.36)*step(g.y,.36);")
        s = Forge(layout.size, self.light(theme), {"carbon": kind("#1d1e20", .55, .34, .55, more=WEAVE), "silver": kind(*SILVER[night], painted=True, **(dict(worn=lit_from_behind(plates)) if night else {})), "plate": kind(*SILVER[night]), "dial lcd": kind("#0d140e" if night else "#8d9682", 0, .28, .9, more=dial_lcd), "rim": kind("#0a0b0c", 0, .10, 1), "lcd": kind("#26330a", 0, .3, .5, painted=True, more=lcd), "unlit": kind("#3d0b08", 0, .22, .7, painted=True), "red lens": RED_LENS, "bright ring": BRIGHT_RING, "pin": kind("#0c0d0e", .5, .16, 1), "smoked": kind("#2b2d2e", 0, .16, .8), "suede": kind("#1b1c1e", 0, .95, more="m.colour*=.55+.9*cloud(p.xy*.02)*cloud(p.xy*.6+3.)*2.;")}, .75 if night else 0)
        s.board("carbon", f"(mod(floor(q.x/{THREAD})+floor(q.y/{THREAD}),4.)<1.5?.12:0.)")
        ink = "#0b0c0d"
        s.add(f"ext(q.y-{14 if full else 0}.,p.z,-20.,30.,12.)", "suede")
        def face(m, r):
            s.gauge(*m, r, "rim", "silver", 0, 0, 9, lip="rim")
            s.ring(*m, r * 1.03, r * 1.045, -20, 11, "dark steel", 1)
        def pins(m, r, ends, reach, thick):
            """The slim nails that stop a hand. They stand straight out of the dial, so only their round heads show, and their shadows tell how long they are. ends gives the angles of the scale it cannot leave, and to which side. thick and reach are in radii of the dial.
            By day the shadows fall from the upper left, by night away from the plate whose edge shines beside them."""
            thick *= r
            for angle, side in itertools.batched(ends, 2):
                x, y = point(m, r * reach, angle + side * 7)
                long = 8 if r > 90 else 6
                falls = [long * way for way in (away_from([shape for _, shapes in plates for shape in shapes], x, y) if night else (.59, .81))]
                s.print(shadow_of_a_pin(x, y, thick, falls))
                s.disc(x, y, thick, -12, 10, "pin", thick * .5)
                s.disc(x, y, thick * .42, 0, 10.6, "bright ring", .3)
        def arch(m, r, band, ends, black, lines, half, long, thin):
            """The band from one end to the other, with its black cells. All lines are equally thin. Some only cross the band, the others reach further inwards, the long ones to the numbers."""
            outside, inside = (r * share for share in band)
            further = (outside - inside) * (.85 if r > 90 else .55)
            return "".join(arc(m, reach, *ends, thin, ink) for reach in (outside, inside)) + ticks(m, outside, inside, [*ends, *lines], thin, ink) + ticks(m, outside, inside - further * .5, half, thin, ink) + ticks(m, outside, inside - further, long, thin, ink) + "".join(arc(m, (outside + inside) / 2, start, start + width, outside - inside, ink) for start, width in black)
        (m, r), on = speed, round_(0, MOST_SPEED)
        face(m, r)
        fine = [*(step * 2.5 for step in range(-1, 9)), 237.5, 242.5]
        s.print(arch(m, r, WIDE_BAND, (on(fine[0]), on(fine[-1])), [(LAMP_CELLS["speed"], WIDE_CELL)], map(on, fine), map(on, range(10, 240, 20)), map(on, range(0, 241, 20)), max(1, r * .0065))
                + "".join(words(v, point(m, r * .725, on(v)), r * .142, ink, 700, 0, 66) for v in range(0, 241, 20)) + words("km/h", (m[0], m[1] + r * .26), r * .115, ink, 700, 0, 70), shines=night)
        pins(m, r, (on(0), -1, on(MOST_SPEED), 1), .58, .0150)
        (m, r), on = power, lambda v: 270 + TURN / 2 * v / 80
        face(m, r)
        s.print(arch(m, r, WIDE_BAND, (on(-80) - WIDE_CELL, on(80) + WIDE_CELL), [(LAMP_CELLS["power"], WIDE_CELL)], map(on, range(-70, 80, 20)), [], map(on, range(-80, 81, 20)), max(1, r * .0075))
                + "".join(words(kilowatts_at(v), point(m, r * .715, on(v)), r * .155, ink, 700, 0, 66) for v in range(-80, 81, 20)) + words("kW", (m[0], m[1] + r * .27), r * .125, ink, 700, 0, 70)
                + "".join(words(name, point(m, r * .47, angle), r * .095, ink, 700, 0, 75) for name, angle in (("drive", 318), ("charge", 222))), shines=night)
        pins(m, r, (on(-80), -1, on(80), 1), .57, .0165)
        for lamp, lens in (lamp_of("speed", speed), lamp_of("power", power)):
            s.disc(*lamp, lens, -6, 1.6, "red lens", 1.4)
        def small(name, at, numbers, unit, lines, long):
            """An arch as in a workshop gauge. The one of the battery has the circle around its dial as its outer line. The others go on empty beyond the last cells."""
            (m, r), on, alone = at, small_scale(name), name == "battery"
            black = [LAMP_CELLS[name]] + ([] if alone else [on(numbers[-1])])
            s.print(arch(m, r, BAND, (-SMALL_TURN / 2, SMALL_TURN / 2), [(start, CELL) for start in black], [*map(on, lines), *([] if alone else [black[0], black[1] + CELL])], [], map(on, long), max(1.1, r * .017)) + (circle(*m, r * BAND[0], fill="none", stroke=ink, stroke_width=max(1.1, r * .017)) if alone else "")
                    + "".join(words(v, point(m, r * (.54 if v == 100 else .62), on(v)), r * .25, ink, 700, 0, 66) for v in numbers) + words(name, (m[0], m[1] + r * .60), r * .245, ink, 700, 0, 70) + words(unit, (m[0] - r * .56, m[1] + r * .27), r * .23, ink, 700, 0, 70)
                    + placed(path(SYMBOLS[name], fill="none", stroke=ink, stroke_width=2, stroke_linecap="round", stroke_linejoin="round"), m[0] + r * .57, m[1] + r * .26, r * .0118), shines=night)
            pins(m, r, (-80, -1), .60, .030)
            lamp, lens = lamp_of(name, at)
            s.ring(*lamp, lens, lens + .8, -6, 1.8, "rim", .4)
            s.disc(*lamp, lens, -6, 1.4, "red lens", 1)
        battery, outside, tires = (BATTERY_AT, OUTSIDE_AT, TIRES_AT) if full else (P_BATTERY, P_OUTSIDE, P_TIRES)
        face(*smalls)
        small("battery", battery, (0, 50, 100), "%", (13, 19), range(0, 101, 25))
        small("air", outside, (0, 20, 40), "\u00b0C", range(5, 40, 5), (0, 20, 40))
        small("tires", tires, (2.5, 3, 3.5), "bar", (2.6, 2.7, 2.8, 2.9, 3.1, 3.2, 3.3, 3.4), (2.5, 3, 3.5))
        for box in FULL_LCDS if full else PANEL_LCDS:
            s.slot(box, "rim", 5 if full else 4, 4, 3, "lcd", 6)
        k, high = (1, 3.6) if full else (.66, 2.8)
        for _, shapes in plates:
            for shape in shapes:
                s.add(f"ext({s.inside(shape, 3)},p.z,-20.,{high},1.4)*.8", "plate")
        for dial in (speed, power):
            glass = s.inside(plate(dial)[0], 3)
            s.code.append(f"h.x=max(h.x,-ext({glass}+{9 * k:.1f},p.z,-3.,60.,1.2)*.8);")
            s.add(f"ext({glass}+{8 * k:.1f},p.z,-20.,{-1.5 if full else -1.2},.3)*.8", "dial lcd")
        k = layout.window[1] / 100
        for (x, y), lights, label in ((layout.doors, DOOR_LIGHTS.values(), "doors"), (layout.window[0], GAP_TIRESS, "distance")):
            s.slot((x - LIGHT_PANEL[0] * k, y - LIGHT_PANEL[1] * k, 2 * LIGHT_PANEL[0] * k, 2 * LIGHT_PANEL[1] * k), "rim", 5 if full else 4, 4, 3, "black dial", 5)
            for a, b in lights:
                if label == "doors":
                    s.box(x + (a - LIGHT_SIZE[0] / 2) * k, y + (b - LIGHT_SIZE[1] / 2) * k, LIGHT_SIZE[0] * k, LIGHT_SIZE[1] * k, -6, 2, "unlit", 2, 1.5)
                else:
                    s.ring(x + a * k, y + b * k, LED * k, (LED + 1.7) * k, -6, 2, "bright ring", .6)
                    s.disc(x + a * k, y + b * k, LED * k, -6, 1.5, "smoked", 2.5)
        s.print("".join(door_sign(name, "#e9dcd9", k, layout.doors) for name in DOOR_LIGHTS), shines=night)
        sides, y, r = BRAKE_PAIR[layout.name]
        for x in sides:
            s.ring(x, y, r, r * 1.24, -6, 5, "chrome", 1.6)
            s.add(f"length(vec3(q-{v2(x, y)},(p.z+{r * .45:.1f})*1.35))-{r * 1.02:.1f}", "red lens", (x, y))
        for places, r in layout.lamp_groups():
            for x, y in places.values():
                y, lens = y - r * APART, LENS * r
                s.ring(x, y, lens, lens + 1.8, -6, 2.5, "rim", 1)
                s.disc(x, y, lens, -6, 1.5, "smoked", 2.2)
        a, top, step, tall = layout.gears
        s.slot((a - 4, top - 2, 4 * step + 8, tall + 4), "rim", 5 if full else 4, 4, 3)
        return s

    def background(self, theme, layout):
        cells = "".join(dotted("888", left, top, wide / 3, theme["digit"]) for left, top, wide, _ in (layout.counters[name][1] for name in ("Speed", "SpeedLimit", "PowerCounter")))
        return super().background(theme, layout) + "".join(dotted(*line, theme["ink"]) for line in WRITTEN[layout.name]) + f'<g opacity=".06">{cells}{dotted("888", *MAX[layout.name], theme["digit"])}</g>' + on_glass("MAX", *MAX[layout.name], theme)

    def shining_signs(self, layout, theme):
        """The lamps in the arches. The signs of the warnings stand in the rows above."""
        found = super().shining_signs(layout, theme)
        tires, power = (TIRES_AT, POWER_AT) if layout is self.full else (P_TIRES, P_POWER)
        for (part, colour), ((x, y), lens) in {("LowTireLamp", "amber"): lamp_of("tires", tires), ("FlatTireLamp", "red"): lamp_of("tires", tires), ("MuchPower", "red"): lamp_of("power", power)}.items():
            room = round((1 + REACH) * lens)
            found[part] = (round(x) - room, round(y) - room, 2 * room, 2 * room), lit_lens(x - round(x), y - round(y), lens, colour, "black")
        return found

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def lamp(self, name, radius, theme, on):
        sign = moved(Real.lamp(self, name, radius * 1.18, theme | {"lamp_off": "#8b8e90" if not theme["shines"] else "#45484b"}, on), (0, radius * APART))
        colour = {"high": "blue", "wheel": "blue", "belt": "red", "brake": "red", "fog": "amber", "snow": "blue", "battery": "red", "tire": "amber", "flat": "red", "cup": "amber"}.get(name, "green")
        return sign + (lit_lens(0, -radius * APART, radius * LENS, colour, "black", reach=min(REACH, round((radius * (1 - APART) + ROOM_ABOVE[radius]) / (radius * LENS) - 1, 1))) if on else "")

    limit_is_printed = True

    def gear(self, letter, width, height, theme, chosen):
        dot = min(width * .143, height * .84 / 7)
        sign = dotted(letter, -2.93 * dot, -3.93 * dot, 6 * dot, "#ff3a26" if chosen else "#3a3c3f")
        return shining(sign) if chosen else sign

    speed_stands_on_light, red_face, speed_ink = True, "dial", "digit"

    def warning(self, theme):
        """A liquid crystal has one colour only."""
        return theme["digit"]

    def number(self, sign, width, height, theme, face):
        at = -width / 2, -height / 2, width
        return on_glass(sign, *at, theme) if face == "dial" else dotted(sign, *at, theme["ink"])

    def warned(self, number, box, colour):
        """The displays have one colour only, so a warning on them is bright signs on a dark field."""
        place = "x='{}' y='{}' width='{}' height='{}'".format(*box)
        return (rect(*box, fill="#0a1504") + f"<defs><filter id='bright' filterUnits='userSpaceOnUse' {place}><feFlood flood-color='#9fd04a'/><feComposite in2='SourceAlpha' operator='in'/></filter></defs><g filter='url(#bright)'>{number}</g>")

    def too_fast(self, number, box):
        """The speed is tall enough to warn in red ink."""
        return warning_ink(number, box) if box[3] >= WHEELS.sizes["panel_speed"][1] else self.warned(number, box, "")

    def between(self, sign, kind_, width, height, theme):
        return "".join(rect(-1.4, y * height - 1.4, 2.8, 2.8, fill=theme["ink"]) for y in ((.33,) if sign == "." else (-.17, .20)))

    def rod_hand(self, r, theme, reach, thick, base):
        """A round black rod, equally thick up to its blunt end. It leaves from the edge of a large cap, brushed in circles, on a dark cone with round ridges. All sizes are in radii of the dial."""
        side, above = round(r * base) + 3, round(r * reach) + 3
        wide, cap, high = r * base, r * base * .66, r * base * .60
        ridges = max(2, round((wide - cap) / 2.6))
        from_hub = f"vec2 e=p.xy-{v2(side, above)}; float l=length(e); "
        across = f"(l-{cap:.2f})/{wide - cap:.2f}"

        def build(s, hub):
            s.code.append(f"{{ float l=length(q-{v2(*hub)}); float a=clamp({across},0.,1.); float top={high:.2f}*(1.-a*.85)+{(wide - cap) / ridges * .22:.2f}*cos(a*{ridges * math.tau:.3f}); h=U(h,vec2(max(max(l-{wide:.2f},(p.z-top)*.6),-p.z-2.)*.8,{s.of('cone', hub)}.)); }}")
            s.disc(*hub, cap, 0, high + 1.5, "cap", .8)
            s.rod(hub, 0, cap * .97, r * (reach - thick / 2), r * thick / 2, high * .75, "rod")
        kinds = {"rod": kind("#08090a", 0, .20, .7),
                 "cone": kind("#7b7f83", .35, .42, more=f"{from_hub}m.colour*=(.74+.36*cos({across}*{ridges * math.tau:.3f}))*(1.-.75*smoothstep(.82,.96,{across}));"),
                 "cap": kind("#d6d8d9", .40, .32, more=f"{from_hub}float t=atan(e.y,e.x); m.colour*=(.66+.50*pow(abs(cos(t+.7)),5.))*(.93+.14*fract(sin(floor(l*1.6)*12.99)*43758.5));")}
        return made_hand(f"carbon-ridged-{r}-{theme['shines']}", self.light(theme), side, above, side + 1, kinds, build, passes=120)

    def hands(self, layout, theme):
        """Each ends at the inner line of its arch."""
        speed, power, *small = (at[1] for at in ((SPEED_AT, POWER_AT, BATTERY_AT, OUTSIDE_AT, TIRES_AT) if layout.name == "full" else (P_SPEED, P_POWER, P_BATTERY, P_OUTSIDE, P_TIRES)))
        found = {name: self.rod_hand(r, theme, WIDE_BAND[1] - .005, .042, .115) for name, r in (("SpeedNeedle", speed), ("PowerNeedle", power))}
        return found | {name: self.rod_hand(r, theme, BAND[1] - .005, .058, .160) for name, r in zip(("BatteryNeedle", "TemperatureNeedle", "TireNeedle"), small)}

    def bars(self, layout, theme):
        """Two more brake lights, one on each side of the speed, and the lamp of its arch while the car is too fast."""
        sides, y, r = BRAKE_PAIR[layout.name]
        room = round((1 + REACH) * r)

        def in_the_arch(name, dial):
            (x, lamp_y), lens = lamp_of(name, dial)
            around = round((1 + REACH) * lens)
            return Bars([((round(x) - around, round(lamp_y) - around, 2 * around, 2 * around), f"lit_{name}")], {f"lit_{name}": lit_lens(around + x - round(x), around + lamp_y - round(lamp_y), lens, "red", "black")})

        speed, battery, outside = (SPEED_AT, BATTERY_AT, OUTSIDE_AT) if layout.name == "full" else (P_SPEED, P_BATTERY, P_OUTSIDE)
        return {"MoreBrakeLight": Bars([((x - room, y - room, 2 * room, 2 * room), "more_brake") for x in sides], {"more_brake": lit_lens(room, room, r, "red")}),
                "TooFastSign": in_the_arch("speed", speed), "LowBatteryBar": in_the_arch("battery", battery), "FrostBar": in_the_arch("air", outside)}

    def scene(self, theme):
        """Lights: red for an open door, and from red to green for the distance."""
        colours = ["red"] * 2 + ["amber"] * 2 + ["green"] * 3
        return Scene(self.shapes(theme), "", "", {name: lit_lens(*at, LIGHT_SIZE[1] / 2, "red", wide=LIGHT_SIZE[0] / LIGHT_SIZE[1]) + door_sign(name, "#2a0400") for name, at in DOOR_LIGHTS.items()}, [lit_lens(*at, LED, colour) for at, colour in zip(GAP_TIRESS, colours)], only_while_set=True, area=(-100, -45, 200, 90))

    def scene_for(self, layout, theme):
        """What is open stands in words on a piece of the same display, so that it covers the distances."""
        scene = self.scene(theme)
        if layout is self.panel:
            return scene
        (x, y), k, (left, top, width, height) = layout.doors, layout.window[1] / 100, FULL_LCDS[0]
        on_screen = lambda drawn: f'<g transform="scale({1 / k:.5f}) translate({-x} {-y})">{drawn}</g>'
        glass = on_screen(f"<clipPath id='display'>{rect(left + 3, top + 3, width - 6, height - 6)}</clipPath><g clip-path='url(#display)'>{super().background(theme, layout)}</g>")
        cell, first = (width - 28) / 3, left + 14
        spoken = lambda at, name: on_screen(dotted(DOOR_WORDS[name], first + at % 3 * cell, top + 8 + at // 3 * 27, DOOR_WORD, theme["ink"]))
        around = (left - x) / k, -45, (x - left) / k + 100, 90
        return replace(scene, car=glass, doors={name: drawn + spoken(at, name) for at, (name, drawn) in enumerate(scene.doors.items())}, doors_area=around, doors_over_the_speed=True)



if __name__ == "__main__":
    Carbon().main(*sys.argv[1:])
