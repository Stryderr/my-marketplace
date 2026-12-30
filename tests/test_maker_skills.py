"""Runs the maker skill scripts on a small sample project, then plants faults that they must catch. Most of the faults come from a real build."""
import contextlib, copy, importlib.util, io, json, random, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins/maker-skills-claude/skills"
SAMPLE = ROOT / "tests/fixtures/maker-sample"
for s in ("electronics", "mechanical", "firmware", "bench"):
    sys.path.insert(0, str(SKILLS / f"project-{s}/scripts"))
import circuit, cutlist, guide, loads, sketch


def with_battery(max_ma):
    def fault(w, c):
        c["parts"]["U1"]["charge_ma"] = 380
        c["power"]["battery"] = {"5V": [3, 4.2], "3V3": [3.1, 3.5]}
        c["parts"]["J1"].update(max_charge_ma=max_ma, polarity={"plus": "VBUS", "minus": "GND", "volts": [3, 4.2]})
    return fault


def chip(**facts):
    return lambda w, c: c["parts"]["U1"].update(chip="ESP32-C3", gpio={"GPIO25": 4, "GPIO34": 5, "EN": None}, **facts)


def button(side_b):
    """A button with its legs on two nets. The real build had the ground link on the wrong leg."""
    def fault(w, c):
        c["parts"]["S1"] = {"name": "Button", "left": ["A", "B"], "right": [], "contacts": [["A", "B"]], "pos": [18, -6]}
        w += [dict(w[4], wire="90", **{"from": "U1.GPIO34", "to": "S1.A"}), dict(w[0], wire="91", net=side_b, **{"from": "J1.GND" if side_b == "GND" else "U1.GPIO34", "to": "S1.B"})]
        c["board"]["off_board"] = ["S1.A", "S1.B"]
    return fault


FAULTS = {
    "wire shorts two nets": ("SHORT", lambda w, c: w[2].update({"from": "U1.GND"})),
    "forgotten pin": ("unconnected", lambda w, c: w.pop(3)),
    "broken net": ("OPEN: net GND", lambda w, c: w[0].update(net="GND")),
    "unknown pin": ("not a pin", lambda w, c: w[2].update({"from": "U1.X"})),
    "too much voltage": ("OVERVOLTAGE", lambda w, c: c["net_volts"].update(SOIL=5)),
    "charges too fast": ("OVERCHARGE", with_battery(320)),
    "missing board link": ("board OPEN", lambda w, c: c["board"]["links"].pop(0)),
    "shorting board link": ("board SHORT", lambda w, c: c["board"]["links"].append({"path": [[5, 2], [5, 3]]})),
    "diagonal bare link": ("straight", lambda w, c: c["board"]["links"].append({"path": [[5, 2], [6, 3]]})),
    "unplaced pin": ("not placed", lambda w, c: c["board"]["pins"].pop("R1.2")),
    "battery without a polarity": ("polarity", lambda w, c: c["parts"]["J1"].update(max_charge_ma=500)),
    "button that is always pressed": ("STUCK", button("SOIL")),
    "pin that sets the start mode": ("PIN: U1.GPIO25", lambda w, c: c["parts"]["U1"].update(chip="ESP32", gpio={"GPIO25": 12})),
    "button that can't wake the chip": ("can't wake", lambda w, c: c["parts"]["U1"].update(chip="ESP32-C3", gpio={"GPIO25": 4, "GPIO34": 10}, wakes=["GPIO34"])),
    "chip without a pin table": ("no pin table", lambda w, c: c["parts"]["U1"].update(chip="ESP32-X9")),
    "wired pad with no place": ("pads doesn't say", lambda w, c: c["parts"]["U1"].update(size=[20, 30, 4], pads={"5V": [1, 1, "front"]})),
    "pad off the part": ("outside the part", lambda w, c: c["parts"]["U2"].update(size=[20, 30, 4], pads={p: [1, 40, "back"] for p in ("VCC", "GND", "AOUT")})),
    "battery with no facts at all": ("polarity", lambda w, c: c["parts"]["J1"].update(symbol="Battery")),
    "charger with a battery of unknown limit": ("max_charge_ma", lambda w, c: (c["parts"]["U1"].update(charge_ma=1000), c["parts"]["J1"].update(name="LiPo battery", polarity={"plus": "VBUS", "minus": "GND", "volts": [3, 4.2]}))),
    "link through an unused pin": ("board SHORT", lambda w, c: c["board"]["links"].append({"path": [[11, 3], [11, 5]]})),
    "unused pin left out of the board": ("has no hole", lambda w, c: c["board"]["pins"].pop("U1.EN")),
    "button on a pin with no pull-up": ("no pull-up", lambda w, c: (button("GND")(w, c), c["parts"]["U1"].update(chip="ESP32"))),
    "label with no GPIO number": ("isn't known", lambda w, c: (chip()(w, c), c["parts"]["U1"].update(gpio={"GPIO25": 4, "EN": None}), c["parts"]["U1"].update(left=["5V", "GND", "GPIO25"], right=["3V3", "TX", "EN"]), w[4].update(to="U1.TX"), c["board"]["pins"].update({"U1.TX": c["board"]["pins"].pop("U1.GPIO34")}))),
    "power forgotten on a part with jobs": ("unconnected", lambda w, c: (c["parts"]["U2"].update(uses={"5V": "VCC", "GND": "GND"}), w.pop(2))),
    "battery on a pin that USB feeds": ("BACKFEED", lambda w, c: (chip()(w, c), c["net_volts"].update({"5V": 4.2}))),
    "supply net with no expected reading": ("power: say what 3V3", lambda w, c: c["power"]["usb"].pop("3V3")),
    "two grounds": ("ground: say which", lambda w, c: c["net_volts"].update(SOIL=0)),
    "holder with no polarity": ("polarity", lambda w, c: c["parts"]["J1"].update(name="3xAA holder")),
    "pack on VIN": ("BACKFEED", lambda w, c: (chip()(w, c), c["parts"]["U1"].update(left=["VIN", "GND", "GPIO25"]), w[0].update(to="U1.VIN"), c["net_volts"].update({"5V": 6}), c["parts"]["J1"].update(polarity={"plus": "VBUS", "minus": "GND", "volts": [4, 6]}))),
    "short inside a part": ("inside the part", lambda w, c: c["parts"]["U1"].update(joined=[["5V", "GND"]])),
}


def problems(wires, c):
    errs, net_of = circuit.check_wires(wires, c)
    return errs + circuit.check_board(c["board"], net_of, c["parts"])


class MakerSkills(unittest.TestCase):
    def test_good_circuit_passes(self):
        self.assertEqual(problems(*circuit.load(SAMPLE)), [])

    def test_safe_charging_passes(self):
        wires, c = circuit.load(SAMPLE)
        with_battery(500)(wires, c)
        self.assertEqual(problems(wires, c), [])

    def test_planted_faults_are_caught(self):
        for name, (want, plant) in FAULTS.items():
            with self.subTest(name):
                wires, c = copy.deepcopy(circuit.load(SAMPLE))
                plant(wires, c)
                self.assertTrue(any(want in e for e in problems(wires, c)), problems(wires, c))

    def test_scripts_write_their_files(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"
            shutil.copytree(SAMPLE, d)
            for script in ("project-electronics/scripts/circuit.py", "project-mechanical/scripts/cutlist.py", "project-maker/scripts/check.py"):
                r = subprocess.run([sys.executable, str(SKILLS / script), str(d)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for f in ("electronics/schematic.png", "electronics/wiring-diagram.png", "electronics/solder-diagram.png", "mechanical/cutting-plan.md", "buy-list.md"):
                self.assertTrue((d / f).stat().st_size, f)

    def test_check_finds_an_unused_part(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"
            shutil.copytree(SAMPLE, d)
            (d / "instructions.md").write_text("1. Solder [J1].\n")
            r = subprocess.run([sys.executable, str(SKILLS / "project-maker/scripts/check.py"), str(d)], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("U1 is never used", r.stderr)

    def test_good_button_and_chip_pass(self):
        wires, c = circuit.load(SAMPLE)
        button("GND")(wires, c); chip(wakes=["GPIO34"])(wires, c)
        self.assertEqual(problems(wires, c), [])

    def test_meter_tests_find_plus_without_wire_colors(self):
        wires, c = circuit.load(SAMPLE)
        with_battery(500)(wires, c); button("GND")(wires, c)
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "tests.md"
            circuit.write_tests(wires, c, circuit.check_wires(wires, c)[1], out)
            text = out.read_text()
        self.assertIn("**HOLD:** must read 0.1 to 4.2 V.", text)
        self.assertIn("Solder only the wire **without** a flag, to U1.GND", text)
        self.assertIn("| S1.A | S1.B | silent, and beeps only while S1 is pressed", text)
        order = [text.index("## " + t) for t in ("Before any power", "First power on USB, with no battery", "Find plus", "First power on battery")]
        self.assertEqual(order, sorted(order), "the battery comes last")
        beeps = text.split("## Find plus")[0].split("## Wires")[1]
        self.assertNotIn("J1.", beeps, "a beep test must never touch the battery")
        self.assertNotIn("red wire", text)

    def test_hold_is_required_for_a_battery(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"; shutil.copytree(SAMPLE, d)
            c = json.loads((d / "circuit.json").read_text()); c["parts"]["J1"]["polarity"] = {"plus": "VBUS", "minus": "GND", "volts": [3, 4.2]}
            (d / "circuit.json").write_text(json.dumps(c))
            check = lambda: subprocess.run([sys.executable, str(SKILLS / "project-maker/scripts/check.py"), str(d)], capture_output=True, text=True)
            self.assertIn("**HOLD:** must read", check().stderr)
            hold, step = "3. Test [J1], see [tests](electronics/meter-tests.md). **HOLD:** must read 0.1 to 4.2 V. Unplug it.\n", (d / "instructions.md").read_text()
            (d / "electronics").mkdir(); (d / "electronics/meter-tests.md").write_text("# Meter tests\n")
            (d / "instructions.md").write_text(step + "3. Paint. **HOLD:** must be dry to the touch.\n"); self.assertIn("**HOLD:** must read", check().stderr)
            (d / "instructions.md").write_text(step + hold); self.assertIn("before the step that finds its plus", check().stderr)
            (d / "instructions.md").write_text(hold + step); self.assertEqual(check().returncode, 0, check().stderr)

    def test_a_usb_hold_does_not_count_for_the_battery(self):
        text = "1. Plug in USB, see [tests](electronics/meter-tests.md). **HOLD:** must read 3.1 to 3.5 V. Stop.\n2. Solder [J1].\n"
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"; shutil.copytree(SAMPLE, d); wires, c = circuit.load(SAMPLE); with_battery(500)(wires, c)
            (d / "circuit.json").write_text(json.dumps(c)); (d / "electronics").mkdir()
            circuit.write_tests(wires, c, circuit.check_wires(wires, c)[1], d / "electronics/meter-tests.md")
            (d / "instructions.md").write_text(text + (SAMPLE / "instructions.md").read_text())
            r = subprocess.run([sys.executable, str(SKILLS / "project-maker/scripts/check.py"), str(d)], capture_output=True, text=True)
            self.assertIn("J1 has a plus and a minus", r.stderr)
            page = guide.build(d).read_text(encoding="utf-8")
            self.assertIn('data-hi="3.5"', page); self.assertGreater(page.index("Find plus on J1"), page.index("no anchor is needed"))

    def test_loose_cells_in_a_holder_get_their_own_test(self):
        wires, c = circuit.load(SAMPLE); with_battery(500)(wires, c); c["parts"]["J1"].update(name="3xAA holder", holder=True)
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "t.md"; circuit.write_tests(wires, c, circuit.check_wires(wires, c)[1], out); text = out.read_text()
        self.assertIn("Take the cells out. Only then solder", text); self.assertNotIn("resistor", text)

    def test_parts_with_similar_names_match_the_plan(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"; shutil.copytree(SAMPLE, d)
            with open(d / "cuts.csv", "a") as f: f.write("small panel,1,6mm ply,400,300,6\n")
            for script in ("project-mechanical/scripts/cutlist.py", "project-maker/scripts/check.py"):
                r = subprocess.run([sys.executable, str(SKILLS / script), str(d)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_unmeasured_sizes_go_on_one_sheet(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "sample"; shutil.copytree(SAMPLE, d); (d / "hardware").mkdir()
            part = d / "hardware/u2.json"; c = json.loads((d / "circuit.json").read_text())
            run = lambda: subprocess.run([sys.executable, str(SKILLS / "project-maker/scripts/check.py"), str(d)], capture_output=True, text=True).stdout
            for how, ready in (("listing", False), ("measured", True)):
                part.write_text(json.dumps({"name": c["parts"]["U2"]["name"], "size": [20, 98, 5], "size_from": how, "measure": ["plug height"]}))
                self.assertEqual("NOT READY" not in run(), ready)
                self.assertEqual((d / "measure.md").exists(), not ready)

    def test_sketch_becomes_one_file_and_endless_waits_are_refused(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "game"; d.mkdir()
            (d / "pins.h").write_text("#pragma once\n#define PIN_A 4\n")
            (d / "game.ino").write_text('#include <Wire.h>\n#include "pins.h"\nvoid setup() {}\nvoid loop() {}\n')
            text, warn = sketch.one_file(d)
            self.assertEqual(warn, [])
            self.assertIn("#define PIN_A 4", text); self.assertNotIn('"pins.h"', text)
        for code, bad in (("while (!digitalRead(4)) delay(10);", True), ("while (!digitalRead(4) && millis() - t < 2000) delay(10);", False),
                          ("while (!Serial) { delay(10); }", True), ("// while (!digitalRead(4))", False), ("while (WiFi.status() != 3) { if (++n > 20) break; }", False), ("while (digitalRead(4) == LOW) { spins++; }", True),
                          ("while (!sensor.dataReady());", True), ("for (; digitalRead(4) == LOW;) { }", True), ("for (int i = 0; i < 9; i++) x(i);", False), ("while (Serial.available()) Serial.read();", False), ("do { x(); } while (digitalRead(4));", True), ("do { x(); } while (u8g2.nextPage());", False),
                          ("while (WiFi.status() != 3 && i < 20) { i++; }", False), ("while (countdown > 0) { countdown--; }", False), ("while (!digitalRead(4)) {}  // bounded: hardware timer", False)):
            self.assertEqual(bool(sketch.freezes("x", code)), bad, code)

    def test_sketches_in_the_skill_never_wait_forever(self):
        for f in (SKILLS / "project-firmware/assets").iterdir():
            self.assertEqual(sketch.one_file(f)[1], [], f.name)

    def test_cut_sequence_frees_every_part(self):
        parts = [("back", 1800, 800)] + [(f"side{i}", 1800, 300) for i in range(2)] + [(f"shelf{i}", 764, 290) for i in range(5)]
        plan = cutlist.sheets(parts, 2420, 1200, 3, True)
        self.assertEqual(len(plan), 2)
        steps = " ".join(x for b in plan for x in cutlist.sequence(b, 2420, 1200, 3))
        for name, *_ in parts: self.assertIn(f"**{name}**", steps)

    def test_any_sheet_job_gets_a_plan_that_a_saw_can_follow(self):
        rnd = random.Random(1)
        for _ in range(60):
            parts = [(f"p{i}", rnd.randrange(150, 900, 50), rnd.randrange(100, 600, 50)) for i in range(rnd.randint(3, 9))]
            for b in cutlist.sheets(parts, 2440, 1220, 3, True): cutlist.sequence(b, 2440, 1220, 3)
        self.assertEqual(cutlist.inches(292.1), "11 1/2")

    def test_fewest_sheets(self):
        self.assertEqual(len(cutlist.sheets([("a", 877.8, 292.1), ("b", 429.75, 292.1), ("c", 429.75, 292.1), ("d", 429.75, 292.1), ("e", 877.8, 76.2)], 1199.2, 1199.2, 3.2, True)), 1)

    def test_loads_match_published_cases(self):
        self.assertAlmostEqual(loads.sag("plywood", 900, 280, 18, .5), 4.51, delta=.02)
        self.assertAlmostEqual(loads.tips_at(25, 150, 1422), 25.9, delta=.1)
        self.assertAlmostEqual(loads.move("southern pine", 609.6, 3), .189 * 25.4, delta=.03)

    def test_guide_puts_the_battery_test_inside_its_step(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t); (d / "electronics").mkdir(); wires, c = circuit.load(SAMPLE); with_battery(500)(wires, c)
            circuit.write_tests(wires, c, circuit.check_wires(wires, c)[1], d / "electronics/meter-tests.md")
            (d / "instructions.md").write_text("1. Look. **HOLD:** must read 3.1 to 3.5 V. No.\n2. Do it on J1: [tests](electronics/meter-tests.md). **HOLD:** must read 0.1 to 4.2 V. Unplug.\n3. Go on.\n")
            text = guide.build(d, 2).read_text(encoding="utf-8")
        self.assertEqual(text.count("Find plus on"), 1)
        self.assertEqual(text.count("<div class=hold>"), 2)
        self.assertLess(text.index("First power on battery"), text.index("Go on."))
        self.assertLess(text.index("Do it"), text.index("Find plus on")); self.assertLess(text.index("Find plus on"), text.index("Go on."))
        self.assertLess(text.rindex("<div class=hold>"), text.index("solder the flagged wire"), "no soldering before the reading")
        self.assertIn("Unit 2</option>", text)

    def test_stale_pins_are_reported(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t); wires, c = circuit.load(SAMPLE); c["parts"]["U1"].update(uses={"LED": "GPIO25", "3V3": "3V3"})
            for name, text in (("game", ""), ("game_one_file", "#define PIN_LED 9\n")):
                (d / "electronics/firmware" / name).mkdir(parents=True); (d / "electronics/firmware" / name / f"{name}.ino").write_text(text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out): circuit.write_pins(d, c)
            self.assertIn("STALE", out.getvalue())
            pins = (d / "electronics/firmware/game/pins.h").read_text()
            self.assertIn("#define PIN_LED 25", pins); self.assertNotIn("3V3", pins)

    def test_plugs(self):
        wires, c = circuit.load(SAMPLE); self.assertEqual(circuit.plug_notes(wires, c), [], "everything is on one board")
        c.pop("board"); self.assertIn("wires 1, 2, 3, 4, 5, 6, 7, 8.", circuit.plug_notes(wires, c)[0])
        c["parts"]["J2"] = {"name": "Sensor plug", "plug": "JST-SH 3", "pos": [18, -6], "left": ["1a", "2a", "3a"], "right": ["1b", "2b", "3b"], "joined": [["1a", "1b"], ["2a", "2b"], ["3a", "3b"]]}
        for i, w in enumerate(wires[2:5]):
            k = "to" if w["to"].startswith("U1") else "from"; other = {"from": "to", "to": "from"}[k]
            wires.append({**w, "wire": f"1{i}", k: f"J2.{i + 1}b"}); w[other] = f"J2.{i + 1}a"
        self.assertEqual(circuit.check_wires(wires, c)[0], [])
        self.assertIn("wires 1, 2, 6, 7, 8.", circuit.plug_notes(wires, c)[0])
        c["parts"]["U2"]["plug"] = "JST-SH 3"; self.assertIn("SAME PLUG: U2 and J2", circuit.plug_notes(wires, c)[1])
        with tempfile.TemporaryDirectory() as t: circuit.draw_wiring(wires, c, Path(t) / "w"); circuit.write_tests(wires, c, circuit.check_wires(wires, c)[1], Path(t) / "t.md")

    def test_guide_understands_holds(self):
        text = "1. Read it. **HOLD:** must read 0.1 to 4.2 V. Unplug it.\n2. Beep it. **HOLD:** must be silent.\n3. Look. **HOLD:** must be under 4.3 V. Wait longer.\n"
        page = guide.page(text, SAMPLE, ".")
        self.assertEqual(page.count("class=hold"), 3)
        self.assertIn('data-lo="0.1" data-hi="4.2"', page)
        self.assertIn("Yes, it is under 4.3 V<", page)
        with self.assertRaises(SystemExit): guide.page("1. **HOLD:** check it well.\n", SAMPLE, ".")


@unittest.skipUnless(importlib.util.find_spec("build123d"), "build123d is not installed")
class Model(unittest.TestCase):
    def setUp(self):
        import build123d as bd, mech
        self.bd, self.mech = bd, mech
        self.tray = bd.Pos(0, 0, 5) * bd.Box(40, 30, 10) - bd.Pos(0, 0, 6.6) * bd.Box(36, 26, 10)
        self.board = bd.Pos(-6, 0, 3) * bd.Box(20, 18, 1.2)

    def test_wire_with_no_room_under_a_board(self):
        wire = self.mech.tube([(-12, 0, 2), (10, 0, 2), (10, 8, 2)], 1.2)
        self.assertEqual(self.mech.clash({"tray": self.tray, "board": self.board}), [])
        self.assertTrue(self.mech.clash({"tray": self.tray, "board": self.board, "wire": wire}))
        self.assertTrue(self.mech.margins({"board": self.board, "tray": self.tray}, [("board", "tray", 1.5, None)]))

    def test_wires_get_channels_and_lengths(self):
        import harness
        routes = {"1": [(-15, 5, 2.4), (0, 5, 2.4), (0, -8, 2.4)], "2": [(-15, 3.5, 2.4), (-1.5, 3.5, 2.4), (-1.5, -8, 2.4)]}
        self.assertEqual(harness.crossings(routes) + harness.squeezed(routes, 1.3), [])
        base = self.tray + harness.channels(routes, 1.3, 1.6, keep=[self.bd.Pos(12, 0, 3) * self.bd.Box(8, 20, 3)])
        self.assertGreater(base.volume, self.tray.volume + 20)
        between = lambda b: self.mech.overlap(b, self.bd.Pos(-8, 4.25, 2.5) * self.bd.Box(1, 5, .5))
        self.assertLess(between(base), 1.2, "one channel: a rib on each side of the group, none inside")
        wires = {n: self.mech.tube(self.mech.corners(r, 3), 1.3) for n, r in routes.items()}
        self.assertEqual(self.mech.clash({"base": base, **wires}), [])
        swapped = {**routes, "2": [(-15, 2, 2.4), (3, 2, 2.4), (3, -8, 2.4)]}
        self.assertEqual(harness.crossings(swapped), ["wires 1 and 2 cross at x 0.0, y 2.0"])
        self.assertEqual(harness.crossings(swapped, allow=[("2", "1")]), [])
        self.assertTrue(harness.squeezed({**routes, "2": [(-15, 2, 2.4), (-3, 2, 2.4), (-3, -8, 2.4)]}, 1.3), "too far to share, too close for a rib")
        self.assertEqual(harness.squeezed({str(n): [(0, 1.5 * n, 2), (20, 1.5 * n, 2)] for n in range(4)}, 1.3), [], "a flat group of four")
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "wires.csv"; f.write_text("wire,net,from,to,color,awg,length_mm,notes\n1,A,U1.1,S1.1,red,28,,\"a, b\"\n2,B,U1.2,S1.2,black,28,99,\n3,B,S1.2,S1.3,bare,28,8,\n")
            self.assertEqual(harness.lengths(t, routes), {"1": 37, "2": 34}); self.assertEqual(harness.lengths(t, routes, slack={"2": 15}), {"1": 37, "2": 45}); harness.lengths(t, routes)  # 28 and 25 mm of path, less 1.3 for the round corner, plus 10
            self.assertIn('1,A,U1.1,S1.1,red,28,37,"a, b"', f.read_text()); self.assertIn("bare,28,8", f.read_text())
            with self.assertRaises(AssertionError): harness.lengths(t, {"1": routes["1"]})

    def test_pad_positions(self):
        import harness
        part = {"size": [18, 24, 4], "pads": {"4": [1, 14, "front"]}, "uses": {"SEL": "4"}}
        near = lambda got, want: self.assertTrue(all(abs(a - b) < 1e-6 for a, b in zip(got, want)), got)
        near(harness.pad(part, "SEL", (50, 40, 3)), (42, 38, 3))
        near(harness.pad(part, "4", (50, 40, 3), turn=90), (52, 32, 3))
        near(harness.pad(part, "4", (50, 40, 3), flipped=True), (58, 38, 3))

    def test_part_that_fits_but_cannot_go_in(self):
        lip = self.tray + self.bd.Pos(-17, 0, 8.5) * self.bd.Box(4, 20, 1); board = self.bd.Pos(-7.5, 0, 3) * self.bd.Box(20, 18, 1.2)
        self.assertEqual(self.mech.clash({"tray": lip, "board": board}), [])
        self.assertTrue(self.mech.slide("board", {"tray": lip, "board": board}, (0, 0, 1), 12))
        self.assertEqual(self.mech.slide("board", {"tray": self.tray, "board": self.board}, (0, 0, 1), 12), [])

    def test_mark_must_cut_something(self):
        self.mech.mark(self.bd.Box(20, 20, 5), "R2", 0, 0)
        with self.assertRaises(AssertionError): self.mech.mark(self.tray, "R2", 19, 0)
        self.mech.mark(self.tray, "R2", 0, 0)  # the floor of an open tray


if __name__ == "__main__":
    unittest.main()
