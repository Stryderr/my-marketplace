"""Usage: python check.py PROJECT_DIR   Cross-checks the plan files, then totals the buy list into buy-list.md."""
import csv, json, re, sys
from pathlib import Path

d = Path(sys.argv[1]); errs = []
rows = lambda n: list(csv.DictReader(open(d / n, newline="", encoding="utf-8-sig"))) if (d / n).exists() else []
parts = rows("parts.csv")
if not parts: sys.exit("parts.csv is missing or empty")
ids = [p["id"] for p in parts]; known = set(ids)
errs += [f"{p['id']}: have must be yes, ordered or no; ask the person" for p in parts if p["have"].lower() not in ("yes", "ordered", "no")]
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
errs += [f"instructions use [{u}], which is not in parts.csv" for u in sorted(used - known)]
errs += [f"{i} is never used in the instructions" for i in ids if i not in used]
errs += [f"instructions link to missing file {f}" for f in re.findall(r"\]\(([^)#]+)\)", steps) if "://" not in f and not (d / f).exists()]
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
lines += ["", (f"**Total: {total:.2f}**" if total else "**Total not known**") + " before shipping and tax." + (f" {guesses} of these prices are estimates." if guesses else "") + (f" {unseen} parts have no price here, so they are not in the total. Check their pages." if unseen else "")]
have = [f"{p['item']} ({p['id']})" for p in parts if p["have"].lower() == "yes"]
ordered = [f"{p['item']} ({p['id']})" for p in parts if p["have"].lower() == "ordered"]
if ordered: lines += ["", "Ordered: " + ", ".join(ordered) + "."]
if have: lines += ["", "Already on hand: " + ", ".join(have) + "."]
if errs: sys.exit("FIX THESE FIRST:\n- " + "\n- ".join(errs))
(d / "buy-list.md").write_text("\n".join(lines) + "\n"); print(f"OK: {len(parts)} parts, all used. Total {total:.2f}, {guesses} estimated prices, {unseen} not seen." + (f" DRAFT, still to choose: {', '.join(draft)}" if draft else ""))
