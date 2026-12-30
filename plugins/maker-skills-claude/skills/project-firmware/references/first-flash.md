# First flash and port trouble

Do this on the bare board, before anything is soldered to it, with the battery off. Find out three things: the exact board name or a photo of it, which computer, and what Tools > Port shows with the board plugged in and unplugged. Then give the steps for that one family, one step per message. If they already told you enough for the first step, give it and ask for the rest along with its result.

**Contents:** ESP32 with its own USB (S3, C3, C6), classic ESP32, Raspberry Pi Pico, Arduino Uno and Nano, symptoms, board package versions, finished firmware without the Arduino IDE.

## ESP32-S3, C3 and C6 with USB on the chip

A new board of this kind often restarts over and over, so the port comes and goes. That is normal, and step 1 stops it.

1. Hold BOOT, tap RESET, let go of BOOT. If RESET is hard to reach, unplug it, hold BOOT, plug it in, let go.
2. Tools > Port: pick the port that is there now. Its number can change later, and the name beside it may be wrong.
3. Tools settings:
   - Board: the exact board if it is listed, else `ESP32S3 Dev Module` (or C3, C6). There is no entry for an ESP32-S3 SuperMini, and `LOLIN S3 Mini` is a different board.
   - USB CDC On Boot: **Enabled**. It is off by default, and the Serial Monitor then stays empty.
   - PSRAM: Disabled unless the code uses it. Flash Size: what the board has, 4MB if unsure.
4. Upload, then **tap RESET once**. Later uploads need no buttons.
5. When the firmware sleeps, the port disappears. That is by design. Repeat step 1 to upload again, and keep the sleep time long while developing.

## Classic ESP32, with a separate USB chip

Board: `ESP32 Dev Module`. Uploading is normally automatic. If it stays at `Connecting....`, hold BOOT until writing starts. Lower the Upload Speed if it stops part way.

## Raspberry Pi Pico

Hold BOOTSEL while plugging it in. A drive appears. Drag the `.uf2` file onto it. From the IDE, the first upload uses Tools > Port > UF2 Board.

## Arduino Uno and Nano

If a Nano won't upload, try Tools > Processor > ATmega328P (Old Bootloader).

## Symptoms

| They say | Do, in this order |
|---|---|
| No port, or Port is greyed out | The computer sees no device, so it isn't a setting. Another cable (many only charge), another socket with no hub, then BOOT and RESET |
| It keeps connecting and disconnecting, with or without a greyed Port menu | The cable is fine. BOOT and RESET, then upload. If it still does it in that mode: cable, or a short, so unplug all wiring |
| `Failed to connect`, `Wrong boot mode` | Hold BOOT while it connects. Close the Serial Monitor |
| `This chip is ESP32-S3, not ...` | Wrong board in Tools |
| `pins.h: No such file` | Send the one-file sketch |
| Uploaded, nothing happens | Tap RESET once. Then check PSRAM and Flash Mode |
| Runs, but the Serial Monitor is empty | USB CDC On Boot: Enabled, **upload again**, 115200 baud |
| `Brownout detector was triggered` | Power: cable, battery or a short |
| Only starts with one wire removed | That wire is on a pin that sets the start mode |
| Linux: `Permission denied` | `sudo usermod -a -G dialout $USER`, then restart |

## Board package versions

Never tell the person to install a version they may not be offered. The Arduino IDE's own list is weeks or months behind Espressif's, so ask what the version drop-down shows, and write code that works on any 3.x or newer. Compile on the newest 3.3.x and on 4.x. The extra address `https://espressif.github.io/arduino-esp32/package_esp32_index.json` offers newer ones. Use it only when a needed feature is missing.

| Changed | Note |
|---|---|
| 2.x to 3.x | `ledcSetup` and `ledcAttachPin` became `ledcAttach(pin, freq, bits)`. `timerBegin` takes a frequency. The ESP-NOW receive callback changed. `analogWrite` works everywhere |
| 3.x to 4.x | On C3, `esp_deep_sleep_enable_gpio_wakeup` was removed; use `esp_sleep_enable_gpio_wakeup_on_hp_periph_powerdown`. HTTPS without a certificate is refused. Old headers such as `driver/adc.h` are gone. BLE was rewritten |

Guard with `#if ESP_ARDUINO_VERSION_MAJOR >= 4`.

## Finished firmware without the IDE

`arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc --output-dir out SKETCH` also writes `SKETCH.ino.merged.bin`. A browser can flash that file at offset 0, for example with Adafruit WebSerial ESPTool. It needs desktop Chrome or Edge and does not work in Safari or on an iPhone. It erases saved settings. BOOT and RESET still apply. Never compile a password into a file that will be published. For a Pico, hand over the `.uf2`.

Checked 2026-12-30 against Espressif, esptool, Arduino and Raspberry Pi documentation. Look things up again if a step doesn't match what the person sees.
