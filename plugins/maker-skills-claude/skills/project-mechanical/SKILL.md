---
name: project-mechanical
description: "Makes 3D models, STL and STEP files, a 3D view for the phone, dimensioned drawings, true-size templates, cut lists and cutting plans. Use when someone needs a printable part, case, enclosure, bracket, mount, shelf, furniture, wood or sheet project, or says that a printed part doesn't fit."
---

# Project mechanical

Make parts that fit the first time, and that can really be put together with the wires in.

Four rules, because each of these has gone wrong in a real build:

1. **A model that passes every check is still wrong if the person says it doesn't fit.** Their part in their hand is the evidence. Believe it, ask which spot touches, and change the part.
2. **A listed size is a guess.** Bought modules were off by up to 0.4 mm. Final print files wait until the sizes are measured.
3. **Wires, plugs and solder are parts.** Model them. Free space that you didn't check isn't there.
4. **Check the way in, not only the place it ends up.** Parts that don't overlap when assembled may still not go in.

In a `project-maker` folder, read `project.md` and `parts.csv` first, and write to `mechanical/`. On its own, ask for the sizes you need and make the same files.

## Set up

Run this from the project folder. It copies the helpers beside the model, so that the project still works on its own later.

```bash
python3 -m venv venv && venv/bin/pip install build123d trimesh matplotlib rectpack
mkdir -p mechanical && cp "${CLAUDE_PLUGIN_ROOT}"/skills/project-mechanical/scripts/{mech,harness,viewer,sheets,cutlist,loads}.py mechanical/
```

If packages can't be installed, say so and give the person an OpenSCAD file they can open and export themselves, marked as unchecked.

## Model

Write `mechanical/model.py` with every key size as a named value at the top, in mm, matching the table in `project.md`. Read the size of each bought part from its file in `hardware/`, so that a swap needs no edit to the model. Use build123d, and `from mech import *`.

- **Bought parts in layers:** circuit board, glass, tallest component, solder and pins on the back, socket, and the plug that goes in it. Use the maker's drawing and photos of both sides.
- **A channel for every group of wires:** follow "Wires in a case" below before the case is drawn, not after.
- **Wires as tubes:** give every wire that crosses the case a `tube()` along its real route, and each soldered joint a stiff block. Leave the wire's thickness plus 0.3 mm wherever it passes, above all under a board whose pads are on the back.
- **Sizes that aren't known yet:** while a part is open (`"generic": true`), model its size limit and don't export print files that depend on it. Add an `assert` for each limit. Its message must name the value to change and what it does to the rest, such as "screen is 28.4 mm wide, the pocket takes 28.1: raise SCREEN_W".
- **One stop for each part.** Say what each ledge, post and fence touches. A plain pocket that the whole module drops into beats clever posts. Glass may meet a flat rim round the window, with foam behind the module. Never let a post, a corner or a screw press on it.
- **Mark it.** Cut a revision into the inside of every printed piece with `mark(part, "R2", x, y)`, and use it in the file name (`lid-R2.stl`). Raise it with every change of shape. Put a small arrow or word where a part could go in turned round, such as "PINS THIS SIDE".
- **Screws for both jobs:** say whether screws hold the electronics or only the case, and how each board stays put.
- Leave room to get a tool in and to take it apart again.

Gaps, wire sizes, plug heights, screw holes, inserts, clips and material limits are in [printed-cases.md](references/printed-cases.md). Read it before you choose any of them.

Helpers in `mech.py`:

- `export(shape, name, out, bed=(x, y, z))` writes STEP and STL. It stops if the mesh leaks, is in loose pieces, or doesn't fit the printer. Pass the part turned the way it prints. Leave out `bed` for parts that aren't printed. The overhang figure is a hint to look, not a fault.
- `clash({name: shape})` lists parts that overlap. Include the wires and plugs. It must be empty.
- `slide(name, parts, way, far)` pulls a part out along `way` and reports what it hits. Run it for every part, against what is already in the case at that point of the build. A part that tilts in needs a note, not a shrug.
- `margins(parts, [(a, b, least, most)])` prints every gap that matters, tightest first. Give a `most` where two parts must meet, such as the glass and the window.
- `tube(points, d)` makes a wire, `mark()` cuts in a revision, and `cut(parts, axis, at)` removes everything beyond a plane, ready for `render()`.
- `render({name: shape}, path)` draws a shaded picture. Make one assembled and one exploded, by moving the parts apart. Make one from straight above with the lid off and the wires in their colors (`view=(90, -90)`): that is the wire map, and builders ask for it.
- `drawing(shape, title, path, dims)` draws front, top and right views with overall sizes. Add `dims` for each hole, slot and step a builder has to measure, as `("front", (x1, z1), (x2, z2), offset, None)`. Front uses x,z, top uses x,y and right uses y,z. With `None` as the offset, each size gets its own row, outside the part. `inch=True` adds fractions. For wood, make one drawing for each different cut part, with its holes and slots.
- `write_viewer(parts, "viewer.html", title, colors, lift)`, into the project folder and not into `mechanical/`, from `viewer.py` makes one file that opens on a phone: turn it, pull it apart, cut it open. `lift` is how far each part moves when pulled apart: a number for up, or `(x, y, z)`. Parts named `shelf #1` and `shelf #2` share a button.
- `template(shape, title, path)` from `sheets.py` makes a true-size PDF for drilling, or for laying the real parts on before printing.

Look at every picture. A model can pass all the checks and still be wrong, with a port on the wrong side or a lid that can't close.

## Wires in a case

In a real build, every wire had a planned route and the result was still a tangle: that plan had about 30 crossings, nothing held the wires, and the lengths were guesses. So plan the wires while the parts and pins can still move.

1. **Place the parts so that pins face each other.** Then choose the controller's pins in the same order as the pins they go to, along the edge that faces them. Most signals can use any free pin that suits the job, so change `uses` in the part file before you bend a wire round a board. Turning a board, or laying it on its face, swaps its edges.
2. **Group the wires** that go the same way, usually one group for each module and its plug. **Write one route per wire**, side by side within the group and about one wire apart, from pad to pad, as `routes = {"3": [(x, y, z), ...]}` with the numbers from `wires.csv`. `pad(part, pin, center, turn, flipped)` gives the ends from the part's `pads`. Check that each end lies on the pad in a picture.
3. **Put the plugs in.** Give each pair of plugs a block of its real size, a place to lie, and a route for each half. Run `slide()` on it along the way it pulls apart. Leave room for two fingers or tweezers, and enough wire to part it with the module in place: `lengths(project, routes, slack={"3": 15})`.
4. **Clear every line** that `crossings(routes)` and `squeezed(routes, wire)` print. Try in this order: other pins, a turned board, another side of the part, another hole on the perfboard. Put a pair in `allow` only when nothing else works. Model that crossing with one wire over the other, and check the height with `clash()`.
5. **Print the channels:** `base += channels(routes, wire, floor, keep=[...])`. `wire` is the outside width and `floor` the height of the inside floor. Pass every board, plug, post and screw boss in `keep`. A group that runs side by side gets one open channel, with no ribs inside. A rib only separates one group from the next. Nothing holds a wire down, so plan a bit of tape across each channel.
6. **Get the lengths:** `lengths(project, routes)` writes them into `wires.csv` and `mechanical/wire-lengths.md`. `sheets.py` then prints a bar for each at true size.
7. **Send the wire map:** `render()` from straight above, with the lid off, each wire in its color and named with its number and length, such as `"3: 36 mm"`.

These are in `harness.py`, so add `from harness import *`. The lengths are right for the model, not yet for the bench. Have them cut and lay the longest wire first, and send the real reading back into the plan.

## Print in this order

1. **Show how each bought part sits.** Send a `cut()` picture through the middle of each module, and one through whatever stops it, with one sentence such as "the green board rests on the ledge and the glass goes on through to the front". Get a yes. This is where "I thought that the whole screen dropped in" comes out for free.
2. **Fit test.** Slices cut from the real model with `&`: each module's pocket at full depth, the port wall, one closing corner. Ask one yes or no question for each.
3. **Wires.** Include a piece of the busiest channel in the fit test, and press real wires into it. Once the real joints exist, measure them, correct the model, and send the wire map and lengths again.
4. **Full parts**, only when `check.py` no longer says NOT READY, the fit test passed, the wires have channels and are in the clash check, and the electronics have run on the desk on every way of powering them. If anything changes after files were handed over, say which revision is now wrong and whether the old print can be saved with a knife or a file.

When a test print doesn't fit, ask what the mark says, which spot touches first, and how far it is off. Then change the shape. If the same complaint comes twice, remove the feature that causes it.

Give print settings for each part: material, layer height, walls, infill, orientation, supports, and rough filament weight (solid volume times density is the upper limit). PLA softens in a hot car, so use PETG or ASA there.

## Wood, sheet, laser, metal, sewn and foam

First ask how they will cut it, how they will get it home, and who will use it: children, food, outdoors, body weight. Then read [wood-and-sheet.md](references/wood-and-sheet.md) for that kind of work.

Use **actual** sizes, not nominal ones. Choose joints before lengths, because a rabbet or tenon changes them. Write two files in the project folder:

- `cuts.csv`: `part,qty,material,length,width,thickness,extra`, where `extra` is how much too long to cut a part that is trimmed to fit later. Let `model.py` read this file, so that the model and the cuts can't disagree.
- `stock.csv`: `material,kind,length,width,thickness,kerf,grain,trim`, where `kind` is board or sheet, `kerf` is the blade's width, `grain` is yes if sheet pieces must not be turned, and `trim` is what to take off each edge first, because factory edges are dinged (10 mm is usual). For sheets, length runs along the grain.

```bash
S="${CLAUDE_PLUGIN_ROOT}/skills/project-mechanical/scripts"
venv/bin/python "$S/cutlist.py" PROJECT_DIR inch     # leave out inch for mm only. Cutting plan, numbered edge-to-edge cuts, how many to buy
python3 "$S/loads.py" sag plywood 900 280 18 0.5     # sag of each span over 400 mm
python3 "$S/loads.py" tip 25 150 1830                # anything tall that stands free
python3 "$S/loads.py" move "red oak" 600             # solid wood fixed across its grain
```

Copy the number to buy into `parts.csv`, with a spare when a wrong cut would stop the build. The plan buys the fewest sheets, and keeps equal cuts together so that the saw is set once. In `hardware/`, give sheet stock `"kind": "sheet"`, and `measure.md` asks only for its thickness. Put the results of `loads.py` in `project.md`. It checks sag, tipping and movement, not joints or fixings.

## Hand over

STL to print with its revision, STEP to edit, pictures, the wire map and lengths, `viewer.html`, drawings, `model.py`, and the cutting plan if there is one. Say in three short lists what the software checked, what you checked by eye, and what nobody has checked yet. Name the tightest gap.
