# Sizes for printed cases

Starting values for a 0.4 mm nozzle. Published sources disagree, so a coupon from the person's own printer beats this page. Values marked * are judgement, not from a source.

**Contents:** gaps, fit tests, holding a bare board, wires, plugs, screws and inserts, clips, printing limits, material.

## Gaps, per side

| Fit | PLA | |
|---|---|---|
| Press* | 0 to 0.05 | Never against glass or a circuit board |
| Snug* | 0.10 to 0.15 | A lid's locating lip |
| Sliding, or a lid that lifts off* | 0.20 to 0.25 | |
| Pocket for a part that was measured* | 0.25 to 0.30 | |
| Pocket for a part with only a listed size | 0.50 | Listings were off by up to 0.4 mm in a real build |
| Around a plug or port | 1.0 | |
| Moving parts | 0.3 or more | |

Add about 0.05 for PETG and ABS*. Holes print small. Set the gap in the model or in the slicer's hole compensation, never in both. Printed inside corners are round, so cut a 0.5 to 1 mm relief where a square board corner sits*. Chamfer edges that touch the plate by 0.4 mm. Round pocket depths up to a whole layer.

## Fit tests

Cut the test pieces from the real model with `lid & Box(...)`, so they can't drift from it. Print the same way up, in the same material and with the same settings. The slices that find most faults:

1. The whole outline of each module's pocket, 3 to 4 mm tall, with every ledge and post at full height.
2. The wall with the USB port, 15 mm to each side. The real cable must click home.
3. One corner where the lid closes, with its screw or clip.
4. The tightest place a wire passes.

Ask one yes or no question for each slice, such as "does the screen drop in until the glass touches the front?"

## Holding a bare board

- One height stop for each part. Best is the circuit board. Where the glass has to come up to the window, a flat rim all round it, with foam behind the module, and no hard point on the glass. If both the board and the glass can touch something, their thickness error decides which one does.
- Model the module in layers: board, glass, solder and header, plug. Check each ledge, post and fence against **every** layer.
- The simplest pocket is a plain one that the whole module drops into, with foam behind it. Use posts only where a section picture shows that they miss the glass.
- Two fences on a long side and one on a short side locate it. Leave slack on the other sides.
- Foam works at 30 to 50% squash: a 0.6 mm gap for 1 mm foam. It cushions, but it doesn't set the position.

## Wires

| AWG | Outside, mm | |
|---|---|---|
| 30 | 1.1 | silicone |
| 28 | 1.2 to 1.3 | silicone |
| 26 | 1.3 | |
| 24 | 1.4 | |
| 22 | 1.6 | |

- Channel: the wire plus 0.3 mm wide*, ribs of two printed lines (0.84 mm)*, and 0.6 mm taller than the wire*. Pads 2.54 mm apart leave room for a rib between wires up to 1.4 mm.
- Free height under or beside a board: at least the wire plus 0.3 mm. Where two wires cross, twice the wire.
- Bend radius about 6 times the wire. In a case thinner than 15 mm, wires must leave the board flat, not upward.
- A soldered joint with heat shrink is a stiff rod: the sleeve's length plus 3 mm at each end*.
- Round every printed edge that a wire turns over. Hold wires within 10 mm of the joint, so a pull doesn't reach the solder*.

## Plugs

- From roomy to thin: socket strips or jumper leads on pins (about 11 to 14 mm upright*), JST XH, JST PH, then 1.0 to 1.25 mm plugs with side-entry sockets or two leads that meet in the middle (about 3 to 5 mm*). Measure the real pair, pushed together.
- JST SH (1.0 mm) takes 28 to 32 AWG with at most 0.8 mm over the insulation, and GH (1.25 mm) 26 to 30 AWG with 0.76 to 1.0 mm. Both carry 1 A. The silicone wire in the table above is too thick to crimp, so buy leads with plugs on.

- JST PH stands 8.0 mm tall and XH 9.8 mm when plugged in upright. Thin cases need side-entry sockets or soldered wires.
- Plugs sold as "1.25 mm" are of several kinds that don't mate. Match by photo and by trying them.
- USB-C goes 4.7 mm deep, so the wall in front of the socket has to be thin or cut back. The rubber body is about 12.4 x 6.5 mm (not confirmed; measure the real cable).

## Screws and inserts

- Screw that bites into plastic: hole 0.25 mm under the screw's size (M2 1.75, M2.5 2.25, M3 2.75). Clearance hole: 0.25 mm over.
- Boss about 3 times as wide as the hole. Depth at least 2 times the screw's width*.
- Heat-set M3 insert: 4.0 mm hole for the common 4.6 mm insert, 1.6 mm of wall round it, 1 mm deeper than the insert. The hole belongs to the insert, so use its maker's drawing.

## Clips

Bend = 1.5 x thickness x movement / length squared. Keep it under 1% for PLA (used once), 2% for PETG and ABS, and half that if the clip stands up from the plate*. PLA makes poor clips.

## Printing limits

Overhang 45 degrees. Bridges stay flat to about 5 mm, and longer ones sag. Walls in whole lines: 0.9, 1.35, 1.8 mm. 2 mm for a normal case; 1.35 mm is the least for a thin one*. Text 5 mm tall or more.

## Material

PLA softens from about 50 C, so not in a car, in the sun or against a hot part. PETG for clips, pocket carry and anything with a battery. ASA outdoors. TPU for grips and feet.

Main sources: Hubs enclosure and FDM guides, Prusa's modeling guide, the Bambu Lab wiki (compensation, filament table), CNC Kitchen on inserts, JST PH, XH, SH and GH datasheets, Newhaven and Riverdi on mounting displays. Read 2026-12-30.
