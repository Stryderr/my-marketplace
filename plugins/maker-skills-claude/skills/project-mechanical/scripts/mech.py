"""Helpers for build123d models: export and check prints, render pictures, make dimensioned drawings."""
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
    assert len(m.split()) == 1, f"{name}: has {len(m.split())} loose pieces"
    assert abs(m.volume - shape.volume) < 0.02 * shape.volume, f"{name}: STL volume does not match the model"
    fits = size[2] <= bed[2] and (size[0] <= bed[0] and size[1] <= bed[1] or size[1] <= bed[0] and size[0] <= bed[1])
    assert fits, f"{name}: {size.round(1)} mm does not fit bed {bed}; split it"
    low = m.bounds[0][2]; down = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > low + 0.3)
    print(f"{name}: OK, {size.round(1)} mm, {m.volume/1000:.1f} cm3 solid, unsupported downward area {m.area_faces[down].sum():.0f} mm2")

def clash(parts):
    """parts: {name: shape} in assembled position. Returns overlaps, which mean the parts cannot go together."""
    n, bad = list(parts), []
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            x = parts[a] & parts[b]
            v = sum(s.volume for s in x.solids()) if x else 0
            if v > 0.5: bad.append(f"{a} and {b} overlap by {v:.0f} mm3")
    return bad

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
    img[line] *= .45
    fig = plt.figure(figsize=(Wd / 130, Ht / 130 + .5)); axs = fig.add_axes([0, 0, 1, Ht / (Ht + 65)]); axs.imshow(img, interpolation="antialiased"); axs.axis("off")
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=(colors or {}).get(n, pal[i % 6]), label=n) for i, n in enumerate(parts)], loc="upper left", ncol=5, fontsize=7, frameon=False)
    fig.savefig(path, dpi=150, facecolor="white"); plt.close(fig)

def drawing(shape, title, path, dims=()):
    """Front, top and right views with overall sizes. dims adds features: (view, (x1, y1), (x2, y2), offset, label or None)
    in that view's coordinates: front = x,z  top = x,y  right = y,z. Points must share an x or a y."""
    views = {"top": ((0, 0, 1), (0, 1, 0), 0, 1), "front": ((0, -1, 0), (0, 0, 1), 0, 2), "right": ((1, 0, 0), (0, 0, 1), 1, 2)}
    bb = shape.bounding_box(); lo, hi, c = tuple(bb.min), tuple(bb.max), tuple(bb.center())
    fig, axs = plt.subplots(2, 2, figsize=(12, 9)); axs[0, 1].axis("off")
    axs[0, 1].text(.02, .9, title, weight="bold", fontsize=14, transform=axs[0, 1].transAxes, va="top")
    axs[0, 1].text(.02, .78, f"Overall {hi[0]-lo[0]:.1f} x {hi[1]-lo[1]:.1f} x {hi[2]-lo[2]:.1f} mm\nAll sizes in mm. Dashed = hidden edge.\nDo not scale from the page.", transform=axs[0, 1].transAxes, va="top")
    def dim(ax, p, q, off, label):
        vertical = abs(p[0] - q[0]) < 1e-6
        a, b = ((p[0] + off, p[1]), (q[0] + off, q[1])) if vertical else ((p[0], p[1] + off), (q[0], q[1] + off))
        for s, e in ((p, a), (q, b)): ax.plot(*zip(s, e), color="#c33", lw=.5)
        ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color="#c33", lw=.9, shrinkA=0, shrinkB=0))
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, label or f"{np.hypot(p[0]-q[0], p[1]-q[1]):.1f}", color="#c33", fontsize=9, ha="center", va="center",
                rotation=90 if vertical else 0, bbox=dict(fc="white", ec="none", pad=1))
    for (name, (d, up, i, j)), ax in zip(views.items(), (axs[0, 0], axs[1, 0], axs[1, 1])):
        far = 10 * max(bb.size); org = tuple(c[k] + d[k] * far for k in range(3))
        vis, hid = shape.project_to_viewport(org, up, c)
        for edges, st in ((hid, dict(color="#999", lw=.7, ls=(0, (4, 3)))), (vis, dict(color="#111", lw=1.4))):
            for e in edges:
                n = 2 if e.geom_type == bd.GeomType.LINE else 40
                pts = [e.position_at(t) for t in np.linspace(0, 1, n)]
                ax.plot([p.X + c[i] for p in pts], [p.Y + c[j] for p in pts], **st)
        gap = .16 * max(hi[i] - lo[i], hi[j] - lo[j])
        dim(ax, (lo[i], lo[j]), (hi[i], lo[j]), -gap, None); dim(ax, (lo[i], lo[j]), (lo[i], hi[j]), -gap, None)
        for v, p, q, off, label in dims:
            if v == name: dim(ax, p, q, off, label)
        ax.set_title(name.upper(), fontsize=10); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(path, bbox_inches="tight", dpi=150, facecolor="white"); plt.close(fig)
