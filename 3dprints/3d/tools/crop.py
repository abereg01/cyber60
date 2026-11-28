"""Crop renders to their content (plus a margin). Usage: python3 crop.py DIR name1 name2 ...
The background is render.js's default #eef1f4."""
import sys
from PIL import Image, ImageChops
d = sys.argv[1]
for n in sys.argv[2:]:
    p = f"{d}/{n}.png"
    im = Image.open(p).convert("RGB")
    bg = Image.new("RGB", im.size, (0xee, 0xf1, 0xf4))
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    if box:
        m = 40
        box = (max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, im.width), min(box[3] + m, im.height))
        im.crop(box).save(p)
        print("cropped", n, im.crop(box).size)
