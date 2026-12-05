#!/usr/bin/env python3
"""Poke the light bar from a laptop/Mac (pip install bleak). Runs on the machine with Bluetooth, not on OMV.

Light:     state | white 3500 128 | colour 240 255 200 | step 0 10 | toggle | config 80 250 22
Info:      info                       (version and the Bluetooth address for the Shelly script)
Presence:  presence                   (state, radar, distance, energy, quiet time)
           watch                      (presence every second until Ctrl-C)
           gates                      (radar energy per distance gate: moving and still)
           log                        (the last events)
           pconfig                    (show)  |  pconfig <away_s> <warn_s> <zone_cm> <flags>
               flags: 1 light off/on, 2 Shelly broadcast, 4 dim as a warning, 8 lock (needs the dock)
               e.g. pconfig 300 30 150 2  = broadcast + log (the default)  |  pconfig 300 30 150 7 = all on
           stay <minutes> | stay 0 | leave | activity
Radar:     radar bt-off | bt-on | res-0.2 | res-0.75 | restart
"""
import asyncio, struct, sys
from bleak import BleakClient, BleakScanner
U = lambda n: f"6c7b{n}-8a3e-4f5e-9d2b-4c1ee1b0a001"
STATES = ["present", "WARNING", "AWAY"]
TARGET = ["nobody", "moving", "still", "moving+still"]


def presence_line(b):
    st, fl, tgt, _, near, me, se, quiet, frames, bad = struct.unpack("<BBBBHBBHIH", b)
    radar = "radar ok" if fl & 1 else "RADAR SILENT (counts as present)"
    dist = "-" if near == 0xFFFF else f"{near} cm"
    return (f"{STATES[st]:8} | {radar}, sees {TARGET[tgt]} at {dist}, energy move {me} still {se} | "
            f"quiet {quiet}s | actions {'on' if fl & 4 else 'off (log only)'} | OUT pin {fl >> 3 & 1} | "
            f"frames {frames} bad {bad}")


async def main(a):
    dev = await BleakScanner.find_device_by_filter(lambda d, ad: U("0001") in (ad.service_uuids or []), timeout=10)
    if not dev: sys.exit("no Lightbar found")
    async with BleakClient(dev) as c:
        cmd = a[0] if a else "state"
        pcmd = lambda op, arg=0: c.write_gatt_char(U("0008"), struct.pack("<BH", op, arg), response=True)
        if cmd == "white":      # white <kelvin> <brightness>
            await c.write_gatt_char(U("0002"), struct.pack("<BBBBHH", 1, 0, int(a[2]), 255, 0, int(a[1])), response=True)
        elif cmd == "colour":   # colour <hue> <sat> <brightness>
            await c.write_gatt_char(U("0002"), struct.pack("<BBBBHH", 1, 1, int(a[3]), int(a[2]), int(a[1]), 3000), response=True)
        elif cmd == "step":     # step <target 0..3> <delta>
            await c.write_gatt_char(U("0003"), struct.pack("<Bh", int(a[1]), int(a[2])), response=False)
        elif cmd == "toggle":
            await c.write_gatt_char(U("0003"), struct.pack("<Bh", 4, 0), response=False)
        elif cmd == "config":   # config <limit%> <fade_ms> <gamma*10>
            await c.write_gatt_char(U("0004"), struct.pack("<BHB", int(a[1]), int(a[2]), int(a[3])), response=True)
        elif cmd == "info":
            print((await c.read_gatt_char(U("0005"))).decode()); return
        elif cmd == "presence":
            print(presence_line(await c.read_gatt_char(U("0006")))); return
        elif cmd == "watch":
            while True:
                print(presence_line(await c.read_gatt_char(U("0006"))))
                await asyncio.sleep(1)
        elif cmd == "gates":
            g = await c.read_gatt_char(U("000a"))
            print("gate   " + " ".join(f"{i:>4}" for i in range(9)))
            print("move   " + " ".join(f"{v:>4}" for v in g[2:11]) + f"   (max gate {g[0]})")
            print("still  " + " ".join(f"{v:>4}" for v in g[11:20]) + f"   (max gate {g[1]})")
            print("(0.75 m per gate by default, 0.2 m after `radar res-0.2`)"); return
        elif cmd == "log":
            print((await c.read_gatt_char(U("0009"))).decode(), end=""); return
        elif cmd == "pconfig":
            if len(a) == 5:
                await c.write_gatt_char(U("0007"), struct.pack("<HBHB", int(a[1]), int(a[2]), int(a[3]), int(a[4])), response=True)
                await asyncio.sleep(0.3)
            aw, wn, zone, fl = struct.unpack("<HBHB", await c.read_gatt_char(U("0007")))
            print(f"away after {aw}s, warn {wn}s, zone {zone} cm, flags {fl} "
                  f"(light {fl & 1}, shelly {fl >> 1 & 1}, dim {fl >> 2 & 1}, lock {fl >> 3 & 1})"); return
        elif cmd == "stay":
            await pcmd(2, int(a[1]))
        elif cmd == "leave":
            await pcmd(3)
        elif cmd == "activity":
            await pcmd(1)
        elif cmd == "radar":
            op = {"bt-off": 4, "bt-on": 5, "res-0.2": 6, "res-0.75": 7, "restart": 8}[a[1]]
            await pcmd(op); print("sent; the radar restarts (a few seconds)"); return
        on, mode, br, sat, hue, cct = struct.unpack("<BBBBHH", await c.read_gatt_char(U("0002")))
        print(dict(on=on, mode=mode, brightness=br, sat=sat, hue=hue, cct=cct))
        print("config", struct.unpack("<BHB", await c.read_gatt_char(U("0004"))))
        print((await c.read_gatt_char(U("0005"))).decode())

asyncio.run(main(sys.argv[1:]))
