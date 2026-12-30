"""Usage: python guide.py PROJECT_DIR [UNITS]   Turns instructions.md and the meter tests into guide.html: one offline page for a phone at the bench.
Steps get tick boxes that are remembered. A line that starts with HOLD: keeps everything after it closed until the right reading is entered. With UNITS, such as 2, each unit being built keeps its own ticks and readings."""
import base64, csv, html, io, re, sys
from pathlib import Path
import markdown
from PIL import Image

HOLD = re.compile(r"<strong>HOLD:</strong>\s*must (read (?P<lo>-?[\d.]+) to (?P<hi>-?[\d.]+) (?P<unit>[^\s.<]+)|(?P<beep>beep|be silent)|be (?P<what>(?:[^.<]|\.(?=\d))+))\.\s*(?P<no>.*?)(?=</li>|</p>|$)", re.S)

def gate(m):
    no = m["no"].strip() or "Stop here and send Claude the reading and a photo."
    if m["lo"]: ask = f'<label>Your reading <input class=r type=text inputmode=text autocomplete=off data-lo="{m["lo"]}" data-hi="{m["hi"]}"> {m["unit"]}</label><p class=odd role=alert hidden>That isn&rsquo;t a number. Type it as the tool shows it, such as 3.9.</p> <small>{"Type the minus sign if the meter shows one." if m["unit"].lower() in ("v", "mv") else ""}</small>'
    elif m["beep"]: ask = "".join(f'<button class=a data-ok="{int((m["beep"] == "beep") == (w == "It beeps"))}">{w}</button>' for w in ("It beeps", "It is silent"))
    else: ask = f'<button class=a data-ok=1>Yes, it is {m["what"]}</button><button class=a data-ok=0>No, or not sure</button>'
    return f'<div class=hold><b>Hold.</b> {ask}<p class=no role=alert hidden>{no}</p></div>'

def names(text, d):
    """[U1] becomes the part's name with its id, because nobody at the bench knows what U1 is."""
    f = d / "parts.csv"; item = {p["id"]: p["item"] for p in csv.DictReader(f.read_text(encoding="utf-8-sig").splitlines())} if f.exists() else {}
    return re.sub(r"\[([^\]\[]+)\](?!\()", lambda m: f"**{item[m[1]]}** ({m[1]})" if m[1] in item else f"**{m[1]}**", text)

def page(text, d, base):
    def img(m):
        src = (d / base / m[1]).resolve()
        if not src.exists(): sys.exit(f"picture {m[1]} is missing")
        if src.suffix == ".svg": return f'src="data:image/svg+xml;base64,{base64.b64encode(src.read_bytes()).decode()}"'
        im = Image.open(src).convert("RGB"); im.thumbnail((1400, 1400)); b = io.BytesIO(); im.quantize(64).save(b, "PNG", optimize=True)
        return f'src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" loading="lazy"'
    text = re.sub(r"\n(\|[^\n]*Yours \|\n\|[-|]+\n)((?:\|[^\n]*\n?)+)", tests, text)
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    if body.count("HOLD:") != len(HOLD.findall(body)): sys.exit('A HOLD line is not understood. Write "**HOLD:** must read 3 to 4.2 V.", "must beep.", "must be silent." or "must be <something you can see>.", then what to do if it isn\'t.')
    body = HOLD.sub(gate, body)
    body = re.sub(r'src="(?!data:|https?:)([^"]+)"', img, body)
    body = re.sub(r'href="[^"]*cutting-plan\.md"', 'href="#cuts"', body)
    return re.sub(r'href="[^"]*meter-tests\.md"', 'href="#tests"', body)

def cutting(text):
    """Each sheet's numbered cuts become a numbered list with ticks."""
    text = re.sub(r"^- ((?:Sheet|Board) \d+)", r"\n**\1**", text.replace("# Cutting plan", "## Cutting plan", 1), flags=re.M)
    return re.sub(r"((?:^    \d+\. .*\n)+)", lambda m: "\n" + re.sub("^    ", "", m[1], flags=re.M) + "\n", text, flags=re.M)

def tests(m):
    """Meter test rows become ticks, because a wide table is hard to use on a phone."""
    out = []
    for row in m[2].strip().splitlines():
        red, black, want = [html.escape(c.strip()) for c in row.strip("| ").split("|")[:3]]
        out.append(f"<li><b>{red}</b> to <b>{black}</b>: {want}</li>")
    return "\n<ul class=t>" + "".join(out) + "</ul>\n\n"

def join(doc, tests):
    """Puts each find-plus test inside the step that names the same battery and the same reading, so that it opens in its turn and is typed once."""
    parts = re.split(r"(?=<h2>)", tests); left = []
    for p in parts:
        name, last = re.match(r"<h2>Find plus on (\w+)", p), re.search(r'data-hi="([^"]+)"', p)
        m = name and last and re.search(r'<li>(?:(?!</?li>).)*?\b' + name[1] + r'\b(?:(?!</?li>).)*?(<div class=hold>(?:(?!</div>).)*data-hi="' + re.escape(last[1]) + r'"(?:(?!</div>).)*</div>)', doc, re.S)
        if not (m and 'href="#tests"' in m[0]): left.append(p); continue
        # The test keeps its own hold, which stands before its last soldering step. The hold of the outer step would come after that.
        doc = doc[:m.start(1)] + p.replace("<h2>", "<h3>").replace("</h2>", "</h3>") + doc[m.end(1):]
    after = [p for p in left if p.startswith("<h2>First power on battery")]
    if after and len(left) < len(parts) and not any(p.startswith("<h2>Find plus") for p in left):  # it belongs behind the last of those steps
        end = max(m.end() for m in re.finditer(r"<h3>Find plus on .*?</ol>", doc, re.S)); doc = doc[:end] + after[0].replace("h2>", "h3>") + doc[end:]; left.remove(after[0])
    return doc, "".join(left)

def build(d, units=1):
    d = Path(d); doc = [page(names((d / "instructions.md").read_text(encoding="utf-8"), d), d, ".")]
    pads = sorted((d / "electronics").glob("pads-*.png")); meter = d / "electronics" / "meter-tests.md"
    if pads: doc.append(page("## Where each wire goes on the real parts\n\n" + "\n\n".join(f"![{p.stem}](electronics/{p.name})" for p in pads), d, "."))
    plan = d / "mechanical/cutting-plan.md"
    if plan.exists(): doc.append("<a id=cuts></a>" + page(cutting(plan.read_text(encoding="utf-8")), d, "mechanical"))
    if meter.exists():
        doc[0], rest = join(doc[0], page(meter.read_text(encoding="utf-8").replace("# Meter tests", "## Meter tests", 1), d, "electronics")); doc.append("<a id=tests></a>" + rest)
    if (d / "viewer.html").exists(): doc.insert(0, '<p><a href="viewer.html">Open the 3D view</a>. Turn it, pull it apart or cut it open.</p>')
    out = d / "guide.html"
    out.write_text(PAGE.replace("__ID__", html.escape(d.resolve().name, quote=True)).replace("__UNITS__", "" if units < 2 else "<select id=u aria-label=Unit>" + "".join(f"<option value={k}>Unit {k}</option>" for k in range(1, units + 1)) + "</select>").replace("__BODY__", "".join(f"<section>{x}</section>" for x in doc)), encoding="utf-8")
    return out

PAGE = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Build guide</title><style>
:root{color-scheme:light dark}body{font:18px/1.5 system-ui;max-width:46rem;margin:auto;padding:0 16px 40vh}img{max-width:100%;background:#fff;border-radius:8px}code{overflow-wrap:anywhere}table{border-collapse:collapse;display:block;overflow-x:auto}td,th{border:1px solid #8886;padding:6px 10px}
li{margin:14px 0}li:has(>input){position:relative;padding-left:42px;min-height:32px}ol,ul.t{padding-left:34px}ul.t{list-style:none;padding-left:0}li>input{position:absolute;left:4px;top:0;width:30px;height:30px;margin:0}li:has(>input:checked){opacity:.5}
#bar{position:sticky;top:0;z-index:2;background:Canvas;padding:10px 0;display:flex;gap:12px;align-items:center}progress{flex:1;height:14px}button,select{min-height:44px;font:inherit;padding:0 14px;margin:4px 8px 4px 0}
.hold{border:3px solid #d97706;border-radius:10px;padding:10px 14px;margin:10px 0}.hold.ok{border-color:#15803d}.hold .r{width:6em;font:inherit;min-height:40px}.no{color:#dc2626;font-weight:600}.shut{display:none}
#wait{border:2px dashed #8888;border-radius:10px;padding:14px;margin:14px 0}@media print{#bar,#wait{display:none}.shut{display:revert}}</style>
<div id=bar>__UNITS__<progress id=p value=0></progress><span id=n></span><button id=go>Next step</button></div>__BODY__
<script>document.querySelectorAll('ol>li,ul.t>li').forEach(l=>{const b=document.createElement('input');b.type='checkbox';b.ariaLabel='Done';l.prepend(b)});
const sel=document.getElementById('u'),K0='build:__ID__';let unit=1;try{unit=localStorage[K0+':unit']||1}catch(e){}
if(sel){sel.value=unit;sel.onchange=()=>{localStorage[K0+':unit']=sel.value;location.reload()}}
const K=K0+(sel?':'+sel.value:''),B=[...document.querySelectorAll('li>input')],H=[...document.querySelectorAll('.hold')];let S={};try{S=JSON.parse(localStorage[K]||'{}')}catch(e){}
// Ticks and readings are kept by heading and text, so a new guide keeps those of steps that did not change. Equal steps get a number, so that unit 2 never uses unit 1's reading
const keep=()=>{try{localStorage[K]=JSON.stringify(S)}catch(e){}};
const T=[...document.querySelectorAll('h1,h2,h3,h4,li>input,.hold')],seen={},K1=new Map();let head='';
for(const e of T){if(/^H/.test(e.tagName)){head=e.textContent;continue}
 const r=e.querySelector?.('.r'),li=e.closest('li'),own=e.className?(e.previousSibling?.textContent||'')+(e.previousElementSibling?.textContent||'')+(r?r.dataset.lo+'~'+r.dataset.hi:'')+e.textContent+'#hold':'';
 const k=head+'|'+(li?li.textContent.trim().slice(0,200):'')+'|'+own;seen[k]=(seen[k]||0)+1;K1.set(e,k+'#'+seen[k])}
const show=()=>{const d=B.filter(b=>b.checked).length;p.max=B.length;p.value=d;n.textContent=d+' of '+B.length;
 document.querySelectorAll('.shut').forEach(e=>e.classList.remove('shut'));document.getElementById('wait')?.remove();
 for(const s of document.querySelectorAll('section')){const h=[...s.querySelectorAll('.hold')].find(h=>!S[K1.get(h)]);if(!h)continue;
  // close everything after the first open hold in this section
  let e=h;while(e!==s){for(let x=e.nextElementSibling;x;x=x.nextElementSibling)x.classList.add('shut');e=e.parentNode}
  if(!document.getElementById('wait')){const w=document.createElement('div');w.id='wait';w.textContent='The next steps open when this one reads right.';h.append(w)}}
 H.forEach(h=>h.classList.toggle('ok',!!S[K1.get(h)]))};
// 3.9, 3,9, -0.4 V, 23/32 in and 1 1/2 are readings; anything else is a typing mistake, not a wrong reading. mV is refused where V is asked
const num=t=>{const m=t.replace(',','.').replace(/[\\u2212\\u2013]/g,'-').match(/^(-?)\\s*(?:(\\d*\\.?\\d+)|(?:(\\d+)\\s+)?(\\d+)\\s*\\/\\s*(\\d+))\\s*(v|volts?|mm|in|\")?$/i);return m?(m[1]?-1:1)*(m[2]?+m[2]:+(m[3]||0)+m[4]/m[5]):NaN};
const answer=(h,ok,v)=>{S[K1.get(h)]=ok?v:'';h.querySelector('.no').hidden=ok;keep();show()};
B.forEach(b=>{b.checked=!!S[K1.get(b)];b.onchange=()=>{S[K1.get(b)]=b.checked;keep();show()}});
H.forEach(h=>{const r=h.querySelector('.r');if(r){const v=num(S[K1.get(h)]||'');if(!(v>=+r.dataset.lo&&v<=+r.dataset.hi))S[K1.get(h)]='';r.value=S[K1.get(h)]||'';r.onchange=()=>{const t=r.value.trim(),v=num(t);if(isNaN(v)){S[K1.get(h)]='';keep();show();const o=h.querySelector('.odd');o.hidden=false;return}h.querySelector('.odd').hidden=true;answer(h,v>=+r.dataset.lo&&v<=+r.dataset.hi,t)}}
 h.querySelectorAll('.a').forEach(a=>a.onclick=()=>answer(h,a.dataset.ok==='1',a.textContent))});
go.onclick=()=>B.find(b=>!b.checked&&!b.closest('.shut'))?.parentNode.scrollIntoView({block:'center',behavior:'smooth'});show()</script></html>"""

if __name__ == "__main__":
    out = build(sys.argv[1], int((sys.argv[2:] or [1])[0])); also = sorted({f for f in re.findall(r'href="([^"#:]+)"', out.read_text(encoding="utf-8"))})
    print(f"OK: {out}, {out.stat().st_size // 1024} KB" + (f". Send these with it, in the same folders, because it links to them: {', '.join(also)}" if also else ""))
