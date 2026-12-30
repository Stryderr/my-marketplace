// PART TEST: tells you where the screen really answers and which pins touch each other.
// Paste over EVERYTHING in the sketch window. No libraries. Unplug the battery, run from USB.
#include <Wire.h>
#include "driver/gpio.h"
#if SOC_USB_SERIAL_JTAG_SUPPORTED && !ARDUINO_USB_CDC_ON_BOOT
#error "Set Tools > USB CDC On Boot > Enabled, then upload again"
#endif

// ---- expected wiring. In a project with a circuit, put the numbers from pins.h here ----
#if CONFIG_IDF_TARGET_ESP32
const int WANT_SDA = 21, WANT_SCL = 22;
const int BTN[] = {33, 25, 26};
const int SAFE[] = {4, 13, 14, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33};             // no 0 2 5 12 15 (strap) 6-11 16 17 (flash/PSRAM) 1 3 (UART) 34-39 (no pulls)
#elif CONFIG_IDF_TARGET_ESP32S3
const int WANT_SDA = 8, WANT_SCL = 9;
const int BTN[] = {1, 2, 4};
const int SAFE[] = {1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 21}; // no 0 3 45 46 (strap) 19 20 (USB) 26-37 (flash/PSRAM) 43 44 (UART)
#elif CONFIG_IDF_TARGET_ESP32C3
const int WANT_SDA = 6, WANT_SCL = 7;
const int BTN[] = {3, 4, 5};
const int SAFE[] = {0, 1, 3, 4, 5, 6, 7, 10};                                       // no 2 8 9 (strap) 11-17 (flash) 18 19 (USB) 20 21 (UART)
#elif CONFIG_IDF_TARGET_ESP32C6
const int WANT_SDA = 6, WANT_SCL = 7;
const int BTN[] = {0, 1, 2};
const int SAFE[] = {0, 1, 2, 3, 6, 7, 18, 19, 20, 21, 22, 23};                      // no 4 5 8 9 15 (strap) 12 13 (USB) 24-30 (flash) 16 17 (UART)
#else
#error "Add a SAFE pin list for this chip first"
#endif
const int VOLT_PINS[] = {-1};                              // pins that measure a voltage, such as a battery divider. They are read, not tested
const int N = sizeof(SAFE) / sizeof(SAFE[0]);
enum Lvl { FREE_, LOW_, HIGH_, ODD_ } lvl[N];

bool isAnalog(int p) { for (int x : VOLT_PINS) if (x == p) return true; return false; }
bool isButton(int p) { for (int x : BTN) if (x == p) return true; return false; }
void restAll() { for (int p : SAFE) if (!isAnalog(p)) pinMode(p, INPUT_PULLUP); delay(3); }

// Step 1: only the ~45k internal pulls are used (3.3 V / 45k = 0.07 mA), nothing is driven.
void levels() {
  for (int i = 0; i < N; i++) {
    if (isAnalog(SAFE[i])) { lvl[i] = ODD_; Serial.printf("GPIO%d reads %d mV\n", SAFE[i], (int)analogReadMilliVolts(SAFE[i])); continue; }
    pinMode(SAFE[i], INPUT_PULLUP);   delay(3); bool up = digitalRead(SAFE[i]);
    pinMode(SAFE[i], INPUT_PULLDOWN); delay(3); bool dn = digitalRead(SAFE[i]);
    lvl[i] = up && !dn ? FREE_ : !up && !dn ? LOW_ : up && dn ? HIGH_ : ODD_;
    if (lvl[i] == LOW_)  Serial.printf("GPIO%d is held LOW: %s\n", SAFE[i], isButton(SAFE[i]) ? "button pressed, stuck, or its wire touches GND" : "touching GND, or wired to a part that has no power?");
    if (lvl[i] == HIGH_) Serial.printf("GPIO%d has a pull-up on it: normal for a screen wire (SDA/SCL)\n", SAFE[i]);
  }
  restAll();
}

// Step 2: pull ONE pin low, open drain, weakest drive, 50 us, and see which others follow.
void bridges() {
  for (int i = 0; i < N; i++) {
    if (lvl[i] == LOW_ || isAnalog(SAFE[i])) continue;                       // already low, would show false bridges
    int p = SAFE[i];
    gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0);
    digitalWrite(p, HIGH);
    pinMode(p, OUTPUT_OPEN_DRAIN);
    digitalWrite(p, LOW);
    delayMicroseconds(50);
    bool stillHigh = digitalRead(p);
    uint32_t follow = 0;
    for (int j = 0; j < N; j++) if (j != i && lvl[j] != LOW_ && !isAnalog(SAFE[j]) && !digitalRead(SAFE[j])) follow |= 1UL << j;
    digitalWrite(p, HIGH);
    pinMode(p, INPUT_PULLUP);
    gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_DEFAULT);
    delay(3);
    if (stillHigh) { Serial.printf("GPIO%d is tied straight to 3V3: fix this first\n", p); lvl[i] = ODD_; }
    for (int j = i + 1; j < N; j++) if (follow >> j & 1) Serial.printf("GPIO%d and GPIO%d touch each other (solder bridge?)\n", p, SAFE[j]);
  }
}

int screenAt(int sda, int scl) {                        // 0 = nothing
  if (!digitalRead(sda) || !digitalRead(scl)) return 0; // a line held low would fake an answer
  Wire.begin(sda, scl, 100000);
  Wire.setTimeOut(20);
  int found = 0;
  for (int a : {0x3C, 0x3D}) { Wire.beginTransmission(a); if (Wire.endTransmission() == 0) { found = a; break; } }
  if (found) { Wire.beginTransmission(0x7A); if (Wire.endTransmission() == 0) found = 0; } // everything answers = bus fault
  Wire.end();
  pinMode(sda, INPUT_PULLUP); pinMode(scl, INPUT_PULLUP); delayMicroseconds(200);
  return found;
}

void findScreen() {
  int a = screenAt(WANT_SDA, WANT_SCL);
  if (a) { Serial.printf("SCREEN OK on SDA %d, SCL %d, address 0x%02X\n", WANT_SDA, WANT_SCL, a); return; }
  if ((a = screenAt(WANT_SCL, WANT_SDA))) { Serial.printf("SCREEN FOUND but SDA and SCL are swapped: it is on SDA %d, SCL %d\n", WANT_SCL, WANT_SDA); return; }
  for (int pass = 0; pass < 2; pass++)                  // pass 0: only pins that show a module's pull-ups
    for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) {
      if (i == j || lvl[i] == LOW_ || lvl[j] == LOW_ || lvl[i] == ODD_ || lvl[j] == ODD_) continue;
      if (pass == 0 && (lvl[i] != HIGH_ || lvl[j] != HIGH_)) continue;
      if ((a = screenAt(SAFE[i], SAFE[j]))) {
        Serial.printf("SCREEN FOUND on the wrong pins: it answers on SDA %d, SCL %d (0x%02X), not SDA %d, SCL %d\n", SAFE[i], SAFE[j], a, WANT_SDA, WANT_SCL);
        return;
      }
    }
  Serial.println("NO SCREEN on any safe pin: check its power wire (3V3), GND, and the solder joints");
}

void setup() {
  Serial.begin(115200);
  uint32_t t = millis();
  while (!Serial && millis() - t < 4000) delay(10);     // bounded wait for the Serial Monitor
}

void loop() {
  Serial.println("\n---- part test ---- let go of all buttons");
  restAll();
  levels();
  bridges();
  findScreen();
  Serial.println("Now press each button (10 s)");
  uint32_t t = millis();
  bool was[sizeof(BTN) / sizeof(BTN[0])] = {};
  while (millis() - t < 10000) {
    int i = 0;
    for (int p : BTN) {
      bool d = !digitalRead(p);
      if (d && !was[i]) Serial.printf("button %d (GPIO%d) works\n", i + 1, p);
      was[i++] = d;
    }
    delay(20);
  }
}
