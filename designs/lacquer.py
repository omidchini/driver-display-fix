"""Builds the gold on lacquer look, after Japanese lacquer boxes with sprinkled gold, into build/lacquer/ui: one stroke of the brush closes to a circle with the speed, a fan opens with the power, a stem of bamboo holds the battery, and geese fly as far ahead as the next car.

The board is calculated twice, once with dull and once with bright gold, and what is lit is cut out of the second."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import CHARGES, DOORS, POWERS, SPEEDS, LitBench, SwitchedBench
from drawing import rect, shining
from drawn_look import Bars, Layout
from forge import kind, shown, v2
from moon import phase
from round_window import Scene
from too_fast import LIMIT_LINES
from vintage_pictures import point

WHEELS = Wheels("lacquer", {"speed": (66, 132), "panel_speed": (50, 100), "value": (29, 58), "small": (20, 40), "limit": (20, 44), "panel": (17, 34), "panel_limit": (17, 38)},
                {"SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .46), "TripCounter": (4, "dot", .46), "Clock": (2, "colon", .46)}, fades=True)
GOLD, PALE, SEAL, STEPS = "#e2b04a", "#f6e0a4", "#b3200f", 7
THEMES = {
    "Day": dict(digit=PALE, label="#d9ab4c", sign_ink="#ffe9c4", quiet="#8d7340", lamp_off="#7d683e", paper="#08070a", paper_glows=0, shines=False),
    "Night": dict(digit=PALE, label="#c79a42", sign_ink="#ffe9c4", quiet="#80683a", lamp_off="#6e5b36", paper="#08070a", paper_glows=0, shines=True),
}
TURN = 150
FAN_STEP, FAN_RIBS, SLICES = 9.2, 8, 15
LOW, HIGH = ("snow", "battery", "low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake", "cup", "tire")
LOW_SLICES, WARNINGS = 3, ("snow", "battery", "cup", "tire")
places_of = lambda places, warn: {name: place for name, place in places.items() if (name in WARNINGS) == warn}
FULL_LAMPS = {name: (first + at * 51, 538) for first, names in ((276, LOW), (1069, HIGH)) for at, name in enumerate(names)}
WING, BODY = [(-18, -5), (-9, -9.5), (1, -1), (-8, -2)], [(-2.6, -3), (2.6, -3), (1.5, 9), (-1.5, 9)]
GOOSE = WING, [(-x, y) for x, y in reversed(WING)], BODY

# The moon is laid on in leaves of a few shades of gold, as a painter would do it. What is red is the gold of the lit board dyed.
GILT = ('<filter id="gilt" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation=".7"/><feColorMatrix values=".4 .4 .2 0 0  .4 .4 .2 0 0  .4 .4 .2 0 0  0 0 0 1 0"/><feComponentTransfer>'
        + "".join(f'<feFunc{channel} type="discrete" tableValues="{shades}"/>' for channel, shades in (("R", ".52 .60 .68 .76 .84 .90 .94"), ("G", ".34 .41 .48 .55 .63 .70 .76"), ("B", ".10 .13 .16 .20 .26 .32 .40"))) + "</feComponentTransfer></filter>")
DYED = '<filter id="dyed" color-interpolation-filters="sRGB"><feColorMatrix values="1.1 0 0 0 0  .20 0 0 0 0  .08 0 0 0 0  0 0 0 1 0"/></filter>'
VEIL = '<filter id="veil" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 .86  0 0 0 0 .07  0 0 0 0 .03  .8 .8 0 0 -.3"/></filter>'


@dataclass
class Painting:
    """Where everything on one screen is painted: the circle and its scale, the fan and the blossom as (place, scale), the bamboo as (x, foot, height, joints, half its width), its leaves as (x, y, turned, length), the geese as (x, y) and their scale."""
    circle: tuple
    k: float
    fan: tuple
    fan_k: float
    bamboo: tuple
    leaves: list
    blossom: tuple
    blossom_k: float
    geese: list
    goose_k: float


PAINTINGS = {
    "full": Painting((800, 276), 1.0, (350, 352), .95, (1166, 430, 345, 10, 15), [(1182, 122, -24, 92), (1182, 126, 14, 104), (1182, 128, 48, 78), (1182, 226, -12, 84), (1182, 230, 26, 90)], (86, 330), 1.0, [(58 + at * 46, 134 - at * 13) for at in range(STEPS)], 1.3),
    "panel": Painting((288, 204), .76, (108, 442), .50, (438, 476, 112, 6, 8), [(446, 378, 8, 40), (446, 382, 42, 34)], (288, 396), .74, [(288 + (at - 3) * 27, 489 - 3 * (3 - abs(at - 3))) for at in range(STEPS)], .80),
}


def petal(at):
    return (-60, 0, 60, -120, 180, 120)[at]


class Lacquer(LitBench, SwitchedBench):
    name, title, fonts, themes, wheels = "lacquer", "GOLD ON LACQUER", {"Garamond": "garamond.ttf"}, THEMES, WHEELS
    limit_to_the_speed = True
    family, weight, label_size = "Garamond", 500, 15
    front, quiet, mark, behind_chosen = PALE, "#c9a252", "#ff6a4c", "#00000060"
    sidebar_trim, tile_view = "gold", (540, 30, 520)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 250), "speed"), SpeedLimit=((800, 396), "limit"), PowerCounter=((350, 420), "value"), Battery=((1296, 318), "value"), RangeCounter=((1462, 318), "value"), Clock=((1462, 192), "small"), Outside=((1448, 236), "small"), Odometer=((150, 526), "small"), TripCounter=((1450, 526), "small")),
                  places_of(FULL_LAMPS, False), 20, {"left": (596, 538), "right": (1004, 538)}, 27, (756, 363, 88, 66), (648, 500, 76, 76), ((196, 95), 100), (86, 330), warnings=places_of(FULL_LAMPS, True))
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 188), "panel_speed"), SpeedLimit=((288, 298), "panel_limit"), PowerCounter=((108, 475), "panel"), Battery=((522, 406), "panel"), RangeCounter=((522, 462), "panel"), TripCounter=((98, 562), "panel"), Clock=((478, 562), "panel"), Outside=((522, 34), "panel")),
                   {name: (92 + 56 * at, 520) for at, name in enumerate(LOW[2:] + HIGH[:4])}, 17, {"left": (36, 520), "right": (540, 520)}, 21, (253, 272, 70, 52), (200, 549, 44, 46), ((288, 487), 100), (288, 396), warnings={"snow": (34, 34), "battery": (78, 34), "cup": (34, 78), "tire": (78, 78)})

    def materials(self, theme, layout):
        """The gold dust leaves out the numbers and the writing below them."""
        night = theme["shines"]
        free = "".join(f" where*=smoothstep(4.,40.,box(p.xy-{v2(x + wide / 2, y + high / 2 + 8)},{v2(wide / 2, high / 2 + 10)},6.));" for x, y, wide, high in (*(box for _, box in layout.counters.values()), *((x - 20, y - 28, 40, 40) for places, _ in layout.lamp_groups() for x, y in places.values())))
        painting = PAINTINGS[layout.name]
        x, foot, tall, _, half = painting.bamboo
        free += f" where*=smoothstep({182 * painting.k:.0f}.,{200 * painting.k:.0f}.,length(p.xy-{v2(*painting.circle)})); where*=smoothstep(4.,24.,box(p.xy-{v2(x - half - 24, foot - tall / 2)},{v2(24, tall / 2 + 12)},6.));"
        lacquer = "float g=hash(floor(p.xy*1.25)); float d=cloud(p.xy*vec2(.0045,.008)+2.); float where=smoothstep(.40,.90,d);" + free + " if(g>1.-.34*where*where*where){ m.colour=vec3(.80,.50,.14); m.metal=.9; m.rough=.3; m.coat=.6; }"
        return {"lacquer": kind("#050406", 0, .30, .10, painted=True, more=lacquer), "gold": kind("#e0ab4a", 1, .22, more="float w=cloud(p.xy*.05); m.colour*=.75+.4*w; m.rough+=.12*w;" + (" m.shine=m.colour*.14;" if night else "")), "dull gold": kind("#5b431d", .9, .42, more="m.shine=vec3(.020,.013,.0045);" if night else ""),
                "cinnabar": kind(SEAL, 0, .16, .9, more="m.shine=vec3(.28,.02,.01);" if night else "")}

    def forged(self, theme, layout, all_lit=False):
        """With everything lit, this is where the pictures of what shines are cut from."""
        full, painting = layout.name == "full", PAINTINGS[layout.name]
        gold, red = ("gold", "cinnabar") if all_lit else ("dull gold", "dull gold")
        s = self.board_for(theme, layout, self.materials(theme, layout), exposure=(1.7, 1.5))
        s.board("lacquer")
        self.stroke(s, painting, gold)
        self.fan(s, painting, gold)
        self.bamboo(s, painting, gold)
        (x, y), k = painting.blossom, painting.blossom_k
        for at in range(6):
            a, b = point((x, y), 46 * k, petal(at))
            s.add(f"ext(length(q-{v2(a, b)})-{22.6 * k:.2f},p.z,0.,5.,2.5)", red)
        s.disc(x, y, 15 * k, 0, 9, "gold", 5 * k)
        for a, b in painting.geese:
            for part in GOOSE:
                s.poly([(a + u * painting.goose_k, b + v * painting.goose_k) for u, v in part], 0, 5, gold, .6, 1.4)
        left, top, wide, high = layout.gears
        if all_lit:
            for at in range(4):
                s.disc(left + (at + .5) * wide, top + high / 2, min(wide, high) * .44, 0, 7, "gold", 3)
        if full:
            size = 2 * 56
            s.over += GILT + f'<g filter="url(#gilt)">{shown(phase(size, 1), 1462 - size / 2, 104 - size / 2, size, size)}</g>'
            s.box(-20, 497, 1640, 3, 0, 4, "gold", 1, 1)
        s.over += "".join(self.writing(theme, layout, painting, full))
        return s

    def stroke(self, s, painting, name):
        """A band whose width and edge wander as the brush does, broad where it begins and dry where it ends."""
        k = painting.k
        s.code.append(f"{{ vec2 e=(q-{v2(*painting.circle)})/{k}; float l=length(e),a=degrees(atan(e.x,-e.y)); float k=clamp((a+{TURN}.)/{2 * TURN}.,0.,1.); float w=27.-13.*k+5.*noise(vec2(a*.10,3.)); float c=218.+6.*noise(vec2(a*.05,9.)); "
                      f"float d=max(abs(l-c)-w,(abs(a)-{TURN}.)*3.5); float dry=step(.58+.30*(1.-k),noise(vec2((l-c)*.42,a*.05+k*3.))); h=U(h,vec2(ext(max(d,dry*2.5-2.4)*{k},p.z,-2.,4.5,1.4)*.6,{s.of(name)}.)); }}")

    def fan(self, s, painting, name):
        """Ribs that open to the right while driving, and to the left while charging."""
        (x, y), k, kind_ = painting.fan, painting.fan_k, s.of(name)
        for at in range(-FAN_RIBS, FAN_RIBS):
            middle = (at + .5) * FAN_STEP
            s.code.append(f"{{ vec2 e=(q-{v2(x, y)})/{k}; float l=length(e),a=degrees(atan(e.x,-e.y)); if(abs(l-124.)<70.){{ float d=(abs(a-({middle:.2f}))-{FAN_STEP / 2 - .8:.2f})*l*.01745; d=max(d,max(82.-l,l-166.))*{k}; h=U(h,vec2(ext(d,p.z,0.,5.+abs(a-({middle:.2f}))*.6,1.)*.7,{kind_}.)); }} else h.x=min(h.x,max((abs(l-124.)-56.)*{k},p.z-20.)); }}")
            s.add(f"pipe(vec3(q,p.z-3.),{v2(*point((x, y), 24 * k, middle))},{v2(*point((x, y), 80 * k, middle))},{max(1.3, 1.9 * k):.2f})", name)
        s.disc(x, y, 15 * k, 0, 12, "gold", 5 * k)

    def bamboo(self, s, painting, name):
        x, foot, high, joints, half = painting.bamboo
        tall = high / joints
        for at in range(joints):
            y = foot - (at + 1) * tall
            s.add(f"(length(vec2(seg(q,{v2(x, y + half * .6)},{v2(x, y + tall - half * .6)}),p.z-4.))-{half * .92:.2f})", name)
            s.add(f"(length(vec2(seg(q,{v2(x - half * .8, y + tall)},{v2(x + half * .8, y + tall)}),p.z-5.))-{half * .27:.2f})", name)
        for x, y, turned, long in painting.leaves:
            c, d = math.cos(math.radians(turned)), math.sin(math.radians(turned))
            s.code.append(f"{{ vec2 e=q-{v2(x, y)}; e=vec2(e.x*{c:.3f}+e.y*{d:.3f},e.y*{c:.3f}-e.x*({d:.3f})); float t=clamp(e.x/{long}.,0.,1.); float d=max(abs(e.y)-{long * .085:.1f}*pow(max(0.,sin(3.1416*pow(t,.65))),.9),max(-e.x,e.x-{long}.)); h=U(h,vec2(ext(d,p.z,0.,5.,1.5)*.55,{s.of('gold')}.)); }}")

    def writing(self, theme, layout, painting, full):
        hub, k = painting.circle, painting.k
        yield "".join(self.write(value, point(hub, 163 * k, TURN * (2 * share - 1)), 28 if full else 22, GOLD, 600) for share, value in SPEEDS)
        reach = FAN_STEP * FAN_RIBS
        yield "".join(self.write(value, point(painting.fan, 187 * painting.fan_k + (0 if full else 4), reach * (2 * share - 1)), 23 if full else 16, GOLD, 600) for share, value in (POWERS if full else POWERS[::2]))
        x, foot, high, _, half = painting.bamboo
        yield "".join(self.write(value, (x - half - (26 if full else 17), foot - high * share), 23 if full else 16, GOLD, 600) for share, value in (CHARGES if full else CHARGES[::2]))
        below = lambda name, text, size=15, down=8: self.write(text, (layout.counters[name][1][0] + layout.counters[name][1][2] / 2, layout.counters[name][1][1] + layout.counters[name][1][3] + down), size if full else 13, theme["label"], 600)
        names = {"Battery": "BATTERY %", "RangeCounter": "RANGE KM", "Odometer": "TOTAL KM", "TripCounter": "TRIP KM", "PowerCounter": "POWER KW"} if full else {"Battery": "BATTERY %", "RangeCounter": "RANGE KM", "TripCounter": "TRIP KM", "PowerCounter": "POWER KW", "Clock": "TIME", "Outside": "OUTSIDE \u00b0C"}
        yield "".join(below(name, text) for name, text in names.items())
        yield self.write("km/h", (hub[0], layout.counters["Speed"][1][1] + layout.counters["Speed"][1][3] + (10 if full else 7)), 22 if full else 17, GOLD)
        if full:
            x, y, wide, high = layout.counters["Outside"][1]
            yield self.write("\u00b0C", (x + wide + 14, y + high / 2), 22, theme["label"]) + self.write("GAP AHEAD", (206, 142), 15, theme["label"], 600) + self.write("DOORS", (86, 424), 15, theme["label"], 600)
        for name, text in zip(DOORS, DOORS.values()):
            yield self.petal_sign(painting, list(DOORS).index(name), text, PALE, (0, 0))

    def petal_sign(self, painting, at, text, colour, around):
        x, y = point(painting.blossom, 46 * painting.blossom_k, petal(at))
        return self.write(text, (x - around[0], y + 1 - around[1]), 22 * max(painting.blossom_k, .86), colour, 700)

    def bars(self, layout, theme):
        painting, k = PAINTINGS[layout.name], PAINTINGS[layout.name].k
        around = lambda hub, inner, outer, first, last: [point(hub, inner, first), point(hub, outer, first), point(hub, outer, (first + last) / 2), point(hub, outer, last), point(hub, inner, last)]
        turn = 2 * TURN / 48
        speed = [around(painting.circle, 180 * k, 254 * k, at * turn - TURN, (at + 1) * turn - TURN + .3) for at in range(48)]
        power = [around(painting.fan, 21 * painting.fan_k, 170 * painting.fan_k, at * FAN_STEP, (at + 1) * FAN_STEP) for at in range(-FAN_RIBS, FAN_RIBS)]
        x, foot, high, _, half = painting.bamboo
        slices = [foot - high * at / SLICES for at in range(SLICES + 1)]
        battery = [[(x - 1.25 * half, upper), (x + 1.25 * half, upper), (x + 1.25 * half, lower), (x - 1.25 * half, lower)] for lower, upper in zip(slices, slices[1:])]
        found = {}
        for name, pieces in (("SpeedBar", speed), ("PowerBar", power), ("BatteryBar", battery)):
            cut = [self.piece(layout, theme, points) for points in pieces]
            found[name] = Bars([(box, f"{name}{at}") for at, (box, _) in enumerate(cut)], {f"{name}{at}": drawn for at, (_, drawn) in enumerate(cut)})
        dyed = lambda how, drawn, seen=1: f'{how}<g filter="url(#{how[12:16]})" opacity="{seen}">{drawn}</g>'
        beyond = []
        for value in LIMIT_LINES:
            first, last = ((end if end <= 240 else 240) / 120 * TURN - TURN for end in (value, 240 if value == max(LIMIT_LINES) else value + 4.85))
            turns = [first + (last - first) * step / 4 for step in range(5)]
            beyond.append(self.piece(layout, theme, [point(painting.circle, 180 * k, angle) for angle in turns] + [point(painting.circle, 254 * k, angle) for angle in reversed(turns)]))
        found["LimitLine"] = Bars([(box, f"limit_{value}") for value, (box, _) in zip(LIMIT_LINES, beyond)], {f"limit_{value}": dyed(VEIL, drawn, .62) for value, (_, drawn) in zip(LIMIT_LINES, beyond)})
        low = [self.piece(layout, theme, points) for points in battery[:LOW_SLICES]]
        return found | {"LowBatteryBar": Bars([(box, f"low_slice{at}") for at, (box, _) in enumerate(low)], {f"low_slice{at}": dyed(DYED, drawn) for at, (_, drawn) in enumerate(low)})}

    def limit(self, width, height, theme, known):
        """A red seal, as a painter stamps it on a picture."""
        w, h = width - 6, height - 6
        seal = rect(-w / 2, -h / 2, w, h, fill=SEAL if known else "#2a211a", rx=9) + rect(-w / 2 + 4, -h / 2 + 4, w - 8, h - 8, fill="none", stroke="#ffd9a0" if known else "#57482c", stroke_width=1.6, rx=6, opacity=.8)
        return shining(seal) if known and theme["shines"] else seal

    def gear(self, letter, width, height, theme, chosen):
        layout = self.full if width == self.full.gears[2] else self.panel
        sign = self.write(letter, (0, 3), min(width, height) * .62, "#1d1004" if chosen else theme["quiet"], 600)
        if not chosen:
            return sign
        left, top, wide, high = layout.gears
        x, y = left + ("PRND".index(letter) + .5) * wide, top + high / 2
        r = min(wide, high) / 2
        return self.lit(layout, theme, [point((x, y), r, turn) for turn in range(0, 360, 15)], (x, y)) + sign

    def scene_for(self, layout, theme):
        """Geese for the distance, and a blossom whose petals are the doors."""
        painting, (gap_x, gap_y), doors = PAINTINGS[layout.name], layout.window[0], layout.doors
        k, goose = painting.blossom_k, painting.goose_k
        round_ = lambda middle, r: [point(middle, r, turn) for turn in range(0, 360, 15)]
        found = {name: self.lit(layout, theme, round_(point(painting.blossom, 46 * k, petal(at)), 24 * k), doors) + self.petal_sign(painting, at, text, "#ffe9c4", doors) for at, (name, text) in enumerate(DOORS.items())}
        box = lambda x, y: [(x - 19 * goose, y - 12 * goose), (x + 19 * goose, y - 12 * goose), (x + 19 * goose, y + 12 * goose), (x - 19 * goose, y + 12 * goose)]
        xs, ys = zip(*painting.geese)
        reach = 76 * k
        return Scene(self.shapes(theme), "", "", found, [self.lit(layout, theme, box(*place), (gap_x, gap_y)) for place in painting.geese],
                     area=(min(xs) - 20 * goose - gap_x, min(ys) - 13 * goose - gap_y, max(xs) - min(xs) + 40 * goose, max(ys) - min(ys) + 26 * goose), doors_area=(-reach, -reach, 2 * reach, 2 * reach))


if __name__ == "__main__":
    Lacquer().main(*sys.argv[1:])
