# Headphone hanger (under the desk)

A closed puck screwed under the desk, 99 × 99 × 35 mm. A 28BYJ-48 swings the Momentum 4 out past the
front edge on the spare 6810-ZZ when the light bar's radar sees you sit down, and stows it under the desk
when you leave. The whole underside is the button. Everything about building it is in the Swedish
[guide](guide/README.md).

![From below: the underside (the button), the arm going out through its opening](guide/img/below.png)

| File | What |
|---|---|
| `hanger.py` | The model: every dimension at the top, checks (swing every 5°, press anywhere, overlaps), print files, render specs |
| `build.sh` | Runs it in Docker: `print/*.stl`, `report.json` (every check 0), renders (copied to `guide/img/`) |
| `print/` | Base, hub, pan (the underside), rotor (ring gear + arm + saddle, one print), pinion, 3 sleeves |
| `fw/` | Firmware 0.1.0 for the XIAO ESP32C3 (PlatformIO): `src/hanger.h` is the host-tested logic, `hanger-ble.py` the BLE tool |
| `fw-build.sh` | Host tests, then the PlatformIO build in Docker |
| `BLE-SPEC.md` | The hanger's BLE service, and the light bar broadcast it listens to |

**Status (2026-12-05):** v2, "the puck": model, print files, firmware and guide done; nothing bought or
printed. v1 was a 194 × 130 mm tray with open gears and a small button in the hub.
