"""Usage: python check.py PROJECT_DIR   Cross-checks the plan files, then writes buy-list.md and measure.md."""
import csv, json, re, sys
from pathlib import Path

d = Path(sys.argv[1]); errs = []
rows = lambda n: list(csv.DictReader(open(d / n, newline="", encoding="utf-8-sig"))) if (d / n).exists() else []
parts = rows("parts.csv")
if not parts: sys.exit("parts.csv is missing or empty")
ids = [p["id"] for p in parts]; known = set(ids)
errs += [f"{p['id']}: have must be yes, ordered, no, or ask if they haven't said" for p in parts if p["have"].lower() not in ("yes", "ordered", "no", "ask")]
errs += [f"{p['id']}: say in swap what makes a different one acceptable" for p in parts if p["have"].lower() == "no" and not p.get("swap")]
errs += [f"parts.csv: {i} appears twice" for i in known if ids.count(i) > 1]
circuit = json.loads((d / "circuit.json").read_text())["parts"] if (d / "circuit.json").exists() else {}
circuit = {r: {**json.loads((d / x["file"]).read_text()), **x} if "file" in x else x for r, x in circuit.items()}
draft = [r for r, x in circuit.items() if x.get("generic")]
if circuit:
    errs += [f"circuit part {r} is not in parts.csv" for r, x in circuit.items() if r not in known and not x.get("wire_holes")]
stock = {s["material"] for s in rows("stock.csv")}
errs += [f"stock '{m}' is not an id in parts.csv" for m in stock - known]
steps = (d / "instructions.md").read_text() if (d / "instructions.md").exists() else ""
if not steps: errs.append("instructions.md is missing")
used = set(re.findall(r"\[([^\]\[]+)\](?!\()", steps))
cuts, plan = rows("cuts.csv"), d / "mechanical/cutting-plan.md"; plan = plan.read_text() if plan.exists() else ""
made = {c["part"] for c in cuts} | {f.stem for f in d.glob("mechanical/**/*.stl")}  # things the person makes may be named in the steps too
errs += [f"instructions use [{u}], which is not in parts.csv, cuts.csv or a print" for u in sorted(used - known - made)]
for c in cuts if plan else []:
    l, w = float(c["length"]) + float(c.get("extra") or 0), float(c["width"])
    if len(re.findall(r"(?:: |, )" + re.escape(c["part"]) + r"(?: #\d+)?(?: \[[^\]]*\])? \((?:" + re.escape(f"{l:g} x {w:g}") + "|" + re.escape(f"{w:g} x {l:g}") + r")[ )]", plan)) != int(c["qty"]): errs.append(f"cutting-plan.md doesn't match cuts.csv for {c['part']}: run cutlist.py again")
for m, n in re.findall(r"^## (.+): buy (\d+) of", plan, re.M):
    q = sum(float(p["qty"]) for p in parts if p["id"] == m)
    if q < int(n): errs.append(f"the cutting plan needs {n} of {m}, parts.csv has {q:g}")
if any(float(c["length"]) >= 686 for c in cuts) and not re.search(r"anchor|anti-tip|\bstud|to the wall", steps, re.I):
    errs.append("something here is 686 mm (27 in) or longer. If it stands on the floor, add a wall anchor to parts.csv and a **HOLD:** for it. If not, write why no anchor is needed in the instructions")
errs += [f"{i} is never used in the instructions" for i in ids if i not in used]
errs += [f"instructions link to missing file {f}" for f in re.findall(r"\]\(([^)#]+)\)", steps) if "://" not in f and f not in ("measure.md", "buy-list.md") and not (d / f).exists()]
packs = {r: x for r, x in circuit.items() if x.get("polarity") and not x.get("lead")}
lines_ = steps.splitlines(); JOIN = re.compile(r"\b(plug|connect|solder|attach|insert|clip|join|wire|put|fit)\b", re.I); NOT = re.compile(r"\b(not|never|don't|unplug|yet|until|leave)\b", re.I)
for r, x in packs.items():
    top = float(x["polarity"]["volts"][1])
    ok = next((i for i, l in enumerate(lines_) if f"[{r}]" in l and "meter-tests.md" in l and any(float(h) == top for h in re.findall(r"HOLD:\*\* must read -?[\d.]+ to (-?[\d.]+) V", l))), None)
    if ok is None: errs.append(f"{r} has a plus and a minus that can be swapped. The step that finds its plus needs, all on one line: [{r}], a link to electronics/meter-tests.md, and **HOLD:** must read ... to {top:g} V.")
    ids_ = [r] + [q for q, y in circuit.items() if y.get("lead")]
    early = [t.strip()[:70] for l in lines_[:ok] for t in re.split(r"(?<=[.!?;])\s", l) if any(f"[{q}]" in t for q in ids_) and JOIN.search(t) and not NOT.search(t)]
    if early: errs.append(f"{r} is connected before the step that finds its plus: {early[0]}")
# Sizes that nobody has taken from the real part yet. All of them go on one sheet, so that the person measures once.
unsure = {}
for f in sorted((d / "hardware").glob("*.json")):
    x = json.loads(f.read_text())
    x["from"] = (x["size_from"] if isinstance(x.get("size_from"), list) else [x.get("size_from", "assumed")] * 3) + ["assumed"] * 3
    if any(v != "measured" for v in x["from"][:len(x.get("size", [0]))]) and not x.get("generic"): unsure[x["name"]] = x
sheet = ["# Measure these once, before the final print", "", "Calipers, in mm, or in inches if you say so. Measure at the widest and tallest spot" + (", with solder, sockets and plugs included" if circuit else "") + ". Copy the readings into the last column, or send photos of the calipers.", "", "| Part | What | Planned | Yours |", "|---|---|---|---|"]
for n, x in unsure.items():
    if x.get("kind") == "sheet": sheet += [f"| {n} | thickness, {w} | {x['size'][-1]:g} ({x['from'][len(x['size']) - 1]}) | |" for w in ("one corner", "opposite corner", "middle of an edge")]; continue
    for what, v, how in zip(("width", "length", "height at the tallest spot"), x.get("size", []), x["from"]):
        if how != "measured": sheet.append(f"| {n} | {what} | {v:g} ({how}) | |")
    sheet += [f"| {n} | {what} | | |" for what in x.get("measure", [])]
sheet += ["", "Photos, all in one message: each part flat, from straight above, front and back, in bright light, with the printed labels sharp enough to read." + (" One close-up of every plug next to the socket it goes into." if circuit else "")]
total, guesses, unseen, lines = 0, 0, 0, ["# Buy list", ""] + ([f"**Draft.** Still to choose: {', '.join(draft)}. Any part that passes the last column will do. The design is finished once these are ordered.", ""] if draft else []) + [ "| Part | What to buy | Need | Packs | Price each | Cost | Example | Another one is fine if |", "|---|---|---|---|---|---|---|---|"]
buy = {}  # the same item on several rows, such as three buttons, comes out of one pack
for p in parts:
    if p["have"].lower() == "no": buy.setdefault((p["item"], p["spec"], p["link"]), []).append(p)
for group in buy.values():
    p = dict(group[0], id=", ".join(x["id"] for x in group))
    need, pack = sum(float(x["qty"]) for x in group), float(p["pack_size"] or 1); packs = int(-(-need // pack))
    if not p["price"]:
        unseen += 1; lines.append(f"| {p['id']} | {p['item']}, {p['spec']} | {need:g} | {packs} | not seen | | " + (f"[{p['source']}]({p['link']})" if p["link"] else p["source"]) + f" | {p['swap']} |"); continue
    cost = packs * float(p["price"]); total += cost
    guess = not p["price_checked"]; guesses += guess
    if not guess and not p["link"]: errs.append(f"{p['id']}: price marked as checked but has no link")
    where = f"[{p['source']}]({p['link']})" if p["link"] else p["source"]
    lines.append(f"| {p['id']} | {p['item']}, {p['spec']} | {need:g} | {packs} | {float(p['price']):.2f}{' (estimate)' if guess else ''} | {cost:.2f} | {where} | {p['swap']} |")
lines += ["", (f"**Total: {total:.2f}**" if total else "**Total not known**") + " before shipping and tax." + (f" {guesses} of these prices are estimates." if guesses else "") + (f" {unseen} parts have no price here, so they are not in the total." if unseen else "")]
have = [f"{p['item']} ({p['id']})" for p in parts if p["have"].lower() == "yes"]
ordered = [f"{p['item']} ({p['id']})" for p in parts if p["have"].lower() == "ordered"]
if ordered: lines += ["", "Ordered: " + ", ".join(ordered) + "."]
maybe = [f"{p['item']} ({p['id']})" for p in parts if p["have"].lower() == "ask"]
if maybe: lines += ["", "**Do you have these?** " + ", ".join(maybe) + "."]
if have: lines += ["", "Already on hand: " + ", ".join(have) + "."]
if errs: sys.exit("FIX THESE FIRST:\n- " + "\n- ".join(errs))
if unsure: (d / "measure.md").write_text("\n".join(sheet) + "\n"); print(f"NOT READY for the final print or cut: sizes of {', '.join(unsure)} were not measured on the real part. measure.md is the sheet to send.")
else: (d / "measure.md").unlink(missing_ok=True)
cased = [w for w in rows("wires.csv") if w["color"] != "bare"] if list(d.glob("mechanical/**/*.stl")) else []
cut = d / "mechanical/wire-lengths.md"; cut = re.findall(r"^\| (\S+) \|.*\| (\d+) \|$", cut.read_text(), re.M) if cut.exists() else []
if cased and {(w["wire"], w["length_mm"]) for w in cased} != set(cut): print("NOT READY for the final print: the wires have no routes and lengths from the model, or wires.csv changed since. Run harness.lengths() in model.py. Leave this only if no wire runs inside the print.")
(d / "buy-list.md").write_text("\n".join(lines) + "\n"); print(f"OK: {len(parts)} parts, all used. " + (f"Total {total:.2f}" if total else "Total not known") + f", {guesses} estimated prices, {unseen} not seen." + (f" DRAFT, still to choose: {', '.join(draft)}" if draft else ""))
