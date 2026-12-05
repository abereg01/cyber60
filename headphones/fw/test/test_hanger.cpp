// g++ -std=c++17 -I../src test_hanger.cpp && ./a.out
#include <cstdio>
#include "hanger.h"
using namespace hg;
static int fails = 0;
#define CHECK(c) do { if (!(c)) { printf("FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)

// A simulated arm: the true position in steps, a magnet zone on the Hall sensor around true park.
struct Rig {
    Controller c;
    int32_t truePos = 0;            // 0 = where the arm really parks
    int32_t edge = deg_steps(3);    // the Hall switches on here, moving in
    int32_t zoneEnd = -deg_steps(8);
    int32_t slip = 0;               // steps the motor loses (truePos lags the counter)
    bool hall() const { return truePos <= edge && truePos >= zoneEnd; }
    int run(int maxSteps = 200000) {    // until the mover stops and the controller has settled
        int n = 0;
        for (; n < maxSteps; n++) {
            uint32_t w; int8_t d = c.m.next(w);
            if (d == 0) {
                St before = c.st; int32_t tgt = c.m.target;
                c.arrived(hall());
                if (c.m.idle() && c.st == before && c.m.target == tgt) break;
                continue;
            }
            if (slip > 0 && d > 0) slip--; else truePos += d;
            c.on_step(hall());
        }
        return n;
    }
};

int main() {
    // ---- mover: arrives exactly, respects vmax, turns round cleanly
    {
        Mover m; m.target = 4000; uint32_t w; int n = 0; float top = 0;
        while (m.next(w)) { n++; top = fmaxf(top, fabsf(m.v)); }
        CHECK(m.pos == 4000 && m.v == 0 && n == 4000 && top <= m.vmax + 0.01f && top > m.vmax * 0.99f);
        m.target = 0; for (int i = 0; i < 1500; i++) m.next(w);   // halfway: change target
        m.target = 5000; while (m.next(w)) {}
        CHECK(m.pos == 5000 && m.v == 0);
        m.target = 3; while (m.next(w)) {} CHECK(m.pos == 3);       // short move
    }
    // ---- BTHome: the light bar's packet, other packets, junk
    {
        const uint8_t on[] = {0x40, 0x00, 7, 0x25, 1}, off[] = {0x40, 0x00, 8, 0x25, 0}, enc[] = {0x41, 0x00, 1, 0x25, 1};
        const uint8_t temp[] = {0x40, 0x02, 0x10, 0x09}, shrt[] = {0x40, 0x00};
        CHECK(parse_bthome(on, 5) == 1); CHECK(parse_bthome(off, 5) == 0); CHECK(parse_bthome(enc, 5) == -1);
        CHECK(parse_bthome(temp, 4) == -1); CHECK(parse_bthome(shrt, 2) == -1);
    }
    // ---- config: defaults (follow + A3144 active low), round trip and clamping
    {
        CHECK(Config{}.flags == 5);
        Config c; c.out_deci = 950; c.park_deci = 45; c.speed = 12; c.flags = 3; uint8_t b[6]; pack_config(c, b);
        Config d; CHECK(unpack_config(b, 6, d) && d.out_deci == 950 && d.park_deci == 45 && d.speed == 12 && d.flags == 3);
        const uint8_t bad[] = {0xFF, 0xFF, 0xFF, 0xFF, 99, 0xFF};
        CHECK(unpack_config(bad, 6, d) && d.out_deci == 1140 && d.park_deci == 200 && d.speed == 25 && d.flags == 7);
        CHECK(!unpack_config(bad, 5, d));
    }
    // ---- boot somewhere out: homes onto the magnet edge and parks
    {
        Rig r; r.truePos = deg_steps(60); r.c.begin(r.hall()); r.run();
        CHECK(r.c.st == IN && r.c.m.pos == 0 && r.truePos == 0);
    }
    // ---- boot parked (magnet on the sensor): backs off, comes back to the same zero
    {
        Rig r; r.truePos = 0; r.c.begin(r.hall()); r.run();
        CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- out, in; the press overrides presence until you leave
    {
        Rig r; r.c.begin(r.hall()); r.run();
        r.c.set_presence(1); r.run(); CHECK(r.c.st == OUT && r.truePos == deg_steps(110));
        r.c.press(); r.run(); CHECK(r.c.st == IN && r.c.manual && r.truePos == 0);
        r.c.set_presence(-1); r.c.set_presence(1); r.run(); CHECK(r.c.st == IN);   // light bar blinked: stays in
        r.c.set_presence(0); r.run(); CHECK(r.c.st == IN && !r.c.manual);
        r.c.set_presence(1); r.run(); CHECK(r.c.st == OUT);
        r.c.set_presence(0); r.run(); CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- lost steps on the way out are corrected at the next park
    {
        Rig r; r.c.begin(r.hall()); r.run();
        r.slip = 300; r.c.command(1, r.hall()); r.run(); CHECK(r.c.st == OUT && r.truePos == deg_steps(110) - 300);
        r.c.command(2, r.hall()); r.run(); CHECK(r.c.st == IN && r.truePos == 0 && r.c.m.pos == 0);
    }
    // ---- arm pushed back by hand while out (counter says 110°, arm is at 60°): still parks right
    {
        Rig r; r.c.begin(r.hall()); r.run(); r.c.command(1, r.hall()); r.run();
        r.truePos -= deg_steps(50); r.c.command(2, r.hall()); r.run();
        CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- the arm is 20° further out than the counter thinks: seeks on past "parked" and finds it
    {
        Rig r; r.c.begin(r.hall()); r.run(); r.c.command(1, r.hall()); r.run();
        r.truePos += deg_steps(20); r.c.command(2, r.hall()); r.run();
        CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- no magnet at all: LOST, coils off; a press tries again
    {
        Rig r; r.edge = r.zoneEnd = -999999; r.truePos = deg_steps(110); r.c.begin(r.hall()); r.run();
        CHECK(r.c.st == LOST && r.c.m.idle() && r.truePos == -deg_steps(25));
        r.edge = deg_steps(3); r.zoneEnd = -deg_steps(8); r.c.press(); r.run();
        CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- a stray Hall blip far from park does not re-zero
    {
        Rig r; r.c.begin(r.hall()); r.run(); r.c.command(1, r.hall()); r.run();
        r.c.m.target = 0; r.c.st = GOING_IN; r.c.sawEdge = false;
        for (int i = 0; i < 500; i++) { uint32_t w; r.truePos += r.c.m.next(w); r.c.on_step(false); }
        r.c.on_step(true); r.c.on_step(false);        // blip at ~95°
        CHECK(!r.c.sawEdge); r.run(); CHECK(r.c.st == IN && r.truePos == 0);
    }
    // ---- changing the out angle while out moves there
    {
        Rig r; r.c.begin(r.hall()); r.run(); r.c.command(1, r.hall()); r.run();
        Config n = r.c.cfg; n.out_deci = 900; r.c.set_config(n); r.run();
        CHECK(r.c.st == OUT && r.truePos == deg_steps(90));
    }
    // ---- state packing
    {
        Controller c; c.st = OUT; c.presence = -1; c.m.pos = deg_steps(110); c.m.target = deg_steps(110);
        uint8_t b[8]; pack_state(c, b);
        CHECK(b[0] == OUT && b[1] == 0xFF && (int16_t)(b[4] | b[5] << 8) == 1100);
    }
    printf(fails ? "%d FAILED\n" : "hanger: all ok\n", fails);
    return fails ? 1 : 0;
}
