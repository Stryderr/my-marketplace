---
name: project-firmware
description: "Writes and compiles code for hobby boards (ESP32, S3, C3, Pico, Arduino), and gets it onto the board. Use for starter code, a part test sketch, deep sleep, buttons or screens, and for flashing trouble: no port, port greyed out, keeps connecting and disconnecting, pins.h missing, blank Serial Monitor, a device that freezes or never sleeps."
---

# Project firmware

Code that a person can paste in, that tells them what is wrong, and that never locks up.

In a `project-maker` folder, the circuit comes first. `circuit.py` writes `pins.h` from the part file into each folder in `electronics/firmware/` that already has its `.ino`, so make the sketch, run `circuit.py`, then join the sketch. After any change of pins, do the last two again. A `STALE` line means that the file to paste still has the old pins. Helping someone flash a board right now? Go straight to [first-flash.md](references/first-flash.md) and give one step at a time.

## What you deliver

1. **One file for each sketch.** People paste code into one window, and a sketch split over several files then fails with `pins.h: No such file`. Write it in parts if you like, then join it:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-firmware/scripts/sketch.py" electronics/firmware/NAME
   ```

   It writes `NAME_one_file/NAME_one_file.ino`, and refuses the usual loops that can wait forever. It reads text, not behavior, so still go through every wait yourself. Hand over that file, with "paste this over everything in the window" on its first line.
2. **A part test**, before the real program. Start from `assets/part_test/part_test.ino`. It says in plain words which pins touch each other, which button works, and **which pins the screen really answers on**. If a wire landed on the next pad and that pin is safe, change the number in the code and leave the solder alone.
3. **The real program.** Start from `assets/robust_skeleton/robust_skeleton.ino`.
4. **The settings**, as a list: board, USB CDC On Boot, libraries, and what the board package's version drop-down has to show.

## Rules for the program

- Every wait has a time limit, in `setup()` and before sleep too. A button that sticks must not stop the device from starting, saying so on its screen ("button 2 stuck"), and going to sleep. Leave a stuck button out of the wake list.
- Ask the bus whether the screen is there before using it. U8g2's `begin()` reports success with no screen attached.
- Show the reason for the last restart for a moment: power on, low power, froze, crashed.
- An OLED keeps its last picture while the chip is dead. Blink a dot each second, and tell the person that no dot means it has stopped. Clear the screen before sleep.
- Turn on the loop watchdog at the end of `setup()`.
- Save to flash only when a value changed.
- In a project with a circuit, replace the pin block in the skeleton with `#include "pins.h"` and use its names. The part test has plain numbers, so that it can be corrected at the bench: copy them from `pins.h`, and run it with the same pins as the real program. Take safe pins, wake pins and sleep calls from [chips.md](references/chips.md), because they differ between chips that look alike.

## Before you hand it over

- Compile the **one-file** version, for the exact board. Use a version the person's Arduino IDE offers. Ask what its drop-down shows; don't name a version from memory. [chips.md](references/chips.md) has the commands.
- Go through it once with each button held down: at power-on, in use, and at sleep. It must still start, warn and sleep.
- Say which of these is true: compiled, simulated, or run on the real board. Compiled doesn't mean that it works.

First flash happens on the bare board, before soldering. It proves the board, the cable and the computer while there is nothing else to blame.
