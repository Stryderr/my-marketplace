---
name: project-electronics
description: "Makes checked schematics, wiring diagrams, perfboard solder diagrams, power budgets and starter code for hobby electronics. Use when a build has a circuit, battery, sensor, display, motor or microcontroller."
---

# Project electronics

Draw every diagram from one checked wiring list, so the schematic, the wiring diagram and the solder diagram can't disagree.

In a `project-maker` folder, read `project.md` and `parts.csv` first, and use the same part ids. On its own, ask what it must do, how it is powered and what parts are on hand.

## Choose the parts

Prefer common modules with good documentation unless the person wants to build from bare parts. For each one, open the datasheet or the seller's pinout and note the supply range, logic level, current and pin order. Boards that look alike can have different pinouts, so tell the person to compare the printed labels with the diagram before soldering.

Check these, because they cause most failures:

- **Pins:** some microcontroller pins are input only, affect startup, or are used by onboard hardware. Look them up for the exact board.
- **Logic levels:** 5 V into a 3.3 V pin damages it. Use a level shifter or divider.
- **Current:** pins drive signals, not loads. Motors, relays, LED strips and solenoids need a driver, and coils need a flyback diode.
- **LEDs:** resistor = (supply - LED voltage) / current. Show the sum.
- **Shared buses:** give each I2C device its own address, and make sure the bus has pull-ups.
- **Supply:** add up typical and peak current for every part. Choose a supply with at least 30% to spare, and check the regulator's limit and heat. Put bulk capacitors near loads that pulse.
- **Battery life:** capacity x 0.8 / average current, including sleep current. Show the sum.
- **Wire size:** by current and length. Fuse the supply where a short could start a fire.
- **Safety:** no mains wiring in the build; use a certified adapter. For lithium cells use a protected cell, a proper charging module set to a current that the cell allows, and off or load-sharing behavior you have thought through.

Put the power budget and pin table in `electronics/notes.md`, with a link for each figure.

## Describe the circuit

Write two files in the project folder.

`wires.csv` has one row for each connection. Quote notes that contain commas.

```
wire,net,from,to,color,awg,length_mm,notes
1,5V,J1.VBUS,U1.5V,red,22,80,
2,GND,J1.GND,U1.GND,black,22,80,
```

Colors: red, black, yellow, green, blue, white, orange, purple, brown, gray. Use red for power, black for ground, and one color for each signal. Use `bare` for links made on the board: the solder diagram shows those, and the wiring diagram leaves them out.

`circuit.json` describes the parts, and the board if there is one. This is a shortened example:

```json
{"net_volts": {"5V": 5, "GND": 0},
 "parts": {
   "J1": {"name": "USB-C breakout", "left": [], "right": ["VBUS", "GND"], "pos": [0, 0]},
   "U1": {"name": "ESP32 module", "left": ["5V", "GND"], "right": ["GPIO4"], "unused": ["GPIO4"], "vmax": {"GPIO4": 3.3}, "pos": [9, 0]},
   "R1": {"name": "330R", "symbol": "Resistor", "left": ["1"], "right": ["2"], "pos": [0, -6]}},
 "board": {"cols": 18, "rows": 10,
   "pins": {"J1.VBUS": [1, 2], "U1.5V": [5, 2]},
   "links": [{"path": [[1, 2], [5, 2]]},
             {"path": [[1, 4], [8, 6]], "insulated": true, "color": "black", "side": "bottom"}],
   "off_board": ["J2.TIP"]}}
```

- `left` and `right` list the pins in the order printed on the real part, from top to bottom. List every pin, and put the ones you leave empty in `unused`. Give repeated labels a number (`GND1`, `GND2`) and join them in `wires.csv` if you use both.
- `net_volts` is the highest voltage on each net, and `vmax` is the highest that a pin allows, from the datasheet. Fill in `vmax` for every signal and supply pin, because the overvoltage check covers only those.
- `joined` lists pins that the part connects inside itself, such as `"joined": [["A1", "A2"], ["B1", "B2"]]` for a four-leg push button, or a second ground pad. Wire one of them and the checks treat the rest as the same net.
- `file` points to a part file in `hardware/`, such as `"U1": {"file": "hardware/xiao-esp32c3.json", "pos": [5, 0]}`. The file holds the name, `left`, `right`, `vmax`, `joined` and `size`. Use one for the controller and for any module that might change.
- `charge_ma` is the current at which a board charges a battery, and `max_charge_ma` is the most that the battery allows. Fill in both when there is a rechargeable battery, and the script refuses a pair that charges too fast.
- `uses` in a part file maps jobs to that part's pins, such as `"uses": {"SDA": "D4", "3V3": "3V3"}`. Name the job in `wires.csv` (`U1.SDA`), so the wiring stays the same when the part changes. Pins without a job count as unused.
- `"generic": true` marks a part that isn't chosen yet. Use the jobs as its pin names. The diagrams then show jobs, and no `pins.h` is written.
- `symbol` is a schemdraw name for a two-pin part, such as Resistor, LED, Capacitor2, Diode, Button, Switch, Battery, Fuse, Motor or Speaker. The first pin goes on the left: the anode for LED and Diode. For Battery and Capacitor2, look at the drawing to see which end is positive.
- `pos` is the top-left corner in the wiring diagram. Leave about 9 across, more where many wires run between two parts, and the number of pins plus 3 down.

Leave out `board` when nothing is soldered to perfboard. Otherwise `pins` gives each pin's hole as [column, row], counted from the top left of the component side, at the part's true pin spacing (one hole is 2.54 mm). `links` are the joins on the board. A bare link runs along rows and columns and touches every hole it passes. An insulated one touches only its ends. A wire that leaves the board lands in its own hole: add a part for it with `"wire_holes": true` (it needs no row in `parts.csv`), or list pins that aren't on the board in `off_board`. If any end of a net is off the board, note in the wire table which hole its wire goes to.

## Check and draw

```bash
python3 -m venv venv && venv/bin/pip install schemdraw matplotlib
venv/bin/python "${CLAUDE_PLUGIN_ROOT}/skills/project-electronics/scripts/circuit.py" PROJECT_DIR
```

The script refuses to draw until it finds no shorts between nets, no broken nets, no forgotten pins, no overvoltage and no battery charged too fast. Fix the files, not the script. A `MOVE` line means a wire is hidden behind a part, so change `pos` until none are left. Then look at each picture and move parts with `pos` if wires cross too much or run behind a box.

It checks that the drawings agree with your wiring list. It can't tell whether the circuit is a good idea or whether you copied a pinout correctly, so compare every pin with its datasheet once more and say that you did. For anything new, have the person build it on a breadboard first.

## Code

If a part is programmable, write starter code in `electronics/firmware/`. Include `pins.h` and use its names, such as `PIN_SDA`. The script writes that file into each sketch folder from the part file, so never type a pin number into the code. Keep anything that depends on the chip, such as sleep, in one place. Handle button bounce, and name the board setting and library versions. Compile it if you can, against the current version of the board package, because function names change between versions. If you can't, say it is not compiled. Include a short test sketch that exercises each part alone, so a wiring fault is easy to find.

## Hand over

Schematic, wiring diagram, wire table, solder diagram if there is a board, notes, and code. In the instructions, tell the builder to:

1. Solder low parts first, then taller ones, and check the direction of LEDs, diodes, chips and electrolytic capacitors.
2. Work from the solder-side picture with the board flipped left to right.
3. Before connecting power, use a meter to check for no short between power and ground, then check each supply's voltage before fitting the expensive modules.

For more than a few boards, or fine-pitch parts, suggest a made circuit board. The wiring list carries over to KiCad as the reference.
