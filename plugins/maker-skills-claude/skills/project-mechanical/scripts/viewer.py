"""write_viewer({name: shape}, path): one HTML file, raw WebGL2, no library, no network. Works from file://."""
import base64, json, numpy as np
from pathlib import Path

PAL = ["#7aa6d8", "#d9b382", "#8fbf8f", "#d88a8a", "#b7a1d6", "#c9c9c9"]

def write_viewer(parts, path, title="Assembly", colors=None, lift=None, tol=0.08, ang=0.35):
    """lift: {name: mm up, or (x, y, z) mm} for the pull-apart slider. Parts named "shelf #1", "shelf #2" share one button."""
    colors, lift, data, tris = colors or {}, lift or {}, [], 0
    meshes = {}
    for n, s in parts.items():
        v, f = s.tessellate(tol, ang)
        lines = []
        for e in s.edges():
            k = 2 if e.geom_type.name == "LINE" else 1 + max(12, min(48, int(e.length / 1.5)))
            p = [tuple(e.position_at(t)) for t in np.linspace(0, 1, k)]
            for a, b in zip(p, p[1:]): lines += [a, b]
        meshes[n] = (np.array([tuple(p) for p in v]), np.array(f), np.array(lines))
    lo = np.min([m[0].min(0) for m in meshes.values()], 0); hi = np.max([m[0].max(0) for m in meshes.values()], 0)
    q = lambda a: np.round((np.clip(a, lo, hi) - lo) / (hi - lo).max() * 65535).astype("<u2")  # under 2 um a step on a 100 mm part
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    for i, (n, (v, f, l)) in enumerate(meshes.items()):
        tris += len(f)
        data.append({"n": n, "c": colors.get(n, PAL[i % 6]), "lift": list(lift[n]) if np.ndim(lift.get(n, 0)) else [0, 0, lift.get(n, 0)], "v": b64(q(v)), "f": b64(f.astype("<u4")), "l": b64(q(l)),
                     "mid": ((v.min(0) + v.max(0)) / 2).tolist()})
    js = json.dumps({"title": title, "lo": lo.tolist(), "hi": hi.tolist(), "parts": data}).replace("<", "\\u003c")
    Path(path).write_text(HTML.replace("__DATA__", js), encoding="utf-8")
    return tris

HTML = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3D view</title>
<style>*{box-sizing:border-box}body{margin:0;font:15px system-ui;height:100dvh;display:flex;flex-direction:column;background:#eef1f4;color:#17212b}
#v{flex:1;position:relative;min-height:0;overflow:hidden}canvas{width:100%;height:100%;display:block;touch-action:none}
#lab span{position:absolute;transform:translate(-50%,-50%);font-size:12px;background:#fffd;padding:1px 6px;border-radius:8px;pointer-events:none;white-space:nowrap}
#ui{padding:10px 12px;background:#fff;box-shadow:0 -1px 6px #0002;max-height:42dvh;overflow:auto}
#ui>label{display:flex;gap:10px;align-items:center;min-height:36px}#ui input[type=range]{flex:1;height:32px}
#p{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}#p label{display:flex;align-items:center;gap:6px;min-height:40px;padding:0 10px;border:1px solid #cbd3da;border-radius:20px}
i{width:12px;height:12px;border-radius:3px;border:1px solid #0004}button{min-height:40px;border-radius:20px;border:1px solid #cbd3da;background:#fff;padding:0 14px;font:inherit}</style>
<div id="v"><canvas id="c" aria-label="3D view of the assembly. Drag to turn, pinch or scroll to zoom."></canvas><div id="lab"></div></div>
<div id="ui"><label>Pull apart<input id="ex" type="range" min="0" max="1" step=".01" value="0"></label>
<label>Cut away<input id="cut" type="range" min="0" max="1" step=".005" value="1"></label>
<div id="p"><button id="way">Cut from the top</button><button id="names">Names</button><button id="home">Reset</button></div></div>
<script>
const D=__DATA__,$=i=>document.getElementById(i),c=$('c'),g=c.getContext('webgl2',{antialias:true});
if(!g)$('v').textContent='This browser cannot show 3D. Use the pictures in the guide instead.';
else{document.title=D.title;
const span=Math.max(...D.hi.map((h,i)=>h-D.lo[i])),mid=D.hi.map((h,i)=>(h+D.lo[i])/2),R=Math.hypot(...D.hi.map((h,i)=>h-D.lo[i]))/2;
const raw=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer;
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw g.getShaderInfoLog(o);return o},P=g.createProgram();
g.attachShader(P,sh(g.VERTEX_SHADER,`#version 300 es
in vec3 a;uniform vec3 lo,mid,pan;uniform vec3 lift;uniform float span,z,bias;uniform vec2 asp;uniform mat3 rot;out vec3 w,e;
void main(){w=lo+a*span;e=rot*(w+lift-mid)+pan;gl_Position=vec4(e.xy*z*asp,-e.z*z*.2-bias,1);}`));
g.attachShader(P,sh(g.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec3 w,e;uniform vec3 col,way;uniform float cut,line;out vec4 o;
void main(){if(dot(w,way)>cut)discard;if(line>.5){o=vec4(col*.35,1);return;}
vec3 n=normalize(cross(dFdx(e),dFdy(e)));float k=.45+.6*max(dot(n,normalize(vec3(-.35,.6,.8))),0.);
o=vec4(gl_FrontFacing?col*k:vec3(.86,.45,.35),1);}`));
g.linkProgram(P);g.useProgram(P);const U=n=>g.getUniformLocation(P,n),hide=new Set();
const buf=(s,t)=>{const b=g.createBuffer();g.bindBuffer(t,b);g.bufferData(t,raw(s),g.STATIC_DRAW);return b};
const vao=(v,f)=>{const a=g.createVertexArray();g.bindVertexArray(a);buf(v,g.ARRAY_BUFFER);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.UNSIGNED_SHORT,true,0,0);if(f)buf(f,g.ELEMENT_ARRAY_BUFFER);return a};
g.bindAttribLocation(P,0,'a');g.linkProgram(P);g.useProgram(P);
for(const p of D.parts){p.nf=raw(p.f).byteLength/4;p.nl=raw(p.l).byteLength/6;p.A=vao(p.v,p.f);p.B=vao(p.l);p.rgb=[1,3,5].map(i=>parseInt(p.c.slice(i,i+2),16)/255);
 const key=p.n.split(' #')[0],mate=D.parts.find(q=>q.box&&q.key===key);p.key=key;if(mate)p.box=mate.box;else{const l=document.createElement('label'),b=document.createElement('input'),k=document.createElement('i');b.type='checkbox';b.checked=true;k.style.background=p.c;l.append(b,k,key);$('p').append(l);p.box=b;b.onchange=draw}
 p.tag=document.createElement('span');p.tag.textContent=p.n;$('lab').append(p.tag)}
// viewer.html#base,battery shows only those parts, so a step in the guide can link to its own view
const pick=()=>{const h=decodeURIComponent(location.hash.slice(1));for(const p of D.parts)p.box.checked=!h||h.split(',').some(x=>x===p.n||x===p.key)};
const W=[['the top',2,1],['the front',1,-1],['the side',0,1]];let az,el,zoom,pan,names=false,way=0;const home=()=>{az=-1.0;el=.65;zoom=1;pan=[0,0];$('ex').value=0;$('cut').value=1;pick();draw()};
function draw(){const w=c.clientWidth,h=c.clientHeight,r=devicePixelRatio||1;if(c.width!=w*r|0||c.height!=h*r|0){c.width=w*r;c.height=h*r}
 g.viewport(0,0,c.width,c.height);g.clearColor(.93,.945,.957,1);g.clear(16640);g.enable(g.DEPTH_TEST);
 const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el),X=[-sa,ca,0],Z=[ce*ca,ce*sa,se],Y=[Z[1]*X[2]-Z[2]*X[1],Z[2]*X[0]-Z[0]*X[2],Z[0]*X[1]-Z[1]*X[0]];
 const ex=+$('ex').value,z=zoom/R/(1+ex*.7),m=Math.min(w,h),as=[m/w,m/h],[,ax,sg]=W[way],cv=+$('cut').value,ends=[sg*D.lo[ax],sg*D.hi[ax]].sort((a,b)=>a-b),cz=ends[0]+(ends[1]-ends[0])*cv+.001,wv=[0,0,0];wv[ax]=sg;
 const M=mid.map((m,i)=>m+ex*(Math.max(0,...D.parts.map(p=>p.lift[i]))+Math.min(0,...D.parts.map(p=>p.lift[i])))/2);g.uniform3fv(U('way'),wv);
 g.uniform3fv(U('lo'),D.lo);g.uniform3fv(U('mid'),M);g.uniform3f(U('pan'),...pan,0);g.uniform1f(U('span'),span);g.uniform1f(U('z'),z);g.uniform2fv(U('asp'),as);g.uniform1f(U('cut'),cz);
 g.uniformMatrix3fv(U('rot'),false,[X[0],Y[0],Z[0],X[1],Y[1],Z[1],X[2],Y[2],Z[2]]);
 for(const p of D.parts){const on=p.box.checked,L=p.lift.map(v=>v*ex);p.tag.style.display=on&&names?'':'none';if(!on)continue;g.uniform3fv(U('col'),p.rgb);g.uniform3fv(U('lift'),L);
  g.uniform1f(U('line'),0);g.uniform1f(U('bias'),0);g.bindVertexArray(p.A);g.drawElements(g.TRIANGLES,p.nf,g.UNSIGNED_INT,0);
  g.uniform1f(U('line'),1);g.uniform1f(U('bias'),.0006);g.bindVertexArray(p.B);g.drawArrays(g.LINES,0,p.nl);
  const d=p.mid.map((v,i)=>v+L[i]-M[i]),dot=a=>a[0]*d[0]+a[1]*d[1]+a[2]*d[2];
  p.tag.style.left=(dot(X)+pan[0])*z*as[0]*w/2+w/2+'px';p.tag.style.top=h/2-(dot(Y)+pan[1])*z*as[1]*h/2+'px'}
}
const T=new Map();let gap=0;c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);T.set(e.pointerId,[e.clientX,e.clientY]);gap=0};
c.onpointerup=c.onpointercancel=e=>{T.delete(e.pointerId);gap=0};
c.onpointermove=e=>{const o=T.get(e.pointerId);if(!o)return;const dx=e.clientX-o[0],dy=e.clientY-o[1];T.set(e.pointerId,[e.clientX,e.clientY]);
 const k=2*R/zoom/Math.min(c.clientWidth,c.clientHeight);
 if(T.size==2){const [a,b]=[...T.values()],n=Math.hypot(a[0]-b[0],a[1]-b[1]);if(gap)zoom*=n/gap;gap=n;pan[0]+=dx*k/2;pan[1]-=dy*k/2}
 else if(e.shiftKey){pan[0]+=dx*k;pan[1]-=dy*k}else{az-=dx*.01;el=Math.max(-1.57,Math.min(1.57,el+dy*.01))}draw()};
c.addEventListener('wheel',e=>{e.preventDefault();zoom*=Math.exp(-e.deltaY*.001);draw()},{passive:false});
$('ex').oninput=$('cut').oninput=draw;$('home').onclick=home;$('way').onclick=()=>{way=(way+1)%3;$('way').textContent='Cut from '+W[way][0];draw()};$('names').onclick=()=>{names=!names;draw()};addEventListener('resize',draw);addEventListener('hashchange',()=>{pick();draw()});home();window.ready=1}
</script></html>"""
