// One-file skeleton. Paste over EVERYTHING in the sketch window. esp32 core 3.x or 4.x, library U8g2.
#include <Wire.h>
#include <U8g2lib.h>
#include <Preferences.h>
#include "esp_sleep.h"
#include "esp_system.h"
#include "driver/gpio.h"
#if SOC_RTCIO_PIN_COUNT > 0
#include "driver/rtc_io.h"
#endif

// ---- catch wrong Tools settings at compile time, in plain words ----
#if !defined(ARDUINO_ARCH_ESP32)
#error "Wrong board: choose an ESP32 board in Tools > Board"
#elif ESP_ARDUINO_VERSION_MAJOR < 3
#error "esp32 boards package is too old: Boards Manager > esp32 > install the newest 3.x"
#endif
#if SOC_USB_SERIAL_JTAG_SUPPORTED && !ARDUINO_USB_CDC_ON_BOOT
#warning "Tools > USB CDC On Boot is Disabled: Serial Monitor will stay empty on a native-USB board"
#endif

// ---- change pins only here. In a project with a circuit, replace this block with #include "pins.h" and use its PIN_ names ----
#if CONFIG_IDF_TARGET_ESP32
const int PIN_SDA = 21, PIN_SCL = 22;
const int BTN[] = {33, 25, 26};
#elif CONFIG_IDF_TARGET_ESP32S3 || CONFIG_IDF_TARGET_ESP32S2
const int PIN_SDA = 8, PIN_SCL = 9;
const int BTN[] = {1, 2, 4};          // wake-capable 0-21; 3 is a strapping pin
#elif CONFIG_IDF_TARGET_ESP32C3
const int PIN_SDA = 6, PIN_SCL = 7;   // not 8/9: strapping pins
const int BTN[] = {3, 4, 5};          // wake-capable 0-5; 2 is a strapping pin
#else                                 // C6
const int PIN_SDA = 6, PIN_SCL = 7;
const int BTN[] = {0, 1, 2};          // wake-capable 0-7; 4 and 5 are strapping pins
#endif
const int NBTN = sizeof(BTN) / sizeof(BTN[0]);
const uint32_t DEBOUNCE_MS = 25, STUCK_MS = 15000, IDLE_SLEEP_MS = 60000;

U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE, PIN_SCL, PIN_SDA);
Preferences prefs;
RTC_DATA_ATTR uint32_t wakes = 0;     // survives deep sleep, lost at power off
uint32_t savedCount = 0, count = 0, lastActivity = 0;
bool haveOled = false;

struct Button { bool raw, down, stuck; uint32_t changed, downAt; } b[NBTN];

// true once per press; never blocks; a button held longer than STUCK_MS is reported and ignored
bool pressed(int i) {
  bool r = digitalRead(BTN[i]) == LOW;
  uint32_t now = millis();
  if (r != b[i].raw) { b[i].raw = r; b[i].changed = now; }
  if (b[i].down && !b[i].stuck && now - b[i].downAt > STUCK_MS) b[i].stuck = true;
  if (r == b[i].down || now - b[i].changed < DEBOUNCE_MS) return false;
  b[i].down = r;
  if (r) b[i].downAt = now; else b[i].stuck = false;
  return r;
}

const char *resetText() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON:   return "power on";
    case ESP_RST_DEEPSLEEP: return "woke up";
    case ESP_RST_BROWNOUT:  return "LOW POWER reset";
    case ESP_RST_PANIC:     return "crash";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "froze, restarted";
    case ESP_RST_SW:        return "restart";
    default:                return "reset";
  }
}

bool ack(uint8_t a) { Wire.beginTransmission(a); return Wire.endTransmission() == 0; }

// 9 clocks free a slave that holds SDA low after a mid-byte reset. Call before Wire.begin().
void freeBus() {
  pinMode(PIN_SDA, INPUT_PULLUP);
  pinMode(PIN_SCL, OUTPUT_OPEN_DRAIN);
  for (int i = 0; i < 9 && digitalRead(PIN_SDA) == LOW; i++) {
    digitalWrite(PIN_SCL, LOW);  delayMicroseconds(5);
    digitalWrite(PIN_SCL, HIGH); delayMicroseconds(5);
  }
}

void saveIfChanged() {                // NVS only on change, never on a timer
  if (count == savedCount) return;
  prefs.putUInt("count", count);
  savedCount = count;
}

void goToSleep() {
  saveIfChanged();
  if (haveOled) { oled.clearBuffer(); oled.sendBuffer(); oled.setPowerSave(1); }
  uint32_t t = millis();              // let go of the button, but never wait more than 2 s
  bool held = true;
  while (held && millis() - t < 2000) {
    held = false;
    for (int p : BTN) held |= digitalRead(p) == LOW;
    delay(10);
  }
  uint64_t mask = 0;
  for (int p : BTN) if (digitalRead(p) == HIGH) mask |= 1ULL << p;  // a stuck button cannot wake or block us
#if CONFIG_IDF_TARGET_ESP32            // classic: ext1 can only do ALL_LOW, so ext0 on one button
  for (int p : BTN) if (mask >> p & 1) {
    rtc_gpio_pullup_en((gpio_num_t)p); rtc_gpio_pulldown_dis((gpio_num_t)p);
    esp_sleep_enable_ext0_wakeup((gpio_num_t)p, 0);
    break;
  }
#elif SOC_PM_SUPPORT_EXT1_WAKEUP       // S2, S3, C6
  esp_sleep_pd_config(ESP_PD_DOMAIN_RTC_PERIPH, ESP_PD_OPTION_ON);
  for (int p : BTN) if (mask >> p & 1) {
    rtc_gpio_pullup_en((gpio_num_t)p); rtc_gpio_pulldown_dis((gpio_num_t)p);
  }
  if (mask) esp_sleep_enable_ext1_wakeup_io(mask, ESP_EXT1_WAKEUP_ANY_LOW);
#elif ESP_ARDUINO_VERSION_MAJOR >= 4   // C3 on core 4.x (function was renamed)
  if (mask) esp_sleep_enable_gpio_wakeup_on_hp_periph_powerdown(mask, ESP_GPIO_WAKEUP_GPIO_LOW);
#else                                  // C3 on core 3.x
  if (mask) esp_deep_sleep_enable_gpio_wakeup(mask, ESP_GPIO_WAKEUP_GPIO_LOW);
#endif
  if (!mask) esp_sleep_enable_timer_wakeup(3600ULL * 1000000);  // every button stuck: retry hourly
  esp_deep_sleep_start();
}

void draw() {
  if (!haveOled) return;
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x12_tf);
  oled.setCursor(0, 12); oled.printf("%s", resetText());
  oled.setCursor(0, 28); oled.printf("count %lu", (unsigned long)count);
  for (int i = 0; i < NBTN; i++)
    if (b[i].stuck) { oled.setCursor(0, 44); oled.printf("button %d stuck", i + 1); }
  if (millis() / 1000 & 1) oled.drawBox(124, 60, 4, 4);  // heartbeat: a frozen picture is visible as frozen
  oled.sendBuffer();
}

void setup() {
  Serial.begin(115200);
  for (int p : BTN) {
#if SOC_RTCIO_PIN_COUNT > 0
    rtc_gpio_deinit((gpio_num_t)p);    // give the pin back after a deep-sleep wake
#endif
    pinMode(p, INPUT_PULLUP);
  }
  wakes++;
  prefs.begin("app", false);
  count = savedCount = prefs.getUInt("count", 0);
  freeBus();
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  Wire.setTimeOut(50);
  haveOled = ack(0x3C) || ack(0x3D);  // U8g2 begin() returns true even with no screen, so ask the bus
  if (haveOled) {
    if (!ack(0x3C)) oled.setI2CAddress(0x3D * 2);
    oled.begin();
    oled.setContrast(60);
  } else {
    Serial.println("No screen on the expected pins: run the part test");
  }
  Serial.printf("start: %s, wakes %lu\n", resetText(), (unsigned long)wakes);
  lastActivity = millis();
  enableLoopWDT();                    // loop() must come round within 5 s or the chip restarts
}

void loop() {
  for (int i = 0; i < NBTN; i++)
    if (pressed(i)) { count++; lastActivity = millis(); }
  static uint32_t lastDraw = 0;
  if (millis() - lastDraw > 200) { lastDraw = millis(); draw(); }
  if (millis() - lastActivity > IDLE_SLEEP_MS) goToSleep();   // stuck buttons do not count as activity
  delay(2);
}
