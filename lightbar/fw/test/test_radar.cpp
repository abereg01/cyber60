// g++ -std=c++17 -I../src test_radar.cpp && ./a.out
// LD2410 frame parsing + the presence rules. The frames are built from the protocol as
// documented in ld2410.h; this proves the code agrees with that, not with a real radar.
#include <cstdio>
#include <vector>
#include "ld2410.h"
#include "presence.h"
static int fails = 0;
#define CHECK(c) do { if (!(c)) { printf("FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)

static std::vector<uint8_t> report_frame(bool eng, uint8_t state, uint16_t mcm, uint8_t me, uint16_t scm, uint8_t se) {
    std::vector<uint8_t> d = {(uint8_t)(eng ? 0x01 : 0x02), 0xAA, state, (uint8_t)(mcm & 255), (uint8_t)(mcm >> 8), me,
                              (uint8_t)(scm & 255), (uint8_t)(scm >> 8), se, 0x2C, 0x01};
    if (eng) {
        d.push_back(8); d.push_back(8);
        for (int g = 0; g < 9; g++) d.push_back((uint8_t)(10 + g));   // moving energy per gate
        for (int g = 0; g < 9; g++) d.push_back((uint8_t)(50 + g));   // still energy per gate
        d.push_back(0x00); d.push_back(0x00);                         // extra bytes (light / out pin)
    }
    d.push_back(0x55); d.push_back(0x00);
    std::vector<uint8_t> f = {0xF4, 0xF3, 0xF2, 0xF1, (uint8_t)(d.size() & 255), (uint8_t)(d.size() >> 8)};
    f.insert(f.end(), d.begin(), d.end());
    f.insert(f.end(), {0xF8, 0xF7, 0xF6, 0xF5});
    return f;
}

static int feed(ld::Parser& p, const std::vector<uint8_t>& bytes) {
    int last = 0;
    for (uint8_t b : bytes) { int r = p.feed(b); if (r) last = r; }
    return last;
}

int main() {
    // --- commands: the well-known "enable configuration" frame
    uint8_t out[32]; const uint8_t one[2] = {0x01, 0x00};
    size_t n = ld::command(ld::CMD_ENABLE_CONFIG, one, 2, out);
    const uint8_t want[] = {0xFD, 0xFC, 0xFB, 0xFA, 0x04, 0x00, 0xFF, 0x00, 0x01, 0x00, 0x04, 0x03, 0x02, 0x01};
    CHECK(n == sizeof want && memcmp(out, want, n) == 0);
    n = ld::command(ld::CMD_ENGINEERING_ON, nullptr, 0, out);
    CHECK(n == 12 && out[4] == 2 && out[6] == 0x62 && out[7] == 0x00);

    // --- a basic report, with junk in front (including a false header start)
    ld::Parser p;
    std::vector<uint8_t> junk = {0x00, 0xF4, 0xF3, 0x11, 0xFD, 0x99};
    std::vector<uint8_t> f = report_frame(false, 2, 0, 0, 87, 63);
    junk.insert(junk.end(), f.begin(), f.end());
    CHECK(feed(p, junk) == 1);
    CHECK(p.report().state == 2 && p.report().still_cm == 87 && p.report().still_e == 63 && !p.report().engineering);
    CHECK(ld::nearest_cm(p.report()) == 87);

    // --- an engineering report: per-gate energies
    CHECK(feed(p, report_frame(true, 3, 120, 40, 90, 70)) == 1);
    const ld::Report& r = p.report();
    CHECK(r.engineering && r.max_move_gate == 8 && r.max_still_gate == 8);
    CHECK(r.move_gate[0] == 10 && r.move_gate[8] == 18 && r.still_gate[3] == 53);
    CHECK(ld::nearest_cm(r) == 90);

    // --- a corrupted tail is dropped, the next good frame still parses
    std::vector<uint8_t> bad = report_frame(false, 1, 50, 20, 0, 0);
    bad[bad.size() - 1] = 0x00;
    CHECK(feed(p, bad) == 0);
    CHECK(feed(p, report_frame(false, 1, 50, 20, 0, 0)) == 1 && p.report().move_cm == 50);

    // --- an ack for "enable configuration": word 0x01FF, status 0
    std::vector<uint8_t> ack = {0xFD, 0xFC, 0xFB, 0xFA, 0x08, 0x00, 0xFF, 0x01, 0x00, 0x00, 0x01, 0x00, 0x40, 0x00,
                                0x04, 0x03, 0x02, 0x01};
    CHECK(feed(p, ack) == 2 && p.ack().cmd == ld::CMD_ENABLE_CONFIG && p.ack().status == 0);

    // --- presence: sit still -> stays present for an hour
    pr::Presence ps;
    uint32_t t = 0;
    auto run = [&](uint32_t until, uint8_t st, uint16_t cm, pr::Event* first = nullptr) {
        pr::Event got = pr::NONE;
        for (; t < until; t += 100) {
            ps.radar(t, st, cm);
            pr::Event e = ps.tick(t);
            if (e != pr::NONE && got == pr::NONE) got = e;
        }
        if (first) *first = got;
        return got;
    };
    CHECK(run(3600 * 1000, 2, 80) == pr::NONE && ps.state() == pr::PRESENT);
    // nobody: warning after 300 s, away 30 s later
    pr::Event e;
    run(t + 299 * 1000, 0, 0, &e); CHECK(e == pr::NONE && ps.state() == pr::PRESENT);
    run(t + 2 * 1000, 0, 0, &e); CHECK(e == pr::WARN && ps.state() == pr::WARNING);
    run(t + 31 * 1000, 0, 0, &e); CHECK(e == pr::LEFT && ps.state() == pr::AWAY);
    // back: arrived at once
    run(t + 200, 1, 70, &e); CHECK(e == pr::ARRIVED && ps.state() == pr::PRESENT);
    // a target beyond the zone doesn't count
    ps.cfg.zone_cm = 150;
    run(t + 301 * 1000, 1, 300, &e); CHECK(e == pr::WARN);
    // movement during the warning cancels it
    run(t + 500, 1, 90, &e); CHECK(e == pr::CANCELLED && ps.state() == pr::PRESENT);
    // a key press counts as presence even when the radar sees nobody
    for (int k = 0; k < 10; k++) { run(t + 250 * 1000, 0, 0); ps.activity(t); }
    CHECK(ps.state() == pr::PRESENT);
    // the radar goes quiet (unplugged): never switches off
    uint32_t stop = t + 2 * 3600 * 1000; bool left = false;
    for (; t < stop; t += 100) if (ps.tick(t) == pr::LEFT) left = true;
    CHECK(!left && ps.state() == pr::PRESENT && !ps.radar_ok(t));
    // leave now: away at once, the radar seeing you walk off is ignored for the grace time
    run(t + 1000, 1, 80);
    ps.leave_now(t);
    CHECK(ps.tick(t) == pr::LEFT && ps.state() == pr::AWAY);
    run(t + 15 * 1000, 1, 100, &e); CHECK(e == pr::NONE && ps.state() == pr::AWAY);
    run(t + 10 * 1000, 1, 100, &e); CHECK(e == pr::ARRIVED);   // still there after the grace: you didn't leave
    // stay: no warning while staying, normal again afterwards
    ps.stay_until(t + 3600 * 1000);
    run(t + 3000 * 1000, 0, 0, &e); CHECK(e == pr::NONE && ps.state() == pr::PRESENT);
    ps.stay_off();
    run(t + 331 * 1000, 0, 0, &e); CHECK(e == pr::WARN);
    // uptime past 2^31 ms (24.8 days) and the 49.7-day wrap: an unset stay must not count
    pr::Presence w;
    uint32_t big = 0x80000000u + 5000;
    w.radar(big, 0, 0); w.tick(big);
    uint32_t tt = big; pr::Event we = pr::NONE;
    for (; tt != big + 400 * 1000; tt += 100) { w.radar(tt, 0, 0); pr::Event x = w.tick(tt); if (x == pr::LEFT) we = x; }
    CHECK(we == pr::LEFT);
    uint32_t wrap = 0xFFFFFFFFu - 1000; pr::Presence w2; we = pr::NONE;
    for (uint32_t k = 0; k < 4000; k++) { uint32_t now = wrap + k * 100; w2.radar(now, 0, 0); if (w2.tick(now) == pr::LEFT) we = pr::LEFT; }
    CHECK(we == pr::LEFT);

    printf(fails ? "%d FAILED\n" : "radar + presence: all passed\n", fails);
    return fails ? 1 : 0;
}
