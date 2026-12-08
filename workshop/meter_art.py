#!/usr/bin/env python3
"""Pictures for the multimeter steps: a generic meter (dial, jacks, display) and where the two probes go.

    python3 workshop/meter_art.py knob        (writes site/knob/meter/*.svg; stdlib only)

The meter is a generic, schematic drawing, not a photo of any model. The dial position, the jacks and
the probe tips are what matter; your meter's labels may look a little different, so check its manual.
The board's pin numbers come from knob.yaml, which is only as good as the guide's numbering (see AUDIT.md).
"""
import html
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = "Helvetica, Arial, sans-serif"
DIAL = {  # mode -> (dial label, display text). The display is left blank on purpose: it is not an expected value.
    "dc_volt": ("V⎓", "-.-- V"),
    "ohm": ("Ω", "-.-- Ω"),
    "diode": ("►|", "-.-- V"),
}
PIN_NAMES = {1: "VBUS", 2: "GND", 3: "3V3", 4: "GPIO44", 5: "GPIO43", 6: "GPIO17", 7: "GPIO18", 8: "GPIO16"}


def t(x, y, s, size=14, anchor="start", weight="normal", fill="#1b1b1b"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}">{html.escape(s)}</text>')


def meter(x, y, mode):
    """A generic digital multimeter at (x, y), 260 x 420. The dial points at the mode."""
    out = [f'<rect x="{x}" y="{y}" width="260" height="420" rx="26" fill="#2b2f36" stroke="#111" stroke-width="3"/>']
    out.append(f'<rect x="{x + 40}" y="{y + 28}" width="180" height="70" rx="6" fill="#c9dfc0" stroke="#111" stroke-width="2"/>')
    disp = DIAL[mode][1] if mode in DIAL else "—"
    out.append(t(x + 130, y + 76, disp, 30, "middle", "bold", "#7d8a7a"))
    cx, cy, r = x + 130, y + 215, 72
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="#15181c"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#5a6370" stroke="#111" stroke-width="2"/>')
    # selected position: the pointer and a highlight ring
    sel = DIAL[mode][0] if mode in DIAL else None
    labels = [("V⎓", -90), ("Ω", -30), ("►|", 30), ("A", 90), ("•)))", 150), ("OFF", 210)]
    import math
    for lab, ang in labels:
        a = math.radians(ang)
        lx, ly = cx + (r + 28) * math.cos(a), cy + (r + 28) * math.sin(a)
        hit = lab == sel
        out.append(t(lx, ly + 5, lab, 14, "middle", "bold" if hit else "normal", "#ffd54a" if hit else "#dfe3e8"))
    if sel:
        ang = [a for lab, a in labels if lab == sel][0]
        a = math.radians(ang)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(a):.1f}" y2="{cy + r * math.sin(a):.1f}" '
                   f'stroke="#ffd54a" stroke-width="7" stroke-linecap="round"/>')
    # jacks: COM (black), VΩmA (red), 10A
    jy = y + 356
    for jx, name, col in ((x + 60, "COM", "#111"), (x + 130, "VΩmA", "#c62828"), (x + 200, "10A", "#555")):
        out.append(f'<circle cx="{jx}" cy="{jy}" r="14" fill="#15181c" stroke="{col}" stroke-width="5"/>')
        out.append(t(jx, jy + 34, name, 13, "middle", "bold", "#e8ebef"))
    return "\n".join(out)


def header(x, y, black, red):
    """The 8 header holes in a row, numbered as the guide does. Probe tips on the chosen pins."""
    out = [f'<rect x="{x - 22}" y="{y - 40}" width="{8 * 48 + 16}" height="110" rx="10" fill="#26408b" stroke="#1d2f5a" stroke-width="2"/>']
    out.append(t(x - 14, y - 52, "8-polig hylslist på kortets baksida (stift 1 = pricken)", 13, "start", "bold", "#555"))
    for i in range(1, 9):
        hx = x + (i - 1) * 48
        out.append(f'<rect x="{hx - 14}" y="{y}" width="28" height="28" rx="3" fill="#f4c542" stroke="#7a5c00" stroke-width="1.5"/>')
        out.append(t(hx, y - 12, str(i), 15, "middle", "bold", "#fff"))
        out.append(t(hx, y + 52, PIN_NAMES[i], 11, "middle", "bold", "#e8ebef"))
    out.append(f'<circle cx="{x - 4}" cy="{y + 4}" r="4" fill="#fff"/>')  # pin 1 marker (the dot on the real board)
    for pin, col, lab in ((black, "#111", "svart"), (red, "#c62828", "röd")):
        if isinstance(pin, int):
            hx = x + (pin - 1) * 48
            out.append(f'<circle cx="{hx}" cy="{y + 14}" r="18" fill="none" stroke="{col}" stroke-width="5"/>')
            out.append(f'<circle cx="{hx}" cy="{y + 14}" r="6" fill="{col}"/>')
    return "\n".join(out)


def caption(x, y, lines):
    return "\n".join(t(x, y + i * 22, s, 15, "start", "bold" if i == 0 else "normal", "#1b1b1b") for i, s in enumerate(lines))


def svg(name, w, h, body):
    path = os.path.join(ROOT, "workshop", "site", "knob", "meter", f"{name}.svg")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<rect width="100%" height="100%" fill="#ffffff"/>' + "\n".join(body) + "</svg>\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    return f"knob/meter/{name}.svg"


PROBE_TXT = {"diode_anode": "dioden, änden utan rand", "diode_cathode": "dioden, randänden",
             "bat_plus_wire": "batteritrådens +", "bat_minus_wire": "batteritrådens −",
             "pogo_ring_plus": "pogo + i ratten", "dock_pogo_plus": "dockans pogo +", "dock_pogo_minus": "dockans pogo −",
             "xiao_5v": "XIAO:ns 5V", "xiao_gnd": "XIAO:ns GND"}


def measurement_art(m):
    """One picture per measurement: the meter's dial and probes, and the board or component with the probes."""
    mode = m["mode"]
    body = []
    body.append(meter(30, 40, mode))
    if m["id"] in ("xiao_5v", "dock_pogo_in_dock"):  # drawn by the guide (see build.py), no sketch
        return None
    if m["black"].startswith("H") or m["red"].startswith("H"):
        bl = int(m["black"][1:]) if m["black"].startswith("H") else None
        rd = int(m["red"][1:]) if m["red"].startswith("H") else None
        body.append(header(420, 240, bl, rd))
        body.append(t(420, 380, ("Svart spets: stift %d" % bl) if bl else ("Svart spets: " + PROBE_TXT[m["black"]]), 16, "start", "bold", "#111"))
        body.append(t(420, 402, ("Röd spets: stift %d" % rd) if rd else ("Röd spets: " + PROBE_TXT[m["red"]]), 16, "start", "bold", "#c62828"))
    else:
        body.append(component_art(420, 120, m))
    body.append(caption(420, 470, [
        "Så här mäter du (displayen är tom här: ditt värde visas när du mäter):",
        f"Vredet: {DIAL[mode][0] if mode in DIAL else ''} · röd sond i VΩmA-uttaget · svart i COM",
        "Förväntat: " + m["expect_text"],
    ]))
    return svg(f"m-{m['id']}", 1100, 520, body)


def component_art(x, y, m):
    """Diode or battery: a schematic sketch of the part, with the two probes and their names."""
    out = []
    if m["id"] == "diode":
        out.append(f'<rect x="{x + 40}" y="{y + 130}" width="180" height="60" rx="8" fill="#3a3a3a" stroke="#111" stroke-width="2"/>')
        out.append(f'<rect x="{x + 176}" y="{y + 130}" width="22" height="60" fill="#e8e8e8"/>')  # the band = cathode
        out.append(t(x + 40, y + 120, "Randen (katoden)", 14, "start", "bold"))
        out.append(f'<circle cx="{x + 52}" cy="{y + 160}" r="18" fill="none" stroke="#c62828" stroke-width="5"/>')
        out.append(f'<circle cx="{x + 210}" cy="{y + 160}" r="18" fill="none" stroke="#111" stroke-width="5"/>')
        out.append(t(x + 52, y + 220, "Röd: den vanliga änden (anoden)", 14, "start", "bold", "#c62828"))
        out.append(t(x + 210, y + 250, "Svart: randänden (katoden)", 14, "middle", "bold"))
    elif m["id"] != "battery":  # any other component: name the two probe points
        out.append(f'<rect x="{x + 40}" y="{y + 110}" width="260" height="90" rx="8" fill="#c9d0d6" stroke="#333" stroke-width="2"/>')
        out.append(t(x + 170, y + 150, "Delen du mäter på", 15, "middle", "bold"))
        out.append(t(x + 340, y + 150, "Svart: " + PROBE_TXT[m["black"]], 14, "start", "bold"))
        out.append(t(x + 340, y + 175, "Röd: " + PROBE_TXT[m["red"]], 14, "start", "bold", "#c62828"))
    else:  # battery plug, two wires
        out.append(f'<rect x="{x + 40}" y="{y + 110}" width="220" height="90" rx="8" fill="#c9d0d6" stroke="#333" stroke-width="2"/>')
        out.append(f'<line x1="{x + 260}" y1="{y + 130}" x2="{x + 320}" y2="{y + 130}" stroke="#c62828" stroke-width="6"/>')
        out.append(f'<line x1="{x + 260}" y1="{y + 180}" x2="{x + 320}" y2="{y + 180}" stroke="#111" stroke-width="6"/>')
        out.append(t(x + 340, y + 136, "Tråden som ska bli + (röd)", 14, "start", "bold", "#c62828"))
        out.append(t(x + 340, y + 186, "Tråden som ska bli − (svart)", 14, "start", "bold"))
        out.append(t(x + 40, y + 96, "LiPo-kontakten (koppla INTE in den i kortet än)", 14, "start", "bold"))
    return "\n".join(out)


def basics():
    body = [meter(40, 40, "dc_volt")]
    body.append(t(360, 80, "1  Skärmen: visar värdet.", 16, "start", "bold"))
    body.append(t(360, 110, "2  Vredet: väljer vad som mäts.", 16, "start", "bold"))
    body.append(t(360, 140, "3  Röd sond: i jacket VΩmA.", 16, "start", "bold", "#c62828"))
    body.append(t(360, 170, "4  Svart sond: i jacket COM.", 16, "start", "bold"))
    body.append(t(360, 200, "5  10A-jacket: lämna tomt för allt i den här guiden.", 16, "start", "bold"))
    body.append(caption(360, 260, [
        "Tre regler för hela guiden:",
        "• Spänning (V⎓): mät med strömmen på. Säkert, med de mätpunkter guiden anger.",
        "• Diod (►|) och Ω: mät BARA när det inte är ström på kretsen. Aldrig på ett kort som är inkopplat.",
        "• Två spetsar får aldrig röra varandra utan att något är mellan. Det är en kortslutning.",
        "• Om något är oväntat: dra ur, sluta mäta, läs guiden igen.",
    ]))
    return svg("basics", 1100, 460, body)


def main():
    with open(os.path.join(HERE, "knob.yaml"), encoding="utf-8") as f:
        d = yaml.safe_load(f)
    written = [basics()]
    for m in d["measurements"]:
        written.append(measurement_art(m))
    print("wrote", len(written), "pictures to workshop/site/knob/meter/")


if __name__ == "__main__":
    main()
