#!/usr/bin/env python3
"""Put part labels on the exploded renders (camera matrices from render.js).

Usage: python3 label.py OUTDIR RENDERS FONTDIR
Reads OUTDIR/spec-*.json + OUTDIR/assembly/info.json and writes, next to each render:
  exploded-labelled.png       English, balloon = row in BUY.md's knob list (not a quantity)
  exploded-sv.png             Swedish, for guide/
  dock-exploded-sv.png        the dock, Swedish
  dock-exploded-labelled.png  the dock, English
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out, renders, fonts = sys.argv[1:4]
info = json.load(open(f"{out}/assembly/info.json"))

KNOB = [  # (BUY.md row or None, English, Swedish, parts)
    (1, "Waveshare 1.75\" round AMOLED board", "Skärmkortet (Waveshare 1,75\" AMOLED)", ["glass", "panel", "pcb", "pcb_parts"]),
    (None, "8-pin plug + wires (ours)", "8-polig kontakt + trådar (egen)", ["header_plug"]),
    (None, "Bezel (printed)", "Ram runt skärmen (utskriven)", ["bezel"]),
    (None, "Ring top with finger dimple (printed, glued on)", "Ringens topp med fingergrop (utskriven, limmad)", ["ring_cap"]),
    (None, "3 keys across the ring's joint (printed)", "3 nycklar i ringens skarv (utskrivna)", ["keys"]),
    (None, "Ring body (printed)", "Ringens kropp (utskriven)", ["ring"]),
    (3, "24 ring magnets, alternating N / S", "24 magneter 5 × 2, växelvis N/S", ["magnets_n", "magnets_s"]),
    (4, "Bearing 6810-ZZ", "Kullager 6810-ZZ", ["bearing"]),
    (None, "Press plate + post (printed)", "Pressplatta + stolpe (utskriven)", ["plate"]),
    (2, "TMAG5273 sensor, in the plate under the magnets", "TMAG5273, i plattan under magneterna", ["tmag"]),
    (6, "LRA click motor, in a cup inside the post", "LRA-klickmotorn, i en kopp inne i stolpen", ["lra"]),
    (17, "M3 x 5 grub screw: sets the click", "Stoppskruv M3 × 5: ställer in klicket", ["grub"]),
    (16, "Keyboard springs, as many as feel right", "Tangentbordsfjädrar, så många som känns rätt", ["springs"]),
    (None, "Mid frame (printed)", "Mellanramen (utskriven)", ["mid_frame"]),
    (8, "1 mouse switch (yours), on its pedestal", "1 mikrobrytare (din), på sin sockel", ["switch"]),
    (5, "DRV2605L haptic driver board", "DRV2605L-kortet (haptik)", ["drv2605"]),
    (7, "Flat LiPo, max 8.5 x 60 x 86 mm", "LiPo 3000 mAh, högst 8,5 × 60 × 86", ["battery"]),
    (11, "Steel balls, in their box at the back", "Stålkulor, i lådan baktill", ["steel"]),
    (None, "Base (printed)", "Basen (utskriven)", ["base"]),
    (9, "USB-C breakout, charging only (optional)", "USB-C-kort, bara laddning (valfritt)", ["usb_c"]),
    (14, "Pogo pads, flat half (charging)", "Pogo-hona, flat (laddningen)", ["pogo_pads"]),
    (13, "2 magnets 10 x 1.6, flush", "2 magneter 10 × 1,6, jäms med botten", ["knob_magnets"]),
    (None, "4 x M3 x 16 from below, into inserts in the top ring", "4 skruvar M3 × 16 underifrån, in i toppringens insatser", ["screws"]),
    (None, "Top ring (printed), 4 inserts in its bosses", "Toppringen (utskriven), 4 insatser i dess klackar", ["base_top", "inserts"]),
    (10, "4 silicone feet, over the screw heads", "4 silikonfötter, över skruvskallarna", ["feet"]),
]
DOCK = [
    (None, "Dock (printed)", "Dockan (utskriven)", ["dock"]),
    (14, "Pogo pins, spring half", "Pogo-hane, fjädrande stift", ["pogo_pins"]),
    (13, "2 magnets 10 x 1.6, under the face", "2 magneter 10 × 1,6, under ytan", ["dock_magnets"]),
    (None, "Polyfuse 0.75 A, in the groove", "Polyswitch 0,75 A, i spåret", ["ptc"]),
    (None, "XIAO nRF52840 (the hub), USB-C out the back", "XIAO nRF52840 (hubben), USB-C bakåt", ["xiao", "xiao_usb"]),
    (None, "Lid: holds the XIAO and the fuse in", "Locket: håller XIAO:n och säkringen på plats", ["dock_lid"]),
    (None, "2 x M3 x 6, under the back feet", "2 skruvar M3 × 6, under bakre fötterna", ["dock_screws"]),
    (None, "4 silicone feet", "4 silikonfötter", ["dock_feet"]),
]


ELEC = [
    (None, "Waveshare board", "Skärmkortet (baksidan)", ["pcb", "pcb_parts", "panel"]),
    (None, "8-pin plug, down the post", "8-polig kontakt, ner i stolpen", ["header_plug"]),
    (None, "Qwiic 1: plug -> TMAG", "Qwiic-kabel 1: kontakten → TMAG", ["qwiic_1"]),
    (2, "TMAG5273, under the press plate", "TMAG5273, under pressplattan", ["tmag"]),
    (None, "INT wire: TMAG -> pin 8", "INT-tråd: TMAG → stift 8", ["int_wire"]),
    (None, "Qwiic 2: TMAG -> DRV2605L", "Qwiic-kabel 2: TMAG → DRV2605L", ["qwiic_2"]),
    (5, "DRV2605L, on the mid frame", "DRV2605L, på mellanramen", ["drv2605"]),
    (6, "LRA, in its cup inside the post", "LRA, i koppen inne i stolpen", ["lra"]),
    (None, "LRA wires: DRV motor + / -", "LRA-trådar: DRV:ns motor + / −", ["lra_wires"]),
    (8, "The switch", "Mikrobrytaren", ["switch"]),
    (None, "Switch: COM (black), NO (grey)", "Brytaren: COM (svart), NO (grå)", ["sw_com", "sw_no"]),
    (7, "LiPo", "LiPo-batteriet", ["battery"]),
    (None, "Battery lead to the board", "Batterikabeln upp till kortet", ["bat_lead"]),
    (14, "Pogo pads (charging)", "Pogo-hona (laddningen)", ["pogo_pads"]),
    (None, "1N5819 diode", "Dioden 1N5819", ["diode", "pogo_plus"]),
    (None, "Charging wires to pins 1 + 2", "Laddtrådar till stift 1 + 2", ["pogo_vbus", "pogo_gnd"]),
]


def two_columns(img, rows, font, small, dst, note):
    """Labels on both sides: anchors in the left half get a column on the left, the rest on the right."""
    INK, LINE = (40, 52, 62), (122, 153, 172)
    probe = ImageDraw.Draw(img)
    mid = img.width / 2
    left = [r for r in rows if r[0][0] < mid]
    right = [r for r in rows if r[0][0] >= mid]
    wl = max([probe.textlength(t, font=font) for _, _, t in left] or [0]) + 60
    wr = max([probe.textlength(t, font=font) for _, _, t in right] or [0]) + 60
    canvas = Image.new("RGB", (int(img.width + wl + wr), img.height), img.getpixel((5, 5)))
    canvas.paste(img, (int(wl), 0))
    dr = ImageDraw.Draw(canvas)
    for side, items in (("l", left), ("r", right)):
        last_y = 60
        for anchor, num, text in sorted(items, key=lambda r: r[0][1]):
            ax, ay = anchor[0] + wl, anchor[1]
            y = max(ay, last_y + 46)
            last_y = y
            x_text = wl - 20 if side == "l" else wl + img.width + 20
            x_line = x_text + (6 if side == "l" else -6)
            dr.line([(ax, ay), (x_line, y)], fill=LINE, width=3)
            dr.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=LINE)
            dr.text((x_text, y), text, font=font, fill=INK, anchor="rm" if side == "l" else "lm")
    if note:
        dr.text((42, 30), note, font=small, fill=INK, anchor="lm")
    canvas.save(f"{renders}/{dst}.png")
    print("wrote", dst)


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
        anchors = info.get("anchor", {})
        if spec_name.startswith("electronics") and names[0] in anchors:   # a wire: halfway along it
            return project(np.array(anchors[names[0]]) + off[names[0]])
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
    img = Image.open(f"{renders}/{view}.png").convert("RGB")
    if spec_name.startswith("electronics"):
        return two_columns(img, rows, font, small, dst, note)
    col_x = max(a[0] for a, _, _ in rows) + 90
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
      "= row n in the shopping list (BUY.md), not how many")
label("exploded", "exploded", KNOB, info["bbox"], "sv", "exploded-sv", "Ratten isärtagen, uppifrån och ner")
label("dock-exploded", "dock-exploded", DOCK, info["bbox_dock"], "en", "dock-exploded-labelled",
      "= row n in the shopping list (BUY.md), not how many")
label("dock-exploded", "dock-exploded", DOCK, info["bbox_dock"], "sv", "dock-exploded-sv",
      "Dockan isärtagen: delarna sätts i underifrån")
label("electronics", "electronics", ELEC, info["bbox"], "sv", "electronics-sv",
      "Elektroniken på plats (skalet genomskinligt)")
label("electronics-top", "electronics-top", ELEC, info["bbox"], "sv", "electronics-top-sv",
      "Elektroniken uppifrån")
