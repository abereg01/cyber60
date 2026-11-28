"""Crop renders to their content (plus a margin). Usage: python3 crop.py DIR name1 name2 ...
The background colour is read from the top-left corner (render.js's bg)."""
import sys
from PIL import Image, ImageChops
d = sys.argv[1]
for n in sys.argv[2:]:
    p = f"{d}/{n}.png"
    im = Image.open(p).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    if box:
        m = 40
        box = (max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, im.width), min(box[3] + m, im.height))
        im.crop(box).save(p)
        print("cropped", n, im.crop(box).size)
