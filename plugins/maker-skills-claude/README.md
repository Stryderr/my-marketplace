# Maker skills for Claude Code

Turns an idea for a physical project into plans you can buy for and build from. It asks what you want and which parts you already have, agrees on a design with you, then makes the files.

## Install

```text
/plugin marketplace add Stryderr/my-marketplace
/plugin install maker-skills-claude@my-marketplace
```

Then describe an idea, such as "I want to build a plant watering sensor", or start with `/maker-skills-claude:project-maker`.

## Skills

| Skill | What it makes |
| --- | --- |
| `project-maker` | The questions, the design, the buy list, the instructions, and a check that all the files agree |
| `project-mechanical` | 3D models, STL and STEP files, dimensioned drawings, cut lists, and cutting plans |
| `project-electronics` | Checked schematics, wiring and solder diagrams, a power budget, and starter code |

`project-maker` uses the other two when a project needs them. Each also works alone.

## Needs

Python 3. The skills install their packages (build123d, trimesh, matplotlib, rectpack, schemdraw) into a `venv` folder in the project, so they need internet access the first time.

## Limits

The scripts check that the files agree with each other and that parts don't overlap. They can't tell whether a circuit is a good idea, whether a pinout was copied correctly, or whether a print will fit. Check pin labels and sizes against your real parts before soldering or printing.

## Tests

`python tests/test_maker_skills.py` from the repository root, with schemdraw, matplotlib, and rectpack installed.
