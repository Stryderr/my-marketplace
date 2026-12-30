"""Usage: python circuit.py PROJECT_DIR   Checks wires.csv, then draws the diagrams and writes the meter tests."""
import csv, json, re, sys
from pathlib import Path
import matplotlib; matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import schemdraw, schemdraw.elements as elm

COLORS = {"red": "#d22", "black": "#111", "yellow": "#d9a400", "green": "#2a2", "blue": "#26d", "white": "#aaa",
          "orange": "#f70", "purple": "#93c", "brown": "#852", "gray": "#777", "bare": "#b87333"}

def span(text): return {n for part in text.split() for a, _, b in [part.partition("-")] for n in range(int(a), int(b or a) + 1)}
# GPIO numbers with a second job, from Espressif's hardware guides. Sources are in project-firmware/references/chips.md.
CHIPS = {
    "ESP32": dict(start="0 2 5 12 15", flash="6-11", usb="", serial="1 3", wake="0 2 4 12-15 25-27 32-39", nopull="34-39", psram="16 17"),
    "ESP32-S2": dict(start="0 45 46", flash="26-32", usb="19 20", serial="43 44", wake="0-21", nopull="46"),
    "ESP32-S3": dict(start="0 3 45 46", flash="26-32", usb="19 20", serial="43 44", wake="0-21", nopull="", psram="33-37"),
    "ESP32-C3": dict(start="2 8 9", flash="11-17", usb="18 19", serial="20 21", wake="0-5", nopull=""),
    "RP2040": dict(start="", flash="", usb="", serial="", wake="0-29", nopull=""),
    "ESP32-C6": dict(start="4 5 8 9 15", flash="24-30", usb="12 13", serial="16 17", wake="0-7", nopull="")}
WHY = {"start": "sets how the chip starts, so a part on it can stop it starting", "flash": "belongs to the chip's own memory", "usb": "carries USB", "psram": "belongs to extra memory on many modules; check yours", "serial": "is the serial port"}

POWER = re.compile(r"\+?\d+(\.\d+)?V|AGND|RUN|ADC_VREF|3V3|3\.3|V(IN|CC|DD|BUS|BAT|SYS|OUT|M|\+)|GND|G$|EN$|RST|RESET|BAT|B[+-]|OUT[+-]|IN[+-]|\+|-$", re.I)  # printed names of pins that carry power or reset

SUPPLY = re.compile(r"\+?\d+(\.\d+)?V\d*|\+?3V3|3\.3|V(IN|CC|DD|BUS|BAT|SYS|M|\+)\d*|BAT\+?|B\+", re.I)  # printed names of pins that take or give power

def gpio(x, p):
    """The GPIO number of a printed label. gpio in the part file maps labels such as D4."""
    return x.get("gpio", {}).get(p, int(m[1]) if (m := re.fullmatch(r"(?:GPIO|IO|GP|G)?(\d+)", p)) else None)

def check_chip(r, x, net_of, buttons=()):
    """Refuses a pin with a second job, and a wake-up button on a pin that can't wake the chip. okay lists pins that were checked by hand."""
    if "chip" not in x: return []
    if x["chip"] not in CHIPS: return [f"{r}: no pin table for chip {x['chip']}. Known: {', '.join(CHIPS)}. Look its pins up and leave chip out"]
    chip, errs = CHIPS[x["chip"]], []; number = lambda p: gpio(x, p)
    for p in x["left"] + x["right"]:
        n = number(p)
        if f"{r}.{p}" not in net_of or p in x.get("okay", []): continue
        if n is None:
            if p not in x.get("gpio", {}) and not POWER.match(p): errs.append(f"PIN: {r}.{p} can't be checked, because its GPIO number isn't known. Add it to gpio, or put it there as null if it isn't one")
            continue
        if n in span(chip["nopull"]) and net_of[f"{r}.{p}"] in buttons: errs.append(f"PIN: {r}.{p} (GPIO{n}) has no pull-up inside, so a button on it reads at random. Move it, or add a 10k resistor to 3V3 and list the pin in okay")
        errs += [f"PIN: {r}.{p} (GPIO{n}) {why}. Move it, or list it in okay with the reason in notes.md" for k, why in WHY.items() if n in span(chip.get(k, ""))]
    for job in x.get("wakes", []):
        n = number(x.get("uses", {}).get(job, job))
        if n not in span(chip["wake"]): errs.append(f"PIN: {r} {job} can't wake an {x['chip']} from deep sleep on GPIO{n}. Use one of {chip['wake']}")
    return errs

def is_battery(x):
    """Broad on purpose: a battery that isn't recognised gets no polarity test. "battery": false in the part says otherwise."""
    if "battery" in x: return x["battery"]
    name = x.get("name", "")
    if x.get("polarity") or x.get("symbol") == "Battery" or "max_charge_ma" in x: return True
    if x.get("chip") or x.get("lead") or x.get("contacts") or x.get("symbol") or "charge_ma" in x or re.search(r"charg|switch|divider|gauge|monitor|protection|board", name, re.I): return False
    return bool(re.search(r"batter|li-?po|li-?ion|18650|\bcell\b|\bA{2,3}\b|\d ?x ?A{2,3}|CR\d{4}|9 ?V block|power ?bank", name, re.I))

def reach(c, net_of):
    """Nets that a battery's plus gets to through wires, leads and switches."""
    out = set()
    for r, x in c["parts"].items():
        todo = [net_of.get(f"{r}.{x['polarity'].get('plus')}")] if x.get("polarity") else []
        while todo:
            if (n := todo.pop()) is None or n in out or c["net_volts"].get(n) == 0: continue
            out.add(n); todo += [net_of.get(f"{q}.{e}") for q, y in c["parts"].items() for pair in y.get("contacts", []) if n in [net_of.get(f"{q}.{e}") for e in pair] for e in pair]
    return out

def check_power(c, net_of):
    """power says what each supply net must read on each way of powering the build, because that can't be guessed from a drawing."""
    errs, power, volts = [], c.get("power", {}), c["net_volts"]
    packs = {r: x for r, x in c["parts"].items() if x.get("polarity") and not x.get("lead")}
    zero = {n for n in net_of.values() if volts.get(n) == 0}
    if len(zero) > 1 and c.get("ground") not in zero: errs.append(f"ground: say which of {sorted(zero)} is the ground of the controller, not the battery's minus")
    listed = {n for rails in power.values() for n in rails} | set(c.get("not_supply", []))
    named = {net_of[t] for t in net_of if SUPPLY.fullmatch(t.split(".", 1)[1])} | {net_of.get(f"{r}.{x['polarity'].get('plus')}") for r, x in packs.items()} - {None}
    lost = sorted(n for n in named - listed - zero if n)
    if lost: errs.append(f"power: say what {', '.join(lost)} must read, such as \"power\": {{\"usb\": {{\"3V3\": [3.1, 3.5]}}, \"battery\": {{\"3V3\": [3.1, 3.5]}}}}, or list it in not_supply")
    errs += [f"power: {n} is not a net" for n in sorted(listed - set(net_of.values()))]
    errs += [f"power {src}: {n} needs [low, high]" for src, rails in power.items() for n, v in rails.items() if not (isinstance(v, list) and len(v) == 2 and v[0] < v[1])]
    if packs and "battery" not in power: errs.append("power: there is a battery, so add what each supply net must read on it")
    for r, x in packs.items():
        for q, y in packs.items():
            if q > r and any(net_of.get(f"{r}.{x['polarity'].get(j)}") == net_of.get(f"{q}.{y['polarity'].get(k)}") is not None for j, k in (("plus", "minus"), ("minus", "plus"))):
                errs.append(f"{r} and {q} are in series. Describe them as one battery with the total volts, and say in the instructions how the link between them is made")
    return errs

class Groups:
    def __init__(self): self.up = {}
    def find(self, a):
        while self.up.setdefault(a, a) != a: a = self.up[a]
        return a
    def join(self, a, b): self.up[self.find(a)] = self.find(b)

def load(d):
    """A part may keep its own facts in a file, and wires may name a job (U1.SDA) that the part's `uses` maps to a pin (D4)."""
    wires = list(csv.DictReader((d / "wires.csv").read_text(encoding="utf-8-sig").splitlines()))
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
    jobs = {j: p for x in c["parts"].values() if not x.get("generic") for j, q in x.get("uses", {}).items() if ("PIN_" + j).isidentifier() and (p := gpio(x, q) if gpio(x, q) is not None else q if q.isidentifier() and not POWER.match(q) else None) is not None}
    for sketch in {f.parent for f in (d / "electronics" / "firmware").glob("*/*.ino")}:
        if sketch.name.endswith("_one_file"):  # the file that people paste must not lag behind the wiring
            old = dict(re.findall(r"#define PIN_(\w+) (\w+)", "".join(f.read_text(encoding="utf-8") for f in sketch.glob("*.ino"))))
            if any(str(jobs.get(j)) != p for j, p in old.items()): print(f"STALE: the pins in {sketch.name} are old. Run sketch.py again")
            continue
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
    charger = any(x.get("charge_ma") for x in c["parts"].values())
    buttons = {net_of.get(f"{r}.{p}") for r, x in c["parts"].items() for pair in x.get("contacts", []) for p in pair} - {None}
    for r, x in c["parts"].items():
        if charger and is_battery(x) and "max_charge_ma" not in x and x.get("rechargeable", True): errs.append(f"{r}: a part here charges batteries, so give max_charge_ma from this battery's datasheet, or \"rechargeable\": false")
        for a, b in x.get("contacts", []):  # a button or switch: these two pins join only while it is pressed or on
            if f"{r}.{a}" not in pins or f"{r}.{b}" not in pins: errs.append(f"{r}: contacts names a pin that is not in circuit.json"); continue
            na, nb = net_of.get(f"{r}.{a}"), net_of.get(f"{r}.{b}")
            if na and na == nb: errs.append(f"STUCK: {r} always reads as pressed, because {a} and {b} are both on {na}")
        if is_battery(x) and not x.get("polarity"): errs.append(f"{r} is a battery, so give its polarity: {{\"plus\": pin, \"minus\": pin, \"volts\": [low, high]}}. If it isn't one, give it \"battery\": false")
        for k in ("plus", "minus"):
            if x.get("polarity") and f"{r}.{x['polarity'].get(k)}" not in pins: errs.append(f"{r}: polarity {k} is not a pin of this part")
        errs += check_chip(r, x, net_of, buttons)
        pads = x.get("pads", {})
        errs += [f"{r}.{p} is wired, but pads doesn't say where it is on the real part" for p in x["left"] + x["right"] if pads and p not in pads and f"{r}.{p}" in net_of]
        errs += [f"{r}: pad {p} is outside the part's size, or its side is not front or back" for p, (px, py, side) in pads.items()
                 if not (0 <= px <= x["size"][0] and 0 <= py <= x["size"][1] and side in ("front", "back"))]
    for net in sorted(set(net_of.values())):
        ends = [t for t, n in net_of.items() if n == net]
        if len({g.find(t) for t in ends}) > 1: errs.append(f"OPEN: net {net} is in separate pieces: {ends}")
        if net not in c["net_volts"]: errs.append(f"net {net} has no entry in net_volts")
    errs += check_power(c, net_of); fed = reach(c, net_of)
    for r, x in c["parts"].items():  # a board with its own USB socket feeds its 5V pin, which then feeds whatever is wired to it
        for p, v in x.get("drives", {p: 5 for p in x["left"] + x["right"] if x.get("chip") and re.fullmatch(r"\+?5V\d*|VIN|VBUS\d*|VUSB|USB", p, re.I)}).items():
            n = net_of.get(f"{r}.{p}")
            if n and (n in fed or c["net_volts"].get(n, 0) < v * .95): errs.append(f"BACKFEED: {r}'s own USB socket puts {v} V on {r}.{p}, and net {n} is {'joined to a battery' if n in fed else 'only ' + str(c['net_volts'].get(n)) + ' V'}. A battery there would be charged with no control. Put a Schottky diode in the wire to that pin, or use the board's battery pads. If its page shows that this pin is protected, give the part \"drives\": {{}}")
        for p, vmax in x.get("vmax", {}).items():
            n = net_of.get(f"{r}.{p}")
            if n and c["net_volts"].get(n, 0) > vmax: errs.append(f"OVERVOLTAGE: {r}.{p} allows {vmax} V, net {n} is {c['net_volts'][n]} V")
        for p in x["left"] + x["right"]:
            if f"{r}.{p}" not in net_of and p not in x.get("unused", []) and ("uses" not in x or p in x["uses"].values()): errs.append(f"{r}.{p} is unconnected and not listed as unused")
    return errs, net_of

def check_board(b, net_of, parts):
    errs, g, at = [], Groups(), {}
    idle = {f"{r}.{p}" for r, x in parts.items() for p in x["left"] + x["right"] if f"{r}.{p}" not in net_of}
    on = {t.split(".", 1)[0] for t in b["pins"]}  # an empty pin still has a hole, and a link that touches it can kill the chip
    lost = sorted(t for t in idle if t.split(".", 1)[0] in on and t not in b["pins"] and t not in b.get("off_board", []))
    if lost: errs.append(f"board: {', '.join(lost)} has no hole. List unused pins in pins too, so that no link can touch one unseen, or in off_board")
    net_of = {**{t: f"nothing, {t} is unused" for t in idle}, **net_of}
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
    away = {f"{r}.{p}" for r, x in parts.items() for g2 in x.get("joined", []) if any(f"{r}.{p}" in b.get("off_board", []) for p in g2) for p in g2}
    missing = set(net_of) - away - idle - set(b["pins"]) - set(b.get("off_board", []))
    if missing: errs.append(f"board: not placed and not listed in off_board: {sorted(missing)}")
    seen = {}
    for h, t in at.items():
        n, root = net_of.get(t), g.find(h)
        if seen.setdefault(root, n) != n: errs.append(f"board SHORT: {t} ({n}) touches {seen[root]}")
    for n in set(net_of.values()):
        if len({g.find(h) for h, t in at.items() if net_of.get(t) == n}) > 1: errs.append(f"board OPEN: net {n} is not fully joined")
    return errs

def plug_notes(wires, c):
    """Wires that need an iron at both ends to replace, and plugs that fit into each other's sockets."""
    part = lambda t: t.split(".", 1)[0]; on = (c.get("board") or {}).get("pins", {})
    hard = [w["wire"] for w in wires if w["color"] != "bare" and not (w["from"] in on and w["to"] in on) and not any(c["parts"][part(w[k])].get(f) for k in ("from", "to") for f in ("plug", "lead"))]
    kinds = {}
    for r, x in c["parts"].items():
        if x.get("plug"): kinds.setdefault(x["plug"], []).append(r)
    return ([f"SOLDERED AT BOTH ENDS: wires {', '.join(hard)}. Put a plug in between, or say in notes.md why there is no room"] if hard else []) + \
           [f"SAME PLUG: {' and '.join(rs)} are both {k}, so they can be swapped. Use another number of pins, or prove that a swap does no harm" for k, rs in kinds.items() if len(rs) > 1]

def hole(b, h):
    """A hole by the names printed on the real board when circuit.json gives them, else column and row numbers."""
    if b.get("col_names") and b.get("row_names"): return f"{b['col_names'][h[0] - 1]}{b['row_names'][h[1] - 1]}"
    return f"column {h[0]}, row {h[1]}"

def write_tests(wires, c, net_of, path):
    """Meter tests in the order they are done. Each row has the reading that lets the builder go on, and a space for theirs."""
    b, parts = c.get("board"), c["parts"]
    live = lambda t: bool(parts[t.split(".", 1)[0]].get("polarity") or parts[t.split(".", 1)[0]].get("lead"))  # never beep a battery or its lead
    out = ["# Meter tests", "", "Written by circuit.py from the wiring list. Do them in this order, and stop at the first reading that is wrong."]
    def table(title, intro, rows, head="| Red probe | Black probe | Must read | Yours |"):
        if rows: out.extend(["", f"## {title}", "", intro, "", head, "|" + "---|" * (head.count("|") - 1)] + rows)
    pressed = []
    for r, x in parts.items():
        for p, q in x.get("contacts", []):
            if f"{r}.{p}" in net_of and f"{r}.{q}" in net_of: pressed.append(f"| {r}.{p} | {r}.{q} | silent, and beeps only while {r} is pressed or on | |")
    table("Buttons and switches, before soldering them", "Beep mode, the loose part in your hand. This shows which legs belong together.", pressed)
    if b:
        spots = {}
        inside = {f"{r}.{p}" for r, x in parts.items() for grp in x.get("joined", []) for p in grp if f"{r}.{p}" not in {t for w in wires for t in (w["from"], w["to"])}}
        for t, h in sorted(b["pins"].items(), key=lambda i: not parts[i[0].split(".", 1)[0]].get("wire_holes")):  # start each net at the hole its wire goes to
            if t in net_of and t not in inside: spots.setdefault(net_of[t], []).append(f"{t} ({hole(b, h)})")
        nets = sorted(spots)
        table("Board: these must beep", "Beep mode, nothing connected, parts soldered on.", [f"| {spots[n][0]} | {s} | beep | |" for n in nets for s in spots[n][1:]])
        table("Board: these must stay silent", "Same setup, no button pressed.", [f"| {spots[m][0]} | {spots[n][0]} | silent | |" for i, m in enumerate(nets) for n in nets[i + 1:]])
    table("Wires: these must beep", "Beep mode, battery and USB unplugged. Touch the pad with that name, not the wire. Silent means that one end is on the wrong pad.",
          [f"| {w['from']} | {w['to']} | beep (wire {w['wire']}) | |" for w in wires if w["color"] != "bare" and not any(live(t) for t in (w["from"], w["to"]))])
    volts, power = c["net_volts"], c.get("power", {}); zero = [n for n in dict.fromkeys(net_of.values()) if volts.get(n) == 0]
    packs = {r: x for r, x in parts.items() if x.get("polarity") and not x.get("lead")}; gnd = c.get("ground") or (zero or [None])[0]
    def ends(n):  # the two easiest places to touch: a labelled pad on a module comes first
        t = sorted((t for t, m in net_of.items() if m == n and not live(t)), key=lambda t: -len(parts[t.split(".", 1)[0]]["left"] + parts[t.split(".", 1)[0]]["right"]))
        return " or ".join(t[:2])
    own = {net_of.get(f"{r}.{x['polarity']['plus']}"): net_of.get(f"{r}.{x['polarity']['minus']}") for r, x in packs.items()}  # a protection chip can keep battery minus apart from ground
    def first(src): return [f"| {ends(n)} | {ends(own[n]) if ends(own.get(n)) else ends(gnd)} | {lo:g} to {hi:g} V | |" for n, (lo, hi) in power[src].items() if ends(n)]
    rails = list(dict.fromkeys(n for src in power.values() for n in src))
    if gnd: table("Before any power", "Beep mode, " + ("battery and USB unplugged" if packs else "nothing plugged in") + ". A short chirp that stops is fine. A steady beep is a short: find it first.",
                  [f"| {ends(n)} | {ends(g)} | no steady beep | |" for n in rails if ends(n) for g in dict.fromkeys((gnd, own.get(n) or gnd)) if ends(g)])
    for src in power:
        if src != "battery": table(f"First power on {'USB' if src.lower() == 'usb' else src}" + (", with no battery" if packs else ""), ("Battery still not connected. " if packs else "") + f"Plug in the {'USB cable' if src.lower() == 'usb' else src}. Volts mode, black probe on ground.", first(src))
    for r, x in packs.items():
        pol = x["polarity"]; lo, hi = pol["volts"]; far = {}
        for k in ("plus", "minus"):  # follow the wires through a loose lead to the first real part
            seen, todo, far[k] = set(), [f"{r}.{pol[k]}"], []
            while todo:
                t = todo.pop(); seen.add(t)
                for w in wires:
                    if t in (w["from"], w["to"]) and (e := w["to"] if w["from"] == t else w["from"]) not in seen: (todo if live(e) else far[k]).append(e)
        if x.get("holder"):
            out += ["", f"## Find plus on {r}, before soldering it", "", "Do this for each unit, even when the holder has marks or colors.", "",
                    f"1. Solder nothing yet. Put the cells in the loose holder ({x['name']}) and keep its two ends apart.",
                    "2. Meter on DC volts, red on one end and black on the other. **No minus sign:** the end on the red probe is plus. **Minus sign:** the other end is plus. Mark the plus end now.",
                    f"3. Read once more, with red on the marked end. **HOLD:** must read {lo:g} to {hi:g} V. A minus sign means that the mark is on the wrong end. Start again at step 1.",
                    f"4. Take the cells out. Only then solder the marked end to {' and '.join(far['plus']) or 'plus'} and the other end to {' and '.join(far['minus']) or 'minus'}. Leave the cells out until the next test."]
            continue
        plus, minus = " and ".join(far["plus"]) or "plus", " and ".join(far["minus"]) or "minus"
        out += ["", f"## Find plus on {r}, before soldering its wires", "", "Wire colors don't count here. Plugs, sockets and ready-made leads are sold both ways round, and one reversed connection can kill the board. Building several? Do this again for each one.", "",
                f"1. USB unplugged. Solder nothing to {plus} yet. Tape the bare ends of the battery's lead apart, then plug it onto {r} ({x['name']}).",
                f"2. Meter on DC volts. Touch red to one end and black to the other. It must read {lo:g} to {hi:g} V either way round, with or without a minus sign.",
                "3. **No minus sign:** the wire on the red probe is plus. **Minus sign:** the wire on the black probe is plus. Put a tape flag marked + on the plus wire now.",
                f"4. Unplug {r}. Solder only the wire **without** a flag, to {minus}, whatever its color.",
                f"5. Sign test, USB still unplugged. Clip a 1 kohm resistor between the flagged wire and {far['plus'][0] if far['plus'] else 'plus'}, and plug {r} in. Read with red on {far['plus'][0] if far['plus'] else 'plus'} and black on {far['minus'][0] if far['minus'] else 'minus'}. The resistor keeps the current too small to do harm, and the reading may be low. **HOLD:** must read 0.1 to {hi:g} V. A minus sign means that it is reversed, and almost 0 means that a clip isn't touching. Unplug it and start again at step 1.",
                f"6. Unplug {r}, take the resistor out, and solder the flagged wire to {plus}."]
    if packs and "battery" in power: table("First power on battery", "USB unplugged, battery in, switch on. Volts mode, black probe on ground.", first("battery"))
    path.write_text("\n".join(out) + "\n")

def draw_pads(r, x, wires, parts, out):
    """The real part, front and back, with each pad where it really is. The back is drawn as seen after turning it over left to right."""
    W, H = x["size"][:2]; sides = [s for s in ("front", "back") if any(p[2] == s for p in x["pads"].values())]
    k = 4.6 / max(W, H); fig, axes = plt.subplots(1, len(sides), figsize=(len(sides) * (W * k + 3.4), H * k + 1.4), squeeze=False)
    for ax, side in zip(axes[0], sides):
        X = (lambda v: W - v) if side == "back" else (lambda v: v)
        ax.set_title(f"{r} {x['name']}\n" + ("BACK (turned over left to right)" if side == "back" else "FRONT"), weight="bold", fontsize=10)
        ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle=f"round,pad=0,rounding_size={W * .04}", fc="#2b3a4d", ec="#111"))
        for m in x.get("marks", []):  # things to line up by, such as the USB socket: [text, x, y, width, height, side]
            if m[5] not in (side, "both"): continue
            x0 = X(m[1]) - (m[3] if side == "back" else 0)
            ax.add_patch(plt.Rectangle((x0, m[2]), m[3], m[4], fc="#b8bec6", ec="#111", zorder=2)); ax.text(x0 + m[3] / 2, m[2] + m[4] / 2, m[0], ha="center", va="center", fontsize=7, zorder=3)
        here = {p: v for p, v in x["pads"].items() if v[2] == side}; row = {}; gap = .2 / k  # one line of text, in mm of the part
        for is_left in (True, False):  # labels keep their distance, also for a row of pads along a short edge
            mine = sorted((p for p, v in here.items() if (X(v[0]) < W / 2) == is_left), key=lambda p: (round(here[p][1]), X(here[p][0]) if is_left else -X(here[p][0]))); ys = []
            for p in mine: ys.append(max(here[p][1], ys[-1] + gap) if ys else here[p][1])
            over = max(0, ys[-1] - H * 1.02) if ys else 0
            row.update({p: y - over for p, y in zip(mine, ys)})
        for p, (px, py, s) in here.items():
            t = f"{r}.{p}"; ws = [w for w in wires if t in (w["from"], w["to"])]; col = "#667" if not ws else "#a0a" if any(parts[e.split(".", 1)[0]].get("polarity") for w in ws for e in (w["from"], w["to"])) else COLORS.get(ws[0]["color"], "#111")
            ax.add_patch(Circle((X(px), py), W * .035, fc="#d8b45a", ec=col, lw=2.5 if ws else .6, zorder=4))
            job = [j for j, q in x.get("uses", {}).items() if q == p and j != p]
            flags = [w["to"] if w["from"] == t else w["from"] for w in ws]  # a battery wire is named by its flag, because its color proves nothing
            flags = [("flagged +" if e.split(".", 1)[1] == q["plus"] else "not flagged") for e in flags if (q := parts[e.split(".", 1)[0]].get("polarity"))]
            left = X(px) < W / 2; label = p + (f" = {', '.join(job)}" if job else "") + (f"  (wire {', '.join(w['wire'] for w in ws)}{', ' + flags[0] if flags else ''})" if ws else "")
            ax.annotate(label, (X(px), py), (-W * .08 if left else W * 1.08, row[p]), ha="right" if left else "left", va="center", fontsize=8 if ws else 6.5,
                        weight="bold" if ws else "normal", color="#111" if ws else "#888", arrowprops=dict(arrowstyle="-", color=col, lw=1.2 if ws else .4), zorder=5)
        ax.set_xlim(-W * .75, W * 1.75); ax.set_ylim(H * 1.03, -H * .03); ax.set_aspect("equal"); ax.axis("off")
    save(fig, out)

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
    fig, ax = plt.subplots(); lanes, used, drawn = {}, {}, []
    for w in wires:
        (x1, y1, s1), (x2, y2, s2) = pos[w["from"]], pos[w["to"]]
        # Wires sharing a pin fan out slightly so each stays visible.
        o1 = used.get(w["from"], 0) * .55; used[w["from"]] = used.get(w["from"], 0) + 1
        o2 = used.get(w["to"], 0) * .55; used[w["to"]] = used.get(w["to"], 0) + 1
        y1, y2, col = y1 - o1, y2 - o2, COLORS.get(w["color"], "#111")
        if any(c["parts"][t.split(".", 1)[0]].get("polarity") for t in (w["from"], w["to"])): col = "#a0a"  # not red and black: a battery lead's colors prove nothing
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
            for i, lo, hi, n in drawn:
                a = (ax1, ax2, ay1, ay2)
                if abs(a[2 * i] - lo[i]) < .05 and abs(a[2 * i + 1] - lo[i]) < .05 and abs(lo[i] - hi[i]) < .05 and min(max(a[2 - 2 * i:4 - 2 * i]), hi[1 - i]) - max(min(a[2 - 2 * i:4 - 2 * i]), lo[1 - i]) > .3:
                    print(f"MOVE: wires {n} and {w['wire']} lie on top of each other in the wiring diagram; change pos a little in circuit.json")
            for r, (bx, by, bw, bh) in box.items():
                if max(ax1, ax2) > bx + .01 and min(ax1, ax2) < bx + bw - .01 and max(ay1, ay2) > by and min(ay1, ay2) < by + bh:
                    print(f"MOVE: wire {w['wire']} runs behind {r} in the wiring diagram; change pos in circuit.json")
        drawn += [(i, (min(p[0], q[0]), min(p[1], q[1])), (max(p[0], q[0]), max(p[1], q[1])), w["wire"]) for p, q in zip(pts, pts[1:]) for i in (0, 1)]
        ax.plot(*zip(*pts), color="white", lw=4.5, zorder=2, solid_joinstyle="round")
        ax.plot(*zip(*pts), color=col, lw=2.2, zorder=2.1, solid_joinstyle="round")
        for x, y, s in ((x1, y1, s1), (x2, y2, s2)):
            ax.text(x + s * .42, y, w["wire"], fontsize=6.5, ha="center", va="center", zorder=5, bbox=dict(boxstyle="circle,pad=.15", fc="white", ec=col, lw=1))
    for r, (x, y, bw, h) in box.items():
        ax.add_patch(FancyBboxPatch((x, y), bw, h, boxstyle="round,pad=0,rounding_size=.15", fc="#f4f6f8", ec="#333", lw=1.4, zorder=3))
        ax.text(x + bw / 2, y + h + .15, f"{r}  {c['parts'][r]['name']}", ha="center", va="bottom", weight="bold", fontsize=9, zorder=6)
        if c["parts"][r].get("polarity"): ax.text(x + bw / 2, y - .12, "find + with a meter, not by color", ha="center", va="top", fontsize=7, color="#b00", zorder=6)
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
            ax.text(X(x), 0, b["col_names"][x - 1] if b.get("col_names") else x, ha="center", va="center", fontsize=6)
            for y in range(1, R + 1): ax.add_patch(Circle((X(x), y), .13, fc="white", ec="#b98", lw=.6))
        for y in range(1, R + 1): ax.text(-.1, y, b["row_names"][y - 1] if b.get("row_names") else y, ha="center", va="center", fontsize=6)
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
            if l.get("insulated"): ax.plot([xs[0], xs[-1]], [ys[0], ys[-1]], "o", color=COLORS[l.get("color", "bare")], ms=6, zorder=3.5)  # where its two ends are soldered
        for t, h in b["pins"].items():
            ax.add_patch(Circle((X(h[0]), h[1]), .2, fc="#888" if t in net_of else "white", ec="#222", zorder=4))  # hollow = a pin that stays unused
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
    for r, x in c["parts"].items():
        if x.get("pads"): draw_pads(r, x, wires, c["parts"], out / f"pads-{r}")
    write_tests(wires, c, net_of, out / "meter-tests.md")
    write_pins(d, c); generic = [r for r, x in c["parts"].items() if x.get("generic")]
    if generic: print(f"DRAFT: {', '.join(generic)} not chosen yet, so pins are shown by job and no pins.h is written")
    for note in plug_notes(wires, c): print(note)
    print(f"OK: {len(wires)} wires, {len(set(net_of.values()))} nets, no shorts or opens. Drawings in {out}")
