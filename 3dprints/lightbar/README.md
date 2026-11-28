# Monitor light bar, 700 mm (for the 49" super-wide)

> **2026-11-28: the pod now holds a presence radar (Hi-Link LD2410C)** looking forward at you through a white window in the pod's front corner (turned 35° up from the light), and grew 64 → 92 mm (bar 798 mm overall). The step-by-step build guide, in Swedish, with wiring pictures: [`guides/lightbar/`](../../guides/lightbar/README.md).
>
> 2026-11-20: the strip is a 5 V SK6812 RGBW (one data wire, 60 LED/m, IP30).

Our version of *DIY Monitor Light Bar* by Made by Jade (MakerWorld, "MakerWorld Exclusive License")
([video](https://www.youtube.com/watch?v=Z6de5To7LlU), MakerWorld model, personal
use): a diffuser-lit LED bar on a hinged arm that hangs on the back of the monitor
top. Here it is **700 mm** instead of 350, runs on **USB-C**, and is meant to be
steered by the KNOB over Bluetooth (brightness, white temperature, colour).

**Status (2026-11-28): print files, parts list and build guide.** Nothing is
printed. Firmware **0.3.0** drives the light and reads the radar (compiles, host-tested, never run on hardware); it starts in log-only mode.

## Her files are not in this repo

Her licence doesn't allow passing her model on, and this repo is public. So
`Monitor_Light_Bar.3mf`, `Monitor+Light+Bar+-+Diffuser.stl` (in the CYBER60 root)
and `original/` are in `.gitignore`, and so are **all the STL/3MF files here**: the
pod and cap are cut from her end-cap outline and plug, and the rest is her meshes
stretched. Only what is ours is tracked: `lightbar.py`, `build.sh`, this README and
`report.json`. `./build.sh` rebuilds every print file locally from her originals
(it reads `original/`, or the CYBER60 root).

## What changed (and nothing else)

| | Original | Ours |
|---|---|---|
| Tube run | 354 mm (100 + 150 + 102 pieces) | **704 mm**: her 100, **+175**, her 150 (the mount, now at the middle), **+175**, her 102 (closed end) |
| Joiners | 2 | **4** (her 10 mm plug, same part) |
| Diffuser | 350 × 22.5 × 1.6 flat plate | **700 mm**; printed as 3 × 233.3 mm, plus one 700 mm STL if you cut it from sheet instead |
| Left end | small cap | **Controller pod**: same outline, hollow, **92 mm** long (64 before the radar), wire hole into the tube, **radar bay + window** in the front corner; **USB-C cap** closes its end |
| Encoder | on her build | not built, the knob does the steering |
| Mount (clip, arm, M3 hinge) | | **unchanged** |

The two new tube pieces are her 100 mm plain piece stretched to 175 mm. They share
her profile, so the diffuser channel lines up. The lit part is the tube run
(704 mm, diffuser 700 mm). **With the pod the whole thing is 798 mm** (704 + 92 + 2)
end to end; the pod is a dark stub at the left end with a small white window.

## Files

| File | What | In git |
|---|---|---|
| `lightbar-pod.stl` | Controller pod (print standing, open end down) | no (her cap plug) |
| `lightbar-cap.stl` | USB-C end cap (print flange down) | no (her outline) |
| `lightbar-radar-window.stl` | Radar window: the piece of the pod's front corner in front of the radar, cut out and printed on its own (standing, like the pod) in white or clear (black is often carbon-filled and soaks up 24 GHz); it wedges in from outside | no (cut from her outline) |
| `Monitor_Light_Bar-700.3mf` | Her project made 700 mm: plate 1 tubes (her 3 + 2 new), plate 2 mount + 4 joiners, plate 3 pod + cap + radar window + 3 diffusers (fixed 2026-11-28: the pod and cap used to stand on the diffusers) | no (her geometry) |
| `renders/` | `pod-window`, `pod-cutaway`, `pod-exploded`, `pod-section` (light and radar arrows), `bar-whole`, `bar-monitor`, `bar-pod-end` (cropped copies go to the guide) | no (rebuilt) |
| `lightbar-tube-175.stl`, `lightbar-diffuser-233.stl`, `Monitor+Light+Bar+-+Diffuser-700.stl` | The pieces on their own, for any slicer | no |
| `lightbar.py`, `build.sh`, `report.json` | Generator, runner, checks | yes |

**Not opened in Bambu Studio yet.** The 3MF reloads cleanly in a mesh library
(10 objects, no overlaps), but open it and look at all three plates before you
slice. Plate positions assume a 256 mm bed; her plate thumbnails are stale until
Studio regenerates them. If anything looks off, the STLs are the fallback.

## Hardware and how it fits

The tube's free cavity is only about 20 × 10 mm and is shared with the LED strip
and the diffuser, so **no electronics go in the tube**. They go in the pod, a
round bore of about 23 mm inside (wall 2.4 mm):

- at 18 mm board width the bore is 14 mm tall; at 20 mm width 12.5 mm
- **From the floor out:** 6 mm for the strip's wires to turn, the **radar** (22.4 mm bay,
  between two fins, its face on a frame, a stop at the floor end), the **ESP32-C3-Zero back to back with
  the level-shifter perfboard** (30 × 18 × 12), the **power block** (polyfuse 2.5 A + 470 µF +
  100 nF, 18 × 10 perfboard), then the cap. `report.json` → `hardware_x` has the positions;
  6.4 mm spare at the cap end
- **Radar aim:** `RADAR_AIM` = 190° in the cross-section (180 straight forward, 225 the light,
  270 down): 35° more forward than the light, because with the light on the keyboard you sit
  35–40° above its line. A search places the board as far out as the bore allows (face 4.5 mm
  from the axis). The board rests on a 1.2 mm frame with a 19 × 13 opening, between two 1.6 mm
  fins that grow out of the wall at 45° (no supports). In front of it a tapered window is cut
  through the pod's corner; the cut-out piece, 0.2 smaller, is the window plug (`report.json` →
  `radar_bay`)
- **USB-C**: a 9.4 × 3.6 mm hole (jack shell 8.94 × 3.26 + fit) in the cap, long side
  parallel to the diffuser face. The 6-pin breakout is glued behind the hole, jack
  flush with the outside, and its body sits inside the cap's ring
- the **wire hole** through the pod's floor (about 10 × 4.5 mm) is placed where it
  clears her cap plug and the diffuser channel, and opens into the tube's cavity

`report.json` has the numbers. Check before printing: the real board sizes with a
caliper (the C3-Zero is listed as 23.5 × 18 mm), and the breakout's size, which
the model does not use (it is glued, so it only has to fit in the ring).

### Wiring (5 V, SK6812 RGBW, one data wire, radar)

The full, checked version with perfboard layouts is the Swedish guide
([`guides/lightbar/`](../../guides/lightbar/README.md)); this is the summary. **Changed
2026-11-28:** the unused gates 2–4 are tied to GND (inputs and /OE), so their outputs just
drive low, which made the perfboard layout simpler. Radar: VCC 5 V, GND, TX → C3 GPIO3,
RX ← GPIO4, OUT → GPIO5 (all on the C3-Zero's left edge; GPIO2/8/9 are strapping pins).

```
USB-C 5 V -> polyfuse 2.5 A -> 5 V rail (470 uF + 100 nF) -> strip +5V,  C3 "5V",  74AHCT125 pin 14 (VCC),  radar VCC
C3 GPIO0 -> 74AHCT125 pin 2 (1A)        pin 1 (1OE) -> GND,   pin 7 -> GND
         10 k from pin 2 to GND (keeps the input quiet while the C3 boots)
74AHCT125 pin 3 (1Y) -> 330 R -> strip DIN
GND: USB-C board, C3, 74AHCT125 and the strip's GND all joined
unused gates 2-4: /OE pins 4, 10, 13 and inputs 5, 9, 12 to GND, outputs 6, 8, 11 left open
radar LD2410C: VCC 5 V, GND, TX -> C3 GPIO3, RX <- GPIO4, OUT -> GPIO5
```

Pin numbers are for the 14-pin DIP SN74AHCT125N (/OE is active low, so gate 1 is enabled by
grounding pin 1). **Check them against the datasheet before soldering.**
Feed the strip with 22 AWG at the end where the pod is. At 60 LED/m the 700 mm strip is 42
LEDs; the far end can be a little yellower at full white because of voltage drop, which is
fine at the brightness the firmware allows (budget about 1.8 A). Use the arrow on the strip:
DIN at the pod end.

**Don't connect the C3's own USB port while the bar is powered through the cap**:
flash it first (cap off), then close the pod. Later updates can go over Bluetooth.

## Printing

Black for the tube parts, pod and cap (as the original); the diffuser in white or
translucent natural PETG/PLA at 100 % infill or 2–3 walls, or cut it from 1.5 mm
opal acrylic. Her settings: 0.2 mm layer, 2 walls, 15 % infill. Tubes and pod
print standing. The pod prints open end down: the floor with her cap plug on top
bridges about 25 mm, which is fine at 2 mm thick. Glue the joiners and the pod's
plug with CA glue only after a dry fit, and **dry-fit the diffuser through all
the tubes** before gluing.

## Firmware and BLE (v0.3.0, 2026-11-28; host-tested and compiles, **never run on the board**)

- **0.3.0 adds the radar:** `src/ld2410.h` (LD2410C frames + commands), `src/presence.h` (present →
  warning → away; fails towards present: a silent radar counts as you being there), tests in
  `test/test_radar.cpp`. New characteristics 0006–000a (status, config, commands, log, gates), a
  BTHome presence broadcast for the Shelly plug, and `fw/shelly/lightbar-presence.js` for the plug.
  **Every action is off by default** (log only); `lightbar-ble.py pconfig` turns them on. The PC lock
  waits for the dock. The Swedish guide's chapter 11 walks through it.

- Protocol: [`BLE-SPEC.md`](BLE-SPEC.md). Firmware: `fw/` (PlatformIO, Arduino core +
  NimBLE + Adafruit NeoPixel). `src/light.h` holds all the logic (state, relative steps,
  colour to R/G/B/W with gamma and a current budget) and is tested on the host:
  `./fw-build.sh test`. `./fw-build.sh` also compiles it for the ESP32-C3.
- **Neutral white is the default** (first boot: 4500 K, half brightness). Colour and
  temperature are changed over BLE, later from the knob; the last state is saved.
- Settings that depend on the strip are build flags in `platformio.ini`: `LB_LEDS` (42 for
  60 LED/m x 0.7 m), `LB_WHITE_K` (the white chip: 3000 warm, 4500 neutral, 6500 cool; **set it
  to what your strip is**), `LB_DATA_PIN` (0), `LB_BUDGET_MA` (1800). If red and green come out
  swapped, change `LB_ORDER` to `NEO_RGBW` in `main.cpp`.
- The strip has **one** white chip, so "colour temperature" is approximate: exact at the
  chip's own temperature, tinted with R/G/B either side. Warm works better than cool.
- `fw/lightbar-ble.py` pokes the bar from a Mac (bleak), so the bar can be tested from a
  laptop before the knob exists.
- **Flashing:** first time over USB with the cap off (hold BOOT while plugging in), e.g.
  `pio run -t upload`. No BLE OTA yet.
- **Never run on the board.** First power-up: strip disconnected, check 5 V on the shifter
  and a 3.3 V pulse on its input; then connect the strip at low brightness.

## What this still needs (not done)

1. **Radar + presence:** done in 0.3.0 except the PC lock (Win+L through the dock) and key/knob
   activity from the dock (the command exists: op 1). Run it on the real radar and tune.
2. **The bar joins the dock** as a third ZMK half (the dock is the hub since 2026-11-28), so the
   knob's Light mode goes through the dongle instead of a direct knob → bar link; the BLE spec
   changes with it.
3. BLE OTA, and pairing if it ever matters.
4. A monitor check: a 1000R curved 49" means about 62 mm of sag over 704 mm. The bar hangs
   behind the top edge and shines down, so it still works, but check the look.
