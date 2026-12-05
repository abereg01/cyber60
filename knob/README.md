# Desk knob

A wireless knob for the desk. A big printed ring with a finger dimple turns
around a round touch screen. The screen says what the ring does right now
(Spotify, volume, scrolling, terminal history…), so there are no button
combinations to remember. It runs on a battery in a square base, so it can
sit next to the Prospector, by the trackpad or on your knees. A small dock
with a 45° slot holds it like a mixing-desk control, the way headphones sit
in a charging stand.

**Status (2026-12-03): v2 print files in `knob/print/`.** The first test print (v1, 12-02)
found: floor too thin for the magnets, a press that clicked 4–5 times, shallow board pockets, plate
play, tight magnet and bearing holes, steel balls falling out, and nothing holding the ring on. v2
fixes all of these (list below). The screen sizes now come from Waveshare's drawing. Some parts are
still to buy (springs, grub screw, epoxy). Swedish build guide: [`knob/guide/`](guide/README.md).

> **v2 (2026-12-03), what changed:**
> - **Fit:** the printer shrinks everything about 0.6 % in x/y and holes another 0.15 (v1: 5.2 → too
>   small for 5.03 magnets, 65.1 → 64.5 bearing seat, the plate's 0.8 play → 0.9). The print files are
>   scaled up 0.6 % in x/y and `hole()` adds 0.15. The ring's bearing seat has crush ribs; the post is a
>   slide fit (pressing the bearing on would push through its balls), both epoxied.
> - **Press:** 4 springs (7 × 12.5) carry the floating part and hold the plate's flange up against the
>   top ring, so it can't rock. **One** D2FC in the centre; an M3 × 5 grub screw in the plate presses it;
>   2 stops 0.5 down on a 3.5 mm mid frame (2 mm sagged). Click setting: press the ring onto the stops,
>   grub in until it clicks, then ¼ turn (the switch's overtravel is only 0.2). Force is tuned with printed
>   0.6 mm shims under the springs: with 2 each about 4.3 N at the screen centre, 2.4 N at the dimple,
>   2.1 N at the ring edge (model estimate, spring rate assumed 0.4 N/mm). The springs sit at ±71.25° so
>   the ring magnets' pull on them cancels (no notchy turning).
> - **Boards:** TMAG and DRV sunk their full 1.6 mm on 4 printed pins each (DRV's melted over, TMAG's
>   glued: only 0.4 sticks out). The LRA sits in a 4.5 deep cup inside the post with a slot for its flex tab.
> - **Plate:** 6 guide ribs in the top ring, 0.25 play (was 0.9 measured).
> - **Steel balls:** in a closed box at the back of the tray (the mid frame is its lid), epoxy poured over
>   them. The ring shrank from Ø94 to Ø90.
> - **One unit:** the bearing's outer race is pressed + epoxied into the ring under a ledge, and its inner
>   race slides onto the post and is epoxied. The bezel rests on the inner race and is glued to the post
>   top only (it sits *on* the bearing, not in it). The ring can't be lifted off.
> - **Ring printing:** the body prints upside down; the top 4 mm (with the dimple) is a separate cap,
>   printed dimple up and ironed, glued on with 3 filament dowels.
> - **Floor:** 3 mm (was 2), so the bottom magnets leave a skin.

> **2026-11-28:** the dock becomes the **hub**: the Prospector's XIAO nRF52840 moves into it
> (USB-C to the computer, the keyboard's dongle), and the knob and the light bar join it as extra
> ZMK halves. The dock was redrawn for it the same day (below). Wiring, parts, bench tests and
> labelled pictures for the knob and the dock, in Swedish: [`knob/guide/`](guide/README.md).

![Hero](img/hero.png)

| In the 45° dock | Same view, knob taken out |
|---|---|
| ![Docked](img/hero-dock.png) | ![The empty dock](img/dock-empty.png) |
| ![Docked, from the side](img/dock-side.png) | ![The empty dock, close](img/dock-close.png) |

![Exploded, labelled](img/exploded-labelled.png)

![The dock exploded, labelled](img/dock-exploded-labelled.png)

These are copies in `img/`. `knob/build.sh` writes every render
to `knob/renders/` (not in git), including `front`, `top`, `cutaway`,
`dock-back` and `screen-ui` (the mock screen), and refreshes these copies.

## To do

- [x] **Magnets on both sides** (2026-11-28): your 10 × 1.6 mm discs, 2 flush in the knob's
  bottom (1.6 fits the 2 mm floor) and 2 in the dock, 0.8 mm under the slot's back face.
- [x] **Magnetic charging connector** (2026-11-28): Electrokit's 2-pin pair, flat half
  41035992 flush in the knob's bottom near the front edge (on a small boss inside, since it is
  4 mm tall), spring half 41035991 in the dock's back face. From the datasheet: 14.5 × 4.0,
  4.0 tall, pins 2.5 apart, 1.0 proud, 1.1 travel. `report.json` checks the pins reach the pads.
- [x] **The dock is the hub** (2026-11-28): the XIAO nRF52840 lies in a pocket open at the
  bottom, USB-C through the back wall (0.3 inside an overmould recess, so a plug seats), 5 V
  through a 0.75 A polyfuse in a groove to the pogo pins.
- [ ] Print files for the knob and the dock (today the model is for renders and checks).
- [ ] **Desk view** in the knob's UI: the light bar's controls and a headphones in/out tile on one screen.
  The hanger's protocol is `headphones/BLE-SPEC.md` (subscribe to State, tap = write `3`).
- [ ] The "Before ordering" checks further down.

## What it has to do

- **Battery, never a cable.** It must be free to move around: by the
  Prospector, by the trackpad, on your knees for lazy web surfing. A bigger
  battery is fine.
- **Round touch screen** in the middle. Tap an icon (Spotify, Volume, Scroll,
  Terminal…) to choose what the ring does.
- **A big ring, bigger than the screen, with a finger dimple**, so one finger
  can spin it (scrolling web pages). No big flat knob is for sale, so it's
  printed.
- **Magnet sensing and software clicks.** No EC11-style mechanical encoder.
- **Square base** that holds the battery, in the spirit of the SmartKnob
  View's base.
- **45° dock**: a slot it drops into, like a headphone charging stand, to
  see the screen and use it like a mixing desk. Bad for ergonomics, fine for
  changing the volume or skipping a song. It should be small and hardly
  noticeable when the knob isn't in it.
- *Nice to have:* press the whole knob down to click, using 3–4 spare mouse
  switches.

## How it works

| Part | What it does |
|------|-------------|
| **Ring** (printed, Ø90 × 16 mm, body + glued top cap) | The knob. The finger dimple (Ø15, 2.2 deep) sits near the edge and the side is knurled. It turns on a thin 6810-ZZ bearing round a fixed centre post. The steel weight moved into the base in v2 (the balls fell out of the ring). |
| **Screen** (fixed in the middle) | The Waveshare board *is* the computer: an ESP32-S3 with Bluetooth, the touch AMOLED, battery charging with a level readout (AXP2101), and a motion sensor (QMI8658) that can wake it when you pick it up. On an AMOLED, black pixels are off, so a black UI saves battery. |
| **Sensing** | 24 small magnets, alternating N/S, sit in the ring's underside. A TMAG5273 3D Hall sensor below them reads the field's angle, which does one full turn per magnet pair, so you get fine resolution. Nothing touches, so nothing wears and it's silent. The sensor's wake-up mode (~1 µA) wakes the ESP32 when the ring moves. |
| **Clicks** | A DRV2605L haptic driver with an LRA (the Taptic Engine kind of motor) taps once per step: fine ticks for volume, one per line for terminal history, none for free scrolling, a bump at 0 and 100 %. *Option:* real clicks with no power at all, from a small magnet on a slider in the base pulling on the ring's magnets. Slide it away and the ring spins smooth. |
| **Press** | The ring, screen and press plate float on 4 springs that hold the plate's flange up against the top ring. One mouse switch in the centre; an M3 grub screw in the plate presses it (press the ring onto the stops, turn in until it clicks, then ¼ turn). Pressing off-centre tips the plate about the far flange edge, so pressing anywhere gives one click. Two stops limit the travel. The firmware ignores clicks while the ring is turning. |
| **Battery** | A flat LiPo on the floor of the base. Charging goes through a USB-C extension to the back of the base, or through the dock (below). |
| **45° dock** (printed, 60 × 60 × 42 mm) | A small block with a V-shaped slot. It is narrower than the knob, so it hides behind it, and the knob's feet hang past its sides. The knob's front edge drops into the slot and its bottom rests on the slot's back face. Two magnets under that face pull on two steel discs flush in the knob's bottom (magnets on both sides is on the to-do list), so it snaps in and a tap on the ring can't tip it backwards. The screen centre ends up 71 mm above the desk. |
| **Charging in the dock** | A magnetic charging connector, with one part that stays in the knob for good (a magnetic USB-C tip or a magnetic pogo pair; you're picking one). That part sits flush in the knob's bottom near the front edge, hidden when it lies on the desk. The other part goes in the dock's back face, and a USB-C socket in the back of the dock. The model shows a 12 × 5 mm stand-in. Docking it charges it, like a headphone stand. A diode on each charge input keeps the dock and the USB-C cable apart if both are plugged in. |

**Battery estimate (a guess until measured):** with a 3000 mAh pack and
about an hour of use a day, roughly 2–4 weeks per charge. The drain is
mostly the ESP32 keeping the Bluetooth link alive. It could reach about a
month if it drops to deep sleep after a long idle, at the cost of a 1–2 s
reconnect when you come back.

**Firmware sketch:** ESP32-S3 with Arduino or ESP-IDF, plus LVGL (Waveshare's
examples use LVGL 8.4). It is a Bluetooth HID device: media keys, a mouse
wheel for scrolling and arrow keys for history. It pairs with several
computers, and a screen icon picks which one is active. The screen turns off
after a few seconds and wakes on touch, on turning or on pick-up.

## Shopping list

Everything to buy, for the knob and the rest of the desk, is in [`BUY.md`](../BUY.md). The numbered
circles on the exploded picture above are the **#** of the knob's rows there.

## Open questions

- **Waveshare header (photo checked 2026-11-16):** the 8-pin header is a tall black *female socket*, apparently 2.54 mm pitch (8 holes span about 20 mm; confirm with a ruler when the board arrives). So the board end of the cable needs **male** Dupont: use Electrokit's Qwiic to **male** Dupont, 150 mm, not the female one. The socket stands about 8 mm above the board, more than the model's 6 mm `PARTS_H`: check the case depth, or shorten the plan to soldered wire/pins low in the socket.

- Does a tap from the LRA feel crisp through the bearing? This needs the
  phase-2 prototype. If it doesn't, the LRA moves into the ring itself, which
  then needs a slip contact.
- Magnetic detents yes or no (see "Clicks").
- Tipping: the knob's centre of mass is an estimate (`COM_H`). With it, the
  knob rests about 10 mm inside the dock's tipping edge before the magnets
  even help. Worth checking with the real weight.
- Colours: Shoko for now (white ring, slate base, pale dock). It's one line
  in `knob.py` (`COLOURS`).

## Tweaking the renders

Everything is in `knob/knob.py`, with the parameters at the top: ring
size and height, dimple size and position, base width and height, the
dock's angle, width and slot depth, colours. Then run:

```sh
knob/build.sh        # model + mock screen + renders, ~1 min (Docker on OMV)
```

`knob/report.json` must show 0 for every check (no parts overlapping).
The mock screen comes from `knob/ui.py`. The render tools are shared
with the other cases (`tools/`).
