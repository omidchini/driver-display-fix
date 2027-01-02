"""The round window for the doors: one picture with all doors shut, and for each door the piece that changes once it is open."""
import math
from drawing import circle, rect, type_
from forge import Forge, kind, shown, v2
from vintage_pictures import point

RUSTY = "float w=cloud(p.xy*.03); m.colour*=.8+.4*w; float v=cloud(p.xy*.12+3.); if(v>.74){ m.colour=vec3(.17,.09,.05); m.coat=0.; }"
KINDS_HERE = {"handle": kind("#f2cf78", .45, .42, .35), "lit red": kind("#c01008", 0, .16, .8, more="m.shine=vec3(.92,.022,.010);"), "white enamel": kind("#f1ede0", 0, .16, .9, painted=True),
              "sea steel": kind("#7d8d85", 0, .40, .35, more=RUSTY), "black iron": kind("#17181a", .5, .38, .3), "chrome 2": kind("#e6e8ea", 1, .07), "ivory key": kind("#eee6cf", 0, .22, .7, painted=True)}


def windows(name, light, night, draw, areas, extra=None, passes=90):
    """`draw(scene, open doors)` draws 400 x 400 points; `areas` says for each door which box of them (middle, width, height) changes."""
    def picture(opened, tag):
        s = Forge((400, 400), light, KINDS_HERE | (extra or {}), glows=1.0 if night else .7)
        s.lit = night
        draw(s, opened)
        return s.picture(f"doors-{name}-{tag}-{'Night' if night else 'Day'}", passes)
    clip = f"doors{name}"
    whole = lambda where: shown(where, -100, -100, 200, 200)
    closed = f'<clipPath id="{clip}"><circle r="100"/></clipPath><g clip-path="url(#{clip})">{whole(picture((), "shut"))}</g>'
    piece = lambda door, x, y, w, h: f'<clipPath id="{clip}{door}">{rect((x - w / 2) / 2 - 100, (y - h / 2) / 2 - 100, w / 2, h / 2)}</clipPath><g clip-path="url(#{clip})"><g clip-path="url(#{clip}{door})">{whole(picture((door,), door))}</g></g>'
    return closed, {door: piece(door, *area) for door, area in areas.items()}


def text(s, written, x, y, size, colour="#1b1b1b"):
    s.print(type_(written, (x, y), size, colour, 700, 100, 1), shines=s.lit)


SHORT = {"hood": "H", "left_front": "FL", "right_front": "FR", "left_back": "RL", "right_back": "RR", "trunk": "T"}


AT = {"hood": (200, 66), "left_front": (104, 150), "right_front": (296, 150), "left_back": (104, 250), "right_back": (296, 250), "trunk": (200, 334)}


def ball(s, x, y, r, name, z=0, flat=1.0):
    s.add(f"(length(vec3(q-{v2(x, y)},(p.z-({z:.1f}))*{flat:.2f}))-{r:.1f})*{.9 / max(flat, 1):.2f}", name, (x, y))


def bar(s, x, y, long, wide, angle, low, high, name, back=0, soft=2):
    a = math.radians(angle)
    u, w = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    at = lambda along, side: (x + u[0] * along + w[0] * side, y + u[1] * along + w[1] * side)
    s.poly([at(-back, -wide / 2), at(long, -wide / 2), at(long, wide / 2), at(-back, wide / 2)], low, high, name, .8, soft)


def cocks(s, o):
    s.board("cast iron", "cloud(q*.04)*3.+cells(q*.09)*1.5")
    for a, b in (((200, -20), (200, 420)), ((60, 150), (340, 150)), ((60, 250), (340, 250))):
        s.pipe([a, b], 13, "copper", 15)
    for k, (x, y) in AT.items():
        on, upright = k in o, k in ("hood", "trunk")
        for d in (-24, 24):
            s.nut(x + (0 if upright else d), y + (d if upright else 0), 40, 13, upright, "brass", 16)
        ball(s, x, y, 25, "old brass", 16, 1.0)
        s.disc(x, y, 12, 30, 52, "brass", 3)
        angle = (0 if upright else 90) + (90 if on else 0)
        bar(s, x, y, 54, 22, angle, 44, 60, "lit red" if on else "handle", 46, 7)


def taps(light, night):
    return windows("taps", light, night, cocks, {door: (*at, 104, 104) for door, at in AT.items()})


KEYS = {"left_front": (120, 155), "right_front": (280, 155), "left_back": (120, 245), "right_back": (280, 245), "hood": (200, 68), "trunk": (200, 332)}


def keys(light, night):
    """Ivory keys as on a jukebox. The key of an open door is pressed and lit."""
    def draw(s, opened):
        s.board("black iron", "cloud(q*.05)")
        for door, (x, y) in KEYS.items():
            on, w, h = door in opened, 144, 72
            s.box(x - w / 2 - 7, y - h / 2 - 7, w + 14, h + 14, 0, 12, "chrome 2", 11, 4)
            s.box(x - w / 2, y - h / 2, w, h, 4, 14 if on else 30, "ivory key", 10, 7)
            s.print(rect(x - w / 2, y - h / 2, w, h, fill="#c8140a" if on else "#eee6cf" if not night else "#b98a4e"))
            text(s, SHORT[door], x, y + 1, 54, "#ffffff" if on else "#5e0d0b")
            if on:
                s.glow += rect(x - w / 2, y - h / 2, w, h, fill="#d01a10") + type_(SHORT[door], (x, y + 1), 54, "#ffffff", 700, 100, 1)
            elif night:
                s.glow += rect(x - w / 2, y - h / 2, w, h, fill="#7a5226") + type_(SHORT[door], (x, y + 1), 54, "#2a0603", 700, 100, 1)
    return windows("keys", light, night, draw, {door: (*at, 162, 90) for door, at in KEYS.items()})


def hatch_plate(light, night):
    """The painted hull with a screwed plate. The lamps round it stay a drawing."""
    def draw(s, opened):
        s.board("sea steel", "cells(q*.02)*2.+cloud(q*.2)*.8")
        s.box(111, 166, 178, 106, 0, 8, "white enamel", 6, 2)
        s.print(rect(107, 162, 186, 114, fill="#e9e3d0" if not night else "#2a0c08"))
        text(s, "HATCHES", 200, 208, 34, "#a8180f" if not night else "#c23a26")
        text(s, "SHUT TO DIVE", 200, 245, 19.5, "#1b1b1b" if not night else "#c23a26")
        if night:
            s.glow = rect(107, 162, 186, 114, fill="#200906") + type_("HATCHES", (200, 208), 34, "#b8361f", 700, 100, 1) + type_("SHUT TO DIVE", (200, 245), 19.5, "#b8361f", 700, 100, 1)
        for x, y in ((121, 176), (279, 176), (121, 262), (279, 262)):
            s.screw(x, y, 5, 8, "steel", x)
    return windows("hatches", light, night, draw, {})[0]


PORTS = {door: (200 + 118 * math.sin(math.radians(turned)), 200 - 118 * math.cos(math.radians(turned))) for door, turned in (("hood", 0), ("right_front", 60), ("right_back", 120), ("trunk", 180), ("left_back", 240), ("left_front", 300))}


def portholes(light, night):
    """Six small brass portholes in a ring, the bow at the top. Behind the glass of an open door shines a red lamp."""
    def draw(s, opened):
        s.board("white enamel", "cloud(q*.05)*.5")
        s.print(rect(0, 0, 400, 400, fill="#e9e3d0" if not night else "#c08a4a"))
        if night:
            s.glow += rect(0, 0, 400, 400, fill="#6b4a22")
        s.ring(200, 200, 30, 44, 0, 10, "brass", 3)
        s.disc(200, 200, 31, 0, 8, "brass", 6)
        s.screw(200, 200, 13, 9, "old brass", 30)
        for door, (x, y) in PORTS.items():
            on = door in opened
            s.ring(x, y, 41, 55, 0, 16, "brass", 4)
            for turn in range(6):
                s.screw(*point((x, y), 48, turn * 60 + 30), 4, 16, "old brass", turn * 40)
            s.disc(x, y, 42, 0, 5, "white enamel", 1)
            s.print(circle(x, y, 43, fill="#d01a10" if on else "#0d161d"))
            text(s, SHORT[door], x, y + 1, 38, "#ffffff" if on else "#e6d9b8")
            if on:
                s.glow += circle(x, y, 43, fill="#d01a10") + type_(SHORT[door], (x, y + 1), 38, "#ffffff", 700, 100, 1)
            elif night:
                s.glow += circle(x, y, 43, fill="#05080b") + type_(SHORT[door], (x, y + 1), 38, "#8a6a3a", 700, 100, 1)
    return windows("ports", light, night, draw, {door: (*at, 112, 112) for door, at in PORTS.items()})
