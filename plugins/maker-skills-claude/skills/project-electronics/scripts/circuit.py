"""Usage: python circuit.py PROJECT_DIR   Checks wires.csv, then draws schematic, wiring and solder diagrams."""
import csv, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import schemdraw, schemdraw.elements as elm

COLORS = {"red": "#d22", "black": "#111", "yellow": "#d9a400", "green": "#2a2", "blue": "#26d", "white": "#aaa",
          "orange": "#f70", "purple": "#93c", "brown": "#852", "gray": "#777", "bare": "#b87333"}

class Groups:
    def __init__(self): self.up = {}
    def find(self, a):
        while self.up.setdefault(a, a) != a: a = self.up[a]
        return a
    def join(self, a, b): self.up[self.find(a)] = self.find(b)

def load(d):
    """A part may keep its own facts in a file, and wires may name a job (U1.SDA) that the part's `uses` maps to a pin (D4)."""
    wires = list(csv.DictReader(open(d / "wires.csv", newline="", encoding="utf-8-sig")))
    c = json.loads((d / "circuit.json").read_text())
    c["parts"] = {r: {**json.loads((d / x["file"]).read_text()), **x} if "file" in x else x for r, x in c["parts"].items()}
    def pin(t):
        r, p = t.split(".", 1); return f"{r}.{c['parts'].get(r, {}).get('uses', {}).get(p, p)}"
    for w in wires: w["from"], w["to"] = pin(w["from"]), pin(w["to"])
    if c.get("board"):
        c["board"]["pins"] = {pin(t): h for t, h in c["board"]["pins"].items()}
        c["board"]["off_board"] = [pin(t) for t in c["board"].get("off_board", [])]
    return wires, c

def write_pins(d, c):
    """pins.h for each sketch, so the code follows the part file. Removed while a part with jobs is still generic."""
    jobs = {j: p for x in c["parts"].values() if not x.get("generic") for j, p in x.get("uses", {}).items() if ("PIN_" + j).isidentifier()}
    for sketch in {f.parent for f in (d / "electronics" / "firmware").glob("*/*.ino")}:
        (sketch / "pins.h").unlink(missing_ok=True)
        if jobs: (sketch / "pins.h").write_text("// Written by circuit.py from the part file. Change it there.\n#pragma once\n" + "".join(f"#define PIN_{j} {p}\n" for j, p in jobs.items()))

def check_wires(wires, c):
    errs, net_of, g = [], {}, Groups()
    pins = {f"{r}.{p}" for r, x in c["parts"].items() for p in x["left"] + x["right"]}
    if len({w["wire"] for w in wires}) != len(wires): errs.append("wire numbers are not unique")
    for w in wires:
        g.join(w["from"], w["to"])
        if w["color"] not in COLORS: errs.append(f"wire {w['wire']}: unknown color {w['color']}")
        for t in (w["from"], w["to"]):
            if t not in pins: errs.append(f"wire {w['wire']}: {t} is not a pin in circuit.json")
            if net_of.setdefault(t, w["net"]) != w["net"]: errs.append(f"SHORT: {t} is on both {net_of[t]} and {w['net']}")
    for r, x in c["parts"].items():
        for grp in x.get("joined", []):  # pins connected inside the part, such as both legs of one button contact
            pins_in = [f"{r}.{p}" for p in grp]; nets = {net_of[t] for t in pins_in if t in net_of}
            errs += [f"{t} in joined is not a pin in circuit.json" for t in pins_in if t not in pins]
            if len(nets) > 1: errs.append(f"SHORT: {r} joins {grp} inside the part, but they are on {sorted(nets)}")
            for t in pins_in:
                g.join(t, pins_in[0])
                if nets: net_of.setdefault(t, min(nets))
    for r, x in c["parts"].items():
        for b, y in c["parts"].items():
            if x.get("charge_ma", 0) > y.get("max_charge_ma", 1e9): errs.append(f"OVERCHARGE: {r} charges at {x['charge_ma']} mA, but {b} allows {y['max_charge_ma']} mA")
    for net in sorted(set(net_of.values())):
        ends = [t for t, n in net_of.items() if n == net]
        if len({g.find(t) for t in ends}) > 1: errs.append(f"OPEN: net {net} is in separate pieces: {ends}")
        if net not in c["net_volts"]: errs.append(f"net {net} has no entry in net_volts")
    for r, x in c["parts"].items():
        for p, vmax in x.get("vmax", {}).items():
            n = net_of.get(f"{r}.{p}")
            if n and c["net_volts"].get(n, 0) > vmax: errs.append(f"OVERVOLTAGE: {r}.{p} allows {vmax} V, net {n} is {c['net_volts'][n]} V")
        for p in x["left"] + x["right"]:
            if f"{r}.{p}" not in net_of and p not in x.get("unused", []) and "uses" not in x: errs.append(f"{r}.{p} is unconnected and not listed as unused")
    return errs, net_of

def check_board(b, net_of, parts):
    errs, g, at = [], Groups(), {}
    for r, x in parts.items():
        for grp in x.get("joined", []):
            holes = [tuple(b["pins"][f"{r}.{p}"]) for p in grp if f"{r}.{p}" in b["pins"]]
            for h in holes[1:]: g.join(h, holes[0])
    for t, h in b["pins"].items():
        h = tuple(h)
        if t not in net_of: errs.append(f"board: {t} is not wired in wires.csv")
        if h in at: errs.append(f"board: {t} and {at[h]} share hole {h}")
        if not (1 <= h[0] <= b["cols"] and 1 <= h[1] <= b["rows"]): errs.append(f"board: {t} is off the board")
        at[h] = t
    for l in b["links"]:
        pts = [tuple(p) for p in l["path"]]
        for p in pts:
            if not (1 <= p[0] <= b["cols"] and 1 <= p[1] <= b["rows"]): errs.append(f"board: link through {p} is off the board")
        if l.get("insulated"): g.join(pts[0], pts[-1]); continue
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 != x2 and y1 != y2: errs.append(f"board: bare link {pts} must run straight along rows and columns"); continue
            for x in range(min(x1, x2), max(x1, x2) + 1):
                for y in range(min(y1, y2), max(y1, y2) + 1): g.join((x, y), (x1, y1))
    missing = set(net_of) - set(b["pins"]) - set(b.get("off_board", []))
    if missing: errs.append(f"board: not placed and not listed in off_board: {sorted(missing)}")
    seen = {}
    for h, t in at.items():
        n, root = net_of.get(t), g.find(h)
        if seen.setdefault(root, n) != n: errs.append(f"board SHORT: {t} ({n}) touches {seen[root]}")
    for n in set(net_of.values()):
        if len({g.find(h) for h, t in at.items() if net_of.get(t) == n}) > 1: errs.append(f"board OPEN: net {n} is not fully joined")
    return errs

def save(fig, path):
    for ext in ("svg", "png"): fig.savefig(path.with_suffix("." + ext), dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)

def draw_schematic(c, net_of, out):
    d = schemdraw.Drawing(show=False); d.config(fontsize=11)
    parts, y = list(c["parts"].items()), 0
    for i in range(0, len(parts), 2):
        height = 0
        for j, (r, x) in enumerate(parts[i:i + 2]):
            px, two = j * 13, x.get("symbol")
            if two:
                e = d.add(getattr(elm, two)().at((px, y - 1)).right().label(f"{r}  {x['name']}", loc="top", ofst=.35))
                ends = [(x["left"][0], e.start, "left"), (x["right"][0], e.end, "right")]
                height = max(height, 3)
            else:
                n = max(len(x["left"]), len(x["right"]))
                ic = elm.Ic(pins=[elm.IcPin(name=p, side=s, anchorname=f"{s}{k}", slot=f"{n-k}/{n}")
                                  for s in ("left", "right") for k, p in enumerate(x[s])], size=(5, n * .9 + .6))
                e = d.add(ic.at((px, y - n * .45 - .3)).anchor("center").right().label(f"{r}  {x['name']}", loc="top"))
                ends = [(p, getattr(e, f"{s}{k}"), s) for s in ("left", "right") for k, p in enumerate(x[s])]
                height = max(height, n * .9 + 1.6)
            for p, pos, side in ends:
                net = net_of.get(f"{r}.{p}")
                if net: d.add(getattr(elm.Line().at(pos).length(.6), side)().label(net, loc=side, color="#1450b4"))
                else: d.add(elm.NoConnect().at(pos))
        y -= height + 1
    d.save(str(out.with_suffix(".svg"))); d.save(str(out.with_suffix(".png")), dpi=170)

def draw_wiring(wires, c, out):
    W, pos, box = 5, {}, {}
    wires = [w for w in wires if w["color"] != "bare"]  # links on the board belong to the solder diagram
    wired = {w[k].split(".", 1)[0] for w in wires for k in ("from", "to")}
    ends = [t for w in wires for t in (w["from"], w["to"])]
    for r, x in c["parts"].items():
        if r not in wired: continue
        (px, py), depth = x["pos"], 0
        for side, sx in (("left", px), ("right", px + W)):
            y = py - .5
            for p in x[side]:
                pos[f"{r}.{p}"] = (sx, y, -1 if side == "left" else 1)
                y -= max(1, .62 * ends.count(f"{r}.{p}"))  # room for every wire on a shared pin
            depth = max(depth, py - y)
        box[r] = (px, py - depth + .1, W, depth + .5)
    fig, ax = plt.subplots(); lanes, used = {}, {}
    for w in wires:
        (x1, y1, s1), (x2, y2, s2) = pos[w["from"]], pos[w["to"]]
        # Wires sharing a pin fan out slightly so each stays visible.
        o1 = used.get(w["from"], 0) * .55; used[w["from"]] = used.get(w["from"], 0) + 1
        o2 = used.get(w["to"], 0) * .55; used[w["to"]] = used.get(w["to"], 0) + 1
        y1, y2, col = y1 - o1, y2 - o2, COLORS.get(w["color"], "#111")
        def lane(x, s):
            k = lanes.get((x, s), 0); lanes[(x, s)] = k + 1
            return x + s * (.9 + .32 * k)
        if s1 != s2 and (x2 - x1) * s1 > 0: m = lane(x1, s1); pts = [(x1, y1), (m, y1), (m, y2), (x2, y2)]
        elif s1 == s2 and x1 == x2: m = lane(x1, s1); pts = [(x1, y1), (m, y1), (m, y2), (x2, y2)]
        else:
            a, b2 = lane(x1, s1), lane(x2, s2)
            low = min(v[1] for v in box.values()) - .8 - .32 * lanes.get("low", 0); lanes["low"] = lanes.get("low", 0) + 1
            pts = [(x1, y1), (a, y1), (a, low), (b2, low), (b2, y2), (x2, y2)]
        for (ax1, ay1), (ax2, ay2) in zip(pts, pts[1:]):
            for r, (bx, by, bw, bh) in box.items():
                if max(ax1, ax2) > bx + .01 and min(ax1, ax2) < bx + bw - .01 and max(ay1, ay2) > by and min(ay1, ay2) < by + bh:
                    print(f"MOVE: wire {w['wire']} runs behind {r} in the wiring diagram; change pos in circuit.json")
        ax.plot(*zip(*pts), color="white", lw=4.5, zorder=2, solid_joinstyle="round")
        ax.plot(*zip(*pts), color=col, lw=2.2, zorder=2.1, solid_joinstyle="round")
        for x, y, s in ((x1, y1, s1), (x2, y2, s2)):
            ax.text(x + s * .42, y, w["wire"], fontsize=6.5, ha="center", va="center", zorder=5, bbox=dict(boxstyle="circle,pad=.15", fc="white", ec=col, lw=1))
    for r, (x, y, bw, h) in box.items():
        ax.add_patch(FancyBboxPatch((x, y), bw, h, boxstyle="round,pad=0,rounding_size=.15", fc="#f4f6f8", ec="#333", lw=1.4, zorder=3))
        ax.text(x + bw / 2, y + h + .15, f"{r}  {c['parts'][r]['name']}", ha="center", va="bottom", weight="bold", fontsize=9, zorder=6)
    for t, (x, y, s) in pos.items(): ax.text(x - s * .15, y, t.split(".", 1)[1], ha="left" if s < 0 else "right", va="center", fontsize=8, zorder=4)
    ax.set_aspect("equal"); ax.axis("off"); ax.autoscale_view()
    fig.set_size_inches(max(7, ax.get_xlim()[1] - ax.get_xlim()[0]) * .5, max(5, ax.get_ylim()[1] - ax.get_ylim()[0]) * .5)
    save(fig, out)

def draw_board(b, net_of, parts_info, out):
    C, R = b["cols"], b["rows"]
    fig, axes = plt.subplots(2, 1, figsize=(max(7, C * .42), max(6, R * .84 + 2)))
    for ax, bottom in zip(axes, (False, True)):
        X = (lambda c: C + 1 - c) if bottom else (lambda c: c)
        ax.set_title("SOLDER SIDE (board flipped left to right)" if bottom else "COMPONENT SIDE (from above)", weight="bold")
        ax.add_patch(FancyBboxPatch((.4, .4), C + .2, R + .2, boxstyle="round,pad=0,rounding_size=.2", fc="#f3e3c3", ec="#875"))
        for x in range(1, C + 1):
            ax.text(X(x), 0, x, ha="center", va="center", fontsize=6)
            for y in range(1, R + 1): ax.add_patch(Circle((X(x), y), .13, fc="white", ec="#b98", lw=.6))
        for y in range(1, R + 1): ax.text(-.1, y, y, ha="center", va="center", fontsize=6)
        parts = {}
        for t, h in b["pins"].items(): parts.setdefault(t.split(".", 1)[0], []).append(h)
        for r, hs in parts.items():
            if parts_info[r].get("wire_holes"): continue
            xs, ys = [X(h[0]) for h in hs], [h[1] for h in hs]
            ax.add_patch(FancyBboxPatch((min(xs) - .4, min(ys) - .4), max(xs) - min(xs) + .8, max(ys) - min(ys) + .8, boxstyle="round,pad=0,rounding_size=.15",
                         fc="none" if bottom else "#cfe0f5", alpha=1 if bottom else .75, ec="#46a", ls=":" if bottom else "-", zorder=2))
            if not bottom: ax.text(sum(xs) / len(xs), min(ys) - .62, r, ha="center", va="center", weight="bold", fontsize=8, zorder=8, color="#124")
        for l in b["links"]:
            if (l.get("side", "bottom") == "bottom") != bottom: continue
            xs, ys = [X(p[0]) for p in l["path"]], [p[1] for p in l["path"]]
            ax.plot(xs, ys, color=COLORS[l.get("color", "bare")], lw=3, zorder=3, alpha=.85, ls="--" if l.get("insulated") else "-")
        for t, h in b["pins"].items():
            ax.add_patch(Circle((X(h[0]), h[1]), .2, fc="#888", ec="#222", zorder=4))
            ax.text(X(h[0]), h[1] + .38, t if bottom or parts_info[t.split(".", 1)[0]].get("wire_holes") else t.split(".", 1)[1], ha="center", va="center", fontsize=5.5, zorder=7)
        ax.set_xlim(-.6, C + 1.1); ax.set_ylim(R + 1.1, -.5); ax.set_aspect("equal"); ax.axis("off")
    save(fig, out)

if __name__ == "__main__":
    d = Path(sys.argv[1]); out = d / "electronics"; out.mkdir(exist_ok=True)
    wires, c = load(d); errs, net_of = check_wires(wires, c)
    if c.get("board"): errs += check_board(c["board"], net_of, c["parts"])
    if errs: sys.exit("NOT DRAWN, fix these first:\n- " + "\n- ".join(errs))
    draw_schematic(c, net_of, out / "schematic"); draw_wiring(wires, c, out / "wiring-diagram")
    if c.get("board"): draw_board(c["board"], net_of, c["parts"], out / "solder-diagram")
    write_pins(d, c); generic = [r for r, x in c["parts"].items() if x.get("generic")]
    if generic: print(f"DRAFT: {', '.join(generic)} not chosen yet, so pins are shown by job and no pins.h is written")
    print(f"OK: {len(wires)} wires, {len(set(net_of.values()))} nets, no shorts or opens. Drawings in {out}")
