"""Pages to print on paper at true size. In model.py: template(shape, title, path). Usage: python sheets.py PROJECT_DIR writes electronics/wires.pdf."""
import csv, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.backends.backend_pdf import PdfPages
W, H, M = 210, 279.4, 12  # fits on both A4 and US Letter
COLORS = {"red": "#d22", "black": "#111", "yellow": "#d9a400", "green": "#2a2", "blue": "#26d", "white": "#ccc", "orange": "#f70", "purple": "#93c", "brown": "#852", "gray": "#777"}

def page(title):
    fig = plt.figure(figsize=(W / 25.4, H / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    ax.text(M, H - M, title, weight="bold", fontsize=13, va="top")
    ax.text(M, H - M - 7, 'Print at 100% ("Actual size"), not "Fit to page". Measure both rulers first: each must be 50 mm.', fontsize=8, va="top")
    for dx, dy in ((1, 0), (0, 1)):  # a printer can stretch one direction only
        ox, oy = (M, 14) if dx else (W - M, 14); ax.plot([ox, ox + 50 * dx], [oy, oy + 50 * dy], "k", lw=.6)
        for k in range(51):
            t = 4 if k % 10 == 0 else 2; ax.plot([ox + k * dx, ox + k * dx - t * dy], [oy + k * dy, oy + k * dy + t * dx], "k", lw=.3)
    ax.text(M + 25, 9, "50 mm", ha="center", fontsize=8); return fig, ax

def template(shape, title, path):
    """The part from above at true size: drill through it, cut round it, or lay the real parts on it before printing."""
    bb = shape.bounding_box(); w, h, c = bb.size.X, bb.size.Y, bb.center()
    assert w <= W - 2 * M - 8 and h <= H - 85, f"{title}: {w:.0f} x {h:.0f} mm needs more than one page"
    fig, ax = page(title); ox, oy = W / 2, (H + 40) / 2
    for e in shape.project_to_viewport((c.X, c.Y, bb.max.Z + 1000), (0, 1, 0), tuple(c))[0]:
        p = [e.position_at(t) for t in np.linspace(0, 1, 2 if e.geom_type.name == "LINE" else 40)]
        ax.plot([q.X + ox for q in p], [q.Y + oy for q in p], "k", lw=.5)
    fig.savefig(path); plt.close(fig)  # never bbox_inches="tight" here: it breaks the scale

def wires(rows, path):
    """Each wire as a bar to cut it against, with a label for each end."""
    with PdfPages(path) as pdf:
        for i in range(0, len(rows), 15):
            fig, ax = page("Wires: cut each one to its bar, fold a label round each end"); y = H - 38
            for w in rows[i:i + 15]:
                L = float(w["length_mm"]); s = min(L, W - 2 * M)
                ax.plot([M, M + s], [y, y], color=COLORS.get(w["color"], "#111"), lw=3, solid_capstyle="butt")
                ax.text(M, y + 2, f"{w['wire']}  {w['net']}  {w['from']} to {w['to']}\n{L:g} mm, {w['color']}, {w['awg']} AWG" + ("" if L == s else " (bar cut short: use a ruler)"), fontsize=7)
                for k, end in enumerate((w["from"], w["to"])):
                    ax.add_patch(plt.Rectangle((128 + k * 33, y + 1.6), 33, 8, fill=False, lw=.4, ec="#777")); ax.text(144.5 + k * 33, y + 5.6, f"{w['wire']}  {w['net']}\n{end}", ha="center", va="center", fontsize=6.5)
                y -= 15
            pdf.savefig(fig); plt.close(fig)

if __name__ == "__main__":
    d = Path(sys.argv[1]); rows = [w for w in csv.DictReader(open(d / "wires.csv", newline="", encoding="utf-8-sig")) if w["color"] != "bare"]
    c = json.loads((d / "circuit.json").read_text())["parts"]; c = {r: {**(json.loads((d / x["file"]).read_text()) if "file" in x else {}), **x} for r, x in c.items()}
    rows = [w for w in rows if not any(c[w[k].split(".", 1)[0]].get(f) for k in ("from", "to") for f in ("polarity", "lead"))]  # a battery lead is flagged with a meter, never cut and labelled by color
    wires(rows, d / "electronics" / "wires.pdf"); print(f"OK: {len(rows)} wires on electronics/wires.pdf. The lengths include stripping, so check them against the real layout. Battery leads are left out: they are flagged with a meter.")
