# Headphone hanger BLE spec, v1 (firmware 0.1.0)

How the KNOB (or a phone, or `fw/hanger-ble.py`) talks to the hanger's XIAO ESP32C3 under the desk.
The hanger is a BLE **peripheral** for commands and, at the same time, a passive **scanner** that listens
to the light bar's presence broadcast. All numbers are **little-endian**. Out-of-range values are clamped.
UUIDs are `6c7bNNNN-8a3e-4f5e-9d2b-4c1ee1b0a001` (the light bar uses `00NN`, the hanger `01NN`).

## Discovery

- Advertised name: `Hanger`
- Advertised 128-bit service UUID: `6c7b0101-8a3e-4f5e-9d2b-4c1ee1b0a001`
- Up to 3 connections; advertising goes on while a slot is free. No pairing (it is a coat hook).

## Characteristics

### State, `…0102`: read, notify (8 bytes)

| Byte | Field | Meaning |
|---|---|---|
| 0 | `state` | 0 homing, 1 in (parked), 2 out, 3 going out, 4 going in, 5 LOST (magnet not found; coils off, a press or `home` retries) |
| 1 | `presence` | 0 away, 1 at the desk, 0xFF no broadcast from the light bar in the last 90 s |
| 2 | `manual` | 1 = a press/command overrode presence (cleared when you leave the desk) |
| 3 | `flags` | copy of the config flags |
| 4–5 | `pos` | arm angle from parked, degrees × 10 (i16) |
| 6–7 | `target` | where it is going, degrees × 10 (i16) |

Notified on every change of state/presence/manual, and 4× a second while moving.

### Command, `…0103`: write, write without response (1 byte)

`1` out, `2` in, `3` toggle (same as touching the bottom), `4` home (find the magnet again).
1–3 count as a press: presence is ignored until you next leave the desk.

### Config, `…0104`: read, write (6 bytes), saved across power loss

| Bytes | Field | Default | Range |
|---|---|---|---|
| 0–1 | `out_deci` | 1100 (110.0°) | 10.0–114.0° (the pan's opening ends at 114°) |
| 2–3 | `park_deci` | 30 (3.0°) | 0–20.0°: how far the arm goes past the Hall switch point to park |
| 4 | `speed` | 18 °/s | 3–25 |
| 5 | `flags` | 5 | bit 0 follow presence, bit 1 motor turns the other way, bit 2 Hall output active low (the A3144 is) |

Changing `out_deci` while out moves the arm there at once (to set the angle by eye).

### Info, `…0105`: read (text)

`hanger 0.1.0 28byj48 mac=<address>`

## What it listens to

The light bar's advertisement (service `6c7b0001…`) with BTHome v2 service data `0xFCD2`:
`40 00 <packet id> 25 <presence 0/1>`. The light bar sends it when its presence flag **bit 1 (2)** is on, which is the default since light bar
firmware 0.3.1. Without it the hanger works from the button and commands only.
"Present" includes the light bar's warning phase; the arm stows when the bar says AWAY.

## Behaviour

- Boot: homes. Magnet on the sensor → move out 40° first; then seek inwards until the Hall switches on
  (8 steps in a row), that point = `park_deci`, then park at 0. No magnet within the swing + 25° → LOST.
- Every trip in re-zeroes on the same edge, so skipped steps never add up.
- Presence arrives → out; leaves → in (if `follow`, and no override). No broadcast for 90 s → stays put.
- Coils are switched off 0.3 s after each move: the 28BYJ-48's gearbox holds the arm.

## For the knob firmware (desk view)

Scan for `6c7b0101…`, connect, subscribe to State, draw in/out + presence; tap → write `3` to Command.
Reconnect with backoff (the hanger can be unplugged).
