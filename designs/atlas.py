"""Builds the atlas look, an old folded star chart on a table with brass instruments lying on it, into build/atlas/ui from the maker's own screens.
A small sun travels around the ring with the speed, and the real moon fills up with the battery.

Usage: python designs/atlas.py <the display's own ui folder> <Chrome program>
"""
import math
import sys

from assembly import FULL, Wheels
from drawing import SHADOW, arc, circle, kilowatts_at, light, linear, path, placed, point, radial, rect, scattered, ticks, written
from drawn_look import Bars, Column, DrawnLook, Hand, Layout, two_rows
from forge import SHADE, Forge, Real, brighter, kind, shown, v2, with_shadow
from moon import phase
from round_window import Scene
from too_fast import ICE_NUMBERS, warning_ink

SERIF, SUN_INK = "Garamond", "#1f0a02"
THEMES = {
    "Day": dict(paper="#f4d5a4", ink="#2a2140", cut="#1d1206", dial="#fbeecb", dial_ink="#22305c", soft="#5a6791", card="#fbe9bd", sky="#15234f", star="#ffeec2", line="#f0c66a", digit="#fff4d8", value="#22305c", accent="#b0301a", hand="#22305c", track="#cdbf9a", front="#22305c", shines=False),
    "Night": dict(paper="#46548c", ink="#d9b765", cut="#ffdc94", dial="#24326c", dial_ink="#f0cd80", soft="#d9b765", card="#24326c", sky="#1e2850", star="#ffeec2", line="#d9a94e", digit="#ffe9b4", value="#ffe0a0", accent="#ff5a36", hand="#ffe9b4", track="#1a2450", front="#f0cd80", shines=True),
}
SPEED, POWER, BATTERY = (-135, 270), 118, (-120, 240)
MOST_SPEED, MOST_POWER = 240, 80
PHASES = 21
WHEELS = Wheels("atlas", {"speed": (84, 140), "panel_speed": (55, 94), "total": (19, 40), "small": (17, 36), "clock": (21, 44), "limit": (19, 40), "panel_limit": (16, 34), "panel": (13, 28)},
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


def eclipse(away, radius):
    """Once the sun has passed the moon, a red light shines around it."""
    glow = '<defs><radialGradient id="corona"><stop offset=".40" stop-color="#ff2a16"/><stop offset=".62" stop-color="#ff2a16" stop-opacity=".55"/><stop offset="1" stop-color="#ff2a16" stop-opacity="0"/></radialGradient></defs>'
    return glow + circle(0, -away, radius * 2.45, fill="url(#corona)") + circle(0, -away, radius * 1.12, fill="#1a0503", stroke="#ffb39a", stroke_width=radius * .2)


def moon(x, y, radius, share):
    size = round(2 * radius)
    return shown(phase(size, share), round(x - size / 2, 2), round(y - size / 2, 2), size, size)


def net(size, theme, middle):
    """What is printed on the chart: circles and hours around the pole, the constellations, and the border with its scale."""
    width, height = size
    drawn = "".join(circle(*middle, radius) for radius in range(330, 1000, 95)) + "".join(path("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*point(middle, 300, angle), *point(middle, 1000, angle))) for angle in range(0, 360, 15))
    drawn = f'<g opacity="{.42 if theme["shines"] else .40}" stroke="{theme["ink"]}" fill="none">{drawn}</g>'
    if width > height:
        drawn += "".join(constellation(name, x, y, scale, theme["ink"], theme["ink"], .85) for name, x, y, scale in (("bear", 446, 50, .62), ("hunter", 448, 250, .72), ("swan", 1094, 250, .55)))
    drawn += "".join(rect(edge, edge, width - 2 * edge, height - 2 * edge, fill="none", stroke=theme["ink"], stroke_width=line) for edge, line in ((22, 2.2), (30, .9)))
    steps = "".join(rect(x, y, 10, 4.4, fill=theme["ink"]) for x in range(32, width - 40, 20) for y in (23.6, height - 28)) + "".join(rect(x, y, 4.4, 10, fill=theme["ink"]) for y in range(32, height - 40, 20) for x in (23.6, width - 28))
    return drawn + f'<g opacity=".8">{steps}</g>'


CREASES = {1600: (400, 300), 576: (288, 300), 178: (89, 300)}


def folded(size):
    """How high the paper lies: each field between two folds leans a little, the folds stand up, and the whole sheet has aged."""
    across, down = CREASES[size[0]]
    return (f"float FOLD(vec2 q){{ vec2 c=vec2({across}.,{down}.),e=abs(fract(q/c/2.)-.5)*2.,near=(.5-abs(fract(q/c)-.5))*c; float h=e.x*9.-e.y*7.;"
            " h+=cloud(q*.011)*7.+cloud(q*.05+7.)*1.1; h-=1.3*exp(-near.x/1.6)+1.3*exp(-near.y/1.6); return h*.55; }\n")


def aged(size, night):
    """Paper that was folded for a long time: brown along the folds, rubbed bare on top of them, and stained."""
    across, down = CREASES[size[0]]
    stain, bare = ("vec3(.020,.026,.075)", "vec3(.26,.30,.52)") if night else ("vec3(.30,.165,.055)", "vec3(.80,.70,.52)")
    return (f"vec2 c=vec2({across}.,{down}.),near=(.5-abs(fract(p.xy/c)-.5))*c; float w=cloud(p.xy*.010+3.),v=cloud(p.xy*.045+11.),fine=noise(p.xy*1.3); m.colour*=.80+.36*w+.05*fine;"
            f" vec2 edge=min(p.xy,vec2({size[0]}.,{size[1]}.)-p.xy); float old=.55*smoothstep(.52,.80,.6*w+.45*v)+.42*exp(-min(near.x,near.y)/13.)*(.4+v)+.55*exp(-min(edge.x,edge.y)/34.)*(.35+v);"
            f" m.colour=mix(m.colour,{stain},clamp(old,0.,.72)); float rubbed=exp(-min(near.x,near.y)/1.5)*smoothstep(.35,.62,noise(p.xy*vec2(.23,.21))); m.colour=mix(m.colour,{bare},rubbed*.8);")


ENGRAVED = "float w=cloud(p.xy*.03+3.),v=cloud(p.xy*.16+8.); m.colour*=.74+.36*w; float old=smoothstep(.50,.80,.6*v+.5*w); m.colour=mix(m.colour,vec3(.24,.14,.055),.32*old); m.rough+=.16*old;"
DAY = dict(light1="-.50,-.70,.62", size1=".42,.20", colour1="6.4,6.1,5.6", light2=".94,-.05,.55", size2=".10,.6", colour2="2.6,2.9,3.4", room=".055,.056,.060", ceiling=".66,.66,.64", eye="900.", soft="true")
NIGHT = brighter(dict(light1="-.50,-.70,.62", size1=".42,.12", colour1="2.0,1.5,.95", light2=".94,-.05,.55", size2=".08,.5", colour2=".75,.95,1.4", room=".010,.011,.015", ceiling=".12,.085,.05", eye="900.", soft="true"), 2.3)


def materials(size, theme):
    night = theme["shines"]
    return {"chart": kind(theme["paper"], 0, .86, painted=True, worn=aged(size, night)), "table": kind("#2a1509", 0, .40, .35, more="float g=noise(vec2(p.x*.012+cloud(p.xy*.01)*2.,p.y*.55)); m.colour*=.45+.9*g;"),
            "worked brass": kind("#e0b56a", 1, .27, grain=1, amount=.10, painted=True, more=ENGRAVED), "cast": kind("#cf9f58", 1, .33, more=ENGRAVED), "enamel sky": kind(theme["sky"], 0, .30, .55, painted=True, more="m.colour*=.75+.6*cloud(p.xy*.02);"),
            "ivory": kind(theme["dial"], 0, .34, .35, painted=True, more="m.colour*=.90+.18*cloud(p.xy*.03);"), "card": kind(theme["card"], 0, .70, painted=True, more="m.colour*=.84+.28*cloud(p.xy*.05);"),
            "sun": kind("#f0a834", .55 if not night else .1, .34, .35, painted=True, more="m.shine=vec3(.34,.13,.015);" if night else ""), "pointer": kind(theme["hand"], 0, .26, .8, more=f"m.shine=m.colour*{.55 if night else 0:.2f};"), "gold": kind("#e2b04e", 1, .24)}


def sun(s, x, y, size, high, rays=18, longest=1.67):
    """Cast flames with a ridge, long and short in turn, around a dome."""
    with s.near(x, y, size * longest + 3):
        s.code.append(f"{{ vec2 c=q-{v2(x, y)}; float a=atan(c.x,-c.y),w={2 * math.pi / rays:.5f},l=length(c),k=floor(a/w+.5),s=a-k*w; float longer=mod(abs(k),2.)<.5?1.:0.; vec2 e=l*vec2(cos(s),sin(s));"
                      f" float t=clamp((e.x-{size * .9:.2f})/mix({size * (longest - .9) * .68:.2f},{size * (longest - .9):.2f},longer),0.,1.); e.y+=sin(t*5.2)*{size * .055:.3f}*(1.-longer);"
                      f" float half_={size * .185:.3f}*(1.-t); h=U(h,vec2(max(max(abs(e.y)-half_,max({size:.2f}-e.x,e.x-{size * longest:.2f})),max(p.z-({high:.1f}+half_*.55-abs(e.y)*.9),{high - 14:.1f}-p.z))*.7,{s.of('gold')}.)); }}")
        s.ring(x, y, size * .93, size * 1.06, high - 14, high + size * .13, "gold", size * .055)
        s.add(f"(length(vec3(q-{v2(x, y)},(p.z-({high - size * .72:.2f}))*1.05))-{size * 1.19:.2f})*.8", "sun", (x, y))


def bezel(s, dial, thick, high, face):
    """An instrument that lies on the chart: a turned case with two steps and a bead, and its face inside."""
    (x, y), r = dial
    s.holes.append((x, y, r))
    s.parts.append((f"dial at {round(x)},{round(y)}", "circle", (x, y, r + thick)))
    with s.near(x, y, r + thick + 3):
        s.ring(x, y, r, r + thick, -4, high * .62, "cast", 2.4)
        s.ring(x, y, r, r + thick * .62, -4, high, "worked brass", 2.2)
        s.add(f"torus(vec3(q-{v2(x, y)},p.z-{high:.1f}),{r + thick * .20:.2f},{max(1.4, thick * .15):.2f})", "worked brass", (x, y))
        s.disc(x, y, r + 1, -4, high * .55, face, .3)


def scale_of_speed(dial, theme):
    middle, radius = dial
    drawn = ticks(middle, radius * 1.015, radius * .975, [on_speed(value) for value in range(0, 241, 5)], 1.3, theme["cut"]) + ticks(middle, radius * 1.015, radius * .958, [on_speed(value) for value in range(0, 241, 10)], 2, theme["cut"]) + ticks(middle, radius * 1.015, radius * .945, [on_speed(value) for value in range(0, 241, 20)], 3, theme["cut"])
    for value in range(0, 241, 20):
        angle = on_speed(value)
        drawn += type_(value, point(middle, radius * .888, angle), radius * .098, theme["cut"], turned=angle + (180 if abs(angle) > 100 else 0))
    return drawn


def globe(middle, inner, theme):
    """The sphere of the sky with its circles, inlaid in gold, and stars."""
    x, y = middle
    lines = circle(x, y, inner * .90) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{inner * across}" ry="{inner * down}" transform="rotate({turned} {x} {y})"/>' for across, down, turned in ((.90, .34, 0), (.34, .90, 0), (.90, .30, -23.5)))
    return placed(scattered(2 * inner, 2 * inner, round(inner * 1.3), theme["star"], 11, lambda left, top: math.hypot(left - inner, top - inner) < inner * .96 and not inner * 1.36 < top < inner * 1.86), x - inner, y - inner) + f'<g fill="none" stroke="{theme["line"]}" stroke-width="1.2" opacity=".55">{lines}</g>'


def scale_of_power(dial, theme):
    (x, y), radius = dial
    middle, ink = (x, y), theme["dial_ink"]
    drawn = "".join(circle(x, y, radius * share, fill="none", stroke=ink) for share in (.80, .77))
    drawn += ticks(middle, radius * .94, radius * .89, [on_power(value) for value in range(-80, 81, 4 if radius > 100 else 10)], 1.1, ink) + ticks(middle, radius * .94, radius * .86, [on_power(value) for value in range(-80, 81, 20)], 2.4, ink)
    drawn += arc(middle, radius * .965, on_power(-80), on_power(80), radius * .03, theme["track"])
    drawn += "".join(type_(kilowatts_at(value), point(middle, radius * .655, on_power(value)), radius * .13, ink) for value in range(-80, 81, 40)) if radius > 100 else ""
    return drawn + (type_("POWER", (x, y + radius * .86), radius * .10, ink, 2) if radius > 100 else "")


def sun_of(radius):
    """The number needs more room on a small dial."""
    return radius * (.24 if radius > 100 else .34)


def large_moon(dial):
    """Its place and radius. On a small dial it leaves the number more room."""
    (x, y), radius = dial
    small, high = (.50, .06) if radius > 100 else (.38, .17)
    return x, y - radius * high, radius * small


def orbit(radius):
    """The way of the small moons and their size, as shares of the radius."""
    return (.775, .088) if radius > 100 else (.73, .088)


def small_moons(dial):
    """The way of the moon from new to full."""
    (x, y), radius = dial
    way, size = orbit(radius)
    return "".join(moon(*point((x, y), radius * way, on_battery(step / 8)), radius * size, step / 8) for step in range(9))


TAIL_COLOURS = {False: "#1b2a5e", True: "#ff9a1e"}


def tail(step, grown=0):
    """A piece of the comet's tail, wider the further it is from the comet."""
    y = -36 + step * 18.8
    return arc((0, -70), y + 70, 159, 201, 10 + grown, "{}", 'stroke-linecap="round"')


def raised(drawn, line=0):
    """What stands up as gold wire: the outline of a shape, or the shape itself."""
    return drawn.format("#fff") if not line else f'<g fill="none" stroke="#fff" stroke-width="{line}">{drawn}</g>'


def wired(way, wide):
    """The rim of a band: the wide band, and the narrower one cut out of it."""
    return way(wide).format("#fff") + way(0).format("#000")


OUTLINE = "M" + "L".join(f"{x} {y}" for x, y in BODY) + "Z"
INSIDE = "M-23 -34L23 -34L20 -10V26L23 48H-23L-20 26V-10ZM-33 -12L-20 -10M33 -12L20 -10M-33 20L-20 22M33 20L20 22"
OPEN = {"left_front": [(-33, -30), (-78, -6), (-33, 6)], "right_front": [(33, -30), (78, -6), (33, 6)], "left_back": [(-33, 10), (-78, 34), (-33, 46)], "right_back": [(33, 10), (78, 34), (33, 46)],
        "hood": [(-22, -82), (22, -82), (0, -46)], "trunk": [(-22, 84), (22, 84), (0, 56)]}


def panes(drawn):
    return "".join(path("M" + "L".join(f"{x} {y}" for x, y in corners) + "Z", **drawn) for corners in OPEN.values())


def comet_in_gold():
    return "".join(wired(lambda grown, step=step: tail(step, grown), 3.4) for step in range(7))


def car_in_gold(open_):
    drawn = raised(path(OUTLINE), 4.4) + raised(path(INSIDE), 3) + (raised(panes({}), 4) if open_ else "")
    drawn += "".join(star(x, y, 11, "#fff") for x, y in BODY) + "".join(star(x, y, 7, "#fff") for x, y in ROOF)
    return drawn + ("".join(star(*corners[2 if door in ("hood", "trunk") else 1], 11, "#fff") for door, corners in OPEN.items()) if open_ else "")


class Atlas(Real, DrawnLook):
    sidebar_trim, sidebar_board, passes = "worked brass", "chart", 130
    name, title, fonts, themes, wheels = "atlas", "STAR ATLAS", {SERIF: "garamond.ttf"}, THEMES, WHEELS
    dials = f"speed 0 {MOST_SPEED} {SPEED[1]} power -{MOST_POWER} {MOST_POWER} {2 * POWER} battery 0 100 {BATTERY[1]}"
    room_for_light = 7
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 300), "speed"), PowerCounter=(SUN_DIAL[0], "small"), Battery=((1354, 338), "small"), Odometer=((310, 467), "total"), TripCounter=((310, 548), "small"),
                                              Clock=((1290, 467), "clock"), RangeCounter=((1290, 548), "total"), Outside=((1108, 80), "small"), SpeedLimit=((800, 173), "limit")),
                  {"low": (432, 442), "side": (484, 442), "high": (432, 492), "fog": (484, 492), "hold": (1116, 442), "wheel": (1168, 442), "belt": (1116, 492), "brake": (1168, 492)}, 18, {"left": (558, 538), "right": (1042, 538)}, 27,
                  (752, 124, 96, 96), (684, 410, 58, 72), ((1462, 498), 78), (138, 498),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (RING[0], SPEED[0])), "PowerNeedle": (SUN_DIAL[0], -POWER), "BatteryNeedle": (MOON_DIAL[0], BATTERY[0])},
                  warnings={"snow": (432, 542), "battery": (484, 542), "cup": (1116, 542), "tire": (1168, 542)}, warning_radius=18)
    panel = Layout("panel", (576, 600), WHEELS.places(Speed=((288, 200), "panel_speed"), PowerCounter=(PANEL_SUN_DIAL[0], "panel"), Battery=((478, 506), "small"), TripCounter=((288, 427), "panel"),
                                                      RangeCounter=((478, 569), "panel"), Outside=((98, 569), "panel"), SpeedLimit=((288, 115), "panel_limit")),
                   two_rows(288, 468, 46, 42), 14,
                   {"left": (54, 152), "right": (522, 152)}, 22, (250, 76, 76, 76), (212, 274, 38, 48), ((512, 64), 50), (64, 64),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), (PANEL_RING[0], SPEED[0])), "PowerNeedle": (PANEL_SUN_DIAL[0], -POWER), "BatteryNeedle": (PANEL_MOON_DIAL[0], BATTERY[0])},
                   warnings={"snow": (219, 552), "battery": (265, 552), "cup": (311, 552), "tire": (357, 552)}, warning_radius=14)
    instruments = {"full": (RING, SUN_DIAL, MOON_DIAL, FULL_CARDS), "panel": (PANEL_RING, PANEL_SUN_DIAL, PANEL_MOON_DIAL, PANEL_CARDS)}

    def shapes(self, theme):
        return ("<defs>" + linear("gold", "#f7dd96", "#b07d28", "#eccb74", "#8a5c17", to="x2='.7' y2='1'") + radial("sky", (0, "#1b2c66", 1), (1, "#0a1234", 1)) + radial("sun", (0, "#ffe28a", 1), (.6, "#f0a82e", 1), (1, "#d97b16", 1))
                + radial("halo", (0, theme["star"], .30), (1, theme["star"], 0)) + light("weak", 2.2) + light("strong", 5) + SHADOW + "</defs>") + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        speed, power, battery, cards = self.instruments[layout.name]
        (x, y), radius = speed
        s = Forge(layout.size, self.light(theme), materials(layout.size, theme), 1.0 if night else 0)
        s.folds, shines = folded(layout.size), dict(shines=night)
        s.board("table")
        s.add(f"max(HI(q),ext(box(q-{v2(width / 2, height / 2)},{v2(width / 2 - 9, height / 2 - 9)},3.)+cloud(q*.06)*5.+noise(q*.4)*1.2,p.z-FOLD(q),-4.,3.,.7)*.8)", "chart")
        apart = "".join(circle(*at, r, fill="#000") for at, r in ((speed[0], speed[1] * 1.04), *((at, r * 1.08) for at, r in (power, battery, layout.window, (layout.doors, layout.window[1]))), *((at, r) for places, r in layout.lamp_groups() for at in places.values())))
        printed = f'<mask id="apart">{rect(0, 0, width, height, fill="#fff")}{apart}</mask><g mask="url(#apart)">{net(layout.size, theme, speed[0])}</g>'
        s.print(printed)
        if night:
            s.glow += f'<g opacity=".45">{printed.replace("apart", "apart_too")}</g>'
        bezel(s, (speed[0], radius * 1.03), radius * .065, 22 if full else 15, "worked brass")
        inner = radius * .82
        s.print(scale_of_speed(speed, theme), **shines)
        s.ring(x, y, inner - 2, inner + radius * .022, 0, 17 if full else 12, "cast", 2)
        s.disc(x, y, inner, 0, 14 if full else 10, "enamel sky", .3)
        s.print(globe(speed[0], inner - 3, theme), **shines)
        s.print(type_("KM/H", (x, y + radius * (.36 if full else .33)), radius * .070, theme["line"], 2.5), **shines)
        high = 18 if full else 11
        for dial, face in ((power, "ivory"), (battery, "enamel sky")):
            bezel(s, (dial[0], dial[1]), dial[1] * .085, high, face)
        s.print(scale_of_power(power, theme), **shines)
        sun(s, *power[0], sun_of(power[1]), high)
        (x, y), radius = battery
        s.print(placed(scattered(2 * radius, 2 * radius, round(radius * .6), theme["star"], 7, lambda left, top: math.hypot(left - radius, top - radius) < radius * .95 and not (abs(left - radius) < radius * .45 and top > radius * 1.4)), x - radius, y - radius) + arc((x, y), radius * orbit(radius)[0], on_battery(0), on_battery(1), 1.2, theme["line"], 'opacity=".7"')
                + (type_("BATTERY %", (x, y + radius * .89), radius * .09, theme["line"], 1.5) if full else ""), **shines)
        for name, (x, y, wide, tall) in cards.items():
            edge = 5 if full else 3.5
            s.slot((x - wide / 2 + edge, y - tall / 2 + edge, wide - 2 * edge, tall - 2 * edge), "worked brass", edge, 12 if full else 9, 5, "card", 5)
            s.print(rect(x - wide / 2 + edge - 1, y - tall / 2 + edge - 1, wide - 2 * edge + 2, tall - 2 * edge + 2, fill=theme["card"], rx=5))
            if night:
                s.glow += rect(x - wide / 2 + edge - 1, y - tall / 2 + edge - 1, wide - 2 * edge + 2, tall - 2 * edge + 2, fill="#000", rx=5)
            s.print(type_(name, (x, y - tall * .27), max(10, tall * .165), theme["soft"], 1.6), **shines)
        for at in (layout.window[0], layout.doors):
            bezel(s, (at, layout.window[1]), 7 if full else 5, 15 if full else 10, "enamel sky")
        for places, r in layout.lamp_groups():
            for at in places.values():
                s.well(*at, r - 1, "worked brass", 10, 4.5 if full else 3.5)
                s.print(circle(*at, r, fill="#0d1022"))
        return s

    def background(self, theme, layout):
        return super().background(theme, layout) + small_moons(self.instruments[layout.name][2])

    def cast_sun(self, name, size, theme, longest=1.6):
        """A sun of its own, for whatever moves or lights up."""
        half = round(size * longest) + 3
        s = Forge((2 * half, 2 * half), dict(self.light(theme), eye="500."), materials((1600, 600), theme), exposure=1.1)
        sun(s, half, half, size, 8, 16, longest)
        return shown(s.picture(f"atlas-sun-{name}-{'Night' if theme['shines'] else 'Day'}", 80, cut=True), -half, -half, 2 * half, 2 * half)

    def lamp(self, name, radius, theme, on):
        return Real.lamp(self, name, radius, theme | {"lamp_off": "#5b5a55"}, on)

    def gear(self, letter, width, height, theme, chosen):
        size = min(width * .55, height * .48)
        return self.cast_sun(f"gear-{size:.0f}", size * .66, theme) + type_(letter, (0, 1), size, SUN_INK) if chosen else type_(letter, (0, 1), size, theme["star"], extra='opacity=".55"')

    def limit(self, width, height, theme, known):
        """A crescent that holds the number."""
        half = round(width * .5)
        s = Forge((2 * half, 2 * half), dict(self.light(theme), eye="500."), materials((1600, 600), theme), exposure=1.05)
        c, r = v2(half, half), half - 2
        s.code.append(f"{{ float d=max(length(q-{c})-{r:.1f},{r * .90:.1f}-length(q-{v2(half, half - r * .26)})); h=U(h,vec2(max(max(d,p.z-(7.-abs(d+{r * .10:.1f})*.55)),-p.z-2.)*.8,{s.of('gold')}.)); }}")
        crescent = f'<g opacity="{1 if known else .35}">{shown(s.picture(f"atlas-crescent-{half}-{theme['shines']}", 80, cut=True), -half, -half, 2 * half, 2 * half)}</g>'
        return crescent + type_("MAX", (0, -r * .56), r * .28, theme["star"], 1.5, extra="" if known else 'opacity=".35"')

    def number(self, sign, width, height, theme, face):
        colour = {"sky": theme["digit"], "sun": SUN_INK, "tenth": theme["accent"]}.get(face, theme["value"])
        # In the middle of the sun, a number that is a little low stands out.
        low = {"-": -.11, "+": -.11}.get(sign, -.055) if face == "sun" else .03
        return type_("\u2212" if sign == "-" else sign, (0, height * low), width * 2.05, colour)

    def pointer(self, name, corners, theme, side, above, below):
        s = Forge((2 * side, above + below), dict(self.light(theme), eye="500."), materials((1600, 600), theme), exposure=1.05)
        s.poly([(side + x, above + y) for x, y in corners], -2, 5, "pointer", .2, 1.6)
        return with_shadow(s.picture(f"atlas-{name}-{theme['shines']}", 80, cut=True), side, above, below)

    def hands(self, layout, theme):
        (_, speed), (_, power), (_, battery) = self.instruments[layout.name][:3]
        size, side = speed * .064, round(speed * .13)
        away, above = -speed * .99, round(speed * .99 + side)
        start, collar = sun_of(power) * 1.7, circle(0, away, size * 1.24, fill="url(#gold)")
        return {"SpeedNeedle": Hand(circle(0, away, side, fill="url(#halo)") + placed(self.cast_sun(f"speed-{layout.name}", size, theme), 0, away), side, above, 2),
                "LimitStop": Hand(collar + moon(0, away, size * 1.05, .12), side, above, 2), "LitStop": Hand(eclipse(-away, size), side, above, 2),
                "PowerNeedle": self.pointer(f"power-{layout.name}", [(-power * .024, -start), (-power * .010, -power * .86), (power * .010, -power * .86), (power * .024, -start)], theme, round(power * .05) + 4, round(power * .88), 2),
                "BatteryNeedle": self.wandering_star(battery)}

    def wandering_star(self, radius):
        """It follows the small moons from new to full."""
        size = radius * (.075 if radius > 100 else .10)
        away, side = -radius * (.935 if radius > 100 else .91), round(size) + 4
        return Hand(circle(0, away, side - 1, fill="url(#halo)") + placed(star(0, 0, size, "url(#gold)"), 0, away, 1, extra='stroke="#3a2406" stroke-width=".7"'), side, round(-away) + side, 2)

    def bars(self, layout, theme):
        """The moon turns red when the battery is almost empty."""
        _, power, battery, _ = self.instruments[layout.name]
        x, y, r = large_moon(battery)
        half = round(r) + 2
        left, top = round(x) - half, round(y) - half
        red = f'<g style="isolation:isolate">{moon(x - left, y - top, r, 1)}{circle(x - left, y - top, r, fill="#ff5a2c", style="mix-blend-mode:multiply")}</g>' + '<defs><radialGradient id="eclipsed"><stop offset="0" stop-color="#ff4a1c" stop-opacity=".22"/><stop offset=".7" stop-color="#c81e08" stop-opacity=".30"/><stop offset="1" stop-color="#5a0a02" stop-opacity=".62"/></radialGradient></defs>' + circle(x - left, y - top, r, fill="url(#eclipsed)")
        return {"LowBatteryBar": Bars([((left, top, 2 * half, 2 * half), "eclipsed")], {"eclipsed": red})}

    def warned(self, number, box, colour):
        """Only the temperature stands on a card. By day that is light, and a glow would wash the number out."""
        return warning_ink(number, box, colour) if colour == ICE_NUMBERS and THEMES["Day"]["value"] in number else super().warned(number, box, colour)

    def columns(self, layout, theme):
        x, y, radius = large_moon(self.instruments[layout.name][2])
        half = round(radius) + 4
        drawn = "".join(moon(half, half + 2 * half * step, half - 3, step / (PHASES - 1)) for step in range(PHASES))
        return {"BatteryPictures": Column((x - half, round(y) - half, 2 * half, 2 * half), 2 * half * PHASES, drawn)}

    def enamelled(self, name, theme, wires, enamel, lit, more=lambda s: None):
        """A round window like old jewellery: gold wires on blue enamel, and coloured enamel between them that a lamp shines through."""
        s = Forge((200, 200), dict(self.light(theme), eye="900."), materials((1600, 600), theme), 1.35 if lit else 0, 1.75 if theme["shines"] else 1.1)
        s.board("enamel sky")
        middle = lambda drawn: f'<g transform="translate(100 100)">{drawn}</g>'
        s.print(middle(scattered(200, 200, 60, theme["star"], 23, lambda x, y: math.hypot(x - 100, y - 100) < 92).join(('<g transform="translate(-100 -100)">', "</g>"))))
        s.print(middle(enamel), shines=lit)
        s.heights = f'<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation=".8"/></filter><rect width="200" height="200" fill="#000"/><g filter="url(#soft)">{middle(wires)}</g>'
        s.add("(p.z-H(q)*6.+1.)*.5", "gold")
        more(s)
        where = s.picture(f"atlas-{name}-{'Night' if theme['shines'] else 'Day'}{'-lit' * lit}", 120)
        return f'<clipPath id="round_{name}{lit}"><circle r="100"/></clipPath><g clip-path="url(#round_{name}{lit})">{shown(where, -100, -100, 200, 200)}</g>'

    def scene(self, theme):
        through = lambda picture, name, seen: f'<mask id="{name}" maskUnits="userSpaceOnUse" x="-100" y="-100" width="200" height="200">{seen}</mask><g mask="url(#{name})">{picture}</g>'
        fill = lambda lit: "".join(tail(step).format(TAIL_COLOURS[lit]) for step in range(7))
        dark, shining_ = (self.enamelled("comet", theme, comet_in_gold(), fill(lit), lit, lambda s: sun(s, 100, 29, 11, 6, 14)) for lit in (False, True))
        closed = self.enamelled("car", theme, car_in_gold(False), "", False)
        opened = self.enamelled("doors", theme, car_in_gold(True), panes(dict(fill="#ff1c0c")), True)
        lit_doors = {door: through(opened, door, path("M" + "L".join(f"{x} {y}" for x, y in corners) + "Z", fill="#fff", stroke="#fff", stroke_width=5, stroke_linejoin="round") + star(*corners[2 if door in ("hood", "trunk") else 1], 13, "#fff")) for door, corners in OPEN.items()}
        return Scene(self.shapes(theme), dark, closed, lit_doors, [through(shining_, f"tail{step}", tail(step, 6).format("#fff")) for step in range(7)])

    def bare_sidebar(self, theme, size):
        board = Forge(size, self.light(theme), materials(size, theme))
        board.folds = folded(size)
        board.board("chart", "FOLD(q)")
        board.print(net(size, theme, (89, 300)))
        return board

    front, quiet, mark, behind_chosen = "#22305c", "#22305c", "#b0301a", "#22305c22"


if __name__ == "__main__":
    Atlas().main(*sys.argv[1:])
