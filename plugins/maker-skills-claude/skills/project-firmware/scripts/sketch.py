"""Usage: python sketch.py SKETCH_FOLDER   Finds loops that can freeze the device, then writes the sketch as one file to paste."""
import re, sys
from pathlib import Path

LOCAL = re.compile(r'^\s*#\s*include\s*"([^"]+)"', re.M)
WAIT = re.compile(r"\w\s*\(|\bSerial\b|pressed|held|\bdown\b|isDown|anyDown|^\s*(1|true)?\s*$", re.I)  # asks something outside, or never ends
BOUND = re.compile(r"millis\(|micros\(|timeout|deadline|tries|attempt|--|\+\+", re.I)
LEAVES = re.compile(r"\b(break|return|goto)\b|restart\(|deep_sleep_start\(|vTaskDelay")
ENDS = re.compile(r"nextPage|openNextFile|\.next\(|\bnext\w*\(")  # these run out by themselves

def plain(text):
    """Comments and strings blanked out, with every line kept, so that line numbers still match."""
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"', lambda m: re.sub(r"[^\n]", " ", m[0]), text, flags=re.S)

def freezes(name, text):
    """Waits on the outside world with no time limit. A stuck button or a missing cable then hangs the device, awake."""
    raw = text.splitlines(); text, out = plain(text), []
    for m in re.finditer(r"\b(while|for)\s*\(", text):
        i, depth = m.end(), 1
        while i < len(text) and depth: depth += {"(": 1, ")": -1}.get(text[i], 0); i += 1
        test = text[m.end():i - 1]; body = text[i:i + 400].lstrip()
        if body.startswith("{"):
            depth = 0
            for j, ch in enumerate(body):
                depth += {"{": 1, "}": -1}.get(ch, 0)
                if not depth: body = body[:j + 1]; break
        else: body = body.split(";", 1)[0]
        whole = " ".join(test.split())
        if m[1] == "for":
            bits = test.split(";")
            if len(bits) != 3 or bits[2].strip() and bits[1].strip(): continue  # counts something, or goes through a list
            test = bits[1]
        elif text[:m.start()].rstrip().endswith("}") and text[i:].lstrip().startswith(";"):  # do { ... } while (test);
            end = j = len(text[:m.start()].rstrip()) - 1; depth = 0
            while j >= 0:
                depth += {"}": 1, "{": -1}.get(text[j], 0)
                if not depth: break
                j -= 1
            body = text[j:end]
        line = text.count(chr(10), 0, m.start())
        counted = any(re.search(rf"\b{v}\s*(\+\+|--|[-+*/]=)|(\+\+|--)\s*{v}\b", body) for v in re.findall(r"\b([A-Za-z_]\w*)\s*(?:<=?|>=?)", test))  # a counter in the test that the body changes
        if counted or ENDS.search(test) or "bounded:" in raw[line]: continue
        drains = re.fullmatch(r"\s*[\w.]+\.available\(\)(\s*>\s*0)?\s*", test) and "read" in body  # empties a buffer
        if WAIT.search(test) and not BOUND.search(test) and not LEAVES.search(body) and not drains:
            out.append(f"{name}:{line + 1}: {m[1]} ({whole}) can wait forever; add a time limit, or end that line with // bounded: and the reason")
    return out

def one_file(folder):
    folder = Path(folder); main = folder / f"{folder.name}.ino"
    if not main.exists(): sys.exit(f"{main} is missing. Arduino needs the main file to have the folder's name.")
    seen, system, warn = set(), [], []
    def body(path):
        text = path.read_text(encoding="utf-8-sig"); warn.extend(freezes(path.name, text)); out = []
        for line in text.splitlines():
            m = LOCAL.match(line)
            if m and (folder / m[1]).exists():
                if m[1] not in seen: seen.add(m[1]); out += [f"// ---- {m[1]} ----", *body(folder / m[1]), f"// ---- end of {m[1]} ----"]
            elif m and m[1] == "pins.h": sys.exit("pins.h is missing. Run circuit.py first; it isn't written while a part is still generic")
            elif re.match(r"\s*#\s*pragma\s+once", line): pass
            else: out.append(line)
        return out
    lines = body(main)
    for f in sorted(folder.glob("*.ino")):
        if f != main: lines += [f"// ---- {f.name} ----", *body(f)]
    left = [f.name for f in folder.iterdir() if f.suffix in (".cpp", ".c", ".S")]
    if left: sys.exit(f"Can't fold {', '.join(left)} into one file. Move that code into a .h file.")
    return "\n".join(lines) + "\n", warn

if __name__ == "__main__":
    src = Path(sys.argv[1]).resolve(); text, warn = one_file(src)
    if warn: sys.exit("FREEZE, fix these first:\n- " + "\n- ".join(warn))
    out = src.parent / f"{src.name}_one_file"; out.mkdir(exist_ok=True); (out / f"{out.name}.ino").write_text(text, encoding="utf-8")
    print(f"OK: {out / f'{out.name}.ino'}, {text.count(chr(10))} lines. Compile this file, not only the folder.")
