"""Runs the maker skill scripts on a small sample project, then plants faults that they must catch."""
import copy, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins/maker-skills-claude/skills"
SAMPLE = ROOT / "tests/fixtures/maker-sample"
sys.path.insert(0, str(SKILLS / "project-electronics/scripts"))
import circuit


def with_battery(max_ma):
    def fault(w, c):
        c["parts"]["U1"]["charge_ma"] = 380
        c["parts"]["J1"]["max_charge_ma"] = max_ma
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


if __name__ == "__main__":
    unittest.main()
