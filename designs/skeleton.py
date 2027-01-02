"""The look after a watch without a back: a milled frame on blue leather, with wheels that turn along with the hands for the speed and the power."""
import math
import sys
from dataclasses import dataclass

from assembly import FULL, PANEL, Wheels
from bench import FREEZING, ICE, SPEEDS, Dial, RedScale, bent, sector
from drawing import arc, icon, kilowatts_at, light, path, placed, rect, shining, ticks, type_
from drawn_look import FONTS, Bars, DrawnLook, Hand, LAMP_COLOURS, Layout, two_rows
from forge import SHADE, Forge, Real, brighter, kind, shown, with_shadow
from rays import calculated
from round_window import Scene
from segments import DOOR_SIGNS
from vintage_pictures import point

INK, RED, GROOVE = "#f4f4f0", "#e0261a", "#4a4e53"
STEEL, BRASS = ".78,.79,.80", ".98,.60,.20"
THEMES = {"Day": dict(leather=("#8db4c9", "#4d7389"), ink="#ffffff", lit="#ffffff", quiet="#a9afb4", red="#ff3b2e", shines=False),
          "Night": dict(leather=("#2a4454", "#0d1920"), ink="#dff3ff", lit="#ffffff", quiet="#6f7b84", red="#ff3b2e", shines=True)}
SPEED, POWER, BATTERY, HALF, MOST_SPEED, MOST_POWER = 132, 125, 115, 62, 240, 80
MAIN, LEFT, RIGHT = ((800, 270), 246), ((330, 316), 166), ((1270, 316), 166)
SPLIT_AT, BATTERY_AT, DOORS_AT = ((259, 268), 64), ((401, 268), 64), ((330, 393), 64)
PANEL_MAIN, PANEL_LEFT, PANEL_RIGHT = ((288, 182), 166), ((106, 410), 96), ((470, 410), 96)
PANEL_SPLIT, PANEL_BATTERY, PANEL_DOORS = ((65, 385), 39.5), ((147, 385), 39.5), ((106, 457), 39.5)
WHEELS = Wheels("skeleton", {"speed": (41, 62), "panel_speed": (27, 40), "window": (20, 31), "limit": (21, 36), "panel_window": (18, 28), "panel_limit": (16, 34)},
                {"Odometer": {6: "tenth"}, "TripCounter": {4: "tenth"}, "SpeedLimit": dict.fromkeys(range(3), "sign"), "Speed": dict.fromkeys(range(3), "lit")}, {"Odometer": (6, "dot", .4), "TripCounter": (4, "dot", .4)}, fades=True)
DAY = dict(light1="-.50,-.72,.62", size1=".50,.20", colour1="8.5,8.4,8.2", light2=".96,-.05,.55", size2=".09,.6", colour2="4.6,5.0,5.6", room=".045,.05,.06", ceiling=".95,.96,1.0", eye="820.")
NIGHT = brighter(dict(light1="-.50,-.72,.62", size1=".50,.10", colour1="3.0,3.3,3.9", light2=".96,-.05,.55", size2=".06,.6", colour2="1.9,2.3,3.0", room=".010,.013,.018", ceiling=".16,.19,.24", eye="820."), 2.3)
PASSES, LABEL = 150, 14
# Where the needle of each door points to. Shut, all of them rest below the hub, one on top of the other.
DOOR_TURNS, SHUT = {"left_back": -120, "left_front": -72, "hood": -24, "trunk": 24, "right_front": 72, "right_back": 120}, 180


@dataclass(frozen=True)
class Gear:
    """A wheel in the works, placed for a dial whose works reach 150 points. part names the wheel if it turns, and way says which way. deep is how far below the ring it lies."""
    at: tuple
    radius: int
    teeth: int
    metal: int
    spokes: int
    turned: int
    deep: int
    way: int = 0
    part: str = ""


# What the materials of brass and steel are called, and how many teeth the wheel on the hub of a hand would have.
BRASS_WHEEL, STEEL_WHEEL, GEARING = 9, 10, 60
# How far from the middle the four rubies sit that hold the wheels.
RUBY = 80
GEARS = (Gear((0, -RUBY), 58, 40, BRASS_WHEEL, 5, 4, -46, 1, "PowerWheel1"), Gear((RUBY, 0), 50, 34, STEEL_WHEEL, 4, 10, -52, 1, "SpeedWheel1"),
         Gear((0, RUBY), 56, 38, BRASS_WHEEL, 5, 20, -46, -1, "PowerWheel2"), Gear((-RUBY, 0), 48, 32, STEEL_WHEEL, 4, 0, -52, -1, "SpeedWheel2"),
         Gear((62, -72), 26, 18, BRASS_WHEEL, 3, 8, -60), Gear((-66, 74), 30, 20, STEEL_WHEEL, 3, 3, -58), Gear((70, 78), 24, 16, BRASS_WHEEL, 3, 0, -60), Gear((-62, -74), 28, 18, STEEL_WHEEL, 3, 14, -58))
TURNING = [wheel for wheel in GEARS if wheel.part]
# The wheels between the small dials turn with the hand for the distance. They are placed for a dial with the radius of LEFT. Those behind the clock stand still.
SMALL_WORKS = [Gear(at, radius, teeth, metal, 5, 11, -44, 1, f"DistanceWheel{number}") for number, (at, radius, teeth, metal) in enumerate((((0, -100), 38, 30, BRASS_WHEEL), ((-98, 56), 36, 28, STEEL_WHEEL), ((98, 56), 36, 28, BRASS_WHEEL)), 1)]
WORKS, COVERED = .72 / 150, .70
f = lambda *v: ",".join(f"{x:.2f}" for x in v)


def slab(box, more, corner):
    x, y, w, h = box
    return f"box(q-vec2({f(x + w / 2, y + h / 2)}),vec2({f(w / 2 + more, h / 2 + more)}),{corner:.1f})"


def works_of(name, wheels, floor):
    """The wheels, and the four bridges with a ruby each that hold them."""
    turning = "".join(f"h=U(h,vec2(ext(gear(q-vec2({f(*wheel.at)})*s,{wheel.radius:.1f}*s,{wheel.teeth}.,{wheel.spokes}.,{math.radians(wheel.turned):.3f}),p.z,{f(wheel.deep, wheel.deep + 7)},.8),{wheel.metal}.));" for wheel in wheels)
    return f"""vec2 {name}(vec3 p,float r){{ float s=r/150.; vec2 h=vec2({"1e3" if floor is None else f"p.z+{floor}."},8.); vec2 q=p.xy; {turning}
 vec2 w=q; if(abs(w.x)>abs(w.y)) w=vec2(-w.y,w.x)*sign(-w.x*1.); w.y=-abs(w.y);
 float t=max(tri(w,vec2(-24.,-122.)*s,vec2(24.,-122.)*s,vec2(0.,-58.)*s)-9.*s,-(tri(w,vec2(-12.,-114.)*s,vec2(12.,-114.)*s,vec2(0.,-100.)*s)-3.*s));
 h=U(h,vec2(ext(t,p.z,-38.,-32.,1.2),11.));
 vec3 g=vec3(w-vec2(0.,-{RUBY}.)*s,p.z+31.); h=U(h,vec2(ext(ring(g.xy,6.*s,11.*s),p.z,-38.,-29.,1.),9.)); h=U(h,vec2(length(g*vec3(1,1,1.3))-6.6*s,12.));
 return h; }}"""


def scene_of(layout, lifted=False):
    """The shapes of a whole screen. lifted leaves out everything that lies below the wheels that turn, and those wheels."""
    full = layout.name == "full"
    dials = [MAIN, RIGHT, LEFT] if full else [PANEL_MAIN, PANEL_RIGHT, PANEL_LEFT]
    (mc, mr), (pc, pr), (oc, orad) = dials
    edge = 14 if full else 9
    V = lambda c: f"vec2({f(*c)})"
    small = [SPLIT_AT, BATTERY_AT, DOORS_AT] if full else [PANEL_SPLIT, PANEL_BATTERY, PANEL_DOORS]
    k, middle, rounding = orad / LEFT[1], layout.size[0] / 2, 13 if full else 8
    holes = [((440, 152), (556, 112), (508, 240)), ((474, 474), (586, 484), (518, 390))] if full else [((104, 213), (63, 301), (146, 301)), ((211, 353), (266, 378), (222, 424))]
    holes += [tuple((2 * middle - x, y) for x, y in reversed(h)) for h in holes]
    code = "const float LOW=-46.;\n"
    code += f"""
{"".join(works_of(name, [] if lifted else [wheel for wheel in GEARS if name == "right_works" or not wheel.part], None if lifted else 70 if full else 46) for name in ("works", "right_works"))}
vec2 cross_(vec3 p,float reach,float wide){{ vec2 q=turn(45.)*p.xy; q=abs(q); if(q.y>q.x) q=q.yx; float half_=wide*(.36+.16*q.x/reach); float d=max(q.y-half_,q.x-reach); d=max(d,-box(q-vec2(reach*.55,0.),vec2(reach*.22,wide*.07),wide*.06)); 
 vec2 h=vec2(ext(d,p.z,-28.,-17.,2.2)*.9,13.); h=U(h,vec2(ext(disc(q-vec2(reach*.90,0.),wide*.24),p.z,-20.,-13.5,1.2),14.)); vec2 e=q-vec2(reach*.90,0.); h.x=max(h.x,-ext(max(abs(e.x)*.866+abs(e.y)*.5,abs(e.y))-wide*.11,p.z,-16.,0.,.2)); 
 h=U(h,vec2(ext(disc(p.xy,wide*.60),p.z,-28.,-12.,3.),14.)); return h; }}
vec2 slot(vec3 p,float d,float up){{ return U(vec2(ext(max(d-6.,-(d-1.5)),p.z,LOW-14.,up,2.),15.),vec2(ext(d-2.,p.z,LOW-14.,up-5.,.5),16.)); }}
vec2 small(vec3 p,float r,float up){{ vec2 h=vec2(ext(ring(p.xy,r*.93,r*1.03),p.z,-40.,up,2.2),15.); return U(h,vec2(ext(disc(p.xy,r*.95),p.z,-40.,up-6.,.5),17.)); }}
vec2 map(vec3 p){{ vec2 q=p.xy; float hide=0.; if(p.z<LOW+4.) hide=cells(q*.17)*1.5+noise(q*.6)*.35; float in_=IN(q); vec2 h=in_<-6.?vec2(p.z+{3000 if lifted else 72}.,8.):vec2((p.z-LOW-hide)*.8,1.);
"""
    code += f"{{ float y=q.y-(26.-17.*(1.-pow((q.x-{middle:.1f})/{middle:.1f},2.))); float x=mod(q.x,22.)-11.; for(int i=0;i<2;i++){{ vec3 c=vec3(x,y-float(i)*13.,p.z-LOW-1.5); c.x-=clamp(c.x,-6.5,6.5); h=U(h,vec2(length(c)-1.9,2.)); }} }}\n"
    frame = f"smin(hull(q,{V(mc)},{mr + edge:.1f},{V(oc)},{orad + edge:.1f}),hull(q,{V(mc)},{mr + edge:.1f},{V(pc)},{pr + edge:.1f}),30.)"
    code = code.replace("vec2 map(vec3 p)", f"float IN(vec2 q){{ float d={frame};" + "".join(f"d=smax(d,-(tri(q,{V(a)},{V(b)},{V(c)})-{rounding}.),5.);" for a, b, c in holes) + "return d; }\nvec2 map(vec3 p)")
    code += "{ float d=in_;" + "".join(f"d=max(d,-disc(q-{V(c)},{r * .985:.1f}));" for c, r in dials) + f" h=U(h,vec2(ext(d,p.z,LOW-14.,4.,{6 if full else 4}.),3.)); }}\n"
    # The dial of the speed.
    code += f"""{{ vec3 c=vec3(q-{V(mc)},p.z); float l=length(c.xy)-{mr * 1.02:.1f}; if(l>4.) h=U(h,vec2(l,0.)); else {{ float r={mr:.1f};
 h=U(h,vec2(ext(ring(c.xy,r*.952,r*1.0),p.z,-40.,7.,3.),15.)); float up=0.; if(p.z>-14.&&p.z<4.) up=H(q)*1.3;
 h=U(h,vec2(ext(ring(c.xy,r*.755,r*.955),p.z-up,-26.,-7.,.6)*.7,4.)); h=U(h,vec2(ext(ring(c.xy,r*.685,r*.757),p.z,-40.,-13.,.8),5.));
 vec2 w=works(c,r*.72); h=U(h,w); h=U(h,cross_(c,r*.755,r*.15)); h=U(h,vec2(ext(ring(c.xy,r*.445,r*.60),p.z,-13.,-7.,1.2),6.));
 float g=max(disc(c.xy,r*.945),max(r*.455+r*.05*c.x*c.x/(r*r*.25)*.6-c.y,abs(c.x)-r*.47-(c.y-r*.47)*.25)); h=U(h,vec2(ext(max(g,-(g+r*.016)),p.z,-20.,1.,1.4),15.)); h=U(h,vec2(ext(g+r*.01,p.z,-20.,-4.,.5),16.)); }} }}
{{ vec3 c=vec3(q-{V(pc)},p.z); float l=length(c.xy)-{pr * 1.03:.1f}; if(l>4.) h=U(h,vec2(l,0.)); else {{ float r={pr:.1f};
 h=U(h,vec2(ext(ring(c.xy,r*.94,r*1.0),p.z,-40.,7.,2.6),15.)); float up=0.; if(p.z>-14.&&p.z<4.) up=H(q)*1.0;
 h=U(h,vec2(ext(ring(c.xy,r*.735,r*.945),p.z-up,-26.,-7.,.5)*.7,18.)); h=U(h,vec2(ext(ring(c.xy,r*.60,r*.737),p.z,-40.,-12.,.6),5.)); h=U(h,vec2(ext(ring(c.xy,r*.585,r*.612),p.z,-40.,-8.,1.),15.));
 h=U(h,right_works(c,r*.60)); h=U(h,cross_(c,r*.62,r*.16)); }} }}
"""
    leaf = "".join(f"d=max(d,-smax(smax(length(c.xy)-r*.80,-(length(q-{V(a)})-{small[0][1] * 1.13:.1f}),{4 * k:.1f}),smax(-(length(q-{V(b)})-{small[0][1] * 1.13:.1f}),-(length(q-{V(e)})-{small[0][1] * 1.13:.1f}),{4 * k:.1f}),{8 * k:.1f}));" for a, b, e in ((small[0][0], small[1][0], small[2][0]),))
    code += f"""{{ vec3 c=vec3(q-{V(oc)},p.z); float l=length(c.xy)-{orad * 1.03:.1f}; if(l>4.) h=U(h,vec2(l,0.)); else {{ float r={orad:.1f};
 h=U(h,vec2(ext(ring(c.xy,r*.94,r*1.0),p.z,-40.,7.,2.6),15.)); float d=length(c.xy)-r*.945; {leaf}
 float core=1e3; h=U(h,vec2(ext(d,p.z,-22.,-8.,2.4),7.)); h=U(h,vec2(p.z+{3000 if lifted else 58}.,8.));
 {"".join(f"h=U(h,vec2(ball(vec3(q-vec2({f(oc[0] + wheel.at[0] * k, oc[1] + wheel.at[1] * k)}),p.z+33.),{5.5 * k:.1f}),12.));" for wheel in SMALL_WORKS)}
 float a=atan(c.y,c.x); float s=mod(a+.35,1.0472)-.5236; vec2 e=vec2(cos(s),sin(s))*length(c.xy)-vec2(r*.875,0.); h=U(h,vec2(ext(max(disc(e,{4.6 * k:.1f}),-ring(e,-1.,{1.4 * k:.1f})),p.z,-20.,-6.,1.),14.)); }} }}
"""
    code += "".join(f"h=U(h,small(vec3(q-{V(c)},p.z),{r:.1f},-2.));" for c, r in small)
    c, r = small[0]
    code += f"{{ vec2 c=abs(q-{V(c)}); h=U(h,vec2(ext(max(c.y-{r * .05:.2f},c.x-{r * .95:.2f}),p.z,-14.,-3.6,{min(2.4, r * .04):.2f}),15.)); }}\n"
    for name in ("Odometer", "Outside", "TripCounter", "RangeCounter", "Battery") if full else ("TripCounter", "Outside", "Battery", "RangeCounter"):
        x, y, w, h_ = layout.counters[name][1]
        code += f"h=U(h,slot(p,{slab((x, y - LABEL, w, h_ + LABEL), 4, 6)},-36.));"
    left, top, step, tall = layout.gears
    # On the wide screen the warnings stand in the bar of the gears, on both sides of them.
    beside = 92 if full else 0
    code += f"h=U(h,slot(p,{slab((left - beside, top, 4 * step + 2 * beside, tall), 3, 12)},-34.));\n"
    lamps = [(*at, radius) for places, radius in layout.lamp_groups() if not full or places is not layout.warnings for at in places.values()]
    code += "".join(f"h=U(h,slot(p,disc(q-vec2({f(x, y)}),{r:.1f}),-38.));" for x, y, r in lamps)
    centres = "".join(f"if(length(p.xy-{V(c)})<{r * 1.04:.1f}) m.centre={V(c)};" for c, r in dials + small)
    return code + "return h; }", centres


def materials_of(theme, centres):
    leather = tuple(((int(theme["leather"][0][at:at + 2], 16) + int(theme["leather"][1][at:at + 2], 16)) / 510) ** 2.2 for at in (1, 3, 5))
    metal = lambda low, high, colour, rough, grain=0, amount=0.0: f"if(id>{low - .5}&&id<{high + .5}){{ m.colour=vec3({colour}); m.metal=1.; m.rough={rough}; m.grain={grain}; m.amount={amount:.3f}; }}"
    paint = "{ vec4 t=F(p.xy); if(t.a>.01){ m.colour=mix(m.colour,t.rgb/max(t.a,.01),t.a); m.metal*=1.-t.a; m.rough=mix(m.rough,.55,t.a); } m.shine=texture(glow,p.xy/size).rgb*GLOW; }"
    return (centres + f"if(id<1.5){{ float n=cloud(p.xy*.02); m.colour=vec3({f(*leather)})*(.75+.35*n); m.rough=.62; }} if(id>1.5&&id<2.5){{ m.colour=vec3(.02,.05,.08); m.rough=.7; }}"
            + metal(3, 3, ".52,.53,.545", ".30", 4, .022) + metal(4, 4, ".115,.12,.125", ".36", 1, .10) + metal(18, 18, ".115,.12,.125", ".36", 1, .10) + metal(6, 6, ".20,.205,.215", ".30", 1, .12) + metal(7, 7, ".17,.175,.18", ".42", 4, .04)
            + metal(9, 9, ".78,.55,.27", ".24", 1, .10) + metal(10, 10, ".55,.56,.58", ".22", 1, .12) + metal(11, 11, ".16,.165,.175", ".25", 3, .06) + metal(13, 13, ".52,.53,.545", ".26", 3, .10) + metal(14, 14, ".66,.67,.69", ".16", 1, .06) + metal(15, 15, ".62,.63,.65", ".13", 1, .03) 
            + "if(id>4.5&&id<5.5){ m.colour=vec3(.012); m.rough=.5; } if(id>7.5&&id<8.5){ m.colour=vec3(.02,.022,.025); m.rough=.45; } if(id>11.5&&id<12.5){ m.colour=vec3(.55,.004,.07); m.rough=.04; m.coat=1.; m.shine=vec3(.03,0.,.004); }"
            + "if(id>15.5&&id<16.5){ m.colour=vec3(.004,.0045,.005); m.rough=.35; } if(id>16.5&&id<17.5){ m.colour=vec3(.05,.052,.056); m.metal=1.; m.rough=.30; m.grain=2; m.amount=.16; }"
            + "if((id>3.5&&id<6.5)||(id>16.5&&id<18.5)||(id>14.5&&id<16.5)||id<1.5)" + paint).replace("GLOW", "2.6" if theme["shines"] else "0.")


def written(text, at, size, colour, weight=600):
    return type_(text, at, size, colour, weight, 92)


def power_scale(m, r):
    """The inner ring of the large dial."""
    way = lambda v: POWER * v / MOST_POWER
    return arc(m, r * .588, way(-80), way(80), r * .018, GROOVE) + ticks(m, r * .597, r * .572, [way(v) for v in range(-80, 81, 5)], r * .005, INK) + ticks(m, r * .597, r * .552, [way(v) for v in range(-80, 81, 20)], r * .009, INK) + "".join(written(kilowatts_at(v), point(m, r * .505, way(v)), r * .072, INK, 550) for v in range(-80, 81, 20))


def clock(c, r, full):
    """The lines, and the hours that stand up from their ring."""
    hours = "".join(written(hour, point(c, r * .842, hour * 30), r * (.125 if full else .135), INK) for hour in range(1, 13))
    return ticks(c, r * .73, r * .69, range(0, 360, 6), r * .008, INK) + ticks(c, r * .73, r * .645, range(0, 360, 30), r * .022, INK), hours


def split_dial(at, radius, figure):
    """The outside temperature above, the distance below, each with its own hand."""
    above, below = lambda v: -HALF + 2 * HALF * (v + 20) / 60, lambda v: 180 - HALF + 2 * HALF * (v - 1) / 6
    warm = lambda v: ICE if v <= 3 else INK
    near = lambda v: RED if v <= 2 else INK
    def half(where, small, large, named, tone):
        mark = lambda values, inner, wide: "".join(ticks(at, radius * .86, radius * inner, [where(v)], radius * wide, tone(v)) for v in values)
        return mark(small, .79, .016) + mark(large, .73, .032) + "".join(written(text, point(at, radius * .55, where(v)), radius * .215 * figure, tone(v), 550) for v, text in named)
    drawn = half(above, range(-20, 41, 5), range(-20, 41, 20), ((-20, "\u221220"), (10, "10"), (40, "40")), warm) + half(below, [1 + v / 2 for v in range(13)], range(1, 8), ((1, "1"), (4, "4"), (7, "7")), near)
    drawn += bent(at, radius * .88, *(above(-20 + 60 * share) for share in FREEZING), radius * .06, ICE)
    return drawn + written("\u00b0C", (at[0], at[1] - radius * .27), radius * .17, INK, 500)


def battery_dial(at, radius, figure, full):
    """In quarters, red where the battery is almost empty."""
    along = lambda share: -BATTERY + 2 * BATTERY * share
    drawn = ticks(at, radius * .86, radius * .73, [along(quarter / 4) for quarter in range(5)], radius * .028, INK)
    drawn += "".join(written(text, point(at, radius * .53, along(quarter / 4)), radius * .235 * figure, RED if quarter == 0 else INK, 500) for quarter, text in enumerate(("0", "\u00bc", "\u00bd", "\u00be", "1")))
    drawn += ticks(at, radius * .86, radius * .79, [along(part / 16) for part in range(17)], radius * .012, INK) + arc(at, radius * .84, along(0), along(.15), radius * .05, RED)
    return drawn + (type_("BATTERY", (at[0], at[1] + radius * .775), radius * .125, INK, 500, 92, .5) if full else "")


def doors_dial(at, radius, figure, full):
    drawn = ticks(at, radius * .86, radius * .79, range(-120, 121, 12), radius * .012, INK) + ticks(at, radius * .86, radius * .77, DOOR_TURNS.values(), radius * .030, INK)
    drawn += "".join(written(DOOR_SIGNS[door], point(at, radius * .585, turned), radius * .175 * figure, INK, 550) for door, turned in DOOR_TURNS.items())
    return drawn + (type_("DOORS", (at[0], at[1] + radius * .775), radius * .125, INK, 500, 92, .5) if full else "")


def red_field(door, turned):
    """What lies under the letters of an open door, and the letters once more, on a dial with a radius of 100."""
    corners = "L".join(f"{x:.2f} {y:.2f}" for x, y in sector((0, 0), (46, 90), (turned - 22, turned + 22)))
    return path(f"M{corners}Z", fill=RED) + type_(DOOR_SIGNS[door], point((0, 0), 66, turned), 22, "#fff", 700, 92)


def printed_on(layout):
    """The lines and numbers, and then only the numbers that stand up from their ring."""
    full = layout.name == "full"
    (m, r), right, split, battery = (MAIN, RIGHT, SPLIT_AT, BATTERY_AT) if full else (PANEL_MAIN, PANEL_RIGHT, PANEL_SPLIT, PANEL_BATTERY)
    on, figure = lambda v: -SPEED + 2 * SPEED * v / MOST_SPEED, 1 if full else 1.15
    raised = "".join(written(v, point(m, r * .85, on(v)), r * .088, INK) for v in range(0, 241, 20))
    flat = "".join(ticks(m, r * .752, r * inner, [on(v) for v in range(0, 241, step)], r * wide, INK) for step, inner, wide in ((5, .725, .0055), (10, .708, .008), (20, .692, .012)))
    minutes, hours = clock(*right, full)
    flat += power_scale(m, r) + minutes + split_dial(*split, figure)
    for key, name in (("Odometer", "TOTAL KM"), ("Outside", "OUTSIDE \u00b0C"), ("TripCounter", "TRIP KM"), ("RangeCounter", "RANGE KM"), ("Battery", "BATTERY %")):
        if key in layout.counters:
            left, top, width, _ = layout.counters[key][1]
            flat += type_(name, (left + width / 2, top - 5), 11.5 if full else 10.2, "#d6dde0", 600, 92, .5 if full else .3)
    flat += battery_dial(*battery, figure, full)
    flat += doors_dial(*(DOORS_AT if full else PANEL_DOORS), figure, full)
    return flat, raised + hours


def sword(length, wide, hub, theme, open_, metal):
    """An open hand with a ridge, cut from its own picture."""
    side, above, below = round(max(wide * .5, hub)) + 4, round(length) + 3, round(max(length * .22, hub)) + 5
    size = 2 * side, above + below
    w, L = wide / 2, length
    scene = f"""vec2 map(vec3 p){{ vec2 q=p.xy-vec2({f(side, above)}); float y=-q.y,x=abs(q.x); vec2 h=vec2(1e3,0.);
 float half_=y<{f(L * .16)}?mix({f(w * .62)},{f(w)},clamp((y+{f(L * .2)})/{f(L * .36)},0.,1.)):y<{f(L * .86)}?mix({f(w)},{f(w * .72)},(y-{f(L * .16)})/{f(L * .70)}):mix({f(w * .72)},0.,(y-{f(L * .86)})/{f(L * .14)});
 float d=max(x-half_,max(y-{f(L)},-y-{f(L * .22)}));
 {f"d=max(d,-max(x-half_*.42,max({f(L * .20)}-y,y-{f(L * .56)})));" if open_ else ""}
 h=U(h,vec2(max(d,max(p.z+x*.75-4.,-p.z-2.))*.75,1.)); h=U(h,vec2(ext(disc(q,{f(hub)}),p.z,-2.,7.,2.),2.)); h=U(h,vec2(ext(ring(q,{f(hub * .30)},{f(hub * .55)}),p.z,0.,9.,1.2),2.)); h=U(h,vec2(ext(disc(q,{f(hub * .32)}),p.z,0.,7.4,.5),3.)); return h; }}"""
    materials = f"if(id<1.5){{ m.colour=vec3({metal}); m.metal=1.; m.rough=.2; vec2 q=p.xy-vec2({f(side, above)}); float y=-q.y; if({'true'}&&y>{f(L * (.60 if open_ else .26))}&&y<{f(L * .93)}&&abs(q.x)<{f(w * .66)}*min(1.,({f(L * .97)}-y)/{f(L * .16)})){{ m.colour=vec3(.9,.92,.88); m.metal=0.; m.rough=.6; m.shine=vec3({'.75,.95,1.1' if theme['shines'] else '0.,0.,0.'}); }} }} else {{ m.colour=id>2.5?vec3(.2):vec3(.7,.71,.72); m.metal=1.; m.rough=.15; m.grain=1; m.amount=.05; m.centre=vec2({f(side, above)}); }}"
    return size, (side, above, below), scene, materials


def turn_of(wheel):
    """How far a wheel turns over the whole dial, for the part Dials."""
    if wheel in SMALL_WORKS:
        return f"{wheel.part.lower()} 1 7 {-wheel.way * 2 * HALF * GEARING / wheel.teeth:.1f}"
    span, degrees = (f"{-MOST_POWER} {MOST_POWER}", 2 * POWER) if wheel.metal == BRASS_WHEEL else (f"0 {MOST_SPEED}", 2 * SPEED)
    return f"{wheel.part.lower()} {span} {-wheel.way * degrees * GEARING / wheel.teeth:.1f}"


def wheels_around(main, left):
    """Every wheel that turns, with its middle and how much larger or smaller than drawn it is."""
    return [(wheel, (round(x + wheel.at[0] * scale), round(y + wheel.at[1] * scale)), scale) for wheels, ((x, y), _), scale in ((TURNING, main, main[1] * WORKS), (SMALL_WORKS, left, left[1] / LEFT[1])) for wheel in wheels]


def hands_around(main, right, left, split, battery):
    found = {"SpeedNeedle": (main[0], -SPEED), "PowerNeedle": (main[0], -POWER), "BatteryNeedle": (battery[0], -BATTERY), "TemperatureNeedle": (split[0], -HALF), "HourHand": (right[0], 0), "MinuteHand": (right[0], 0)}
    return found | {wheel.part: (middle, 0) for wheel, middle, _ in wheels_around(main, left)}


class Skeleton(RedScale, Real, DrawnLook):
    sidebar_trim, front, quiet, behind_chosen, mark = "thread", THEMES["Day"]["ink"], "#dfe9ee", "#00000050", THEMES["Day"]["red"]
    name, title, fonts, themes, wheels = "skeleton", "SKELETON", {"Saira": "saira.ttf"}, THEMES, WHEELS
    room_for_light, tile_view, limit_to_the_end = 5, (560, 110, 480), True
    dials = (f"speed 0 {MOST_SPEED} {2 * SPEED} power {-MOST_POWER} {MOST_POWER} {2 * POWER} distance 1 7 {2 * HALF} battery 0 100 {2 * BATTERY} temperature -20 40 {2 * HALF} "
             + " ".join(turn_of(wheel) for wheel in (*TURNING, *SMALL_WORKS)))
    full = Layout("full", FULL, WHEELS.places(Speed=((800, 417), "speed"), Odometer=((124, 558), "window"), Outside=((258, 558), "window"), TripCounter=((1347, 558), "window"), RangeCounter=((1455, 558), "window"), Battery=((1545, 558), "window"), SpeedLimit=((800, 473), "limit")),
                  {**{name: (362 + 54 * at, 556) for at, name in enumerate(("low", "side", "high", "fog"))}, **{name: (1076 + 54 * at, 556) for at, name in enumerate(("hold", "wheel", "belt", "brake"))}}, 18, {"left": (78, 126), "right": (1522, 126)}, 24, (754, 452, 92, 42),
                  (676, 549, 62, 38), SPLIT_AT, DOORS_AT[0], hands_around(MAIN, RIGHT, LEFT, SPLIT_AT, BATTERY_AT),
                  warnings={name: (800 + side * at, 568) for side, names in ((-1, ("snow", "battery")), (1, ("cup", "tire"))) for name, at in zip(names, (194, 146))}, warning_radius=17)
    panel = Layout("panel", PANEL, WHEELS.places(Speed=((288, 277), "panel_speed"), Outside=((40, 564), "panel_window"), Battery=((116, 564), "panel_window"), TripCounter=((440, 564), "panel_window"), RangeCounter=((536, 564), "panel_window"), SpeedLimit=((288, 316), "panel_limit")),
                   two_rows(287, 539, 43, 38), 14, {"left": (52, 66), "right": (524, 66)}, 21, (253, 297, 70, 38), (218, 464, 35, 36), PANEL_SPLIT, PANEL_DOORS[0], hands_around(PANEL_MAIN, PANEL_RIGHT, PANEL_LEFT, PANEL_SPLIT, PANEL_BATTERY),
                   warnings={name: (288 + side * at, 136) for side, names in ((-1, ("snow", "battery")), (1, ("cup", "tire"))) for name, at in zip(names, (260, 212))}, warning_radius=18)

    def shapes(self, theme):
        return "<defs>" + light("weak", 2) + "</defs>" + SHADE

    def light(self, theme):
        return NIGHT if theme["shines"] else DAY

    def picture(self, name, theme, layout, **scene):
        """The screen without its values, or a part of it."""
        code, centres = scene_of(layout, **scene)
        flat, raised = printed_on(layout)
        relief = f'<g filter="url(#s)">{raised}</g><filter id="s"><feGaussianBlur stdDeviation=".5"/></filter>'.replace(f'fill="{RED}"', 'fill="#fff"').replace(f'fill="{INK}"', 'fill="#fff"')
        return calculated(f"skeleton-{name}-{layout.name}-{'Night' if theme['shines'] else 'Day'}", layout.size, code, materials_of(theme, centres), {"Saira": FONTS / "saira.ttf"}, face=flat + raised, relief=relief, glow=flat + raised if theme["shines"] else "",
                          light=self.light(theme), passes=PASSES, careful=".8", exposure=1.0 if theme["shines"] else .95, cut=scene.get("lifted", False))

    def background(self, theme, layout):
        return shown(self.picture("works", theme, layout), 0, 0, *layout.size)

    def bars(self, layout, theme):
        """What lies over the wheels that turn is no bar, but a second picture of the cross, the bridges and the rings."""
        lifted = f'<image href="{self.picture("cover", theme, layout, lifted=True).as_uri()}" width="{layout.size[0]}" height="{layout.size[1]}"/>'
        cover = f'<mask id="cover" style="mask-type:alpha">{lifted}</mask><g clip-path="url(#inside)"><g filter="url(#over)"><g mask="url(#cover)">{self.background(theme, layout)}</g></g></g>'
        shade = '<filter id="over" color-interpolation-filters="sRGB" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="3" dy="5" stdDeviation="4" flood-color="#000" flood-opacity=".55"/></filter>'
        places, drawn = [], {}
        for ((x, y), r), share, name in zip((MAIN, LEFT) if layout.name == "full" else (PANEL_MAIN, PANEL_LEFT), (COVERED, .96), ("bridges", "small_dials")):
            half = round(r * share)
            places.append(((x - half, y - half, 2 * half, 2 * half), name))
            drawn[name] = f'<clipPath id="inside"><circle cx="{x}" cy="{y}" r="{half - 1}"/></clipPath>{shade}<g transform="translate({half - x} {half - y})">{cover}</g>'
        (m, r), way = MAIN if layout.name == "full" else PANEL_MAIN, lambda share: POWER * (2 * share - 1)
        return {"WheelBridge": Bars(places, drawn), 
                "LimitLine": self.red_scale(Dial(m, r, SPEEDS, 48, SPEED, r * .088, .85), (.752, .716), .692, (r * .0055, r * .012), theme["red"], band=(.765, r * .016))}

    def scale_number(self, text, at, size, colour):
        return written(text, at, size, colour)

    def turning_wheel(self, wheel, s, theme):
        half = math.ceil(wheel.radius * s) + 2
        code = f"vec2 map(vec3 p){{ vec2 q=p.xy-{half}.; return vec2(ext(gear(q,{wheel.radius * s:.2f},{wheel.teeth}.,{wheel.spokes}.,{math.radians(wheel.turned):.3f}),p.z,-7.,0.,.8),{wheel.metal}.); }}"
        picture = calculated(f"skeleton-{wheel.part.lower()}-{round(wheel.radius * s)}-{'Night' if theme['shines'] else 'Day'}", (2 * half, 2 * half), code, f"m.centre=vec2({half}.);" + materials_of(theme, ""), light=self.light(theme) | {"eye": "500."}, passes=80, exposure=.85, cut=True)
        return Hand(shown(picture, -half, -half, 2 * half, 2 * half), half, half, half)

    def lamp(self, name, radius, theme, on):
        mark = icon(name, (0, 0), radius * 1.25, LAMP_COLOURS[name] if on else "#4b5257")
        return shining(mark) if on else mark

    def gear(self, letter, width, height, theme, chosen):
        sign = type_(letter, (0, 0), height * (.70 if chosen else .56), theme["ink"] if chosen else "#6b7277", 500, 100)
        return shining(sign) + rect(-width * .16, height * .36, width * .32, 2, fill=theme["red"], rx=1) if chosen else sign

    def limit(self, width, height, theme, known):
        half, up = width / 2 - 3, height / 2 - 3
        return rect(-half, -up, 2 * half, 2 * up, fill="none", rx=up, stroke=theme["red"] if known else "#3a3f43", stroke_width=2.2)

    def number(self, sign, width, height, theme, face):
        drawn = type_("\u2212" if sign == "-" else sign, (0, height * .04), height * .94, theme[{"tenth": "red", "lit": "lit"}.get(face, "ink")], 600 if face == "lit" else 500, 88)
        return shining(drawn) if face == "lit" else drawn

    def sword(self, name, length, wide, hub, theme, open_=True, metal=STEEL):
        size, (side, above, below), scene, materials = sword(length, wide, hub, theme, open_, metal)
        picture = calculated(f"hand-skeleton-{name}-{'Night' if theme['shines'] else 'Day'}", size, scene, materials, light=self.light(theme) | {"eye": "500."}, passes=60, tile=300, exposure=1.1, cut=True)
        return with_shadow(picture, side, above, below)

    def small_hand(self, theme, share):
        return self.sword(f"small{share:.2f}", 54 * share, 7.4 * share, 5 * share, theme, open_=False)

    speed_ink = "lit"

    def hands(self, layout, theme):
        full = layout.name == "full"
        main, r, share = (MAIN[1], RIGHT[1], 1) if full else (PANEL_MAIN[1], PANEL_RIGHT[1], PANEL_BATTERY[1] / BATTERY_AT[1])
        brass = lambda name, *size: self.sword(f"{layout.name}-{name}", *size, theme, metal=BRASS)
        found = {"SpeedNeedle": self.sword(f"{layout.name}-speed", main * .885, main * .058, main * .055, theme), "PowerNeedle": brass("power", main * .57, main * .052, main * .046), "HourHand": brass("hour", r * .47, r * .105, r * .075), "MinuteHand": brass("minute", r * .70, r * .085, r * .07)}
        return found | dict.fromkeys(("BatteryNeedle", "TemperatureNeedle"), self.small_hand(theme, share)) | {wheel.part: self.turning_wheel(wheel, scale, theme) for wheel, _, scale in wheels_around(*((MAIN, LEFT) if full else (PANEL_MAIN, PANEL_LEFT)))}

    def scene(self, theme):
        """The distance has only its hand. Each door has one too, a little shorter, so that its letters stay free."""
        size = 100 / DOORS_AT[1]
        door = self.sword("door", 28, 7.4, 5, theme, open_=False)
        turned = lambda angle: placed(door.drawn, 0, 0, size, angle)
        hand = self.small_hand(theme, 1)
        opened = self.sword("open-door", 28, 7.4, 5, theme, open_=False, metal="1.,.10,.06")
        doors = {name: red_field(name, angle) + placed(opened.drawn, 0, 0, size, angle) for name, angle in DOOR_TURNS.items()}
        return Scene(self.shapes(theme), "", turned(SHUT), doors, hand=placed(hand.drawn, 0, 0, size, 180), hand_rests_at=-HALF, hand_reach=(hand.side * size, hand.below * size, hand.above * size))

    def bare_sidebar(self, theme, size):
        """Leather, as around the dials."""
        board = Forge(size, self.light(theme), {"hide": kind("#6d94a9", 0, .62, more="m.colour*=.75+.35*cloud(p.xy*.02);"), "thread": kind("#0b2433", 0, .7)}, exposure=.95)
        board.board("hide", "cells(q*.17)*1.5+noise(q*.6)*.35")
        return board


if __name__ == "__main__":
    Skeleton().main(*sys.argv[1:])
