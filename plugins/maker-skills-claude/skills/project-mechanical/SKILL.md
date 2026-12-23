---
name: project-mechanical
description: "Makes 3D models, STL and STEP files, dimensioned drawings, cut lists and cutting plans for physical parts. Use when someone needs a printable part, enclosure, bracket, wood or sheet project."
---

# Project mechanical

Make parts that fit the first time. Work from real sizes, model them in code so that a change regenerates everything, and check the result before showing it.

In a `project-maker` folder, read `project.md` and `parts.csv` first, and write to `mechanical/`. On its own, ask for the sizes you need and make the same files.

## Set up

Run this from the project folder. It copies `mech.py` beside the model, so that the project still works on its own later.

```bash
python3 -m venv venv && venv/bin/pip install build123d trimesh matplotlib rectpack
mkdir -p mechanical && cp "${CLAUDE_PLUGIN_ROOT}/skills/project-mechanical/scripts/mech.py" mechanical/
```

If packages can't be installed, say so and give the person an OpenSCAD file they can open and export themselves, marked as unchecked.

## Model

Write `mechanical/model.py` with every key size as a named value at the top, in mm, matching the table in `project.md`. Read the size of each bought part from its file in `hardware/`, so that a swap needs no edit to the model. Use build123d, and `from mech import *`.

- Model the bought parts too, as plain blocks at datasheet size with their connectors, screw holes and the room a plug needs. Look at the maker's dimension drawing and photos of both sides, since the listed size often leaves out a tall connector on the back. Then place everything in its assembled position and run `clash()`. It must return an empty list.
- While a part is still open (`"generic": true`), model its size limit and don't export print files for pieces that depend on it. Add an `assert` for each limit, so that a part that is too big stops the run with a clear message.
- Hold parts by their edges, or with foam tape, and leave slack around ports. Holes and connectors differ most between similar boards.
- Fit for printed parts, as a gap per side: about 0.1 mm press, 0.2 mm snug, 0.3 to 0.4 mm sliding. Printers vary, so make a small test piece of the tightest fit and have it printed first.
- Walls: 1.6 mm or more for small cases, 2.4 mm or more where it takes load. Ribs beat thick walls.
- Screws into plastic: heat-set inserts for anything opened often. Take the hole size from the insert's datasheet. Otherwise self-tapping screws in a boss at least twice as wide as the screw.
- Print orientation: strongest along layers, so don't let a hook or clip bend across them. Aim for no supports, with overhangs under 45 degrees, bridges under about 20 mm, and chamfers instead of fillets on bottom edges.
- Leave room for wire bends, tool access, and taking it apart again.
- Raised or cut text should be at least 5 mm tall, and strokes at least 0.8 mm wide.

Helpers in `mech.py`:

- `export(shape, name, out, bed=(x, y, z))` writes STEP and STL. It stops if the mesh leaks, is in loose pieces, or doesn't fit the printer. Pass the part turned the way it prints. Leave out `bed` for parts that aren't printed. The overhang figure is a hint to look, not a fault.
- `clash({name: shape})` lists parts that overlap.
- `render({name: shape}, path)` draws a shaded picture. Make one assembled and one exploded, by moving the parts apart.
- `drawing(shape, title, path, dims)` draws front, top and right views with overall sizes. Add `dims` for each hole, slot and step a builder has to measure, as `("front", (x1, z1), (x2, z2), offset, None)`. Front uses x,z, top uses x,y and right uses y,z.

Look at every picture. A model can pass all the checks and still be wrong, with a port on the wrong side or a lid that can't close.

Give print settings for each part: material, layer height, walls, infill, orientation, supports, and rough filament weight (solid volume times density is the upper limit). PLA softens in a hot car, so use PETG or ASA there.

## Cut list

For wood, metal and sheet, use **actual** sizes, not nominal ones: a US 1x4 is about 19 x 89 mm. Work out joints before lengths, because a rabbet or tenon changes them. Write two files in the project folder:

- `cuts.csv`: `part,qty,material,length,width,thickness`
- `stock.csv`: `material,kind,length,width,thickness,kerf,grain`, where `kind` is board or sheet, `kerf` is the blade's width (about 3 mm for a table saw), and `grain` is yes if sheet pieces must not be turned. For sheets, length runs along the grain.

Then run `venv/bin/python "${CLAUDE_PLUGIN_ROOT}/skills/project-mechanical/scripts/cutlist.py" PROJECT_DIR`. It writes `mechanical/cutting-plan.md` with a layout picture for each material, and says how many to buy. Copy that number into `parts.csv`. Suggest one spare when a wrong cut would stop the build. If the person works in inches, show both units and round to the nearest 1/16 only where the joint allows it.

For shelves, benches and anything that carries load, work out the load and the sag, and show the numbers. Hand structural or overhead loads to a professional.

## Hand over

STEP to edit, STL to print, drawings, pictures, `model.py`, and the cutting plan if there is one. List the sizes you assumed, since those are the ones to measure before printing.
