"""Builds the scene of a look out of parts: gauges, pipes, screws, plates, wood. The board lies at height 0; points right and down, height towards the eye."""
import itertools
import math

from drawing import SIDEBAR, SIDEBAR_CORNER, SIDEBAR_SHADOW, icon, placed, rect, shining
from drawn_look import FONTS, LAMP_COLOURS, Hand
import rays
from rays import calculated
from too_fast import DRAWN_FOR, shining_stop, stop_size
from vintage_pictures import point

n = lambda *v: ",".join(f"{x:.2f}" for x in v)
v2 = lambda *v: f"vec2({n(*v)})"


def brighter(light, times):
    """The same lamps, stronger."""
    stronger = lambda values, by: ",".join(f"{float(v) * by:.3f}" for v in values.split(","))
    return light | {name: stronger(light[name], times * (1.6 if name == "room" else 1)) for name in ("colour1", "colour2", "room", "ceiling")}


def linear_colour(colour):
    return [round((int(colour[at:at + 2], 16) / 255) ** 2.2, 4) for at in (1, 3, 5)]


def kind(colour, metal=0, rough=.5, coat=0, grain=0, amount=0, painted=False, more="", worn=""):
    """`more` changes the bare material, `worn` what is printed on it as well."""
    return dict(colour=colour, metal=metal, rough=rough, coat=coat, grain=grain, amount=amount, painted=painted, more=more, worn=worn)


KINDS = {
    "steel": kind("#c9cbce", 1, .20, grain=1, amount=.05), "satin": kind("#a9acb0", 1, .33, grain=4, amount=.06), "dark steel": kind("#5a5d61", 1, .30, grain=1, amount=.08), "chrome": kind("#e6e8ea", 1, .06),
    "brass": kind("#cfa35c", 1, .22, grain=1, amount=.05, more="float w=cloud(p.xy*.035+3.); m.colour*=.72+.42*w; m.rough+=.22*smoothstep(.45,.75,w);"), "old brass": kind("#b98a45", 1, .34, more="float w=cloud(p.xy*.05); m.colour*=.55+.7*w; m.rough+=.2*w;"),
    "copper": kind("#d98a5f", 1, .24, more="float w=cloud(p.xy*.03+9.); m.colour=mix(m.colour*.95,vec3(.16,.07,.045),smoothstep(.42,.80,w)); m.rough+=.25*smoothstep(.4,.8,w);"),
    "iron": kind("#3a3835", .55, .52, more="float w=cloud(p.xy*.03); float v=cloud(p.xy*.11+5.); m.colour*=.45+.9*w; m.colour=mix(m.colour,vec3(.13,.055,.025),.55*smoothstep(.55,.78,v)); m.rough+=.25*v;"),
    "black": kind("#0d0e0f", 0, .42), "matt black": kind("#101112", 0, .75), "glass": kind("#050607", 0, .05, .8, painted=True), "black dial": kind("#0c0d0e", 0, .55, painted=True), "white dial": kind("#e9e4d6", 0, .35, .25, painted=True),
    "ruby": kind("#c10f3a", 0, .04, 1), "red paint": kind("#a3180f", 0, .30, .8, more="float w=cloud(p.xy*.12); m.colour*=.6+.6*w; if(w>.70){ m.colour=vec3(.16,.15,.14); m.metal=.8; m.coat=0.; }"),
    "wood": kind("#80502c", 0, .30, .55, painted=True), "plate": kind("#0d0e0f", 0, .35, .4, painted=True), "thread": kind("#e8d2a4", 0, .7), "print": kind("#808080", 0, .5, .2, painted=True), "leather": kind("#5b8aa3", 0, .6, painted=True),
}


FONT_NAMES = {"saira.ttf": "Saira", "rokkitt.ttf": "Rokkitt", "josefin.ttf": "Josefin", "garamond.ttf": "Garamond"}


class Forge:
    def __init__(self, size, light, extra=None, glows=False, exposure=1.0):
        self.size, self.light, self.kinds, self.glows, self.exposure = size, light, KINDS | (extra or {}), glows, exposure
        self.ids, self.code, self.holes, self.windows, self.floor, self.bump = {}, [], [], [], None, "0."
        self.wet, self.parts, self.lamp_glass = [], [], "glass"
        self.grooves, self.outline = "", None
        self.face = self.relief = self.glow = self.heights = ""

    def of(self, name, centre=(0, 0)):
        return self.ids.setdefault((name, centre if self.kinds[name]["grain"] in (1, 2) else (0, 0)), len(self.ids) + 1)

    def add(self, shape, name, centre=(0, 0)):
        self.code.append(f"h=U(h,vec2({shape},{self.of(name, centre)}.));")

    def near(self, *box):
        """What follows is only looked at near this circle (x, y, r) or box (x, y, w, h)."""
        x, y, *more = box
        self.code.append(("{ float b=%s; if(b>9.) h.x=min(h.x,b); else {" % (f"length(q-{v2(x, y)})-{more[0]:.1f}" if len(more) == 1 else f"box(q-{v2(x + more[0] / 2, y + more[1] / 2)},{v2(more[0] / 2, more[1] / 2)},0.)")))
        return self

    def __enter__(self): return self
    def __exit__(self, *_): self.code.append("} }")

    def print(self, drawn, shines=False, raised=False):
        """Paint on whatever lies there. What shines gives light at night; what is raised stands up."""
        self.face += drawn
        if shines: self.glow += drawn
        if raised: self.relief += drawn

    def board(self, name, bump="0."):
        self.floor, self.bump = self.of(name), bump

    def name_of_the_floor(self):
        return next(name for (name, _), number in self.ids.items() if number == self.floor)

    def disc(self, x, y, r, low, high, name, soft=1.5, up=""):
        self.add(f"ext(disc(q-{v2(x, y)},{r:.2f}),p.z{up},{n(low, high)},{soft:.2f})" + ("*.7" if up else ""), name, (x, y))

    def ring(self, x, y, inner, outer, low, high, name, soft=1.5, up=""):
        self.add(f"ext(ring(q-{v2(x, y)},{n(inner, outer)}),p.z{up},{n(low, high)},{soft:.2f})" + ("*.7" if up else ""), name, (x, y))

    def box(self, x, y, w, h, low, high, name, corner=4, soft=1.5, up=""):
        self.add(f"ext(box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},{corner:.1f}),p.z{up},{n(low, high)},{soft:.2f})" + ("*.7" if up else ""), name, (x + w / 2, y + h / 2))

    def inside(self, corners, round_=0):
        """How far a point lies outside a convex shape, or outside several that overlap and form one."""
        if isinstance(corners[0][0], tuple):
            joined = self.inside(corners[0], round_)
            for more in corners[1:]: joined = f"min({joined},{self.inside(more, round_)})"
            return joined
        turns = [(b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) for a, b, c in zip(corners, corners[1:] + corners[:1], corners[2:] + corners[:2])]
        if min(turns) < -1e-6 < 1e-6 < max(turns): raise ValueError(f"not convex: {corners}")
        if sum(ax * by - bx * ay for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1])) < 0: corners = corners[::-1]
        edges = [(a, b, math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(corners, corners[1:] + corners[:1])]
        inside = "-1e3"
        for (ax, ay), (bx, by), long in edges:
            inside = f"smax({inside},dot(q-{v2(ax, ay)},vec2({(by - ay) / long:.4f},{-(bx - ax) / long:.4f})),{max(round_, .1):.1f})"
        return inside

    def frame(self, corners, name, wide=16, high=14, deep=6, glass="glass", low=-90):
        """A frame milled to an edge all round, with a dark glass inside."""
        every = [c for part in corners for c in part] if isinstance(corners[0][0], tuple) else corners
        x, y = min(c[0] for c in every) - wide, min(c[1] for c in every) - wide
        with self.near(x, y, max(c[0] for c in every) + wide - x, max(c[1] for c in every) + wide - y):
            self.code.append(f"{{ float d={self.inside(corners)}; h=U(h,vec2(max(max(max(d-{wide:.1f},-d),p.z-({high:.1f}-abs(d-{wide * .55:.2f})*.62)),{low:.1f}-p.z)*.75,{self.of(name)}.)); h=U(h,vec2(max(max(d-1.,p.z-({high - wide * .34 - deep:.1f})),{low:.1f}-p.z),{self.of(glass)}.)); }}")

    def seam(self, box, corner, name="thread", stitch=19):
        """A seam around a box with round corners. The stitches keep their distance, lean a little, and end inside the leather."""
        x, y, w, h = box
        quarter = w / 2 + h / 2 - 2 * corner + math.pi * corner / 2
        stitch = quarter / round(quarter / stitch)
        way = f"along(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},{corner:.1f})"
        self.grooves += f"-1.5*exp(-pow({way}.x/3.4,2.))"
        self.code.append(f"{{ vec2 e={way},m=q-{v2(x + w / 2, y + h / 2)}; if(abs(e.x)>9.) h.x=min(h.x,max(abs(e.x)-6.,p.z-6.)); else {{ float a=mod(e.y,{stitch:.4f})-{stitch / 2:.4f}; h=U(h,vec2((length(vec3(max(abs(a)-{stitch * .29:.2f},0.),e.x-a*.13*sign(m.x*m.y),p.z+.1+a*a*.06))-2.)*.8,{self.of(name)}.)); }} }}")

    def edge(self, box, corner, trim):
        """The board ends here. trim is the metal around it, or a thread for a seam."""
        x, y, w, h = box
        self.outline = f"box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},{corner:.1f})"
        if trim == "thread":
            self.seam((x + 8, y + 8, w - 16, h - 16), corner - 8, trim)
        else:
            self.add(f"ext(abs({self.outline}+3.6)-3.6,p.z,-20.,6.,3.)", trim)

    def poly(self, corners, low, high, name, round_=0, soft=1.5):
        """A convex plate, corners clockwise on the screen."""
        inside = self.inside(corners, round_)
        self.add(f"ext({inside},p.z,{n(low, high)},{soft:.2f})", name)

    def screw(self, x, y, r, z=0, name="steel", turned=25):
        self.add(f"max(ext(disc(q-{v2(x, y)},{r:.1f}),p.z,{n(z - 2, z + r * .55)},{r * .3:.2f}),-box(turn({turned}.)*(q-{v2(x, y)}),{v2(r * 1.2, r * .13)},0.)-step(p.z,{z + r * .2:.2f})*9.)", name, (x, y))

    def rivet(self, x, y, r, z=0, name="iron"):
        self.add(f"ball(vec3(q-{v2(x, y)},p.z-({z - r * .45:.2f})),{r:.1f})", name)

    def rivets(self, y, start, step, r, name="iron", z=0, upright=False):
        a, b = ("y", "x") if upright else ("x", "y")
        self.add(f"max(ball(vec3(mod(q.{a}-{start:.1f},{step:.1f})-{step / 2:.1f},q.{b}-{y:.1f},p.z-({z - r * .45:.2f})),{r:.1f}),HO(q))", name)

    def pipe(self, points, r, name, z=None, bend=30):
        """A pipe through these points, bent at each corner."""
        self.parts.append((f"pipe at {round(points[1][0])},{round(points[1][1])}", "pipe", (points, r)))
        way = [points[0]]
        for before, at, after in zip(points, points[1:], points[2:]):
            towards = lambda other: (at[0] + (other[0] - at[0]) * bend / math.dist(at, other), at[1] + (other[1] - at[1]) * bend / math.dist(at, other))
            a, b = towards(before), towards(after)
            way += [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * e for p, c, e in zip(a, at, b)) for t in (step / 7 for step in range(8))]
        way.append(points[-1])
        z = r * .9 if z is None else z
        xs, ys = [p[0] for p in way], [p[1] for p in way]
        shape = "1e3"
        for a, b in zip(way, way[1:]): shape = f"min({shape},seg(q,{v2(*a)},{v2(*b)}))"
        with self.near(min(xs) - r, min(ys) - r, max(xs) - min(xs) + 2 * r, max(ys) - min(ys) + 2 * r):
            self.add(f"length(vec2({shape},p.z-({z:.1f})))-{r:.1f}", name)

    def nut(self, x, y, across, along, upright, name="brass", z=None):
        """A union nut round a pipe: seen from above, three of its six sides."""
        a, b = ("x", "y") if upright else ("y", "x")
        z = across * .42 if z is None else z
        c = f"abs(vec2(q.{a}-{(x if upright else y):.1f},p.z-({z:.1f})))"
        with self.near(x, y, max(across, along) * .75):
            self.code.append(f"{{ vec2 c={c}; float d=max(c.x*.5+c.y*.866,c.x)-{across / 2:.1f}; vec2 w=vec2(d+1.5,abs(q.{b}-{(y if upright else x):.1f})-{along / 2 - 1.5:.1f}); h=U(h,vec2(min(max(w.x,w.y),0.)+length(max(w,0.))-1.5,{self.of(name)}.)); }}")

    def handwheel(self, x, y, r, name="red paint", z=22, spokes=5, turned=0):
        with self.near(x, y, r * 1.25):
            self.code.append(f"{{ vec3 c=vec3(turn({turned}.)*(q-{v2(x, y)}),p.z-{z}.); float a=atan(c.y,c.x); float w={2 * math.pi / spokes:.5f}; float s=mod(a+w*.5,w)-w*.5; vec2 e=length(c.xy)*vec2(cos(s),sin(s)); float d=torus(c,{r:.1f},{r * .115:.2f}); d=smin(d,length(vec2(seg(e,vec2(0.),vec2({r:.1f},0.)),(c.z+3.)*1.1))-{r * .075:.2f},{r * .12:.1f}); d=smin(d,ext(disc(c.xy,{r * .22:.1f}),c.z,-8.,3.,2.),4.); h=U(h,vec2(d,{self.of(name)}.)); }}")
            self.disc(x, y, r * .11, z - 20, z + 6, "brass", 1.5)

    def joint(self, x, y, arms, pipe=6, z=6, body="old brass"):
        """A cast fitting where pipes meet: a round body with a collar on each arm. arms names the sides, as in "udlr"."""
        self.add(f"length(vec3(q-{v2(x, y)},p.z-{z:.1f}))-{pipe * 1.75:.1f}", body, (x, y))
        for side in arms:
            across, down = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}[side]
            self.nut(x + across * pipe * 2.1, y + down * pipe * 2.1, pipe * 3.3, pipe * 1.35, across == 0, body, z)

    def valve(self, x, y, r, upright, pipe=10, z=17, spokes=5, turned=0, body="old brass", wheel="valve paint"):
        """A stop valve in a pipe: a cast body between two union nuts, a bonnet, and a thick cast wheel on its stem."""
        self.parts.append((f"valve at {x},{y}", "circle", (x, y, r * 1.14)))
        along = (lambda d: (x, y + d)) if upright else (lambda d: (x + d, y))
        for d in (-pipe * 2.7, pipe * 2.7): self.nut(*along(d), pipe * 3.1, pipe * 1.5, upright, body, z)
        high = z + pipe * 3.4
        with self.near(x, y, r * 1.3):
            axis = "vec3(1.6,.8,1.)" if not upright else "vec3(.8,1.6,1.)"
            self.code.append(f"{{ vec3 c=vec3(q-{v2(x, y)},p.z-{z:.1f}); float d=smin(length(c/{axis})*.8-{pipe * 1.35:.1f},ext(disc(c.xy,{pipe * 1.2:.1f}),c.z,0.,{pipe * 2.1:.1f},2.),6.); h=U(h,vec2(d*.8,{self.of(body)}.)); }}")
            self.code.append(f"{{ vec3 c=vec3(q-{v2(x, y)},p.z); vec2 e=abs(turn(12.)*c.xy); float d=max(e.x*.866+e.y*.5,e.y)-{pipe * .95:.1f}; h=U(h,vec2(ext(d,c.z,{z + pipe * 1.6:.1f},{z + pipe * 2.6:.1f},1.5),{self.of(body)}.)); }}")
            self.disc(x, y, pipe * .34, z, high + pipe * .9, "steel", 1)
            self.code.append(f"{{ vec3 c=vec3(turn({turned}.)*(q-{v2(x, y)}),p.z-{high:.1f}); float a=atan(c.y,c.x),l=length(c.xy); float w={2 * math.pi / spokes:.5f}; float s=mod(a+w*.5,w)-w*.5; vec2 e=l*vec2(cos(s),sin(s));"
                             f" float rim=length(vec2(l-{r:.1f},c.z*1.15))-{r * .125:.2f}-{r * .014:.2f}*cos(a*{spokes * 4}.); float arm=length(vec2(e.y,(c.z+{r * .07:.1f}*(1.-l/{r:.1f})*2.)*.8))-{r * .062:.2f}-{r * .035:.2f}*l/{r:.1f}; arm=max(arm,l-{r:.1f});"
                             f" float d=smin(rim,arm,{r * .16:.1f}); d=smin(d,ext(disc(c.xy,{r * .20:.1f}),c.z,-{r * .22:.1f},{r * .10:.1f},2.5),{r * .10:.1f}); h=U(h,vec2(d*.85,{self.of(wheel, (x, y))}.)); }}")
            self.code.append(f"{{ vec3 c=vec3(turn({turned + 15}.)*(q-{v2(x, y)}),p.z); h=U(h,vec2(ext(box(c.xy,vec2({r * .09:.1f}),1.),c.z,{high:.1f},{high + r * .20:.1f},1.),{self.of(body)}.)); }}")

    def rod(self, at, turned, start, end, r, z, name):
        """A round rod that begins and ends so far from a point, turned clockwise from the top."""
        self.add(f"pipe(vec3(q,p.z-({z:.1f})),{v2(*point(at, start, turned))},{v2(*point(at, end, turned))},{r:.1f})", name)

    def loop(self, at, turned, start, end, tip, half, r, z, name):
        """An open hand of wire: a long loop with a tip."""
        a, b = (point(at, along, turned) for along in (start, end))
        self.add(f"(length(vec2(seg(q,{v2(*a)},{v2(*b)})-{half:.1f},p.z-({z:.1f})))-{r:.1f})", name)
        self.rod(at, turned, end + half, tip, r, z, name)

    def gauge(self, x, y, r, rim="brass", face="white dial", flange=.13, screws=8, depth=14, screw="steel", lip=None):
        self.holes.append((x, y, r * 1.0)); self.parts.append((f"dial at {round(x)},{round(y)}", "circle", (x, y, r * (1.035 + max(0, flange - .035)))))
        with self.near(x, y, r * (1 + flange) + 2):
            if flange:
                self.ring(x, y, r * .99, r * (1 + flange), -30, 8, rim, 3)
                for at in range(screws): self.screw(*point((x, y), r * (1.02 + flange * .5), (at + .5) * 360 / screws), max(2.6, r * flange * .20), 8, screw, at * 47 % 180)
            self.ring(x, y, r * .985, r * 1.035, -30, 13, lip or rim, 3)
            self.ring(x, y, r * .965, r * .99, -30, 7, "black", 1.5)
            if self.kinds[face]["painted"]: self.print(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.kinds[face]["colour"]}"/>')
            self.disc(x, y, r * .975, -depth - 10, -depth, face, .3, "-H(q)*2.2*step(p.z,4.)" if face == "raised" else "")

    def turned_rim(self, x, y, r, cast, face, flange, screws, depth):
        """A cast flange, dirt where no cloth reaches, and a round bead turned on a lathe."""
        self.gauge(x, y, r, cast, face, flange, screws, depth, screw="old brass", lip="brass")
        self.ring(x, y, r * 1.034, r * 1.034 + max(1.2, r * .010), -30, 8.7, "dirt", .4)
        self.add(f"torus(vec3(q-{v2(x, y)},p.z-{11.5 if r > 60 else 12.5}),{r * 1.008:.2f},{r * .027:.2f})", "brass", (x, y))
        self.ring(x, y, r * (1 + flange) - max(1.4, r * .014), r * (1 + flange) + .5, -30, 9.4, "brass", 1.2)

    def slot(self, box, rim="steel", edge=5, up=3, corner=4, inside="glass", deep=6):
        """A window with a rim, dark glass inside."""
        x, y, w, h = box
        self.windows.append((x, y, w, h, edge * .5)); self.parts.append((f"window at {round(x)},{round(y)}", "box", (x - edge, y - edge, w + 2 * edge, h + 2 * edge)))
        with self.near(x - edge - 2, y - edge - 2, w + 2 * edge + 4, h + 2 * edge + 4):
            c, half, low = v2(x + w / 2, y + h / 2), v2(w / 2, h / 2), -20 if up > -10 else up - 14
            self.add(f"ext(max(box(q-{c},{half},{corner:.1f})-{edge:.1f},-box(q-{c},{half},{corner:.1f})),p.z,{low:.0f}.,{up:.1f},{min(edge * .4, 2):.1f})", rim, (x + w / 2, y + h / 2))
            self.add(f"ext(box(q-{c},{half},{corner:.1f})-.5,p.z,{low:.0f}.,{up - deep:.1f},.3)", inside)

    def well(self, x, y, r, rim="steel", up=4, edge=4):
        self.holes.append((x, y, r + 1)); self.parts.append((f"lamp at {round(x)},{round(y)}", "circle", (x, y, r + edge)))
        with self.near(x, y, r + edge + 2):
            self.ring(x, y, r, r + edge, -20, up, rim, min(edge * .45, 2)); self.disc(x, y, r + .5, -20, up - 5, self.lamp_glass, .3)

    def plate(self, box, name="plate", rim=None, high=4, screws=(), corner=5, relief=1.2):
        x, y, w, h = box
        more = 4 if rim else 0
        self.parts.append((f"plate at {round(x)},{round(y)}", "box", (x - more, y - more, w + 2 * more, h + 2 * more)))
        if self.kinds[name]["painted"]: self.print(rect(x, y, w, h, fill=self.kinds[name]["colour"], rx=corner))
        with self.near(x - 6, y - 6, w + 12, h + 12):
            if rim: self.box(x - 4, y - 4, w + 8, h + 8, -4, high - 1, rim, corner + 2)
            self.box(x, y, w, h, -4, high, name, corner, 1.2, f"-H(q)*{relief}*step(p.z,{high + 3}.)" if relief else "")
            for sx, sy, r in screws: self.screw(sx, sy, r, high, "steel", (sx * 7 + sy) % 180)

    def scene(self, cut_out=False):
        cut = "".join(f"d=max(d,{r:.1f}-length(q-{v2(x, y)}));" for x, y, r in self.holes)
        cut += "".join(f"d=max(d,-box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},2.)+{edge:.1f});" for x, y, w, h, edge in self.windows)
        outline = f"d=smax(d,{self.outline},7.);" if self.outline else ""
        floor = f"float bump=0.; if(p.z<6.) bump={self.bump}{self.grooves}; float d=(p.z-bump)*.85; {cut}{outline} h=U(h,vec2(d,{self.floor}.));" if self.floor else ""
        within = "float HO(vec2 q){ float d=-1e3; " + "".join(f"d=max(d,{r * 1.16:.1f}-length(q-{v2(x, y)}));" for x, y, r in self.holes) + "".join(f"d=max(d,-box(q-{v2(x + w / 2, y + h / 2)},{v2(w / 2, h / 2)},4.)+{edge + 4:.1f});" for x, y, w, h, edge in self.windows) + "return d; }\nfloat HI(vec2 q){ float d=-1e3; " + "".join(f"d=max(d,{r * 1.01:.1f}-length(q-{v2(x, y)}));" for x, y, r in self.holes) + "return d; }\n"
        within += "float WET(vec2 q){ float w=0.; vec2 e; " + "".join(f"e=(q-{v2(x, y)})/{r:.1f}; e.y*=e.y>0.?.5:1.2; w=max(w,1.-length(e));" for x, y, r in self.wet) + "return clamp(w*1.5,0.,1.); }\n"
        return within + getattr(self, "folds", "") + "vec2 map(vec3 p){ vec2 q=p.xy,h=vec2(" + ("40." if cut_out else "p.z+80.") + ",0.); " + floor + "\n" + "\n".join(self.code) + "\nreturn h; }"

    def materials(self):
        found = "if(id<.5){ m.colour=vec3(.005); m.rough=.8; }"
        for (name, centre), number in self.ids.items():
            k = self.kinds[name]
            paint = "vec4 t=F(p.xy); if(t.a>.01){ m.colour=mix(m.colour,t.rgb,t.a); m.metal*=1.-t.a; m.rough=mix(m.rough,.5,t.a*.6); } m.shine+=texture(glow,p.xy/size).rgb*%s;" % (self.glows or 0.) if k["painted"] else ""
            found += f"\nelse if(id<{number + .5}){{ m.colour=vec3({','.join(map(str, linear_colour(k['colour'])))}); m.metal={k['metal']:.2f}; m.rough={k['rough']:.2f}; m.coat={k['coat']:.2f}; m.grain={k['grain']}; m.amount={k['amount']:.3f}; m.centre={v2(*centre)}; {k['more']} {paint} {k['worn']} }}"
        return found

    def picture(self, name, passes=110, fonts=("saira.ttf",), cut=False):
        white = self.relief
        for colour in {part[:7] for part in white.split('fill="')[1:] if part.startswith("#")}:
            white = white.replace(f'fill="{colour}"', 'fill="#fff"')
        return calculated(name, self.size, self.scene(cut), self.materials(), {FONT_NAMES[file]: FONTS / file for file in fonts}, face=self.face, relief=self.heights or white, glow=self.glow,
                          light=self.light, passes=passes, exposure=self.exposure, cut=cut)


def shown(where, x, y, width, height):
    return f'<image href="{where.as_uri()}" x="{x}" y="{y}" width="{width}" height="{height}"/>'


SHADE = "".join(f'<filter id="{name}" x="-60%" y="-10%" width="260%" height="150%"><feDropShadow dx="{3 * k}" dy="{5 * k}" stdDeviation="{2.4 * k}" flood-color="#000" flood-opacity=".6"/></filter>' for name, k in (("hand_shadow", 1), ("small_hand_shadow", .5)))


def with_shadow(where, side, above, below, tall=None):
    """A hand from its calculated picture, with its shadow. The shadow falls to the right and down, so the hand needs more room than its picture. One that ends above its hub, after `tall` points, has that room already below it."""
    drawn, small = shown(where, -side, -above, 2 * side, tall or above + below), above < 50
    beside, over, under = (2, 1, 2) if small else (6, 2, 7)
    return Hand(f'<g filter="url(#{"small_" if small else ""}hand_shadow)">{drawn}</g>', side + beside, above + over, below + (0 if tall else under))


def hand(name, length, wide, hub, light, colour=None, hub_kind="steel", glow=None, tail=.22, tip=.3, passes=60, cone=False, cap=False, metals=None):
    """One hand from metal, or painted: broad at the hub, narrow at the tip, with a ridge along it."""
    side, above, below = round(max(wide * .5, hub)) + 4, round(length) + 3, round(max(length * tail, hub)) + 5
    extra = {"painted hand": kind(colour, 0, .45, .3, more=f"m.shine=vec3({','.join(str(round(c * glow, 4)) for c in linear_colour(colour))});" if glow else "")} if colour else {"painted hand": KINDS["steel"]}
    extra |= metals or {}
    forge = Forge((2 * side, above + below), dict(light, eye="500."), extra, exposure=1.05)
    a = f"q-{v2(side, above)}"
    forge.code.append(f"{{ vec2 e={a}; float y=-e.y,x=abs(e.x); float w=mix({wide / 2:.2f},{wide / 2 * tip:.2f},clamp((y+{length * tail:.1f})/{length * (.93 + tail):.1f},0.,1.)); w=min(w,max(0.,({length:.1f}-y)*{max(.25, wide * tip / 2 / (length * .07)):.3f})); float d=max(x-w,max(y-{length:.1f},-y-{length * tail:.1f})); h=U(h,vec2(max(d,max(p.z+x*.5-4.,-p.z-2.))*.75,{forge.of('painted hand')}.)); }}")
    if cap == "flat":
        extra["silver hub"] = forge.kinds["silver hub"] = kind("#c6c8c9", .30, .34, 0, 3, .08)
        forge.disc(side, above, hub, -2, 6, "black", 1.5); forge.disc(side, above, hub * .70, 0, 10, "silver hub", 2)
    elif cap:
        forge.disc(side, above, hub, -2, 6, "black", 1.5)
        forge.add(f"(length(vec3({a},(p.z+{hub * .55:.1f})*1.15))-{hub * 1.12:.2f})*.8", hub_kind, (side, above)); forge.ring(side, above, hub * .30, hub * .42, 0, 6 + hub * .42, hub_kind, .9)
    elif cone: forge.code.append(f"{{ float l=length({a}); h=U(h,vec2(max(max(l-({hub:.2f}-max(p.z-3.,0.)*.42),p.z-{3 + hub * 1.15:.2f}),-p.z-2.)*.85,{forge.of(hub_kind, (side, above))}.)); }}")
    else: forge.disc(side, above, hub, -2, 7, hub_kind, 2); forge.screw(side, above, hub * .5, 7, hub_kind, 30)
    return with_shadow(forge.picture(f"hand-{name}", passes, cut=True), side, above, below)


def made_hand(name, light, side, above, below, kinds, build, passes=60, exposure=1.05):
    """A hand put together by the look: build(forge, hub) draws it upright around its hub."""
    forge = Forge((2 * side, above + below), dict(light, eye="500."), kinds, exposure=exposure)
    build(forge, (side, above))
    return with_shadow(forge.picture(f"hand-{name}", passes, cut=True), side, above, below)


def far_hand(name, inner, outer, half, light, enamel):
    """A thin rod that turns around a hub far away from it: only what lies between the two distances from there is seen."""
    side, above, tall = math.ceil(half) + 4, round(outer) + 3, round(outer - inner) + 10
    forge = Forge((2 * side, tall), dict(light, eye="500."), {"needle": enamel}, exposure=1.05)
    forge.rod((side, above), 0, inner, outer, half, 4, "needle")
    return with_shadow(forge.picture(f"hand-{name}", 90, cut=True), side, above, 2, tall)


CAST = "float w=cloud(p.xy*.012); float v=cloud(p.xy*.05+5.); m.colour*=.70+.55*w; m.rough=mix(.30,.50,smoothstep(.3,.7,v)); float wet=smoothstep(.15,.85,WET(p.xy))*smoothstep(.25,.62,cloud(p.xy*.22+2.)); m.colour=mix(m.colour,mix(vec3(.045,.022,.013),vec3(.105,.045,.021),v),wet*.62); m.metal*=1.-wet; m.coat*=1.-wet; m.rough+=.25*wet;"
KINDS |= {"dirt": kind("#1a130a", 0, .7)}
KINDS |= {"push button": kind("#e9e4d3", 0, .22, .6, painted=True)}
KINDS |= {"valve paint": kind("#8e1a12", 0, .34, .55, grain=1, more="float w=cloud(p.xy*.10); m.colour*=.55+.65*w; float l=length(p.xy-m.centre); m.grain=0; float worn=smoothstep(.50,.62,cloud(p.xy*.16+7.)+.10*sin(l*.9)); if(worn>.5){ m.colour=mix(vec3(.20,.18,.165),vec3(.10,.045,.022),step(.60,cloud(p.xy*.3))); m.metal=.75; m.coat=0.; m.rough=.36; }"), "cast iron": kind("#3d3b39", .35, .42, .30, more=CAST), "red enamel": kind("#7c1410", 0, .22, .9, painted=True), "sign": kind("#efe6cf", 0, .22, .8, painted=True), "well": kind("#050505", 0, .7), "sleeper": kind("#4b3524", 0, .7, more="m.colour*=.6+.8*noise(p.xy*vec2(.06,.9));"), "gravel": kind("#6e675d", 0, .8, more="m.colour*=.45+1.0*hash(floor(p.xy*.35)+3.)*.5+.4*cloud(p.xy*.1);")}


def medal(name, light, metal="brass", ground="black", heights="", more=None, passes=110, printed="", exposure=1.0, glows=False, fonts=("saira.ttf",)):
    """A round picture of 200 points: what `heights` shows bright stands up from the ground like the relief of a medal. `more` adds parts."""
    s = Forge((200, 200), dict(light, eye="900."), exposure=exposure, glows=glows)
    s.board(ground)
    if heights:
        s.heights = f'<filter id="soft" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="1.1"/></filter><rect width="200" height="200" fill="#000"/><g filter="url(#soft)" transform="translate(100 100)">{heights}</g>'
        s.add("(p.z-H(q)*11.+1.)*.45", metal)
    if printed: s.print(f'<g transform="translate(100 100)">{printed}</g>', shines=glows)
    if more: more(s)
    where = s.picture(f"medal-{name}", passes, fonts)
    clip = "round" + name.replace(" ", "")
    return f'<clipPath id="{clip}"><circle r="100"/></clipPath><g clip-path="url(#{clip})">{shown(where, -100, -100, 200, 200)}</g>'


def stops(radius, light, colour="#c22418", metal="steel", stone="ruby"):
    """The stop for the speed needle: a steel jaw on the ring that holds an enamelled arm. What shines over it once the car is too fast stays a drawing."""
    above, side = stop_size(radius)
    k, tall = radius / DRAWN_FOR, round(radius * .30)
    at = lambda x, y: (side + x * k, above + y * k)
    s = Forge((2 * side, tall), dict(light, eye="500."), {"arm": kind(colour, 0, .28, .8)}, exposure=1.05)
    s.poly([at(-1.8, -194), at(7.8, -194), at(5.0, -163), at(3, -159.5), at(1.0, -163)], -2, 4 * k, "arm", .4, 1.4)
    s.poly([at(-17, -205), at(23, -205), at(16, -178), at(-10, -178)], -2, 8 * k, metal, 2.5, 2.4)
    for y in (-201, -198): s.box(*at(-9, y), 24 * k, 1.2 * k, 7 * k, 9 * k, "dark steel", .3, .4)
    x, y = at(3, -189)
    s.ring(x, y, 4.6 * k, 7.4 * k, 5, 10.5 * k, metal, 1); s.disc(x, y, 4.8 * k, 0, 9.5 * k, stone, 2.4 * k)
    name = f"stop-{radius}"
    return {"LimitStop": with_shadow(s.picture(name, 90, cut=True), side, above, 2, tall), "LitStop": Hand(shining_stop(radius), side, above, 2)}


class Real:
    """Goes before the class of a drawn look: its background is calculated, and lamps are signs behind dark glass."""
    passes, sidebar_trim = 110, "satin"

    def forged(self, theme, layout):
        raise NotImplementedError

    def background(self, theme, layout):
        return shown(self.forged(theme, layout).picture(f"{self.name}-{layout.name}-{'Night' if theme['shines'] else 'Day'}", self.passes, tuple(self.fonts.values())), 0, 0, *layout.size)

    def shapes(self, theme):
        return super().shapes(theme) + SHADE

    def main(self, maker, chrome):
        rays.CHROME = chrome
        rays.calculate_ahead(self.draw_everything)
        super().main(maker, chrome)

    def draw_everything(self):
        windows = {self.window(mode, layout.name) for mode in self.themes for layout in (self.full, self.panel)}
        for _ in itertools.chain(self.drawings(), *(window.drawings() for window in windows)):
            pass

    # What the tile for the choice of looks shows of the wide screen: left, top and width. Then the colours of the sidebar's writing, and what it is made of.
    tile_view, front, quiet, mark, behind_chosen, sidebar_board = (580, 60, 440), "#fff3dc", "#e8dccb", "#ffb84a", "#00000060", ""

    def tile(self, theme):
        (left, top, width), needle = self.tile_view, ""
        if "SpeedNeedle" in self.full.needles:
            hub, rests_at = self.full.needles["SpeedNeedle"]
            needle = placed(self.hands(self.full, theme)["SpeedNeedle"].drawn, *hub, 1, rests_at + 90)
        return f'<svg width="106" height="60" viewBox="{left} {top} {width} {width * 60 / 106:.1f}">{self.background(theme, self.full)}{needle}</svg>'

    def bare_sidebar(self, theme, size):
        """A piece of the board the instruments sit in."""
        whole = self.forged(theme, self.panel)
        board = Forge(size, self.light(theme), whole.kinds)
        board.folds = getattr(whole, "folds", "")
        board.board(self.sidebar_board or whole.name_of_the_floor(), "0." if self.sidebar_board else whole.bump)
        return board

    def sidebar(self, theme):
        size = 178, 600
        board = self.bare_sidebar(theme, size)
        self.finish_sidebar(board, *size)
        board.edge(SIDEBAR, SIDEBAR_CORNER, self.sidebar_trim)
        return {"back": SIDEBAR_SHADOW + shown(board.picture(f"{self.name}-sidebar", self.passes, cut=True), 0, 0, *size), "front": self.front, "quiet": self.quiet, "tile": self.behind_chosen, "mark": self.mark}

    def finish_sidebar(self, board, width, height):
        """For a look whose board is painted or grained."""

    def lamp(self, name, radius, theme, on):
        mark = icon(name, (0, 0), radius * 1.22, theme.get("lamps", {}).get(name, LAMP_COLOURS[name]) if on else theme.get("lamp_off", "#30363a"))
        return shining(mark) if on else mark
