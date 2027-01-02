"""The three watches with real light: polished cases with turned crowns, sunray dials with raised markers, and stitched leather."""
import sys
import math
from bench import FREEZING, ICE, SPEEDS, Dial, RedScale
from assembly import FULL, PANEL, Wheels
from drawing import SHADOW, arc, circle, light, linear, path, placed, radial, rect, shining, ticks, type_, written
from drawn_look import DrawnLook, Hand, Layout
from forge import Forge, Real, SHADE, brighter, hand, kind, medal, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("chronograph", {"speed": (45, 74), "panel_speed": (29, 46), "total": (17, 30), "limit": (23, 38), "power": (14, 24), "panel": (15, 26), "tiny": (12, 22), "panel_limit": (20, 32), "battery": (24, 40)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)})
NIGHT = brighter(dict(light1="-.50,-.72,.62", size1=".50,.10", colour1=".80,.90,1.05", light2=".96,-.05,.55", size2=".06,.6", colour2=".6,.75,1.0", room=".010,.012,.016", ceiling=".045,.055,.070", eye="900."), 2.8)
DAY = dict(light1="-.50,-.72,.62", size1=".50,.20", colour1="7.0,6.9,6.7", light2=".96,-.05,.55", size2=".09,.6", colour2="4.0,4.3,4.8", room=".045,.048,.055", ceiling=".85,.86,.90", eye="900.")
HIDE = "float w=cloud(p.xy*.02); m.colour*=.62+.62*w; float worn=smoothstep(.45,.75,cloud(p.xy*.006+4.)); m.colour=mix(m.colour,m.colour*1.35,worn*.6); m.rough+=.10*(1.-worn);"
WATCH, POWER_DIAL, OUTSIDE_DIAL, SPEED_DIAL = ((800, 300), 268), ((690, 300), 70), ((910, 300), 70), ((800, 411), 79)
PANEL_WATCH, PANEL_POWER, PANEL_OUTSIDE, PANEL_SPEED = ((288, 212), 176), ((208, 212), 52), ((368, 212), 52), ((288, 296), 53)
SPEED, POWER, BATTERY, OUTSIDE = 130, 130, 112, 112
MOST_SPEED, MOST_POWER = 240, 84


def on_speed(value):
    return -SPEED + value * 2 * SPEED / MOST_SPEED


def number_on(text, at, size, colour, turned=0):
    return type_(text, at, round(size, 1), colour, 500, 85, turned=turned)


def along(reach, share):
    return -reach + 2 * reach * share


GEOMETRIC = "Josefin"


def title(text, at, size, colour, spacing=1.5):
    """The capitals of this font stand high in their line."""
    return written(text, (at[0], at[1] + size * .09), size, colour, GEOMETRIC, 700, spacing)


def lit(content, theme):
    return shining(content) if theme["shines"] else content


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


CLOCK, DISTANCE_DIAL, RESERVE, DOORS_DIAL = ((250, 300), 194), ((250, 404), 70), ((1350, 300), 194), ((1350, 404), 70)
PANEL_DOORS, PANEL_DISTANCE, PANEL_RESERVE, PANEL_CLOCK = ((66, 64), 52), ((510, 64), 52), ((100, 486), 72), ((476, 486), 72)
BODY = "M-26 -84Q0 -93 26 -84Q37 -80 38 -62L39 -36L46 -34L46 -27L39 -26V60Q38 82 27 87Q0 94 -27 87Q-38 82 -39 60V-26L-46 -27L-46 -34L-39 -36L-38 -62Q-37 -80 -26 -84Z"
CAR_SCALE = .93
WINDOWS = {"left_front": (-19, -13), "right_front": (19, -13), "left_back": (-19, 22), "right_back": (19, 22), "hood": (0, -65), "trunk": (0, 70)}


def minute_track(dial, theme):
    (x, y), radius = dial
    return lit(ticks((x, y), radius * .96, radius * .93, range(0, 360, 6), 1, theme["sub_ink"], 'opacity=".55"') + ticks((x, y), radius * .96, radius * .90, range(0, 360, 30), 1.8, theme["sub_ink"]), theme)


THEMES = {
    "Day": dict(leather=("#9a5a2c", "#7a4320", "#54290f"), stitch="#f3dfb8", steel_ink="#16202c", steel=("#ffffff", "#8b929a", "#eef1f4", "#5c636b", "#d5dae0"), dial=("#fdfdfb", "#c9ced2"), sun="#fff", brushed=.55, ink="#16202c",
                sub=("#1d2b3f", "#0c1420"), sub_ink="#f3f5f7", sub_hand="#ffffff", gap_hand="#ff7a3a", hot="#ff4a30", behind="#0b121c", needle="#d8232e", hand="#16202c", steel_hand="url(#steel)", window_ink="#16202c", ring=("#1a2738", "#0b121c"), ring_ink="#f3f5f7", grain=.75, spring="#59626c", closed="#0c1420", full="#2fae74", limit="#efeee6", shines=False),
    "Night": dict(leather=("#2a1a10", "#1c1109", "#0e0804"), stitch="#6d5a3d", steel_ink="#a8b4b8", steel=("#565c63", "#1a1d21", "#484e55", "#0d0f12", "#33383e"), dial=("#0c1720", "#04090d"), sun="#5fd9d0", brushed=.10, ink="#8ffff0",
                  sub=("#071018", "#020507"), sub_ink="#8ffff0", sub_hand="#ff6a3a", gap_hand="#ff6a3a", hot="#ff5a3c", behind="#05090d", needle="#ff6a3a", hand="#a8fff2", steel_hand="#1b2b30", window_ink="#a8fff2", ring=("#060b10", "#020406"), ring_ink="#5fd9cc", grain=.5, spring="#1c4a46", closed="#020507", full="#1f7a63", limit="#061014", shines=True),
}
DISTANCE = 120
BARREL = 3, 1, 4, 0, 2, 4, 1, 1, 3, 3


def distance_counter(theme):
    """Counts to seven, as the small dial of a chronograph counts minutes."""
    ink, turned = theme["sub_ink"], lambda step: along(DISTANCE, (step - 1) / 6)
    scale = ticks((0, 0), 94, 88, [turned(1 + step / 5) for step in range(31)], 1.3, ink) + ticks((0, 0), 94, 80, [turned(step) for step in range(1, 8)], 3.2, ink)
    scale += "".join(number_on(step, point((0, 0), 62, turned(step)), 23, ink) for step in range(1, 8))
    return lit(scale, theme) + title("GAP", (0, 66), 13, ink, 2)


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
    return {door: placed(shining(circle(*at, 17, fill="#ff3427")) + circle(*at, 17, fill="#ff4a34") + circle(at[0], at[1] - 5, 8, fill="#ffb3a0", opacity=".55"), 0, 0, CAR_SCALE, 0) for door, at in WINDOWS.items()}


def distance_hand(theme):
    drawn = path("M-3.6 24L-1.8 -82H1.8L3.6 24Z", fill=theme["gap_hand"])
    return lit(drawn, theme) + circle(0, 0, 8, fill="url(#steel)")


def leather(size, theme):
    width, height = size
    drawn = rect(0, 0, width, height, fill="url(#leather)") + rect(0, 0, width, height, filter="url(#hide)", style="mix-blend-mode:multiply", opacity=theme["grain"])
    seam = lambda top, **stroke: rect(13, top, width - 26, height - 26, fill="none", rx=20, **stroke)
    return drawn + seam(13, stroke="#0007", stroke_width=5) + seam(12, stroke=theme["stitch"], stroke_width=3, stroke_dasharray="13 7", stroke_linecap="round")


class Chronograph(RedScale, Real, DrawnLook):
    sidebar_trim = "thread"
    name, title, fonts, themes, wheels = "chronograph", "CHRONOGRAPH", {GEOMETRIC: "josefin.ttf", "Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {2 * BATTERY} temperature -20 40 {2 * OUTSIDE} distance 1 7 {2 * DISTANCE}"
    room_for_light, limit_to_the_end = 6, True
    quiet, mark = "#f0d8a8", "#ff5a4a"

    def shapes(self, theme):
        steel = theme["steel"]
        hide = ('<filter id="hide" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="3" seed="5" result="n"/><feDiffuseLighting in="n" surfaceScale="2.2" diffuseConstant="1.05" lighting-color="#fff">'
                '<feDistantLight azimuth="225" elevation="55"/></feDiffuseLighting></filter>')
        glass = "<linearGradient id='glass' x1='0' y1='0' x2='.6' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.28'/><stop offset='.5' stop-color='#fff' stop-opacity='.04'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></linearGradient>"
        return ("<defs>" + linear("leather", *theme["leather"]) + linear("behind", theme["behind"], theme["behind"]) + linear("steel", *steel, to="x2='.7' y2='1'") + linear("other_steel", *reversed(steel), to="x2='.7' y2='1'") + linear("polished", *(steel[at] for at in (3, 1, 0, 2, 0, 1, 3)), to="x2='1' y2='0'") + linear("barrel", *(steel[at] for at in BARREL)) + linear("upright_barrel", *(steel[at] for at in BARREL), to="x2='1' y2='0'") + light("weak", 2.4) + SHADOW + hide + glass
                + "".join(radial(name, (0, theme[name][0], 1), (1, theme[name][1], 1)) for name in ("dial", "sub", "ring")) + "</defs>") + SHADE

    def number(self, sign, width, height, theme, face):
        colour = {"tenth": theme["needle"], "sign": theme["window_ink"]}.get(face, theme["sub_ink"])
        size = width * (1.72 if face == "sign" else 1.5)
        return lit(type_("\u2212" if sign == "-" else sign, (0, height * .03), round(size, 1), colour, 600 if face == "sign" else 500, 90), theme)

    def small_hand(self, radius, theme):
        drawn = path(f"M{-radius * .035} {radius * .2}L{-radius * .018} {-radius * .78}H{radius * .018}L{radius * .035} {radius * .2}Z", fill=theme["sub_hand"])
        return Hand(drawn + circle(0, 0, radius * .075, fill="url(#steel)"), round(radius * .075) + 2, round(radius * .78) + 2, round(radius * .2) + 2)

    def scene_of_chronograph(self, theme):
        return Scene(self.shapes(theme), distance_counter(theme), car(theme), open_doors(theme), hand=distance_hand(theme), hand_rests_at=-DISTANCE)

    full = Layout('full', FULL,
                  counters=WHEELS.places(Speed=((799.5, 408), 'speed'), RangeCounter=((1182, 55), 'battery'), Battery=((1350, 236), 'battery'), Odometer=((250, 203), 'total'), TripCounter=((250, 253), 'total'), SpeedLimit=((800.5, 497), 'limit')),
                  lamps={'low': (464, 504), 'side': (512, 504), 'high': (464, 552), 'fog': (512, 552), 'hold': (1088, 504), 'wheel': (1136, 504), 'belt': (1088, 552), 'brake': (1136, 552)},
                  lamp_radius=18,
                  turns={'left': (566, 55), 'right': (1034, 55)},
                  turn_radius=25,
                  limit=(752, 456, 96, 80),
                  gears=(336, 30, 44, 50),
                  window=((250, 404), 70),
                  doors=(1350, 404),
                  needles={'SpeedNeedle': ((800, 300), -130), 'TemperatureNeedle': ((910, 300), -112), 'PowerNeedle': ((690, 300), -130), 'BatteryNeedle': ((1350, 300), -112), 'HourHand': ((250, 300), 0), 'MinuteHand': ((250, 300), 0)},
                  warnings={'snow': (416, 504), 'battery': (416, 552), 'cup': (1184, 504), 'tire': (1184, 552)}, warning_radius=18)
    panel = Layout('panel', PANEL,
                  counters=WHEELS.places(Speed=((287.5, 294), 'panel_speed'), Battery=((100.5, 522), 'panel'), RangeCounter=((90, 457), 'tiny'), TripCounter=((288.5, 140), 'panel'), SpeedLimit=((288, 353), 'panel_limit')),
                  lamps={'low': (219, 488), 'side': (265, 488), 'high': (311, 488), 'fog': (357, 488), 'hold': (219, 528), 'wheel': (265, 528), 'belt': (311, 528), 'brake': (357, 528)},
                  lamp_radius=14,
                  turns={'left': (48, 154), 'right': (528, 154)},
                  turn_radius=22,
                  limit=(249, 322, 78, 62),
                  gears=(200, 422, 44, 40),
                  window=((510, 64), 52),
                  doors=(66, 64),
                  needles={'SpeedNeedle': ((288, 212), -130), 'PowerNeedle': ((208, 212), -130), 'BatteryNeedle': ((100, 486), -112), 'TemperatureNeedle': ((368, 212), -112), 'HourHand': ((476, 486), 0), 'MinuteHand': ((476, 486), 0)},
                  warnings={'snow': (219, 568), 'battery': (265, 568), 'cup': (311, 568), 'tire': (357, 568)}, warning_radius=14)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), {"hide": kind("#8a4a20" if not night else "#5a3015", 0, .52, .12, more=HIDE), "sunray": kind("#f0f1f1" if not night else "#1c3440", .70 if not night else .92, .32, .35, grain=1, amount=.16, painted=True), "sub": kind("#101a28" if not night else "#0a141c", .35, .38, .35, grain=1, amount=.30, painted=True),
                                                   "rehaut": kind("#131d2a" if not night else "#0a1118", .2, .34, .4, painted=True), "date": kind("#0b111a", 0, .5, painted=True), "lume": kind(theme["ring_ink"], 0, .6, more="m.shine=m.colour*.55;"), "limit": kind(theme["limit"], 0, .6, more="" if night else "m.shine=m.colour*.34;")}, 1.0 if night else 0)
        s.board("hide", "cells(q*.15)*-1.7-noise(q*.5)*.4-cloud(q*.012)*3.")
        ink, sub_ink = theme["ink"], theme["sub_ink"]
        lit_ = dict(shines=night)
        s.seam((12, 12, width - 24, height - 24), 30)
        def crown(x, y, r, turned, wide, grooves):
            a = f"turn({turned:.1f})*(q-{v2(x, y)})"
            for low, high, thick, notch in ((1.05, 1.125, .55, 0), (1.115, 1.215, 1, .035)):
                s.code.append(f"{{ vec2 e={a}; float l=length(vec2(e.y,p.z-4.)),b=atan(p.z-4.,e.y); vec2 w=vec2(l-{r * wide * thick:.2f}+{r * wide * notch:.2f}*cos(b*{grooves}.)+1.5,abs(e.x-{r * (low + high) / 2:.2f})-{r * (high - low) / 2 - 1.5:.2f}); h=U(h,vec2((min(max(w.x,w.y),0.)+length(max(w,0.))-1.5)*.7,{s.of('chrome')}.)); }}")
        def watch(place, face="sunray", crowned=True, buttons=False):
            (x, y), r = place
            s.gauge(x, y, r, "chrome", "black", 0, 0, 12, lip="chrome")
            s.ring(x, y, r * 1.025, r * 1.095, -30, r * .055 + 5, "satin", r * .02 + 2)
            s.ring(x, y, r * 1.0, r * 1.03, -30, r * .055 + 6, "chrome", 2)
            if face:
                s.disc(x, y, r * .975, -24, -7, face, .3)
            if crowned:
                crown(x, y, r, 0, .088, 36)
            if buttons:
                for turned in (31, -31):
                    crown(x, y, r, turned, .056, 1)
        def marker(middle, inner, outer, wide, turned, high):
            put = lambda across, out: (lambda p_, a_: (p_[0] + across * math.cos(math.radians(a_)), p_[1] + across * math.sin(math.radians(a_))))(point(middle, out, turned), turned)
            s.poly([put(-wide, inner), put(-wide, outer), put(wide, outer), put(wide, inner)], -20, high, "chrome", .2, wide * .42)
            if night:
                thin, short = wide * .62, wide * .5
                s.poly([put(*corner) for corner in ((-thin, inner + short), (-thin, outer - short), (thin, outer - short), (thin, inner + short))], -20, high + 1.2, "lume", .2, 1)
        def notch(middle, inner, outer, wide, turned, high, dials):
            """A marker that ends before the small dials, or none where they leave no room."""
            covered = lambda reach: any(math.dist(point(middle, reach, turned), at) < size * 1.05 + wide + 3 for at, size in dials)
            while inner < outer and covered(inner):
                inner += .5
            if outer - inner > 3 * wide:
                marker(middle, inner, outer, wide, turned, high)
        def sub(place):
            (x, y), r = place
            s.ring(x, y, r * .985, r * 1.05, -20, -3, "chrome", 1.4)
            s.disc(x, y, r, -20, -6.2, "sub", .3)
            s.parts.append((f"small dial at {x},{y}", "circle", (x, y, r * 1.05)))
        (main, r), speed_at = (WATCH, SPEED_DIAL) if full else (PANEL_WATCH, PANEL_SPEED)
        power, outside = (POWER_DIAL, OUTSIDE_DIAL) if full else (PANEL_POWER, PANEL_OUTSIDE)
        watch((main, r), None, True, full)
        with s.near(*main, r):
            s.ring(*main, r * .80, r * .98, -24, -3, "rehaut", .5)
            s.ring(*main, r * .79, r * .812, -24, -1, "chrome", 1.5)
            s.disc(*main, r * .80, -24, -8, "sunray", .3)
            for v in range(0, 241, 20):
                notch(main, r * .683, r * .775, r * .017, on_speed(v), -3, (power, outside, speed_at))
        scale = ticks(main, r * .965, r * .940, [on_speed(v) for v in range(0, 241, 2)], 1, theme["ring_ink"]) + ticks(main, r * .965, r * .918, [on_speed(v) for v in range(0, 241, 10)], 2, theme["ring_ink"])
        s.print(scale + "".join(number_on(v, point(main, r * .858, on_speed(v)), r * .080, theme["ring_ink"], on_speed(v) + 180 * self.upside_down(v)) for v in range(0, 241, 20)), **lit_)
        for place in (power, outside, speed_at):
            sub(place)
        def flat(drawn):
            return drawn[drawn.index("<path"):] if "<path" in drawn else drawn
        (px, py), pr = power
        steps, large = 16 if full else 8, full
        s.print(ticks((px, py), pr * .94, pr * .85, [along(POWER, i / steps) for i in range(steps + 1)], 1.2, sub_ink) + ticks((px, py), pr * .94, pr * .79, [along(POWER, i / 4) for i in range(5)], 2.4, sub_ink) + ("".join(number_on(n_, point((px, py), pr * .62, along(POWER, i / 4)), pr * (.19 if large else .22), sub_ink) for i, n_ in enumerate(("80", "20", "0", "20", "80") if large else ("80", "", "0", "", "80")))) + title("POWER", (px, py + pr * .46), pr * .125 if large else 7, sub_ink, 1), **lit_)
        dull = theme | {"shines": False}
        mild = [(*FREEZING, ICE)]
        reserve = [(0, .15, "#d8232e"), (.15, 1, theme["spring"])]
        s.print(quarter_scale(outside, OUTSIDE, mild, ("-20", "", "", "40"), sub_ink, dull) + title("OUTSIDE \u00b0C", (outside[0][0], outside[0][1] + outside[1] * .46), 8 if full else 6.5, sub_ink, .5), **lit_)
        clock, battery = (CLOCK, RESERVE) if full else (PANEL_CLOCK, PANEL_RESERVE)
        for place in (clock, battery):
            watch(place)
        (c, cr) = clock
        with s.near(*c, cr):
            for hour in range(1, 12):
                if hour != 6 or not full:
                    notch(c, cr * (.66 if hour % 3 == 0 else .71), cr * .89, cr * .028, hour * 30, -2, (DISTANCE_DIAL,) if full else ())
            for side in (-1, 1):
                marker((c[0] + side * cr * .046, c[1]), cr * .69, cr * .89, cr * .028, 0, -2)
        s.print(ticks(c, cr * .95, cr * .915, range(0, 360, 6), max(.8, cr * .008), ink), **lit_)
        s.print(quarter_scale(battery, BATTERY, reserve, ("", "25", "50", "75", "") if full else (), ink, dull) + ("".join(number_on(n_, (1350 + side * 126, 396), 20, ink) for n_, side in (("0", -1), ("100", 1))) if full else ""), **lit_)
        names = (("TOTAL KM", (250, 229), 10.5, ink), ("TRIP KM", (250, 279), 10.5, ink), ("BATTERY %", (1350, 268), 10.5, ink)) if full else (("TRIP KM", (288, 118), 10.5, ink), ("KM", (124, 458), 7.5, ink), ("BATTERY %", (100, 501), 7, ink))
        s.print("".join(title(*n_, 1) for n_ in names), **lit_)
        if full:
            for place in (DISTANCE_DIAL, DOORS_DIAL):
                sub(place)
        else:
            for place in (PANEL_DISTANCE, PANEL_DOORS):
                watch(place, "sub", False)
        for name in ("Odometer", "TripCounter", "Battery", "RangeCounter")[:3 if full else 4]:
            if name in layout.counters:
                x, y, w, h = layout.counters[name][1]
                s.slot((x - 4, y + 1, w + 8, h - 2), "chrome", 3, -2, 3, "date", 5)
                s.print(rect(x - 6, y - 1, w + 12, h + 2, fill="#0b111a"))
                s.glow += rect(x - 6, y - 1, w + 12, h + 2, fill="#000") if night else ""
        a, top, step, tall = layout.gears
        for left in (a, width - a - 4 * step)[:1 + full]:
            s.slot((left, top, 4 * step, tall), "chrome", 4, 4, 4, "date", 5)
            s.print(rect(left - 3, top - 3, 4 * step + 6, tall + 6, fill="#0b111a"))
            s.glow += rect(left - 3, top - 3, 4 * step + 6, tall + 6, fill="#000") if night else ""
        if full:
            s.print(title("RANGE", (1116, 56), 10.5, sub_ink, .8) + title("KM", (1240, 56), 10.5, sub_ink, 1), **lit_)
        x, y, w, h = layout.limit
        s.box(x + 1.5, y + 1.5, w - 3, h - 3, -20, 1, "satin", h * .15, 2)
        band = h * .23
        s.slot((x + w * .09, y + band, w * .82, h - 2 * band), "chrome", 1.5, 4, 3, "limit", 1.4)
        for places, r_ in layout.lamp_groups():
            for at in places.values():
                s.well(*at, r_ - 1, "chrome", 5, 4)
                s.print(circle(*at, r_, fill="#0b0c0e"))
        return s

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#4d5257"}, on)

    def limit(self, width, height, theme, known):
        band, colour = height * .23, "#16202c"
        return title("MAX", (0, 2.5 - (height - band) / 2), band * .62, "#c3141c" if known else colour, 1.2) + title("KM/H", (0, (height - band) / 2 - 2), band * .54, colour, .8)

    def roundness(self, width, height):
        return ""

    def gear(self, letter, width, height, theme, chosen):
        drawn = type_(letter, (0, 1.5), round(height * .72), "#ff4a3a" if chosen else theme["sub_ink"], 600, 85, extra="" if chosen else 'opacity=".45"')
        return shining(drawn) if chosen else drawn

    def hands(self, layout, theme):
        light, full, night = self.light(theme), layout.name == "full", theme["shines"]
        def one(name, length, wide, hub, colour=None, tail=.22, tip=.3):
            return hand(f"watch-{layout.name}-{name}-{night}", length, wide, hub, light, colour, "chrome", .9 if night and colour else None, tail, tip)
        small = lambda r: one(f"small{r}", r * .80, r * .075, r * .085, theme["sub_hand"])
        steel = "#a8fff2" if night else None
        if full:
            return {"SpeedNeedle": one("speed", 236, 11, 17, theme["needle"], .24), "PowerNeedle": small(70), "TemperatureNeedle": small(70), "BatteryNeedle": one("battery", 160, 9, 13, theme["needle"], .22), "HourHand": one("hour", 101, 17, 11, steel, .12, .35), "MinuteHand": one("minute", 155, 13, 11, steel, .12, .3)}
        return {"SpeedNeedle": one("speed", 155, 8, 12, theme["needle"], .24), "PowerNeedle": small(52), "TemperatureNeedle": small(52), "BatteryNeedle": one("battery", 55, 5, 7, theme["needle"], .22), "HourHand": one("hour", 37, 7, 5, steel, .12, .4), "MinuteHand": one("minute", 57, 6, 5, steel, .12, .35)}

    def scale_number(self, text, at, size, colour):
        return number_on(text, at, size, colour, 180 * self.upside_down(text))

    def upside_down(self, speed):
        return abs(on_speed(speed)) >= 100

    def warned_wheel(self, width, height, count, colour):
        """The wheels have no frame on the small dial, so what lies behind a number that warns must look like the dial."""
        return rect(0, 0, width, height * count, fill="url(#behind)")

    def bars(self, layout, theme):
        full = layout.name == "full"
        (main, r), (power, pr) = (WATCH, POWER_DIAL) if full else (PANEL_WATCH, PANEL_POWER)
        return {"LimitLine": self.red_scale(Dial(main, r, SPEEDS, 48, SPEED, r * .080, .858, turned=True), (.965, .940), .918, (1.6, 2.4), theme["hot"], band=(.975, r * .016))}

    def scene(self, theme):
        found, light, name = self.scene_of_chronograph(theme), self.light(theme), "Night" if theme["shines"] else "Day"
        pressed = medal(f"silver-{name}", light, "steel", "black", path(BODY, fill="#fff", transform=f"scale({CAR_SCALE})") + "".join(placed(circle(*at, 15, fill="#777"), 0, 0, CAR_SCALE, 0) for at in WINDOWS.values()))
        tracks = minute_track(((0, 0), 100), theme)
        windows = placed("".join(circle(*at, 13.4, fill="#05080d") + circle(*at, 13.4, fill="none", stroke="#c9cdd1" if not theme["shines"] else "#4a5056", stroke_width=1.8) for at in WINDOWS.values()), 0, 0, CAR_SCALE, 0)
        return Scene(self.shapes(theme), found.behind, pressed + windows + tracks, found.doors, hand=found.hand, hand_rests_at=found.hand_rests_at)


if __name__ == "__main__":
    Chronograph().main(*sys.argv[1:])
