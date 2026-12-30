"""Helpers for build123d models: check fits and wire routes, export prints, render pictures, make dimensioned drawings."""
from pathlib import Path
import build123d as bd, numpy as np, trimesh
import matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt

def export(shape, name, out, bed=None):
    """STEP always; STL and print checks when bed=(x, y, z) in mm. Model the part in its print orientation."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    bd.export_step(shape, str(out / f"{name}.step"))
    if not bed: return
    bd.export_stl(shape, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.2)
    m = trimesh.load(out / f"{name}.stl"); size = m.extents
    assert m.is_watertight, f"{name}: mesh has holes and will not slice reliably"
    assert len(m.split()) == 1, f"{name}: has {len(m.split())} loose pieces, or a hollow with no way in"
    assert abs(m.volume - shape.volume) < 0.02 * shape.volume, f"{name}: STL volume does not match the model"
    fits = size[2] <= bed[2] and (size[0] <= bed[0] and size[1] <= bed[1] or size[1] <= bed[0] and size[0] <= bed[1])
    assert fits, f"{name}: {size.round(1)} mm does not fit bed {bed}; split it"
    low = m.bounds[0][2]; down = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > low + 0.3)
    print(f"{name}: OK, {size.round(1)} mm, {m.volume/1000:.1f} cm3 solid, unsupported downward area {m.area_faces[down].sum():.0f} mm2")

def overlap(a, b):
    x = a & b
    return sum(s.volume for s in x.solids()) if x else 0

def clash(parts):
    """parts: {name: shape} in assembled position. Returns overlaps, which mean the parts cannot go together."""
    n, bad = list(parts), []
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            v = overlap(parts[a], parts[b])
            if v > 0.5: bad.append(f"{a} and {b} overlap by {v:.0f} mm3")
    return bad

def margins(parts, wants):
    """wants: [(part, part, least gap in mm, most or None)]. Prints every gap, tightest first, and returns the ones outside their limits.
    Give a most of 0.05 where two parts must rest on each other."""
    rows, bad = [], []
    for a, b, least, most in wants:
        gap = -1 if overlap(parts[a], parts[b]) > .05 else parts[a].distance_to(parts[b])
        rows.append((gap - least, f"{a} to {b}: {gap:.2f} mm, wants {least:g}" + (f" to {most:g}" if most is not None else " or more")))
        if gap < least - 1e-3 or most is not None and gap > most + 1e-3: bad.append(rows[-1][1])
    print("\n".join(t for _, t in sorted(rows))); return bad

def mark(part, text, x, y, size=6, depth=.4):
    """Cuts a revision mark such as R3 into whatever is on top at x, y (the floor of an open tray too), so that everyone knows which print they are holding."""
    below = part & (bd.Pos(x, y, 0) * bd.Box(.2, .2, 1e4))
    assert below and below.solids(), f"mark {text}: nothing at {x}, {y}"
    word = bd.Pos(x, y, max(s.bounding_box().max.Z for s in below.solids())) * bd.Text(text, font_size=size, font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
    out = part - bd.extrude(word, -depth)
    assert abs(part.volume - out.volume - word.area * depth) < .05 * word.area * depth, f"mark {text} is not on solid material at {x}, {y}"
    return out

def tube(points, d):
    """A wire or hose of diameter d mm through these (x, y, z) points, to put in clash() and render() like any other part."""
    pts = [bd.Vector(*p) for p in points]; solid = None
    for a, b in zip(pts, pts[1:]):
        if (b - a).length < 1e-6: continue
        rod = bd.Solid.make_cylinder(d / 2, (b - a).length, bd.Plane(origin=a, z_dir=b - a))
        solid = rod if solid is None else solid + rod
    for p in pts[1:-1]: solid += bd.Pos(p) * bd.Sphere(d / 2)
    return solid

def corners(points, bend):
    """The same path with rounded corners, as short straight steps. A corner between short legs gets the radius that fits."""
    pts = [np.array(p, float) for p in points]; out = [pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        u, v = a - p, b - p; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if min(lu, lv) < 1e-6: continue
        u, v = u / lu, v / lv; turn = np.pi - np.arccos(np.clip(u @ v, -1, 1))
        if turn < .02 or turn > 3.1: out.append(p); continue
        t = min(bend * np.tan(turn / 2), lu / 2, lv / 2); r = t / np.tan(turn / 2)
        mid = p + (u + v) / np.linalg.norm(u + v) * r / np.cos(turn / 2); s, e = p + u * t - mid, p + v * t - mid; n = max(2, int(np.ceil(turn / .27)))
        out += [mid + (np.sin((1 - k / n) * turn) * s + np.sin(k / n * turn) * e) / np.sin(turn) for k in range(n + 1)]
    return [tuple(float(c) for c in q) for q in out + [pts[-1]]]

def wire_length(points, strip=3, slack=4, bend=3):
    """What to cut for a wire along these points, in mm: the path with rounded corners, both stripped ends, and a little spare. harness.lengths() does this for every wire."""
    path = corners(points, bend)
    return round(sum(np.linalg.norm(np.subtract(b, a)) for a, b in zip(path, path[1:])) + 2 * strip + slack)

def slide(name, parts, way, far):
    """Can this part really be put in? Moves it from its place out along way=(x, y, z) for far mm and reports the first thing it hits."""
    n = bd.Vector(*way).normalized(); thin = min(parts[name].bounding_box().size); steps = max(2, int(far / max(.25, thin / 8)))  # steps too small to jump past anything
    for k in range(1, steps + 1):
        moved = bd.Pos(n * (far * k / steps)) * parts[name]
        hit = [o for o, s in parts.items() if o != name and overlap(moved, s) > .5]
        if hit: return [f"{name} hits {o} when it is {far * k / steps:.1f} mm from its place" for o in hit]
    return []

def cut(parts, axis, at):
    """The same parts with everything beyond at mm on that axis removed. render() it to see what rests on what inside:
    x with view=(20, 0), z with view=(60, -90). y keeps the far side, so use view=(20, -90)."""
    big = 1e4; box = bd.Box(big, big, big); shift = {"x": (at - big / 2, 0, 0), "y": (0, at + big / 2, 0), "z": (0, 0, at - big / 2)}[axis]
    kept = {n: s & (bd.Pos(*shift) * box) for n, s in parts.items()}
    return {n: s for n, s in kept.items() if s and s.solids()}

def render(parts, path, colors=None, view=(25, -55), px=1100):
    """parts: {name: shape}. Shaded picture of the assembly, or of an exploded one if you move the parts apart."""
    pal = ["#7aa6d8", "#d9b382", "#8fbf8f", "#d88a8a", "#b7a1d6", "#c9c9c9"]
    el, az = np.radians(view); toward = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    right = np.array([-np.sin(az), np.cos(az), 0]); up = np.cross(toward, right); light = toward + .6 * up - .5 * right; light /= np.linalg.norm(light)
    tris, cols, ids = [], [], []
    for i, (n, s) in enumerate(parts.items()):
        v, f = s.tessellate(0.05, 0.2); t = np.array([tuple(p) for p in v])[np.array(f)]
        nr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12
        base = np.array(matplotlib.colors.to_rgb((colors or {}).get(n, pal[i % 6])))
        tris.append(t); ids += [i] * len(t); cols.append(np.clip(base * (.5 + .55 * np.clip(nr @ light, 0, 1))[:, None] + .04, 0, 1))
    t, cols = np.concatenate(tris), np.concatenate(cols)
    q = np.stack([t @ right, -(t @ up), t @ toward], -1); lo, hi = q.min((0, 1)), q.max((0, 1)); k = px / max(hi[0] - lo[0], hi[1] - lo[1])
    q[..., :2] = (q[..., :2] - lo[:2]) * k + 10; Wd, Ht = (((hi - lo)[:2] * k) + 21).astype(int)
    depth, img, who = np.full((Ht, Wd), -1e9), np.ones((Ht, Wd, 3)), np.full((Ht, Wd), -1)
    for (a, b, c), col, i in zip(q, cols, ids):
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)[:2]).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)[:2]).astype(int) + 1
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); D = depth[y0:y1, x0:x1]
        m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z > D); D[m] = z[m]; img[y0:y1, x0:x1][m] = col; who[y0:y1, x0:x1][m] = i
    line = np.zeros((Ht, Wd), bool)  # dark outline where the part or the face direction changes
    for ax in (0, 1): line |= (np.diff(who, axis=ax, prepend=-1) != 0) | (np.abs(np.diff(img, axis=ax, prepend=1.)).sum(-1) > .12)
    for ax in (0, 1):  # and where one face stands in front of another of the same color, such as raised letters
        d = np.diff(np.where(depth < -1e8, 0, depth), axis=ax, prepend=0.); line |= (np.abs(np.diff(d, axis=ax, prepend=0.)) > max(.3, 1.2 / k)) & (who >= 0)
    img[line] *= .45
    ncol = max(1, min(5, Wd // 200)); top = 25 + 20 * -(-len(parts) // ncol); fig = plt.figure(figsize=(Wd / 130, (Ht + top) / 130)); axs = fig.add_axes([0, 0, 1, Ht / (Ht + top)]); axs.imshow(img, interpolation="antialiased"); axs.axis("off")
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", mec="#555", mew=.6, color=(colors or {}).get(n, pal[i % 6]), label=n) for i, n in enumerate(parts)], loc="upper left", ncol=ncol, fontsize=7, frameon=False)
    fig.savefig(path, dpi=150, facecolor="white"); plt.close(fig)

def _inches(mm):
    from cutlist import inches
    return inches(mm)

def drawing(shape, title, path, dims=(), inch=False):
    """Front, top and right views with overall sizes. dims adds features: (view, (x1, y1), (x2, y2), offset, label or None)
    in that view's coordinates: front = x,z  top = x,y  right = y,z. Points must share an x or a y.
    An offset is in mm of the part, below or left when negative. None puts it in the next free row below or left. inch=True adds fractions."""
    fmt = lambda v: f"{v:.1f}" + (f" ({_inches(v)})" if inch else ""); used = {}
    views = {"top": ((0, 0, 1), (0, 1, 0), 0, 1), "front": ((0, -1, 0), (0, 0, 1), 0, 2), "right": ((1, 0, 0), (0, 0, 1), 1, 2)}
    bb = shape.bounding_box(); lo, hi, c = tuple(bb.min), tuple(bb.max), tuple(bb.center())
    X, Y, Z = bb.size; big = max(X + Y, Y + Z); share = lambda a, b: [max(a, .3 * b), max(b, .3 * a)]
    fig, axs = plt.subplots(2, 2, figsize=(9, 12) if Z > 1.3 * X else (12, 9), gridspec_kw=dict(width_ratios=share(X, Y), height_ratios=share(Y, Z), wspace=.25, hspace=.25)); axs[0, 1].axis("off")
    axs[0, 1].text(.02, .9, title, weight="bold", fontsize=14, transform=axs[0, 1].transAxes, va="top")
    axs[0, 1].text(.02, .78, f"Overall {fmt(X)} x {fmt(Y)} x {fmt(Z)} mm\nAll sizes in mm{' (inches)' if inch else ''}. Dashed = hidden edge.\nDo not scale from the page.", transform=axs[0, 1].transAxes, va="top")
    def dim(ax, p, q, off, label):
        vertical = abs(p[0] - q[0]) < 1e-6
        a, b = ((p[0] + off, p[1]), (q[0] + off, q[1])) if vertical else ((p[0], p[1] + off), (q[0], q[1] + off))
        for s, e in ((p, a), (q, b)): ax.plot(*zip(s, e), color="#c33", lw=.5)
        ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color="#c33", lw=.9, shrinkA=0, shrinkB=0))
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ("" if vertical else "\n") + (label or fmt(np.hypot(p[0]-q[0], p[1]-q[1]))) + ("\n" if vertical else ""), color="#c33", fontsize=9, ha="center", va="center", linespacing=1.1,
                rotation=90 if vertical else 0, zorder=5)
    for (name, (d, up, i, j)), ax in zip(views.items(), (axs[0, 0], axs[1, 0], axs[1, 1])):
        far = 10 * max(bb.size); org = tuple(c[k] + d[k] * far for k in range(3))
        vis, hid = shape.project_to_viewport(org, up, c)
        for edges, st in ((hid, dict(color="#999", lw=.7, ls=(0, (4, 3)))), (vis, dict(color="#111", lw=1.4))):
            for e in edges:
                n = 2 if e.geom_type == bd.GeomType.LINE else 40
                pts = [e.position_at(t) for t in np.linspace(0, 1, n)]
                ax.plot([p.X + c[i] for p in pts], [p.Y + c[j] for p in pts], **st)
        gap = .09 * max(hi[i] - lo[i], hi[j] - lo[j]); row = {}
        for v, p, q, off, label in [*dims, (name, (lo[i], lo[j]), (hi[i], lo[j]), None, None), (name, (lo[i], lo[j]), (lo[i], hi[j]), None, None)]:
            if v != name: continue
            if off is None:  # overall sizes come last, so they land outside
                k = int(abs(p[0] - q[0]) > 1e-6); row[k] = row.get(k, 0) + 1; off = (lo[i], lo[j])[k] - row[k] * gap - (p[0], p[1])[k]
            dim(ax, p, q, off, label)
        ax.set_title(name.upper(), fontsize=10); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(path, bbox_inches="tight", dpi=150, facecolor="white"); plt.close(fig)
