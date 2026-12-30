# Wood, sheet, laser, metal, sewn and foam

Lines marked * are rules of thumb that no source was read for. Say so if you pass one on.

**Contents:** real sizes, joints, order of work, store cuts, wood movement, load, stages at the bench, laser and CNC, sheet metal, outdoors and food and children, sewn and foam, when to stop.

## Real sizes

- US softwood: 1x is 19 mm (3/4 in), 2x is 38 mm (1 1/2 in). Widths: 1x4 or 2x4 89, x6 140, x8 184, x10 235, x12 286 mm. The buy list shows both: "1x4 (19 x 89 mm)".
- Sheet sold as 3/4 in is often about 18.3 mm*. A slot, dado or finger joint is sized from calipers on the actual sheet, in three places. Keep it as one named value and tell the person to measure.
- Kerf: read it off the blade or cut a scrap and subtract. Table saw 2.4 to 3.2 mm*, track saw about 2*, circular saw 1.6 to 2.4*, CO2 laser about 0.2.

## Joints, by the tools they have*

| Tools | Case or shelf | Frame or table |
|---|---|---|
| Drill and hand saw | Glue and screws through the side, with a cleat under loaded shelves | Half-lap, or plywood corner plates |
| Pocket-hole jig | Pocket screws and glue | The same, light tables only, with aprons |
| Circular or track saw | Dado and rabbet against a fence | Half-lap |
| Router or table saw | Dado cut to the measured sheet, box joint | Mortise and tenon |

End grain glues badly and holds screws poorly. Pocket screws: 1 1/4 in (32 mm) for 3/4 in stock, coarse thread for plywood and softwood*. Where shelves meet both sides of one divider, move the holes on one side so that the screws miss each other.

Every open case needs a back, a brace or a fixed top rail against leaning. A shelf's face grain runs along its length.

## Order of work

Measure the space in three places and both diagonals. Measure the actual stock. Rough cut. Square one edge. Cut all parts of one size at one saw setting. Joints and holes. Dry fit. Sand inside faces. Glue. Finish. Hang and anchor.

**Cut late, from the real thing:** backs, doors, drawers, shelves after the case is glued, trim, and the last of any row that must add up. Put 10 to 25 in the `extra` column of `cuts.csv` for those. The plan then cuts them that much too long and says so. In the steps, name the opening to measure. Buy slides, hinges and glass before cutting their openings.

**Store cuts and the car.** Store saws are rough, and stores cut only straight across. Take the first numbered cuts of the plan to the store until every piece fits the car, written on one page with a drawing, and ask for each piece 6 mm (1/4 in) too big. Then put those pieces in `stock.csv` as stock with their own sizes, and plan the exact cuts at home from them. Without a table saw, one straight board and two clamps make the edge for every rip.

## Wood movement

Solid wood gets wider and narrower across the grain with the seasons, 1.0 to 1.5 mm for each 100 mm of flat-sawn width indoors. Run `loads.py move` for any solid panel over 150 mm wide that is fixed across its grain. Hold it with slotted holes, buttons or figure-8 clips, never with glue all the way across. Plywood and MDF hardly move.

## Load

- `loads.py sag` for each span over 400 mm. It treats the ends as resting only, because real fixed shelves came close to that.
- Screws: a #8 in 25 mm of pine holds roughly 240 N (53 lb) of steady pull, in Douglas fir 440 N (99 lb), after a safety factor of 6. Never hang a load on screws in end grain.
- Wall bracket: pull on the top screws = load x distance from the wall / distance between screw rows.
- Studs or masonry for anything heavy, that sticks out, that shakes, or that a child could climb.
- Free-standing and 686 mm (27 in) or taller: `loads.py tip`, and an anchor to a stud in the parts list and in the steps, always. Leave room for the baseboard, or cut the back edge around it, or the case leans forward.
- For anything that takes a person: show the numbers, and have them test it at 1.5 to 2 times the load, close to the floor*.

## Stages at the bench

Each ends with a check, as `**HOLD:**` in the steps: sheet thickness measured in three places. All pieces of one size cut and laid on each other, equal. Dry fit without glue, both diagonals equal. Glue dry. Finish dry and no longer smelling. Anchored: pull at the top, and it doesn't move.

## Laser and CNC

- **Never laser** PVC, vinyl or anything with chlorine: it gives off chlorine gas. Many shops also refuse ABS, polycarbonate, PETG, foam and mirrored glass. An unlabelled plastic is a no.
- Outside sizes grow by the kerf, holes and slots shrink by it. Slot = measured thickness + clearance - kerf. Ask whether the service already corrects for kerf, and correct once.
- Send a small coupon with five slots in 0.05 to 0.1 mm steps first. No press fits in acrylic*.
- CNC with a 1/8 in bit: inside corners can't be tighter than 1.6 mm radius. Where a square part goes into a corner, add a dogbone: a circle of the bit's radius, moved radius / 1.414 along the diagonal.
- Files: DXF or SVG at 1:1, closed outlines, no doubled lines, text turned into outlines, and one known size to check in the preview.

## Sheet metal

Use the shop's own bend table. Keep holes at least half the die width from a bend, and holes at least half as wide as the metal is thick. 5052 aluminium bends; 6061-T6 cracks*.

## Outdoors, food and children

- Treated wood: hot-dip galvanized or stainless fasteners, not shiny zinc. Shed water, leave gaps, keep end grain off the soil*. Never burn or laser it.
- Food: food-grade mineral oil on closed-grain hardwood*. Printed or laser-charred parts aren't washable food surfaces*.
- Children: no homemade cribs, bassinets or loft-bed guards. Check small parts, cords, and openings between 90 and 240 mm*.
- Rags with linseed or other drying oil can catch fire by themselves*. Dry them flat outdoors.

## Sewn and foam*

- Every pattern page: a 50 mm and a 1 inch test square, page labels (A1, A2) and overlap marks. "Measure the square before you print the rest."
- Each piece: name, how many, mirrored or on the fold, grain arrow, notches, and both the seam line and the cut line. State the seam allowance once, for the whole project.
- Velvet, fur and one-way prints: all pieces point the same way. Prewash.
- Foam: make a paper trial and wear it. Add about 3 x the thickness to a full wrap. Heat-form before gluing. Contact cement needs outside air and no flame.

## Stop, and send them to a professional

Decks, stairs, guards, anything fixed over people, notching studs or joists, tree houses, lifting gear, vehicle parts, climbing anchors, structural welds, pressure, gas, mains wiring, medical aids, and helmets or armor sold as protection. Help with the brief and the questions to ask, not with final sizes.

Main sources: JLC and WoodBin on shelf sag, USDA Wood Handbook ch. 8 and 12, CPSC clothing storage rule, SPIB lumber sizes, Ponoko and SendCutSend guides, CMU laser material list, Simpson Strong-Tie on treated wood. Read 2026-12-30.
