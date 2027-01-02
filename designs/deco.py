"""Art Deco with real light: green marble with fine brass lines, fans of pleated ivory enamel, stepped towers with brass edges."""
import sys
import dataclasses
from bench import SPEEDS, Dial, RedScale
from assembly import FULL, PANEL, Wheels
from drawing import arc, icon, kilowatts_at, linear, lines, path, rect, shining, ticks, wedge
from drawn_look import DrawnLook, Layout
from forge import Forge, KINDS, Real, SHADE, brighter, kind, medal, n, v2, with_shadow
from looks import Look
from scenes import HORIZON, SHAFTS, deco, feathers
from vintage_pictures import AMBER, BLUE, point, svg



def title(written, at, size, theme):
    return lines(written, at, size, theme["label"], 10, gap=28)


LOOK, OWN = Look("deco"), "deco"
WHEELS = Wheels(OWN, {"small": (20, 28), "limit": (26, 36), "panel_limit": (23, 34), "medium": (24, 36), "drum": (28, 42), "speed": (38, 50), "large": (58, 82)},
                faces={"Odometer": {6: "white"}, "TripCounter": {4: "white"}, "SpeedLimit": dict.fromkeys(range(3), "enamel")}, between={"Clock": (2, "colon", .46)})
SPEED, POWER, BATTERY = (.69, -82.8), (.88, 0), (1.48, -74)
DIALS = "speed 0 240 {:g} power -84 84 {:g} battery 0 100 {:g}".format(*(round(per * span, 2) for (per, _), span in ((SPEED, 240), (POWER, 168), (BATTERY, 100))))
THEMES = {
    "Day": dict(lacquer=("#12403c", "#0a2a29", "#061b1b"), scale="#c9a45a", scales=.20, face="#fbf1d8", rays=("#e3cd99", "#f5e8c8"), ink="#1c1712",
                brass=("#fff0bd", "#c2923f", "#f7dc98", "#8b6224", "#e2bb68"), needle="#b3261c", hot="#ff4a30", hub=("#14403c", "#07201f"), lit="#f8e9c2", window="#0b1c1b", glow=False,
                label="#e6c989", charging="#2f8f63", chosen="url(#brass)", land="#0a2a29", road="#164b46"),
    "Night": dict(lacquer=("#0d0f10", "#070809", "#030303"), scale="#a57c36", scales=.17, face="#2a1d0c", rays=("#3a2810", "#1d1306"), ink="#ffc766",
                  brass=("#a88645", "#5a3f16", "#98753a", "#35240c", "#79592a"), needle="#ff5a36", hot="#ff5a3c", hub=("#181109", "#120c06"), lit="#ffc766", window="#050403", glow=True,
                  label="#c99a4c", charging="#46d08d", chosen="#ffc766", land="#0c0906", road="#3a2810"),
}
RESTS = {"speed": SPEED[1], "power": -84 * POWER[0], "battery": BATTERY[1]}
FULL_COUNTERS = WHEELS.places(Speed=((800, 390), "large"), PowerCounter=((212, 240), "medium"), Battery=((1388, 240), "medium"), TripCounter=((212, 334), "drum"),
                              Outside=((212, 416), "medium"), RangeCounter=((1388, 334), "medium"), Clock=((1388, 416), "medium"), Odometer=((925, 480), "medium"),
                              SpeedLimit=((800, 305), "limit"))
FULL_LAMPS = {**{name: (round(212 + 46 * at), 508) for at, name in zip((-1.5, -.5, .5, 1.5), ("low", "side", "high", "fog"))},
              **{name: (round(1388 + 46 * at), 508) for at, name in zip((-1.5, -.5, .5, 1.5), ("hold", "wheel", "belt", "brake"))}}
FULL_WARNINGS = {"snow": (189, 553), "battery": (235, 553), "cup": (1365, 553), "tire": (1411, 553)}
FULL_LIMIT, PANEL_LIMIT = (745, 267, 110, 76), (245, 163, 86, 52)
FULL_FANS = {"speed": ((800, 436), 380), "power": ((212, 262), 166), "battery": ((1388, 262), 166)}
PANEL_COUNTERS = WHEELS.places(Speed=((288, 244), "speed"), PowerCounter=((108, 446), "small"), Battery=((468, 446), "small"), TripCounter=((288, 405), "medium"),
                               Outside=((108, 514), "medium"), RangeCounter=((468, 514), "medium"), SpeedLimit=((288, 189), "panel_limit"))
PANEL_LAMPS = {**{name: (round(288 + 40 * at), 469) for at, name in zip((-1.5, -.5, .5, 1.5), ("low", "side", "high", "fog"))},
               **{name: (228 + 40 * at, 509) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}
PANEL_WARNINGS = {name: (228 + 40 * at, 549) for at, name in enumerate(("snow", "battery", "cup", "tire"))}
PANEL_FANS = {"speed": ((288, 274), 232), "power": ((108, 412), 88), "battery": ((468, 412), 88)}
NIGHT = brighter(dict(light1="-.40,-.76,.62", size1=".55,.16", colour1="2.5,1.7,.95", light2=".94,-.10,.50", size2=".10,.6", colour2="1.0,.8,.6", room=".013,.010,.008", ceiling=".14,.095,.055", eye="900."), 2.0)
DAY = dict(light1="-.40,-.76,.62", size1=".55,.16", colour1="7.2,6.9,6.2", light2=".94,-.10,.50", size2=".10,.6", colour2="3.2,3.3,3.5", room=".055,.057,.06", ceiling=".66,.65,.62", eye="900.")


def shapes(theme):
    """The colours every drawing of the look uses."""
    glow = ('<filter id="lit" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" result="far"/><feGaussianBlur in="SourceGraphic" stdDeviation="1.8" result="near"/>'
            '<feMerge><feMergeNode in="far"/><feMergeNode in="near"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    return ("<defs>" + linear("lacquer", *theme["lacquer"], to="x2='.3' y2='1'") + linear("brass", *theme["brass"], to="x2='.7' y2='1'") + linear("hub", *theme["hub"]) + glow
            + '<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="7" stdDeviation="9" flood-color="#000" flood-opacity=".6"/></filter></defs>')


HUBS, HUB, REACH = {380: .46, 232: .52}, .348, .87


def hub_of(radius):
    return radius * HUBS.get(radius, HUB)


def on(scale, value):
    return scale[0] * value + scale[1]


WIRE = ("vec2 bent=p.xy*vec2(.016,.0055)+vec2(cloud(p.xy*.011),cloud(p.xy*.013+7.))*1.7; float band=cloud(bent), fine_=cloud(p.xy*vec2(.035,.012)+band*3.); m.colour*=.45+1.25*band;"
        " float vein=smoothstep(.030,.0,abs(band-.52))*.8+smoothstep(.022,.0,abs(fine_-.50))*.45; m.colour=mix(m.colour,VEIN,clamp(vein,0.,1.)*STRONG);"
        " float d=scales(p.xy); float on=1.-smoothstep(-.4,.5,d); m.colour=mix(m.colour,vec3(.50,.29,.085),on*BRIGHT); m.metal=on*BRIGHT; m.rough=mix(m.rough,.30,on); m.coat*=1.-on;")


def kinds(night):
    dark = "#0f4742" if not night else "#0b1b1a"
    return {"lacquer": kind(dark, 0, .23, .6, more=WIRE.replace("VEIN", "vec3(.42,.60,.50)" if not night else "vec3(.30,.24,.13)").replace("STRONG", ".26" if night else ".12").replace("BRIGHT", ".85" if night else ".42")), "panel": kind("#0c3b37" if not night else "#0a1716", 0, .20, .6, painted=True), "ivory": kind("#f6ead0" if not night else "#2a1d0c", 0, .32, .45, painted=True),
            "alabaster": kind("#f2dfb4" if not night else "#c99a55", 0, .34, .5, painted=True), "gilt": kind("#d9a94e", 1, .17, grain=1, amount=.04), "plaque": kind("#9a2318", 0, .22, .8, painted=True)}


SCALES = """float scales(vec2 q){ float cy=ceil(q.y/46.)*46.; float x=q.x-46.*mod(cy/46.-1.,2.); x=mod(x+46.,92.)-46.; float l=length(vec2(x,cy-q.y));
 return min(abs(l-45.3)-.55,abs(l-33.)-.35); }
float ridges(vec2 q){ float down=ceil(q.y/46.)*46.-q.y,row=ceil(q.y/46.); float x=mod(q.x-46.*mod(row-1.,2.)+46.,92.)-46.,beside=mod(x+92.,92.)-46.; float l=length(vec2(x,down));
 float ends=min(length(vec2(abs(beside)-45.3,46.-down)),length(vec2(abs(beside)-33.,46.-down))),next=abs(length(vec2(beside,down+46.))-45.3);
 return min(min(abs(l-45.3),abs(l-33.)),min(ends,next))-.5; }
"""
RIDGES = "-smoothstep(0.,9.,ridges(q))"  # The brass lines stand a little higher than the marble between them, so that their edges catch the light.
COLOURS = {"low": "#35c877", "side": "#35c877", "high": BLUE, "fog": AMBER, "hold": "#35c877", "wheel": BLUE, "belt": "#ff3b2f", "brake": "#ff3b2f", "snow": "#5fc4ff", "battery": "#ff3b2f", "cup": AMBER, "tire": AMBER, "flat": "#ff3b2f"}


def roundness(width, height):
    shade = "".join(f'<stop offset="{at}" stop-opacity="{dark}"/>' for at, dark in ((0, .7), (.3, .05), (.7, .05), (1, .7)))
    return svg(width, height, f'<defs><linearGradient id="roll" x1="0" y1="0" x2="0" y2="1">{shade}</linearGradient></defs><rect width="{width}" height="{height}" fill="url(#roll)"/>')


def needle_size(radius):
    """Half its width, and how far it reaches from the hub."""
    return round(9 * radius / 396 + 5), round(radius * REACH)


class Deco(RedScale, Real, DrawnLook):
    sidebar_trim = "brass"
    name, title, fonts, wheels, dials, passes = "deco", "ART DECO", {"Saira": "saira.ttf"}, WHEELS, DIALS, 130
    themes = {mode: theme | {"shines": theme["glow"]} for mode, theme in THEMES.items()}
    needles_at = lambda fans: {f"{name.title()}Needle": (centre, RESTS[name]) for name, (centre, _) in fans.items()}
    full = Layout("full", FULL, FULL_COUNTERS, FULL_LAMPS, 19, {"left": (556, 48), "right": (1044, 48)}, 24, FULL_LIMIT, (556, 458, 54, 48), ((1160, 112), 60), (440, 112), needles_at(FULL_FANS), warnings=FULL_WARNINGS, warning_radius=19)
    panel = Layout("panel", PANEL, PANEL_COUNTERS, PANEL_LAMPS, 16, {"left": (150, 34), "right": (426, 34)}, 18, PANEL_LIMIT, (214, 324, 37, 38), ((506, 72), 44), (70, 72), needles_at(PANEL_FANS), warnings=PANEL_WARNINGS, warning_radius=16)

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def shapes(self, theme):
        return shapes(theme) + SHADE

    room_for_light = 3
    limit_is_printed = limit_to_the_end = True

    def scale_number(self, text, at, size, colour):
        return lines(str(text), at, size, colour, 9 if size > 30 else 11, narrow=.74, gap=12)

    def bars(self, layout, theme):
        fans = FULL_FANS if layout.name == "full" else PANEL_FANS
        (hub, r), (left, small) = fans["speed"], fans["power"]
        return {"LimitLine": self.red_scale(Dial(hub, r, SPEEDS, 48, -SPEED[1], 38 * r / 396 + 1, .838, turned=True), (.985, .945), .915, (1.3, 3.4 * r / 396 + .8), theme["hot"], band=(.985, 5 * r / 396 + 1))}

    def columns(self, layout, theme):
        return {}

    def block(self, s, boxes, top, tall, edge):
        """A stepped block with a brass edge, open towards the fan above it."""
        xs = [b[0] for b in boxes]
        right = max(b[0] + b[2] for b in boxes)
        low = max(b[1] + b[3] for b in boxes)
        shape = "1e3"
        for x, y, w, h in boxes:
            shape = f"min({shape},box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},0.))"
        with s.near(min(xs) - edge, top - 2, right - min(xs) + 2 * edge, low - top + edge + 2):
            s.code.append(f"{{ float d={shape}; float open={top:.1f}-q.y; h=U(h,vec2(ext(max(d-.5,open),p.z,-6.,{tall:.1f},.6),{s.of('panel')}.)); h=U(h,vec2(ext(max(abs(d-{edge / 2:.1f})-{edge / 2:.1f},open),p.z,-6.,{tall + 4:.1f},1.6),{s.of('gilt')}.)); }}")
        for x, y, w, h in boxes:
            s.print(rect(x, y, w, h, fill=s.kinds["panel"]["colour"]))

    def fan(self, s, dial, scale, numbers, fine, size, theme, rays, red=None, narrow=.86, written=abs):
        (x, y), r = dial
        k, inner, night = r / 396, hub_of(r), theme["shines"]
        s.parts.append((f"fan at {x},{y}", "box", (x - r * 1.02, y - r * 1.02, 2.04 * r, 1.02 * r)))
        out = r + 13 * k + 3
        with s.near(x - out, y - out, 2 * out, out + 1):
            half = lambda a, b, low, high, name, soft=1.2: s.code.append(f"h=U(h,vec2(ext(max(ring(q-{v2(x, y)},{n(a, b)}),q.y-{y}.),p.z,{n(low, high)},{soft}),{s.of(name, (x, y))}.));")
            half(r + 7 * k + 1, out, -6, 15, "gilt", 2.2)
            half(r + 3 * k, r + 7 * k + 1.5, -6, 2, "black", .5)
            half(r - 1, r + 3 * k + 1, -6, 11, "gilt", 1.4)
            s.code.append(f"{{ vec2 e=q-{v2(x, y)}; float l=length(e); float a=atan(e.x,-e.y); float fold=smoothstep({inner:.1f},{inner + 12 * k:.1f},l)*(1.-smoothstep({r * .705:.1f},{r * .725:.1f},l)); float z=4.+fold*{2.6 * k + 1.6:.2f}*(abs(sin(a*{rays / 2:.1f}))-.2);"
                          f" h=U(h,vec2(max(max(p.z-z,max(l-{r:.1f},{inner - 2:.1f}-l))*.7,max(e.y,-6.-p.z)),{s.of('ivory')}.)); }}")
            half(r * .75 - 2.2 * k - .5, r * .75 + 2.2 * k + .5, 0, 8, "gilt", .9)
            half(r * .725 - .9 * k - .4, r * .725 + .9 * k + .4, 0, 6.5, "gilt", .6)
            half(0, inner - 3 * k, -6, 8, "panel", .6)
            half(inner - 4 * k - 1, inner + 1.5 * k, -6, 13, "gilt", 1.6)
        s.print(wedge((x, y), .1, r, -90, 90, theme["face"]) + "".join(wedge((x, y), inner, r * .74, -90 + ray * 180 / rays, -90 + (ray + 1) * 180 / rays, theme["rays"][ray % 2]) for ray in range(rays)) + wedge((x, y), .1, inner, -90, 90, s.kinds["panel"]["colour"]))
        marks = arc((x, y), r * .965, *(on(scale, end) for end in red), 7 * k + 2, theme["needle"]) if red else ""
        marks += ticks((x, y), r * .985, r * .945, [on(scale, v) for v in fine], 1.3, theme["ink"]) + ticks((x, y), r * .985, r * .915, [on(scale, v) for v in numbers], 3.4 * k + .8, theme["ink"])
        marks += "".join(lines(str(written(v)), point((x, y), r * .838, on(scale, v)), size, theme["ink"], 9 if size > 30 else 11, on(scale, v), narrow=narrow, gap=12) for v in numbers)
        s.print(marks, shines=night)

    def forged(self, theme, layout):
        full, night = layout.name == "full", theme["shines"]
        width, height = layout.size
        s = Forge(layout.size, self.light(theme), kinds(night), 1.2 if night else 0)
        s.folds = SCALES
        s.board("lacquer", RIDGES)
        for inset, step, wide in ((9, 15, 3), (19, 14, 1.4)):
            shape = "min(min({},{}),{})".format(*(f"box(q-{v2(width / 2, height / 2)},{v2(width / 2 - inset - a * step, height / 2 - inset - (2 - a) * step)},0.)" for a in range(3)))
            s.add(f"ext(abs({shape})-{wide / 2:.2f},p.z,-4.,{2 + wide:.1f},.7)", "gilt")
        fans = FULL_FANS if full else PANEL_FANS
        for side in ("power", "battery"):
            (x, y), _ = fans[side]
            w, h, step, steps = (324, 212, 14, 3) if full else (156, 146, 10, 2)
            self.block(s, [(x - w / 2 + i * step, y - 10, w - 2 * i * step, h - (steps - i) * step + 10) for i in range(steps + 1)], y, 5, 5 if full else 4)
            if full:
                for way in (-1, 1):
                    for at in range(4):
                        a, b, w_, h_ = x + way * (147 - at * 13) - 4, 386 - at * 34, 8, 40 + at * 34
                        s.box(a - 1.6, b - 1.6, w_ + 3.2, h_ + 3.2, 0, 7.5, "gilt", .4, .8)
                        s.box(a, b, w_, h_, 0, 9, "alabaster", 1.5, 1.5)
                        stone = lambda dark, bright: f'<linearGradient id="stone{side}{way}{at}" x1="0" x2="1"><stop offset="0" stop-color="{dark}"/><stop offset=".5" stop-color="{bright}"/><stop offset="1" stop-color="{dark}"/></linearGradient>' + rect(a, b, w_, h_, fill=f"url(#stone{side}{way}{at})")
                        s.print(stone("#d9b777", "#fff3d2") if not night else stone("#8a5a24", "#c99a55"))
                        if night:
                            s.glow += stone("#6e3f10", "#d79a45")
        (x, y), r = fans["speed"]
        deep = ((16, 396), (36, 350), (62, 310), (86, 256)) if full else ((14, 242), (32, 200), (298, 84))
        self.block(s, [(x - half, y - 10, 2 * half, low + 10) for low, half in deep], y, 5, 5 if full else 4)
        size = r / 396
        self.fan(s, fans["speed"], SPEED, range(0, 241, 20), range(0, 241, 5), 38 * size + 1, theme, 36, narrow=.74)
        self.fan(s, fans["power"], POWER, (-80, -40, 0, 40, 80) if full else (-80, 0, 80), range(-80, 81, 10 if full else 20), 20 if full else 13, theme, 18, written=kilowatts_at)
        self.fan(s, fans["battery"], BATTERY, (0, 25, 50, 75, 100) if full else (0, 50, 100), range(0, 101, 5 if full else 10), 20 if full else 13, theme, 18, red=(0, 15))
        x, y, w, h = layout.limit
        band, step, foot = h * .24, w * .20, h * .07
        parts = [(x + step, y, w - 2 * step, h - foot), (x + step / 2, y + band * .43, w - step, h - foot - band * .43), (x, y + band * .86, w, h - foot - band * .86)]
        shape = "1e3"
        for a, b, c, d in parts:
            shape = f"min({shape},box(q-{v2(a + c / 2, b + d / 2)},{v2(c / 2, d / 2)},0.))"
        s.parts.append(("plaque", "box", (x, y, w, h)))
        with s.near(x - 3, y - 3, w + 6, h + 6):
            s.code.append(f"{{ float d={shape}; h=U(h,vec2(ext(d+1.,p.z,0.,12.,.6),{s.of('plaque')}.)); h=U(h,vec2(ext(abs(d+1.)-1.2,p.z,0.,15.,.9),{s.of('gilt')}.)); }}")
        s.print("".join(rect(*part, fill="#9a2318" if not night else "#7a1a10") for part in parts))
        if full:
            s.print(lines("MAX", (x + w / 2, y + 9), 10, "#ffe9bd", 12, gap=30), shines=night)
        for name, (_, (x, y, w, h)) in layout.counters.items():
            if name.startswith("Lit"):
                continue
            fan_hub = name in ("Speed", "PowerCounter", "Battery")
            s.slot((x - 1, y - 1, w + 2, h + 2), "gilt", 3 if name == "SpeedLimit" else 5 if full else 4, {"SpeedLimit": 18}.get(name, 15 if fan_hub else 12), 1.5, "glass", 5)
            s.print(rect(x - 1, y - 1, w + 2, h + 2, fill="#070707"))
            if night:
                s.glow += rect(x - 1, y - 1, w + 2, h + 2, fill="#000")
        titles = [("POWER", (212, 290), 14), ("BATTERY %", (1388, 290), 14), ("TRIP KM", (212, 375), 12), ("OUTSIDE \u00b0C", (212, 451), 10.5), ("RANGE KM", (1388, 375), 12), ("CLOCK", (1388, 451), 10.5), ("KM/H", (800, 451), 10.5), ("TOTAL KM", (925, 514), 10.5)] if full else \
                 [("POWER", (108, 473), 10), ("BATTERY %", (468, 473), 10), ("OUTSIDE \u00b0C", (108, 544), 9.5), ("RANGE KM", (468, 544), 9.5), ("TRIP KM", (288, 436), 10.5)]
        for written, at, tall in titles:
            s.print(lines(written, at, tall, "#f0d090" if not night else theme["label"], 11, gap=28), shines=night)
        a, t, step, tall = layout.gears
        s.slot((a, t, 4 * step, tall), "gilt", 4 if full else 3, 11, 2, "glass", 5)
        s.print(rect(a, t, 4 * step, tall, fill="#070707"))
        for at in (layout.window[0], layout.doors):
            s.gauge(*at, layout.window[1], "gilt", "glass", .12, 0, 5)
        for at in (*layout.lamps.values(), *layout.warnings.values()):
            s.well(*at, layout.lamp_radius, "gilt", 7, 3)
        for x, y in layout.turns.values():
            h = layout.turn_radius
            s.slot((x - h * 1.5, y - h * .86, h * 3, h * 1.72), "gilt", 3, 6, 2, "glass", 5)
        return s

    def lamp(self, name, radius, theme, on):
        if name in ("left", "right"):
            way, colour, k = 1 if name == "right" else -1, "#42e67e" if on else "#5b4a2c", radius / 21
            drawn = "".join(path(f"M{way * (at * 13 - 20) * k:.1f} {-12 * k:.1f}l{way * 13 * k:.1f} {12 * k:.1f}l{-way * 13 * k:.1f} {12 * k:.1f}", fill="none", stroke=colour, stroke_width=4.4 * k) for at in range(3))
            return shining(drawn) if on else drawn
        mark = icon(name, (0, 0), radius * 1.42, COLOURS[name] if on else "#6b5836", 3.8)
        return shining(mark) if on else mark

    def gear(self, letter, width, height, theme, chosen):
        if not chosen:
            return lines(letter, (0, 0), height * .50, "#a78b57", 8)
        a, b = width * .42, height * .42
        plate = path(f"M{-a} {b}V{-b + 6}h6v-6h{2 * a - 12}v6h6V{b}Z", fill="#ffcf6e")
        return shining(plate) + lines(letter, (0, 1), height * .58, "#1a0f05", 11)

    def wheel(self, width, height, theme, face):
        colour = {"white": theme["lit"], "enamel": "#f3e4bd"}.get(face, theme["window"])
        return rect(0, 0, width, height, fill="#000") + rect(.7, 0, width - 1.4, height, fill=colour)

    def number(self, sign, width, height, theme, face):
        ink = {"white": theme["window"], "enamel": "#17110b"}.get(face, theme["lit"])
        speed = height >= 50
        return lines(sign, (0, 0), height * (.74 if speed else .68), ink, 12 if speed else 11, narrow=min(.8, width / height * (1.05 if speed else 1.16)))

    def between(self, sign, kind, width, height, theme):
        return lines(sign, (0, 0), height * .66, theme["lit"], 17, narrow=min(.8, width / height * 1.16))

    def roundness(self, width, height):
        return roundness(width, height)

    def hands(self, layout, theme):
        light, night, found = self.light(theme), theme["shines"], {}
        for name, (_, r) in (FULL_FANS if layout.name == "full" else PANEL_FANS).items():
            half, reach = needle_size(r)
            side, foot, inner = half + 5, half * .62, hub_of(r) + 3 * r / 396
            middle = max(r * .52, inner + 2 * half)
            red = kind(theme["needle"], 0, .26, .7, more=f"m.shine=vec3(.55,.09,.03);" if night else "")
            s = Forge((2 * side, reach + 4), dict(light, eye="500."), {"enamel": red, "gilt": KINDS["brass"]}, exposure=1.05)
            at = lambda x, up: (side + x, reach + 2 - up)
            s.poly([at(-.7, reach), at(.7, reach), at(foot, inner), at(-foot, inner)], -2, 4, "enamel", .3, 1.4)
            s.disc(*at(0, middle), half * .82, -2, 5, "enamel", 1.5)
            s.ring(*at(0, middle), half * .34, half * .66, 0, 7, "gilt", 1)
            found[f"{name.title()}Needle"] = with_shadow(s.picture(f"hand-deco-{layout.name}-{name}-{night}", 70, cut=True), side, reach + 2, 2, reach + 4)
        return found

    def scene(self, theme):
        found, light, night = deco(shapes(theme), theme), self.light(theme), theme["shines"]
        name, green = "Night" if night else "Day", "#0c3b37" if not night else "#081413"
        ground = rect(-100, -100, 200, 200, fill=green)
        wings = {f"{side}_{row}": (top, long, turn) for side, turn in (("left", -1), ("right", 1)) for row, top, long in (("front", -32, 92), ("back", 2, 72))}
        badge = "".join(feathers(*at, "#a8a8a8") for at in wings.values()) + "".join(path(line, fill="#a8a8a8") for line in SHAFTS.values())
        badge += path("M0 -44C13 -36 15 -14 14 2C13 22 8 34 0 42C-8 34 -13 22 -14 2C-15 -14 -13 -36 0 -44Z", fill="#fff", stroke="#666", stroke_width=2) + path("M0 -34V32", stroke="#888", stroke_width=2.4, fill="none")
        car = medal(f"deco-wings-{name}", light, "brass", "red enamel", badge, printed=ground)
        edge = lambda y: 5 + (y - HORIZON) * .60
        horizon = HORIZON
        rays = "".join(wedge((0, horizon), 30, 100, turn, turn + 7.5, "#9a9a9a") for turn in range(-90, 90, 15)) + wedge((0, horizon), .1, 26, -90, 90, "#fff")
        borders = path(f"M-100 {horizon}H100", stroke="#aaa", stroke_width=3.4) + path(f"M{-edge(horizon) - 3} {horizon}L{-edge(100) - 4} 100M{edge(horizon) + 3} {horizon}L{edge(100) + 4} 100", stroke="#aaa", stroke_width=3.6)
        road = path(f"M{-edge(horizon)} {horizon}H{edge(horizon)}L{edge(100)} 100H{-edge(100)}Z", fill="#1f655e" if not night else "#3a2810")
        behind = medal(f"deco-road-{name}", light, "brass", "red enamel", rays + borders, printed=ground + road)
        return dataclasses.replace(found, shapes=self.shapes(theme), behind=behind, car=car)


if __name__ == "__main__":
    Deco().main(*sys.argv[1:])
