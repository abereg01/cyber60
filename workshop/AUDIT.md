# Workshop audit (2026-12-07)

Status: **fixed** = changed in knob.yaml / build.py; **open** = needs the real hardware, a photo or the owner.

| # | Finding | Status | Evidence / resolution |
|---|---|---|---|
| 1 | Duplicate YAML key `pins` on `tmag` (introduced by the previous session's edit). PyYAML silently kept the last one, so a duplicate would have gone unnoticed. | fixed | Removed the second block. Scan now: no duplicate keys in knob.yaml. TODO: make build.py use a strict loader that rejects duplicates. |
| 2 | Guide image `../../tools/scene/img/skrivbordet-hoger.png` did not resolve on the site. | fixed | build.py maps it to `/tools/...`; compose mounts `CYBER60/tools/scene/img`. Every `<img>` source on the generated page returns 200 (checked over HTTP). |
| 3 | The pogo multimeter test was wrong: a diode-mode test was run on a powered circuit, with an expected value (4.3–4.7 V one way, 0 V the other) that no diode measurement gives. | fixed | Now two tests: (a) unpowered, diode mode, forward drop about 0.45–0.6 V at 1 A (1N5819, Fairchild table 450/550/600 mV), reverse OL; (b) dock powered, voltage mode, pogo + to GND about 4.5–5 V. Value (b) is **calculated** (dock 5 V minus the diode drop), not measured; the real dock output is unknown. |
| 4 | Waveshare 8-pin header pin map. The guide claims it was checked against Waveshare docs. | **open** | The schematic PDF (`files.waveshare.com/.../ESP32-S3-Touch-AMOLED-1.75.pdf`) is readable as text. It contains the net labels GPIO16, GPIO17, GPIO43, GPIO44, VBUS, GND, 3V3, VCC3V3, but the text extraction gives no connector pin numbers, so I could not link a label to header pin 1–8. Blocks Lesson A and D. Needs: a photo of the board's header with the silkscreen, or the schematic page rendered as an image. |
| 5 | TMAG5273 A2 I2C address. | **open** | TI datasheet: A1 = 0x35, C = 0x78. A forum report of a B1 board gives 0x22. A2 not stated in anything I could reach. Step 5 scan will settle it. |
| 6 | Dock electronics are not in the structured data: only `pogo_m`. The XIAO nRF52840 (from the Prospector), polyswitch, dock magnets and the dock's charging supply are missing. | **open** | Not added: the dock's wiring is not in knob.yaml and I have not read `knob/wiring.py`'s dock section. Needs modelling in a separate `dock` section. |
| 7 | Qwiic cable lengths differ across the guide: 100 mm cable with an 80 mm route (step 6), 80 mm cut for the plug (step 10), 150 mm Dupont for the bench (BUY). | fixed (documented) | Not a contradiction: bench wiring and final wiring are different. The YAML keeps `len` per wire with a note; bench and final states are not yet modelled as separate states. |
| 8 | Charging: the diode band must go to VBUS (cathode), so the pogo charges VBUS and VBUS cannot reach the open pogo. | verified by the guide's wording only | Consistent with the guide's step 8 and step 10 table. Measure polarity with the diode test in step 8 before connecting. |
| 9 | LRA: datasheet not fetched (rated voltage, resonant frequency). | **open** | Needs the Vybronics VG1040003D datasheet to check the DRV2605L's rated-voltage setting. |
| 10 | DRV2605L on the Adafruit board: Qwiic logic level. | **open** | TI datasheet confirms VDD 2–5.2 V (5.5 V absolute max) and address 0x5A. The Adafruit board's level-shift is not in the TI datasheet. |
| 11 | LiPo: cell voltage range and protection-circuit cut-off not checked. | **open** | Seller's datasheet needed. The guide's polarity step (step 9) is the only guard. |
| 12 | `1N5819` forward voltage. | verified (partly) | From the Fairchild table; the Diodes Inc. datasheet was not read. |
| 13 | Learn Arduino: the user's link is `learnarduino.run`. My earlier report checked `learnarduino.tech`. | **open** | Not checked. Will verify `.run` before the research notes are updated. |

## Not done in this pass

The MakerLab application (React/Vite, 3D, schematic view, mechanical engine, progress storage, the `makerlab` skill, automated tests, Playwright screenshots) is not built. The current site is still the single generated page. The next step is Phase 2 (the visual lesson for the Waveshare board and the header), and it is blocked on finding 4 for the header lesson.

## Round 2 (2026-12-07): pictures, stale drawing, lengths, versions

| # | Finding | Status | Evidence / resolution |
|---|---|---|---|
| 14 | Step 1 drawing (`knob/guide/img/koppling-ratten.svg`) showed THREE D2FC switches in parallel. The design has ONE (v2; the guide's own parts table says `1`, v1 had 3). | fixed | `tools/diagrams.py` `knob_overview()` now draws one switch (COM to GND, NO to GPIO44). Regenerated: only this SVG changed (md5 compared against all other guide SVGs). |
| 15 | Wire lengths: the model (`knob/guide` cache `wiring/wires.json`) disagrees with the guide's cut lengths. Header to TMAG Qwiic: model 34–51 mm, guide step 10 says cut 80 mm. Battery leads: model 85–86 mm, guide step 9 says at least 115 mm. INT wire: model 23 mm, guide step 10 says 50 mm. LRA leads: model 47–49 mm, guide says 65 mm (49 mm route + slack, consistent). TMAG to DRV Qwiic: model 75–80 mm, guide 80 mm route (consistent). | **open** | Not resolved in this pass: the guide's numbers include slack and the battery number is a minimum, so the model's lengths are route lengths, not cut lengths. Needs the owner to say which numbers are cut lengths; the 115 mm battery minimum is the safer one. |
| 16 | The dock's electrical model exists in `wires.json` (XIAO 5 V, then the polyswitch, then dock pogo +; XIAO GND to dock pogo −) but not in knob.yaml. | **open** | Documented here, not yet in knob.yaml. Shows the dock is a 5 V source from the XIAO's USB 5 V through a PTC fuse, so the diode check in step 8 must be done with the dock's supply in mind. |
| 17 | Assumed identities: `assembly/flat/pcb.stl` = the Waveshare board, `header_plug.stl` = the 8-pin plug, `switch.stl` = D2FC. These come from file names and the wiring model, not from a visual check against the real part. | **open** | Images are labelled from the model. Check against the real board on the bench (step 4). |
| 18 | three.js pinned at 0.160.0 in `tools/render.js`; latest is 0.187.0. | fixed | Pin moved to 0.187.0. The new step pictures (`knob/renders/wk-*`) were rendered with it and look correct. The older guide renders (0.160) were NOT regenerated: re-render with `knob/build.sh` if you want them to match. This also changes every future render from this tool (lightbar and headphones too). |
| 19 | Playwright in the clipsnag:local image is 1.63.0; latest is 1.65.2. | **open** | Needs a rebuild of the clipsnag image. Not done. |
| 20 | nginx:alpine: pulled 2026-11-23; the stable alpine tag is current. | ok | Left as is. |

## What the site has now

- Steps with pictures: 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 14, 15 (15 from the guide). Steps 3 (tools), 12 and 13 (printing, what is left) have none. Steps 4–10 each get two new 3D views (oblique and top) with the current step in colour and the earlier steps faded.
- Every picture in the site returns 200 (51 unique sources checked over HTTP).
- The per-step 3D views use the cached model (`knob/case`), so they must be re-rendered after a model change: `python3 workshop/step_renders.py knob`.

## Still missing for a novice (honest)

- No new photographs. The board, the switch and the pogo connector are drawn from the model, not from the real parts. A photo of each part, taken on your bench, would be better than any of these.
- No per-connection animation or wire-by-wire highlighting yet: the picture shows the step, not each wire inside it.
- Steps 3, 12 and 13 have no pictures.
- The Swedish text is the owner's build guide, which assumes electronics knowledge the guide does not always explain. The educational layer (what is a pin, what is a pull-up resistor, why the diode) is not written yet.
