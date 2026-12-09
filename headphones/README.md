# Headphone hanger (under the desk)

A closed box screwed under the desk, 113 × 89 × 36 mm. A 28BYJ-48 turns a gear on two 608 bearings
clamped on an M8 bolt; the arm is screwed to the rotor under the box and swings the Momentum 4 out past
the front edge when the light bar's radar sees you sit down, and stows it under the desk when you leave.
Touch the ring on the bottom's front right corner (a TTP223 behind it) to swing it by hand.

![From below: the box, the arm on its hub under it, the touch ring](renders/below.png)

| File | What |
|---|---|
| `hanger.py` | The model: every dimension at the top, checks (overlaps, the swing every 5°, gear mesh), print files, render specs |
| `build.sh` | Runs it in Docker: `print/*.stl`, `report.json` (every check 0), renders (copied to `guide/img/`) |
| `print/` | Shell (top plate + walls), cover (the bottom, with the board cradles), rotor (gear + both bearing seats), arm, pinion, spacer |
| `fw/` | Firmware 0.2.0 for the XIAO ESP32C3 (PlatformIO): `src/hanger.h` is the host-tested logic, `hanger-ble.py` the BLE tool |
| `fw-build.sh` | Host tests, then the PlatformIO build in Docker |
| `BLE-SPEC.md` | The hanger's BLE service, and the light bar broadcast it listens to |

**Status (2026-12-09):** v4, "the box": model, print files and firmware done, every check 0; nothing bought or
printed. The Swedish guide (`guide/README.md`) is v4. Parts: `../BUY.md`.

**v3 → v4** (owner: the arm may drag, things have play, wants conventional and premium):

| | v3 "the puck" | v4 "the box" |
|---|---|---|
| Arm | swung through a slot at the gear's level, 2.8 mm over the moving underside | screwed under the rotor, turns 1.5 mm under a fixed, closed bottom |
| Bearing | one 6810 (7 mm wide) on a printed ledge and crush ribs | two 608s 18 mm apart, clamped on an M8 bolt: ~0.15 mm at the saddle from the bearings' own clearance |
| Underside | the button: hung on 3 screws with 0.5 mm sideways play | fixed cover, located by a lip (0.2), screwed through to the desk |
| Button | D2F switch + grub screw, 0.8 mm travel | TTP223 touch sensor behind 1.5 mm of cover, nothing moves |
| Motor | slots, mesh set by hand | 2 spigots in its ear holes: a fixed mesh |
| Height below the desk | 35 mm | 47 mm (box 36 + gap + arm 9) |

v3 is in git history: commit 43dd36b.
