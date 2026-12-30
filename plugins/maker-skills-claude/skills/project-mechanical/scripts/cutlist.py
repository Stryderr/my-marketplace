"""Usage: python cutlist.py PROJECT_DIR [inch]   Reads cuts.csv and stock.csv, writes a cutting plan. The files are in mm; inch also shows fractions."""
import csv, itertools, re, sys
from pathlib import Path
import matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt
import rectpack

def rows(p): return list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))

def inches(mm):
    """To the nearest 1/16, for a tape measure."""
    whole, n = divmod(round(mm / 25.4 * 16), 16); k = 16
    while n and n % 2 == 0: n //= 2; k //= 2
    return " ".join(([str(whole)] if whole or not n else []) + ([f"{n}/{k}"] if n else []))

def boards(cuts, length, kerf):
    """Longest first, into the first board with room. Each cut also uses one saw kerf."""
    out = []
    for name, l in sorted(cuts, key=lambda c: -c[1]):
        if l > length: sys.exit(f"{name} is {l:g} mm, longer than the {length:g} mm stock")
        for b in out:
            if sum(x[1] + kerf for x in b) + l <= length: b.append((name, l)); break
        else: out.append([(name, l)])
    return out

def sheets(cuts, L, W, kerf, grain):
    """Tries every packing rule whose cuts run edge to edge. Keeps the fewest sheets, then the fewest cuts."""
    for n, l, w in cuts:
        if not (l <= L and w <= W or not grain and w <= L and l <= W): sys.exit(f"{n} does not fit the sheet")
    best = None
    for rule, sort in itertools.product([v for k, v in vars(rectpack).items() if re.fullmatch("Guillotine[A-Z][a-z]+[A-Z][a-z]+", k)], (rectpack.SORT_AREA, rectpack.SORT_LSIDE, rectpack.SORT_SSIDE)):
        p = rectpack.newPacker(rotation=not grain, pack_algo=rule, sort_algo=sort)
        for i, (n, l, w) in enumerate(cuts): p.add_rect(l + kerf, w + kerf, i)
        p.add_bin(L + kerf, W + kerf, count=len(cuts)); p.pack()
        if len(p.rect_list()) < len(cuts): continue
        out = {}
        for b, x, y, w, h, i in p.rect_list(): out.setdefault(b, []).append((cuts[i][0], x, y, w - kerf, h - kerf))
        try: score = (len(out), sum(len(sequence(o, L, W, kerf)) for o in out.values()))
        except AssertionError: continue  # rectpack joins leftover pieces, and a few of those layouts can't be sawn
        if best is None or score < best[0]: best = (score, list(out.values()))
    assert best, "not every piece was placed"
    return best[1]

def letters():
    for k in itertools.count():
        for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ": yield c + (str(k + 1) if k else "")

def sequence(placed, L, W, kerf, names=None, inch=False):
    """Turns a layout into cuts that each run edge to edge, in an order that a saw can follow. Distances are from the left or bottom edge in the picture."""
    steps, names = [], names or letters()
    def split(box, inside):
        """The best next cut of this piece: axis, distance, and what falls on each side. None when it is finished."""
        x0, y0, x1, y1 = box
        if not inside: return
        if len(inside) == 1 and abs(x1 - x0 - inside[0][3]) < .5 and abs(y1 - y0 - inside[0][4]) < .5: return
        best = None
        for axis in (0, 1):  # a line beside some part, where the whole saw cut misses every other part
            for at in sorted({e for q in inside for e in (q[1 + axis] + q[3 + axis], q[1 + axis] - kerf)}):
                if not (x0, y0)[axis] + .5 < at < (x1, y1)[axis] - .5 or any(q[1 + axis] < at + kerf - .01 and q[1 + axis] + q[3 + axis] > at + .01 for q in inside): continue
                near = [q for q in inside if q[1 + axis] + q[3 + axis] <= at + .01]; far = [q for q in inside if q not in near]
                same = not far and all(abs(q[1 + axis] + q[3 + axis] - at) < .01 and q[1 + axis] < (x0, y0)[axis] + .01 for q in near)
                score = (2 if same else min(len(near), len(far)) > 0, (y1 - y0, x1 - x0)[axis])  # one cut that finishes this side of every part, then one that frees parts on both sides, then the longest
                if best is None or score > best[0]: best = (score, axis, at, near, far)
        assert best, f"no edge-to-edge cut frees {', '.join(q[0] for q in inside)}"
        return best[1:]
    def name(box, inside):
        if not inside: return "offcut"
        if len(inside) == 1 and abs(box[2] - box[0] - inside[0][3]) < .5 and abs(box[3] - box[1] - inside[0][4]) < .5: return f"**{inside[0][0]}**"
        return f"piece {next(names)}"
    todo, last = [("the sheet", (0, 0, L, W), placed)], None
    while todo:  # stay on one saw setting for as long as some piece can use it
        plans = [(t, p) for t in todo if (p := split(*t[1:]))]
        if not plans: break
        setting = lambda t, p: (p[0], round(p[1] - t[1][p[0]], 1))
        (label, box, inside), (axis, at, near, far) = pick = next((x for x in plans if setting(*x) == last), plans[0])
        last = setting(*pick); todo = [t for t, _ in plans if t is not pick[0]]; x0, y0, x1, y1 = box
        a = (x0, y0, at, y1) if axis == 0 else (x0, y0, x1, at); b = (at + kerf, y0, x1, y1) if axis == 0 else (x0, at + kerf, x1, y1)
        na, nb = name(a, near), name(b, far)
        steps.append(f"{label[0].upper() + label[1:]}: cut {at - (x0, y0)[axis]:g} mm{f" ({inches(at - (x0, y0)[axis])} in)" if inch else ""} from its {('left', 'bottom')[axis]} edge. Gives {na} and {nb}.")
        todo += [(na, a, near), (nb, b, far)]
    return steps

def grain(s):
    g = s["grain"].strip().lower()
    if g not in ("yes", "no"): sys.exit(f"stock.csv, {s['material']}: grain must be yes or no")
    return g == "yes"

def main(d, inch=False):
    size = lambda l, w: f"{l:g} x {w:g}" + (f" = {inches(l)} x {inches(w)} in" if inch else ""); names = letters()
    d = Path(d); out = d / "mechanical"; out.mkdir(exist_ok=True)
    stock = {s["material"]: s for s in rows(d / "stock.csv")}; need = {}
    for c in rows(d / "cuts.csv"):
        if c["material"] not in stock: sys.exit(f"{c['part']}: no stock.csv row for {c['material']}")
        s = stock[c["material"]]
        if s["kind"] == "board" and (float(c["width"]) != float(s["width"]) or float(c["thickness"]) != float(s["thickness"])):
            sys.exit(f"{c['part']}: section differs from its stock; add a rip cut or other stock")
        if s["kind"] == "sheet" and float(c["thickness"]) != float(s["thickness"]): sys.exit(f"{c['part']}: thickness differs from its stock")
        for k in range(int(c["qty"])):
            extra = float(c.get("extra") or 0)
            need.setdefault(c["material"], []).append((c["part"] + (f" #{k+1}" if int(c["qty"]) > 1 else "") + (f" [{extra:g} too long, cut to fit]" if extra else ""), float(c["length"]) + extra, float(c["width"])))
    text = ["# Cutting plan", "", "Sizes in mm. Cut each board in the order listed. For sheets, follow the numbered cuts: each one runs from edge to edge, and left and bottom are as in the picture. The saw line falls on the far side of each distance."]
    for mat, cuts in need.items():
        s = stock[mat]; trim = float(s.get("trim") or 0); L, W, kerf = float(s["length"]) - 2 * trim, float(s["width"]) - (2 * trim if s["kind"] == "sheet" else 0), float(s["kerf"])
        plan = [[(n, 0, 0, l, W) for n, l in b] for b in boards([c[:2] for c in cuts], L, kerf)] if s["kind"] == "board" else sheets(cuts, L, W, kerf, grain(s))
        assert sum(map(len, plan)) == len(cuts)
        word = s["kind"].capitalize()
        fig, axs = plt.subplots(len(plan), 1, figsize=(11, max(1.3, 11 * W / L + .5) * len(plan)), squeeze=False)
        text += ["", f"## {mat}: buy {len(plan)} of {float(s['length']):g} x {float(s['width']):g} x {float(s['thickness']):g}", ""]
        if trim: text += [f"First trim {trim:g} mm off " + ("the left and the bottom edge, so that both are straight and square. The other two edges are cut later" if s["kind"] == "sheet" else "one end") + f". The plan uses {L:g} x {W:g} of it.", ""]
        for i, (b, ax) in enumerate(zip(plan, axs[:, 0]), 1):
            x = 0; ax.add_patch(plt.Rectangle((0, 0), L, W, fc="#eee", ec="#333"))
            for n, px, py, l, w in b:
                if s["kind"] == "board": px = x; x += l + kerf
                ax.add_patch(plt.Rectangle((px, py), l, w, fc="#e3c08d", ec="#543"))
                ax.text(px + l / 2, py + w / 2, f"{n}\n{l:g} x {w:g}", ha="center", va="center", fontsize=7, clip_on=True, rotation=90 if w > 1.5 * l else 0)
            used = sum(l * w for _, _, _, l, w in b) / (L * W)
            text.append(f"- {word} {i}: " + ", ".join(f"{n} ({size(l, w)})" for n, _, _, l, w in b) + f". {used:.0%} used.")
            if s["kind"] == "sheet": text += [f"    {k}. {step}" for k, step in enumerate(sequence(b, L + trim, W + trim, kerf, names, inch), 1)]
            ax.set(xlim=(-L * .01, L * 1.01), ylim=(-W * .03, W * 1.03)); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"{mat}, {word.lower()} {i}", fontsize=9)
        name = "cut-" + "".join(ch if ch.isalnum() else "-" for ch in mat) + ".png"
        fig.savefig(out / name, dpi=150, bbox_inches="tight", facecolor="white"); plt.close(fig); text += ["", f"![{mat}]({name})"]
    (out / "cutting-plan.md").write_text("\n".join(text) + "\n"); print("\n".join(text))

if __name__ == "__main__": main(sys.argv[1], "inch" in sys.argv[2:])
