// Headphone hanger under the desk, Seeed XIAO ESP32C3. 28BYJ-48 via a ULN2003A board, Hall home sensor,
// TTP223 touch sensor behind the bottom (touch = swing in/out), and the light bar's presence over BLE (its BTHome broadcast).
// Protocol: ../BLE-SPEC.md. Logic (host-tested): hanger.h.
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <Preferences.h>
#include "hanger.h"

#define FW_VERSION "0.2.0"
#define UUID(n) "6c7b" n "-8a3e-4f5e-9d2b-4c1ee1b0a001"
static const char* LIGHTBAR_UUID = UUID("0001");
static const char* SVC_UUID = UUID("0101");
static const char* STATE_UUID = UUID("0102");
static const char* CMD_UUID = UUID("0103");
static const char* CONFIG_UUID = UUID("0104");
static const char* INFO_UUID = UUID("0105");

// XIAO ESP32C3 pins. D0 (GPIO2), D8 (GPIO8) and D9 (GPIO9) are strapping pins: left free.
static const uint8_t COIL[4] = {D1, D2, D3, D4};   // -> ULN2003A IN1..IN4
#define PIN_HALL D5                                 // <- A3144 OUT (open collector, on 5 V)
#define PIN_BTN D10                                 // <- TTP223 OUT (push-pull, active HIGH; module on 3V3, never 5 V)
static const uint8_t HALF[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};
static const uint32_t PRESENCE_TIMEOUT_MS = 90000;  // no light bar advert this long = presence unknown (stay put)

static hg::Controller ctl;
static Preferences prefs;
static NimBLECharacteristic *chState, *chConfig;

// BLE callbacks run on the NimBLE task: they only queue, loop() applies.
static portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
static volatile int8_t advPresence = -1; static volatile uint32_t advMs = 0;
static uint8_t pendingCmd = 0;
static hg::Config pendingCfg; static bool havePendingCfg = false;

static bool hall() { return digitalRead(PIN_HALL) == ((ctl.cfg.flags & hg::F_HALL_LOW) ? LOW : HIGH); }

static bool coilsOn = false;
static void coils(int32_t pos) {
    uint8_t ph = (uint8_t)((ctl.cfg.flags & hg::F_REVERSE) ? -pos : pos) & 7;
    for (int i = 0; i < 4; i++) digitalWrite(COIL[i], HALF[ph] >> i & 1);
    coilsOn = true;
}
static void coilsOff() { for (int i = 0; i < 4; i++) digitalWrite(COIL[i], LOW); coilsOn = false; }

class ScanCb : public NimBLEScanCallbacks {
    void onResult(const NimBLEAdvertisedDevice* d) override {
        if (!d->isAdvertisingService(NimBLEUUID(LIGHTBAR_UUID))) return;
        std::string sd = d->getServiceData(NimBLEUUID((uint16_t)0xFCD2));
        int8_t p = hg::parse_bthome((const uint8_t*)sd.data(), sd.size());
        if (p < 0) return;   // the bar is there but not broadcasting presence (someone took flag 2 out of its pconfig)
        advPresence = p; advMs = millis();
    }
};
class CmdCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        if (v.length() >= 1) { portENTER_CRITICAL(&mux); pendingCmd = v.data()[0]; portEXIT_CRITICAL(&mux); }
    }
};
class ConfigCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        hg::Config n;
        if (!hg::unpack_config(v.data(), v.length(), n)) return;
        portENTER_CRITICAL(&mux); pendingCfg = n; havePendingCfg = true; portEXIT_CRITICAL(&mux);
    }
};
class ServerCb : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* s, NimBLEConnInfo&) override {
        if (s->getConnectedCount() < CONFIG_BT_NIMBLE_MAX_CONNECTIONS) NimBLEDevice::startAdvertising();
    }
    void onDisconnect(NimBLEServer*, NimBLEConnInfo&, int) override { NimBLEDevice::startAdvertising(); }
};

static const char* ST_NAME[] = {"homing", "in", "out", "going out", "going in", "LOST"};
static void publish(bool notify) {
    uint8_t b[8]; hg::pack_state(ctl, b);
    chState->setValue(b, 8);
    if (notify) chState->notify();
}
static void saveConfig() {
    uint8_t b[6]; hg::pack_config(ctl.cfg, b);
    prefs.begin("hanger", false); prefs.putBytes("cfg", b, 6); prefs.end();
    chConfig->setValue(b, 6);
}
static void status() {
    Serial.printf("%s | pos %.1f° -> %.1f° | presence %d%s | hall %d | out %.1f° park %.1f° speed %u°/s flags %u\n",
                  ST_NAME[ctl.st], hg::steps_deci(ctl.m.pos) / 10.0, hg::steps_deci(ctl.m.target) / 10.0, ctl.presence,
                  ctl.manual ? " (overridden)" : "", hall(), ctl.cfg.out_deci / 10.0, ctl.cfg.park_deci / 10.0,
                  ctl.cfg.speed, ctl.cfg.flags);
}
// Serial: o out, i in, t toggle, h home, s status, c <out_deci> <park_deci> <speed> <flags>
static void serialCommand(String line) {
    line.trim();
    if (line.isEmpty()) return;
    char c = line[0];
    if (c == 'o') ctl.command(1, hall());
    else if (c == 'i') ctl.command(2, hall());
    else if (c == 't') ctl.command(3, hall());
    else if (c == 'h') ctl.command(4, hall());
    else if (c == 'c') {
        unsigned o, p, s, f;
        if (sscanf(line.c_str() + 1, "%u %u %u %u", &o, &p, &s, &f) == 4) {
            uint8_t b[6] = {(uint8_t)o, (uint8_t)(o >> 8), (uint8_t)p, (uint8_t)(p >> 8), (uint8_t)s, (uint8_t)f};
            hg::Config n; hg::unpack_config(b, 6, n); ctl.set_config(n); saveConfig();
        } else Serial.println("c <out x10> <park x10> <speed °/s> <flags>   e.g. c 1100 30 18 5");
    }
    status();
}

void setup() {
    for (int i = 0; i < 4; i++) pinMode(COIL[i], OUTPUT);
    coilsOff();
    pinMode(PIN_HALL, INPUT_PULLUP); // the A3144 only pulls down: the pull-up keeps the pin at 3V3, never 5 V
    pinMode(PIN_BTN, INPUT_PULLDOWN); // reads "not touched" if the sensor is unplugged
    Serial.begin(115200);
    Serial.setTimeout(30);          // a half-typed line must not stall the motor for long

    prefs.begin("hanger", true);
    uint8_t b[6];
    if (prefs.getBytesLength("cfg") == 6 && prefs.getBytes("cfg", b, 6) == 6) hg::unpack_config(b, 6, ctl.cfg);
    prefs.end();

    NimBLEDevice::init("Hanger");
    NimBLEServer* server = NimBLEDevice::createServer();
    server->setCallbacks(new ServerCb());
    NimBLEService* svc = server->createService(SVC_UUID);
    chState = svc->createCharacteristic(STATE_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
    svc->createCharacteristic(CMD_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR)->setCallbacks(new CmdCb());
    chConfig = svc->createCharacteristic(CONFIG_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::WRITE);
    chConfig->setCallbacks(new ConfigCb());
    std::string info = "hanger " FW_VERSION " 28byj48 mac=" + NimBLEDevice::getAddress().toString();
    svc->createCharacteristic(INFO_UUID, NIMBLE_PROPERTY::READ)->setValue(info);
    hg::pack_config(ctl.cfg, b); chConfig->setValue(b, 6);
    svc->start();
    NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
    adv->addServiceUUID(SVC_UUID);
    adv->setName("Hanger");
    NimBLEDevice::startAdvertising();

    // Passive scan for the light bar, every advert (duplicates on), 30 % radio duty so our own links stay snappy.
    NimBLEScan* scan = NimBLEDevice::getScan();
    scan->setScanCallbacks(new ScanCb(), true);
    scan->setActiveScan(false);
    scan->setInterval(100); scan->setWindow(30);
    scan->setMaxResults(0);
    scan->start(0, false, true);

    ctl.begin(hall());
    publish(false);
    Serial.println(info.c_str());
}

void loop() {
    static uint32_t nextStepUs = 0, idleSinceMs = 0, lastPubMs = 0, btnMs = 0;
    static bool btnWas = false;
    static hg::St lastSt = hg::HOMING; static int8_t lastPresence = -1; static bool lastManual = false;
    uint32_t now = millis();

    // 1. the motor: one step whenever it is due
    if (!ctl.m.idle()) {
        idleSinceMs = now;
        uint32_t us = micros();
        if ((int32_t)(us - nextStepUs) >= 0) {
            uint32_t wait;
            if (!coilsOn) { coils(ctl.m.pos); delay(5); us = micros(); }   // re-energise on the current phase first
            if (ctl.m.next(wait)) { coils(ctl.m.pos); ctl.on_step(hall()); nextStepUs = us + wait; }
        }
    } else {
        ctl.arrived(hall());
        if (ctl.m.idle() && coilsOn && now - idleSinceMs > 300) coilsOff();   // the gearbox holds the arm, no hum
    }

    // 2. button (debounced, acts on press)
    bool btn = digitalRead(PIN_BTN) == HIGH;
    if (btn != btnWas && now - btnMs > 30) {
        btnWas = btn; btnMs = now;
        if (btn) ctl.press();
    }

    // 3. light bar presence
    int8_t p = advPresence;
    if (p >= 0 && now - advMs > PRESENCE_TIMEOUT_MS) { advPresence = p = -1; }
    ctl.set_presence(p);

    // 4. BLE writes
    uint8_t cmd; hg::Config cfg; bool hc;
    portENTER_CRITICAL(&mux);
    cmd = pendingCmd; pendingCmd = 0; cfg = pendingCfg; hc = havePendingCfg; havePendingCfg = false;
    portEXIT_CRITICAL(&mux);
    if (cmd) ctl.command(cmd, hall());
    if (hc) { ctl.set_config(cfg); saveConfig(); }

    // 5. serial
    if (Serial.available()) serialCommand(Serial.readStringUntil('\n'));

    // 6. state out: on every change, and 4x a second while moving
    bool changed = ctl.st != lastSt || ctl.presence != lastPresence || ctl.manual != lastManual;
    if (changed || (!ctl.m.idle() && now - lastPubMs > 250)) {
        publish(true); lastPubMs = now;
        if (changed) { status(); lastSt = ctl.st; lastPresence = ctl.presence; lastManual = ctl.manual; }
    }
}
