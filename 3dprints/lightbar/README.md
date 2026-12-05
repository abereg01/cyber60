# Monitor light bar, 700 mm (for the 49" super-wide)

> **2026-12-04 (later): the USB-C port moved to the middle**, on the back under the camera, so its cable
> goes down behind the monitor with the camera's (owner: a cable out of the pod's end was hard to hide).
> Her centre piece already has a cable channel behind the strip's web, the whole bar long, and a slot
> into it at the middle: the EKA-USB-C board lies flat in that channel (`lightbar-tube-middle.stl` = her
> centre piece with a slot in its back), the jack points straight back through a window in the clamp's
> ring, and the ring's two pockets hold the board's ends. VBUS, GND, D+, D− run 0.4 m along the channel
> and into the pod through a second hole in its floor (`wiring.py`: 17 wires, 0 collisions). The cap is
> plain now.
>
> **2026-12-04: camera mount, wiring model, flashing through the USB-C.** The middle clamp
> (`lightbar-clamp-cam.stl`) carries a cup for the swivel of 3DView's Brio 100 stand, so the webcam sits
> on the bar. `wiring.py` routes all 17 pod wires between real pads (0 collisions, cut lengths in
> `wiring-report.json`). The USB-C board also carries D+/D− to the C3 (GPIO19/18), so the bar is
> flashed and logged through it with the pod closed.
>
> **2026-11-28: the pod now holds a presence radar (Hi-Link LD2410C)** looking forward at you through a white window in the pod's front corner (turned 35° up from the light), and grew 64 → 92 mm (bar 798 mm overall). The step-by-step build guide, in Swedish, with wiring pictures: [`guides/lightbar/`](../../guides/lightbar/README.md).
>
> 2026-11-20: the strip is a 5 V SK6812 RGBW (one data wire, 60 LED/m, IP30).

Our version of *DIY Monitor Light Bar* by Made by Jade (MakerWorld, "MakerWorld Exclusive License")
([video](https://www.youtube.com/watch?v=Z6de5To7LlU), MakerWorld model, personal
use): a diffuser-lit LED bar on a hinged arm that hangs on the back of the monitor
top. Here it is **700 mm** instead of 350, runs on **USB-C**, and is meant to be
steered by the KNOB over Bluetooth (brightness, white temperature, colour).

**Status (2026-12-04): print files, parts list, build guide, wiring model, camera mount.** Nothing is
printed. Firmware **0.3.1** drives the light and reads the radar (compiles, host-tested, never run on hardware); it starts with only the presence broadcast on.

## Her files and ours

Her untouched originals (`Monitor_Light_Bar.3mf`, `Monitor+Light+Bar+-+Diffuser.stl`
in the CYBER60 root, and `original/`) are in `.gitignore`. The print files here
**are tracked** (since 2026-12-01, so they can be fetched from GitHub): the pod,
cap and radar window are cut from her end-cap outline and plug, and the rest is her
meshes stretched. Credit for the design is hers (link above). `./build.sh` rebuilds
every print file locally from her originals (it reads `original/`, or the CYBER60 root).

## What changed (and nothing else)

| | Original | Ours |
|---|---|---|
| Tube run | 354 mm (100 + 150 + 102 pieces) | **704 mm**: her 100, **+175**, her 150 (the mount, now at the middle), **+175**, her 102 (closed end) |
| Joiners | 2 | **4** (her 10 mm plug, same part) |
| Diffuser | 350 × 22.5 × 1.6 flat plate | **700 mm**; printed as 3 × 233.3 mm, plus one 700 mm STL if you cut it from sheet instead |
| Left end | small cap | **Controller pod**: same outline, hollow, **92 mm** long (64 before the radar), two wire holes into the tube, **radar bay + window** in the front corner; a plain cap closes its end |
| Encoder | on her build | not built, the knob does the steering |
| Mount (clip, arm, M3 hinge) | | her arm, plate and hinge; the clip carries the camera cup and a window for the USB-C |
| Power in | her cable through the middle clip | **USB-C in the middle**, on the back: the breakout lies in her cable channel |

The two new tube pieces are her 100 mm plain piece stretched to 175 mm. They share
her profile, so the diffuser channel lines up. The lit part is the tube run
(704 mm, diffuser 700 mm). **With the pod the whole thing is 798 mm** (704 + 92 + 2)
end to end; the pod is a dark stub at the left end with a small white window.

## Files

| File | What | In git |
|---|---|---|
| `lightbar-pod.stl` | Controller pod (print standing, open end down) | yes |
| `lightbar-cap.stl` | End cap, plain since 2026-12-04 (print flange down) | yes |
| `lightbar-tube-middle.stl` | Her centre piece with a slot in its back for the USB-C board (the 3MF has it too; print standing, like hers) | yes (her part, like `lightbar-tube-175.stl`) |
| `lightbar-radar-window.stl` | Radar window: the piece of the pod's front corner in front of the radar, cut out and printed on its own (standing, like the pod) in white or clear (black is often carbon-filled and soaks up 24 GHz); it wedges in from outside | yes |
| `lightbar-clamp-cam.stl` | The middle clamp with a cup on top for the swivel of 3DView's *Stand for Brio 100* (friction ring, turntable, claw: print those from his 3MF, `3DView+Stand+Brio+100.3mf` in the CYBER60 root, gitignored), a window for the USB-C plug and pockets for the board's ends. Replaces her plain clamp; the cup is cut from his stand's base (his file has no licence; pushed on the owner's call 2026-12-04, repo going private) | yes |
| `wiring.py`, `wiring-report.json`, `wiring/` | The 17 wires (13 in the pod, 4 from the middle) as real tubes between real pads (imports the knob's `wiring.py` helpers): collisions, tight spots, cut lengths. `./build.sh` runs it | script + report yes (the per-wire STLs and `wires.json` stay in the build cache) |
| `Monitor_Light_Bar-700.3mf` | Her project made 700 mm: plate 1 tubes (her 3 + 2 new), plate 2 mount + 4 joiners, plate 3 pod + cap + radar window + 3 diffusers (fixed 2026-11-28: the pod and cap used to stand on the diffusers) | yes |
| `renders/` | `pod-window`, `pod-cutaway`, `pod-exploded`, `pod-section` (light and radar arrows), `bar-whole`, `bar-monitor`, `bar-pod-end`, `cam-mount`, `cam-section`, `cam-exploded`, `usb-middle`, `usb-wiring`, `pod-wiring`, `pod-wiring-under` (cropped copies go to the guide) | no (rebuilt) |
| `lightbar-tube-175.stl`, `lightbar-diffuser-233.stl`, `Monitor+Light+Bar+-+Diffuser-700.stl` | The pieces on their own, for any slicer | yes |
| `lightbar.py`, `build.sh`, `report.json` | Generator, runner, checks | yes |

**Not opened in Bambu Studio yet.** The 3MF reloads cleanly in a mesh library
(10 objects, no overlaps), but open it and look at all three plates before you
slice. Plate positions assume a 256 mm bed; her plate thumbnails are stale until
Studio regenerates them. If anything looks off, the STLs are the fallback.

## Hardware and how it fits

The tube's free cavity is only about 20 × 10 mm and is shared with the LED strip
and the diffuser, so **no electronics go in the tube** except the USB-C breakout, which lies
in her cable channel behind the strip's web (see below). They go in the pod, a
round bore of about 23 mm inside (wall 2.4 mm):

- at 18 mm board width the bore is 14 mm tall; at 20 mm width 12.5 mm
- **From the floor out:** 6 mm for the strip's wires to turn, the **radar** (22.4 mm bay,
  between two fins, its face on a frame, a stop at the floor end), the **ESP32-C3-Zero back to back with
  the level-shifter perfboard** (30 × 18 × 12), the **power block** (polyfuse 2.5 A + 470 µF +
  100 nF, 18 × 10 perfboard), then the cap. `report.json` → `hardware_x` has the positions;
  6.4 mm spare at the cap end (and the room the USB-C board had in the cap: the pod could get
  ~12 mm shorter, not done)
- **Radar aim:** `RADAR_AIM` = 190° in the cross-section (180 straight forward, 225 the light,
  270 down): 35° more forward than the light, because with the light on the keyboard you sit
  35–40° above its line. A search places the board as far out as the bore allows (face 4.5 mm
  from the axis). The board rests on a 1.2 mm frame with a 19 × 13 opening, between two 1.6 mm
  fins that grow out of the wall at 45° (no supports). In front of it a tapered window is cut
  through the pod's corner; the cut-out piece, 0.2 smaller, is the window plug (`report.json` →
  `radar_bay`)
- **USB-C, in the middle** (since 2026-12-04): Electrokit's 6-pin EKA-USB-C (41036209: 20 × 12 × 1.6,
  own 5.1 k CC resistors, jack 1.4 mm past the board edge) lies flat in her cable channel at x = 0,
  jack pointing straight back. It slides in through a T-shaped slot in the centre piece's back
  (20.4 wide for the board, 5.3 tall in the middle for the jack) until its back edge stops on the web;
  a search puts it as low as it goes while the clamp's ring keeps 1.4 mm outside the board's ends.
  The channel is only ~10 mm deep there, so the board's front sticks ~1 mm out of the tube: the ring
  takes its ends in two pockets, cut (with the jack's) along the whole snap path: the ring goes on from behind and above, the tube entering its front-bottom gap, so relative to the ring the board comes in from below and in front (`lightbar.py` checks the path), and has a
  13.4 × 7.5 window for the plug's overmould (ASSUMED 12.4 × 6.5); the jack ends 0.4 mm past the
  clamp's outside (`report.json` → `usb_c_middle`). VBUS/GND go to the power block, **D+/D− to the
  C3's GPIO19/18** (its native USB), 0.4 m along the channel: twisted, fine for full speed; the
  22 AWG pair drops ~0.1 V at 2 A
- the **wire hole** through the pod's floor (about 10 × 4.5 mm) is placed where it
  clears her cap plug and the diffuser channel, and opens into the tube's cavity; the **second
  hole** (7 × 3.6 mm, `usb_wire_hole`) goes through her cap's D-shaped plug into the cable
  channel, for the USB-C's four wires

`report.json` has the numbers. Check before printing: the real board sizes with a
caliper (the C3-Zero is listed as 23.5 × 18 mm, the USB-C board 20 × 12).

**Wiring model:** `wiring.py` lays the 17 wires (22 AWG power, 28 AWG signals) along lanes in the bore,
around the boards, through the floor hole to the strip's pads, and checks each against every part and
every other wire: **0 collisions, 0 spots under 0.15 mm**. It found the shifter's GND (G4 → D11)
needs 75 mm, not the 4 cm the guide had. The USB-C's four run from the middle board in two rows
over it (D+/D− low, VBUS/GND above), clear of the joiners (which only line the channel's walls),
down into the floor's second hole and on to the power block's A3/A4 and the C3's 19/18; they are
soldered to the pod's boards last (60 mm slack, pushed back into the channel). The
strip's own wires reach the power block, so no splice. Cut lengths: `wiring-report.json`.

**Camera:** the Brio sits on the middle clamp, lens about 75 mm above the bar's axis (96 mm above the
monitor top), so it clears the light. It adds about 100 g in front of the hinge: tighten the M3.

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
USB-C D+ -> C3 GPIO19,  USB-C D- -> C3 GPIO18   (the C3's native USB: flash + serial through the middle port)
```

Pin numbers are for the 14-pin DIP SN74AHCT125N (/OE is active low, so gate 1 is enabled by
grounding pin 1). **Check them against the datasheet before soldering.**
Feed the strip with 22 AWG at the end where the pod is. **Order (found with the assembly film,
2026-12-04):** solder the strip's three wires to the boards first and to the strip last. They must pass
through the pod's floor hole, and the boards don't fit through it; the guide's chapter 9 has the steps. At 60 LED/m the 700 mm strip is 42
LEDs; the far end can be a little yellower at full white because of voltage drop, which is
fine at the brightness the firmware allows (budget about 1.8 A). Use the arrow on the strip:
DIN at the pod end.

**Flash through the middle port.** The C3's own USB-C is blocked by the power block once the pod
is assembled, so the bar's USB-C carries the data pair to the C3. The first flash needs BOOT held
while plugging in (do it on the bench, before the C3 goes into the pod, or with the pod open);
after that the firmware's USB CDC lets `pio run -t upload` reset it on its own. There is no
Bluetooth OTA yet.

## Printing

Black for the tube parts, pod and cap (as the original); the diffuser in white or
translucent natural PETG/PLA at 100 % infill or 2–3 walls, or cut it from 1.5 mm
opal acrylic. Her settings: 0.2 mm layer, 2 walls, 15 % infill. Tubes and pod
print standing. The pod prints open end down: the floor with her cap plug on top
bridges about 25 mm, which is fine at 2 mm thick. Glue the joiners and the pod's
plug with CA glue only after a dry fit, and **dry-fit the diffuser through all
the tubes** before gluing.

## Firmware and BLE (v0.3.1, 2026-12-05; host-tested and compiles, **never run on the board**)

- **0.3.0 adds the radar:** `src/ld2410.h` (LD2410C frames + commands), `src/presence.h` (present →
  warning → away; fails towards present: a silent radar counts as you being there), tests in
  `test/test_radar.cpp`. New characteristics 0006–000a (status, config, commands, log, gates), a
  BTHome presence broadcast for the Shelly plug, and `fw/shelly/lightbar-presence.js` for the plug.
  **Only the presence broadcast is on by default** (flag 2, since 0.3.1: the Shelly plug and the headphone
  hanger listen to it); light, dim and lock only log until `lightbar-ble.py pconfig` turns them on. The PC lock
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
- **Flashing:** through the bar's USB-C in the middle (D+/D− go to GPIO19/18). First time with BOOT held
  while plugging in, after that `pio run -t upload` on its own. No BLE OTA yet.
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
