# Pins, sleep and compiling

## Which pins are safe

`circuit.py` holds this table too and refuses a risky pin when the part file names its `chip`. For the pins that some modules use for extra memory, check the module's own page, then list them in `okay`. Boards sold under one name differ, so compare with a photo of the printed labels.

| Chip | Sets the start mode | Flash or PSRAM | USB | Serial | Can wake it from deep sleep | Use freely |
|---|---|---|---|---|---|---|
| ESP32 | 0, 2, 5, 12, 15 | 6-11, and 16, 17 with PSRAM | none | 1, 3 | 0, 2, 4, 12-15, 25-27, 32-39 | 4, 13, 14, 18, 19, 21-23, 25-27, 32, 33 |
| ESP32-S2 | 0, 45, 46 | 26-32 | 19, 20 | 43, 44 | 0-21 | 1-18, 21 |
| ESP32-S3 | 0, 3, 45, 46 | 26-32, and 33-37 with octal PSRAM | 19, 20 | 43, 44 | 0-21 | 1, 2, 4-18, 21, 38-42, 47 |
| ESP32-C3 | 2, 8, 9 | 11-17 | 18, 19 | 20, 21 | 0-5 | 0, 1, 3-7, 10 |
| ESP32-C6 | 4, 5, 8, 9, 15 | 24-30 | 12, 13 | 16, 17 | 0-7 | 0-3, 6, 7, 18-23 |
| RP2040 | none | none on GPIO | none on GPIO | 0, 1 | any | 0-22, 26-28 |

- ESP32: 34 to 39 are inputs without pull-ups. Pin 12 high at power-on can stop it starting.
- C3 boards often default to I2C on 8 and 9, which set the start mode. Use 6 and 7.
- Read a battery or a sensor voltage on an ADC1 pin (S3: 1 to 10). The other converter is shared with Wi-Fi.

## Deep sleep with buttons to ground

| Chip | Wake method |
|---|---|
| ESP32 | `ext0` for one button. `ext1` can only wake on all buttons low |
| S2, S3, C6 | `ext1` with `ESP_EXT1_WAKEUP_ANY_LOW` |
| C3 | GPIO wake, renamed in core 4.x |

`INPUT_PULLUP` does not last through deep sleep on ESP32, S2, S3 and C6. Use `rtc_gpio_pullup_en()` and call `rtc_gpio_deinit()` after waking. A button that is already held wakes the chip at once, so leave it out of the wake list. `robust_skeleton.ino` does all of this.

`RTC_DATA_ATTR` survives sleep but not a flat battery. `Preferences` survives both; write only when the value changed, and not on a weak battery.

## Compiling here

Normal route: install `arduino-cli`, then

```bash
U=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls $U
arduino-cli core install esp32:esp32@3.3.12 --additional-urls $U
arduino-cli lib install U8g2
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc --warnings default SKETCH_FOLDER
```

It needs about 4 GB and these hosts: `downloads.arduino.cc`, `espressif.github.io`, `github.com`. If one is blocked, ask the person to allow it, or say plainly that the code was not compiled. Run one compile at a time.

Wokwi can simulate buttons, screens and stuck inputs, but only partly sleep, and never wiring or power. It uploads the firmware to a cloud service and needs the person's own account, so ask first.
