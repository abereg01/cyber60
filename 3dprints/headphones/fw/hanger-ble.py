#!/usr/bin/env python3
"""Poke the headphone hanger from a laptop/Mac (pip install bleak). Runs on the machine with Bluetooth, not on OMV.

  state                        what it is doing, where the arm is, presence
  watch                        state every half second until Ctrl-C
  out | in | toggle | home     move (out/in/toggle count as a press: presence is ignored until you next leave)
  config                       show
  config <out°> <park°> <speed °/s> <flags>
      flags: 1 follow the light bar, 2 motor turns the other way, 4 Hall output is active low
      e.g. config 110 3 18 5   (the defaults)
  info                         firmware version and Bluetooth address
"""
import asyncio, struct, sys
from bleak import BleakClient, BleakScanner
U = lambda n: f"6c7b{n}-8a3e-4f5e-9d2b-4c1ee1b0a001"
STATES = ["homing", "in", "out", "going out", "going in", "LOST (press the button or `home`)"]
PRES = {0: "away", 1: "at the desk", 255: "no word from the light bar"}


def state_line(b):
    st, pr, manual, fl, pos, tgt = struct.unpack("<BBBBhh", b)
    return (f"{STATES[st]:10} | arm {pos / 10:6.1f}° -> {tgt / 10:6.1f}° | {PRES.get(pr, pr)}"
            f"{' | overridden by a press' if manual else ''} | follow {'on' if fl & 1 else 'off'}")


async def main(a):
    dev = await BleakScanner.find_device_by_filter(lambda d, ad: U("0101") in (ad.service_uuids or []), timeout=10)
    if not dev: sys.exit("no Hanger found")
    async with BleakClient(dev) as c:
        cmd = a[0] if a else "state"
        if cmd in ("out", "in", "toggle", "home"):
            await c.write_gatt_char(U("0103"), bytes([["out", "in", "toggle", "home"].index(cmd) + 1]), response=True)
            await asyncio.sleep(0.3)
        elif cmd == "config":
            if len(a) == 5:
                out, park, speed, flags = float(a[1]), float(a[2]), int(a[3]), int(a[4])
                await c.write_gatt_char(U("0104"), struct.pack("<HHBB", round(out * 10), round(park * 10), speed, flags), response=True)
                await asyncio.sleep(0.3)
            out, park, speed, fl = struct.unpack("<HHBB", await c.read_gatt_char(U("0104")))
            print(f"out {out / 10}°, park {park / 10}° past the Hall point, speed {speed}°/s, flags {fl} "
                  f"(follow {fl & 1}, reverse {fl >> 1 & 1}, hall active-low {fl >> 2 & 1})"); return
        elif cmd == "info":
            print((await c.read_gatt_char(U("0105"))).decode()); return
        elif cmd == "watch":
            while True:
                print(state_line(await c.read_gatt_char(U("0102"))))
                await asyncio.sleep(0.5)
        print(state_line(await c.read_gatt_char(U("0102"))))

asyncio.run(main(sys.argv[1:]))
