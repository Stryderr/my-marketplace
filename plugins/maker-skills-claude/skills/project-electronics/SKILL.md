---
name: project-electronics
description: "Makes checked schematics, wiring diagrams, perfboard solder diagrams, pad maps and meter tests for hobby electronics. Use when a build has a circuit, battery, LiPo, sensor, display, motor, LEDs, buttons or a microcontroller, or when someone asks how to wire or solder something. Not for code (project-firmware) or for finding a fault in a finished build (project-bench)."
---

# Project electronics

Draw every diagram from one checked wiring list, so the schematic, the wiring diagram and the solder diagram can't disagree.

Two things kill more hobby boards than bad circuits, so they are checked by the script and not left to a warning: **a battery lead that is wired the other way round**, and **a wire on the pad next to the right one**. Never tell anyone to solder a battery lead by its color.

In a `project-maker` folder, read `project.md` and `parts.csv` first, and use the same part ids. On its own, ask what it must do, how it is powered and what parts are on hand.

## Make it plug together

Every module should come out without an iron. When a wire is soldered at both ends, one bad joint means two repairs, and one dead part means taking the build apart. So plan plugs from the start, and solder both ends only where nothing fits. Say so in that case.

- **Best, no soldering:** modules and controllers that already have sockets, and ready-made cables. For I2C screens and sensors look for STEMMA QT or Qwiic (4 pins: GND, power, SDA, SCL). A bare screen module often has another order, such as GND, VCC, SCL, SDA, so go by the labels.
- **Next, a short lead with a plug on each module:** solder it once, on the bench, and test that module alone. The two halves meet in the middle. If a wire breaks, only that half is replaced.
- **Roomy cases:** a controller in socket strips, and jumper leads on pins.
- Buy leads with the plugs already on. Tiny plugs need a special crimp tool, and thick silicone wire doesn't fit them.
- **No two plugs alike:** give each one another number of pins or another family, so that it can't go into the wrong socket. Ready-made leads are sold both ways round, so beep every plugged pair from pad to pad before power, and treat a battery plug as in [batteries.md](references/batteries.md).
- Group the wires by module: one plug for the screen, one for the button board, one for the battery.

Sizes are in `project-mechanical/references/printed-cases.md`. A plug that has no room in the case is no plug, so choose it together with the case.

## Choose the parts

Prefer common modules with good documentation unless the person wants to build from bare parts. For each one, open the datasheet or the seller's pinout and note the supply range, logic level, current and pin order. Boards that look alike can have different pinouts, so tell the person to compare the printed labels with the diagram before soldering.

Check these, because they cause most failures:

- **Pins:** some microcontroller pins are input only, set how the chip starts, or can't wake it. Name the `chip` in the part file and the script checks them.
- **Wrong by one pad:** where you can choose, keep the pads next to 5 V and battery empty, so that a slip does no harm.
- **Logic levels:** 5 V into a 3.3 V pin damages it. Use a level shifter or divider.
- **Current:** pins drive signals, not loads. Motors, relays, LED strips and solenoids need a driver, and coils need a flyback diode.
- **LEDs:** resistor = (supply - LED voltage) / current. Show the sum.
- **Shared buses:** give each I2C device its own address, and make sure the bus has pull-ups.
- **Supply:** add up typical and peak current for every part. Choose a supply with at least 30% to spare, and check the regulator's limit and heat. Put bulk capacitors near loads that pulse.
- **Battery life:** capacity x 0.8 / average current, including sleep current. Show the sum.
- **Wire size:** by current and length. Fuse the supply where a short could start a fire.
- **Safety:** no mains wiring in the build; use a certified adapter. Any battery: read [batteries.md](references/batteries.md) before you choose it.

Put the power budget and pin table in `electronics/notes.md`, with a link for each figure.

## Describe the circuit

Write two files in the project folder.

`wires.csv` has one row for each connection. Quote notes that contain commas.

```
wire,net,from,to,color,awg,length_mm,notes
1,5V,J1.VBUS,U1.5V,red,22,80,
2,GND,J1.GND,U1.GND,black,22,80,
```

Leave `length_mm` empty when the wires go in a case: `harness.py` in `project-mechanical` fills it in from their routes. Don't settle the pin numbers before the parts have a place in the case, because pins in the wrong order make the wires cross.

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
- `uses` in a part file maps jobs to that part's pins, such as `"uses": {"SDA": "D4", "3V3": "3V3"}`. Name the job in `wires.csv` (`U1.SDA`), so the wiring stays the same when the part changes. Pins without a job count as unused. A pin with a job that you leave empty has to be in `unused`.
- `pads` says where each pin really is on the part, in mm from the top left corner of the front: `"pads": {"D4": [1.3, 6.8, "front"], "B+": [13.6, 3, "back"]}`. `marks` adds things to line up by: `["USB", 4.6, -1.5, 9, 7, "front"]` is text, x, y, width, height and side. Take them from a photo of the real board. The script draws `pads-U1.png`, front and back, with each wire on its pad. **Fill this in for every part that wires are soldered to**, because battery pads are often on the back and a box diagram can't show that.
- `plug` names the kind of plug, with its number of pins: `"plug": "JST-SH 4"`. Put it on a module that has a socket, or on a controller in socket strips (`"plug": "socket strips"`). A pair of plugs in the middle of the wires is a part of its own: `"J2": {"name": "Screen plug", "plug": "JST-SH 4", "left": ["1a", "2a"], "right": ["1b", "2b"], "joined": [["1a", "1b"], ["2a", "2b"]]}`. Each half gets its own wire numbers. The script lists wires that are soldered at both ends, and plugs that could be swapped.
- `lead: true` goes on a loose lead or adapter between a battery and a board, if you list it as a part. The tests then follow the wire through it.
- `chip` is ESP32, ESP32-S2, ESP32-S3, ESP32-C3, ESP32-C6 or RP2040 (Pico). The script then refuses pins that have a second job. Add `gpio` if the printed labels aren't GPIO numbers (`{"D4": 6, "NC": null}`), `"wakes": ["SELECT"]` for buttons that wake it from sleep, and `okay` for a pin that you checked by hand.
- `polarity` goes on every battery: `{"plus": "+", "minus": "-", "volts": [3.0, 4.2]}`. The script writes a test that finds plus with a meter before anything is soldered, and refuses a battery without it. Add `"holder": true` for loose cells in a holder. Cells in series are one battery with the total volts. If a part is taken for a battery by its name, give it `"battery": false`.
- `drives` is what a pin puts out: `{"5V": 5}`. Boards that name their `chip` get this for their 5V pin by themselves, because their own USB socket feeds it. The script then refuses a battery on that pin.
- `contacts` goes on every button and switch: `"contacts": [["A1", "B1"]]` are the pins that join only while it is pressed. The script refuses a button that would always read as pressed, and writes the test for it.
- `"generic": true` marks a part that isn't chosen yet. Use the jobs as its pin names. The diagrams then show jobs, and no `pins.h` is written.
- `symbol` is a schemdraw name for a two-pin part, such as Resistor, LED, Capacitor2, Diode, Button, Switch, Battery, Fuse, Motor or Speaker. The first pin goes on the left: the anode for LED and Diode. For Battery and Capacitor2, look at the drawing to see which end is positive.
- `pos` is the top-left corner in the wiring diagram. Leave about 9 across, more where many wires run between two parts, and the number of pins plus 3 down.

If the real board has letters and numbers printed on it, copy them into `board` as `col_names` and `row_names` (lists), so that the picture, the tests and the board in their hand use the same names.

`power`, at the top level, says what each supply net must read on each way of powering the build, from the datasheets:

```json
"ground": "GND",
"power": {"usb":     {"5V": [4.75, 5.25], "3V3": [3.1, 3.5]},
          "battery": {"VBAT": [3.0, 4.2], "3V3": [3.1, 3.5]}}
```

These become the power tests in `meter-tests.md`. List a net only where a good build has that voltage: the 5 V pin is usually dead on battery. Use another name for another source, such as `adapter`, and leave `usb` out if there is none. `battery` always comes last. `ground` is needed when a charger or switch keeps the battery's minus apart from the controller's ground. A net that only looks like a supply goes in `"not_supply": ["VREF"]`.

`board` describes one perfboard. If there are more, describe the main one and keep the others simple enough to draw by hand.

Leave out `board` when nothing is soldered to perfboard. Otherwise `pins` gives each pin's hole as [column, row], counted from the top left of the component side, at the part's true pin spacing (one hole is 2.54 mm). Give the empty pins their holes too, because a link that touches one can put 5 V on the chip. `links` are the joins on the board. A bare link runs along rows and columns and touches every hole it passes. An insulated one touches only its ends. A wire that leaves the board lands in its own hole: add a part for it with `"wire_holes": true` (it needs no row in `parts.csv`), or list pins that aren't on the board in `off_board`. If any end of a net is off the board, note in the wire table which hole its wire goes to.

## Check and draw

```bash
python3 -m venv venv && venv/bin/pip install schemdraw matplotlib
venv/bin/python "${CLAUDE_PLUGIN_ROOT}/skills/project-electronics/scripts/circuit.py" PROJECT_DIR
```

The script refuses to draw until it finds no shorts between nets, no broken nets, no forgotten pins, no overvoltage, no 5 V fed back into a battery, no battery charged too fast, no battery without a polarity, no button that is always pressed and no risky chip pin. Fix the files, not the script. A `MOVE` line means a wire is hidden behind a part, so change `pos` until none are left. Then look at each picture and move parts with `pos` if wires cross too much or run behind a box.

It writes, in `electronics/`:

- `schematic`, `wiring-diagram` and `solder-diagram`
- `pads-U1.png` for each part with `pads`
- `meter-tests.md`: what must beep, what must stay silent, which battery wire is plus, and what each rail must read on USB and on battery. The order is short check, then USB, then finding plus, then battery.
- `pins.h` in each sketch folder

For a page to cut wires against at true length, run `"${CLAUDE_PLUGIN_ROOT}/skills/project-mechanical/scripts/sheets.py" PROJECT_DIR`.

The script checks that the drawings agree with your list. It can't tell whether the circuit is a good idea or whether you copied a pinout correctly. So read every pin against its datasheet or photo a second time, starting from the source and not from your file, and say what you compared. If two sources disagree about a pin, stop and get a photo.

## Hand over

The diagrams, pad pictures, meter tests, and `notes.md` with the power budget, the power path and a source for each figure. Code comes from `project-firmware`. In the instructions, tell the builder:

- Wire gauge, and stranded or solid: stranded for wires that move or leave a board, solid for links on it. How much to strip. Whether wires go into holes or lie on flat pads.
- Flash and test the bare controller before soldering anything to it.
- Solder low parts first, and check the direction of LEDs, diodes, chips and electrolytic capacitors. Work from the solder-side picture with the board flipped left to right.
- After each stage, do that stage's meter tests. USB alone comes first. The battery comes last, and only after the `HOLD` in `meter-tests.md` is passed.
- Building several? Finish and prove one, on every way of powering it, before soldering the rest.

For more than a few boards, or fine-pitch parts, suggest a made circuit board. The wiring list carries over to KiCad as the reference.
