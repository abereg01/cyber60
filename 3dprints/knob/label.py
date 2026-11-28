#!/usr/bin/env python3
"""Put part labels on the exploded renders (camera matrices from render.js).

Usage: python3 label.py OUTDIR RENDERS FONTDIR
Reads OUTDIR/spec-*.json + OUTDIR/assembly/info.json and writes, next to each render:
  exploded-labelled.png       English, balloon = row in KNOB.md's shopping list (not a quantity)
  exploded-sv.png             Swedish, for guides/knob
  dock-exploded-sv.png        the dock, Swedish
  dock-exploded-labelled.png  the dock, English
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out, renders, fonts = sys.argv[1:4]
info = json.load(open(f"{out}/assembly/info.json"))

KNOB = [  # (KNOB.md row or None, English, Swedish, parts)
    (1, "Waveshare 1.75\" round AMOLED board", "Skärmkortet (Waveshare 1,75\" AMOLED)", ["glass", "panel", "pcb", "pcb_parts"]),
    (None, "8-pin plug + wires (ours)", "8-polig kontakt + trådar (egen)", ["header_plug"]),
    (None, "Bezel (printed)", "Ram runt skärmen (utskriven)", ["bezel"]),
    (None, "Ring with finger dimple (printed)", "Ringen med fingergrop (utskriven)", ["ring"]),
    (3, "24 ring magnets, alternating N / S", "24 magneter 5 × 2, växelvis N/S", ["magnets_n", "magnets_s"]),
    (11, "Steel balls in the ring", "Stålkulor i ringens kanal", ["steel"]),
    (4, "Bearing 6810-ZZ", "Kullager 6810-ZZ", ["bearing"]),
    (None, "Press plate + post (printed)", "Pressplatta + stolpe (utskriven)", ["plate"]),
    (2, "TMAG5273 sensor, in the plate under the magnets", "TMAG5273, i plattan under magneterna", ["tmag"]),
    (6, "LRA click motor, under the plate", "LRA-klickmotorn, under plattan", ["lra"]),
    (None, "Mid frame (printed)", "Mellanramen (utskriven)", ["mid_frame"]),
    (8, "3 mouse switches (yours)", "3 mikrobrytare (dina)", ["switches"]),
    (5, "DRV2605L haptic driver board", "DRV2605L-kortet (haptik)", ["drv2605"]),
    (7, "Flat LiPo, max 8.5 x 60 x 86 mm", "LiPo 3000 mAh, högst 8,5 × 60 × 86", ["battery"]),
    (None, "Base (printed)", "Basen (utskriven)", ["base"]),
    (9, "USB-C extension, in the back", "USB-C-förlängning, i baksidan", ["usb_c"]),
    (14, "Pogo pads, flat half (charging)", "Pogo-hona, flat (laddningen)", ["pogo_pads"]),
    (13, "2 magnets 10 x 1.6, flush", "2 magneter 10 × 1,6, jäms med botten", ["knob_magnets"]),
    (10, "4 silicone feet", "4 silikonfötter", ["feet"]),
]
DOCK = [
    (None, "Dock (printed)", "Dockan (utskriven)", ["dock"]),
    (14, "Pogo pins, spring half", "Pogo-hane, fjädrande stift", ["pogo_pins"]),
    (13, "2 magnets 10 x 1.6, under the face", "2 magneter 10 × 1,6, under ytan", ["dock_magnets"]),
    (None, "Polyfuse 0.75 A, in the groove", "Polyswitch 0,75 A, i spåret", ["ptc"]),
    (None, "XIAO nRF52840 (the hub), USB-C out the back", "XIAO nRF52840 (hubben), USB-C bakåt", ["xiao", "xiao_usb"]),
    (None, "4 silicone feet", "4 silikonfötter", ["dock_feet"]),
]


def label(spec_name, view, groups, bbox, lang, dst, note):
    spec = json.load(open(f"{out}/spec-{spec_name}.json"))
    off = {p["file"].rsplit("/", 1)[1][:-4]: np.array(p.get("offset", [0, 0, 0]), float) for p in spec["parts"]}
    W, H = spec["size"]
    cam = json.load(open(f"{out}/{view}.camera.json"))
    PV = np.array(cam["proj"]).reshape(4, 4).T @ np.array(cam["view"]).reshape(4, 4).T

    def project(p):
        c = PV @ np.append(np.asarray(p, float), 1.0)
        return (c[0] / c[3] + 1) / 2 * W, (1 - c[1] / c[3]) / 2 * H

    def anchor_of(names):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for n in names:
            b = np.array(bbox[n], float)
            lo, hi = np.minimum(lo, b[:3] + off[n]), np.maximum(hi, b[3:] + off[n])
        if hi[0] - lo[0] > 30 and spec_name == "exploded":  # round part on the axis: its front-right edge
            return project([hi[0] * 0.8, lo[1] * 0.6, (lo[2] + hi[2]) / 2])
        return project((lo + hi) / 2)

    font = ImageFont.truetype(f"{fonts}/MPLUSRounded1c-ExtraBold.ttf", 27)
    small = ImageFont.truetype(f"{fonts}/MPLUSRounded1c-ExtraBold.ttf", 22)
    INK, LINE, R = (40, 52, 62), (122, 153, 172), 18
    rows = sorted(((anchor_of(n), num, en if lang == "en" else sv) for num, en, sv, n in groups),
                  key=lambda r: r[0][1])
    col_x = max(a[0] for a, _, _ in rows) + 90
    img = Image.open(f"{renders}/{view}.png").convert("RGB")
    text_x = col_x + (2 * R + 14 if lang == "en" else 0)
    right = int(text_x + max(ImageDraw.Draw(img).textlength(t, font=font) for _, _, t in rows) + 40)
    if right > img.width:  # widen the canvas first, so no label is cut off
        wide = Image.new("RGB", (right, img.height), img.getpixel((5, 5)))
        wide.paste(img, (0, 0))
        img = wide
    dr = ImageDraw.Draw(img)
    last_y = 60
    for anchor, num, text in rows:
        y = max(anchor[1], last_y + 46)
        last_y = y
        dr.line([anchor, (col_x - 6, y)], fill=LINE, width=3)
        dr.ellipse([anchor[0] - 5, anchor[1] - 5, anchor[0] + 5, anchor[1] + 5], fill=LINE)
        cx = col_x + R
        if lang == "en" and num is not None:  # balloon = row in the shopping list, NOT a quantity
            dr.ellipse([cx - R, y - R, cx + R, y + R], fill=INK)
            dr.text((cx, y + 1), str(num), font=small, fill=(255, 255, 255), anchor="mm")
        dr.text((text_x, y), text, font=font, fill=INK, anchor="lm")
    if note:
        if lang == "en":
            dr.ellipse([60 - R, 70 - R, 60 + R, 70 + R], fill=INK)
            dr.text((60, 71), "n", font=small, fill=(255, 255, 255), anchor="mm")
            dr.text((60 + R + 14, 70), note, font=small, fill=INK, anchor="lm")
        else:
            dr.text((42, 70), note, font=small, fill=INK, anchor="lm")
    img.save(f"{renders}/{dst}.png")
    print("wrote", dst)


label("exploded", "exploded", KNOB, info["bbox"], "en", "exploded-labelled",
      "= row n in the shopping list (KNOB.md), not how many")
label("exploded", "exploded", KNOB, info["bbox"], "sv", "exploded-sv", "Ratten isärtagen, uppifrån och ner")
label("dock-exploded", "dock-exploded", DOCK, info["bbox_dock"], "en", "dock-exploded-labelled",
      "= row n in the shopping list (KNOB.md), not how many")
label("dock-exploded", "dock-exploded", DOCK, info["bbox_dock"], "sv", "dock-exploded-sv",
      "Dockan isärtagen: delarna sätts i underifrån")
