// Headphone hanger logic, no Arduino in here: host-tested by test/test_hanger.cpp.
// Positions are motor half-steps; 0 = parked, positive = towards "out".
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <math.h>
#include <stdlib.h>

namespace hg {

// 28BYJ-48: 4076 half-steps per output turn (its gearbox is 63.68:1, not 64), pinion 16 -> ring 52.
constexpr float STEPS_PER_DEG = 4076.0f * 52 / 16 / 360;   // 36.80
inline int32_t deg_steps(float deg) { return (int32_t)lroundf(deg * STEPS_PER_DEG); }
inline int16_t steps_deci(int32_t s) { return (int16_t)lroundf(s * 10 / STEPS_PER_DEG); }

// Trapezoid move. Call next() once per step: it takes the step and says how long to wait before the next one.
struct Mover {
    int32_t pos = 0, target = 0;
    float v = 0;                               // steps/s, signed
    float vmax = 660, acc = 1320, vmin = 120;  // vmin: start/stop speed, the 28BYJ-48 starts there without a ramp
    bool idle() const { return pos == target && v == 0; }
    // Returns the step taken (+1/-1), or 0 when standing at the target. wait_us: time to the next call.
    int8_t next(uint32_t& wait_us) {
        int32_t d = target - pos;
        int8_t want = d > 0 ? 1 : d < 0 ? -1 : 0;
        int8_t dir = v > 0 ? 1 : v < 0 ? -1 : 0;
        float s = fabsf(v);
        if (dir == 0) {                                         // standing
            if (want == 0) { wait_us = 0; return 0; }
            dir = want; s = vmin;
        } else if (dir != want || (float)(d * dir) <= s * s / (2 * acc)) {   // wrong way, or inside the stop distance
            if (s <= vmin) {
                if (want == 0) { v = 0; wait_us = 0; return 0; }
                dir = want;                                     // slow enough to turn round
            } else {
                s = sqrtf(fmaxf(s * s - 2 * acc, vmin * vmin));
            }
        } else {
            s = sqrtf(fminf(s * s + 2 * acc, vmax * vmax));
        }
        v = dir * s; pos += dir; wait_us = (uint32_t)(1e6f / s);
        return dir;
    }
};

enum St : uint8_t { HOMING = 0, IN = 1, OUT = 2, GOING_OUT = 3, GOING_IN = 4, LOST = 5 };
enum Flag : uint8_t { F_FOLLOW = 1, F_REVERSE = 2, F_HALL_LOW = 4 };

constexpr uint16_t OUT_MAX_DECI = 1140;  // hanger.py: the pan's opening lets the arm 4° past out (STOP_EXTRA)
struct Config {
    uint16_t out_deci = 1100;   // out position, degrees x10 from parked (the pan's opening allows OUT_MAX_DECI)
    uint16_t park_deci = 30;    // how far past the Hall switch point the arm parks, degrees x10
    uint8_t speed = 18;         // arm degrees per second (3..25; 25 is about the 28BYJ-48's limit)
    uint8_t flags = F_FOLLOW | F_HALL_LOW;   // 5 by default (the A3144 pulls low on the magnet). 1 follow the light bar's presence, 2 motor turns the other way, 4 Hall output is active low
};
inline void pack_config(const Config& c, uint8_t* b) {
    b[0] = c.out_deci; b[1] = c.out_deci >> 8; b[2] = c.park_deci; b[3] = c.park_deci >> 8; b[4] = c.speed; b[5] = c.flags;
}
inline bool unpack_config(const uint8_t* b, size_t n, Config& c) {
    if (n != 6) return false;
    uint16_t o = b[0] | b[1] << 8, p = b[2] | b[3] << 8;
    c.out_deci = o < 100 ? 100 : o > OUT_MAX_DECI ? OUT_MAX_DECI : o;
    c.park_deci = p > 200 ? 200 : p;
    c.speed = b[4] < 3 ? 3 : b[4] > 25 ? 25 : b[4];
    c.flags = b[5] & 7;
    return true;
}

// The light bar's BTHome v2 service data (UUID 0xFCD2): 40 00 <packet id> 25 <0/1>. Returns 1, 0, or -1 (not presence).
inline int8_t parse_bthome(const uint8_t* d, size_t n) {
    if (n < 3 || (d[0] & 0xE1) != 0x40) return -1;   // v2, not encrypted
    for (size_t i = 1; i + 1 < n;) {
        if (d[i] == 0x00) i += 2;                    // packet id
        else if (d[i] == 0x25) return d[i + 1] ? 1 : 0;
        else return -1;
    }
    return -1;
}

constexpr float SEEK_EXTRA = 25;  // past "parked" without seeing the magnet: look this much further, then give up
constexpr float CLEAR_DEG = 40;   // homing with the magnet on the sensor (or after LOST): move out this far first
constexpr uint8_t EDGE_STEPS = 8; // the Hall must stay on this many steps (0.2°) to count: blips are ignored

struct Controller {
    Config cfg; Mover m;
    St st = HOMING;
    int8_t presence = -1;   // -1 no word from the light bar, 0 away, 1 at the desk
    bool manual = false;    // a press or command overrode presence; cleared when you leave
    bool hallWas = false, sawEdge = false, clearing = false, armed = false;
    int32_t riseAt = 0; uint8_t highCount = 0;

    void apply_speed() { m.vmax = cfg.speed * STEPS_PER_DEG; m.acc = m.vmax * 2; }   // full speed in half a second
    void begin(bool hall) { apply_speed(); hallWas = hall; home(hall); }
    // clear = back off first: the magnet is on the sensor (so the zero is always the same edge), or we were LOST
    // and may be past the magnet. Otherwise seek inwards at most the whole swing + SEEK_EXTRA.
    void home(bool clear) {
        st = HOMING; sawEdge = false; clearing = clear;
        m.target = m.pos + (clear ? deg_steps(CLEAR_DEG) : -deg_steps(cfg.out_deci / 10.0f + SEEK_EXTRA));
    }
    bool is_out() const { return st == OUT || st == GOING_OUT; }
    void go(bool out) {
        if (st == HOMING || st == LOST) return;
        if (out) { st = GOING_OUT; m.target = deg_steps(cfg.out_deci / 10.0f); }
        else { st = GOING_IN; sawEdge = false; m.target = 0; }
    }
    void follow() {
        if ((cfg.flags & F_FOLLOW) && !manual && presence >= 0 && (presence == 1) != is_out()) go(presence == 1);
    }

    // After every step, with the Hall sensor (true = magnet seen).
    // Only the edge met while moving in is the reference.
    void on_step(bool hall) {
        if (!hall || m.v >= 0) { hallWas = hall; armed = false; return; }
        if (!hallWas) { riseAt = m.pos; highCount = 0; armed = true; }
        hallWas = true;
        if (!armed || ++highCount < EDGE_STEPS) return;
        armed = false; sawEdge = true;
        m.pos = deg_steps(cfg.park_deci / 10.0f) + (m.pos - riseAt);   // re-zero: lost steps and hand pushes are forgotten
        if (st == HOMING) { st = GOING_IN; m.target = 0; }
    }
    // When the mover has stopped at its target.
    void arrived(bool hall) {
        switch (st) {
        case HOMING:
            if (clearing && !hall) { clearing = false; m.target = m.pos - deg_steps(CLEAR_DEG + SEEK_EXTRA); }
            else st = LOST;               // never found the magnet: stop, coils off, wait for a press
            break;
        case GOING_IN:
            if (sawEdge || hall) { st = IN; follow(); }
            else { st = HOMING; clearing = false; m.target = m.pos - deg_steps(SEEK_EXTRA); }
            break;
        case GOING_OUT: st = OUT; break;
        default: break;
        }
    }
    void press() {
        if (st == LOST) { home(true); return; }
        if (st == HOMING) return;
        manual = true; go(!is_out());
    }
    // BLE/serial: 1 out, 2 in, 3 toggle, 4 home. Out/in/toggle count as a press (override until you leave).
    void command(uint8_t c, bool hall) {
        if (c == 4) { home(hall || st == LOST); return; }
        if (c == 3) { press(); return; }
        if (c == 1 || c == 2) { manual = true; go(c == 1); }
    }
    void set_presence(int8_t p) {
        if (p == presence) return;
        presence = p;
        if (p == 0) manual = false;
        if (st == IN || st == OUT || st == GOING_IN || st == GOING_OUT) follow();
    }
    void set_config(const Config& c) {
        bool moved = c.out_deci != cfg.out_deci;
        cfg = c; apply_speed();
        if (moved && is_out()) go(true);
    }
};

// State characteristic, 8 bytes: state, presence (0xFF unknown), manual, flags, position and target (degrees x10, i16).
inline void pack_state(const Controller& c, uint8_t* b) {
    int16_t p = steps_deci(c.m.pos), t = steps_deci(c.m.target);
    b[0] = c.st; b[1] = (uint8_t)c.presence; b[2] = c.manual; b[3] = c.cfg.flags;
    b[4] = p; b[5] = (uint16_t)p >> 8; b[6] = t; b[7] = (uint16_t)t >> 8;
}

}  // namespace hg
