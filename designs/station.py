"""The station with real light: a fan window of iron and glass, boards framed in the wood of the car, black cards and an iron clock."""
import sys
import math
from assembly import FULL, PANEL, Wheels
from bench import SPEEDS, Dial, RedScale
from drawing import SHADOW, arc, circle, light, linear, path, radial, rect, shining, ticks, type_
from drawn_look import Bars, CAR, CAR_WINDOWS, DrawnLook, Layout, doors
from forge import Forge, Real, SHADE, brighter, hand, kind, shown, stops, v2
from round_window import Scene
from vintage_pictures import point, walnut

NIGHT = brighter(dict(light1="-.10,-.80,.62", size1=".30,.14", colour1="2.6,1.6,.75", light2=".90,-.2,.6", size2=".10,.4", colour2=".35,.45,.70", room=".012,.012,.016", ceiling=".09,.065,.04", eye="900."), 2.0)
DAY = dict(light1="-.42,-.74,.64", size1=".60,.22", colour1="5.8,5.7,5.4", light2=".94,-.05,.58", size2=".12,.6", colour2="2.0,2.3,2.6", room=".055,.058,.060", ceiling=".60,.62,.63", eye="900.")
GLASS = {"Day": "float w=cloud(p.xy*.006+vec2(3.,9.)); float v=cloud(p.xy*.03); vec3 sky=mix(vec3(.60,.76,.86),vec3(.20,.42,.62),clamp(1.-p.y/420.,0.,1.)); m.colour=vec3(.03); m.shine=mix(sky*.62,vec3(.80,.84,.86),smoothstep(.46,.66,w))*(.86+.2*v);",
         "Night": "float w=cloud(p.xy*.006+vec2(3.,9.)); m.colour=vec3(.01); m.shine=mix(vec3(.006,.012,.030),vec3(.020,.028,.05),smoothstep(.4,.7,w))+vec3(.10,.045,.012)*exp(-dot((p.xy-vec2(800.,420.))/vec2(560.,190.),(p.xy-vec2(800.,420.))/vec2(560.,190.)));"}
PAINT = "float c=cloud(p.xy*.10+2.); m.colour*=.75+.5*cloud(p.xy*.02); if(c>.80){ m.colour=vec3(.12,.08,.06); m.coat=0.; m.rough=.6; }"
CLOCK, PANEL_CLOCK = ((800, 262), 224), ((288, 198), 164)
SPEED = 132
MOST_SPEED = 240


def words(text, at, size, colour, spacing=1.0, weight=600, anchor="middle", stretch=88):
    return type_(text, at, size, colour, weight, stretch, spacing, anchor=anchor)


FULL_BOARDS = (("DEPARTURES", (36, 34, 486, 346)), ("ARRIVALS", (1078, 34, 486, 346)))
PANEL_BOARDS = (("DEPARTURES", (15, 391, 262, 110)), ("ARRIVALS", (299, 391, 262, 110)))
FULL_ROWS = {"TOTAL KM": (0, 0), "TRIP KM": (0, 1), "RANGE KM": (0, 2), "OUTSIDE °C": (0, 3), "TIME": (1, 0), "BATTERY %": (1, 1), "POWER": (1, 2.55)}
PANEL_ROWS = {"TRIP KM": (0, 0), "RANGE KM": (0, 1), "OUTSIDE \u00b0C": (0, 2), "BATTERY %": (1, 0), "POWER": (1, 1), "TIME": (1, 2)}
WINDOWS = {"full": ((250, 112), (278, 112)), "panel": ((256, 72), (296, 72))}


def ground(s, wide, tall, k):
    s.board("black iron", f"cells(q*{.06 / k:.4f})*{-6 * k:.2f}")
    for at in range(int(wide / (24 * k)) + 2):
        s.box(at * 24 * k - 6 * k, tall * .08, 12 * k, tall * .84, -5 * k, 2 * k, "sleeper", 1.5 * k, 1)
    for y in (.19, .77):
        s.box(-20, tall * y, wide + 40, tall * .045, 0, 9 * k, "steel", k, 1.2 * k)


shine = lambda r, g, b: f"m.shine=vec3({r},{g},{b});"
FIRE = "float c=cells(p.xy*.058); float f=cells(p.xy*.15+4.); float hot=(1.-smoothstep(.0,.30,c+.16*f))*smoothstep(.22,.72,cloud(p.xy*.013+2.))*1.15; m.colour=mix(vec3(.055,.045,.04),vec3(.16,.14,.13),smoothstep(.1,.6,c)); m.shine=mix(vec3(.050,.004,.0),mix(vec3(.75,.070,.004),vec3(1.7,.55,.06),smoothstep(.6,1.,hot)),smoothstep(.10,.65,hot));"
KINDS_HERE = {"handle": kind("#f2cf78", .45, .42, .35), "lit red": kind("#c01008", 0, .16, .8, more=shine(.92, .022, .010)), "dark red": kind("#3b0806", 0, .06, 1), "lit amber": kind("#d08010", 0, .16, .8, more=shine(1.05, .40, .02)), "dark amber": kind("#4a2906", 0, .06, 1),
              "lit green": kind("#12a040", 0, .16, .8, more=shine(.015, .55, .13)), "dark green": kind("#06331a", 0, .06, 1), "white enamel": kind("#f1ede0", 0, .16, .9, painted=True), "blue enamel": kind("#16409a", 0, .16, .9, painted=True), "green paint": kind("#1f5a41", 0, .30, .6), "cream paint": kind("#e8dfc4", 0, .30, .6),
              "red paint 2": kind("#a81c14", 0, .16, .9), "steam": kind("#ffffff", 0, .9, more=shine(.5, .48, .45)), "fire": kind("#000000", 0, .9, more=FIRE), "flap": kind("#141516", 0, .5, .1, painted=True), "sea steel": kind("#7d8d85", 0, .40, .35, more="float w=cloud(p.xy*.03); m.colour*=.8+.4*w; float v=cloud(p.xy*.12+3.); if(v>.74){ m.colour=vec3(.17,.09,.05); m.coat=0.; }"),
              "black iron": kind("#17181a", .5, .38, .3), "chrome 2": kind("#e6e8ea", 1, .07), "ivory key": kind("#eee6cf", 0, .22, .7, painted=True), "glow glass": kind("#ff5030", 0, .2, .8, painted=True)}


def drawn(name, size, light, night, draw):
    """The picture, calculated at twice its size and drawn around its middle."""
    wide, tall = size
    s = Forge((2 * wide, 2 * tall), light, KINDS_HERE, glows=1.0 if night else .7)
    s.lit = night
    draw(s)
    return shown(s.picture(f"strip-{name}-{wide}-{'Night' if night else 'Day'}", 90), -wide / 2, -tall / 2, wide, tall)


def line_window(size, light, night, steps=7):
    """The line ahead: seven lamps between the rails, and the tail of the next train."""
    wide, tall = size
    k = tall / 60
    first, last = 18 * k, 2 * wide - 52 * k
    at = [first + (last - first) * step / (steps - 1) for step in range(steps)]
    def draw(s):
        ground(s, 2 * wide, 2 * tall, k)
        for x in at:
            s.ring(x, tall, 9 * k, 12.5 * k, -4 * k, 9 * k, "brass", 1.5 * k)
            s.disc(x, tall, 9.5 * k, -4 * k, 4 * k, "glass", .6 * k)
        left = 2 * wide - 26 * k
        for y in (.30, .70):
            s.disc(left - 4 * k, 2 * tall * y, 6 * k, 4 * k, 16 * k, "steel", 2 * k)
        s.box(left, 2 * tall * .06, 80 * k, 2 * tall * .88, 0, 26 * k, "red paint 2", 10 * k, 6 * k)
        s.box(left + 8 * k, 2 * tall * .12, 80 * k, 2 * tall * .76, 16 * k, 33 * k, "cream paint", 8 * k, 6 * k)
    lamp = lambda x: circle(x / 2 - wide / 2, 0, 4.6 * k, fill="#ffb03a") + circle(x / 2 - wide / 2, 0, 2.1 * k, fill="#fff1c4")
    return drawn("line", size, light, night, draw), [f'<g filter="url(#weak)">{lamp(x)}</g>' for x in at]


def capsule(s, x, y, w, h, low, high, name, corner=30, soft=6):
    s.box(x - w / 2, y - h / 2, w, h, low, high, name, corner, soft)


ROWS = (.305, .695)


def places(long, tall, k):
    """Where each card lies on the coach, whose front points to the right: middle, width and height."""
    w, h = (long - 44 * k) / 4, tall * .31
    column = lambda at: 15 * k + w * (at + .5) + 5 * k * at
    return {"trunk": (column(0), tall / 2, w, h), "left_back": (column(1), tall * ROWS[0], w, h), "right_back": (column(1), tall * ROWS[1], w, h), "left_front": (column(2), tall * ROWS[0], w, h), "right_front": (column(2), tall * ROWS[1], w, h), "hood": (column(3), tall / 2, w, h)}


SHORT = {"hood": "H", "left_front": "FL", "right_front": "FR", "left_back": "RL", "right_back": "RR", "trunk": "T"}


def text(s, t, x, y, size, colour="#1b1b1b", raised=False):
    s.print(type_(t, (x, y), size, colour, 700, 100, 1), raised=raised, shines=getattr(s, "lit", False))


def coach(s, long, tall, k, opened, night):
    middle = (3 * k + long / 2, tall / 2)
    for y in (.30, .70):
        s.disc(long + 6 * k, tall * y, 6 * k, 4 * k, 16 * k, "steel", 2 * k)
    capsule(s, *middle, long, tall * .88, 0, 24 * k, "green paint", 22 * k, 6 * k)
    capsule(s, *middle, long - 10 * k, tall * .80, 16 * k, 32 * k, "cream paint", 18 * k, 8 * k)
    for door, (x, y, w, h) in places(long, tall, k).items():
        on, left, top = door in opened, x - w / 2, y - h / 2
        s.box(left - 2.5 * k, top - 2.5 * k, w + 5 * k, h + 5 * k, 20 * k, 37 * k, "brass", 4 * k, 1.6 * k)
        for at, high in ((top, 41), (top + h / 2 + .6 * k, 39.5)):
            s.box(left, at, w, h / 2 - .6 * k, 30 * k, high * k, "flap", 2 * k, k)
        word, size = ("OPEN", min(h * .60, w * .34)) if on else (SHORT[door], h * .80)
        s.print(rect(left, top, w, h, fill="#c8200f" if on else "#141516"))
        text(s, word, x, y + .5 * k, size, "#fff" if on else "#e8e4d8")
        if on:
            s.glow += rect(left, top, w, h, fill="#c8200f") + type_("OPEN", (x, y + .5 * k), size, "#ffffff", 700, 100, 1)


def coach_window(size, light, night):
    wide, tall = size
    k = tall / 60
    long = 2 * wide - 16 * k
    def picture(opened, tag):
        return drawn(f"coach-{tag}", size, light, night, lambda s: (ground(s, 2 * wide, 2 * tall, k), coach(s, long, 2 * tall, k, opened, night)))
    doors = {}
    for door, (x, y, w, h) in places(long, 2 * tall, k).items():
        clip = f"strip{door}{wide}"
        doors[door] = f'<clipPath id="{clip}">{rect((x - w / 2) / 2 - 2 - wide / 2, (y - h / 2) / 2 - 2 - tall / 2, w / 2 + 4, h / 2 + 4)}</clipPath><g clip-path="url(#{clip})">{picture((door,), door)}</g>'
    return picture((), "shut"), doors


THEMES = {
    "Day": dict(wood=(150, 92, 50), brass=("#ffe6a8", "#a8762c", "#e6c071"), sky=("#dff1f7", "#9cc7d8"), wall=("#cfa98a", "#8f5f45"), mortar="#e3cbb4", iron=("#4f7467", "#1f3831"), rivet="#7fa396", board="#141617", flap=("#2b2e30", "#17191a"), flap_ink="#f5f2e6", yellow="#ffd23a", face=("#fffdf4", "#e9e2cd"), ink="#16181a", hot="#c4160e", red="#c4201a", enamel="#15407a", enamel_ink="#ffffff", glow=0, shines=False, amber="#ffb43c", green="#4fd27e", cyan="#62c8ff", glass=".45"),
    "Night": dict(wood=(58, 33, 17), brass=("#a98444", "#3d290f", "#7a5c2a"), sky=("#142236", "#060b14"), wall=("#4a3226", "#1d130e"), mortar="#33231b", iron=("#1d302a", "#080f0d"), rivet="#38514a", board="#070808", flap=("#1c1e1f", "#0c0d0e"), flap_ink="#efe6c8", yellow="#e8b82c", face=("#ffeebd", "#d99a45"), ink="#1a120a", hot="#b31006", red="#c4201a", enamel="#0b2347", enamel_ink="#cfd8e6", glow=1, shines=True, amber="#ffa62e", green="#3cc46c", cyan="#4db4ea", glass=".12"),
}
SIGNALS, WARNINGS = ("low", "side", "high", "fog", "hold", "wheel"), ("belt", "brake", "battery", "tire", "cup", "snow")


def in_two_rows(names, left):
    return {name: (left + 74 * (at % 3), 451 + 56 * (at // 3)) for at, name in enumerate(names)}


FULL_LAMPS = in_two_rows(SIGNALS, 1100) | in_two_rows(WARNINGS, 1356)
EXTRA = "snow", "battery", "tire", "cup"
WHEELS = Wheels("station", {"speed": (52, 78), "panel_speed": (38, 58), "flap": (34, 54), "limit": (25, 54), "card": (18, 27), "panel_limit": (19, 42)},
                {"Speed": dict.fromkeys(range(3), "flap"), "Clock": dict.fromkeys(range(4), "yellow"), "SpeedLimit": dict.fromkeys(range(3), "sign"), "Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4), "Clock": (2, "colon", .4)}, flaps=True)


def on_card(name, board, row):
    """The middle of a counter that ends at the right edge of its board."""
    left, _, wide, _ = PANEL_BOARDS[board][1]
    whole = WHEELS.place(name, (0, 0), "card")[1][2]
    return left + wide - 8 - whole / 2, 425.5 + 30.5 * row


def bulb(size, colour, on):
    middle = size + 5
    drawn = circle(middle, middle, size + 1.5, fill="#000") + circle(middle, middle, size, fill=colour, opacity=1 if on else .17)
    return shining(drawn) + circle(middle, middle, size * .4, fill="#fff", opacity=.7) if on else drawn


class Station(RedScale, Real, DrawnLook):
    sidebar_trim = "old brass"
    name, title, fonts, themes, wheels = "station", "STATION", {"Saira": "saira.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED}"
    room_for_light, limit_to_the_end = 7, True
    limit_is_printed = True
    sidebar_board, front, mark = "panel wood", "#fff", "#ffcf3d"

    def finish_sidebar(self, board, width, height):
        board.print(walnut((150, 92, 50), width, height))

    full = Layout("full", FULL, WHEELS.places(Speed=((800, 332), "speed"), Odometer=((388, 115), "flap"), TripCounter=((422, 188), "flap"), RangeCounter=((463, 261), "flap"), Outside=((463, 334), "flap"), Clock=((1474, 115), "flap"), Battery=((1497, 188), "flap"), PowerCounter=((1497, 302), "flap"), SpeedLimit=((800, 426), "limit")),
                  {name: at for name, at in FULL_LAMPS.items() if name not in EXTRA}, 21, {"left": (624, 556), "right": (976, 556)}, 26, (748, 384, 104, 78),
                  (664, 530, 68, 54), ((423, 479), 100), (159, 479), {"SpeedNeedle": (CLOCK[0], -SPEED)}, warnings={name: FULL_LAMPS[name] for name in EXTRA})
    panel = Layout("panel", PANEL, WHEELS.places(Clock=(on_card("Clock", 1, 2), "card"), Speed=((288, 250), "panel_speed"), PowerCounter=(on_card("PowerCounter", 1, 1), "card"), Battery=(on_card("Battery", 1, 0), "card"), Outside=(on_card("Outside", 0, 2), "card"), TripCounter=(on_card("TripCounter", 0, 0), "card"), RangeCounter=(on_card("RangeCounter", 0, 1), "card"), SpeedLimit=((288, 313), "panel_limit")),
                   {**{name: (36 + 44 * (at % 2), 34 + 44 * (at // 2)) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (496 + 44 * (at % 2), 34 + 44 * (at // 2)) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 15, {"left": (58, 158), "right": (518, 158)}, 27, (249, 283, 78, 58), (10, 290, 54, 42), ((416, 554), 100), (140, 554),
                   {"SpeedNeedle": (PANEL_CLOCK[0], -SPEED)}, gears_in_pairs=True, warnings={name: (485 + 54 * (at % 2), 311 + 42 * (at // 2)) for at, name in enumerate(("battery", "cup", "tire", "snow"))}, warning_radius=16)

    def shapes(self, theme):
        brick = f'<pattern id="brick" width="60" height="32" patternUnits="userSpaceOnUse"><rect width="60" height="32" fill="{theme["mortar"]}"/><g fill="{theme["wall"][0]}"><rect x="1" y="1" width="58" height="14"/><rect x="-29" y="17" width="58" height="14"/><rect x="31" y="17" width="58" height="14"/></g></pattern>'
        fall = f'<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{theme["wall"][1]}" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient>'
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        return ("<defs>" + linear("sky", *theme["sky"]) + linear("iron", *theme["iron"]) + linear("brass", *theme["brass"], to="x2='.5' y2='1'") + linear("flap", *theme["flap"]) + radial("face", (0, theme["face"][0], 1), (.6, theme["face"][0], 1), (1, theme["face"][1], 1)) + radial("well", (0, "#23282c", 1), (1, "#0a0c0d", 1))
                + radial("lantern", (0, "#ffc05a", .55), (.4, "#ff9a3a", .18), (1, "#ff9a3a", 0)) + light("weak", 3) + SHADOW + brick + fall + glass + "</defs>") + SHADE

    def between(self, sign, kind, width, height, theme):
        return words(sign, (0, 0), height * .8, theme["flap_ink"], 0, 700)

    def bars(self, layout, theme):
        """Two rows of bulbs on the board: one for the battery, one for the power."""
        full = layout.name == "full"
        size, whole = (6.5, 23) if full else (4, 18)
        rows = {"BatteryBar": (1106, 239, 27.6, 15), "PowerBar": (1170, 349, 20.6, 16)} if full else {"BatteryBar": (24, 530, 10.5, 15), "PowerBar": (404, 530, 10.2, 16)}
        at, r = CLOCK if full else PANEL_CLOCK
        found = {"LimitLine": self.red_scale(Dial(at, r, SPEEDS, 48, SPEED, r * .13, .725), (.965, .905), .855, (r * .012, r * .032), theme["hot"])}
        for name, (left, y, step, count) in rows.items():
            colour = lambda number: ("green" if number < 8 else "amber") if name == "PowerBar" else "red" if number < 2 else "amber" if number < 5 else "green"
            used = dict.fromkeys(colour(number) for number in range(count))
            found[name] = Bars([((round(left + number * step - whole / 2), round(y - whole / 2), whole, whole), f"{name}_{colour(number)}") for number in range(count)], {f"{name}_{tone}": bulb(size, theme[tone] if tone != "red" else "#ff3a28", True) for tone in used})
        return found if full else {"LimitLine": found["LimitLine"]}

    def scale_number(self, text, at, size, colour):
        return words(text, at, size, colour, 0, 600)

    def scene(self, theme):
        """The track up to the train ahead. The further away it is, the more sleepers shine."""
        behind = circle(0, 0, 100, fill="url(#well)") + '<clipPath id="room"><circle r="99"/></clipPath><g clip-path="url(#room)">' + rect(-100, -34, 200, 140, fill="#1c2023") + "".join(path(f"M{x} -34L{x * 9} 100", stroke="#39424a", stroke_width=2) for x in (-19, 19))
        sleepers = []
        for step in range(7):
            near = (1 - step / 7) ** 1.7
            y, half, thick = -30 + 118 * near, 14 + 72 * near, 3 + 12 * near
            sleeper = rect(-half, y - thick / 2, 2 * half, thick, fill="{}", rx=1.5)
            behind += sleeper.format("#33302b")
            sleepers.append(f'<clipPath id="room"><circle r="96"/></clipPath><g clip-path="url(#room)">{shining(sleeper.format(theme["amber"]))}</g>')
        rails = path("M-10 -34L-66 100M10 -34L66 100", stroke="#aab4ba", stroke_width=3.4)
        train = path("M-24 -34V-66Q-24 -84 0 -84Q24 -84 24 -66V-34Z", fill=theme["iron"][0], stroke="#0b0d0e", stroke_width=2) + rect(-17, -73, 14, 16, fill="#cfe6ee", rx=2) + rect(3, -73, 14, 16, fill="#cfe6ee", rx=2) + rect(-24, -53, 48, 5, fill=theme["yellow"]) + shining(circle(-16, -42, 3.6, fill="#ff3a28") + circle(16, -42, 3.6, fill="#ff3a28"))
        car = circle(0, 0, 100, fill="url(#well)") + "".join(rect(-66, y, 132, 9, fill="#4a3a2c") for y in range(-92, 92, 24)) + path("M-42 -100V100M42 -100V100", stroke="#aab4ba", stroke_width=5) + path(CAR, fill=theme["iron"][0], stroke="#0b0d0e", stroke_width=3) + path(CAR_WINDOWS, fill="#dfeef2", stroke="#0b0d0e", stroke_width=2) + rect(-35, -56, 70, 5, fill=theme["yellow"]) + rect(-35, 60, 70, 5, fill=theme["yellow"])
        open_ = lambda line: shining(path(line, fill=theme["yellow"], stroke="#141617", stroke_width=2))
        return Scene(self.shapes(theme), behind + rails + train + "</g>", car, doors(open_("M-34 -30H-78V-22H-34Z") + path("M-78 -26H-36", stroke="#141617", stroke_width=1.5), open_("M-24 -84Q0 -92 24 -84L30 -62H-30Z"), open_("M-30 66H30L25 84Q0 92 -25 84Z"), 38), sleepers)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), {"pane": kind("#101418", 0, .08, .55, more=GLASS["Night" if night else "Day"]), "green iron": kind("#2f5a4c", 0, .34, .55, more=PAINT), "panel wood": kind("#7a4a28", 0, .32, .5, painted=True),
                                                   "blue enamel": kind("#143d78", 0, .16, .95, painted=True), "yellow enamel": kind("#e6b016", 0, .22, .85, painted=True), "white enamel": kind("#e8e6dc", 0, .18, .9, painted=True), "card": kind("#17191a", 0, .40, .2)}, .8 if night else 0)
        dial = CLOCK if full else PANEL_CLOCK
        (x, y), r = dial
        floor = 390 if full else 292
        s.floor = s.of("pane")
        s.bump = "-34.+noise(q*.03)*1.2"
        fan, fields = ((800, 384), 16) if full else ((288, 330), 10)
        bars = [f"max(abs(dot(q-{v2(*fan)},{v2(math.cos(math.radians(a)), -math.sin(math.radians(a)))}))-{3.2 if full else 2.4},length(q-{v2(*fan)})-1500.)" for a in (180 / fields * at for at in range(fields))]
        shape = "1e3"
        for bar in bars:
            shape = f"min({shape},{bar})"
        for reach in ((330, 470, 640, 830) if full else (215, 300, 400)):
            shape = f"min({shape},abs(length(q-{v2(*fan)})-{reach}.)-{4.5 if full else 3.5})"
        s.add(f"ext(max({shape},q.y-{floor}.),p.z,-40.,-20.,2.5)", "green iron")
        if full:
            s.box(-20, -20, 1640, 42, -40, 4, "green iron", 1, 3)
            s.rivets(11, 0, 32, 4, "green iron", 4)
        s.add(f"max(ext(box(q-{v2(width / 2, floor + height / 2)},{v2(width / 2 + 20, height / 2)},1.),p.z,-40.,-2.,2.),HI(q))", "panel wood")
        s.print(f'<g transform="translate(0 {floor})">{walnut((150, 92, 50), width, height - floor)}</g>')
        s.add(f"max(ext(box(q-{v2(width / 2, floor)},{v2(width / 2 + 20, 7.5)},4.),p.z,-40.,4.,4.),HI(q))", "brass")
        for left, across in (((24, 548), (1028, 548), (596, 408)) if full else ()):
            top = floor + 20 if full else 520
            tall = height - 12 - top
            s.add(f"ext(max(abs(box(q-{v2(left + across / 2, top + tall / 2)},{v2(across / 2, tall / 2)},3.))-3.5,HI(q)),p.z,-6.,3.,3.)", "panel wood")
        s.turned_rim(x, y, r, "green iron", "white dial", .10, 24 if full else 16, 13)
        if night:
            s.print(f'<circle cx="{x}" cy="{y}" r="{r * .98}" fill="#cf9a55"/>', shines=True)
        ink, on = "#141414", lambda v: -SPEED + 2 * SPEED * v / MOST_SPEED
        s.print(ticks((x, y), r * .965, r * .905, [on(v) for v in range(0, 241, 5)], r * .012, ink) + ticks((x, y), r * .965, r * .855, [on(v) for v in range(0, 241, 20)], r * .032, ink)
                + "".join(self.scale_number(v, point((x, y), r * .725, on(v)), r * .13, ink) for v in range(0, 241, 20)) + words("KM/H", (x, y - r * .36), r * .08, ink, 2, 600), shines=night)
        lit = dict(shines=night)
        for title, (left, top, wide, tall) in (FULL_BOARDS if full else PANEL_BOARDS):
            e = 15 if full else 9
            c, half = v2(left + wide / 2, top + tall / 2), v2(wide / 2, tall / 2)
            s.windows.append((left, top, wide, tall, 0))
            s.print(f'<g transform="translate({left - e - 2} {top - e - 2})">{walnut((158, 98, 54), wide + 2 * e + 4, tall + 2 * e + 4)}</g>')
            s.add(f"ext(max(box(q-{c},{half},4.)-{e}.,-box(q-{c},{half},2.)),p.z,-40.,{18 if full else 9:.1f},{5 if full else 3:.1f})", "panel wood")
            s.add(f"ext(max(box(q-{c},{half},3.)-2.5,-box(q-{c},{half},2.)-1.5),p.z,-40.,{13 if full else 6:.1f},1.)", "brass")
            s.print(rect(left - 1, top - 1, wide + 2, tall + 2, fill="#0c0d0e", rx=2))
            s.box(left - 1, top - 1, wide + 2, tall + 2, -40, 0, "plate", 1)
            if title:
                high = 38 if full else 18
                s.box(left, top, wide, high, -4, 4, "yellow enamel", 2)
                s.print(rect(left, top, wide, high, fill="#d9a414") + words(title, (left + (18 if full else 10), top + high * .53), 22 if full else 12.5, "#141617", 3 if full else 2, 700, "start"), **lit)
        if full:
            for name, (at, row) in FULL_ROWS.items():
                left, top, wide, _ = FULL_BOARDS[at][1]
                s.print(words(name, (left + 18, top + 81 + row * 73), 19, "#f0bd2c", 1.5, 500, "start"), **lit)
            s.print(words("GAIN", (1096, 349), 13, "#4fd27e", 1, 500, "start") + words("DRIVE", (1546, 349), 13, "#ffb43c", 1, 500, "end"), **lit)
        else:
            s.print("".join(words(name, (PANEL_BOARDS[board][1][0] + 10, 426 + 30.5 * row), 12.5, "#f0bd2c", 1, 500, "start") for name, (board, row) in PANEL_ROWS.items()), **lit)
        for name, (_, (a, top, wide, tall)) in ((n_, c) for n_, c in layout.counters.items() if n_ not in ("SpeedLimit", "Speed")):
            s.slot((a - 2, top - 2, wide + 4, tall + 4) if full else (a, top, wide, tall), "dark steel", 2 if full else 1.4, 3, 2, "black", 5)
        a, top, wide, tall = layout.counters["Speed"][1]
        s.slot((a - 3, top - 3, wide + 6, tall + 6), "dark steel", 5, -4, 4, "black", 8)
        for (cx, cy), (wide, tall) in (((298, 479), (528, 112)),) if full else (((288, 554), (552, 72)),):
            s.slot((cx - wide / 2 - 2, cy - tall / 2 - 2, wide + 4, tall + 4), "brass", 6, 8, 5, "black", 8)
        if not full:
            for left in (8, 468):
                s.plate((left, 6, 100, 100), "plate", "brass", 9, (), 14, 0)
            s.plate((456, 290, 112, 84), "plate", "brass", 9, (), 14, 0)
        for bars_ in (bars for name, bars in self.bars(layout, theme).items() if name != "LimitLine"):
            for (bx, by, bw, bh), _ in bars_.places:
                s.well(bx + bw / 2, by + bh / 2, 6.6, "dark steel", 3, 1.6)
        if full:
            for at in (1174, 1430):
                s.plate((at - 119, 421, 238, 116), "plate", "brass", 7, (), 24, 0)
            for at, name in ((159, "DOORS"), (423, "TRAIN AHEAD"), (1174, "SIGNALS"), (1430, "WARNINGS")):
                s.plate((at - 100, 549, 200, 28), "blue enamel", None, 6, ((at - 88, 563, 3), (at + 88, 563, 3)), 4, 0)
                s.print(rect(at - 97, 552, 194, 22, fill="none", rx=3, stroke="#e8e6dc", stroke_width=1.4) + words(name, (at, 564), 15, "#eeece2", 3, 600), **lit)
        (a, top, *_), middles = layout.all_gears()
        step, tall = layout.gears[2:]
        for at, down in middles:
            s.plate((a + at - step / 2 + 4, top + down - tall / 2 + 2, step - 8, tall - 4), "blue enamel", "brass", 8, (), 5, 0)
        lx, ly, w, h = layout.limit
        s.plate((lx + 3, ly + 3, w - 6, h - 6), "white enamel", None, -5, (), 8, 0)
        sign = rect(lx + 6, ly + 6, w - 12, h - 12, fill="none", rx=6, stroke="#b3201a", stroke_width=h * .075) + words("MAX", (lx + w / 2, ly + h * .25), h * .14, "#141617", 2, 600)
        if night:
            s.glow += rect(lx + 3, ly + 3, w - 6, h - 6, fill="#c79a5c", rx=8)
        s.print(sign, **lit)
        for places, radius in (layout.lamp_groups()[0], layout.lamp_groups()[2]):
            for lx, ly in places.values():
                s.well(lx, ly, radius - 1, "dark steel", 13, 3.5)
        for (lx, ly) in layout.turns.values():
            s.well(lx, ly, layout.turn_radius - 1, "brass", 12, 5)
        return s

    def roundness(self, width, height):
        return ""

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#3a4146"}, on)

    def gear(self, letter, width, height, theme, chosen):
        size = height * (.60 if height > 50 else .72)
        if not chosen:
            return words(letter, (0, 1), size, "#8fa3c0" if not theme["shines"] else "#4c5c78", 0, 600)
        edge = 5
        return shining(rect(-width * .5 + edge, -height * .5 + 3, width - 2 * edge, height - 6, fill="#ffc52e", rx=5)) + words(letter, (0, 1), size * 1.06, "#141617", 0, 700)

    def wheel(self, width, height, theme, face):
        if face == "sign":
            return ""
        s = Forge((width, height), dict(self.light(theme), eye="500."), {"card": kind("#212426", 0, .42, .25)}, exposure=1.0)
        gap = max(1, width * .035)
        for top, tall in ((1, height / 2 - 1.6), (height / 2 + .6, height / 2 - 1.6)):
            s.box(gap, top, width - 2 * gap, tall, -3, 3 if top == 1 else 1.6, "card", max(1.2, width * .06), .8)
        for x in (0, width * .94):
            s.box(x, height * .43, width * .06, height * .14, -3, 5, "steel", .6, .5)
        return shown(s.picture(f"card-{width}-{'Night' if theme['shines'] else 'Day'}", 80), 0, 0, width, height)

    def number(self, sign, width, height, theme, face):
        if face == "sign":
            return words("\u2212" if sign == "-" else sign, (0, height * .12), height * .80, "#16181a", 0, 600, stretch=84)
        return words("\u2212" if sign == "-" else sign, (0, height * .03), height * .84, {"yellow": "#f5c236", "tenth": theme["amber"]}.get(face, "#f3f0e4"), 0, 600, stretch=80) + rect(-width / 2, -.8, width, 1.6, fill="#050606", opacity=.85)

    def hands(self, layout, theme):
        r = (CLOCK if layout.name == "full" else PANEL_CLOCK)[1]
        return {"SpeedNeedle": hand(f"station-{r}-{theme['shines']}", r * .87, r * .085, r * .062, self.light(theme), "#131313", "dark steel", None, .25, .62)} | stops(r, self.light(theme), "#b3201a")

    def scene_for(self, layout, theme):
        """The coach with its cards, and the line ahead of it. On the narrow screen both lie in one window."""
        (coach, line), light = WINDOWS[layout.name], self.light(theme)
        behind, marks = line_window(line, light, theme["shines"])
        car, opened = coach_window(coach, light, theme["shines"])
        around = lambda size: (-size[0] // 2, -size[1] // 2, *size)
        return Scene(self.shapes(theme), behind, car, opened, marks, area=around(line), doors_area=around(coach))


if __name__ == "__main__":
    Station().main(*sys.argv[1:])
