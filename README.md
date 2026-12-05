# Cyber60: the desk

Everything on (and under) one clean desk, built around a white **4pplet Cyber60**: the keyboard's
firmware, a wireless knob and its dock, a light bar over the monitor with a presence radar, a motorised
headphone hanger under the desk, and a trackpad tray. Each has its own folder with the model or code,
print files, firmware and a build guide.

![The whole desk when it's done: the light bar on the monitor, the Cyber60, the trackpad in its tray and the knob in its dock](tools/scene/img/skrivbordet.png)

*The light bar and the knob are drawn from their real models; the monitor, keyboard and trackpad are
plain stand-ins.*

## What's here

| Folder | What it is | Status |
|---|---|---|
| [`keyboard/`](keyboard/README.md) | ZMK firmware for the Cyber60 and the Prospector dongle (keymap, Shoko screen, Studio, buzzer) | in use |
| [`knob/`](knob/README.md) | Battery Bluetooth knob: a printed ring with a finger dimple round a round touch screen, and a 45° dock that becomes the hub (the dongle moves into it). [Guide](knob/guide/README.md) | v2 print files after the first test print; electronics guide done; parts partly ordered |
| [`lightbar/`](lightbar/README.md) | 700 mm light bar for the 49" monitor, a presence radar in its end pod, a webcam cup on the middle clamp. Firmware `fw/` 0.3.1. [Guide](lightbar/guide/README.md) | model, print files, firmware and guide done; not built yet |
| [`headphones/`](headphones/README.md) | A 99 × 99 × 35 mm puck under the desk that swings the Momentum 4 out when the light bar's radar sees you sit down, and stows it when you leave; the whole underside is the button. Firmware `fw/` 0.1.0. [Guide](headphones/guide/README.md) | v2 (the puck) model, print files, firmware and guide done; nothing bought or printed |
| [`trackpad/`](trackpad/README.md) | Magic Trackpad 2 tray with a wrist rest, level with the keyboard | print files |
| [`tools/`](tools/) | Shared by every model: the CAD image (`Dockerfile.cadtools`), the renderer (`render.js`), `crop.py`, the guides' wiring pictures (`diagrams.py`) and the whole-desk picture (`scene/`) | |
| [`BUY.md`](BUY.md) | Every shopping list: per item and by store | |

## How they talk

- **Keyboard → computer:** the Cyber60 sends key positions to the Prospector dongle over Bluetooth; the
  dongle is the USB keyboard. The dongle moves into the knob's dock later.
- **Light bar → hanger:** the light bar's radar puts "at the desk / away" in its Bluetooth advertisement
  (BTHome, on by default). The hanger listens and swings the headphones out or in. A Shelly plug can
  listen to the same broadcast.
- **Knob → light bar, hanger:** the knob gets a desk view (light and headphones on one screen) over the
  same Bluetooth protocols: [`lightbar/BLE-SPEC.md`](lightbar/BLE-SPEC.md),
  [`headphones/BLE-SPEC.md`](headphones/BLE-SPEC.md).

## Building

Every item folder has a `build.sh` that runs its model in Docker (the `cadtools:local` image from
`tools/`) and writes its print files, a `report.json` whose checks must all be 0, and renders (`renders/`
is not in git; the guides keep copies under `guide/img/`). The firmware folders have their own
`fw-build.sh` (PlatformIO in Docker, with host tests). The keyboard builds with
[`keyboard/tools/build.sh`](keyboard/README.md#building-and-flashing) and on GitHub Actions.

- `python3 tools/diagrams.py` redraws every guide's wiring pictures (no dependencies).
- `tools/scene/build.sh` redraws the whole desk, after the light bar's and the knob's builds.

## Build guides (svenska)

Steg för steg med kopplingsbilder: [ljuslisten](lightbar/guide/README.md),
[ratten och dockan](knob/guide/README.md) och [hörlurshängaren](headphones/guide/README.md).
Samma regler i alla guider:

- Trådfärger: **röd = +5 V**, **svart = GND**, orange = 3,3 V, gul = data, blå = SDA. Bilderna använder
  samma färger.
- Experimentkort ritas två gånger: ovansidan (komponenterna) och **undersidan, spegelvänd**. Kolumn A
  sitter till höger när kortet är vänt.
- Mät med multimeterns summer efter varje kort, innan något får ström.

## Repository map

```
README.md, BUY.md   this page; every shopping list
keyboard/           ZMK: config/ (keymap), boards/, src/, … build.yaml, tools/ (build, draw, passwords, Shoko screen)
knob/               knob.py (+ wiring, labels, mock screen), print/, img/, guide/
lightbar/           lightbar.py, wiring.py, print files, fw/ (firmware + BLE tool), BLE-SPEC.md, guide/
headphones/         hanger.py, print/, fw/ (firmware + BLE tool), BLE-SPEC.md, guide/
trackpad/           tray.py, the print files, original-tray.stl (the tray it starts from)
tools/              shared CAD/render tools, diagrams.py, scene/ (the whole desk)
config → keyboard/config, zephyr/module.yml, .github/   where ZMK's GitHub build expects them (see keyboard/README.md)
```

**No secrets in this repo:** the keyboard's password macros stay in a gitignored file and are only built
locally ([`keyboard/README.md`](keyboard/README.md#secrets)).

## Where things come from

- The keyboard's board and screen code: see [`keyboard/README.md`](keyboard/README.md#where-things-come-from).
- The light bar is our version of *DIY Monitor Light Bar* by Made by Jade, and its camera cup comes from
  3DView's *Stand for Brio 100*; their original files stay out of git. Details and links:
  [`lightbar/README.md`](lightbar/README.md).
- The trackpad tray starts from `trackpad/original-tray.stl`, see [`trackpad/README.md`](trackpad/README.md).
- The Pi desk screen, the old Prospector cases and the keyboard stand were retired on 2026-12-05; they
  are in the git history before that date.
