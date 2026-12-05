#!/usr/bin/env python3
"""Draw the wiring diagrams for the build guides (Swedish labels) as SVG.

    python3 tools/diagrams.py           # no dependencies; writes */guide/img/*.svg

Every diagram is drawn from the data below, so a change of pin or hole is one
edit here. Wire colours are the same in every picture:
  red = +5 V, black = GND, orange = 3,3 V, yellow = LED data,
  blue = SDA, yellow = SCL (the Qwiic colours), green = radar TX -> C3,
  white = C3 -> radar RX, purple = radar OUT, grey = not used.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = "Helvetica, Arial, sans-serif"
COL = {"5v": "#d62828", "gnd": "#1b1b1b", "3v3": "#f08c00", "data": "#e9c400", "sda": "#1f6fd1",
       "scl": "#e9c400", "rtx": "#2b9348", "rrx": "#9aa5b1", "rout": "#7b2cbf", "vbus": "#ff6b35",
       "free": "#c9ced6", "board": "#26408b", "pcb": "#2f5d3a", "bg": "#ffffff", "usbdp": "#1f6fd1", "usbdn": "#ffffff"}


class SVG:
    def __init__(self, w, h, title=None):
        self.w, self.h, self.items = w, h, []
        if title:
            self.text(20, 34, title, 22, weight="bold")

    def add(self, s):
        self.items.append(s)

    def rect(self, x, y, w, h, fill="#fff", stroke="#333", sw=2, r=8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, fill="#fff", stroke="#333", sw=2):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, pts, color, sw=4, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"{d}/>')

    def wire(self, pts, color, sw=5):
        # white halo so wires stay readable where they cross
        self.line(pts, "#ffffff", sw + 4)
        self.line(pts, color, sw)
        if color in ("#ffffff", COL["rrx"]):
            self.line(pts, "#555", 1)

    def text(self, x, y, s, size=15, anchor="start", weight="normal", color="#1b1b1b", italic=False):
        st = ' font-style="italic"' if italic else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" fill="{color}"{st}>{s}</text>')

    def label(self, x, y, s, color, size=13, anchor="middle"):
        w = 7.2 * len(s) * size / 13 + 10
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        self.rect(x0, y - size, w, size + 7, fill="#ffffff", stroke=color, sw=1.5, r=4)
        self.text(x0 + w / 2, y, s, size, "middle")

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                    f'viewBox="0 0 {self.w} {self.h}">\n<rect width="100%" height="100%" fill="{COL["bg"]}"/>\n')
            f.write("\n".join(self.items))
            f.write("\n</svg>\n")
        print("wrote", os.path.relpath(path, ROOT))


def board(s, x, y, w, h, title, sub=None, fill="#eef3fb", stroke=COL["board"]):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=2.5, r=10)
    s.text(x + w / 2, y + 24, title, 16, "middle", "bold")
    if sub:
        s.text(x + w / 2, y + 43, sub, 12, "middle", color="#444")


def pin(s, x, y, name, side, color="#333", used=True):
    """A pad on a board edge; side = 'l' or 'r'. Returns the wire end point outside the board."""
    fill = "#f4c542" if used else "#e6e6e6"
    s.rect(x - 7, y - 7, 14, 14, fill=fill, stroke="#7a5c00" if used else "#aaa", sw=1.5, r=3)
    if side == "l":
        s.text(x + 14, y + 5, name, 13, "start", color="#111" if used else "#999")
        return (x - 7, y)
    s.text(x - 14, y + 5, name, 13, "end", color="#111" if used else "#999")
    return (x + 7, y)


# =====================================================================  LIGHT BAR
def lightbar_overview():
    s = SVG(1240, 800, "Ljuslisten: hela kopplingen")
    s.text(20, 58, "Allt sitter i podden utom USB-C-kortet, som sitter mitt på listen. Röd = +5 V, svart = GND (jord), gul = LED-data, grön/grå/lila = radarn, blå/vit = USB-data.", 14, color="#444")
    s.add('<g transform="translate(0,40)">')   # room above for the USB data pair
    # USB-C breakout (in the middle of the bar since 2026-12-04; its four wires run 0.4 m along the tube's channel)
    board(s, 30, 300, 170, 170, "USB-C-kort", "mitt på listen")
    u_n = pin(s, 200, 320, "D−", "r"); u_p = pin(s, 200, 345, "D+", "r")
    u_v = pin(s, 200, 370, "VBUS", "r"); u_g = pin(s, 200, 410, "GND", "r")
    s.text(42, 445, "CC1, CC2: 5,1 kΩ till GND", 12, color="#444")
    s.text(42, 461, "(finns oftast på kortet, kolla)", 12, color="#444")
    # power block
    board(s, 300, 250, 200, 290, "Strömblock", "se egen bild", fill="#fff4f0", stroke="#b5452b")
    p_vin = pin(s, 300, 370, "VBUS IN", "l"); p_gin = pin(s, 300, 410, "GND IN", "l")
    outs = {"radar": 330, "c3": 375, "level": 420, "strip": 495}
    p5 = {k: pin(s, 500, v - 12, "+5V", "r") for k, v in outs.items()}
    pg = {k: pin(s, 500, v + 12, "GND", "r") for k, v in outs.items()}
    s.text(365, 470, "polyswitch 2,5 A", 12, "middle", color="#444")
    s.text(365, 486, "470 µF + 100 nF", 12, "middle", color="#444")
    # C3-Zero
    board(s, 640, 90, 200, 270, "ESP32-C3-Zero", "5V–GP5 + GP19/18 (USB)")
    c = {n: pin(s, 640, 150 + i * 24, n, "l") for i, n in enumerate(["5V", "GND", "3V3", "GP0", "GP1", "GP2", "GP3", "GP4", "GP5"])}
    c19 = pin(s, 840, 150 + 2 * 24, "GP19 (D+)", "r"); c18 = pin(s, 840, 150 + 3 * 24, "GP18 (D−)", "r")
    for n in ("3V3", "GP1", "GP2"):
        s.rect(640 - 7, c[n][1] - 7, 14, 14, fill="#e6e6e6", stroke="#aaa", sw=1.5, r=3)
    # level-shifter board
    board(s, 640, 430, 250, 150, "Nivåkortet", "74AHCT125 + 330 Ω + 10 kΩ")
    l5 = pin(s, 640, 490, "+5V IN (A1)", "l"); lg = pin(s, 640, 515, "GND IN (D11)", "l")
    ld = pin(s, 640, 540, "DATA IN (B9)", "l"); lo = pin(s, 890, 515, "DIN UT (C11)", "r")
    # radar
    board(s, 990, 90, 220, 220, "Radar LD2410C", "antennsidan mot fönstret", fill="#eefaf2", stroke="#2b9348")
    r = {n: pin(s, 990, 160 + i * 28, n, "l") for i, n in enumerate(["VCC", "GND", "TX", "RX", "OUT"])}
    s.text(1100, 300, "läs namnen på ditt kort!", 12, "middle", color="#b00", italic=True)
    # LED strip
    board(s, 990, 440, 230, 130, "LED-listen SK6812", "pilen pekar bort från podden", fill="#fffbe6", stroke="#b08900")
    s5 = pin(s, 990, 490, "+5V", "l"); sg = pin(s, 990, 515, "GND", "l"); sd = pin(s, 990, 540, "DIN", "l")
    # wires
    s.wire([u_v, p_vin], COL["5v"]); s.wire([u_g, p_gin], COL["gnd"])
    s.label(250, 362, "22 AWG", COL["5v"], 11)
    # power to radar
    s.wire([p5["radar"], (560, p5["radar"][1]), (560, 70), (950, 70), (950, r["VCC"][1]), r["VCC"]], COL["5v"])
    s.wire([pg["radar"], (575, pg["radar"][1]), (575, 80), (940, 80), (940, r["GND"][1]), r["GND"]], COL["gnd"])
    # power to C3
    s.wire([p5["c3"], (590, p5["c3"][1]), (590, c["5V"][1]), c["5V"]], COL["5v"])
    s.wire([pg["c3"], (605, pg["c3"][1]), (605, c["GND"][1]), c["GND"]], COL["gnd"])
    # power to level board
    s.wire([p5["level"], (575, p5["level"][1]), (575, l5[1]), l5], COL["5v"])
    s.wire([pg["level"], (560, pg["level"][1]), (560, lg[1]), lg], COL["gnd"])
    # power to strip (thick)
    s.wire([p5["strip"], (540, p5["strip"][1]), (540, 640), (930, 640), (930, s5[1]), s5], COL["5v"], 7)
    s.wire([pg["strip"], (530, pg["strip"][1]), (530, 655), (945, 655), (945, sg[1]), sg], COL["gnd"], 7)
    s.label(735, 640, "22 AWG, genom golvhålet", COL["5v"], 11)
    # data path
    s.wire([c["GP0"], (620, c["GP0"][1]), (620, ld[1]), ld], COL["data"])
    s.wire([lo, (915, lo[1]), (915, 600), (960, 600), (960, sd[1]), sd], COL["data"])
    # radar signals
    s.wire([r["TX"], (905, r["TX"][1]), (905, 380), (615, 380), (615, c["GP3"][1]), c["GP3"]], COL["rtx"])
    s.wire([r["RX"], (890, r["RX"][1]), (890, 395), (600, 395), (600, c["GP4"][1]), c["GP4"]], COL["rrx"])
    s.wire([r["OUT"], (875, r["OUT"][1]), (875, 410), (585, 410), (585, c["GP5"][1]), c["GP5"]], COL["rout"])
    s.label(760, 386, "radar TX → GP3", COL["rtx"], 11); s.label(760, 401, "GP4 → radar RX", "#666", 11)
    s.label(760, 416, "radar OUT → GP5", COL["rout"], 11)
    s.text(20, 720, "Stiften GP2, GP8 och GP9 styr hur C3:an startar: använd dem inte. GP10 är kortets egen lysdiod.", 13, color="#444")
    # USB data: flash and read the log through the middle USB-C, pod closed
    s.wire([u_n, (240, u_n[1]), (240, 30), (870, 30), (870, c18[1]), c18], COL["usbdn"], 4)
    s.wire([u_p, (255, u_p[1]), (255, 42), (855, 42), (855, c19[1]), c19], COL["usbdp"], 4)
    s.label(400, 62, "USB-data, tvinnat par (0,4 m i röret): flasha genom USB-C:n mitt på listen", COL["usbdp"], 11)
    s.text(20, 742, "Flasha genom USB-C:n mitt på listen. C3:ans egen USB-C bara på bordet, aldrig samtidigt som listen har ström (två 5 V-källor).", 13, color="#b00")
    s.add("</g>")
    s.save(f"{ROOT}/lightbar/guide/img/koppling-oversikt.svg")


P = 30  # hole pitch in the perfboard drawings


def perf_grid(s, x0, y0, cols, rows, mirror=False, title=""):
    """Hole grid; returns hole(col_letter, row) -> (x, y). mirror=True draws the underside (columns reversed)."""
    letters = "ABCDEFG"[:cols]
    w, h = (cols + 1) * P, (rows + 1) * P
    s.rect(x0, y0, w, h, fill="#d9b779" if not mirror else "#c9a56a", stroke="#8a6a2f", sw=2, r=6)
    s.text(x0 + w / 2, y0 - 12, title, 15, "middle", "bold")

    def hole(c, r):
        i = letters.index(c)
        if mirror:
            i = cols - 1 - i
        return (x0 + P * (i + 1), y0 + P * r)
    for c in letters:
        hx, _ = hole(c, 0)
        s.text(hx, y0 + 18, c, 12, "middle", "bold", color="#5a4310")
    for r in range(1, rows + 1):
        _, hy = hole("A", r)
        s.text(x0 + 10 if not mirror else x0 + w - 10, hy + 4, str(r), 11, "middle", "bold", color="#5a4310")
        for c in letters:
            hx, hy = hole(c, r)
            s.circle(hx, hy, 7, fill="#e8c88a", stroke="#9b7a3a", sw=2)
            s.circle(hx, hy, 3, fill="#5a4310", stroke="none", sw=0)
    return hole


def resistor_lying(s, a, b, bands, name):
    (x1, y1), (x2, y2) = a, b
    s.line([a, b], "#9aa0a6", 3)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    vertical = abs(x1 - x2) < 1
    bw, bh = (16, 46) if vertical else (46, 16)
    s.rect(mx - bw / 2, my - bh / 2, bw, bh, fill="#d8c3a5", stroke="#7a6247", sw=1.5, r=7)
    for i, col in enumerate(bands):
        off = -14 + i * 9
        if vertical:
            s.rect(mx - bw / 2 + 1, my + off, bw - 2, 4, fill=col, stroke="none", sw=0, r=0)
        else:
            s.rect(mx + off, my - bh / 2 + 1, 4, bh - 2, fill=col, stroke="none", sw=0, r=0)
    s.text(mx + (16 if vertical else 0), my + (4 if vertical else -14), name, 12, "start" if vertical else "middle", "bold")


def resistor_standing(s, a, b, bands, name):
    s.line([a, b], "#9aa0a6", 3)
    s.circle(a[0], a[1], 11, fill="#d8c3a5", stroke="#7a6247", sw=1.5)
    for i, col in enumerate(bands):
        s.circle(a[0], a[1], 9 - i * 3, fill="none", stroke=col, sw=2)
    s.text(a[0], a[1] - 16, name, 12, "middle", "bold")


def level_board():
    """74AHCT125 level shifter on a 7 x 12 piece of perfboard."""
    s = SVG(1240, 700, "Nivåkortet (74AHCT125) på experimentkort, 7 × 12 hål")
    s.text(20, 58, "Vänster: ovansidan, där komponenterna sitter. Höger: undersidan, där du löder byglarna. Undersidan är SPEGELVÄND: A är till höger.", 14, color="#444")
    top = perf_grid(s, 250, 100, 7, 12, title="OVANSIDAN (komponenter)")
    bot = perf_grid(s, 800, 100, 7, 12, mirror=True, title="UNDERSIDAN (spegelvänd!)")
    # chip body + pins on top view
    x1, y1 = top("A", 3); x2, y2 = top("G", 6)
    s.rect(x1 - 14, y1 + 10, x2 - x1 + 28, y2 - y1 - 20, fill="#2b2b2b", stroke="#000", sw=2, r=4)
    s.add(f'<path d="M {x1 - 14} {(y1 + y2) / 2 - 10} a 10 10 0 0 1 0 20" fill="#555" stroke="#000"/>')
    s.text((x1 + x2) / 2, (y1 + y2) / 2 + 5, "74AHCT125N", 14, "middle", "bold", color="#fff")
    s.circle(x1, y2 - 22, 4, fill="#fff", stroke="none", sw=0)
    for i, c in enumerate("ABCDEFG"):
        bx, by = top(c, 6); s.text(bx, by + 24, str(i + 1), 11, "middle", "bold", color="#000")
        tx, ty = top(c, 3); s.text(tx, ty - 13, str(14 - i), 11, "middle", "bold", color="#000")
    # components on top
    a2, b2 = top("A", 2), top("B", 2)
    s.line([a2, b2], "#9aa0a6", 3); s.circle((a2[0] + b2[0]) / 2, a2[1] - 2, 10, fill="#f2a541", stroke="#9c5a00", sw=1.5)
    s.text(top("G", 2)[0] + 34, b2[1] + 5, "← C1 100 nF (A2–B2)", 12, "start", "bold")
    resistor_standing(s, top("B", 8), top("A", 8), ["#6b3e26", "#000", "#ff7f00"], "")
    s.text(top("A", 8)[0] - 30, top("A", 8)[1] + 5, "R2 10k", 12, "end", "bold")
    resistor_lying(s, top("C", 7), top("C", 10), ["#ff7f00", "#ff7f00", "#6b3e26"], "R1 330")
    # wires in on top
    def stub(h, dx, dy, color, txt):
        s.wire([h, (h[0] + dx, h[1] + dy)], color, 5)
        s.text(h[0] + dx + (6 if dx >= 0 else -6), h[1] + dy + 5, txt, 12, "start" if dx >= 0 else "end", "bold", color=color if color != COL["data"] else "#8a7200")
    stub(top("A", 1), -40, -2, COL["5v"], "+5V IN")
    stub(top("B", 9), -70, 0, COL["data"], "DATA IN (från GP0)")
    stub(top("C", 11), -100, 0, COL["data"], "DIN UT (till LED-listen)")
    stub(top("D", 11), 0, 0, COL["gnd"], "")
    s.wire([top("D", 11), (top("D", 11)[0] + 150, top("D", 11)[1] + 70)], COL["gnd"], 5)
    s.text(top("D", 11)[0] + 156, top("D", 11)[1] + 75, "GND IN", 12, "start", "bold")
    # underside bridges
    def br(holes, color, sw=6):
        s.line([bot(c, r) for c, r in holes], color, sw)
        for c, r in holes:
            x, y = bot(c, r); s.circle(x, y, 6, fill="#c0c0c0", stroke="#777", sw=1)
    br([("A", 1), ("A", 2), ("A", 3)], COL["5v"])                                   # +5V to pin 14
    br([("B", 2), ("C", 2), ("D", 2), ("E", 2), ("F", 2)], COL["gnd"])              # top GND bus
    for c in "BCEF":
        br([(c, 2), (c, 3)], COL["gnd"])                                            # pins 13, 12, 10, 9 to GND
    br([("E", 3), ("E", 4), ("E", 5), ("E", 6)], COL["gnd"])                         # links top bus to bottom GND
    br([("D", 6), ("E", 6)], COL["gnd"])                                             # pins 4 + 5
    br([("A", r) for r in range(6, 13)], COL["gnd"])                                 # pin 1 + R2 + rail
    br([("E", r) for r in range(6, 13)], COL["gnd"])
    br([("G", r) for r in range(6, 13)], COL["gnd"])                                 # pin 7
    br([(c, 12) for c in "ABCDEFG"], COL["gnd"])                                     # bottom bus
    br([("D", 11), ("D", 12)], COL["gnd"])                                           # GND IN
    br([("B", 6), ("B", 7), ("B", 8), ("B", 9)], COL["data"])                        # pin 2 -> R2 + DATA IN
    br([("C", 6), ("C", 7)], COL["data"])                                            # pin 3 -> R1
    br([("C", 10), ("C", 11)], COL["data"])                                          # R1 -> DIN UT
    # do-not-bridge marks
    for c, r, why in (("D", 3, "stift 11"), ("G", 3, "stift 8"), ("F", 6, "stift 6")):
        x, y = bot(c, r)
        s.line([(x - 9, y - 9), (x + 9, y + 9)], "#e00000", 3); s.line([(x - 9, y + 9), (x + 9, y - 9)], "#e00000", 3)
    notes_red = ["Röda kryss = stift 6, 8 och 11: utgångar som inte",
                 "används. Inget får lödas ihop med dem.",
                 "Se upp där signal och jord ligger bredvid varandra:",
                 "C11 (DIN UT) bredvid C12, A2 (+5 V) bredvid B2."]
    for i, t in enumerate(notes_red):
        s.text(760, 560 + 20 * i, t, 13, color="#b00")
    notes = ["Stift 1 = hörnet med pricken (A6), skåran åt vänster.",
             "R1 ligger ner (C7–C10). R2 står upp (B8–A8).",
             "C1 står upp (A2–B2).",
             "Byglar: avklippta motståndsben eller förtennad tråd.",
             "Grind 2–4 används inte: ingång och /OE till GND."]
    for i, t in enumerate(notes):
        s.text(250, 560 + 20 * i, t, 13, color="#444")
    s.save(f"{ROOT}/lightbar/guide/img/nivakort.svg")


def power_block():
    """Fuse + capacitors + fan-out on a 7 x 4 piece of perfboard."""
    s = SVG(1240, 500, "Strömblocket på experimentkort, 7 × 4 hål")
    s.text(20, 58, "Rad 1 = +5 V-skenan, rad 4 = GND-skenan. Säkringen sitter mellan USB-C:ns VBUS och +5 V-skenan.", 14, color="#444")
    top = perf_grid(s, 250, 140, 7, 4, title="OVANSIDAN")
    bot = perf_grid(s, 800, 140, 7, 4, mirror=True, title="UNDERSIDAN (spegelvänd!)")
    a1, a2 = top("A", 1), top("A", 2)
    s.line([a1, a2], "#9aa0a6", 3); s.circle(a1[0] - 20, (a1[1] + a2[1]) / 2, 14, fill="#f5d000", stroke="#8a7a00", sw=1.5)
    s.line([(a1[0] - 6, a1[1]), (a1[0] - 14, a1[1] + 6)], "#9aa0a6", 3); s.line([(a2[0] - 6, a2[1]), (a2[0] - 14, a2[1] - 6)], "#9aa0a6", 3)
    s.text(a1[0] - 20, (a1[1] + a2[1]) / 2 + 4, "F1", 11, "middle", "bold")
    c1, c4 = top("C", 1), top("C", 4)
    s.line([c1, c4], "#9aa0a6", 3)
    s.rect(c1[0] - 13, c1[1] + 12, 26, c4[1] - c1[1] - 24, fill="#1e3a8a", stroke="#0b1d4d", sw=1.5, r=8)
    s.rect(c1[0] - 13, c4[1] - 22, 26, 8, fill="#c7d2fe", stroke="none", sw=0, r=2)
    s.text(c1[0], (c1[1] + c4[1]) / 2 + 4, "C2", 11, "middle", "bold", color="#fff")
    d2, d3 = top("D", 2), top("D", 3)
    s.line([d2, d3], "#9aa0a6", 3); s.circle(d2[0], (d2[1] + d3[1]) / 2, 10, fill="#f2a541", stroke="#9c5a00", sw=1.5)
    s.text(d2[0], (d2[1] + d3[1]) / 2 + 4, "C3", 9, "middle", "bold")
    s.wire([top("A", 3), (top("A", 3)[0] - 45, top("A", 3)[1])], COL["vbus"], 5)
    s.text(top("A", 3)[0] - 52, top("A", 3)[1] + 5, "VBUS IN", 12, "end", "bold")
    s.wire([top("A", 4), (top("A", 4)[0] - 45, top("A", 4)[1] + 20)], COL["gnd"], 5)
    s.text(top("A", 4)[0] - 52, top("A", 4)[1] + 25, "GND IN", 12, "end", "bold")
    for c in "BEFG":
        s.wire([top(c, 1), (top(c, 1)[0], top(c, 1)[1] - 26)], COL["5v"], 5)
        s.wire([top(c, 4), (top(c, 4)[0], top(c, 4)[1] + 26)], COL["gnd"], 5)
        s.text(top(c, 1)[0], top(c, 1)[1] - 32, c, 12, "middle", "bold", color=COL["5v"])
        s.text(top(c, 4)[0], top(c, 4)[1] + 44, c, 12, "middle", "bold")

    def br(holes, color, sw=6):
        s.line([bot(c, r) for c, r in holes], color, sw)
        for c, r in holes:
            x, y = bot(c, r); s.circle(x, y, 6, fill="#c0c0c0", stroke="#777", sw=1)
    br([(c, 1) for c in "ABCDEFG"], COL["5v"])
    br([(c, 4) for c in "ABCDEFG"], COL["gnd"])
    br([("A", 2), ("A", 3)], COL["vbus"])
    br([("D", 1), ("D", 2)], COL["5v"]); br([("D", 3), ("D", 4)], COL["gnd"])
    notes = ["F1 = polyswitch 2,5 A, står upp i A1 och A2 (böj benen).",
             "C2 = 470 µF, ligger ner: + i C1, − i C4.",
             "     Den ljusa randen på C2 = minus, mot rad 4.",
             "C3 = 100 nF keramisk, står upp i D2–D3.",
             "Trådar ut, röd från rad 1 och svart från rad 4:",
             "     B = radarn, E = LED-listen (22 AWG),",
             "     F = C3-Zero, G = nivåkortet."]
    for i, t in enumerate(notes):
        s.text(250, 330 + 20 * i, t, 13, color="#444")
    s.text(800, 330, "A2–A3 är VBUS, före säkringen: de får INTE", 13, color="#b00")
    s.text(800, 350, "lödas ihop med A1 (+5 V) eller A4 (GND).", 13, color="#b00")
    s.save(f"{ROOT}/lightbar/guide/img/stromblock.svg")


def c3_pads():
    s = SVG(1240, 600, "ESP32-C3-Zero: plattorna vi använder")
    s.text(20, 58, "Vänster: framsidan (komponenterna, USB-C uppåt). Höger: baksidan, där siffrorna är tryckta. Samma kort, spegelvänt.", 14, color="#444")
    used = {"5V": ("+5 V från strömblocket", COL["5v"]), "GND": ("GND från strömblocket", COL["gnd"]),
            "0": ("→ nivåkortet DATA IN (B9)", COL["data"]), "3": ("← radarns TX", COL["rtx"]),
            "4": ("→ radarns RX", COL["rrx"]), "5": ("← radarns OUT", COL["rout"]),
            "19": ("USB D+", COL["usbdp"]), "18": ("USB D−", COL["usbdn"])}
    edge_a = ["5V", "GND", "3V3", "0", "1", "2", "3", "4", "5"]          # front: left edge, top down
    edge_b = ["21", "20", "19", "18", "10", "9", "8", "7", "6"]          # front: right edge, top down

    def draw(bx, by, front):
        bw, bh = 240, 330
        s.rect(bx, by, bw, bh, fill="#3d5a99" if front else "#2f4677", stroke="#1d2f5a", sw=3, r=14)
        s.rect(bx + 80, by - 18, 80, 40, fill="#b8bec7", stroke="#6b7280", sw=2, r=8)
        s.text(bx + 120, by + 6, "USB-C", 13, "middle", "bold")
        if front:
            s.rect(bx + 70, by + 120, 100, 100, fill="#20242a", stroke="#000", sw=2, r=6)
            s.text(bx + 120, by + 175, "ESP32-C3", 13, "middle", "bold", color="#fff")
        else:
            s.text(bx + 120, by + 175, "BAKSIDAN", 15, "middle", "bold", color="#fff")
        left, right = (edge_a, edge_b) if front else (edge_b, edge_a)
        for side, names in (("l", left), ("r", right)):
            for i, n in enumerate(names):
                y = by + 40 + i * 32
                x = bx if side == "l" else bx + bw
                u = used.get(n)
                s.rect(x - 8, y - 8, 16, 16, fill="#f4c542" if u else "#9aa5b1", stroke="#7a5c00" if u else "#555", sw=1.5, r=3)
                lab = n if n in ("5V", "GND", "3V3") else ("GP" + n if front else n)
                s.text(x + (16 if side == "l" else -16), y + 5, lab, 12, "start" if side == "l" else "end",
                       "bold" if u else "normal", color="#fff" if u else "#cfd6e4")
                if u and (side == "l") == front:
                    d = -1 if side == "l" else 1
                    s.wire([(x + 8 * d, y), (x + 60 * d, y)], u[1], 5)
                    s.text(x + 68 * d, y + 5, u[0], 13, "end" if d < 0 else "start", "bold")

    draw(300, 110, True)
    draw(700, 110, False)
    s.text(20, 498, "Används: 5V, GND, GP0, GP3, GP4, GP5, och på andra kanten 19 = USB D+ (blå) och 18 = USB D− (vit) från USB-C-kortet mitt på listen.", 13, color="#444")
    s.text(20, 520, "Rör inte GP2, GP8 och GP9 (startstift) eller GP10 (kortets lysdiod).", 13, color="#444")
    s.text(20, 542, "Källa: Waveshares pinout-bild och siffrorna på ditt eget kort (baksidan).", 13, color="#444")
    s.save(f"{ROOT}/lightbar/guide/img/c3-zero.svg")


# =====================================================================  KNOB
def knob_overview():
    s = SVG(1280, 860, "Ratten: hela kopplingen")
    s.text(20, 58, "Waveshare-kortets 8-poliga hylslist är navet. Allt kopplas dit via en egen 8-polig kontakt (se nästa bild).", 14, color="#444")
    # the board, seen from the back
    s.circle(260, 240, 140, fill="#20242a", stroke="#000", sw=3)
    s.circle(260, 240, 118, fill="#0b0b0b", stroke="#333", sw=2)
    s.text(260, 232, "Waveshare", 15, "middle", "bold", color="#fff")
    s.text(260, 252, "ESP32-S3-Touch-AMOLED-1.75", 12, "middle", color="#ddd")
    s.text(260, 272, "(baksidan)", 12, "middle", color="#aaa")
    # header
    names = ["VBUS", "GND", "3V3", "GPIO44", "GPIO43", "GPIO17", "GPIO18", "GPIO16"]
    hx, hy, step = 92, 450, 50
    s.rect(hx - 28, hy - 22, step * 7 + 56, 44, fill="#111", stroke="#000", sw=2, r=4)
    hp = {}
    for i, n in enumerate(names):
        x = hx + i * step
        s.rect(x - 8, hy - 8, 16, 16, fill="#f4c542", stroke="#7a5c00", sw=1.5, r=2)
        s.text(x, hy - 50, str(i + 1), 14, "middle", "bold")
        s.text(x, hy - 30, n, 11, "middle", "bold", color="#999" if n == "GPIO43" else "#111")
        hp[i + 1] = (x, hy + 8)
    s.text(hx + 175, hy - 72, "hylslisten (2,54 mm) på kortets baksida", 12, "middle", color="#444")
    # battery to the board's own connector
    board(s, 440, 200, 180, 120, "LiPo 3000 mAh", "MX1.25-kontakt, 2 poler", fill="#fff4f0", stroke="#b5452b")
    s.text(530, 286, "KONTROLLERA POLARITETEN", 11, "middle", "bold", color="#b00")
    s.text(530, 302, "med multimeter först!", 11, "middle", "bold", color="#b00")
    s.wire([(440, 236), (398, 236)], COL["5v"], 4)
    s.wire([(440, 256), (396, 256)], COL["gnd"], 4)
    s.text(370, 228, "BAT", 12, "middle", "bold", color="#fff")
    # TMAG + DRV + LRA
    board(s, 720, 90, 230, 140, "TMAG5273 A2", "Adafruit, 2 × Qwiic", fill="#eef6ff", stroke=COL["sda"])
    s.text(835, 214, "INT-platta", 12, "middle", "bold")
    board(s, 1010, 300, 230, 130, "DRV2605L", "Adafruit 2305, Qwiic", fill="#eef6ff", stroke=COL["sda"])
    s.wire([(950, 160), (1125, 160), (1125, 300)], COL["sda"], 7)
    s.label(1040, 150, "Qwiic–Qwiic 100 mm", COL["sda"], 12)
    s.circle(1125, 540, 36, fill="#c0c0c0", stroke="#555", sw=2)
    s.text(1125, 545, "LRA", 14, "middle", "bold")
    s.text(1125, 596, "VG1040003D", 12, "middle", color="#444")
    s.wire([(1112, 430), (1112, 505)], "#9aa5b1", 3); s.wire([(1138, 430), (1138, 505)], "#d62828", 3)
    s.text(1150, 470, "motor + och −", 12, "start", color="#444")
    # Qwiic from the header to the TMAG
    q = [(2, COL["gnd"], 196), (3, COL["3v3"], 184), (6, COL["sda"], 172), (7, COL["scl"], 160)]
    for k, (pn, col, ty) in enumerate(q):
        yb = 520 + 12 * k
        s.wire([hp[pn], (hp[pn][0], yb), (640 + 14 * k, yb), (640 + 14 * k, ty), (720, ty)], col, 4)
    s.label(560, 120, "Qwiic-kabel: svart GND, röd 3,3 V, blå SDA, gul SCL", COL["sda"], 12)
    s.wire([hp[8], (hp[8][0], 500), (835, 500), (835, 230)], "#ffffff", 4)
    s.text(845, 300, "INT → stift 8 (GPIO16): en extra tråd", 12, "start", "bold", color="#555")
    # switches
    for i in range(3):
        x = 470 + i * 120
        s.rect(x, 660, 90, 50, fill="#f0f0f0", stroke="#333", sw=2, r=4)
        s.text(x + 45, 690, f"D2FC #{i + 1}", 12, "middle", "bold")
        s.text(x + 12, 730, "COM", 11, "middle"); s.text(x + 78, 730, "NO", 11, "middle")
    s.wire([hp[4], (hp[4][0], 590), (440, 590), (440, 625), (788, 625), (788, 660)], "#8d99ae", 4)
    for i in range(2):
        s.wire([(548 + i * 120, 625), (548 + i * 120, 660)], "#8d99ae", 4)
    s.text(450, 618, "GPIO44 ← alla tre NO (parallellt)", 12, "start", "bold", color="#555")
    s.wire([hp[2], (hp[2][0], 760), (482, 760), (482, 710)], COL["gnd"], 4)
    for i in range(1, 3):
        s.wire([(482, 760), (482 + i * 120, 760), (482 + i * 120, 710)], COL["gnd"], 4)
    s.text(500, 780, "GND → alla tre COM", 12, "start", "bold", color="#555")
    # pogo + diode
    board(s, 900, 680, 340, 110, "Magnet-pogo, hona", "sitter i rattens botten", fill="#f3f3f3", stroke="#555")
    s.text(960, 670, "+", 20, "middle", "bold", color=COL["5v"]); s.text(1180, 670, "−", 20, "middle", "bold")
    dx, dy = 900, 600
    s.wire([(960, 680), (960, dy), (dx + 14, dy)], COL["5v"])
    s.add(f'<polygon points="{dx + 12},{dy - 12} {dx + 12},{dy + 12} {dx - 10},{dy}" fill="#333"/>')
    s.line([(dx - 12, dy - 13), (dx - 12, dy + 13)], "#333", 4)
    s.text(dx, dy - 22, "1N5819", 12, "middle", "bold")
    s.text(dx, dy + 30, "randen åt vänster (mot kortet)", 11, "middle", color="#444")
    s.wire([(dx - 14, dy), (700, dy), (700, 575), (hp[1][0], 575), hp[1]], COL["5v"])
    s.wire([(482, 760), (482, 820), (1180, 820), (1180, 790)], COL["gnd"], 4)
    s.text(700, 812, "GND → pogo −", 12, "start", "bold", color="#555")
    s.text(20, 838, "3,3 V (stift 3) matar sensorn och haptikkortet. VBUS (stift 1) = laddningen in: kortets AXP2101 laddar batteriet därifrån. Dioden håller USB-kabelns 5 V borta från pogo-kontakterna.", 12, color="#444")
    s.save(f"{ROOT}/knob/guide/img/koppling-ratten.svg")


def knob_plug():
    s = SVG(1140, 560, "Rattens 8-poliga kontakt (stiftlist som sticks i kortets hylslist)")
    s.text(20, 58, "Bryt av 8 stift från en 2,54 mm stiftlist. Löd trådarna på de korta ändarna och trä krympslang över varje.", 14, color="#444")
    rows = [("VBUS", [("från dioden", COL["5v"])]),
            ("GND", [("Qwiic svart", COL["gnd"]), ("brytarnas COM", COL["gnd"]), ("pogo −", COL["gnd"])]),
            ("3V3", [("Qwiic röd", COL["3v3"])]),
            ("GPIO44", [("brytarnas NO", "#8d99ae")]),
            ("GPIO43", [("tomt", None)]),
            ("GPIO17", [("Qwiic blå (SDA)", COL["sda"])]),
            ("GPIO18", [("Qwiic gul (SCL)", COL["scl"])]),
            ("GPIO16", [("TMAG INT", "#ffffff")])]
    x0, y0, step = 110, 190, 125
    s.rect(x0 - 40, y0 - 22, step * 7 + 80, 44, fill="#111", stroke="#000", sw=2, r=4)
    for i, (name, wires) in enumerate(rows):
        x = x0 + i * step
        s.rect(x - 9, y0 - 9, 18, 18, fill="#f4c542", stroke="#7a5c00", sw=1.5, r=2)
        s.text(x, y0 - 62, str(i + 1), 16, "middle", "bold")
        s.text(x, y0 - 38, name, 13, "middle", "bold", color="#999" if name == "GPIO43" else "#111")
        n = len(wires)
        for j, (txt, col) in enumerate(wires):
            ex = x + (j - (n - 1) / 2) * 60
            ey = y0 + (120 if n == 1 else 150 + j * 55)
            if col:
                s.wire([(x, y0 + 9), (ex, y0 + 60), (ex, ey)], col, 5)
            s.text(ex, ey + 22, txt, 12, "middle", "bold", color="#999" if col is None else "#111")
    s.text(20, 500, "Stift 2 (GND) får tre trådar: tvinna ihop dem, löd fast på stiftet, krympslang över. Stift 5 lämnas tomt.", 13, color="#444")
    s.text(20, 524, "Innan kontakten sticks in: mät med USB-C i att stift 1 och 2 på kortet ger cirka 5 V. Då vet du åt vilket håll listen sitter.", 13, color="#b00")
    s.save(f"{ROOT}/knob/guide/img/kontakt-8-pol.svg")


def dock():
    s = SVG(1000, 480, "Dockan: XIAO nRF52840 = hubben")
    s.text(20, 58, "XIAO:n sitter med sin USB-C i dockans baksida. Kabeln går till datorn och bär både tangentbordet och laddningen.", 14, color="#444")
    bx, by = 380, 120
    s.rect(bx, by, 200, 260, fill="#3d5a99", stroke="#1d2f5a", sw=3, r=14)
    s.rect(bx + 60, by - 20, 80, 40, fill="#b8bec7", stroke="#6b7280", sw=2, r=8)
    s.text(bx + 100, by + 6, "USB-C", 13, "middle", "bold")
    s.text(bx + 100, by + 140, "XIAO", 18, "middle", "bold", color="#fff")
    s.text(bx + 100, by + 162, "nRF52840", 13, "middle", color="#fff")
    lft = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]; rgt = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    for i, (l, r) in enumerate(zip(lft, rgt)):
        y = by + 40 + i * 32
        s.rect(bx - 8, y - 8, 16, 16, fill="#9aa5b1", stroke="#555", sw=1.5, r=3)
        s.text(bx + 16, y + 5, l, 12, "start", color="#ccc")
        used = r in ("5V", "GND")
        s.rect(bx + 192, y - 8, 16, 16, fill="#f4c542" if used else "#9aa5b1", stroke="#7a5c00" if used else "#555", sw=1.5, r=3)
        s.text(bx + 184, y + 5, r, 12, "end", "bold" if used else "normal", color="#fff" if used else "#ccc")
    p5, pg = (bx + 208, by + 40), (bx + 208, by + 72)
    # ptc
    s.rect(680, by + 22, 60, 36, fill="#f5d000", stroke="#8a7a00", sw=2, r=10)
    s.text(710, by + 45, "PTC", 13, "middle", "bold")
    s.text(710, by + 10, "0,75 A (41012197)", 12, "middle", color="#444")
    s.wire([p5, (680, p5[1])], COL["5v"])
    board(s, 800, 200, 170, 120, "Magnet-pogo", "hane (fjädrande)", fill="#f3f3f3", stroke="#555")
    s.text(830, 300, "+", 18, "middle", "bold", color=COL["5v"]); s.text(940, 300, "−", 18, "middle", "bold")
    s.wire([(740, p5[1]), (780, p5[1]), (780, 280), (815, 280)], COL["5v"])
    s.wire([pg, (760, pg[1]), (760, 330), (955, 330), (955, 300)], COL["gnd"])
    s.text(20, 420, "Mät först: 5 V mellan 5V och GND med USB-C i. PTC-säkringen skyddar datorns port om något", 13, color="#444")
    s.text(20, 440, "av metall fastnar på de magnetiska kontakterna och kortsluter dem.", 13, color="#444")
    s.text(20, 462, "Polerna: magneterna i pogo-paret passar bara åt ett håll, så + kan inte hamna mot −.", 13, color="#444")
    s.save(f"{ROOT}/knob/guide/img/dockan.svg")

# =====================================================================  HEADPHONE HANGER
def headphones_overview():
    s = SVG(1240, 750, "Hörlurshängaren: hela kopplingen")
    s.text(20, 58, "Allt sitter i basen under bordet. Röd = +5 V, svart = GND, blå/grön/gul/lila = motorns fyra styrsignaler.", 14, color="#444")
    # ULN2003A board
    board(s, 60, 90, 240, 250, "ULN2003A-kortet", "följer med motorn", fill="#eefaf2", stroke="#2b9348")
    u5 = pin(s, 300, 145, "+ (5–12 V)", "r"); ug = pin(s, 300, 170, "−", "r")
    uin = {n: pin(s, 300, 200 + i * 30, n, "r") for i, n in enumerate(["IN1", "IN2", "IN3", "IN4"])}
    s.text(80, 320, "bygeln bredvid + − ska sitta i", 12, color="#444")
    # motor + its cable (fixed plug)
    s.circle(160, 470, 58, fill="#cfd4da", stroke="#555", sw=2.5)
    s.text(160, 466, "28BYJ-48", 14, "middle", "bold"); s.text(160, 484, "5 V", 12, "middle", color="#444")
    for i, c in enumerate(["#1f6fd1", "#f48fb1", "#e9c400", "#f08c00", "#d62828"]):
        s.line([(132 + i * 14, 414), (132 + i * 14, 340)], c, 4)
    s.text(212, 380, "motorns kontakt: passar bara åt ett håll", 12, color="#444")
    # XIAO
    board(s, 520, 110, 200, 300, "XIAO ESP32C3", "USB-C uppåt, sett ovanifrån")
    left = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]; right = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    xl = {n: pin(s, 520, 170 + i * 30, n, "l", used=n in ("D1", "D2", "D3", "D4", "D5")) for i, n in enumerate(left)}
    xr = {n: pin(s, 720, 170 + i * 30, n, "r", used=n in ("5V", "GND", "D10")) for i, n in enumerate(right)}
    s.rect(590, 96, 60, 22, fill="#c9ced6", stroke="#555", sw=1.5, r=4); s.text(620, 112, "USB-C", 11, "middle")
    s.text(620, 395, "U.FL: antennen MÅSTE sitta i", 12, "middle", color="#b00", italic=True)
    # bare A3144 Hall switch (SIP-3), face down in the floor
    board(s, 280, 470, 190, 160, "A3144 (Hall)", "41035744, textsidan nedåt", fill="#fff4f0", stroke="#b5452b")
    hd = pin(s, 470, 530, "3 OUT", "r"); hp = pin(s, 470, 560, "1 VCC", "r"); hg = pin(s, 470, 590, "2 GND", "r")
    s.text(375, 650, "benen räknas från vänster, textsidan mot dig", 12, "middle", color="#b00", italic=True)
    # mouse switch
    board(s, 940, 470, 240, 150, "Mikrobrytaren", "i navet, under knappen", fill="#f3f0fb", stroke="#7b2cbf")
    sc = pin(s, 940, 530, "COM", "l"); pin(s, 940, 560, "NC", "l", used=False); sn = pin(s, 940, 590, "NO", "l")
    # power to the ULN board, over the top
    s.wire([xr["5V"], (760, 170), (760, 88), (340, 88), (340, u5[1]), u5], COL["5v"])
    s.wire([xr["GND"], (775, 200), (775, 74), (325, 74), (325, ug[1]), ug], COL["gnd"])
    s.label(550, 82, "ULN-ström 13 cm", COL["5v"], 11)
    # step signals: straight across
    for n, d, c in (("IN1", "D1", COL["sda"]), ("IN2", "D2", COL["rtx"]), ("IN3", "D3", COL["data"]), ("IN4", "D4", COL["rout"])):
        s.wire([uin[n], xl[d]], c)
    s.label(400, 324, "4 trådar, 13 cm", COL["sda"], 11)
    # Hall: signal from the left, power from the right side under the board
    s.wire([xl["D5"], (495, 320), (495, hd[1]), hd], COL["rrx"])
    s.wire([xr["5V"], (800, 170), (800, hp[1]), hp], COL["5v"])
    s.add(f'<circle cx="760" cy="170" r="5" fill="{COL["5v"]}"/>')
    s.wire([xr["GND"], (820, 200), (820, hg[1]), hg], COL["gnd"])
    s.add(f'<circle cx="775" cy="200" r="5" fill="{COL["gnd"]}"/>')
    s.label(640, 553, "Hall 10 cm, på 5 V (A3144 vill ha 4,5–24 V)", COL["5v"], 11)
    # switch
    s.wire([xr["D10"], (860, 260), (860, sn[1]), sn], "#0f9d9a")
    s.wire([(820, 200), (880, 200), (880, sc[1]), sc], COL["gnd"])
    s.add(f'<circle cx="820" cy="200" r="5" fill="{COL["gnd"]}"/>')
    s.label(1000, 450, "brytaren 12 cm", "#0f9d9a", 11)
    s.text(20, 700, "Ström: en USB-laddare (5 V, minst 1 A) i XIAO:ns egen USB-C genom hålet i basen. 5V-stiftet matar motorkortet och A3144:an. OUT drar bara ner till GND (D5:s pull-up håller 3,3 V).", 13, color="#444")
    s.text(20, 722, "D0, D8 och D9 styr hur C3:an startar: lämna dem fria. Mikrobrytaren: COM till GND, NO till D10 (XIAO:ns inbyggda pull-up).", 13, color="#444")
    s.save(f"{ROOT}/headphones/guide/img/koppling-hangare.svg")


if __name__ == "__main__":
    lightbar_overview(); level_board(); power_block(); c3_pads()
    knob_overview(); knob_plug(); dock()
    headphones_overview()
