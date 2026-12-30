# Finding a fault from far away

## The method

1. **Make it safe.** Battery and USB out, and anything that a relay switches. Hot, puffed or smelly battery: outside, away from anything that burns, and no more charging.
2. **Pin down the complaint.** What exactly does it do, on which power, and what changed since it last worked? Most faults are in the last thing that was touched.
3. **List two or three causes that fit everything they told you,** including the parts that do work. "It works on USB" clears the screen, the buttons and the code in one go.
4. **Pick the reading that splits them.** Prefer one that needs no soldering, can't do harm, and has a different result for each cause. Give the probe points by name, the meter setting, and a table: reading, meaning, next. End the table with "anything else: send me the number", because that row shows when your theory is wrong.
   On a first build, suspect wiring, direction and power before a dead part or the code. With two units, take the same reading on the good one.
5. **Change one thing, then test.** If a change doesn't help, put it back.
6. **When a reading doesn't fit your theory, drop the theory.** Say so. Check the unit too: `108.1` with no unit is probably millivolts, so ask what the display showed.
7. **Swap before you dig** when a known good spare is there. Prove the spare alone first, on every power source, then move the wires across one at a time.

Stop after three tests that led nowhere. Go back to the simplest thing that works, such as the bare board on USB, and add one part at a time.

## Starting points

| They say | First reading or test | Why |
|---|---|---|
| Works on USB, not on battery | Battery unplugged. Which wire of the battery's plug ends up at B+? Trace it through the plug and lead by eye and photo, and read the sign at the battery's own plug. Only when plus is proven: battery in, USB out, read the battery pads and then 3V3 | A reversed lead comes first, because charging or trying again makes it worse. Then the readings table in the `project-electronics` skill's `references/batteries.md` |
| Nothing at all | 3V3 to ground, on USB | It splits power from everything else |
| Screen dark, the rest works | The part test: which pins does the screen answer on? | Wires land one pad off more often than screens die |
| A button always reads pressed | Beep across its two sides, unpowered, not pressed | It must be silent. If it beeps, the ground link is on the wrong leg, or the button is turned a quarter |
| A button does nothing | Beep while pressed, then its wire end to end | |
| Freezes, never sleeps, or the screen stays on | Take the lid off and look at each button. Then read the restart reason | Caps and lids hold buttons down |
| Old picture stays on, no reaction | 3V3 to ground | The screen remembers its picture while the chip is dead |
| Resets when something switches on | 3V3 while it happens, on another cable or a full battery | A dip in power |
| Gets hot | Unplug. Beep each rail to ground | |
| Port missing, or it keeps connecting and disconnecting | The `project-firmware` skill's `references/first-flash.md` | |
| It doesn't fit, or stops short | "Which spot touches first?" and a photo from the side, at eye level | Your model is missing something. Name two things in your own design that could do it, then fix the file. "Don't trim anything yet" |
| The lid won't close | Close it with the wires out | It splits wires from parts |

## The 1 kohm test

It shows which way round a battery is connected without any risk to the board. USB out. The minus wire is on its pad. The other battery wire is **not** on its pad: a 1 kohm resistor (brown, black, red) joins the two. Plug the battery in and read the board's battery pads, red on plus. More than 0.1 V is right, even if it is low. A minus sign means reversed. Almost 0 means that a clip isn't touching. Unplug, and take the resistor out.

## Meter in one minute

- **Beep mode:** power off and battery out. Touch the probes together first; that must beep. A short chirp near a power pin is a capacitor filling up. Parts can make a beep of their own, so a surprise beep is a question and not proof.
- A table of what each reading means is right for fault finding. At a hold, ask for the reading without saying what you hope for.
- **DC volts:** black on ground, red on the point. A minus sign means that the probes, or the wires, are the other way round. Always ask for the sign and the unit.
- **Never** put a meter set to amps, or in the 10 A socket, across a battery.
