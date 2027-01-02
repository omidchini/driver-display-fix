"""The bullet train with real light: a glossy cream shell, a soft blue-grey hood, dark screens, and white gauges in chrome."""
import math
import sys
from assembly import FULL, PANEL, Wheels
from bench import FREEZING, bent
from drawing import SHADOW, circle, icon, kilowatts_at, light, linear, path, radial, rect, SPEED_COLUMNS, share_at, shining, speed_columns, speeds_written, ticks, type_
from drawn_look import Bars, DrawnLook, LAMP_COLOURS, Layout, moved, two_rows
from forge import Forge, Real, SHADE, brighter, hand, kind, shown, v2
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point

WHEELS = Wheels("bullet", {"speed": (76, 120), "panel_speed": (52, 82), "limit": (34, 54), "row": (24, 38), "range": (34, 54), "small": (17, 27), "panel": (20, 32), "panel_limit": (25, 40)},
                {"Speed": dict.fromkeys(range(3), "speed"), "SpeedLimit": dict.fromkeys(range(3), "sign"), "Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)}, fades=True)
P_POWER, P_BATTERY = ((80, 440), 59), ((496, 440), 59)
POWER = BATTERY = 105
NIGHT = brighter(dict(light1="-.45,-.72,.64", size1=".40,.10", colour1=".62,.62,.70", light2=".94,-.05,.55", size2=".08,.5", colour2=".40,.45,.62", room=".010,.011,.014", ceiling=".040,.043,.055", eye="900."), 3.0)
DAY = dict(light1="-.45,-.72,.64", size1=".55,.18", colour1="5.2,5.2,5.1", light2=".94,-.05,.55", size2=".10,.6", colour2="2.4,2.6,2.9", room=".055,.057,.060", ceiling=".66,.68,.70", eye="900.")
EXTRA = {"plastic": kind("#3b3e42", 0, .36, .22, painted=True, more="m.rough+=.18*noise(p.xy*.5); m.colour*=.85+.35*cloud(p.xy*.05);"), "brushed plate": kind("#dcdedf", 1, .34, grain=3, amount=.34, painted=True, more="float w=noise(p.xy*vec2(.02,2.1)); m.colour*=.80+.38*w;")}
SOFT = "float w=cloud(p.xy*.35); m.colour*=.90+.2*cloud(p.xy*.015); m.rough+=.1*w;"


def words(text, at, size, colour, spacing=1.0, weight=600, anchor="middle", stretch=100):
    return type_(text, at, size, colour, weight, stretch, spacing, anchor=anchor)


POWER_AT, CLOCK_AT, BATTERY_AT, OUTSIDE_AT = ((190, 146), 84), ((368, 146), 60), ((1410, 146), 84), ((1232, 146), 60)


def lit(content, theme):
    return shining(content) if theme["shines"] else content


def scale(dial, reach, lowest, highest, small, large, ink, theme, size, digits=words, red_from=None, sign=abs, outer=.92, numbers=.68, thick=1.0):
    """Lines and numbers of a round scale."""
    middle, radius = dial
    on = lambda value: -reach + 2 * reach * (value - lowest) / (highest - lowest)
    colour = lambda value: theme["red"] if red_from is not None and value > red_from else ink
    every = lambda step: range(lowest, highest + 1, step)
    drawn = ticks(middle, radius * outer, radius * (outer - .055), [on(value) for value in every(small)], max(1, radius * .0075 * thick), ink) + ticks(middle, radius * outer, radius * (outer - .10), [on(value) for value in every(large)], max(1.6, radius * .018 * thick), ink)
    return lit(drawn + "".join(digits(sign(value), point(middle, radius * numbers, on(value)), radius * size, colour(value), 0, 700) for value in every(large)), theme)


OUTSIDE = 115
PLATE, BUTTON, SWITCH_AT, SWITCH, SWITCH_REACH, MOST = (100, 72), (56, 58), (0, 10), 45, 105, 7
step_at = lambda step: -SWITCH_REACH + 2 * SWITCH_REACH * (step - 1) / (MOST - 1)
BUTTONS = {name: ((at % 3 - 1) * 63, -34 + at // 3 * 68) for at, name in enumerate(("left_front", "hood", "right_front", "left_back", "trunk", "right_back"))}
BUTTON_SIGNS = dict(zip(BUTTONS, ("FL", "F", "FR", "RL", "T", "RR")))
button_sign = lambda name, colour, k=1, at=(0, 0): words(BUTTON_SIGNS[name], (at[0] + BUTTONS[name][0] * k, at[1] + BUTTONS[name][1] * k), 26 * k, colour, 0, 800)
# Where the scale begins, how low it stands, how long it is, and how high its first and its last bar are.
FULL_CURVE, PANEL_CURVE = (478, 346, 643, 14, 250), (70, 330, 437, 10, 150)


def curve_at(curve, share):
    return curve[3] + (curve[4] - curve[3]) * share ** 1.75


ROOM = 6


def bar_box(curve, number):
    left, bottom, long, _, _ = curve
    step, tall = long / SPEED_COLUMNS, round(curve_at(curve, (number + 1) / SPEED_COLUMNS))
    return round(left + number * step) - ROOM, bottom - tall - ROOM, round(step * .74) + 2 * ROOM, tall + 2 * ROOM


def bar(curve, number, theme):
    _, _, width, height = bar_box(curve, number)
    return rect(ROOM, ROOM, width - 2 * ROOM, height - 2 * ROOM, fill=theme["green"], opacity=.55, rx=1) + rect(ROOM, ROOM, width - 2 * ROOM, 6, fill=theme["amber"], rx=1)


def dashes(curve, first, last, colour, wide=2.4):
    """The line above the bars, between two shares of the scale. Its dashes stand where they always stand."""
    start, bottom, long, _, _ = curve
    found, step = "", 14 / long
    for number in range(math.floor(first / step), math.ceil(last / step)):
        a, b = max(first, number * step), min(last, (number + 9 / 14) * step)
        if b > a:
            found += "M" + "L".join(f"{start + long * share:.1f} {bottom - curve_at(curve, share) - 14:.1f}" for share in (a, (a + b) / 2, b))
    return path(found, fill="none", stroke=colour, stroke_width=wide)


def too_fast_from(curve, value, theme):
    """From here on the car is too fast, so the line turns red."""
    first, last = share_at(value), 1 if value == max(LIMIT_LINES) else share_at(value + 5)
    start, bottom, long, _, _ = curve
    left, right = math.floor(start + long * first) - ROOM, math.ceil(start + long * last) + ROOM
    top, foot = (math.floor(bottom - curve_at(curve, share) - 14) for share in (last, first))
    return (left, top - ROOM, right - left, foot - top + 2 * ROOM), shining(moved(dashes(curve, first, last, theme["red"], 5), (-left, ROOM - top)))


THEMES = {
    "Day": dict(shell=("#fdfbf2", "#d9d4c0"), hood=("#7f97ac", "#4a6076"), face=("#23272b", "#0e1012"), screen=("#0c1014", "#050708"), stripe="#1c4f9c", white=("#ffffff", "#dfe2e2"), ink="#ffffff", dark="#16181a", quiet="#9fb0bd", red="#ff4a36", amber="#ffab2e", green="#7df08c", cyan="#6fd0ff", grid="#2c4a3a", bolt=("#dfe6ec", "#5d6b78"), sky=("#9cc9e6", "#e4eff4"), ground="#5d6a4c", ahead="#ffab2e", window_ink="#ffd08a", tenth="#ffffff", sign_ink="#ff6a55", speed_ink="#ffffff", label="#33475a", glass=".25", shines=False, off="#2a2f33", mark="#8b9296", dim=.13),
    "Night": dict(shell=("#5a5648", "#24221b"), hood=("#2f3d4a", "#121920"), face=("#14171a", "#060708"), screen=("#070a0c", "#020304"), stripe="#143a75", white=("#ffeec8", "#c99a58"), ink="#ffe6bd", dark="#1a1006", quiet="#6b7a86", red="#ff4a36", amber="#ff9a1e", green="#5fd26e", cyan="#55b0e0", grid="#1b2f24", bolt=("#4a5661", "#12181d"), sky=("#0b1326", "#25304a"), ground="#10130f", ahead="#ff9a1e", window_ink="#ffbe6a", tenth="#ffe6bd", sign_ink="#ff6a55", speed_ink="#ffe6bd", label="#93a3b0", glass=".08", shines=True, off="#15181a", mark="#59636b", dim=.13),
}


class Bullet(Real, DrawnLook):
    fonts = {"Saira": "saira.ttf"}
    room_for_light, limit_to_the_end = 7, True
    front, quiet, mark = "#20262c", "#3c444c", "#0b57c2"
    behind_chosen, tile_view = "#ffffffc0", (430, 110, 560)
    metal = ("#f4f5f6", "#8d9196", "#d6d9dc", "#6a6e73")

    def common(self, theme, *more):
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        return "<defs>" + linear("metal", *theme.get("metal", self.metal), to="x2='.7' y2='1'") + radial("bolt", (0, theme["bolt"][0], 1), (1, theme["bolt"][1], 1), at="cx='.35' cy='.3' r='.8'") + linear("outside", *theme["sky"]) + radial("well", (0, "#23282c", 1), (1, "#0a0c0d", 1)) + light("weak", 2.6) + SHADOW + glass + "".join(more) + "</defs>"

    def number(self, sign, width, height, theme, face):
        colour = {"tenth": theme["tenth"], "sign": theme["sign_ink"], "speed": theme["speed_ink"]}.get(face, theme["window_ink"])
        return words("\u2212" if sign == "-" else sign, (0, height * .035), height * .92, colour, 0, 650, stretch=86)

    def key(self, name, radius, on, off, mark, ink="#0a0c0d", square=True):
        colour = LAMP_COLOURS[name]
        shape = (lambda size, fill, **more: rect(-size, -size * .88, 2 * size, 1.76 * size, fill=fill, rx=size * .2, **more)) if square else (lambda size, fill, **more: circle(0, 0, size, fill=fill, **more))
        face = shape(radius * .92, colour if on else off)
        drawn = shape(radius + 3, "#000", opacity=.85) + (shining(face) if on else face) + shape(radius * .92, "none", stroke="#fff", stroke_opacity=.35 if on else .16, stroke_width=1.2)
        return drawn + icon(name, (0, 0), radius * 1.15, ("#fff" if name in ("brake", "belt") else ink) if on else mark)
    name, title, themes, wheels = "bullet", "BULLET TRAIN", THEMES, WHEELS

    def shapes(self, theme):
        return self.common(theme, linear("shell", *theme["shell"]), linear("hood", *theme["hood"]), linear("face", *theme["face"]), linear("screen", *theme["screen"]), radial("white", (0, theme["white"][0], 1), (.6, theme["white"][0], 1), (1, theme["white"][1], 1))) + SHADE

    def bars(self, layout, theme):
        curve, power = (FULL_CURVE, POWER_AT) if layout.name == "full" else (PANEL_CURVE, P_POWER)
        return {"SpeedBar": Bars([number is not None and (bar_box(curve, number), f"SpeedBar_{number}") for number in speed_columns(48)], {f"SpeedBar_{number}": shining(bar(curve, number, theme)) for number in range(SPEED_COLUMNS)}),
                "LimitLine": Bars([(too_fast_from(curve, value, theme)[0], f"LimitLine_{value}") for value in LIMIT_LINES], {f"LimitLine_{value}": too_fast_from(curve, value, theme)[1] for value in LIMIT_LINES})}

    def limit(self, width, height, theme, known):
        half, up = width / 2 - 2, height / 2 - 2
        return rect(-half, -up, 2 * half, 2 * up, fill="#140504", rx=5, stroke=theme["red"] if known else "#4a5055", stroke_width=3)
    full = Layout('full', FULL,
                  counters=WHEELS.places(Speed=((640, 138), 'speed'), SpeedLimit=((844, 156), 'limit'), PowerCounter=((189.5, 195.5), 'small'), Battery=((1409.5, 195.5), 'small'), Odometer=((290, 318), 'row'), TripCounter=((1243, 318), 'row'), RangeCounter=((1410, 312), 'range')),
                  lamps={'low': (228, 498), 'side': (282, 498), 'high': (336, 498), 'fog': (390, 498), 'hold': (1210, 498), 'wheel': (1264, 498), 'belt': (1318, 498), 'brake': (1372, 498)},
                  lamp_radius=20,
                  warnings={'snow': (444, 498), 'battery': (498, 498), 'cup': (1102, 498), 'tire': (1156, 498)}, warning_radius=20,
                  turns={'left': (590, 498), 'right': (1010, 498)},
                  turn_radius=27,
                  limit=(780, 118, 128, 76),
                  gears=(672, 472, 64, 52),
                  window=((1500, 498), 68),
                  doors=(100, 498),
                  needles={'PowerNeedle': ((190, 146), -105), 'BatteryNeedle': ((1410, 146), -105), 'TemperatureNeedle': ((1232, 146), -115), 'HourHand': ((368, 146), 0), 'MinuteHand': ((368, 146), 0)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 96), "panel_speed"), SpeedLimit=((288, 176), "panel_limit"), PowerCounter=((80, 474), "small"), Battery=((496, 474), "small"), TripCounter=((288, 462), "panel"), Outside=((80, 549), "panel"), RangeCounter=((496, 549), "panel")),
                   two_rows(288, 512, 46, 46), 16, {"left": (170, 412), "right": (406, 412)}, 18, (241, 149, 94, 54), (208, 392, 40, 38), ((526, 38), 45), (50, 38), {"PowerNeedle": (P_POWER[0], -POWER), "BatteryNeedle": (P_BATTERY[0], -BATTERY)},
                   warnings={"snow": (173, 512), "battery": (173, 558), "cup": (403, 512), "tire": (403, 558)}, warning_radius=16)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        inner = "max(box(q-vec2(800.,378.),vec2(752.,344.),122.),q.y-392.)" if full else "max(box(q-vec2(288.,406.),vec2(266.,384.),265.9),q.y-354.)"
        s = Forge(layout.size, self.light(theme), {"shell": kind("#ece6d4", 0, .18, .85, painted=True, more=("{ vec2 q=p.xy; if(%s<0.){ m.colour=vec3(.0075,.0085,.0095); m.coat=.12; m.rough=.46; } }" % inner) if full else ""), "hood": kind("#5f7a92", 0, .62, .12, more=SOFT), "face": kind("#15181a", 0, .50, .1, painted=True), "pane": kind("#040608", 0, .05, .9), "key": kind("#24282b", 0, .30, .5)} | EXTRA, .85 if night else 0)
        s.board("shell")
        s.print(rect(0, 548, 1600, 22, fill=theme["stripe"]) + rect(0, 576, 1600, 6, fill=theme["stripe"]) if full else rect(0, 574, 576, 13, fill=theme["stripe"]) + rect(0, 591, 576, 4, fill=theme["stripe"]))
        outer = "max(box(q-vec2(800.,378.),vec2(786.,370.),150.),q.y-436.)" if full else "max(box(q-vec2(288.,406.),vec2(282.,400.),281.9),q.y-372.)"
        s.add(f"ext(max({outer},-({inner})),p.z,-20.,{20 if full else 12:.1f},{11 if full else 6:.1f})", "hood")
        s.add(f"ext(abs({inner})-{2.4 if full else 1.6:.1f},p.z,-20.,{15 if full else 9:.1f},1.)", "chrome")
        if not full:
            s.add(f"ext({inner},p.z,-20.,2.,1.)", "pane")
        s.parts.append(("hood", "box", (14, 8, 1572, 428)) if full else ("hood", "box", (6, 200, 564, 172)))
        lit = dict(shines=night)
        def white(dial, name="", scales=""):
            (x, y), r = dial
            s.gauge(x, y, r, "chrome", "white dial", 0, 0, 7, lip="chrome")
            s.print(circle(x, y, r * .985, fill="#efece2" if not night else "#c9b48c") + (words(name, (x, y + r * .30), r * .125, "#16181a", .5, 700) if name else "") + scales, **lit)
        plain = theme | {"shines": False, "dark": "#16181a"}
        low = lambda dial, reach, part, colour: bent(dial[0], dial[1] * .93, *(reach * (2 * share - 1) for share in part), dial[1] * .07, colour)
        if full:
            s.slot((444, 46, 712, 330), "dark steel", 5, 3, 14, "pane", 7)
            white(POWER_AT, "POWER", scale(POWER_AT, POWER, -80, 80, 10, 40, "#16181a", plain, .18, sign=kilowatts_at, numbers=.62))
            white(BATTERY_AT, "BATTERY", scale(BATTERY_AT, BATTERY, 0, 100, 10, 50, "#16181a", plain, .18, numbers=.62) + low(BATTERY_AT, BATTERY, (0, .15), "#d3261a"))
            white(CLOCK_AT, "", ticks(CLOCK_AT[0], CLOCK_AT[1] * .92, CLOCK_AT[1] * .84, range(0, 360, 6), 1, "#16181a") + ticks(CLOCK_AT[0], CLOCK_AT[1] * .92, CLOCK_AT[1] * .76, range(0, 360, 30), 2.6, "#16181a") + "".join(words(h, point(CLOCK_AT[0], CLOCK_AT[1] * .58, h * 30), 14, "#16181a", 0, 700) for h in (12, 3, 6, 9)))
            white(OUTSIDE_AT, "\u00b0C", scale(OUTSIDE_AT, OUTSIDE, -20, 40, 5, 20, "#16181a", plain, .22, sign=lambda v: f"\u2212{-v}" if v < 0 else v, numbers=.62) + low(OUTSIDE_AT, OUTSIDE, FREEZING, "#2f8fd0"))
        else:
            white(P_POWER, "", scale(P_POWER, POWER, -80, 80, 10, 40, "#16181a", plain, .20, sign=kilowatts_at, numbers=.64))
            white(P_BATTERY, "", scale(P_BATTERY, BATTERY, 0, 100, 10, 50, "#16181a", plain, .20, numbers=.64) + low(P_BATTERY, BATTERY, (0, .15), "#d3261a"))
        titles = {"Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "RangeCounter": "RANGE KM", "Outside": "OUTSIDE \u00b0C"}
        for name, title in titles.items():
            if name not in layout.counters:
                continue
            x, y, w, h = layout.counters[name][1]
            s.slot((x - 7, y - 4, w + 14, h + 8), "steel", 3.5, 4 if not full else 2, 4, "black", 7)
            if full or name != "TripCounter":
                s.print(words(title, (x + w / 2, y - 18 if full else y - 13), 12 if full else 10, theme["quiet"] if full else ("#33475a" if not night else "#93a3b0"), .8), **lit)
        if not full:
            s.print(words("POWER", (80, 452), 7, "#16181a", .2, 700) + words("BATTERY", (496, 452), 7, "#16181a", .2, 700), **lit)
        for name in ("PowerCounter", "Battery"):
            x, y, w, h = layout.counters[name][1]
            s.slot((x - 3, y - 1, w + 6, h + 2), "steel", 2, -2, 3, "black", 4)
        a, top, step, tall = layout.gears
        s.slot((a - 4, top - 3, 4 * step + 8, tall + 6), "chrome", 4 if full else 3, 5, 6, "black", 9)
        for at in range(4):
            s.box(a + at * step + 2, top, step - 4, tall, -8, 5, "key", 5, 3)
        k = layout.window[1] / 100
        for (x, y), inside in ((layout.doors, "black dial"), (layout.window[0], "brushed plate")):
            s.slot((x - PLATE[0] * k, y - PLATE[1] * k, 2 * PLATE[0] * k, 2 * PLATE[1] * k), "chrome", 5 if full else 3.5, 6, 8 if full else 6, inside, 9 if inside == "black dial" else 6)
        x, y = layout.doors
        for a, b in BUTTONS.values():
            s.box(x + (a - BUTTON[0] / 2) * k, y + (b - BUTTON[1] / 2) * k, BUTTON[0] * k, BUTTON[1] * k, -8, 5, "push button", 5 * k + 1, 2.4)
        s.print("".join(button_sign(name, "#23282b" if not night else "#ffe9c2", k, layout.doors) for name in BUTTONS), **lit)
        x, y = layout.window[0]
        middle = x + SWITCH_AT[0] * k, y + SWITCH_AT[1] * k
        ink, near = ("#14181a", "#a3180c") if not night else ("#ffe9c2", "#ff5a40")
        s.print("".join(words(step, point(middle, 63 * k, step_at(step)), 20 * k, near if step <= 2 else ink, 0, 800) for step in range(1, MOST + 1))
                + words("NEAR", (x - 66 * k, y + 56 * k), 15 * k, ink, .3, 800) + words("FAR", (x + 68 * k, y + 56 * k), 15 * k, ink, .3, 800), **lit)
        s.disc(*middle, (SWITCH - 1) * k, -9, 9 * k, "plastic", 2)
        for (x, y) in (layout.lamps | layout.warnings).values():
            s.well(x, y, layout.lamp_radius - 1, "chrome", 6, 4 if full else 2.6)
        for (x, y) in layout.turns.values():
            s.well(x, y, layout.turn_radius - 1, "chrome", 6, 4.5 if full else 3)
        s.print("".join(circle(*at, r + 1, fill="#0b0c0d") for places, r in layout.lamp_groups() for at in places.values()))
        for x, y in (((182, 562), (1418, 562), (520, 562), (1080, 562)) if full else ((288, 590),)):
            pass
        for x, y in (((189, 470), (541, 470), (1059, 470), (1411, 470)) if full else ((14, 500), (562, 500))):
            s.disc(x, y, 6.5 if full else 4.5, -4, .8, "steel", 1)
            s.screw(x, y, 4.6 if full else 3.2, .8, "steel", (x * 7) % 180)
        return s

    def switch(self, theme, step):
        """The turning switch as on control desks: a round plastic base and a bar to grip, whose pointed end and white mark show the step."""
        size, k = 2 * SWITCH + 4, 2
        s = Forge((size * k, size * k), self.light(theme) | {"soft": "true"}, EXTRA, .5 if theme["shines"] else 0, 1.8 if theme["shines"] else 1.25)
        middle, turned = (size, size), step_at(step)
        rubbed = "+noise(p.xy*.8)*.22"
        s.add(f"ext(disc(q-{v2(*middle)},{SWITCH * k:.1f}),p.z,-4.,22.,6.){rubbed}", "plastic")
        s.add(f"ext(ring(q-{v2(*middle)},{(SWITCH - 9) * k:.1f},{(SWITCH - 7) * k:.1f}),p.z,18.,23.4,.8)", "plastic")
        corner = lambda x, y: tuple(m + k * v for m, v in zip(middle, (x * math.cos(math.radians(turned)) - y * math.sin(math.radians(turned)), x * math.sin(math.radians(turned)) + y * math.cos(math.radians(turned)))))
        bar = [corner(*at) for at in ((-11, 41), (-11, -24), (0, -43), (11, -24), (11, 41))]
        s.add(f"ext({s.inside(bar, 4)},p.z,10.,58.,9.){rubbed}", "plastic")
        a, b, c = corner(0, -37), corner(6, -24), corner(-6, -24)
        s.print(path(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{c[0]:.1f} {c[1]:.1f}Z", fill="#f2efe6"), shines=theme["shines"])
        half = SWITCH + 2
        return shown(s.picture(f"bullet-switch-{step}", 110, cut=True), SWITCH_AT[0] - half, SWITCH_AT[1] - half, size, size)

    def background(self, theme, layout):
        full = layout.name == "full"
        curve = FULL_CURVE if full else PANEL_CURVE
        start, bottom, long, _, _ = curve
        end, drawn = start + long, super().background(theme, layout)
        for value in speeds_written(20 if full else 40):
            x = start + long * share_at(value)
            drawn += path(f"M{x:.1f} {bottom + 2}V{bottom - curve_at(curve, max(.01, share_at(value))) - 4:.1f}", stroke=theme["grid"], stroke_width=1) + (words(value, (x, bottom + (13 if full else 12)), 14 if full else 10, theme["ink"], 0))
        drawn += path(f"M{start - 6} {bottom + 2}H{end + 6}", stroke=theme["quiet"], stroke_width=1.5)
        drawn += shining(dashes(curve, 0, 1, theme["amber"]))
        drawn += "".join(f'<g opacity="{theme["dim"]}">{moved(bar(curve, number, theme), bar_box(curve, number)[:2])}</g>' for number in range(SPEED_COLUMNS))
        return drawn + words("KM/H", (556, 66) if full else (288, 44), 13 if full else 10, theme["quiet"], 2)

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#5b6468"}, on)

    def gear(self, letter, width, height, theme, chosen):
        lit = shining(rect(5 - width / 2, 3 - height / 2, width - 10, height - 6, fill=theme["amber"], rx=5)) if chosen else ""
        return lit + words(letter, (0, 1), height * .62, "#141617" if chosen else "#c4cace", 0, 800)

    def hands(self, layout, theme):
        full, light = layout.name == "full", self.light(theme)
        one = lambda name, r, share, wide, hub, tail=.2: hand(f"bullet-{name}-{r}-{theme['shines']}", r * share, wide, hub, light, "#101213", "chrome", None, tail, .4)
        large, small = (POWER_AT if full else P_POWER)[1], CLOCK_AT[1]
        found = dict.fromkeys(("PowerNeedle", "BatteryNeedle"), one("large", large, .84, large * .085, large * .09))
        return found | ({"TemperatureNeedle": one("outside", small, .82, 5.4, 6), "HourHand": one("hour", small, .50, 6.4, 6), "MinuteHand": one("minute", small, .82, 5, 6)} if full else {})
    dials = "power -80 80 210 battery 0 100 210 temperature -20 40 230"

    def scene(self, theme):
        """Push buttons that light up red for an open door, and a turning switch that clicks to one of seven steps for the distance."""
        lit = lambda name, at: shining(rect(at[0] - BUTTON[0] / 2 + 2, at[1] - BUTTON[1] / 2 + 2, BUTTON[0] - 4, BUTTON[1] - 4, rx=7, fill="#ff3320")) + rect(at[0] - BUTTON[0] / 2 + 9, at[1] - BUTTON[1] / 2 + 9, BUTTON[0] - 18, BUTTON[1] - 18, rx=5, fill="#ff6a50", opacity=.35) + button_sign(name, "#ffffff")
        return Scene(self.shapes(theme), "", "", {name: lit(name, at) for name, at in BUTTONS.items()}, marks=[self.switch(theme, step) for step in range(1, MOST + 1)])


if __name__ == "__main__":
    Bullet().main(*sys.argv[1:])
