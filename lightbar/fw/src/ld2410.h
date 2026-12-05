// Hi-Link LD2410C presence radar: the serial protocol, no Arduino code (host-tested).
//
// UART 256000 baud 8N1, 3.3 V logic. Two kinds of frame, both little-endian:
//   report (the radar talks):  F4 F3 F2 F1 | len(2) | data[len] | F8 F7 F6 F5
//     data = type (0x02 basic, 0x01 engineering) | 0xAA | target block | [engineering block] | 0x55 | 0x00
//     target block = state(1) move_cm(2) move_energy(1) still_cm(2) still_energy(1) detect_cm(2)
//       state: 0 nobody, 1 moving, 2 still, 3 both
//     engineering block = max_move_gate N(1) max_still_gate M(1) move energy x(N+1) still energy x(M+1) [extra]
//   command / ack:             FD FC FB FA | len(2) | word(2) | value[...] | 04 03 02 01
//     an ack's word is the command | 0x0100, followed by status(2), 0 = ok
// Commands used here (from the LD2410C serial protocol v1.00, as ESPHome uses them):
//   0x00FF enable config (value 0x0001)   0x00FE end config        0x0062 / 0x0063 engineering on / off
//   0x00AA distance resolution (0x0000 = 0.75 m, 0x0001 = 0.2 m)    0x00A4 bluetooth (0x0001 on, 0x0000 off)
//   0x00A3 restart (resolution and bluetooth changes take effect after it)
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

namespace ld {

static const int GATES = 9;   // gates 0..8

struct Report {
    uint8_t state = 0;           // 0 nobody, 1 moving, 2 still, 3 both
    uint16_t move_cm = 0, still_cm = 0, detect_cm = 0;
    uint8_t move_e = 0, still_e = 0;
    bool engineering = false;
    uint8_t max_move_gate = 0, max_still_gate = 0;
    uint8_t move_gate[GATES] = {0}, still_gate[GATES] = {0};
};

struct Ack {
    uint16_t cmd = 0;            // the command it answers (without the 0x0100)
    uint16_t status = 0xFFFF;    // 0 = ok
};

static inline uint16_t u16(const uint8_t* p) { return (uint16_t)(p[0] | p[1] << 8); }

// Decode the data part of a report frame (what sits between the length and the tail).
static inline bool decode_report(const uint8_t* d, size_t n, Report& r) {
    if (n < 13 || (d[0] != 0x01 && d[0] != 0x02) || d[1] != 0xAA) return false;
    if (d[n - 2] != 0x55 || d[n - 1] != 0x00) return false;
    Report o;
    o.engineering = d[0] == 0x01;
    o.state = d[2];
    o.move_cm = u16(d + 3); o.move_e = d[5];
    o.still_cm = u16(d + 6); o.still_e = d[8];
    o.detect_cm = u16(d + 9);
    if (o.state > 3) return false;
    if (o.engineering) {
        size_t i = 11;
        if (n < i + 2 + 2) return false;
        o.max_move_gate = d[i]; o.max_still_gate = d[i + 1]; i += 2;
        if (o.max_move_gate >= GATES || o.max_still_gate >= GATES) return false;
        size_t need = i + (o.max_move_gate + 1) + (o.max_still_gate + 1) + 2;
        if (n < need) return false;
        for (int g = 0; g <= o.max_move_gate; g++) o.move_gate[g] = d[i++];
        for (int g = 0; g <= o.max_still_gate; g++) o.still_gate[g] = d[i++];
    }
    r = o;
    return true;
}

// Byte-at-a-time frame finder. feed() returns 1 when a report is ready in report(), 2 for an ack in ack().
class Parser {
public:
    int feed(uint8_t b) {
        if (n_ < 4) {                                 // hunting for a header, byte by byte
            static const uint8_t RH[4] = {0xF4, 0xF3, 0xF2, 0xF1}, AH[4] = {0xFD, 0xFC, 0xFB, 0xFA};
            if (n_ == 0) kind_ = b == RH[0] ? 1 : b == AH[0] ? 2 : 0;
            const uint8_t* h = kind_ == 1 ? RH : AH;
            if (kind_ && b == h[n_]) { buf_[n_++] = b; return 0; }
            n_ = 0;
            if (b == 0xF4 || b == 0xFD) { kind_ = b == 0xF4 ? 1 : 2; buf_[n_++] = b; }
            return 0;
        }
        if (n_ >= sizeof buf_) { n_ = 0; return 0; }  // too long: drop it
        buf_[n_++] = b;
        if (n_ < 6) return 0;
        size_t len = u16(buf_ + 4);
        if (len > sizeof buf_ - 10) { n_ = 0; return 0; }
        if (n_ < 6 + len + 4) return 0;
        const uint8_t* tail = buf_ + 6 + len;
        int out = 0;
        if (kind_ == 1 && tail[0] == 0xF8 && tail[1] == 0xF7 && tail[2] == 0xF6 && tail[3] == 0xF5) {
            if (decode_report(buf_ + 6, len, report_)) { out = 1; reports_++; } else bad_++;
        } else if (kind_ == 2 && tail[0] == 0x04 && tail[1] == 0x03 && tail[2] == 0x02 && tail[3] == 0x01 && len >= 4) {
            uint16_t w = u16(buf_ + 6);
            ack_.cmd = (uint16_t)(w & ~0x0100); ack_.status = u16(buf_ + 8); out = 2;
        } else bad_++;
        n_ = 0;
        return out;
    }
    const Report& report() const { return report_; }
    const Ack& ack() const { return ack_; }
    uint32_t reports() const { return reports_; }
    uint32_t bad() const { return bad_; }

private:
    uint8_t buf_[96];
    size_t n_ = 0;
    int kind_ = 0;
    Report report_;
    Ack ack_;
    uint32_t reports_ = 0, bad_ = 0;
};

// Build a command frame. Returns its length (out must hold 12 + n bytes).
static inline size_t command(uint16_t cmd, const uint8_t* value, size_t n, uint8_t* out) {
    size_t i = 0;
    out[i++] = 0xFD; out[i++] = 0xFC; out[i++] = 0xFB; out[i++] = 0xFA;
    uint16_t len = (uint16_t)(2 + n);
    out[i++] = len & 0xFF; out[i++] = len >> 8;
    out[i++] = cmd & 0xFF; out[i++] = cmd >> 8;
    for (size_t k = 0; k < n; k++) out[i++] = value[k];
    out[i++] = 0x04; out[i++] = 0x03; out[i++] = 0x02; out[i++] = 0x01;
    return i;
}

enum : uint16_t {
    CMD_ENABLE_CONFIG = 0x00FF, CMD_END_CONFIG = 0x00FE, CMD_ENGINEERING_ON = 0x0062, CMD_ENGINEERING_OFF = 0x0063,
    CMD_RESOLUTION = 0x00AA, CMD_BLUETOOTH = 0x00A4, CMD_RESTART = 0x00A3,
};

// Nearest target distance the radar reports, 0xFFFF when nobody.
static inline uint16_t nearest_cm(const Report& r) {
    uint16_t d = 0xFFFF;
    if (r.state & 1) d = r.move_cm;
    if ((r.state & 2) && r.still_cm < d) d = r.still_cm;
    return d;
}

}  // namespace ld
