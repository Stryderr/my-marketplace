# Batteries

Read this before a design has any battery, or when a battery-powered build misbehaves.

**Contents:** plugs and polarity, protection that works and that doesn't, the board's power path, charging, what the readings mean, rules for LiPo cells.

## Plugs and polarity

There is no standard for which side is plus. Packs, sockets and ready-made leads with the same plug are sold both ways round, sometimes by one brand, and even red dots on packs have been wrong. A plug that fits and a red wire prove nothing.

- Give every battery `polarity` in its part file, and a loose lead `"lead": true` if you list it as a part. `circuit.py` then writes the test that finds plus with a meter and labels it, and `check.py` refuses instructions without that hold, or with a step before it that connects the battery.
- Never write "red to plus" for a battery lead. Write "the flagged wire".
- Buy the pack and the board or lead from one maker that documents the pairing, if there is one. List a 1 kohm resistor, tape for flags, and a spare controller when it is cheap.
- If the lead is the wrong way round, the two contacts can be lifted out of the plug and swapped, one at a time, with the battery unplugged.

## Protection against a reversed battery

| Method | Result |
|---|---|
| Schottky diode in the battery wire | Blocks charging. Only for packs charged elsewhere |
| One MOSFET in the battery wire | Fails while USB is plugged in, because the charger turns it back on |
| Resettable fuse in the wire, and a diode backwards across the board's pads | Works on perfboard. It limits the damage and doesn't remove it |
| A protection chip whose datasheet names "reverse connection" | Works, on a small adapter board |
| The protection board inside the pack | Doesn't help. It can't see that the plug is reversed |

For one build, the meter test is better than a circuit. Add the fuse and diode when other people will unplug the battery.

## The board's power path

Find out, from a schematic, what sits between the battery and the regulator, and between USB and the regulator. Write it as one line in `notes.md`, such as "USB 5 V goes straight to the regulator. The battery reaches it through one diode." That line explains most later faults. Say so if the schematic is not the maker's own.

**A board's own USB socket feeds its 5V pin.** Wire a charger's output or a battery straight to that pin, and the day that someone plugs in USB to upload code, 5 V goes into the cell with no charge control. That is a fire risk. Put a Schottky diode in the wire to the 5V pin (stripe toward the board), or use a controller that has battery pads. `circuit.py` refuses that link (`BACKFEED`) for parts that name their `chip`. Give any other part that puts out a voltage a `drives` field, such as `"drives": {"OUT": 5}`.

## Charging

- Charge at half the capacity per hour or less by default, and never above what the cell's datasheet allows. Set `charge_ma` and `max_charge_ma`.
- A small module's jumper can change the charge current. Check which way it is set on the real board.
- The usual TP4056 board charges at 1 A, too much for a cell under 1000 mAh that allows one hour. A resistor sets it: current = 1200 / its ohms, so 1.2k gives 1 A and 3k gives 0.4 A. Compare with the marking on the real board.
- Charge between 0 and 45 C (the usual figure; use the cell's datasheet), and never unattended.
- A charger is not protection. Unless the listing or datasheet says that the pack has a protection board, treat it as unprotected.
- An ESP32 can't read the battery by itself. For a warning or a cut-off, plan two 100k resistors and 100 nF to an ADC1 pin from the start. Warn at 3.5 V and sleep at 3.3 V.
- Run time = capacity x 0.8 / average current. Sleep time needs the sleep current of the whole board, measured, not the chip's figure.

## What the readings mean

Battery in, USB unplugged, unless it says otherwise. Black probe on ground.

| Reading | Meaning | Next |
|---|---|---|
| Battery pads show a minus | Reversed right now | Unplug. Find plus again |
| Battery pads 0, battery alone 3.7 or more | Lead, plug or joint | Beep the lead through |
| Battery alone 0 | Its protection tripped, or it is flat | Don't force a charge |
| Pads 3.7 or more, 3V3 about 0, and all is well on USB | The part between battery and regulator is dead or not joined. Often the result of a reversed plug | Use a spare board, and prove it on battery before moving the other wires |
| Pads and 3V3 both right, but nothing runs | Not the battery | Go to the code or reset |
| 3V3 about 0 on USB too | A short on 3V3, or a dead regulator | Unplug everything, then beep 3V3 to ground |

**After any reversal, before a battery goes near that board again:** USB in, no battery, read the battery pads. About 4.2 V, perhaps pulsing, is right. **About 5 V means the charger is shorted, and that board must never be given a battery again.** Look at the battery too: retire it if it is puffed, warm or doesn't hold its voltage.

## Rules for LiPo cells

- Iron off while a pack is plugged in. Cut one wire at a time, and tape it before the next.
- Solder to the lead or the board, never to the cell. No hot glue on or beside a cell; use thin foam tape.
- No screw, post or sharp edge may press on it, and leave room for it to swell a little.
- Puffed, damaged, or found below 2.5 V: stop using it and take it to battery recycling.
- For 18650 cells use a holder, mark plus in it, and fit a fuse. Most are unprotected.

Sources: SparkFun and Adafruit battery guides, Analog Devices AN-171 and its reverse-battery design note, MCP73831 and TP4057 datasheets, a third-party ESP32-S3 SuperMini schematic. The table of readings is reasoned from that schematic, and one real build matched its fourth row, where a spare board fixed it. Read 2026-12-30.
