"""Pictures with real light: a scene of shapes, followed ray by ray on the graphics card in Chrome. One point is one unit; x right, y down, z towards the eye."""
import base64
import hashlib
import http.server
import io
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

CALCULATED = pathlib.Path(__file__).resolve().parent.parent / "build" / "light"
LONGEST_SECONDS, AT_THE_SAME_TIME = 240, 3
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

TOOLS = """
float seed; float rnd(){ seed=fract(seed*1.61803398875+.137); uint h=floatBitsToUint(seed)^(uint(gl_FragCoord.x)*1973u+uint(gl_FragCoord.y)*9277u); h^=h>>16; h*=0x7feb352du; h^=h>>15; h*=0x846ca68bu; h^=h>>16; seed=fract(seed+float(h&0xffffu)/65536.); return float(h>>8)/16777216.; }
float hash(vec2 p){ uvec2 q=uvec2(ivec2(p))*uvec2(1597334673u,3812015801u); return float((q.x^q.y)*1597334673u)/4294967295.; }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float cloud(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*noise(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
float cells(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y); vec2 o=vec2(hash(i+g),hash(i+g+31.)); float d=length(g+o-f); if(d<a){b=a;a=d;} else if(d<b) b=d; } return b-a; }
mat2 turn(float a){ a=radians(a); return mat2(cos(a),sin(a),-sin(a),cos(a)); }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float smax(float a,float b,float k){ return -smin(-a,-b,k); }
float ext(float d,float z,float lo,float hi,float r){ vec2 w=vec2(d+r,abs(z-(lo+hi)*.5)-(hi-lo)*.5+r); return min(max(w.x,w.y),0.)+length(max(w,0.))-r; }
float disc(vec2 p,float r){ return length(p)-r; }
float ring(vec2 p,float a,float b){ return abs(length(p)-(a+b)*.5)-abs(a-b)*.5; }
float box(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return min(max(q.x,q.y),0.)+length(max(q,0.))-r; }
float seg(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,c=b-a; return length(q-c*clamp(dot(q,c)/dot(c,c),0.,1.)); }
float tri(vec2 p,vec2 a,vec2 b,vec2 c){ vec2 e0=b-a,e1=c-b,e2=a-c,v0=p-a,v1=p-b,v2=p-c; vec2 q0=v0-e0*clamp(dot(v0,e0)/dot(e0,e0),0.,1.),q1=v1-e1*clamp(dot(v1,e1)/dot(e1,e1),0.,1.),q2=v2-e2*clamp(dot(v2,e2)/dot(e2,e2),0.,1.); float s=sign(e0.x*e2.y-e0.y*e2.x); vec2 d=min(min(vec2(dot(q0,q0),s*(v0.x*e0.y-v0.y*e0.x)),vec2(dot(q1,q1),s*(v1.x*e1.y-v1.y*e1.x))),vec2(dot(q2,q2),s*(v2.x*e2.y-v2.y*e2.x))); return -sqrt(d.x)*sign(d.y); }
float hull(vec2 p,vec2 a,float ra,vec2 b,float rb){ p-=a; b-=a; float h=dot(b,b); vec2 q=vec2(dot(p,vec2(b.y,-b.x)),dot(p,b))/h; q.x=abs(q.x); float k=ra-rb; vec2 c=vec2(sqrt(max(h-k*k,0.)),k); float s=c.x*q.y-c.y*q.x,m=dot(c,q),n=dot(q,q); if(s<0.) return sqrt(h*n)-ra; if(s>c.x) return sqrt(h*(n+1.-2.*q.y))-rb; return m-ra; }
float gear(vec2 p,float R,float teeth,float spokes,float phase){ float l=length(p),a=atan(p.y,p.x)+phase; float t=clamp(sin(a*teeth)*2.2,-1.,1.); float d=l-(R*.94+R*.055*t); float w=6.2831853/spokes; float s=mod(a+w*.5,w)-w*.5; float away=max(max(R*.28-l,l-R*.76),R*.055-abs(l*sin(s))); return max(d,-smax(away,away,.1))*.8; }
float ball(vec3 p,float r){ return length(p)-r; }
float torus(vec3 p,float R,float r){ return length(vec2(length(p.xy)-R,p.z))-r; }
float pipe(vec3 p,vec2 a,vec2 b,float r){ return length(vec2(seg(p.xy,a,b),p.z))-r; }
vec2 along(vec2 p,vec2 b,float r){ vec2 a=abs(p),q=a-b+r; float bend=r*1.5707963; if(q.x>0.&&q.y>0.) return vec2(length(q)-r,b.x-r+r*atan(q.x,q.y)); return a.y-b.y>a.x-b.x?vec2(a.y-b.y,a.x):vec2(a.x-b.x,b.x-r+bend+b.y-r-a.y); }
vec2 U(vec2 a,vec2 b){ return a.x<b.x?a:b; }
"""

FRAGMENT = """#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 size; uniform float frame; uniform int part; uniform sampler2D face,relief,glow; out vec4 result;
%(tools)s
vec4 F(vec2 p){ return texture(face,p/size); } float H(vec2 p){ return texture(relief,p/size).r; }
%(scene)s
struct Mat{ vec3 colour; float metal,rough,coat; vec3 shine; int grain; float amount; vec2 centre; };
vec3 normal(vec3 p);
Mat look(float id,vec3 p){ Mat m=Mat(vec3(.5),0.,.5,0.,vec3(0),0,0.,vec2(0)); %(materials)s return m; }
vec3 L1=normalize(vec3(%(light1)s)); vec3 L2=normalize(vec3(%(light2)s));
float lamp(vec3 d,vec3 c,vec2 half_){ float w=dot(d,c); if(w<=0.) return 0.; vec3 r=normalize(cross(vec3(0,1,.01),c)),u=cross(c,r); if(%(soft)s) return exp(-.8*pow(dot(vec2(dot(d,r),dot(d,u))/w/half_,vec2(dot(d,r),dot(d,u))/w/half_),1.2)); vec2 q=abs(vec2(dot(d,r),dot(d,u))/w)-half_; return smoothstep(.05,-.03,max(q.x,q.y)); }
const vec2 S1=vec2(%(size1)s),S2=vec2(%(size2)s); const vec3 C1=vec3(%(colour1)s),C2=vec3(%(colour2)s);
vec3 room(vec3 d){ float up=-d.y; vec3 c=vec3(%(room)s)*(.35+.65*smoothstep(-.7,.9,up)); c+=vec3(%(ceiling)s)*exp(-dot(vec2(d.x+.10,up-.26)*vec2(2.2,4.2),vec2(d.x+.10,up-.26)*vec2(2.2,4.2)))*step(0.,d.z); return c; }
vec3 march(vec3 o,vec3 d,float far){ float t=0.; for(int i=0;i<140;i++){ vec3 p=o+d*t; vec2 h=map(p); if(h.x<.02+t*.00002) return vec3(t,h.y,1.); t+=h.x*%(careful)s; if(t>far||p.z>260.) break; } return vec3(far,0.,0.); }
vec3 normal(vec3 p){ vec3 n=vec3(0); for(int i=min(int(frame),0);i<4;i++){ vec3 e=.5773*(2.*vec3((((i+3)>>1)&1),((i>>1)&1),(i&1))-1.); n+=e*map(p+.18*e).x; } return normalize(n); }
vec3 around(vec3 n){ float a=6.2831853*rnd(),z=2.*rnd()-1.,s=sqrt(max(0.,1.-z*z)); return normalize(n+vec3(s*cos(a),s*sin(a),z)); }
vec3 facet(vec3 n,float a){ float u=rnd(),v=6.2831853*rnd(); float c=sqrt((1.-u)/(1.+(a*a-1.)*u)),s=sqrt(max(0.,1.-c*c)); vec3 t=normalize(cross(abs(n.z)<.9?vec3(0,0,1):vec3(1,0,0),n)),b=cross(n,t); return normalize(t*s*cos(v)+b*s*sin(v)+n*c); }
vec3 on(vec3 c,vec2 h){ vec3 r=normalize(cross(vec3(0,1,.01),c)),u=cross(c,r); return normalize(c+r*(2.*rnd()-1.)*h.x+u*(2.*rnd()-1.)*h.y); }
float bell(){ return sqrt(-2.*log(max(rnd(),1e-5)))*cos(6.2831853*rnd()); }
void main(){ vec3 sum=vec3(0); float seen=0.; vec2 at=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y);
 for(int k=0;k<%(each)d;k++){ seed=fract(hash(at)+(frame*%(each)d.+float(k))*.61803398875);
  vec2 px=at+vec2(rnd(),rnd())-.5; vec3 o=vec3(px,250.),d=vec3(0,0,-1); vec3 gain=vec3(1),got=vec3(0); bool sharp=true; vec3 V=normalize(vec3(size*vec2(.5,.62),%(eye)s)-vec3(px,0.));
  for(int b=0;b<4;b++){ vec3 h=march(o,d,1400.); if(h.z<.5){ if(b==0){ break; } vec3 c=room(d); if(sharp) c+=C1*lamp(d,L1,S1)+C2*lamp(d,L2,S2); got+=min(gain*c,vec3(b>1?3.:12.)); break; }
   if(b==0) seen+=1.; vec3 p=o+d*h.x,n=normal(p); Mat m=look(h.y,p); vec3 from=b==0?V:-d;
   if(m.grain>0){ vec2 q=p.xy-m.centre; vec2 r=normalize(q+1e-4); vec3 way=m.grain==1?vec3(r,0.):m.grain==2?vec3(-r.y,r.x,0.):m.grain==3?vec3(0,1,0):vec3(1,0,0); float line=m.grain==1?noise(vec2(length(q)*3.,7.)):m.grain==2?noise(vec2(atan(q.y,q.x)*220.,3.)):m.grain==3?noise(p.yx*vec2(2.6,.02)):noise(p.xy*vec2(2.6,.02)); n=normalize(n+way*((part>0?0.:bell()*m.amount)+(line-.5)*m.amount*.7)); }
   if(part==1){ got=m.colour+min(m.shine,vec3(1)); break; } if(part==2){ got=n*.5+.5; break; }
   if(dot(n,from)<.02) n=normalize(n+from*(.05-dot(n,from)));
   got+=gain*m.shine;
   float f=pow(1.-max(dot(n,from),0.),5.); 
   if(m.coat>0.){ float c=min(m.coat*(.04+.96*f),1.),often=b==0?max(c,.35):c; if(rnd()<often){ gain*=c/often; d=reflect(-from,n); o=p+n*.12; sharp=true; continue; } gain*=(1.-c)/(1.-often+1e-5); }
   if(m.metal>rnd()){ vec3 g=facet(n,m.rough*m.rough); d=reflect(-from,g); if(dot(d,n)<=0.) break; float ff=pow(1.-max(dot(from,g),0.),5.); gain*=m.colour+(1.-m.colour)*ff; o=p+n*.12; sharp=true; }
   else { float s=(.04+.96*f)*(1.-m.rough),often=b==0?max(s,.35):s; if(rnd()<often){ gain*=s/often; vec3 g=facet(n,m.rough*m.rough); d=reflect(-from,g); if(dot(d,n)<=0.) break; o=p+n*.12; sharp=true; }
    else { gain*=m.colour*(1.-s)/(1.-often+1e-5); o=p+n*.12; bool one=rnd()<.7; vec3 l=one?on(L1,S1):on(L2,S2); float c=dot(l,n); if(c>0.){ float part=(one?4.*S1.x*S1.y/.7:4.*S2.x*S2.y/.3)/3.14159; if(march(o,l,1400.).z<.5) got+=min(gain*(one?C1:C2)*c*part,vec3(8.)); } d=around(n); sharp=false; } }
   if(b>1){ float q=max(gain.x,max(gain.y,gain.z)); if(rnd()>q) break; gain/=max(q,.05); }
  } sum+=got; }
 result=vec4(sum,seen); }
"""

PAGE = """<!DOCTYPE html><meta charset=utf-8><body><canvas id=c></canvas><script>
const say=t=>fetch('/say',{method:'POST',body:String(t)});window.onerror=(m)=>say('ERROR '+m);window.onunhandledrejection=(e)=>say('ERROR '+e.reason);

// Two halves of the light are compared to learn how noisy each point is; then neighbours are averaged wherever paint, shape and brightness agree.
function smooth(a,b,paint,shape,w,h,cut){const N=w*h,c=new Float32Array(N*3),v=new Float32Array(N);let t=new Float32Array(N);
for(let i=0;i<N;i++){let d=0;for(let k=0;k<3;k++){c[i*3+k]=(a[i*3+k]+b[i*3+k])/2;const e=(a[i*3+k]-b[i*3+k])/2;d+=e*e}v[i]=d/3}
for(let pass=0;pass<2;pass++){for(let y=0;y<h;y++)for(let x=0;x<w;x++){let s=0,m=0;for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){const X=x+i,Y=y+j;if(X<0||Y<0||X>=w||Y>=h)continue;s+=v[Y*w+X];m++}t[y*w+x]=s/m}v.set(t)}
let from=c,to=new Float32Array(N*3),V=v,W=new Float32Array(N);const K=[1/16,1/4,3/8,1/4,1/16];
for(let level=0;level<4;level++){const step=1<<level;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const p=y*w+x,p3=p*3,p4=p*4;let r=0,g=0,l=0,sum=0,vs=0;const room=1/(7*V[p]*(level?1.6:1)+2e-6);
for(let j=-2;j<=2;j++){const Y=y+j*step;if(Y<0||Y>=h)continue;for(let i=-2;i<=2;i++){const X=x+i*step;if(X<0||X>=w)continue;const q=Y*w+X,q3=q*3,q4=q*4;
const d0=from[p3]-from[q3],d1=from[p3+1]-from[q3+1],d2=from[p3+2]-from[q3+2],e0=paint[p4]-paint[q4],e1=paint[p4+1]-paint[q4+1],e2=paint[p4+2]-paint[q4+2],n0=shape[p4]-shape[q4],n1=shape[p4+1]-shape[q4+1],n2=shape[p4+2]-shape[q4+2],n3=shape[p4+3]-shape[q4+3];
const f=K[i+2]*K[j+2]*Math.exp(-(d0*d0+d1*d1+d2*d2)/3*room-(e0*e0+e1*e1+e2*e2)*900-(n0*n0+n1*n1+n2*n2)*350-n3*n3*60);r+=f*from[q3];g+=f*from[q3+1];l+=f*from[q3+2];sum+=f;vs+=f*f*V[q]}}
to[p3]=r/sum;to[p3+1]=g/sum;to[p3+2]=l/sum;W[p]=vs/(sum*sum)}
[from,to]=[to,from];[V,W]=[W,V]}return from}
const job=JOB;(async()=>{const c=document.getElementById('c');c.width=job.width;c.height=job.height;const g=c.getContext('webgl2',{preserveDrawingBuffer:true,premultipliedAlpha:false,powerPreference:'high-performance'});if(!g) return say('ERROR no webgl');
const i=g.getExtension('WEBGL_debug_renderer_info');await say('card '+g.getParameter(i?i.UNMASKED_RENDERER_WEBGL:g.RENDERER));
g.getExtension('EXT_color_buffer_float');g.getExtension('EXT_float_blend');
const V='#version 300 es\\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}';
const make=(f)=>{const p=g.createProgram();for(const [t,s] of [[g.VERTEX_SHADER,V],[g.FRAGMENT_SHADER,f]]){const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS)){say('ERROR '+g.getShaderInfoLog(x));throw 1}g.attachShader(p,x)}g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS)){say('ERROR '+g.getProgramInfoLog(p));throw 1}return p};
const quad=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,quad);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const p=make(job.shader);g.useProgram(p);const U=n=>g.getUniformLocation(p,n);
let unit=0;for(const n of ['face','relief','glow']){const im=new Image();im.src='/'+n+'.svg';await im.decode();const k=document.createElement('canvas');k.width=job.width*2;k.height=job.height*2;const x=k.getContext('2d');if(n!='face'){x.fillStyle='#000';x.fillRect(0,0,k.width,k.height)}x.drawImage(im,0,0,k.width,k.height);const t=g.createTexture();g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,n=='relief'?g.RGBA:g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,k);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.uniform1i(U(n),unit++)}
g.activeTexture(g.TEXTURE5);const T=g.createTexture();g.bindTexture(g.TEXTURE_2D,T);g.texStorage2D(g.TEXTURE_2D,1,g.RGBA32F,job.width,job.height);const B=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,B);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,T,0);
g.viewport(0,0,job.width,job.height);g.uniform2f(U('size'),job.width,job.height);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.enable(g.SCISSOR_TEST);
const N=job.width*job.height,one=new Float32Array(4),begin=performance.now();let first=0;const gather=async(part,frames)=>{g.clearColor(0,0,0,0);g.disable(g.SCISSOR_TEST);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.SCISSOR_TEST);if(U('part'))g.uniform1i(U('part'),part);for(let f=first;f<first+frames;f++){g.uniform1f(U('frame'),f);for(let y=0;y<job.height;y+=job.tile)for(let x=0;x<job.width;x+=job.tile){g.scissor(x,y,job.tile,job.tile);g.drawArrays(g.TRIANGLES,0,3);g.readPixels(x,y,1,1,g.RGBA,g.FLOAT,one)}if(f==0) await say('first pass '+Math.round(performance.now()-begin)+' ms');await new Promise(r=>setTimeout(r,2))}first+=frames;const px=new Float32Array(N*4);g.readPixels(0,0,job.width,job.height,g.RGBA,g.FLOAT,px);for(let i=0;i<px.length;i++)px[i]/=frames*job.each;return px};
const half=Math.ceil(job.frames/2),one_=await gather(0,half),two_=await gather(0,half);const paint=job.smooth?await gather(1,24):0,shape=job.smooth?await gather(2,24):0;
await say('done '+Math.round(performance.now()-begin)+' ms');
const film=(v)=>{if(!(v>0))v=0;v=Math.min(1,v*(2.51*v+.03)/(v*(2.43*v+.59)+.14));return v<=.0031308?v*12.92:1.055*Math.pow(v,1/2.4)-.055};
const seen=new Float32Array(N);for(let i=0;i<N;i++)seen[i]=Math.min(1,(one_[i*4+3]+two_[i*4+3])/2);
const shown=(px)=>{const o=new Float32Array(N*3);for(let i=0;i<N;i++)for(let k=0;k<3;k++)o[i*3+k]=film(px[i*4+k]*job.exposure/(job.cut&&px[i*4+3]>0?px[i*4+3]:1));return o};
let both;if(job.smooth)both=smooth(shown(one_),shown(two_),paint,shape,job.width,job.height);else{const m=new Float32Array(N*4);for(let i=0;i<N*4;i++)m[i]=(one_[i]+two_[i])/2;both=shown(m)}
await say('smooth '+Math.round(performance.now()-begin)+' ms');
const w=job.width,out=new ImageData(w,job.height);for(let y=0;y<job.height;y++)for(let x=0;x<w;x++){const i=(job.height-1-y)*w+x,o=(y*w+x)*4;for(let k=0;k<3;k++)out.data[o+k]=255*both[i*3+k]+.5;out.data[o+3]=job.cut?255*seen[i]+.5:255}
const e=document.createElement('canvas');e.width=w;e.height=job.height;e.getContext('2d').putImageData(out,0,0);const blob=await new Promise(r=>e.toBlob(r,'image/png'));await fetch('/result',{method:'POST',body:blob});})()</script>"""

STUDIO = dict(light1="-.55,-.70,.75", light2=".95,-.10,.62", size1=".42,.20", size2=".10,.55", colour1="6.5,6.4,6.2", colour2="3.2,3.5,3.9", room=".16,.17,.19", ceiling=".75,.76,.78", eye="1900.", soft="false")


def svg_file(size, content, fonts):
    faces = "".join(f"@font-face{{font-family:'{name}';font-weight:100 900;font-stretch:50% 125%;src:url(data:font/ttf;base64,{base64.b64encode(pathlib.Path(path).read_bytes()).decode()})}}" for name, path in fonts.items())
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{size[0]}" height="{size[1]}" viewBox="0 0 {size[0]} {size[1]}"><style>{faces}</style>{content}</svg>'.encode("utf-8")


def served(files, answers, finished):
    """Hands the page its files, and takes the picture or an error from it."""
    class Page(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, kind, data):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self.reply(200 if self.path in files else 404, "image/svg+xml" if self.path.endswith("svg") else "text/html; charset=utf-8", files.get(self.path, b""))

        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"]))
            self.reply(200, "text/plain", b"")
            if self.path == "/result":
                answers["picture"] = data
            elif data.startswith(b"ERROR"):
                answers["error"] = data.decode("utf-8", "replace")
            if answers:
                finished.set()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def follow(size, scene, materials, face="", relief="", glow="", fonts=None, light=None, passes=64, each=2, tile=200, careful=".85", exposure=1.0, cut=False, program=None):
    """The scene as a picture, with bright places rolled off as film does it. With `cut`, what no shape covers stays clear."""
    code = (program or FRAGMENT) % dict(STUDIO, **(light or {}), tools=TOOLS, scene=scene, materials=materials, each=each, careful=careful)
    job = dict(width=size[0], height=size[1], shader=code, frames=passes, each=each, tile=tile, exposure=exposure, cut=cut, smooth=program is None)
    files = {"/": PAGE.replace("JOB", json.dumps(job).replace("</", "<\\/")).encode("utf-8"), **{f"/{name}.svg": svg_file(size, content, fonts or {}) for name, content in (("face", face), ("relief", relief), ("glow", glow))}}
    answers, finished = {}, threading.Event()
    server, home = served(files, answers, finished), tempfile.mkdtemp(prefix="rays-")
    chrome = subprocess.Popen([CHROME, "--headless=new", "--use-angle=gl", "--ignore-gpu-blocklist", "--no-first-run", f"--user-data-dir={home}", "--window-size=400,300", f"http://127.0.0.1:{server.server_address[1]}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        finished.wait(LONGEST_SECONDS)
    finally:
        chrome.terminate()
        chrome.wait(20)
        server.shutdown()
        shutil.rmtree(home, ignore_errors=True)
    if "picture" not in answers:
        raise RuntimeError(answers.get("error", "Chrome gave no picture in time"))
    return Image.open(io.BytesIO(answers["picture"])).copy()


def calculated(name, size, scene, materials, fonts=None, **more):
    """The file with this picture. It is calculated only once: anything that changes it changes the file's name as well."""
    everything = size, scene, materials, sorted((font, pathlib.Path(path).name) for font, path in (fonts or {}).items()), sorted(more.items())
    where = CALCULATED / f"{name}-{hashlib.sha1(repr(everything).encode()).hexdigest()[:12]}.png"

    def calculate():
        print("calculating", name, flush=True)
        where.parent.mkdir(parents=True, exist_ok=True)
        unfinished = where.with_suffix(f".{os.getpid()}.png")
        follow(size, scene, materials, fonts=fonts, **more).save(unfinished)
        unfinished.replace(where)

    if not where.exists():
        if asked_for is None:
            calculate()
        elif not any(str(other.name) in repr(everything) for other in asked_for):
            asked_for[where] = calculate
    return where


asked_for = None


def calculate_ahead(draw):
    """Calculates every picture that draw asks for, some of them at the same time. A picture that shows another one waits for the next round."""
    global asked_for
    while True:
        asked_for = {}
        try:
            draw()
            jobs = asked_for
        finally:
            asked_for = None
        if not jobs:
            return
        with ThreadPoolExecutor(AT_THE_SAME_TIME) as pool:
            for job in [pool.submit(calculate) for calculate in jobs.values()]:
                job.result()
