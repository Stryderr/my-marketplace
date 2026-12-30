# Maker skills for Claude Code

Turns an idea for a physical project into a finished build. It asks what you want and which parts you already have, agrees on a design with you, makes the files, and then coaches you at the bench until the thing works.

## Install

```text
/plugin marketplace add Stryderr/my-marketplace
/plugin install maker-skills-claude@my-marketplace
```

Then describe an idea, such as "I want to build a plant watering sensor", or start with `/maker-skills-claude:project-maker`. Halfway through a build? Say what you see: "it works plugged in but not on battery".

## Skills

| Skill | What it does |
| --- | --- |
| `project-maker` | The questions, the design, what could go wrong, the buy list, the instructions, and a check that all the files agree |
| `project-electronics` | Checked schematics, wiring and solder diagrams, pictures of where each wire goes on the real boards, and meter tests |
| `project-firmware` | Code in one file to paste, a test that says which wire is on the wrong pin, and help with ports and flashing |
| `project-mechanical` | 3D models, STL and STEP files, a 3D view for your phone, a printed channel for each group of wires, a cut length for each wire, cutting plans, and shelf and tipping checks |
| `project-bench` | From the day the parts arrive: measuring, soldering, first power, photos of your work, and finding faults |

Each also works alone.

## What the scripts refuse

These come from a real build, where each one cost an evening or a part:

- A battery whose plus side has to be guessed. They write a meter test that finds it, and the phone guide keeps the next steps closed until the reading is right.
- A button that always reads as pressed, and a chip pin that stops the board from starting or can't wake it.
- Wires that are soldered at both ends, and plugs that fit the wrong socket (a warning, not a stop).
- Wires that cross each other in the case (a list to clear, before the case is drawn).
- A wire with no room under a board, and a part that fits in its place but can't get there.
- Code that waits forever for a button to be let go.
- Final prints while the sizes still come from a shop listing (a warning, not a stop).

## Needs

Python 3.12 or newer. The skills install their packages (build123d, trimesh, matplotlib, rectpack, schemdraw, markdown, pillow) into a `venv` folder in the project, so they need internet access the first time.

## Limits

The scripts check that the files agree with each other, that parts and wires don't overlap, and that parts can be slid into place. They can't tell whether a circuit is a good idea, whether a pinout was copied correctly, or whether a print will fit. Check pin labels, sizes and battery polarity on your real parts. The Arduino sketches in `project-firmware/assets` compile for ESP32, S3, C3 and C6, but have not been run on a board.

## Tests

`python tests/test_maker_skills.py` from the repository root, with schemdraw, matplotlib, rectpack and markdown installed. The 3D model tests also need build123d and trimesh, and are skipped without them.
