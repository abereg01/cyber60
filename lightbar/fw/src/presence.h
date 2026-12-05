// Are you at the desk? Pure logic, no Arduino code (host-tested).
//
// Evidence that you are there, any of:
//   * the radar sees a target (moving or still) no further away than zone_cm
//   * activity: a key, the knob, the light changed by hand (the caller reports it)
//   * a "stay" until some time (a knob button: a long meeting at the desk)
// The rules, built to fail towards "present", never towards switching off on you:
//   * evidence -> PRESENT at once
//   * nothing for away_s -> WARNING (the bar dims) for warn_s; any evidence cancels it
//   * still nothing -> AWAY
//   * no radar frames for radar_dead_ms -> the radar counts as seeing you (a broken
//     or unplugged sensor must never switch the desk off)
//   * leave_now() -> AWAY at once, and the radar is ignored for grace_ms so walking
//     away doesn't count as coming back
#pragma once
#include <stdint.h>

namespace pr {

enum State : uint8_t { PRESENT = 0, WARNING = 1, AWAY = 2 };
enum Event : uint8_t { NONE = 0, ARRIVED, WARN, CANCELLED, LEFT };

struct Config {
    uint16_t away_s = 300;        // quiet time before the warning (5 min)
    uint8_t warn_s = 30;          // warning (dimmed) before AWAY
    uint16_t zone_cm = 150;       // targets further away than this don't count
    uint32_t radar_dead_ms = 5000;
    uint32_t grace_ms = 20000;    // after leave_now()
};

class Presence {
public:
    Config cfg;

    // A radar report: state 0..3 (LD2410 target state), nearest target distance in cm.
    void radar(uint32_t now, uint8_t target_state, uint16_t nearest_cm) {
        last_frame_ = now; have_frame_ = true;
        radar_sees_ = target_state != 0 && nearest_cm <= cfg.zone_cm;
        if (radar_sees_ && !in_grace(now)) last_seen_ = now;
    }
    void activity(uint32_t now) { last_seen_ = now; last_activity_ = now; have_activity_ = true; grace_until_ = 0; }
    void stay_until(uint32_t until) { stay_until_ = until ? until : 1; }   // 0 means "not staying"
    void stay_off() { stay_until_ = 0; }
    void leave_now(uint32_t now) {
        stay_until_ = 0;
        have_activity_ = false;          // the key press that said "leave" is not a sign of staying
        grace_until_ = now + cfg.grace_ms;
        force_away_ = true;
    }

    // Call often. Returns the event that happened on this call, if any.
    Event tick(uint32_t now) {
        if (force_away_) {
            force_away_ = false;
            if (state_ != AWAY) { state_ = AWAY; return LEFT; }
            return NONE;
        }
        bool evidence = radar_dead(now) || (radar_sees_ && !in_grace(now)) || staying(now) ||
                        (have_activity_ && now - last_activity_ < 1000);
        if (evidence) {
            if (radar_dead(now) || staying(now)) last_seen_ = now;
            if (state_ == AWAY) { state_ = PRESENT; return ARRIVED; }
            if (state_ == WARNING) { state_ = PRESENT; return CANCELLED; }
            return NONE;
        }
        if (state_ == PRESENT && now - last_seen_ >= (uint32_t)cfg.away_s * 1000) {
            state_ = WARNING; warn_start_ = now; return WARN;
        }
        if (state_ == WARNING && now - warn_start_ >= (uint32_t)cfg.warn_s * 1000) {
            state_ = AWAY; return LEFT;
        }
        return NONE;
    }

    State state() const { return state_; }
    bool radar_ok(uint32_t now) const { return !radar_dead(now); }
    bool radar_sees() const { return radar_sees_; }
    uint32_t quiet_ms(uint32_t now) const { return now - last_seen_; }

private:
    bool radar_dead(uint32_t now) const { return !have_frame_ ? now >= cfg.radar_dead_ms : now - last_frame_ >= cfg.radar_dead_ms; }
    bool in_grace(uint32_t now) const { return grace_until_ && (int32_t)(grace_until_ - now) > 0; }
    bool staying(uint32_t now) const { return stay_until_ && (int32_t)(stay_until_ - now) > 0; }

    State state_ = PRESENT;
    bool have_frame_ = false, radar_sees_ = false, force_away_ = false, have_activity_ = false;
    uint32_t last_frame_ = 0, last_seen_ = 0, last_activity_ = 0, warn_start_ = 0, stay_until_ = 0, grace_until_ = 0;
};

static inline const char* name(Event e) {
    switch (e) {
        case ARRIVED: return "arrived";
        case WARN: return "warning";
        case CANCELLED: return "cancelled";
        case LEFT: return "left";
        default: return "none";
    }
}

}  // namespace pr
