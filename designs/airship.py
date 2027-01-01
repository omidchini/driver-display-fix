"""Builds the airship look, after the control car of an airship of the 1930s, into build/airship/ui: girders with holes around linen, a ball in a bent glass tube for the power, and a ship that fills cell by cell with the battery."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import MOST_SPEED, POWERS, RED, SPEEDS, Bench, Dial, bent, door_places
from drawing import rect, shining, ticks
from drawn_look import Bars, Layout
from forge import hand, kind, made_hand, stops, v2
from round_window import Scene
from vintage_pictures import point

WHEELS = Wheels("airship", {"speed": (36, 58), "panel_speed": (29, 46), "value": (28, 46), "total": (22, 36), "clock": (28, 46), "round": (15, 24), "limit": (14, 26), "panel_round": (11, 18), "panel_limit": (10, 19), "panel": (17, 27), "panel_trip": (13, 23)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign")}, {"Odometer": (6, "dot", .42), "TripCounter": (4, "dot", .42), "Clock": (2, "colon", .42)})
TUBE_TURNS, GEAR_TURNS, CELLS, STEPS = 24, 13, 15, 7
THEMES = {
    "Day": dict(paper="#14181a", ink="#f2efe2", label="#101618", digit="#f2efe2", digit_tenth="#8a1d10", drum="#26262a", drum_tenth="#f2efe2", sign_paper="#0b0b0c", sign_ink="#ffffff", quiet="#8b9294", gear="#70787a", lamp_off="#62676c", bar="#4a5254", cell="#d98a22", cell_edge="#7a4408", paper_glows=0, shines=False),
    "Night": dict(paper="#14181a", ink="#ffd9a0", label="#ffd9a0", digit="#ffdca4", digit_tenth="#8a1d10", drum="#1c1b1a", drum_tenth="#d9b47a", sign_paper="#0b0b0c", sign_ink="#ffe2b4", quiet="#857a66", gear="#7a6a4c", lamp_off="#62676c", bar="#3c4040", cell="#f0a035", cell_edge="#8a5210", paper_glows=0, shines=True),
}


@dataclass
class Car:
    """Where its instruments stand: the plate with the dial and a ring of signs around it, the tube as a piece of a circle around its hub, and the ship. thick is the radius of the glass."""
    dial: Dial
    plate: int
    ring: int
    hub: tuple
    bend: int
    thick: int
    numbers: int
    ship: tuple
    ship_scale: float
    round_sign: int


CARS = {
    "full": Car(Dial((800, 292), 208, SPEEDS, 48, title=("KM / H", -.36)), 292, 252, (284, 594), 424, 25, 23, (1316, 196), 1.0, 34),
    "panel": Car(Dial((288, 322), 146, SPEEDS, 48, title=("KM / H", -.36)), 206, 178, (146, 296), 236, 15, 14, (430, 68), .55, 25),
}
LOW, HIGH = ("low", "side", "high", "fog"), ("hold", "wheel", "belt", "brake")


def around(car, turned):
    x, y = point(car.dial.at, car.ring, turned)
    return round(x), round(y)


def ring_of_signs(car, lamp_step):
    """Arrows above, four lamps on either side, outside temperature and speed limit below them, mirrored."""
    lamps = {name: around(car, side * (52 + at * lamp_step)) for side, names in ((-1, LOW), (1, HIGH)) for at, name in enumerate(names)}
    return lamps, {"left": around(car, -30), "right": around(car, 30)}, around(car, -128), around(car, 128)


def gear_box(car, step, high):
    """The gears stand on the ring below the dial. Their box is straight, so each letter moves a little to its place on the arc."""
    (x, y) = car.dial.at
    return round(x - 2 * step), round(y + car.ring * math.cos(math.radians(GEAR_TURNS)) - high / 2), step, high


(FULL_LAMPS, FULL_TURNS, FULL_OUTSIDE, FULL_LIMIT), (PANEL_LAMPS, PANEL_TURNS, PANEL_OUTSIDE, PANEL_LIMIT) = ring_of_signs(CARS["full"], 17), ring_of_signs(CARS["panel"], 17)


def sign_box(at, r):
    return at[0] - r, at[1] - r, 2 * r, 2 * r


class Airship(Bench):
    name, title, fonts, themes, wheels = "airship", "AIRSHIP", {"Josefin": "josefin.ttf"}, THEMES, WHEELS
    family, weight, limit_within = "Josefin", 700, 115
    dials = f"speed 0 {MOST_SPEED} 260 power -80 80 {2 * TUBE_TURNS}"
    front, quiet, mark, behind_chosen = "#1a1c1a", "#2c2e2a", "#b5301a", "#1a1a1430"
    sidebar_trim, tile_view = "girder", (1066, 88, 500)
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 394), "speed"), PowerCounter=((192, 350), "value"), Clock=((376, 350), "clock"), Battery=((1224, 350), "value"), RangeCounter=((1408, 350), "value"), Odometer=((170, 502), "total"), TripCounter=((1430, 502), "total"), Outside=((FULL_OUTSIDE[0], FULL_OUTSIDE[1] - 5), "round"), SpeedLimit=((FULL_LIMIT[0], FULL_LIMIT[1] + 1), "limit")),
                  FULL_LAMPS, 18, FULL_TURNS, 20, sign_box(FULL_LIMIT, 34), gear_box(CARS["full"], 57, 56), ((1210, 492), 100), (400, 492),
                  {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((800, 292), -130)), "PowerNeedle": ((284, 594), -TUBE_TURNS)})
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 394), "panel_speed"), PowerCounter=((62, 164), "panel"), TripCounter=((62, 214), "panel_trip"), Battery=((514, 164), "panel"), RangeCounter=((514, 214), "panel"), Outside=((PANEL_OUTSIDE[0], PANEL_OUTSIDE[1] - 4), "panel_round"), SpeedLimit=((PANEL_LIMIT[0], PANEL_LIMIT[1] + 1), "panel_limit")),
                   PANEL_LAMPS, 14, PANEL_TURNS, 15, sign_box(PANEL_LIMIT, 25), gear_box(CARS["panel"], 40, 40), ((486, 528), 78), (90, 528),
                   {**dict.fromkeys(("SpeedNeedle", "LimitStop", "LitStop"), ((288, 322), -130)), "PowerNeedle": ((146, 296), -TUBE_TURNS)})

    def materials(self, theme):
        night = theme["shines"]
        return {"skin": kind("#a9b0b3", .55, .42, grain=4, amount=.04, painted=True), "girder": kind("#cfd4d6", 1, .34, grain=4, amount=.05), "linen": kind("#c9bd9c", 0, .62, .1, painted=True, more="m.colour*=.90+.10*sin(p.x*1.9)*sin(p.y*1.9);"),
                "tube": kind("#a8b44a" if night else "#9fc46a", 0, .05, 1, more="m.shine=vec3(.20,.26,.04);" if night else "m.shine=vec3(.05,.08,.01);")}

    def forged(self, theme, layout):
        full, car = layout.name == "full", CARS[layout.name]
        s = self.board_for(theme, layout, self.materials(theme), exposure=(1.5, 1.25))
        s.board("linen")
        self.frame(s, full)
        (x, y), r, rim = car.dial.at, car.dial.radius, 18 if full else 13
        s.disc(x, y, car.plate, 0, 20, "skin", 8 if full else 6)
        for at in range(24):
            s.rivet(*point(car.dial.at, car.plate - (11 if full else 7), at * 15 + 7.5), 4 if full else 2.6, 20, "girder")
        s.sink(car.dial, theme, self.write, "girder", rim, 26, 6, 20)
        s.print(bent(car.dial.at, car.ring, 180 - 2.45 * GEAR_TURNS, 180 + 2.45 * GEAR_TURNS, 54 if full else 38, "#14181a", stroke_linecap="round"))
        self.lamp_holes(s, layout, "girder", 4 if full else 3, 20)
        (x, y), r = FULL_OUTSIDE if full else PANEL_OUTSIDE, car.round_sign
        s.parts.append(("outside", "circle", (x, y, r)))
        s.disc(x, y, r, 0, 26, "cell", 3)
        s.over += self.write("\u00b0C", (x, y + r * .56), r * .42, theme["ink"])
        x, y = FULL_LIMIT if full else PANEL_LIMIT
        s.disc(x, y, r, 0, 26, "cell", 3)
        self.tube(s, car, theme)
        self.ship(s, car, theme)
        self.counter_windows(s, layout, "girder", 3 if full else 2.4, lambda name: 14 if name == "Speed" else 0, ("SpeedLimit", "Outside"))
        places = self.door_places()
        k = layout.window[1] / 100
        for across, down in places.values():
            s.key(layout.doors[0] + across * k, layout.doors[1] + down * k, 40 * k, 38 * k, "girder", 10)
        for name, at in self.titles(layout):
            s.over += self.label(name, at, theme["label"])
        return s

    def frame(self, s, full):
        """Girders with round holes, riveted to plates where they meet."""
        if full:
            for side in (-1, 1):
                across = lambda way, side=side: 800 + side * way
                for y, inner in ((24, 110), (576, 250)):
                    self.girder(s, (across(820), y), (across(inner), y), 17, beside=CARS["full"])
                for x in (770, 262):
                    self.girder(s, (across(x), 24), (across(x), 576), 15)
                self.girder(s, (across(770), 410), (across(262), 410), 12)
                for x in (770, 262):
                    for y in (24, 410, 576):
                        self.joint(s, across(x), y, 26)
            return
        for y in (8, 592):
            self.girder(s, (0, y), (576, y), 9, 26, 5)
        for x in (8, 568):
            self.girder(s, (x, 0), (x, 600), 9, 26, 5)
            for y in (8, 592):
                self.joint(s, x, y, 15)

    def girder(self, s, start, end, wide, step=44, hole=10, beside=None):
        """It ends where the round plate of the dial begins, if there is one beside it."""
        (x1, y1), (x2, y2) = start, end
        turned, long = math.degrees(math.atan2(y2 - y1, x2 - x1)), math.dist(start, end)
        plate = f"d=max(d,{beside.plate}.-length(q-{v2(*beside.dial.at)})); " if beside else ""
        s.code.append(f"{{ vec2 e=turn({-turned:.2f})*(q-{v2((x1 + x2) / 2, (y1 + y2) / 2)}); if(abs(e.y)<{wide + 14}.){{ float d=ext(box(e,{v2(long / 2, wide)},3.),p.z,0.,20.,3.); d=max(d,-ext(length(vec2(mod(e.x,{step}.)-{step / 2:.1f},e.y))-{hole}.,p.z,6.,40.,1.)); {plate}h=U(h,vec2(d*.8,{s.of('girder')}.)); }} else h.x=min(h.x,abs(e.y)-{wide + 4}.); }}")

    def joint(self, s, x, y, half):
        s.box(x - half, y - half, 2 * half, 2 * half, 0, 24, "girder", 8, 3)
        for turned in range(45, 405, 90):
            s.rivet(*point((x, y), half * .92, turned), 3.6 if half > 20 else 2.2, 24, "girder")

    def tube(self, s, car, theme):
        """The scale lies below the tube and is as bent as the tube itself. Seen from its hub, the ball turns like a needle."""
        r, thick, reach = car.bend, car.thick, TUBE_TURNS + 1
        on = lambda share: TUBE_TURNS * (2 * share - 1)
        s.code.append(f"{{ vec2 e=q-{v2(*car.hub)}; float a=atan(e.x,-e.y); float t=clamp(a,{-math.radians(reach):.4f},{math.radians(reach):.4f}); vec2 c={r}.*vec2(sin(t),-cos(t)); h=U(h,vec2((length(vec3(e-c,p.z-{thick * .8:.1f}))-{thick}.)*.9,{s.of('tube')}.)); }}")
        for turned in (-reach - 1.5, reach + 1.5):
            s.disc(*point(car.hub, r, turned), thick * 1.24, 0, thick * 2, "girder", thick * .36)
        s.parts.append(("tube", "box", (car.hub[0] - r * .46, car.hub[1] - r - thick, r * .92, r * .16 + 2 * thick)))
        large = thick > 20
        drawn = ticks(car.hub, r - thick * 1.2, r - thick * 1.68, [on(at / 16) for at in range(17)], 2.4 if large else 1.8, theme["label"])
        drawn += "".join(self.write(text, point(car.hub, r - thick * 2.32, on(share)), car.numbers, theme["label"], turned=on(share)) for share, text in POWERS if large or text != 40)
        s.over += drawn

    def ship(self, s, car, theme):
        (x, y), k = car.ship, car.ship_scale
        egg = f"(length((q-{v2(x, y)})/{v2(206 * k, 66 * k)})-1.)*{66 * k:.1f}"
        with s.near(x - 222 * k, y - 80 * k, 444 * k, 160 * k):
            s.code.append(f"h.x=max(h.x,-max({egg},-4.-p.z)); h=U(h,vec2(max({egg},p.z+4.),{s.of('cell')}.));")
            s.code.append(f"{{ float e={egg}; h=U(h,vec2(ext(abs(e+1.)-{5 * k + .6:.1f},p.z,-10.,22.,3.)*.7,{s.of('girder')}.)); float x=mod(q.x-{x - 196 * k:.2f},{392 * k / CELLS:.3f}); x=min(x,{392 * k / CELLS:.3f}-x); h=U(h,vec2(max(ext(x-{1.6 * k + .2:.2f},p.z,-10.,13.,1.),e)*.7,{s.of('girder')}.)); }}")
            for side in (-1, 1):
                s.poly([(x + across * k, y + side * down * k) for across, down in ((-196, 12), (-150, 50), (-186, 72), (-214, 72))][::side], 0, 18, "girder", 3)
            s.box(x + 50 * k, y + 62 * k, 72 * k, 15 * k, 0, 20, "girder", 7 * k)
        s.parts.append(("ship", "box", (x - 216 * k, y - 74 * k, 432 * k, 152 * k)))

    def titles(self, layout):
        full = layout.name == "full"
        names = {"PowerCounter": "POWER KW", "Battery": "BATTERY %", "RangeCounter": "RANGE KM", "TripCounter": "TRIP KM"} | ({"Clock": "TIME", "Odometer": "TOTAL KM"} if full else {})
        for name, text in names.items():
            x, y, w, _ = layout.counters[name][1]
            yield text, (x + w / 2, y - 13)
        if full:
            yield "CHARGING", (184, 94)
            yield "DRIVING", (384, 94)

    def bars(self, layout, theme):
        """Each cell of the ship is cut to the shape of its hull."""
        (x, y), k = CARS[layout.name].ship, CARS[layout.name].ship_scale
        step, half, places, drawn = 392 * k / CELLS, round(59 * k), [], {}
        for at in range(CELLS):
            left, right = (round(x - 196 * k + edge) for edge in (at * step + 1.6 * k + .6, (at + 1) * step - 1.6 * k - .6))
            box, name = (left, round(y) - half, right - left, 2 * half), f"cell_{at + 1}"
            colours = (RED, "#6e140c") if not at else (theme["cell"], theme["cell_edge"])
            shade = f'<linearGradient id="gas" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{colours[1]}"/><stop offset=".34" stop-color="{colours[0]}"/><stop offset=".55" stop-color="{colours[0]}"/><stop offset="1" stop-color="{colours[1]}"/></linearGradient>'
            hull = f'<clipPath id="hull"><ellipse cx="{x - left}" cy="{y - box[1]}" rx="{199 * k:.1f}" ry="{58.5 * k:.1f}"/></clipPath>'
            places.append((box, name))
            drawn[name] = f"<defs>{shade}{hull}</defs>" + rect(0, 0, *box[2:], fill="url(#gas)", clip_path="url(#hull)")
        return {"BatteryBar": Bars(places, drawn)}

    def gear(self, letter, width, height, theme, chosen):
        at = "PRND".index(letter) - 1.5
        turned, ring = -at * GEAR_TURNS, CARS["full" if width > 50 else "panel"].ring
        across, down = ring * math.sin(math.radians(-turned)) - at * width, ring * (math.cos(math.radians(turned)) - math.cos(math.radians(GEAR_TURNS)))
        drawn = self.write(letter, (across, down + height * .03), height * .70, "#ff9a1e" if chosen else theme["gear"], turned=turned)
        return shining(drawn) if chosen else drawn

    def hands(self, layout, theme):
        light, night, car, name = self.light(theme), theme["shines"], CARS[layout.name], layout.name
        r, thick = car.dial.radius, car.thick
        # Only the ball is seen of a needle that turns around the hub of the tube.
        side, above = math.ceil(thick * 1.05) + 3, car.bend + math.ceil(thick * .8) + 3
        ball = kind("#f4f1e6", 0, .06, 1, more="m.shine=vec3(.75,.62,.40);" if night else "")

        def build(forge, hub):
            forge.add(f"(length(vec3((q-{v2(hub[0], hub[1] - car.bend)})*vec2(.80,1.05),p.z-{thick * .3:.1f}))-{thick * .80:.1f})*.9", "ball")
        drawn = made_hand(f"airship-{name}-ball-{night}", light, side, above, 2, {"ball": ball}, build)
        speed = hand(f"airship-{name}-speed-{night}", r * .88, r * .042, r * .085, light, "#e8331c", "satin", .9 if night else None, .17, .35)
        return stops(r, light, "#c8281a", "satin") | {"SpeedNeedle": speed, "PowerNeedle": drawn}

    def door_places(self):
        return door_places(48, 44)

    def scene(self, theme):
        """Seven bars that rise with the distance. The doors have keys of the same height."""
        car, doors = self.key_signs(self.door_places(), 40, 38, 20, theme["quiet"])
        bar = lambda step, colour: rect(-84 + step * 25, 41 - 20 - step * 10, 17, 20 + step * 10, fill=colour, rx=3)
        behind = "".join(bar(step, theme["bar"]) for step in range(STEPS)) + self.label("GAP", (-64, -30), theme["label"], 14)
        return Scene(self.shapes(theme), behind, car, doors, [shining(bar(step, "#ff9a1e")) for step in range(STEPS)], area=(-92, -46, 184, 92), doors_area=(-74, -46, 148, 92))


if __name__ == "__main__":
    Airship().main(*sys.argv[1:])
