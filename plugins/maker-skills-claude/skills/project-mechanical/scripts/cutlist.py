"""Usage: python cutlist.py PROJECT_DIR   Reads cuts.csv and stock.csv, writes a cutting plan. All sizes in mm."""
import csv, sys
from pathlib import Path
import matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt
import rectpack

def rows(p): return list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))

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
    p = rectpack.newPacker(rotation=not grain, pack_algo=rectpack.GuillotineBssfSas)  # guillotine: every cut runs edge to edge
    for i, (n, l, w) in enumerate(cuts):
        if not (l <= L and w <= W or not grain and w <= L and l <= W): sys.exit(f"{n} does not fit the sheet")
        p.add_rect(l + kerf, w + kerf, i)
    p.add_bin(L + kerf, W + kerf, count=len(cuts)); p.pack()
    assert len(p.rect_list()) == len(cuts), "not every piece was placed"
    out = {}
    for b, x, y, w, h, i in p.rect_list(): out.setdefault(b, []).append((cuts[i][0], x, y, w - kerf, h - kerf))
    return list(out.values())

def main(d):
    d = Path(d); out = d / "mechanical"; out.mkdir(exist_ok=True)
    stock = {s["material"]: s for s in rows(d / "stock.csv")}; need = {}
    for c in rows(d / "cuts.csv"):
        if c["material"] not in stock: sys.exit(f"{c['part']}: no stock.csv row for {c['material']}")
        s = stock[c["material"]]
        if s["kind"] == "board" and (float(c["width"]) != float(s["width"]) or float(c["thickness"]) != float(s["thickness"])):
            sys.exit(f"{c['part']}: section differs from its stock; add a rip cut or other stock")
        if s["kind"] == "sheet" and float(c["thickness"]) != float(s["thickness"]): sys.exit(f"{c['part']}: thickness differs from its stock")
        for k in range(int(c["qty"])):
            need.setdefault(c["material"], []).append((c["part"] + (f" #{k+1}" if int(c["qty"]) > 1 else ""), float(c["length"]), float(c["width"])))
    text = ["# Cutting plan", "", "Sizes in mm. Cut in the order listed, longest first."]
    for mat, cuts in need.items():
        s = stock[mat]; L, W, kerf = float(s["length"]), float(s["width"]), float(s["kerf"])
        plan = [[(n, 0, 0, l, W) for n, l in b] for b in boards([c[:2] for c in cuts], L, kerf)] if s["kind"] == "board" else sheets(cuts, L, W, kerf, s["grain"] == "yes")
        assert sum(map(len, plan)) == len(cuts)
        fig, axs = plt.subplots(len(plan), 1, figsize=(11, max(1.3, 11 * W / L + .5) * len(plan)), squeeze=False)
        text += ["", f"## {mat}: buy {len(plan)} of {L:g} x {W:g} x {float(s['thickness']):g}", ""]
        for i, (b, ax) in enumerate(zip(plan, axs[:, 0]), 1):
            x = 0; ax.add_patch(plt.Rectangle((0, 0), L, W, fc="#eee", ec="#333"))
            for n, px, py, l, w in b:
                if s["kind"] == "board": px = x; x += l + kerf
                ax.add_patch(plt.Rectangle((px, py), l, w, fc="#e3c08d", ec="#543"))
                ax.text(px + l / 2, py + w / 2, f"{n}\n{l:g} x {w:g}", ha="center", va="center", fontsize=7, rotation=90 if w > 1.5 * l else 0)
            used = sum(l * w for _, _, _, l, w in b) / (L * W)
            text.append(f"- Piece {i}: " + ", ".join(f"{n} ({l:g} x {w:g})" for n, _, _, l, w in b) + f". {used:.0%} used.")
            ax.set(xlim=(-L * .01, L * 1.01), ylim=(-W * .03, W * 1.03)); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"{mat}, piece {i}", fontsize=9)
        name = "cut-" + "".join(ch if ch.isalnum() else "-" for ch in mat) + ".png"
        fig.savefig(out / name, dpi=150, bbox_inches="tight", facecolor="white"); plt.close(fig); text += ["", f"![{mat}]({name})"]
    (out / "cutting-plan.md").write_text("\n".join(text) + "\n"); print("\n".join(text))

if __name__ == "__main__": main(sys.argv[1])
