"""Glass bulbs with glowing numbers, followed ray by ray through the glass: a grid in front, ten numbers of bent wire behind each other, a metal shell round them, and a socket."""
import math
import re

from drawing import LETTERS
from rays import calculated

PIECES = 14
PROGRAM = """#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 size; uniform float frame; uniform sampler2D face,relief,glow; out vec4 result;
%(tools)s
%(scene)s
const vec3 L1=normalize(vec3(%(light1)s)),L2=normalize(vec3(%(light2)s)); const vec2 S1=vec2(%(size1)s),S2=vec2(%(size2)s); const vec3 C1=vec3(%(colour1)s),C2=vec3(%(colour2)s),ROOM=vec3(%(room)s),UP=vec3(%(ceiling)s)*%(eye)s;
/* The lamps have no edge that glass could show: their light fades out to all sides. */
float lamp(vec3 d,vec3 c,vec2 h){ float w=dot(d,c); if(w<=0.) return 0.; vec3 r=normalize(cross(vec3(0,1,.01),c)),u=cross(c,r); vec2 q=vec2(dot(d,r),dot(d,u))/w/h; return exp(-pow(dot(q,q),1.2)*.8); }
float fresnel(float c,float a,float b){ float s=a/b*sqrt(max(0.,1.-c*c)); if(s>=1.) return 1.; float t=sqrt(1.-s*s); float x=(a*c-b*t)/(a*c+b*t),y=(a*t-b*c)/(a*t+b*c); return .5*(x*x+y*y); }
/* The bulb: a tube with a round shoulder and the tip where it was sealed. */
float glass(vec3 p){ float r=length(p.xz); vec2 w=vec2(r-(R-K),TOP+K-p.y); float d=length(max(w,0.))+min(max(w.x,w.y),0.)-K; float t=length(vec2(r,(p.y-TOP+R*.02)*.55))-R*.10; return smin(d,t,R*.16); }
float socket(vec3 p){ float r=length(p.xz); vec2 w=vec2(r-R*1.02,BASE-p.y)+2.; return length(max(w,0.))+min(max(w.x,w.y),0.)-2.; }
vec3 facing(vec3 p,bool black){ vec2 e=vec2(.05,0.); return black?normalize(vec3(socket(p+e.xyy)-socket(p-e.xyy),socket(p+e.yxy)-socket(p-e.yxy),socket(p+e.yyx)-socket(p-e.yyx))):normalize(vec3(glass(p+e.xyy)-glass(p-e.xyy),glass(p+e.yxy)-glass(p-e.yxy),glass(p+e.yyx)-glass(p-e.yyx))); }
/* What the glass mirrors: the lamps of the room, and the neighbours that glow on both sides. */
vec3 room(vec3 d){ vec3 c=ROOM+C1*lamp(d,L1,S1*vec2(.55,1.5))+C2*lamp(d,L2,S2)+UP*exp(-pow((d.x+.1)*2.2,2.)-pow((d.y+.1)*3.,2.)); float side=smoothstep(.80,.97,abs(d.x))*smoothstep(.45,.05,abs(d.y)); return c+GLOW*NEIGHBOUR*side; }
/* How far a point lies from the wire of a number, read from a picture of it: red for far away, green for close by. */
float number(int which,vec2 q){ if(which>=SIGNS) return 1e3; vec2 s=texture(relief,vec2(q.x+size.x*.5,clamp(q.y,1.,CELL-1.)+float(which)*CELL)/size).rg; return s.g<.99?s.g*CLOSE:s.r*FAR; }
float depth(int which){ return FRONT-(FRONT-BACK)*float((which*7)%%11)/10.; }
/* The light of the number that shines, at a point with this direction, and past the wires in between. */
vec3 lit(int on,vec3 p,vec3 n,bool shade){ if(on<0) return vec3(0); float sum=0.,from=rnd(); for(int i=0;i<PIECES;i++){ vec4 s=WIRE[on*PIECES+i]; vec3 l=vec3(mix(s.xy,s.zw,from*2.-.5),depth(on))-p; float far=dot(l,l)+R*R*.012; l/=sqrt(far); float c=max(dot(l,n),0.); if(c<=0.) continue; if(shade){ for(int k=0;k<SIGNS;k++){ float z=depth(k); if(k==on||z>=depth(on)||z<=p.z) continue; float t=(z-p.z)/max(l.z,.02); if(number(k,p.xy+l.xy*t)<THIN) c*=.15; } } sum+=c/far; } return GLOW*sum*LONG*LONG*.019*POWER; }
float grid(vec2 q){ q/=PITCH; vec2 s=vec2(1.,1.7320508); vec2 a=mod(q,s)-s*.5,b=mod(q-s*.5,s)-s*.5; vec2 g=dot(a,a)<dot(b,b)?a:b; g=abs(g); return (.5-max(dot(g,vec2(.5,.8660254)),g.x))*PITCH; }
vec3 metal(vec3 d,vec3 n,vec3 p,float rough){ return room(normalize(reflect(d,n)+rough*(vec3(rnd(),rnd(),rnd())-.5))); }
/* Everything behind the glass, from the front to the back. */
vec3 inside(int on,vec3 p,vec3 d){
 vec3 got=vec3(0); float a=dot(d.xz,d.xz),b=dot(p.xz,d.xz),c=dot(p.xz,p.xz)-SHELL*SHELL,h=b*b-a*c;
 bool high=p.y<ROOF,low=p.y>FLOOR;
 if(h<0.||high||low){
  /* Beside the shell, above it and below it: the back of the glass, a shimmer of getter in the dome, and the legs. */
  float leak=on>=0?1.:.35; vec3 back=ROOM*.10+GLOW*.030*leak*NEIGHBOUR;
  if(high){ float up=clamp((ROOF-p.y)/max(ROOF-TOP,1.),0.,1.); back+=GLOW*.10*(1.-up)*(1.-up)*leak*POWER; float silver=smoothstep(.30,.75,up+.25*(cloud(p.xy*4./R+3.)-.5)); vec3 n=normalize(vec3(-p.x,-R*.5,R*.35)); back=mix(back,vec3(.50,.47,.44)*(room(reflect(d,n))*.35+ROOM)+GLOW*.02,silver*.75); if(abs(length(p.xz)-0.)<R&&abs(abs(p.x)-SHELL*.55)<THIN*1.1&&up<.45) back=vec3(.10,.09,.085)+GLOW*.10*leak; }
  if(low){ for(int i=-LEGS;i<=LEGS;i++){ float x=p.x-float(i)*SHELL*.80/float(LEGS); if(abs(x)<THIN*1.2){ float n=x/(THIN*1.2); back=vec3(.17,.155,.14)*(.35+.65*sqrt(1.-n*n))+GLOW*.10*leak*exp(-(p.y-FLOOR)/(R*.35)); } } }
  if(!high&&!low&&on>=0) back+=GLOW*.05;
  return back; }
 p+=d*((-b-sqrt(h))/a); vec3 n=vec3(p.x,0.,p.z)/SHELL;
 if(p.y<ROOF+DISC||p.y>FLOOR-DISC){ float edge=p.y<ROOF+DISC?p.y-ROOF:FLOOR-p.y; float roundness=smoothstep(0.,DISC*.3,edge)*smoothstep(DISC,DISC*.75,edge); vec3 base=vec3(.50,.46,.41)*(.75+.35*cloud(p.xy*.4)); return base*(ROOM*1.2+C1*max(dot(n,L1),0.)*.05+GLOW*(on>=0?.16:.04))*(.45+.55*roundness); }
 float around_=atan(p.x,p.z)*SHELL;
 if(abs(around_)>SHELL*1.12){ return vec3(.26,.24,.22)*(metal(d,n,p,.5)*.5+ROOM)+GLOW*.02; }
 if(abs(abs(around_)-SHELL*GRID_END)<THIN*1.6||grid(vec2(around_,p.y))<MESH){ return vec3(.42,.36,.31)*(metal(d,normalize(n+vec3(.5*(rnd()-.5),.9*(rnd()-.5),0.)),p,.8)*.30+ROOM*.8)+GLOW*(on>=0?.022:.008); }
 for(int order=0;order<=10;order++){ int k=(order*8)%%11; if(k>=SIGNS) continue; float z=depth(k); vec2 q=p.xy+d.xy*((z-p.z)/d.z); float e=number(k,q);
  if(k==on){ float core=smoothstep(THICK*.62,THICK*.30,e),sheath=exp(-pow(e/(THICK*.95),2.)),haze=1./(1.+pow(e/(THICK*2.1),2.)); got+=GLOW*(haze*.16+sheath*1.0)*POWER+HOT*core*2.3*POWER; if(rnd()<core) return got; }
  else if(e<THIN&&(on<0||depth(k)<depth(on)||mod(float(k*7-on*7)+22.,11.)>10.-NEARER)){ vec2 g=vec2(number(k,q+vec2(.2,0.))-e,number(k,q+vec2(0.,.2))-e); g=dot(g,g)>1e-6?normalize(g)*e/THIN:vec2(0); vec3 m=normalize(vec3(g,sqrt(max(1.-dot(g,g),.05)))); vec3 at=vec3(q,z); return got+vec3(.46,.40,.35)*(metal(d,m,at,.4)*.25+ROOM*.6)+vec3(.40,.35,.30)*lit(on,at,m,false)*.55; } }
 b=dot(p.xz,d.xz);c=dot(p.xz,p.xz)-SHELL*SHELL; p+=d*((-b+sqrt(max(b*b-a*c,0.)))/a); n=vec3(-p.x,0.,-p.z)/SHELL; float brushed=.75+.5*noise(vec2(p.x*2.2,p.y*.06));
 return got+vec3(.34,.31,.28)*brushed*(lit(on,p,n,true)+ROOM*.35+GLOW*.012)+vec3(.30)*metal(d,n,p,.35)*.05; }
void main(){ vec3 sum=vec3(0); float seen=0.; vec2 at=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y); int on=int(floor(at.y/CELL)); float up=float(on)*CELL; if(on>=SIGNS) on=-1;
 for(int k=0;k<%(each)d;k++){ seed=fract(hash(at)+(frame*%(each)d.+float(k))*.61803398875); vec2 q=at+vec2(rnd(),rnd())-.5; vec3 p=vec3(q.x-size.x*.5,q.y-up,R*1.6),d=vec3(0.,0.,-1.),got=vec3(0),gain=vec3(1); vec3 eye=normalize(vec3(0.,.16,-1.));
  float t=0.; bool hit=false,black=false; for(int i=0;i<90;i++){ vec3 o=p+d*t; float g=glass(o),s=socket(o); black=s<g; float m=min(g,s); if(m<.01){ hit=true; break; } t+=m*.9; if(t>R*3.2) break; }
  if(!hit) continue; seen+=1.; p+=d*t; vec3 n=facing(p,black);
  if(black){ vec3 r=reflect(eye,n); float f=.04+.96*pow(1.-max(-dot(eye,n),0.),5.); float above=exp(-max(p.y-BASE,0.)/(R*.10)); sum+=vec3(.016,.014,.013)*(C1*max(dot(n,L1),0.)*.35+ROOM*2.)+f*room(normalize(r+.10*(vec3(rnd(),rnd(),rnd())-.5)))+GLOW*.05*above*(on>=0?1.:.4); continue; }
  float f=fresnel(-dot(eye,n),1.,1.5); got+=f*room(reflect(eye,n)); gain*=1.-f; d=refract(d,n,1./1.5); p-=n*.03; bool done=false;
  for(int bounce=0;bounce<5&&!done;bounce++){ float s=0.; int end=0; for(int i=0;i<60;i++){ vec3 o=p+d*s; float g=glass(o); if(g+WALL<.01&&bounce==0){ end=1; break; } if(g>-.008&&i>0){ end=2; break; } s+=max(bounce==0?min(g+WALL,-g):-g,.012)*.9; if(s>R*4.) break; } p+=d*s; n=facing(p,false);
   if(end==1){ vec3 e=refract(d,n,1.5); if(dot(e,e)<.1){ d=reflect(d,n); p+=n*.05; continue; } got+=gain*inside(on,p,e); done=true; }
   else if(end==2){ vec3 e=refract(d,-n,1.5); if(dot(e,e)<.1||bounce<1&&rnd()<.3){ d=reflect(d,-n); p-=n*.05; continue; } got+=gain*(room(e)*.25+GLOW*.10*(on>=0?1.:.5)); done=true; } else { got+=gain*GLOW*.03; done=true; } }
  sum+=got; }
 result=vec4(sum,seen); /* %(materials)s %(careful)s */ }
"""


def arc_points(start, rx, ry, large, sweep, end, count=40):
    """An arc of an SVG path without rotation, as points."""
    (x1, y1), (x2, y2) = start, end
    a, b = (x1 - x2) / 2, (y1 - y2) / 2
    grow = math.sqrt(max(1, (a / rx) ** 2 + (b / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    below = (rx * b) ** 2 + (ry * a) ** 2
    k = (1 if large != sweep else -1) * math.sqrt(max(0, ((rx * ry) ** 2 - below) / below))
    u, v = k * rx * b / ry, -k * ry * a / rx
    cx, cy = u + (x1 + x2) / 2, v + (y1 + y2) / 2
    first, last = math.atan2((b - v) / ry, (a - u) / rx), math.atan2((-b - v) / ry, (-a - u) / rx)
    turn = (last - first) % (2 * math.pi) if sweep else -((first - last) % (2 * math.pi))
    return [(cx + rx * math.cos(first + turn * i / count), cy + ry * math.sin(first + turn * i / count)) for i in range(1, count + 1)]


def strokes(drawn):
    """The strokes of a sign, each as a row of points."""
    found, at, begin = [], (0, 0), (0, 0)
    for letter, numbers in re.findall(r"([MLHVACZ])([^MLHVACZ]*)", drawn):
        values = [float(v) for v in re.findall(r"-?\d*\.?\d+", numbers)]
        if letter == "Z":
            found[-1].append(begin)
            at = begin
        for step in range(0, len(values), {"H": 1, "V": 1, "A": 7, "C": 6}.get(letter, 2)):
            v = values[step:]
            if letter == "M" and step == 0:
                at = begin = (v[0], v[1])
                found.append([at])
                continue
            if letter == "A":
                points = arc_points(at, v[0], v[1], bool(v[3]), bool(v[4]), (v[5], v[6]))
            elif letter == "C":
                points = [tuple((1 - t) ** 3 * at[i] + 3 * t * (1 - t) ** 2 * v[i] + 3 * t * t * (1 - t) * v[2 + i] + t ** 3 * v[4 + i] for i in (0, 1)) for t in (j / 16 for j in range(1, 17))]
            else:
                points = [(v[0], at[1]) if letter == "H" else (at[0], v[0]) if letter == "V" else (v[0], v[1])]
            found[-1] += points
            at = points[-1]
    return found


def pieces(strokes_):
    """The strokes as equally many short pieces, so that all of them give the same light."""
    lines = [(a, b) for stroke in strokes_ for a, b in zip(stroke, stroke[1:]) if a != b]
    whole = sum(math.dist(a, b) for a, b in lines)
    found, step = [], whole / PIECES
    ends = [0]
    for a, b in lines: ends.append(ends[-1] + math.dist(a, b))
    def at(way, after):
        for (a, b), first, last in zip(lines, ends, ends[1:]):
            if way < last - 1e-6 or (not after and way <= last + 1e-6):
                share = (way - first) / (last - first)
                return tuple(p + (q - p) * share for p, q in zip(a, b))
        return lines[-1][1]
    strokes_end = {round(ends[i + 1], 4) for i, ((_, b), (c, _)) in enumerate(zip(lines, lines[1:])) if b != c}
    for number in range(PIECES):
        first, last = number * step, (number + 1) * step
        broken = next((e for e in strokes_end if first < e < last), None)
        if broken: first, last = (first, broken) if broken - first > last - broken else (broken, last)
        found.append((at(first, True), at(last, False)))
    return found


def distances(rows, room, height, close, far):
    """A picture of how far every point lies from the wire, drawn as ever thinner lines over each other."""
    steps, reach = [], .2
    while reach < far:
        steps.append(reach)
        reach += max(.2, reach * .05)
    drawn = f'<rect width="{room}" height="{height * len(rows)}" fill="#ff0"/>'
    for at, row in enumerate(rows):
        line = "".join("M" + "L".join(f"{x + room / 2:.2f} {y:.2f}" for x, y in stroke) for stroke in row)
        rings = "".join(f'<path d="{line}" stroke-width="{2 * reach:.2f}" stroke="rgb({min(255, round(255 * reach / far))},{min(255, round(255 * reach / close))},0)"/>' for reach in reversed(steps))
        drawn += f'<svg y="{at * height}" width="{room}" height="{height}"><g fill="none" stroke-linecap="round" stroke-linejoin="round">{rings}<path d="{line}" stroke="#000" stroke-width=".15"/></g></svg>'
    return drawn


GRID_ENDS_AT = 1.09
WIDEST_SIGN = 62


def inside_of(width, height):
    """How wide the metal shell of a bulb is, how thick its glowing line, and how much of the shell's width can be seen past its edges."""
    big = height > 120
    shell = .83 if big else .92
    return shell, .030 if big else .058, width * shell * math.sin(GRID_ENDS_AT)


def width_of_signs(width, height, number, narrow):
    """How narrow the signs of this bulb have to be, so that the widest one keeps clear of the shell's edges."""
    _, thick, seen = inside_of(width, height)
    long = height * number
    return min(narrow, (seen - long * thick - 1) / (WIDEST_SIGN * long / 100))


def bulbs(name, width, height, room, signs, colours, light, number=.56, narrow=.78, middle=.52, power=1.0, passes=60):
    """The bulbs of these signs below each other, each in a field of the given room and height, and a dark one at the end."""
    long = height * number
    place = lambda sign, point: ((point[0] - LETTERS[sign][0] / 2) * long / 100 * narrow, height * middle + (point[1] - 50) * long / 100)
    rows = [[[place(sign, point) for point in stroke] for stroke in strokes(LETTERS[sign][1])] for sign in signs]
    big, (shell, thick, _) = height > 120, inside_of(width, height)
    return glowing_glass(name, width, height, room, rows, colours, light, passes, long, power=power, thick=long * thick, thin=max(.30, long * .0045), nearer=2 if big else 0, legs=3 if big else 2,
                         inside=(shell, height * .185, height * .845, max(1.6, height * .017)), pitch=max(width * .058, 3.4))


def neon_column(name, width, height, room, light, colours, passes=60):
    """A long tube whose wire glows from end to end, and a dark one below it."""
    return glowing_glass(name, width, height, room, [[[(0, width * .9), (0, height - width * .55)]]], colours, light, passes, width * 1.6, power=1.0, thick=width * .17, thin=width * .05, nearer=0, legs=1, inside=(.72, width * .62, height - width * .30, .01), pitch=0, base=height - 3)


def glowing_glass(name, width, height, room, rows, colours, light, passes, long, power, thick, thin, nearer, legs, inside, pitch, base=0):
    """rows holds the strokes of each number. inside: how wide the metal shell is, where it begins and ends, and how high its rims are. Without a pitch there is no grid."""
    v = lambda c: f"vec3({','.join(f'{x:.3f}' for x in c)})"
    radius, close, far = width / 2, 8.0, max(long * .5, 12)
    shell, roof, floor, disc = inside
    glow, hot = colours
    wire = [f"vec4({','.join(f'{value:.2f}' for point in piece for value in point)})" for row in rows for piece in pieces(row)]
    scene = (f"const int PIECES={PIECES},SIGNS={len(rows)},LEGS={legs}; const float NEARER={nearer}.,GRID_END={GRID_ENDS_AT},R={radius:.2f},K={radius * .80:.2f},TOP={max(height * .055, 3) if pitch else radius * .30:.2f},BASE={base or height * .905:.2f},CELL={height:.1f},WALL={max(1.0, radius * .055):.2f},"
             f"SHELL={radius * shell:.2f},ROOF={roof:.2f},FLOOR={floor:.2f},DISC={disc:.2f},FRONT={radius * .40:.2f},BACK={-radius * .30:.2f},LONG={long:.1f},THIN={thin:.2f},THICK={thick:.2f},"
             f"CLOSE={close:.1f},FAR={far:.1f},PITCH={pitch or 1:.2f},MESH={max(.16, pitch * .040) if pitch else -1:.2f},POWER={power:.2f},NEIGHBOUR=.55; const vec3 GLOW={v(glow)},HOT={v(hot)}; const vec4 WIRE[{len(wire)}]=vec4[{len(wire)}]({','.join(wire)});")
    return calculated(name, (room, height * (len(rows) + 1)), scene, "", light=light, relief=distances(rows, room, height, close, far), passes=passes, cut=True, program=PROGRAM)


ORANGE, RED = ((1.0, .185, .016), (1.0, .52, .17)), ((.62, .010, .005), (1.0, .27, .17))
GREEN, BLUE = ((.020, .50, .10), (.50, 1.0, .58)), ((.015, .20, .95), (.45, .80, 1.0))
