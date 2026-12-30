"""Wires in a printed case: one channel for each group that runs together, no crossings, and the length to cut.
routes = {"3": [(x, y, z), ...]}: wire numbers from wires.csv, each from pad to pad along the middle of the wire, in case coordinates."""
import csv, io, math
from itertools import combinations
from pathlib import Path
import build123d as bd
from mech import corners, wire_length

OUTSIDE = {30: 1.1, 28: 1.3, 26: 1.3, 24: 1.4, 22: 1.6, 20: 1.8, 18: 2.3}  # mm over the insulation. Measure yours

def pad(part, pin, center, turn=0, flipped=False):
    """Where a pin of a part from hardware/ is in the case. center = (x, y, z) of the board's middle, at the height of the joint.
    turn = degrees counterclockwise, seen from above. flipped = the board lies on its face, turned over left to right."""
    px, py = part["pads"][part.get("uses", {}).get(pin, pin)][:2]; w, l = part["size"][:2]
    x, y = (px - w / 2) * (-1 if flipped else 1), l / 2 - py; t = math.radians(turn)
    return (center[0] + x * math.cos(t) - y * math.sin(t), center[1] + x * math.sin(t) + y * math.cos(t), center[2])

def _legs(route):
    return [(a, b) for a, b in zip(route, route[1:]) if math.dist(a[:2], b[:2]) > 1e-6]  # a leg straight up has no length on the map

def _meet(a, b, c, d):
    """Where legs a-b and c-d cross, seen from above: the place on each leg, 0 to 1. None if they don't."""
    rx, ry, sx, sy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]; k = rx * sy - ry * sx
    if abs(k) < 1e-9: return None
    t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / k; u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / k
    return (t, u) if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9 else None

def crossings(routes, allow=()):
    """Every place where two wires cross, seen from above. Two wires that end on the same pad don't count there. allow = [("4", "10")] once you have decided on one."""
    out = []
    for m, n in combinations(routes, 2):
        if (m, n) in allow or (n, m) in allow: continue
        ends = [p for p in (routes[m][0], routes[m][-1]) for q in (routes[n][0], routes[n][-1]) if math.dist(p[:2], q[:2]) < .5]; seen = []
        for a, b in _legs(routes[m]):
            for c, d in _legs(routes[n]):
                hit = _meet(a, b, c, d)
                if not hit: continue
                x, y = (a[i] + hit[0] * (b[i] - a[i]) for i in (0, 1))
                if any(math.dist((x, y), p[:2]) < .5 for p in ends + seen): continue
                seen.append((x, y)); out.append(f"wires {m} and {n} cross at x {x:.1f}, y {y:.1f}")
    return out

def squeezed(routes, wire, gap=1.3, rib=.84):
    """Parallel wires that lie on each other, or that are too far apart to share a channel and too close for a rib."""
    lane, near, bad = wire + gap, {}, {}
    for m, n in combinations(routes, 2):
        k = frozenset((m, n))
        for a, b in _legs(routes[m]):
            for c, d in _legs(routes[n]):
                l = math.dist(a[:2], b[:2]); ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l; s = math.dist(c[:2], d[:2])
                if abs(ux * (d[1] - c[1]) - uy * (d[0] - c[0])) > .02 * s: continue
                along = sorted((p[0] - a[0]) * ux + (p[1] - a[1]) * uy for p in (c, d)); far = abs((c[0] - a[0]) * uy - (c[1] - a[1]) * ux)
                if min(along[1], l) - max(along[0], 0) < 2: continue
                near[k] = min(far, near.get(k, far))
                if far < wire - .01 or lane + .01 < far < lane + rib - .01: bad[k] = min(far, bad.get(k, far))
    out = []
    for k, far in bad.items():
        m, n = sorted(k, key=list(routes).index)
        if far > lane and any(near.get(frozenset((m, o)), 99) <= lane and near.get(frozenset((n, o)), 99) <= lane for o in routes if o not in k): continue  # another wire of the group lies between them
        out.append(f"wires {m} and {n} run {far:.2f} mm apart: use {wire:.2f} to {lane:.2f} to share a channel, or {lane + rib:.2f} or more for a channel each")
    return out

def channels(routes, wire, floor, keep=(), gap=1.3, rib=.84, height=None, bend=3):
    """The ribs to add to the base, standing on the inside floor at z = floor. keep = shapes that need the space: the bought parts, posts, screw bosses.
    Wires up to wire + gap apart share one channel, with no ribs between them, so draw a group side by side. 28 AWG on pads 2.54 mm apart is a group."""
    def lanes(width):
        flat = None
        for r in routes.values():
            pts = [p for i, p in enumerate(r) if not i or math.dist(p[:2], r[i - 1][:2]) > 1e-6]
            pts = [bd.Vector(x, y) for x, y, _ in corners([(x, y, 0) for x, y, _ in pts], bend)]
            for a, b in zip(pts, pts[1:]):
                leg = bd.Pos((a + b) / 2) * bd.Rot(0, 0, math.degrees(math.atan2(b.Y - a.Y, b.X - a.X))) * bd.Rectangle((b - a).length, width)
                piece = leg + bd.Pos(b) * bd.Circle(width / 2); flat = piece if flat is None else flat + piece
        return flat
    tall = height or wire + .6
    ribs = bd.Pos(0, 0, floor - .1) * bd.extrude(lanes(wire + gap + 2 * rib) - lanes(wire + gap), tall + .1)
    for k in keep:
        b = k.bounding_box(); ribs -= bd.Pos(b.center().X, b.center().Y, floor + tall / 2) * bd.Box(b.size.X + .6, b.size.Y + .6, tall + 1)
    whole = [s for s in ribs.solids() if s.volume > 3]  # crumbs too small to stick to the plate
    assert whole, "no ribs left: the parts in keep cover every route"
    return bd.Compound(children=whole)

def lengths(project, routes, strip=3, slack=4, bend=3):
    """Writes length_mm into wires.csv, and mechanical/wire-lengths.md to cut from. Stops when a wire has no route.
    slack = spare mm for every wire, or {"3": 15} for the ones that need more, such as the wires of a plug that has to be pulled apart."""
    spare = lambda n: slack.get(n, 4) if isinstance(slack, dict) else slack
    project = Path(project); f = project / "wires.csv"; rows = list(csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig"))))
    loose = [w for w in rows if w["color"] != "bare"]; have = {w["wire"] for w in loose}
    assert have == set(routes), "wires.csv and routes don't match. No route: " + (", ".join(sorted(have - set(routes))) or "none") + ". Not in wires.csv: " + (", ".join(sorted(set(routes) - have)) or "none")
    for w in loose: w["length_mm"] = str(wire_length(routes[w["wire"]], strip, spare(w["wire"]), bend))
    with open(f, "w", newline="", encoding="utf-8") as out:
        t = csv.DictWriter(out, rows[0].keys(), lineterminator="\n"); t.writeheader(); t.writerows(rows)
    lines = ["# Wires to cut", "", f"Lengths are from the model: pad to pad along the channel, {strip} mm to strip at each end, and some spare. Cut and try the longest one before you cut the rest.", "",
             "| Wire | From | To | Spare in it, mm | Cut to, mm |", "|---|---|---|---|---|"] + [f"| {w['wire']} | {w['from']} | {w['to']} | {spare(w['wire'])} | {w['length_mm']} |" for w in loose]
    (project / "mechanical").mkdir(exist_ok=True); (project / "mechanical/wire-lengths.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {w["wire"]: int(w["length_mm"]) for w in loose}
