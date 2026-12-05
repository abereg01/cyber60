#!/usr/bin/env python3
"""The whole desk, put together, for the build guides: monitor + light bar, the Cyber60, the
trackpad tray and the knob in its dock. The light bar and the knob come from their own models
(their build caches); the desk, monitor, keyboard and trackpad are plain stand-ins.

Run by build.sh (cadtools image):  python3 desk.py /scene /lb /knob
Desk coordinates: z up, desk top z = 0, you sit at -y.
"""
import json
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw

OUT, LB, KN = sys.argv[1:4]


def box(name, size, centre):
    m = trimesh.creation.box(extents=size)
    m.apply_translation(centre)
    m.export(f"{OUT}/{name}.stl")
    return {"file": f"/scene/{name}.stl"}


parts = []
add = lambda d, color, **kw: parts.append(dict(d, color=color, **kw))

# desk, monitor on an arm
add(box("desk", [1600, 800, 25], [0, 0, -12.5]), "#e6ddd0")
SCREEN_Z0, SCREEN_H, MON_Y = 150.0, 360.0, 250.0
zc = SCREEN_Z0 + SCREEN_H / 2
add(box("monitor", [1200, 30, SCREEN_H], [0, MON_Y + 15, zc]), "#2a2d31")
add(box("arm_post", [60, 40, zc], [0, MON_Y + 90, zc / 2]), "#3a3e44")
add(box("arm_link", [44, 70, 44], [0, MON_Y + 55, zc]), "#3a3e44")
# a wallpaper on the screen: a quiet slate gradient
W, H = 1180 * 2, 340 * 2
g = np.linspace(0, 1, W)[None, :] * 0.6 + np.linspace(0, 1, H)[:, None] * 0.4
c0, c1 = np.array([20, 28, 40]), np.array([70, 100, 122])
img = (c0 + (c1 - c0) * g[..., None]).astype(np.uint8)
Image.fromarray(img).save(f"{OUT}/wallpaper.png")
decals = [{"image": "/scene/wallpaper.png", "center": [0, MON_Y - 0.6, zc], "u": [1, 0, 0], "v": [0, 0, 1],
           "w": 1180, "h": 340}]

# the light bar, on the monitor's top front edge (its clip + arm are Jade's, not drawn)
BAR_AT = np.array([0.0, MON_Y - 20, SCREEN_Z0 + SCREEN_H + 25])
lb_spec = json.load(open(f"{LB}/spec-bar.json"))
for p in lb_spec["parts"]:
    q = dict(p, file=p["file"].replace("/out/", "/lb/"), offset=(np.array(p.get("offset", [0, 0, 0])) + BAR_AT).tolist())
    parts.append(q)

# the Cyber60 stand-in: case + keycaps with a 60 % ISO layout drawn on top (Shoko colours)
KB = np.array([-70.0, -175.0, 0.0])
add(box("kb_case", [297, 107, 17], KB + [0, 0, 8.5]), "#f1f2f0")
add(box("kb_caps", [285, 95, 8], KB + [0, 0, 21]), "#e4e7ea")
U, S = 19.05, 10  # mm per key unit, pixels per mm
rows = [[1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 12 + [1.25], [1.25] + [1] * 12 + [1.75],
        [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25]]
kimg = Image.new("RGB", (int(285 * S), int(95 * S)), (228, 231, 234))
d = ImageDraw.Draw(kimg)
for r, row in enumerate(rows):
    x = 0.0
    for i, w in enumerate(row):
        mod = w != 1 or (r == 0 and i == 0)
        col = (122, 153, 172) if mod else (244, 245, 243)
        if (r == 0 and i == 0) or (r == 2 and i == len(row) - 1):
            col = (153, 214, 234)
        x0, y0 = (x + 0.6) * S, (r * U + 0.6) * S
        d.rounded_rectangle([x0, y0, (x + w * U - 0.6) * S, ((r + 1) * U - 0.6) * S], radius=2.2 * S, fill=col,
                            outline=(200, 205, 210), width=3)
        x += w * U
kimg.save(f"{OUT}/keycaps.png")
decals.append({"image": "/scene/keycaps.png", "center": (KB + [0, 0, 25.1]).tolist(), "u": [1, 0, 0],
               "v": [0, 1, 0], "w": 285, "h": 95})

# the trackpad in its tray (slate, with the wrist rest in front)
TP = np.array([215.0, -165.0, 0.0])
add(box("tray", [176, 200, 16], TP + [0, -10, 8]), "#62808f")
add(box("trackpad", [160, 115, 6], TP + [0, 20, 19]), "#cfd2d6")

# the knob in its dock, from the knob model (docked), right of the trackpad
kinfo = json.load(open(f"{KN}/assembly/info.json"))
kspec = json.load(open(f"{KN}/spec-dock.json"))
centre = np.array(kinfo["scene"]["docked_centre"])
KNOB_AT = np.array([420.0, -110.0, 1.5]) - np.array([centre[0], centre[1], 0.0])
for p in kspec["parts"]:
    parts.append(dict(p, file=p["file"].replace("/out/", "/knob/"),
                      offset=(np.array(p.get("offset", [0, 0, 0])) + KNOB_AT).tolist()))
for dcl in kspec.get("decals", []):
    decals.append(dict(dcl, image=dcl["image"].replace("/ui/", "/knob/ui/"),
                       center=(np.array(dcl["center"]) + KNOB_AT).tolist()))

spec = {"out": "/renders", "size": [2200, 1300], "fov": 32, "far": 12000, "near": 5, "shadow": 950,
        "shadowBias": -0.0006, "normalBias": 0.8, "exposure": 1.35, "parts": parts, "decals": decals,
        "views": [
            {"name": "skrivbordet", "dir": [-0.07, -0.95, 0.31], "zoom": 0.42, "target": [40, 30, 230]},
            {"name": "skrivbordet-hoger", "dir": [-0.55, -1.0, 0.62], "zoom": 0.15, "target": [330, -120, 40]},
        ]}
json.dump(spec, open(f"{OUT}/spec-desk.json", "w"))
print("parts", len(parts), "decals", len(decals))
