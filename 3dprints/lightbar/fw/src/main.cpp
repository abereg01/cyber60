// Monitor light bar, ESP32-C3. SK6812 RGBW strip on one data pin (via a 74AHCT125 level shifter), BLE peripheral,
// and (since 0.3.0) an LD2410C presence radar on UART1 with the "are you at the desk" logic.
// Protocol: ../BLE-SPEC.md. Pure logic, host-tested: light.h (colour), ld2410.h (radar frames), presence.h (rules).
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <Adafruit_NeoPixel.h>
#include <Preferences.h>
#include <stdarg.h>
#include "light.h"
#include "ld2410.h"
#include "presence.h"

#define STR2(x) #x
#define STR(x) STR2(x)
#define FW_VERSION "0.3.1"
#define UUID(n) "6c7b" n "-8a3e-4f5e-9d2b-4c1ee1b0a001"
static const char* SVC_UUID = UUID("0001");
static const char* STATE_UUID = UUID("0002");
static const char* STEP_UUID = UUID("0003");
static const char* CONFIG_UUID = UUID("0004");
static const char* INFO_UUID = UUID("0005");
static const char* PSTATUS_UUID = UUID("0006");
static const char* PCONFIG_UUID = UUID("0007");
static const char* PCMD_UUID = UUID("0008");
static const char* LOG_UUID = UUID("0009");
static const char* GATES_UUID = UUID("000a");

// Data pin to the level shifter (74AHCT125) and on to the strip's DIN. GPIO0 is not a strapping pin.
#ifndef LB_DATA_PIN
#define LB_DATA_PIN 0
#endif
#ifndef LB_ORDER
#define LB_ORDER (NEO_GRBW + NEO_KHZ800)   // SK6812 RGBW is normally GRBW; if red and green swap, use NEO_RGBW
#endif
// Radar (C3-Zero: GP3, GP4, GP5). GPIO2/8/9 are strapping pins: never use them.
#ifndef LB_RADAR_RX
#define LB_RADAR_RX 3   // <- radar TX
#endif
#ifndef LB_RADAR_TX
#define LB_RADAR_TX 4   // -> radar RX
#endif
#ifndef LB_RADAR_OUT
#define LB_RADAR_OUT 5  // <- radar OUT (shown in the status only; the logic uses the serial frames)
#endif

static Adafruit_NeoPixel strip(LB_LEDS, LB_DATA_PIN, LB_ORDER);

static lb::State state;
static lb::Config config;
static float cur[4] = {0, 0, 0, 0};   // what the pins show now (0..1), eased towards the target
static lb::Out target;
static Preferences prefs;
static NimBLECharacteristic *chState, *chConfig, *chPStatus, *chPConfig, *chLog, *chGates, *chInfo;
static volatile bool notifyDirty = false;
static uint32_t lastChangeMs = 0, lastNotifyMs = 0;
static bool savePending = false;

// ---------------------------------------------------------------- presence
// Flags in the presence config. Only the broadcast (2) is on by default: the Shelly plug and the headphone
// hanger listen to it. The light/dim/lock actions only log until pconfig turns them on.
enum : uint8_t { PF_LIGHT = 1, PF_SHELLY = 2, PF_DIM = 4, PF_LOCK = 8 };
struct PConfig { uint16_t away_s = 300; uint8_t warn_s = 30; uint16_t zone_cm = 150; uint8_t flags = PF_SHELLY; };
static PConfig pcfg;
static pr::Presence presence;
static ld::Parser parser;
static HardwareSerial radar(1);
static uint32_t lastReportMs = 0;
static float presenceScale = 1.0f;     // the warning dims the bar
static bool offByPresence = false;     // we switched the light off, so arriving may switch it on
static uint8_t bthomeId = 0;           // BTHome packet id, bumped on every change
static bool bthomeShown = true;        // what the advertisement says now: present?
static bool advDirty = true;

static void pack_pconfig(const PConfig& c, uint8_t* b) {
    b[0] = c.away_s & 0xFF; b[1] = c.away_s >> 8; b[2] = c.warn_s;
    b[3] = c.zone_cm & 0xFF; b[4] = c.zone_cm >> 8; b[5] = c.flags;
}
static bool unpack_pconfig(const uint8_t* b, size_t n, PConfig& c) {
    if (n != 6) return false;
    c.away_s = constrain((uint16_t)(b[0] | b[1] << 8), (uint16_t)30, (uint16_t)7200);
    c.warn_s = constrain(b[2], (uint8_t)5, (uint8_t)120);
    c.zone_cm = constrain((uint16_t)(b[3] | b[4] << 8), (uint16_t)50, (uint16_t)600);
    c.flags = b[5] & 0x0F;
    return true;
}
static void apply_pconfig() {
    presence.cfg.away_s = pcfg.away_s; presence.cfg.warn_s = pcfg.warn_s; presence.cfg.zone_cm = pcfg.zone_cm;
}

// ---- the log: the last few lines, readable over BLE and printed on USB serial
static const int LOG_LINES = 12;
static char logBuf[LOG_LINES][44];
static int logHead = 0, logCount = 0;
static bool logDirty = false;
static void logf(const char* fmt, ...) {
    char msg[36];
    va_list ap; va_start(ap, fmt); vsnprintf(msg, sizeof msg, fmt, ap); va_end(ap);
    uint32_t s = millis() / 1000;
    snprintf(logBuf[logHead], sizeof logBuf[0], "%02lu:%02lu:%02lu %s", (unsigned long)(s / 3600 % 100),
             (unsigned long)(s / 60 % 60), (unsigned long)(s % 60), msg);
    Serial.println(logBuf[logHead]);
    logHead = (logHead + 1) % LOG_LINES;
    if (logCount < LOG_LINES) logCount++;
    logDirty = true;
}
static void publishLog() {
    std::string s;
    for (int i = 0; i < logCount; i++) {
        s += logBuf[(logHead - logCount + i + LOG_LINES) % LOG_LINES];
        s += '\n';
    }
    chLog->setValue(s);
}

// ---- radar commands: a small queue, sent one at a time with a gap (the radar needs time between them)
struct RCmd { uint16_t cmd; uint8_t val[2]; uint8_t n; uint16_t gap_ms; };
static RCmd rq[12];
static int rqHead = 0, rqLen = 0;
static uint32_t rqNext = 0;
static void rpush(uint16_t cmd, int32_t v = -1, uint16_t gap_ms = 150) {
    if (rqLen >= 12) return;
    RCmd& c = rq[(rqHead + rqLen++) % 12];
    c.cmd = cmd; c.n = v < 0 ? 0 : 2; c.val[0] = v & 0xFF; c.val[1] = (v >> 8) & 0xFF; c.gap_ms = gap_ms;
}
static void radar_init() {   // engineering mode is lost at every radar power-up: ask again
    rpush(ld::CMD_ENABLE_CONFIG, 0x0001);
    rpush(ld::CMD_ENGINEERING_ON);
    rpush(ld::CMD_END_CONFIG);
}
static void radar_admin(uint16_t cmd, uint16_t value) {   // settings that only apply after a radar restart
    rpush(ld::CMD_ENABLE_CONFIG, 0x0001);
    rpush(cmd, value);
    rpush(ld::CMD_RESTART, -1, 2500);
    radar_init();
}
static void radar_pump(uint32_t now) {
    if (!rqLen || (int32_t)(now - rqNext) < 0) return;
    RCmd& c = rq[rqHead];
    uint8_t buf[16];
    size_t n = ld::command(c.cmd, c.n ? c.val : nullptr, c.n, buf);
    radar.write(buf, n);
    rqNext = now + c.gap_ms;
    rqHead = (rqHead + 1) % 12; rqLen--;
}

// ---------------------------------------------------------------- light
static void retarget() {
    target = lb::compute(state, config);
    target.r *= presenceScale; target.g *= presenceScale; target.b *= presenceScale; target.w *= presenceScale;
}

static void changed() {  // call after any state change, from the loop task only
    retarget();
    notifyDirty = true;
    savePending = true;
    lastChangeMs = millis();
}

static void publishState() {
    uint8_t b[8];
    lb::pack_state(state, b);
    chState->setValue(b, 8);
}

// ---- BLE advertisement: our service UUID, plus a BTHome v2 "presence" object for the Shelly plug
static void updateAdvertising() {
    NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
    NimBLEAdvertisementData ad, sr;
    ad.setFlags(BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP);
    ad.addServiceUUID(NimBLEUUID(SVC_UUID));
    if (pcfg.flags & PF_SHELLY) {
        // BTHome v2, not encrypted: device info 0x40, packet id (0x00), presence (0x25) 0/1
        const uint8_t sd[5] = {0x40, 0x00, bthomeId, 0x25, (uint8_t)(bthomeShown ? 1 : 0)};
        ad.setServiceData(NimBLEUUID((uint16_t)0xFCD2), sd, sizeof sd);
    }
    sr.setName("Lightbar");
    if (adv->isAdvertising()) NimBLEDevice::stopAdvertising();
    adv->setAdvertisementData(ad);
    adv->setScanResponseData(sr);
    NimBLEDevice::startAdvertising();
}
static void setBroadcast(bool present) {
    if (bthomeShown == present) return;
    bthomeShown = present; bthomeId++; advDirty = true;
}

// BLE callbacks run on the NimBLE task: only queue work here, apply it in loop().
static portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
static lb::State pendingState; static bool havePendingState = false;
static int32_t pendingDelta[4] = {0, 0, 0, 0}; static bool pendingToggle = false;
static lb::Config pendingConfig; static bool havePendingConfig = false;
static PConfig pendingP; static bool havePendingP = false;
static uint8_t pendingCmd = 0; static uint16_t pendingArg = 0;

class StateCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        lb::State s;
        if (!lb::unpack_state(v.data(), v.length(), s)) return;
        portENTER_CRITICAL(&mux); pendingState = s; havePendingState = true; portEXIT_CRITICAL(&mux);
    }
};
class StepCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        if (v.length() != 3) return;
        uint8_t t = v.data()[0];
        int16_t d = (int16_t)(v.data()[1] | v.data()[2] << 8);
        portENTER_CRITICAL(&mux);
        if (t == 4) pendingToggle = !pendingToggle;
        else if (t < 4) pendingDelta[t] += d;
        portEXIT_CRITICAL(&mux);
    }
};
class ConfigCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        lb::Config n;
        if (!lb::unpack_config(v.data(), v.length(), n)) return;
        portENTER_CRITICAL(&mux); pendingConfig = n; havePendingConfig = true; portEXIT_CRITICAL(&mux);
    }
};
class PConfigCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        PConfig n;
        if (!unpack_pconfig(v.data(), v.length(), n)) return;
        portENTER_CRITICAL(&mux); pendingP = n; havePendingP = true; portEXIT_CRITICAL(&mux);
    }
};
class PCmdCb : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        auto v = c->getValue();
        if (v.length() < 1) return;
        portENTER_CRITICAL(&mux);
        pendingCmd = v.data()[0];
        pendingArg = v.length() >= 3 ? (uint16_t)(v.data()[1] | v.data()[2] << 8) : 0;
        portEXIT_CRITICAL(&mux);
    }
};
class ServerCb : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* s, NimBLEConnInfo&) override {
        if (s->getConnectedCount() < CONFIG_BT_NIMBLE_MAX_CONNECTIONS) NimBLEDevice::startAdvertising();
        notifyDirty = true;  // give the new subscriber the current state
    }
    void onDisconnect(NimBLEServer*, NimBLEConnInfo&, int) override { NimBLEDevice::startAdvertising(); }
};

static void loadSaved() {
    prefs.begin("lightbar", true);
    uint8_t b[8]; uint8_t cb[4]; uint8_t pb[6];
    if (prefs.getBytes("state", b, 8) == 8) lb::unpack_state(b, 8, state);
    if (prefs.getBytes("config", cb, 4) == 4) lb::unpack_config(cb, 4, config);
    if (prefs.getBytes("presence", pb, 6) == 6) unpack_pconfig(pb, 6, pcfg);
    prefs.end();
    apply_pconfig();
}
static void save() {
    uint8_t b[8], cb[4], pb[6];
    lb::pack_state(state, b); lb::pack_config(config, cb); pack_pconfig(pcfg, pb);
    prefs.begin("lightbar", false);
    prefs.putBytes("state", b, 8); prefs.putBytes("config", cb, 4); prefs.putBytes("presence", pb, 6);
    prefs.end();
}

// ---- what the presence events do. With only flag 2 (the default) they broadcast and write the log.
static void onPresence(pr::Event e, uint32_t now) {
    const char* would = (pcfg.flags & (PF_LIGHT | PF_SHELLY | PF_DIM)) ? "" : " (log only)";
    switch (e) {
        case pr::WARN:
            logf("warning: quiet %lus%s", (unsigned long)(presence.quiet_ms(now) / 1000), would);
            if (pcfg.flags & PF_DIM) { presenceScale = 0.3f; retarget(); }
            break;
        case pr::CANCELLED:
            logf("still here: cancelled");
            if (presenceScale != 1.0f) { presenceScale = 1.0f; retarget(); }
            break;
        case pr::LEFT:
            logf("away%s", would);
            presenceScale = 1.0f;
            if ((pcfg.flags & PF_LIGHT) && state.on) { state.on = 0; offByPresence = true; changed(); }
            else retarget();
            if (pcfg.flags & PF_SHELLY) setBroadcast(false);
            if (pcfg.flags & PF_LOCK) logf("lock: needs the dock (todo)");
            break;
        case pr::ARRIVED:
            logf("arrived");
            presenceScale = 1.0f;
            if ((pcfg.flags & PF_LIGHT) && offByPresence && !state.on) { state.on = 1; changed(); }
            else retarget();
            offByPresence = false;
            setBroadcast(true);
            break;
        default: break;
    }
}

static void publishPresence(uint32_t now) {
    const ld::Report& r = parser.report();
    uint16_t near = ld::nearest_cm(r);
    uint32_t quiet = presence.quiet_ms(now) / 1000;
    if (quiet > 65535) quiet = 65535;
    uint8_t b[16] = {0};
    b[0] = presence.state();
    b[1] = (presence.radar_ok(now) ? 1 : 0) | (presence.radar_sees() ? 2 : 0) | (pcfg.flags ? 4 : 0) |
           (digitalRead(LB_RADAR_OUT) ? 8 : 0);
    b[2] = r.state;
    b[4] = near & 0xFF; b[5] = near >> 8;
    b[6] = r.move_e; b[7] = r.still_e;
    b[8] = quiet & 0xFF; b[9] = quiet >> 8;
    uint32_t n = parser.reports(); memcpy(b + 10, &n, 4);
    uint16_t bad = parser.bad() > 65535 ? 65535 : (uint16_t)parser.bad(); memcpy(b + 14, &bad, 2);
    chPStatus->setValue(b, 16);
    uint8_t g[20] = {0};
    g[0] = r.max_move_gate; g[1] = r.max_still_gate;
    memcpy(g + 2, r.move_gate, 9); memcpy(g + 11, r.still_gate, 9);
    chGates->setValue(g, 20);
}

void setup() {
    pinMode(LB_DATA_PIN, OUTPUT); digitalWrite(LB_DATA_PIN, LOW);
    pinMode(LB_RADAR_OUT, INPUT_PULLDOWN);
    strip.begin(); strip.clear(); strip.show();
    Serial.begin(115200);
    radar.begin(256000, SERIAL_8N1, LB_RADAR_RX, LB_RADAR_TX);
    loadSaved();
    retarget();

    NimBLEDevice::init("Lightbar");
    NimBLEServer* server = NimBLEDevice::createServer();
    server->setCallbacks(new ServerCb());
    NimBLEService* svc = server->createService(SVC_UUID);
    chState = svc->createCharacteristic(STATE_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::NOTIFY);
    chState->setCallbacks(new StateCb());
    NimBLECharacteristic* chStep = svc->createCharacteristic(STEP_UUID, NIMBLE_PROPERTY::WRITE_NR);
    chStep->setCallbacks(new StepCb());
    chConfig = svc->createCharacteristic(CONFIG_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::WRITE);
    chConfig->setCallbacks(new ConfigCb());
    chInfo = svc->createCharacteristic(INFO_UUID, NIMBLE_PROPERTY::READ);
    chPStatus = svc->createCharacteristic(PSTATUS_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
    chPConfig = svc->createCharacteristic(PCONFIG_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::WRITE);
    chPConfig->setCallbacks(new PConfigCb());
    NimBLECharacteristic* chPCmd = svc->createCharacteristic(PCMD_UUID, NIMBLE_PROPERTY::WRITE);
    chPCmd->setCallbacks(new PCmdCb());
    chLog = svc->createCharacteristic(LOG_UUID, NIMBLE_PROPERTY::READ);
    chGates = svc->createCharacteristic(GATES_UUID, NIMBLE_PROPERTY::READ);
    std::string info = std::string("lightbar " FW_VERSION " sk6812-rgbw n=" STR(LB_LEDS) " radar=ld2410c mac=") +
                       NimBLEDevice::getAddress().toString();
    chInfo->setValue(info);
    publishState();
    uint8_t cb[4]; lb::pack_config(config, cb); chConfig->setValue(cb, 4);
    uint8_t pb[6]; pack_pconfig(pcfg, pb); chPConfig->setValue(pb, 6);
    svc->start();
    updateAdvertising(); advDirty = false;
    Serial.println(info.c_str());
    logf("up %s flags=%u", FW_VERSION, pcfg.flags);
    rqNext = millis() + 1000;   // give the radar a second to boot
    radar_init();
}

void loop() {
    static uint32_t lastTick = 0, lastPublish = 0, lastStats = 0;
    uint32_t now = millis();

    // 0. radar bytes, every pass (256000 baud fills the buffer quickly)
    while (radar.available()) {
        int k = parser.feed((uint8_t)radar.read());
        if (k == 1) {
            lastReportMs = now;
            presence.radar(now, parser.report().state, ld::nearest_cm(parser.report()));
        } else if (k == 2 && parser.ack().status != 0) {
            logf("radar nak cmd %04x", parser.ack().cmd);
        }
    }
    radar_pump(now);

    if (now - lastTick < 10) { delay(1); return; }   // 100 Hz
    uint32_t dt = now - lastTick; lastTick = now;

    // 1. apply what BLE queued
    lb::State ps; int32_t dl[4]; bool tog, hs, hc, hp; lb::Config pc; PConfig pp; uint8_t cmd; uint16_t arg;
    portENTER_CRITICAL(&mux);
    ps = pendingState; hs = havePendingState; havePendingState = false;
    memcpy(dl, pendingDelta, sizeof dl); memset(pendingDelta, 0, sizeof pendingDelta);
    tog = pendingToggle; pendingToggle = false;
    pc = pendingConfig; hc = havePendingConfig; havePendingConfig = false;
    pp = pendingP; hp = havePendingP; havePendingP = false;
    cmd = pendingCmd; arg = pendingArg; pendingCmd = 0;
    portEXIT_CRITICAL(&mux);
    bool any = false, byHand = false;
    if (hs) { state = ps; any = byHand = true; }
    for (uint8_t t = 0; t < 4; t++)
        if (dl[t]) { lb::apply_step(state, t, (int16_t)constrain(dl[t], -32768, 32767)); any = byHand = true; }
    if (tog) { lb::apply_step(state, 4, 0); any = byHand = true; }
    if (hc) { config = pc; uint8_t cb[4]; lb::pack_config(config, cb); chConfig->setValue(cb, 4); any = true; }
    if (byHand) { offByPresence = false; presence.activity(now); }   // touching the light = you are here
    if (any) changed();
    if (hp) {
        bool shellyChanged = (pp.flags ^ pcfg.flags) & PF_SHELLY;
        pcfg = pp; apply_pconfig();
        uint8_t pb[6]; pack_pconfig(pcfg, pb); chPConfig->setValue(pb, 6);
        savePending = true; lastChangeMs = now;
        if (!(pcfg.flags & PF_DIM) && presenceScale != 1.0f) { presenceScale = 1.0f; retarget(); }
        if (shellyChanged) { bthomeShown = presence.state() != pr::AWAY; bthomeId++; advDirty = true; }
        logf("cfg away=%u warn=%u zone=%u f=%u", pcfg.away_s, pcfg.warn_s, pcfg.zone_cm, pcfg.flags);
    }
    switch (cmd) {
        case 1: presence.activity(now); break;                                       // a key, the knob
        case 2: if (arg) { presence.stay_until(now + arg * 60000UL); logf("stay %u min", arg); }
                else { presence.stay_off(); logf("stay off"); } break;
        case 3: presence.leave_now(now); logf("leave now"); break;
        case 4: radar_admin(ld::CMD_BLUETOOTH, 0x0000); logf("radar bluetooth off"); break;
        case 5: radar_admin(ld::CMD_BLUETOOTH, 0x0001); logf("radar bluetooth on"); break;
        case 6: radar_admin(ld::CMD_RESOLUTION, 0x0001); logf("radar gates 0.2 m"); break;
        case 7: radar_admin(ld::CMD_RESOLUTION, 0x0000); logf("radar gates 0.75 m"); break;
        case 8: rpush(ld::CMD_ENABLE_CONFIG, 0x0001); rpush(ld::CMD_RESTART, -1, 2500); radar_init();
                logf("radar restart"); break;
        default: break;
    }

    // 2. presence
    pr::Event ev = presence.tick(now);
    if (ev != pr::NONE) onPresence(ev, now);
    if (advDirty) { advDirty = false; updateAdvertising(); }

    // 3. ease towards the target (fade_ms to cross the full range), then draw
    float step = config.fade_ms ? (float)dt / config.fade_ms : 1.0f;
    const float tg[4] = {target.r, target.g, target.b, target.w};
    static float err[4] = {0, 0, 0, 0};   // temporal dithering: the strip has only 8 bits
    static uint8_t shown[4] = {0, 0, 0, 0};
    uint8_t px[4];
    for (int i = 0; i < 4; i++) {
        float d = tg[i] - cur[i];
        if (fabsf(d) <= step) cur[i] = tg[i]; else cur[i] += d > 0 ? step : -step;
        float v = cur[i] * 255.0f + err[i];
        float q = floorf(v + 0.5f);
        if (q > 255) q = 255;
        if (q < 0) q = 0;
        err[i] = (cur[i] == 0.0f) ? 0.0f : constrain(v - q, -0.5f, 0.5f);
        px[i] = (uint8_t)q;
    }
    if (memcmp(px, shown, 4) != 0) {     // only talk to the strip when something changed
        memcpy(shown, px, 4);
        strip.fill(strip.Color(px[0], px[1], px[2], px[3]));
        strip.show();
    }

    // 4. notify subscribers, at most 20 per second; presence status twice a second
    if (notifyDirty && now - lastNotifyMs >= 50) {
        notifyDirty = false; lastNotifyMs = now;
        publishState();
        chState->notify();
    }
    if (now - lastPublish >= 500) {
        lastPublish = now;
        publishPresence(now);
        chPStatus->notify();
        if (logDirty) { logDirty = false; publishLog(); }
    }
    if (now - lastStats >= 60000) {     // serial only: radar health once a minute
        lastStats = now;
        Serial.printf("radar: %lu frames, %lu bad, last %lums ago, presence %u\n", (unsigned long)parser.reports(),
                      (unsigned long)parser.bad(), (unsigned long)(now - lastReportMs), presence.state());
    }
    // 5. save 2 s after the last change
    if (savePending && now - lastChangeMs >= 2000) { savePending = false; save(); }
}
