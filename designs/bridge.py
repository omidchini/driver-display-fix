"""The wheelhouse of an old ship with real light: painted steel with rivets, teak planks, heavy brass and an engine telegraph."""
import sys
from assembly import FULL, PANEL, Wheels
from bench import SPEEDS, Dial, RedScale
from door_windows import portholes
from drawing import SHADOW, arc, circle, light, linear, path, placed, radial, rect, shining, ticks, wedge, written
from drawn_look import DrawnLook, Hand, Layout, doors
from forge import Forge, Real, SHADE, brighter, hand, kind, v2, with_shadow
from round_window import Scene
from scope import beam, coast, echo, glass_of, noise, own_ship
from vintage_pictures import point, walnut

WHEELS = Wheels("bridge", {"speed": (45, 70), "panel_speed": (31, 48), "drum": (24, 40), "plate": (23, 34), "outside": (24, 36), "limit": (22, 34), "tiny": (13, 23), "panel": (17, 26), "panel_plate": (21, 32), "panel_limit": (21, 32)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .45), "TripCounter": (4, "dot", .45)})
NIGHT = brighter(dict(light1="-.50,-.70,.66", size1=".45,.12", colour1="2.0,1.5,.95", light2=".94,-.05,.55", size2=".08,.5", colour2=".75,.95,1.4", room=".010,.011,.014", ceiling=".12,.085,.05", eye="900."), 1.7)
DAY = dict(light1="-.50,-.70,.66", size1=".55,.20", colour1="5.6,5.4,5.0", light2=".94,-.05,.55", size2=".10,.6", colour2="2.8,3.1,3.6", room=".055,.058,.062", ceiling=".70,.71,.70", eye="900.")
WALLS = {"full": ((424, 600), (24, 488, 1112, 1576)), "panel": ((500, 600), (12, 564))}
# Brass that is polished by hand: bright where the cloth goes, brown and a little green where it does not reach.
TARNISHED = "float w=cloud(p.xy*.03+3.), v=cloud(p.xy*.16+8.), fine=cloud(p.xy*.7); m.colour*=.62+.42*w+.10*fine; float old=smoothstep(.46,.78,.6*v+.5*w); m.colour=mix(m.colour,vec3(.20,.115,.045),.55*old); m.rough+=.20*old+.10*fine;"
WORN_BRASS = kind("#c08f4c", 1, .24, grain=1, amount=.16, more=TARNISHED)
CAST_BRASS = kind("#a87c42", 1, .36, more=TARNISHED + " m.rough+=.08*v;")
# A flat plate mirrors the room: light from above on one side, dark on the other.
ETCHED_BRASS = kind("#d9ad68", .55, .34, grain=4, amount=.10, painted=True, more=TARNISHED + " m.colour*=1.18+.34*sin(p.x*.021+p.y*.034+.6);")
PAINTED = "float w=cloud(p.xy*.012); float v=cloud(p.xy*.09+4.); m.colour*=.72+.55*w; m.rough+=.18*v;"


def weathered(spots, edges, bottom):
    """Paint on steel that has seen the sea: rust with a dark core, a halo and a run below it, and green growth where water stays."""
    found = "float grain_=cloud(p.xy*.17+4.), run=noise(vec2(p.x*.55,p.y*.035)), core=0., stain=0.;"
    for x, y, r, far in spots:
        found += (f"{{ vec2 d=p.xy-vec2({x:.1f},{y:.1f}); float e=length(d*vec2(1.,.8))+(grain_-.5)*{r * 1.9:.2f}; core=max(core,smoothstep({r:.2f},{r * .55:.2f},e)); stain=max(stain,.75*smoothstep({r * 2.1:.2f},{r * .7:.2f},e));"
                  f" float away=abs(d.x+(noise(vec2(d.y*.05,{x:.1f}))-.5)*{r * .8:.2f}); stain=max(stain,step(0.,d.y)*smoothstep({r * .95 + .8:.2f},0.,away)*smoothstep({far:.1f},0.,d.y)*(.35+.75*run)); }}")
    most = f"smoothstep({bottom - 78:.1f},{bottom - 4:.1f},p.y)*.62"
    for x in edges:
        most = f"max({most},.40*exp(-abs(p.x-{x:.1f})/4.5)*smoothstep(40.,{bottom:.1f},p.y+60.*run))"
    return (PAINTED + found + f" float growth=smoothstep(.16,.52,{most}+.55*cloud(p.xy*vec2(.055,.035)+21.)-.27)*(.55+.6*noise(p.xy*.45));"
            " m.colour=mix(m.colour,vec3(.050,.085,.030),clamp(growth*.80,0.,.85)); m.coat*=1.-.8*clamp(growth,0.,1.); m.rough+=.25*growth;"
            " m.colour=mix(m.colour,vec3(.185,.072,.016),clamp(stain,0.,1.)*.86); m.coat*=1.-.7*clamp(stain,0.,1.);"
            " if(core>.35){ m.colour=mix(vec3(.060,.024,.014),vec3(.215,.078,.028),noise(p.xy*.42)); m.coat=0.; m.rough=.80; }")


RUST = {"full": ((41, 110, 9, 120), (15, 286, 4, 45), (66, 396, 12, 30), (60, 26, 6, 60), (54, 204, 2.2, 22), (479, 66, 3, 34), (505, 154, 10, 150), (468, 338, 5, 60), (533, 396, 15, 25), (548, 36, 4, 60), (522, 262, 2.2, 16), (1129, 66, 12, 135), (1103, 242, 3, 34), (1152, 334, 8, 70), (1088, 398, 6, 24), (1072, 30, 2.6, 34),
                 (1146, 178, 2.2, 24), (1567, 198, 10, 140), (1585, 66, 4, 55), (1588, 392, 14, 30), (1556, 22, 5, 60), (452, 20, 2.4, 40), (1184, 408, 3, 14), (420, 410, 3, 12)),
        "panel": ((29, 242, 7, 90), (72, 214, 2.4, 26), (104, 318, 10, 40), (8, 330, 4, 50), (547, 198, 5, 80), (500, 262, 9, 84), (470, 338, 2.6, 24), (568, 330, 6, 50), (172, 484, 9, 14), (186, 388, 3, 30), (404, 384, 6, 60), (398, 488, 11, 10), (142, 14, 5, 46), (432, 12, 3, 44), (96, 170, 2, 18), (520, 226, 2, 14))}


def seasoned(nails, top, bottom, width):
    """Planks after many years at sea: each with its own shade, silver-grey where the sun got at them, green along the gaps and in the corners."""
    found = (f"float row=floor((p.y-{top:.1f})/44.), inside=abs(fract((p.y-{top:.1f})/44.)-.5)*44., gap=22.-inside; m.colour*=.80+.42*hash(vec2(row,7.));"
             " float lum=dot(m.colour,vec3(.3,.55,.15)), bleached=smoothstep(.36,.68,cloud(vec2(p.x*.0075+row*3.7,p.y*.03)+5.)); m.colour=mix(m.colour,lum*vec3(1.42,1.36,1.24)+.012,bleached*.66); m.coat*=1.-.9*bleached; m.rough+=.30*bleached;"
             " float crack=smoothstep(.70,.86,noise(vec2(p.x*.035+row*9.,p.y*.95))); m.colour*=1.-.50*crack*(.35+.65*bleached);"
             " float damp=cloud(vec2(p.x*.030,p.y*.05)+31.); m.colour*=1.-.45*smoothstep(7.,0.,gap)*smoothstep(.35,.65,damp);"
             f" float corner=max(smoothstep(230.,0.,p.x),smoothstep({width - 230:.1f},{width:.1f},p.x)), low=smoothstep({top + 60:.1f},{bottom:.1f},p.y);"
             " float moss=smoothstep(.30,.72,damp*.95+.42*exp(-gap/6.)+.16*corner+.16*low-.22)*(.55+.6*noise(p.xy*vec2(.22,.6)));"
             " m.colour=mix(m.colour,vec3(.080,.105,.026),clamp(moss,0.,1.)*.74); m.coat*=1.-.8*clamp(moss,0.,1.); m.rough+=.2*clamp(moss,0.,1.); float iron=0.;")
    for x, y, far in nails:
        found += f"{{ vec2 d=p.xy-vec2({x:.1f},{y:.1f}); iron=max(iron,smoothstep(8.5,3.,length(d))*.8); iron=max(iron,step(0.,d.y)*smoothstep(4.6,.6,abs(d.x+(noise(vec2(d.y*.08,{x + y:.1f}))-.5)*2.4))*smoothstep({far:.1f},0.,d.y)*(.45+.7*noise(vec2(p.x*.9,p.y*.05)))); }}"
    return found + " m.colour=mix(m.colour,vec3(.115,.034,.008),clamp(iron,0.,1.)*.88);"


NAILS = {"full": ((600, 446, 26), (600, 490, 58), (600, 534, 14), (600, 578, 20), (1000, 446, 50), (1000, 490, 18), (1000, 534, 40), (1000, 578, 16)), "panel": ((16, 522, 46), (16, 566, 20), (560, 522, 18), (560, 566, 26))}
SPEED_DIAL, TELEGRAPH, BATTERY_DIAL, CLOCK = ((800, 268), 228), ((256, 212), 170), ((1344, 212), 170), ((1282, 508), 56)


def along(reach, share):
    return -reach + 2 * reach * share


SPEED, POWER, BATTERY = 132, 130, 120
MOST_SPEED, MOST_POWER = 240, 84


def on_speed(value):
    return along(SPEED, value / MOST_SPEED)


SERIF, GEOMETRIC = "Garamond", "Josefin"


def serif(text, at, size, colour, turned=0):
    return written(text, at, size, colour, SERIF, 700, turned=turned)


def capitals(text, at, size, colour, spacing=1.0, turned=0):
    """The capitals of this font stand high in their line."""
    return placed(written(text, (0, size * .09), size, colour, GEOMETRIC, 700, spacing), *at, 1, turned)


ORDERS = (22, 58, 94, 130), ("SLOW", "HALF", "FULL")
THEMES = {
    "Day": dict(hot="#cf1d17", steel="#1f3d57", low="#0f2436", light=1.0, shade=0, rivet="#4c6b84", shine=.35, brass=("#fff3bf", "#a8792c", "#f3d683", "#6e4a14", "#dcb65c"), wood=(168, 104, 52), dial=("#fffdf4", "#e9e2cc"), bright=.72, ink="#15202b",
                red="#c21f1c", green="#1c7a4c", charge="#1c7a4c", drive="#c21f1c", engraved="#3b2607", enamel="#3b2607", hand="#15202b", ivory="#fff8e6", card="#15202b", card_ink="#fff8e6", sky=("#7fb6cf", "#cfe6e6"), sea=("#2f6f8a", "#123f57"), glint="#fff2b8", sun=.8, glass=".5", body="#ffffff", shines=False),
    "Night": dict(hot="#a30d07", steel="#0a141d", low="#04090e", light=.42, shade=.55, rivet="#1a2a38", shine=.12, brass=("#8a7440", "#3a2a10", "#7a6231", "#1f1507", "#5d4820"), wood=(42, 25, 12), dial=("#d2954a", "#54300f"), bright=.55, ink="#1a0d03",
                  red="#8d0f0c", green="#0f4a2c", charge="#1a0d03", drive="#1a0d03", engraved="#0f0903", enamel="#ffc06a", hand="#1a0d03", ivory="#e6a650", card="#0c0805", card_ink="#ffc06a", sky=("#0a1626", "#15283c"), sea=("#0a1a2a", "#040a12"), glint="#ffd98a", sun=.95, glass=".16", body="#d99a48", shines=True),
}
FULL_PLATES = {"TOTAL KM": (155, 439, 214, 62), "TRIP KM": (155, 515, 214, 62), "OUTSIDE \u00b0C": (1352, 475, 96, 66)}
PANEL_SPEED_DIAL, PANEL_TELEGRAPH, PANEL_BATTERY_DIAL = ((288, 196), 158), ((92, 412), 66), ((484, 412), 66)
PANEL_PLATES = {"TRIP KM": (213, 438, 150, 54), "OUTSIDE \u00b0C": (32, 517, 108, 58), "RANGE KM": (436, 517, 108, 58)}
TENTH, SIGNAL = "#ff6a4a", "#d3201c"


def rivet(x, y, theme):
    return circle(x + 1, y + 2, 7, fill="#0007") + circle(x, y, 6, fill=theme["rivet"]) + circle(x - 2, y - 2, 2.5, fill="#fff", opacity=theme["shine"])


class Bridge(RedScale, Real, DrawnLook):
    sidebar_trim = "brass"
    name, title, fonts, themes, wheels = "bridge", "SHIP'S BRIDGE", {SERIF: "garamond.ttf", GEOMETRIC: "josefin.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {2 * SPEED} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {2 * BATTERY}"
    room_for_light, limit_to_the_end = 7, True
    front, quiet, mark = "#f3d683", "#dcb65c", "#ff6a4a"
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 382), "speed"), PowerCounter=((256, 330), "drum"), Battery=((1344, 274), "drum"), RangeCounter=((1344, 344), "plate"), Odometer=((262, 477), "plate"),
                                              TripCounter=((262, 553), "plate"), Outside=((1400, 514), "outside"), SpeedLimit=((800, 467), "limit")),
                  {"low": (410, 476), "side": (468, 476), "high": (410, 540), "fog": (468, 540), "hold": (1090, 476), "wheel": (1148, 476), "belt": (1090, 540), "brake": (1148, 540)}, 20, {"left": (506, 92), "right": (1094, 92)}, 30, (738, 434, 124, 66),
                  (694, 532, 53, 56), ((1522, 508), 60), (78, 508), {"SpeedNeedle": (SPEED_DIAL[0], -SPEED), "PowerNeedle": (TELEGRAPH[0], -POWER), "BatteryNeedle": (BATTERY_DIAL[0], -BATTERY), "HourHand": (CLOCK[0], 0), "MinuteHand": (CLOCK[0], 0)},
                  warnings={"snow": (526, 476), "battery": (526, 540), "cup": (1032, 476), "tire": (1032, 540)}, warning_radius=20)
    instruments = {"full": (SPEED_DIAL, TELEGRAPH, BATTERY_DIAL, FULL_PLATES), "panel": (PANEL_SPEED_DIAL, PANEL_TELEGRAPH, PANEL_BATTERY_DIAL, PANEL_PLATES)}

    def shapes(self, theme):
        whole = 'x="0" y="0" width="100%" height="100%"'
        paint = (f'<filter id="paint" {whole}><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="9" result="n"/><feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="{theme["light"]}" lighting-color="#fff">'
                 '<feDistantLight azimuth="235" elevation="62"/></feDiffuseLighting></filter>')
        fall = f'<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="{theme["low"]}" stop-opacity=".8"/></linearGradient>'
        rail = '<linearGradient id="rail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>'
        glass = f'<linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{theme["glass"]}"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/></linearGradient>'
        brass = theme["brass"]
        return ("<defs>" + linear("brass", *brass, to="x2='.6' y2='1'") + linear("other_brass", *reversed(brass), to="x2='.6' y2='1'") + radial("dial", (0, theme["dial"][0], 1), (theme["bright"], theme["dial"][0], 1), (1, theme["dial"][1], 1))
                + linear("sky", *theme["sky"]) + linear("sea", *theme["sea"]) + light("weak", 2.4) + SHADOW + paint + rail + fall + glass + "</defs>") + SHADE

    def number(self, sign, width, height, theme, face):
        return serif("\u2212" if sign == "-" else sign, (0, -height * .01), width * 1.66, {"tenth": TENTH, "sign": theme["ink"]}.get(face, theme["card_ink"]))

    passes = 130
    panel = Layout('panel', PANEL,
                  counters=WHEELS.places(Speed=((288.5, 275), 'panel_speed'), PowerCounter=((91.5, 455.5), 'tiny'), Battery=((483.5, 445.5), 'tiny'), TripCounter=((288.5, 472), 'panel'), Outside=((85.5, 554), 'panel_plate'), RangeCounter=((489.5, 554), 'panel_plate'), SpeedLimit=((288.5, 341), 'panel_limit')),
                  lamps={'low': (216, 523), 'side': (264, 523), 'high': (312, 523), 'fog': (360, 523), 'hold': (216, 571), 'wheel': (264, 571), 'belt': (312, 571), 'brake': (360, 571)},
                  lamp_radius=16,
                  turns={'left': (38, 166), 'right': (538, 166)},
                  turn_radius=24,
                  limit=(235, 311, 107, 60),
                  gears=(208, 389, 40, 42),
                  window=((507, 69), 56),
                  doors=(69, 69),
                  warnings={'snow': (168, 523), 'battery': (168, 571), 'cup': (408, 523), 'tire': (408, 571)},
                  warning_radius=16,
                  needles={'SpeedNeedle': ((288, 196), -132), 'PowerNeedle': ((92, 412), -130), 'BatteryNeedle': ((484, 412), -120)})

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        speed, power, battery, plates = self.instruments[layout.name]
        (top, bottom), seams = WALLS[layout.name]
        s = Forge(layout.size, self.light(theme), {"hull": kind("#3d5a70", 0, .30, .5, more=weathered(RUST[layout.name], [at for x in seams[:len(seams) // 2] for at in (x + 2, x + 32, width - x - 2, width - x - 32)], top)), "teak": kind("#80502c", 0, .34, .35, painted=True, worn=seasoned(NAILS[layout.name], top, bottom, width)), "nail": kind("#b5673a", .1, .62, more="m.colour*=.55+.9*noise(p.xy*.9);"), "caulk": kind("#0b0a09", 0, .6), "enamel": kind("#f1ead6", 0, .26, .55, painted=True), "card": kind("#10181f", 0, .4, painted=True), "ivory": kind("#fff8e6", 0, .4, .3, painted=True), "engraved": ETCHED_BRASS, "brass": WORN_BRASS, "old brass": kind("#8c6636", 1, .34, more=TARNISHED), "cast brass": CAST_BRASS}, .62 if night else 0)
        s.board("hull", "cloud(q*.02)*1.8+noise(q*.35)*.13")
        shines = dict(shines=night)
        ink, brown = "#15202b", "#0f0a05"
        for left in seams[:len(seams) // 2]:
            for middle, sign in ((left + 17, 1), (width - left - 17, -1)):
                s.add(f"max(ext(box(q-{v2(middle, top / 2 - 10)},{v2(15, top / 2 + 10)},2.),p.z,-6.,3.5,1.5),HO(q))", "hull")
                for away, up in ((-26, 0), (0, 3.5)):
                    s.add(f"max(ball(vec3(q.x-{middle + sign * away}.,mod(q.y,44.)-22.,p.z-({up - 2.8:.1f})),6.2),max(q.y-{top - 16}.,HO(q)))", "hull")
        s.print(f'<g transform="translate(0 {top})">{walnut((158, 96, 48), width, bottom - top)}</g>')
        s.add(f"max(ext({top}.-q.y,p.z,-20.,2.8,.5),HI(q))", "caulk")
        for y in range(top, bottom, 44):
            s.add(f"max(ext(box(q-{v2(width / 2, y + 22)},{v2(width / 2 + 20, 20.4)},3.),p.z,-20.,5.6,2.6),HI(q))", "teak")
        s.add(f"max(length(vec2((q.y-{top - 3}.)*.85,p.z-5.))-8.,{speed[1] * 1.125:.1f}-length(q-{v2(*speed[0])}))", "brass")
        for x, y, _ in NAILS[layout.name]:
            s.add(f"max(length(vec3(q-{v2(x, y)},(p.z-6.5)*1.2))-4.4,3.-p.z)", "nail", (x, y))
        def dial(place, bolts, face="enamel"):
            (x, y), r = place
            s.turned_rim(x, y, r, "cast brass", face, .12, bolts, 11)
            if night and face == "enamel":
                lamp = f'<defs><radialGradient id="lit{round(x)}" cx=".5" cy=".5" r=".5"><stop offset=".25" stop-color="#bd8a4c"/><stop offset=".75" stop-color="#9c6c3a"/><stop offset="1" stop-color="#573719"/></radialGradient></defs>'
                s.print(lamp + circle(x, y, r * .985, fill=f"url(#lit{round(x)})"), shines=True)
        for place, bolts in ((speed, 12), (power, 8), (battery, 8)) + (((CLOCK, 6),) if full else ()):
            dial(place, bolts)
        middle, r = speed
        size, rose = 30 if full else 20, ""
        for wind in range(8):
            tip = -r * (.44 if wind % 2 == 0 else .30)
            rose += placed(path(f"M0 {tip}L{r * .045} {-r * .06}L0 0Z", fill=ink) + path(f"M0 {tip}L{-r * .045} {-r * .06}L0 0Z", fill="none", stroke=ink), *middle, 1, wind * 45)
        s.print(f'<g opacity=".20">{rose}' + "".join(circle(*middle, r * at, fill="none", stroke=ink) for at in (.34, .47)) + "</g>" + "".join(circle(*middle, r * at, fill="none", stroke=ink, stroke_width=1.4) for at in (.955, .885)), **shines)
        red = "#b3201c" if not night else "#8d0f0c"
        s.print("".join(wedge(middle, r * .885, r * .955, on_speed(v), on_speed(v + 5), ink) for v in range(0, 240, 10)) + ticks(middle, r * .955, r * .845, [on_speed(v) for v in range(0, 241, 20)], r * .012, ink)
                + "".join(serif(v, point(middle, r * .742, on_speed(v)), size, ink) for v in range(0, 241, 20)) + capitals("KM / H", (middle[0], middle[1] - r * .36), size * .52, ink, 2), **shines)
        middle, r = power
        green, (edges, names) = "#1c7a4c" if not night else "#0f4a2c", ORDERS
        drawn = wedge(middle, r * .50, r * .955, -edges[0], edges[0], ink)
        for side in (-1, 1):
            for name, inner, outer in zip(names, edges, edges[1:]):
                start, end = sorted((side * inner, side * outer))
                most, turned = name == "FULL", (start + end) / 2
                drawn += wedge(middle, r * .50, r * .955, start, end, "none" if not most else red if side > 0 else green, f'stroke="{ink}" stroke-width="{2 if full else 1.2}"') + capitals(name, point(middle, r * .74, turned), r * .125, "#fff3da" if most else ink, r * .008, turned + (180 if abs(turned) > 95 else 0))
        drawn += capitals("STOP", point(middle, r * .74, 0), r * .13, "#fff3da", r * .006)
        if full:
            drawn += capitals("CHARGE", (middle[0] - r * .425, middle[1] + r * .70), r * .062, green, .5) + capitals("DRIVE", (middle[0] + r * .425, middle[1] + r * .70), r * .062, red, .5)
        s.print(drawn, **shines)
        s.add(f"(length(vec3(q-{v2(*middle)},(p.z+{r * .62:.1f})*1.1))-{r * .78:.1f})", "brass", middle)
        s.ring(*middle, r * .46, r * .52, -30, 3, "brass", 2)
        for at in range(6):
            s.screw(*point(middle, r * .49, at * 60 + 30), r * .018 + 1, 3, "old brass", at * 40)
        middle, r = battery
        on = lambda share: along(BATTERY, share)
        s.print(arc(middle, r * .91, on(0), on(.15), r * .07, red) + arc(middle, r * .91, on(.15), on(1), r * .07, ink, 'opacity=".16"') + ticks(middle, r * .95, r * .875, [on(i / 50) for i in range(51)] if full else [], 1.2, ink) + ticks(middle, r * .95, r * .83, [on(i / 10) for i in range(11)], 3 if full else 1.6, ink)
                + "".join(serif(v, point(middle, r * .69, on(v / 100)), r * (.135 if full else .19), ink if v else red) for v in range(0, 101, 20 if full else 50)) + capitals("BATTERY %", (middle[0], middle[1] - r * .33), r * (.08 if full else .115), ink, 1.5 if full else .3) + (capitals("RANGE KM", (middle[0], middle[1] + r * .57), r * .062, ink) if full else ""), **shines)
        if full:
            c, r = CLOCK
            s.print(ticks(c, r * .95, r * .89, range(0, 360, 6), 1, ink) + ticks(c, r * .95, r * .83, range(0, 360, 30), 2.4, ink) + "".join(serif(h, point(c, r * .62, h * 30), 20, ink) for h in (12, 3, 6, 9)), **shines)
        a, t, step, tall = layout.gears
        apart = "".join(rect(x, y, w, h, fill="#000", rx=5) for x, y, w, h in [*plates.values(), layout.limit, (a - 12, t, 4 * step + 24, tall)])
        cut = lambda drawn, name: f'<mask id="{name}">{rect(0, 0, width, height, fill="#fff")}{apart}</mask><g mask="url(#{name})">{drawn}</g>'
        s.face, s.glow = cut(s.face, "apart"), cut(s.glow, "apart_too")
        for name in ("Speed", "PowerCounter", "Battery") + (("RangeCounter",) if full else ()):
            x, y, w, h = layout.counters[name][1]
            edge = 7 if name == "Speed" and full else 5 if full else 3.5
            s.slot((x - edge * .8, y, w + edge * 1.6, h), "brass", edge, 3 if full else 1, 4, "card", 7)
            s.print(rect(x - edge, y - 1, w + 2 * edge, h + 2, fill="#10181f"))
            if night:
                s.glow += rect(x - edge, y - 1, w + 2 * edge, h + 2, fill="#000")
        for name, (x, y, w, h) in plates.items():
            big = w > 100
            s.parts.append((f"plate at {x},{y}", "box", (x, y, w, h)))
            s.windows.append((x + 11, y + 22, w - 22, h - 29, 0))
            with s.near(x - 4, y - 4, w + 8, h + 8):
                inner = f"box(q-{v2(x + w / 2, y + 22 + (h - 29) / 2)},{v2((w - 22) / 2, (h - 29) / 2)},2.)"
                s.add(f"ext(max(box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},6.),-{inner}),p.z+H(q)*1.6,-10.,13.,3.4)*.8", "engraved")
                s.add(f"ext({inner}-.5,p.z,-20.,8.5,.3)", "card")
                for sx in (x + 8, x + w - 8):
                    s.screw(sx, y + 11, 3.4 if big else 2.6, 13, "old brass", sx * 7 % 180)
            s.print(rect(x + 3.6, y + 3.6, w - 7.2, h - 7.2, fill="none", rx=4, stroke=brown, stroke_width=.9, opacity=.75))
            s.print(capitals(name, (x + w / 2, y + 12), 11.5 if big else 9.5, brown if not night else "#ffc06a", 1.5 if big else .4), raised=True, **shines)
        x, y, w, h = layout.limit
        band, side = h * .22, w * .18
        s.parts.append(("limit", "box", (x, y, w, h)))
        with s.near(x - 4, y - 4, w + 8, h + 8):
            s.box(x + 1, y + 1, w - 2, h - 2, -14, 21, "engraved", 6, 3.4, "+H(q)*1.6")
            s.box(x + side, y + band, w - 2 * side, h - 2 * band, 4, 22.2, "ivory", 3, .6)
            for sx in (x + side * .52, x + w - side * .52):
                s.screw(sx, y + h / 2, side * .24, 21, "old brass", 20)
        s.print(rect(x + side, y + band, w - 2 * side, h - 2 * band, fill="#fff8e6" if not night else "#d99a48"), **shines)
        s.print("".join(capitals(text, (x + w / 2, y + h / 2 + at * (h - band) / 2), band * .62, brown if not night else "#ffc06a", 1.5) for text, at in (("MAX", -1), ("KM/H", 1))), raised=True, **shines)
        for at in (layout.window[0], layout.doors):
            s.turned_rim(*at, layout.window[1], "cast brass", "black dial", .13, 8, 5)
        a, t, step, tall = layout.gears
        s.box(a - 12, t, 4 * step + 24, tall, -10, 9, "engraved", 8, 2.5)
        s.parts.append(("gears", "box", (a - 12, t, 4 * step + 24, tall)))
        for at in range(4):
            s.ring(a + (at + .5) * step, t + tall / 2, tall * .40, tall * .40 + 3, 0, 12, "brass", 1.4)
            s.disc(a + (at + .5) * step, t + tall / 2, tall * .39, 0, 10.5, "card", 2)
        for places, r in layout.lamp_groups():
            for at in places.values():
                s.well(*at, r - 1, "brass", 9, 5 if full else 3.5)
                s.print(circle(*at, r, fill="#0d1114"))
        return s

    def scale_number(self, text, at, size, colour):
        return serif(text, at, size, colour)

    def bars(self, layout, theme):
        """From the limit on, the black and white edge of the dial turns red."""
        (at, r), full = self.instruments[layout.name][0], layout.name == "full"
        dial = Dial(at, r, SPEEDS, 48, SPEED, 30 if full else 20, .742)
        return {"LimitLine": self.red_scale(dial, (.955, .885), .845, (1.5, r * .012), theme["hot"], band=(.92, r * .07))}

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#57564e"}, on)

    def gear(self, letter, width, height, theme, chosen):
        knob = shining(circle(0, 0, height * .37, fill="#ffb53a")) if chosen else ""
        return knob + written(letter, (0, 1), height * .52, "#1a0d03" if chosen else theme["card_ink"], SERIF, 700, extra="" if chosen else 'opacity=".55"')

    def limit(self, width, height, theme, known):
        band, side = height * .22, width * .18
        return rect(side - width / 2 + 1, band - height / 2 + 1, width - 2 * side - 2, height - 2 * band - 2, fill="none", rx=3, stroke=theme["red"], stroke_width=2) if known else ""

    def wheel(self, width, height, theme, face):
        return ""

    def roundness(self, width, height):
        return ""

    def hands(self, layout, theme):
        light, night = self.light(theme), theme["shines"]
        speed, power, battery = (dial[1] for dial in self.instruments[layout.name][:3])
        def one(name, length, wide, hub, colour, tail=.24, tip=.35):
            return hand(f"bridge-{layout.name}-{name}-{night}", length, wide, hub, light, colour, "brass", None, tail, tip)
        def lever(r):
            half, above, below = round(r * .13) + 4, round(r * .95) + 3, round(r * .13) + 5
            s = Forge((2 * half, above + below), dict(light, eye="500."), {"grip": kind("#6a2c12", 0, .22, .9, more="m.colour*=.7+.6*noise(p.yx*vec2(.9,.06));")}, exposure=1.05)
            e = f"vec3(q.x-{half}.,{above}.-q.y,p.z-5.)"
            s.code.append(f"{{ vec3 c={e}; float w=mix({r * .040:.2f},{r * .022:.2f},clamp(c.y/{r * .9:.1f},0.,1.)); h=U(h,vec2(max(length(c.xz)-w,max(c.y-{r * .86:.1f},-c.y))*.9,{s.of('brass')}.)); float t=clamp((c.y-{r * .82:.1f})/{r * .13:.1f},0.,1.); h=U(h,vec2(max(length(c.xz)-{r * .040:.2f}*(1.-t),max({r * .80:.1f}-c.y,c.y-{r * .95:.1f}))*.8,{s.of('steel')}.)); float g=(c.y-{r * .58:.1f})/{r * .13:.1f}; h=U(h,vec2((length(vec2(length(c.xz),0.))-{r * .062:.2f}*sqrt(max(0.,1.-g*g*g*g)))*.6+max(0.,abs(g)-1.)*{r * .1:.1f},{s.of('grip')}.)); }}")
            s.disc(half, above, r * .12, -2, 12, "brass", 4)
            s.screw(half, above, r * .05, 12, "old brass", 30)
            return with_shadow(s.picture(f"lever-{layout.name}-{night}", 80, cut=True), half, above, below)
        found = {"SpeedNeedle": one("speed", speed * .88, speed * .055, speed * .065, "#15202b" if not night else "#1a0d03"), "PowerNeedle": lever(power), "BatteryNeedle": one("battery", battery * .80, battery * .060, battery * .075, "#15202b" if not night else "#1a0d03")}
        blue = "#15202b" if not night else "#1a0d03"
        return found | ({"HourHand": one("hour", 30, 5.5, 4.5, blue), "MinuteHand": one("minute", 46, 4.5, 4.5, blue)} if layout.name == "full" else {})


    colours = {False: ("#ffb03a", "#fff2cf"), True: ("#ff9a2a", "#ffe3b0")}

    def echo(self, theme, step):
        return echo(*self.colours[theme["shines"]], step)

    def scene(self, theme):
        """A radar: a channel between two coasts, and the car ahead as the echo. The doors are portholes."""
        colour, hot = self.colours[theme["shines"]]
        behind = glass_of(f"radar-{'Night' if theme['shines'] else 'Day'}", self.light(theme), colour, .75, depth=6) + f'<g opacity=".32">{coast(hot, 3)}{coast(colour, 5)}</g>' + noise(colour, 8, 70, 14) + own_ship(hot)
        return Scene(self.shapes(theme), behind, *portholes(self.light(theme), theme["shines"]), echoes=[self.echo(theme, step) for step in range(1, 8)], beam=beam(colour, hot))


if __name__ == "__main__":
    Bridge().main(*sys.argv[1:])
