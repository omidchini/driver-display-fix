"""A glass tube with glowing oil, followed ray by ray through glass, oil and air. A lamp shines from below, as in the tubes of old jukeboxes.
There are no bubbles in it: on the display they would stand still."""
from rays import calculated

PROGRAM = """#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 size; uniform float frame; uniform sampler2D face,relief,glow; out vec4 result;
%(tools)s
const float LEVEL=%(careful)s; %(scene)s
const vec3 L1=normalize(vec3(%(light1)s)),L2=normalize(vec3(%(light2)s)); const vec2 S1=vec2(%(size1)s),S2=vec2(%(size2)s); const vec3 C1=vec3(%(colour1)s),C2=vec3(%(colour2)s),ROOM=vec3(%(room)s),UP=vec3(%(ceiling)s)*%(eye)s;
float lamp(vec3 d,vec3 c,vec2 h){ float w=dot(d,c); if(w<=0.) return 0.; vec3 r=normalize(cross(vec3(0,1,.01),c)),u=cross(c,r); vec2 q=abs(vec2(dot(d,r),dot(d,u))/w)-h; return smoothstep(.05,-.03,max(q.x,q.y)); }
float fresnel(float c,float a,float b){ float s=a/b*sqrt(max(0.,1.-c*c)); if(s>=1.) return 1.; float t=sqrt(1.-s*s); float x=(a*c-b*t)/(a*c+b*t),y=(a*t-b*c)/(a*t+b*c); return .5*(x*x+y*y); }
bool oil(vec3 p){ float rise=1.6*exp(-(IN-length(p.xz))/(IN*.10)); return OILTOP?p.y<LEVEL+rise*.6:p.y>LEVEL-rise; }
/* What the ray sees once it has left the tube: the lamp below, and a dim strip behind. */
vec3 outside(vec3 d,vec3 p,bool in_oil){ float x=p.x+d.x/max(-d.z,.05)*R*3.2,down=smoothstep(.12,.95,d.y),strip=(exp(-pow(abs(x)/(R*.46),2.))*.85+.22*exp(-pow((x-R*.62)/(R*.16),2.)))*step(d.z,-.02)*(.80+.20*sin(p.y*.021+1.)); vec3 c=in_oil?mix(vec3(1.,.90,.72),GLOW,.45):PLAIN; vec3 c0=c*(LAMP*down*down+(in_oil?BRIGHT:BACK)*strip+.015); if(STRIPES&&d.z<0.){ float y=p.y+d.y/max(-d.z,.05)*R*3.2; float s=smoothstep(-.80,-.45,sin((x*.9+y)*6.2831853/(R*.95))); c=mix(vec3(.035,.032,.03),vec3(.92,.87,.76),s)*(in_oil?vec3(.42,.72,.80):vec3(1.))*LIT*(1.-.35*pow(min(abs(p.x)/R,1.),4.)); return c; } return c0; }
void main(){ vec3 sum=vec3(0); vec2 at=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y);
 for(int k=0;k<%(each)d;k++){ seed=fract(hash(at)+(frame*%(each)d.+float(k))*.61803398875); vec2 q=at+vec2(rnd(),rnd())-.5; float x=q.x-size.x*.5; vec3 got=vec3(0),gain=vec3(1);
  float edge=R*R-x*x; if(edge<=0.) continue; float z=sqrt(edge); vec3 n=vec3(x,0.,z)/R,eye=normalize(vec3(0.,.16,-1.)); vec3 mirror=reflect(eye,n); float f=fresnel(-dot(eye,n),1.,1.5);
  got+=f*(ROOM+C1*lamp(mirror,L1,S1*vec2(.55,1.4))+C2*lamp(mirror,L2,S2)+UP*exp(-pow((mirror.x+.1)*2.2,2.)-pow((mirror.y+.1)*3.,2.)));
  vec3 d=refract(eye,n,1./1.5); vec3 p=vec3(x,q.y,z); float b=dot(p.xz,d.xz),a=dot(d.xz,d.xz),c=dot(p.xz,p.xz)-IN*IN,h=b*b-a*c; gain*=1.-f;
  if(h<0.){ sum+=got+gain*(vec3(.012,.014,.016)+GLOW*.10*(oil(vec3(IN*.98,q.y,0.))?1.:0.)); continue; }
  p+=d*((-b-sqrt(h))/a); n=vec3(p.x,0.,p.z)/IN; bool wet=oil(p*vec3(.99,1.,.99));
  float inside=wet?1.43:(OILTOP?1.33:1.0); vec3 e=refract(d,n,1.5/inside); if(dot(e,e)<.1){ sum+=got; continue; } d=e;
  for(int step_=0;step_<9;step_++){
   b=dot(p.xz,d.xz);a=max(dot(d.xz,d.xz),1e-5);c=dot(p.xz,p.xz)-IN*IN; float far=(-b+sqrt(max(b*b-a*c,0.)))/a; far=min(far,900.);
   float close=far; bool wetnow=oil(p*vec3(.99,1.,.99)+d*.02);
   /* The surface: found in small steps, because it climbs up the glass. */
   float cross_=-1.; { float s=0.; for(int i=0;i<24;i++){ float next=close*float(i+1)/24.; if(oil((p+d*next)*vec3(.995,1.,.995))!=wetnow){ float lo=s,hi=next; for(int j=0;j<8;j++){ float m=.5*(lo+hi); if(oil((p+d*m)*vec3(.995,1.,.995))==wetnow) lo=m; else hi=m; } cross_=.5*(lo+hi); break; } s=next; } }
   float way=cross_>0.?cross_:close; if(wetnow){ vec3 lose=exp(-SOAK*way/R); got+=gain*GLOW*SHINE*(1.-exp(-way/R*.8)); gain*=lose; }
   p+=d*way;
   if(cross_>0.){ if(OILTOP){ p+=d*.05; continue; } vec3 m=normalize(vec3(p.x*.03,wetnow?1.:-1.,p.z*.03)); float from=wetnow?1.43:1.,to=wetnow?1.:1.43; float g=fresnel(max(-dot(d,m),0.),from,to); if(rnd()<g) d=reflect(d,m); else d=refract(d,m,from/to); p+=d*.06; continue; }
   got+=gain*outside(d,p,wetnow); break; }
  sum+=got; } result=vec4(sum,%(each)d.);  /* %(materials)s */ }
"""
OILS = {"amber": ((1.0, .36, .03), (.05, .62, 2.6)), "green": ((.06, .95, .50), (1.7, .10, .62)), "water": ((.0, .0, .0), (.10, .035, .02)), "blue": ((.10, .62, 1.0), (1.8, .35, .10)), "red": ((.85, .05, .02), (.06, 1.6, 2.0))}


def tube(width, length, level, colour, light, night, floating=False, passes=70, stripes=False, empty=None):
    """A piece of the tube with the oil below `level`, or, floating on clear water, above it."""
    v = lambda c: f"vec3({','.join(f'{x:.3f}' for x in c)})"
    glow, soak = OILS[colour]
    radius = width / 2
    scene = (f"const float R={radius:.2f},IN={radius * .88:.2f},LAMP={2.2 if night else 2.6},BACK={.16 if night else .34},SHINE={.10 if night else .12},BRIGHT={1.45 if night else 1.5}; const float LIT={.42 if night else .95}; const bool STRIPES={'true' if stripes else 'false'}; const bool OILTOP={'true' if floating else 'false'};"
             f"const vec3 GLOW={v(glow)},SOAK={v(soak)},PLAIN={v([share * (.55 if night else 1.5) for share in empty] if empty else (.10, .12, .14) if night else (.34, .37, .40))};")
    return calculated("tube", (width, length), scene, "", light=light, passes=passes, careful=f"{level:.1f}", program=PROGRAM)
