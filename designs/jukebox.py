"""The jukebox with real light: a body in the wood of the car, red-stained wood behind the neon, glass tubes in chrome, and cards behind glass."""
import sys
import math
from assembly import FULL, PANEL, Wheels
from bench import SPEEDS, Dial, RedScale
from door_windows import keys
from drawing import SHADOW, arc, circle, light, linear, path, radial, rect, shining, ticks, wedge, written
from drawn_look import Bars, Column, DrawnLook, Layout, doors
from forge import Forge, Real, SHADE, brighter, hand, kind, linear_colour, medal, shown, v2
from liquid import tube
from looks import COUNTERS
from round_window import Scene
from vintage_pictures import point

FLIPS = {name: {at: "flap_tenth" if name in ("Odometer", "TripCounter") and at == len(COUNTERS[name][1]) - 1 else "flap" for at in range(len(COUNTERS[name][1]))} for name in ("Speed", "Odometer", "TripCounter", "Clock", "Outside", "RangeCounter", "Battery", "PowerCounter", "SpeedLimit")}
WHEELS = Wheels("jukebox", {"speed": (50, 66), "panel_speed": (36, 48), "card": (28, 42), "clock": (34, 48), "limit": (28, 42), "small": (22, 32), "panel": (18, 26), "panel_limit": (23, 33)}, FLIPS,
                {"Clock": (2, "colon", .5), "Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)}, flaps=True)
NIGHT = brighter(dict(light1="-.45,-.72,.64", size1=".40,.10", colour1="2.7,1.8,1.15", light2=".94,-.05,.55", size2=".08,.5", colour2="1.2,1.1,1.4", room=".010,.008,.010", ceiling=".135,.092,.065", eye="900."), 5.0)
DAY = dict(light1="-.45,-.72,.64", size1=".55,.18", colour1="5.0,4.9,4.6", light2=".94,-.05,.55", size2=".10,.6", colour2="2.4,2.5,2.6", room=".050,.050,.050", ceiling=".60,.60,.58", eye="900.")


def neon_glow(colours, strong):
    """Light that changes its colour from the top down."""
    parts = [f"vec3({','.join(str(c) for c in linear_colour(colour))})" for colour in colours]
    return f"float y=clamp(p.y/600.,0.,1.)*3.; vec3 c=mix({parts[0]},{parts[1]},clamp(y,0.,1.)); c=mix(c,{parts[2]},clamp(y-1.,0.,1.)); c=mix(c,{parts[3]},clamp(y-2.,0.,1.)); m.shine=c*{strong}*(.75+.9*pow(max(n.z,0.),3.));"


FRONT = """if(BODY(p.xy)>0.){ m.colour=vec3(.235,.012,.014)*(.72+.5*cloud(p.xy*vec2(.03,.008))); m.rough=.40; m.coat=.12; }
else if(DOOR(p.xy)<0.){ vec2 b=p.xy*.011; vec2 w=vec2(cloud(b*1.7+3.),cloud(b*1.7+11.)); float v=cloud(b*1.5+w*2.6); float ring=.5+.5*sin(v*34.); float eye=smoothstep(.16,.0,cells(p.xy*.035+w*2.))*step(.62,cloud(p.xy*.012+20.)); m.colour=mix(vec3(.50,.215,.060),vec3(.21,.066,.017),clamp(ring*.62+eye*.5,0.,1.)); m.colour*=.82+.36*cloud(p.xy*.16); }
else { float r=p.x*.030+5.5*cloud(vec2(p.x*.0075,p.y*.0016)+4.)+1.2*cloud(vec2(p.x*.05,p.y*.005)); float ring=pow(.5+.5*sin(r*6.2831853),1.6); float fine=noise(vec2(p.x*1.25,p.y*.022)); float pore=smoothstep(.70,.95,noise(vec2(p.x*1.9,p.y*.045+9.))); m.colour=mix(vec3(.300,.108,.034),vec3(.085,.024,.008),clamp(ring*.66+fine*.30,0.,1.)); m.colour*=(1.-.42*pore)*(.80+.42*cloud(vec2(p.x*.012,p.y*.006)+13.)); }"""
PLEATS = "(BODY(q)>0.?-9.+9.*sqrt(max(.02,1.-pow(abs(fract((q.x-800.)/PITCH)-.5)*2.,2.)))+cells(q*.30)*.45:0.)"
SPEED, MOST_SPEED = (-104, 208), 240


def on_speed(value):
    return SPEED[0] + value * SPEED[1] / MOST_SPEED


SLAB, GEOMETRIC = "Rokkitt", "Josefin"


def slab(text, at, size, colour, spacing=0, extra=""):
    return written(text, at, size, colour, SLAB, 700, spacing, extra=extra)


def geometric(text, at, size, colour, spacing=0):
    """The capitals of this font stand high in their line."""
    return written(text, (at[0], at[1] + size * .09), size, colour, GEOMETRIC, 700, spacing)


def speed_dial(dial, theme):
    middle, radius = dial
    start, end = point(middle, radius, -112), point(middle, radius, 112)
    drawn = path(f"M{start[0]:.1f} {start[1]:.1f}A{radius} {radius} 0 1 1 {end[0]:.1f} {end[1]:.1f}Z", fill="url(#dial)", stroke="url(#chrome)", stroke_width=7, filter="url(#shadow)")
    drawn += "".join(wedge(middle, radius * .30, radius * .60, angle, angle + 6.5, "#fff", f'opacity="{theme["rays"]}"') for angle in range(-104, 104, 13))
    drawn += arc(middle, radius * .955, on_speed(0), on_speed(240), radius * .03, theme["edge"])
    drawn += ticks(middle, radius * .93, radius * .88, [on_speed(value) for value in range(0, 241, 5)], max(1.2, radius / 170), theme["ink"])
    drawn += ticks(middle, radius * .93, radius * .84, [on_speed(value) for value in range(0, 241, 20)], radius / 62, theme["ink"])
    return drawn + "".join(slab(value, point(middle, radius * .725, on_speed(value)), radius * .108, theme["ink"]) for value in range(0, 241, 20)) + geometric("KM/H", (middle[0], middle[1] - radius * .43), radius * .068, theme["ink"], 2.5)


def marks(place, names, side, theme):
    left, middle, half, width = place
    x, found = left - 12 if side < 0 else left + width + 12, ""
    for number in range(9):
        y, name = middle + half * (1 - number / 4), names.get(number, "")
        found += path(f"M{x} {y:.1f}h{side * (12 if name else 7)}", stroke=theme["writing"], stroke_width=2.6 if name else 1.4) + (geometric(name, (x + side * 30, y), 17, theme["writing"]) if name else "")
    return found


def arch(middle, radius, low=620):
    (x, y) = middle
    return f"M{x - radius} {low}V{y}A{radius} {radius} 0 0 1 {x + radius} {y}V{low}"


THEMES = {
    "Day": dict(body=("#b3262b", "#7c1015", "#4d070b"), chrome=("#ffffff", "#8f969c", "#f4f6f7", "#565c62", "#dfe3e6"), dial=("#fff6dc", "#ffe2a6"), ink="#4a1410", card="#fff8e6", card_ink="#2a1a16", tenth="#c3141c",
                tube=("#ff9a2e", "#ffc22e", "#f4d53a", "#6fd45a"), grill="#3a0a0c", needle="#c3141c", using=("#ffd34d", "#ff7a2b"), charging=("#7dffd0", "#19b98f"), key=("#fffdf4", "#efe3c4", "#cdbb92"), key_ink="#4a1410",
                writing="#ffe9c9", off="#4a1216", mark="#a87e7e", rays=.28, edge="#a08a62", hot="#c3141c", cabin="#fff3d6", shines=False),
    "Night": dict(body=("#2c0709", "#1a0405", "#0b0102"), chrome=("#8c8a92", "#2b2a30", "#77757e", "#17161a", "#5a5862"), dial=("#e39a3c", "#8f3a14"), ink="#2a0603", card="#d99a52", card_ink="#1d0b05", tenth="#8d0f12",
                  tube=("#ff8a1e", "#ffb41e", "#f2cf2c", "#4fce4a"), grill="#120203", needle="#fff2d0", using=("#ffd34d", "#ff5a1b"), charging=("#5dffc6", "#0f9d86"), key=("#b98a4e", "#7d5526", "#4f3212"), key_ink="#1d0a04",
                  writing="#ffb35c", off="#1d0608", mark="#6b4a4a", rays=.16, edge="#ffe07a", hot="#a8060c", cabin="#e08a3a", shines=True),
}
MORE_COLOURS = {"neon1": ("#ffd23a", "#ffe04a", "#a8dc4a", "#2fc46a"), "neon2": ("#ffb07a", "#ff9a4a", "#ffc63a", "#ffe04a")}
TOO_FAST = "#ff5a2c", "#ff2a14", "#ff1c10", "#d80c0c"
CLASPS = {"full": (336, 62), "panel": (222, 34)}
FULL_NEON, PANEL_NEON = (424, 0, 752, 600), (56, 0, 464, 600)


def neon(line, wide, theme, colours="tube"):
    lit = path(line, fill="none", stroke=f"url(#{colours})", stroke_width=wide)
    return ((shining(lit, "strong") if theme["shines"] else lit)
            + path(line, fill="none", stroke="#fff", stroke_width=wide * .22, opacity=.7 if theme["shines"] else .55, stroke_linecap="round"))


GROOVES = range(7)


def grooves():
    """One groove more shines for every step of the distance, from the label out."""
    return [shining(circle(0, 0, 39 + groove * 9, fill="none", stroke="#ffb02e", stroke_width=3)) for groove in GROOVES]


class Jukebox(RedScale, Real, DrawnLook):
    sidebar_trim, limit_to_the_end = "chrome", True
    name, title, fonts, themes, wheels = "jukebox", "JUKEBOX", {SLAB: "rokkitt.ttf", GEOMETRIC: "josefin.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {SPEED[1]}"
    room_for_light = 7
    front = quiet = "#ffe9c9"
    mark = "#ffd34d"

    def shapes(self, theme):
        glass = "".join(f'<stop offset="{at}" stop-color="{colour}" stop-opacity="{seen}"/>' for at, colour, seen in ((0, "#fff", .55), (.25, "#fff", .12), (.7, "#000", .05), (1, "#000", .4)))
        stops_of = lambda colours: "".join(f'<stop offset="{at / 3:.2f}" stop-color="{colour}"/>' for at, colour in enumerate(colours))
        glowing = "".join(f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="600">{stops_of(colours)}</linearGradient>' for name, colours in {"tube": theme["tube"], "too_fast": TOO_FAST, **MORE_COLOURS}.items())
        return ("<defs>" + linear("body", *theme["body"]) + linear("chrome", *theme["chrome"]) + linear("across", *theme["chrome"], to="x2='1' y2='0'") + radial("dial", (0, theme["dial"][0], 1), (1, theme["dial"][1], 1), at="cx='.5' cy='.75' r='.8'")
                + f'{glowing}<linearGradient id="glass" x1="0" y1="0" x2="1" y2="0">{glass}</linearGradient>'
                + linear("using", *theme["using"]) + linear("charging", *theme["charging"]) + linear("key", *theme["key"]) + light("weak", 3) + light("strong", 12) + SHADOW + "</defs>") + SHADE

    def title_strip(self, width, height, theme, known):
        """A title strip as in the front of a jukebox."""
        band = height * .16
        drawn = rect(-width / 2, -height / 2, width, height, fill=theme["tenth"] if known else theme["off"], rx=3) + rect(-width / 2, band - height / 2, width, height - 2 * band, fill=theme["card"])
        return drawn + (geometric("MAX", (0, (band - height) / 2), band * .92, "#fff3d6" if known else theme["mark"], 2) if width > 90 else "")

    def plain_number(self, sign, width, height, theme, face):
        flap = path(f"M{-width / 2} 0H{width / 2}", stroke="#000", stroke_width=1.6, opacity=.35) + path(f"M{.8 - width / 2} {-height / 2}V{height / 2}M{width / 2 - .8} {-height / 2}V{height / 2}", stroke="#120305", stroke_width=2) if face == "flap" else ""
        colour = {"tenth": theme["tenth"], "lit": "#fff3d6"}.get(face, theme["card_ink"])
        return slab("\u2212" if sign == "-" else sign, (0, height * .05), width * (1.55 if face == "flap" else 1.85), colour) + flap

    def scale_number(self, text, at, size, colour):
        return slab(text, at, size, colour)

    def bars(self, layout, theme):
        dial, radius = self.instruments[layout.name][0]
        box = FULL_NEON if layout.name == "full" else PANEL_NEON
        middle, tubes, _ = self.instruments[layout.name][1]
        glowing = lambda colours: "".join(neon(arch((middle[0] - box[0], middle[1]), radius), wide, theme, colours) for radius, wide in tubes)
        fading_out = linear("sides", "#000", *["#fff"] * 24, "#000", to="x2='1' y2='0'") + f'<mask id="inside">{rect(0, 0, *box[2:], fill="url(#sides)")}</mask>'
        top, tall = CLASPS[layout.name]
        fading_out = fading_out.replace("</mask>", rect(0, top, box[2], tall) + "</mask>")
        over_the_tubes = lambda colours: f'{fading_out}<g mask="url(#inside)">{glowing(colours)}</g>'
        return {"Neon": Bars([(box, colours) for colours in MORE_COLOURS], {colours: over_the_tubes(colours) for colours in MORE_COLOURS}), "TooFastSign": Bars([(box, "too_fast")], {"too_fast": over_the_tubes("too_fast")}),
                "LimitLine": self.red_scale(Dial(dial, radius, SPEEDS, 48, -SPEED[0], round(radius * .108), .725), (.93, .88), .84, (max(1.2, radius / 170), radius / 62), theme["hot"], band=(.955, radius * .03))}

    instruments = {'full': (((800, 332), 254), ((800, 350), ((334, 24), (296, 18)), 276), {'power': (376, 282, 186, 40), 'battery': (1184, 282, 186, 40)}, {'TOTAL KM': (50, 46, 248, 96), 'TRIP KM': (50, 170, 248, 96), 'CLOCK': (1302, 46, 248, 96), 'OUTSIDE °C': (1302, 170, 118, 96), 'RANGE KM': (1432, 170, 118, 96)}), 'panel': (((288, 222), 158), ((288, 236), ((218, 16), (178, 10)), 164), {'power': (83, 400, 128, 17), 'battery': (476, 400, 128, 17)}, {'TRIP KM': (210, 446, 156, 48), 'OUTSIDE °C': (134, 326, 92, 54), 'RANGE KM': (350, 326, 92, 54), 'POWER': (133, 446, 64, 48), 'BATTERY %': (379, 446, 64, 48)})}
    passes = 150
    full = Layout('full', FULL,
                  counters=WHEELS.places(Speed=((800, 441), 'speed'), PowerCounter=((395, 556), 'small'), Battery=((1197, 556), 'small'), Odometer=((173.5, 104), 'card'), TripCounter=((173.5, 228), 'card'), Clock=((1426.5, 104), 'clock'), Outside=((1360, 228), 'card'), RangeCounter=((1490, 228), 'card'), SpeedLimit=((960, 476), 'limit')),
                  lamps={'low': (75, 552), 'side': (141, 552), 'high': (207, 552), 'fog': (273, 552), 'hold': (1327, 552), 'wheel': (1393, 552), 'belt': (1459, 552), 'brake': (1525, 552)},
                  lamp_radius=21,
                  warnings={'snow': (68, 488), 'battery': (280, 488), 'cup': (1320, 488), 'tire': (1532, 488)},
                  warning_radius=19,
                  turns={'left': (590, 548), 'right': (1010, 548)},
                  turn_radius=28,
                  limit=(908, 443, 104, 66),
                  gears=(676, 524, 62, 52),
                  window=((1426, 396), 104),
                  doors=(174, 396),
                  needles={'SpeedNeedle': ((800, 332), -104)},
                  gear_sign=(590, 458, 100, 36))
    panel = Layout('panel', PANEL,
                  counters=WHEELS.places(Speed=((288, 290), 'panel_speed'), PowerCounter=((165, 477), 'panel'), Battery=((411, 477), 'panel'), TripCounter=((288.5, 477), 'panel'), Outside=((180, 361), 'panel'), RangeCounter=((396, 361), 'panel'), SpeedLimit=((288, 353), 'panel_limit')),
                  lamps={'low': (213, 522), 'side': (263, 522), 'high': (313, 522), 'fog': (363, 522), 'hold': (213, 566), 'wheel': (263, 566), 'belt': (313, 566), 'brake': (363, 566)},
                  lamp_radius=15,
                  warnings={'snow': (163, 522), 'battery': (163, 566), 'cup': (413, 522), 'tire': (413, 566)},
                  turns={'left': (156, 412), 'right': (420, 412)},
                  turn_radius=20,
                  limit=(248, 328, 80, 50),
                  gears=(200, 393, 44, 34),
                  window=((521, 57), 52),
                  doors=(55, 57),
                  needles={'SpeedNeedle': ((288, 222), -104)})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        (dial, radius), (middle, tubes, inside), columns, cards = self.instruments[layout.name]
        glow = neon_glow(theme["tube"], 1.25 if night else .85).replace("(.75+.9*pow(max(n.z,0.),3.))", "1.")
        s = Forge(layout.size, self.light(theme), {"body": kind("#80502c", 0, .16, .95, painted=True, more=FRONT), "neon": kind("#1a0a08", 0, .06, .5, more=glow), "paper": kind("#efe6cf", 0, .5, .25, painted=True), "cream": kind("#efe3c4" if not night else "#8a6a40", 0, .22, .7, more="m.shine=vec3(.085,.045,.016);" if night else ""), "dial": kind("#f6e2b0", 0, .30, .5, painted=True), "red strap": kind("#a80d10", 0, .22, .8)}, .62 if night else 0)
        s.board("body", PLEATS.replace("PITCH", "38." if full else "26."))
        (x, y) = middle
        far = f"(q.y<{y:.1f}?length(q-{v2(x, y)}):abs(q.x-{x:.1f}))"
        reach = tubes[0][0] + tubes[0][1] / 2 + 14
        low = tubes[-1][0] - tubes[-1][1] / 2 - 9
        body = "box(q-vec2(800.,420.),vec2(486.5,520.),130.)" if full else f"(q.y<{y:.1f}?length(q-{v2(x, y)}):abs(q.x-{x:.1f}))-{reach + 11:.1f}"
        s.folds = f"float BODY(vec2 q){{ return {body}; }}\nfloat DOOR(vec2 q){{ return (q.y<{y:.1f}?length(q-{v2(x, y)}):abs(q.x-{x:.1f}))-{low + 4:.1f}; }}\n"
        s.add(f"length(vec2(BODY(q),p.z-2.))-{5 if full else 3.5:.1f}", "chrome")
        s.add(f"ext(abs({far}-{(reach + low) / 2:.1f})-{(reach - low) / 2:.1f},p.z,-20.,6.,3.)", "chrome")
        if not full:
            (outer, thick), (inner, thin) = tubes
            bed, half = (outer - thick / 2 + inner + thin / 2) / 2, (outer - thick / 2 - inner - thin / 2) / 2 - 3
            s.add(f"ext(abs({far}-{bed:.1f})-{half:.1f},p.z,-4.,7.,.6)", "black")
        for r, wide in tubes:
            s.add(f"ext(abs({far}-{r:.1f})-{wide / 2 + 3:.1f},p.z,-4.,6.6,.4)", "black")
            s.add(f"length(vec2({far}-{r:.1f},p.z-{wide * .5 + 1:.1f}))-{wide / 2:.1f}", "neon")
        for edge in (tubes[0][0] + tubes[0][1] / 2 + 9.5, (tubes[0][0] - tubes[0][1] / 2 + tubes[1][0] + tubes[1][1] / 2) / 2, tubes[1][0] - tubes[1][1] / 2 - 5.5):
            s.add(f"length(vec2({far}-{edge:.1f},p.z-6.))-{4 if full else 2.6:.1f}", "chrome")
        top, tall = CLASPS[layout.name]
        for side in (-1, 1):
            left = x + side * (reach + low) / 2 - (reach - low) / 2
            s.box(left - 1, top + 3, reach - low + 2, tall - 6, -4, tubes[0][1] + 3, "red strap", 3, 3)
            for rib in range(3):
                s.box(left - 4, top + rib * tall / 3 + 1, reach - low + 8, tall * .2, -4, tubes[0][1] + 9, "chrome", 4, 4)
        cut = dial[1] - radius * math.cos(math.radians(112))
        shape = f"max(disc(q-{v2(*dial)},{radius:.1f}),q.y-{cut:.1f})"
        s.add(f"ext(abs({shape}-3.)-{6 if full else 4:.1f},p.z,-6.,14.,4.)", "chrome")
        s.add(f"ext({shape},p.z,-6.,3.,.4)", "dial")
        flat = f"M{point(dial, radius, -112)[0]:.1f} {cut:.1f}A{radius} {radius} 0 1 1 {point(dial, radius, 112)[0]:.1f} {cut:.1f}Z"
        s.print(path(flat, fill="#f6dca0" if not night else "#c98a3c"), shines=night)
        face = speed_dial((dial, radius), theme)
        s.print(face[face.index("/>") + 2:] if face.startswith("<path") else face, shines=night)
        for name, (left, centre, half, wide) in columns.items():
            top, end = centre - half, centre + half
            s.windows.append((left - 2, top - wide * .4, wide + 4, 2 * half + wide * .8, 0))
            s.parts.append((f"arch {name}", "box", (x - reach, y, 2 * reach, 800))) if name == "power" else None
            s.parts.append((f"column {name}", "box", (left - 9, top - wide * .4 - 14, wide + 18, 2 * half + wide * .8 + 28)))
            s.box(left - 2, top - wide * .4, wide + 4, 2 * half + wide * .8, -30, -12, "black", 2)
            for x_ in (left - 4.5, left + wide + 4.5):
                s.add(f"max(length(vec2(q.x-{x_:.1f},p.z-3.))-{4 if full else 2.6:.1f},abs(q.y-{centre:.1f})-{half + wide * .4:.1f})", "chrome")
            for y_ in (top - wide * .4 - 2, end + wide * .4 + 2):
                for step, (more, tall) in enumerate(((11, 16), (7, 24)) if full else ((7, 9), (4, 14))):
                    s.box(left - more, y_ - tall / 2, wide + 2 * more, tall, -10, 16 - step * 3 if full else 9 - step * 2, "chrome", 3, 2.5)
        for name, (left, top, wide, tall) in cards.items():
            s.slot((left, top, wide, tall), "chrome", 7 if full else 5, 9, 5, "paper", 9)
            band = max(3, tall * .05)
            paper = rect(left - 1, top - 1, wide + 2, tall + 2, fill="#fbf1d8" if not night else "#c98d4c") + "".join(rect(left, y_, wide, band, fill=theme["tenth"]) for y_ in (top + 2, top + tall - band - 2) if full) + geometric(name, (left + wide / 2, top + tall * (.23 if full else .17)), max(9, tall * .15), theme["tenth"], 1.5 if wide > 80 else .3)
            s.print(paper, shines=night)
        if full:
            s.print(marks(columns["power"], {0: "0", 2: "10", 4: "20", 6: "40", 8: "80"}, -1, theme) + marks(columns["battery"], {0: "0", 2: "25", 4: "50", 6: "75", 8: "100"}, 1, theme), shines=night)
        s.print("".join(circle(*at, r + 1, fill="#0b0a0a") for places, r in layout.lamp_groups() for at in places.values()) + (rect(*layout.gear_sign, fill="#0b0a0a") if full else ""))
        if full:
            s.print("".join(geometric({"battery": "BATTERY %"}.get(name, name.upper()), (columns[name][0] + columns[name][3] / 2, 528), 13, theme["writing"], .4) for name in ("power", "battery")), shines=night)
        left, top, wide, tall = layout.limit
        s.slot((left + 1, top + 1, wide - 2, tall - 2), "chrome", 5, 8, 3)
        for name in FLIPS:
            if name not in ("Speed", "SpeedLimit") and name in layout.counters:
                s.slot(layout.counters[name][1], "chrome", 3 if full else 1.4, 10, 3, "black", 5)
        s.slot(layout.counters["Speed"][1], "chrome", 7 if full else 5, 9, 4, "black", 8)
        a, top, step, tall = layout.gears
        s.slot((a, top, 4 * step, tall), "chrome", 6 if full else 4, 8, 4, "black", 10)
        for at in range(4):
            s.box(a + at * step + 3, top + 2, step - 6, tall - 4, -8, 7, "cream", 6 if full else 4, 4)
        for at in (layout.window[0], layout.doors):
            s.gauge(*at, layout.window[1] * 1.01, "chrome", "black dial", .10 if full else .08, 0, 6, lip="chrome")
        for places, r in layout.lamp_groups():
            for (x_, y_) in places.values():
                s.well(x_, y_, r - 1, "chrome", 8, 5 if full else 3)
        if full:
            s.slot(layout.gear_sign, "chrome", 5, 8, 5)
        return s
    wheels, red_face, speed_stands_on_light = WHEELS, "flap", True

    def background(self, theme, layout):
        """By night the neon throws its colours onto everything around it."""
        drawn = super().background(theme, layout)
        if not theme["shines"]:
            return drawn
        middle, tubes, _ = self.instruments[layout.name][1]
        wide = 46 if layout.name == "full" else 28
        halo = "".join(path(arch(middle, tubes[0][0] - 20 + at, 700), fill="none", stroke="url(#tube)", stroke_width=w, opacity=seen) for at, w, seen in ((0, wide * 3.2, .22), (0, wide * 1.5, .30)))
        return drawn + f'<filter id="halo" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{wide * .6}"/></filter><g filter="url(#halo)" style="mix-blend-mode:screen">{halo}</g>'

    def wheel(self, width, height, theme, face):
        if not face.startswith("flap"):
            return ""
        s = Forge((width, height), dict(self.light(theme), eye="500."), {"card": kind("#fbf0d6" if not theme["shines"] else "#b98a4e", 0, .42, .25, more="m.shine=vec3(.34,.17,.05);" if theme["shines"] else "")}, exposure=1.15)
        gap, split = width * .012, max(.5, width * .014)
        for top, tall, high in ((.6, height / 2 - .6 - split, 3), (height / 2 + split * .4, height / 2 - .6 - split * .4, 1.6)):
            s.box(gap, top, width - 2 * gap, tall, -3, high, "card", 2.5, .8)
        for x in (0, width * .955):
            s.box(x, height * .44, width * .045, height * .12, -3, 5, "chrome", .6, .5)
        return shown(s.picture(f"flip-{width}-{'Night' if theme['shines'] else 'Day'}", 80), 0, 0, width, height)

    def number(self, sign, width, height, theme, face):
        if not face.startswith("flap"):
            return self.plain_number(sign, width, height, theme, face)
        return slab("\u2212" if sign == "-" else sign, (0, height * .05), width * (1.5 if width < height * .68 else 1.6), theme["tenth" if face == "flap_tenth" else "card_ink"]) + rect(-width / 2, -width * .012, width, width * .024, fill="#120305", opacity=.45)

    def between(self, sign, wheel, width, height, theme):
        dot = lambda y: circle(0, y * height, width * .085, fill="#fbf0d6" if not theme["shines"] else "#e0a75c")
        return dot(-.14) + dot(.14) if sign == ":" else dot(.27)

    def limit(self, width, height, theme, known):
        sign = self.title_strip(width, height, theme, known)
        if not known:
            return sign
        across, tall = WHEELS.sizes["limit" if width > 90 else "panel_limit"]
        return sign + rect(-1.5 * across - 1, -tall / 2 - 1, 3 * across + 2, tall + 2, fill="#1a0a06", rx=1.5)

    def roundness(self, width, height):
        return ""

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#6b5a56"}, on)

    def gear_sign(self, text, width, height, theme, colour):
        return shining(geometric(text, (0, 0), height * (.50 if text == "READY" else .42), colour, 1.2))

    def gear(self, letter, width, height, theme, chosen):
        lit = shining(rect(5 - width / 2, 3 - height / 2, width - 10, height - 6, fill="#ff5a26", rx=5, opacity=.92)) if chosen else ""
        return lit + slab(letter, (0, height * .06), height * .60, "#fff" if chosen else theme["key_ink"])

    def hands(self, layout, theme):
        radius = self.instruments[layout.name][0][1]
        return {"SpeedNeedle": hand(f"jukebox-{radius}-{theme['shines']}", radius * .90, radius * .055, radius * .075, self.light(theme), "#c3141c" if not theme["shines"] else "#ffe9c4", "chrome", .5 if theme["shines"] else None, .16, .22)}

    def columns(self, layout, theme):
        """Oil that glows and climbs from the bottom: amber while the car uses power, green while it charges. Only the one that counts shows, and its light also tints the empty glass."""
        night, light, places, found = theme["shines"], self.light(theme) | {"eye": "1."}, self.instruments[layout.name][2], {}
        def oil(width, length, level, colour, empty=None):
            return shown(tube(width, length, level, colour, light, night, empty=empty), 0, 0, width, length)
        def shade(width, height, up, down):
            return "".join("".join(rect(0, y + (step if at == 0 else 11 - step), width, 1, fill="#000", opacity=round(.55 * (1 - step / 12) ** 2, 3)) for step in range(12)) for at, (y, wanted) in enumerate(((0, up), (height - 12, down))) if wanted)
        left, middle, half, width = places["power"]
        for name, colour, empty in (("UsingColumn", "amber", (.62, .20, .03)), ("RisingCharge", "green", (.03, .34, .40))):
            found[name] = Column((left, middle - half, width, 2 * half), 4 * half, oil(width, 4 * half, 2 * half, colour, empty), shade(width, 2 * half, True, True))
        left, middle, half, width = places["battery"]
        for name, colour, empty in (("BatteryColumn", "green", None), ("LowBatteryColumn", "red", (.30, .02, .02))):
            found[name] = Column((left, middle - half, width, 2 * half), 4 * half, oil(width, 4 * half, 2 * half, colour, empty), shade(width, 2 * half, True, True))
        return found

    def scene(self, theme):
        light, name = self.light(theme), "Night" if theme["shines"] else "Day"
        def record(s):
            s.disc(100, 100, 104, -8, 1, "vinyl", .5)
            s.disc(100, 100, 30, 0, 2, "label", .5)
            s.disc(100, 100, 4, 0, 14, "chrome", 3)
        extra = {"vinyl": kind("#08080a", 0, .22, .9, grain=1, amount=.35), "label": kind("#c3141c", 0, .4, .4, painted=True)}
        def disc(s):
            s.kinds.update(extra)
            record(s)
        label = circle(0, 0, 30, fill="#c3141c") + circle(0, 0, 27, fill="none", stroke="#ffe2a6", stroke_width=1.4) + circle(0, 0, 11, fill="none", stroke="#ffe2a6", stroke_width=1)
        behind = medal(f"record-{name}", light, ground="black", more=disc, printed=label)
        car, opened = keys(light, theme["shines"])
        return Scene(self.shapes(theme), behind, car, opened, grooves())


if __name__ == "__main__":
    Jukebox().main(*sys.argv[1:])
