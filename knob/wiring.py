#!/usr/bin/env python3
"""The knob's and the dock's wires: real routes, real thicknesses, and a check that every one of them fits.

    python3 wiring.py OUTDIR        (in the cadtools image, like knob.py; knob.py calls it too)

Each strand is a centre line through waypoints with round bends, swept with the wire's outside diameter.
Cables of several strands (the Qwiic cables, the battery lead) lie flat side by side; the LRA pair is twisted.
The plugs, the solder joints and the heat shrink are drawn too.

The check (report.json, also printed): every strand, plug and sleeve against every printed and bought part, at rest
and pressed (the plate and everything on it 0.5 mm down; a strand follows in proportion to how far along it is from
its fixed end), and every strand against every other strand. A strand may touch the part it is soldered or plugged
to within its last few mm, nothing else.

Writes OUTDIR/wiring/: wires.json (centre lines, colours, lengths: the wiring film reads it), report.json, and
one STL per strand and connector.

Coordinates as in knob.py (knob: z = 0 at its bottom, -y towards you; dock: its own frame). Assumptions that only
the real parts can settle are marked ASSUMED.
"""
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

import knob as K

STEP = 0.4  # centre-line sample spacing
BEND = 1.5  # bend radius at a waypoint, unless given
SIDES = 12

# Outside diameters. 28 AWG PVC hookup wire ~0.9, 30 AWG ~0.6, a Qwiic cable's 28 AWG strands ~0.8,
# a LiPo's silicone lead ~1.0
OD28, OD30, ODQ, ODBAT = 0.9, 0.6, 0.8, 1.0
COL = {"black": "#1b1b1b", "red": "#c62828", "blue": "#1f5fbf", "yellow": "#e6c229", "grey": "#9aa3ad",
       "white": "#ececec", "solder": "#c9ccd1", "shrink": "#26282b", "jst": "#efede6", "gold": "#d4a72c",
       "plug": "#202225", "lead": "#b8bcc2"}

# ── centre lines ────────────────────────────────────────────────────────────


def resample(p, step=STEP):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    keep = np.r_[True, np.diff(d) > 1e-9]
    p, d = p[keep], d[keep]
    s = np.linspace(0, d[-1], max(2, int(math.ceil(d[-1] / step)) + 1))
    return np.column_stack([np.interp(s, d, p[:, i]) for i in range(3)])


def path(*pts, r=BEND):
    """A centre line through the waypoints, every corner a circular bend of radius r (less where a leg is short)."""
    P = [np.asarray(p, float) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = b - a, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        th = math.acos(max(-1.0, min(1.0, float(u @ v))))
        if th < 1e-3:
            out.append(b)
            continue
        t = min(r * math.tan(th / 2), 0.49 * lu, 0.49 * lv)
        rr = t / math.tan(th / 2)
        n = v - (u @ v) * u
        n /= np.linalg.norm(n)
        o = b - t * u + rr * n
        for f in np.linspace(0, th, max(3, int(math.ceil(rr * th / 0.2)))):
            out.append(o + rr * (-n * math.cos(f) + u * math.sin(f)))
    out.append(P[-1])
    return resample(np.array(out))


def join(*ps):
    out = [ps[0]]
    for p in ps[1:]:
        out.append(p[1:] if np.linalg.norm(p[0] - out[-1][-1]) < 1e-6 else p)
    return resample(np.vstack(out))


def frames(p, lat0=None, flat=False):
    """Tangents and a lateral axis carried along without twisting (starts horizontal unless given).
    flat: the lateral axis stays horizontal wherever the line is not near vertical (a cable lying on a floor)."""
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    L = np.cross([0.0, 0.0, 1.0], T[0]) if lat0 is None else np.asarray(lat0, float)
    if np.linalg.norm(L) < 1e-6:
        L = np.cross([1.0, 0.0, 0.0], T[0])
    out = []
    for t in T:
        h = np.cross([0.0, 0.0, 1.0], t)
        if flat and np.linalg.norm(h) > 0.5:
            L = h if h @ L >= 0 else -h
        L = L - (L @ t) * t
        L = L / np.linalg.norm(L)
        out.append(L)
    L = np.array(out)
    return T, L, np.cross(T, L)


def ribbon(c, n, pitch, lat0=None, twist=0.0):
    """n strands round centre line c: side by side (a flat cable), or twisted (twist = turns per mm)."""
    T, L, U = frames(c, lat0, flat=not twist)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    out = []
    for j in range(n):
        if twist:
            rho = pitch / (2 * math.sin(math.pi / n))
            a = 2 * math.pi * (twist * s + j / n)
            out.append(c + rho * (np.cos(a)[:, None] * L + np.sin(a)[:, None] * U))
        else:
            out.append(c + ((j - (n - 1) / 2) * pitch) * L)
    return out


def onward(p, *pts, r=BEND, lead=1.2):
    """Carry strand p on through more waypoints (keeps its direction for `lead` mm first)."""
    t = p[-1] - p[-4]
    t /= np.linalg.norm(t)
    return join(p, path(p[-1], p[-1] + lead * t, *pts, r=r))


def back(p, *pts, r=BEND, lead=1.2):
    """Start strand p earlier: from the first of pts, through the rest, into p's start."""
    t = p[0] - p[3]
    t /= np.linalg.norm(t)
    return join(path(*pts, p[0] + lead * t, p[0], r=r), p)


# ── solids ──────────────────────────────────────────────────────────────────


def tube(p, d, k=SIDES):
    T, L, U = frames(p)
    a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    ring = np.cos(a)[None, :, None] * L[:, None, :] + np.sin(a)[None, :, None] * U[:, None, :]
    n = len(p)
    v = np.vstack([(p[:, None, :] + d / 2 * ring).reshape(-1, 3), p[0], p[-1]])
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij")
    a0, a1 = i * k + j, i * k + (j + 1) % k
    f = np.concatenate([np.stack([a0, a1, a1 + k], -1).reshape(-1, 3), np.stack([a0, a1 + k, a0 + k], -1).reshape(-1, 3)])
    c0, c1, jj = n * k, n * k + 1, np.arange(k)
    caps = np.concatenate([np.stack([np.full(k, c0), (jj + 1) % k, jj], -1),
                           np.stack([np.full(k, c1), (n - 1) * k + jj, (n - 1) * k + (jj + 1) % k], -1)])
    return trimesh.Trimesh(v, np.concatenate([f, caps]), process=False)


def to_manifold(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def obox(centre, x_axis, size, z0, z1):
    """A box size = (along x_axis, across) in plan, z0..z1, centred on `centre` (x, y)."""
    a = math.degrees(math.atan2(x_axis[1], x_axis[0]))
    return K.box(-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2, z0, z1).rotate((0, 0, a)).translate(
        (centre[0], centre[1], 0))


def blob(p, r=0.7):
    return Manifold.sphere(r, 16).translate(tuple(float(v) for v in p))


# ── the harness ─────────────────────────────────────────────────────────────

HY = K.HEADER_Y
PIN_X = {k: (k - 4.5) * 2.54 for k in range(1, 9)}  # ASSUMED: pin 1 at -x (turn the plug to match, guide ch. 10)
PLUG_Z0, PIN_Z0 = 23.0, 20.0  # our 8-pin plug: plastic 23.0-25.5 (its long pins in the board's socket), short pins to 20.0
SLEEVE = (19.4, 22.9)  # heat shrink over each soldered pin
RUN = K.Z_MID1 + 0.6  # a wire lying on the mid frame (centre height; 0.9 wire)
ZG = K.Z_MID0 + 0.1  # in the groove under the mid frame (0.6 wire: 12.3-12.9; battery top 11.6, groove roof 13.5)


def tmag_frame():
    x, y, a = K.tmag_at()
    d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    n = np.array([-d[1], d[0]])
    return np.array([x, y]), d, n


def build():
    """All strands and connectors. Strand: name -> dict(pts, od, colour, cable, group, ends, attach, moving, skip)."""
    S, C = {}, {}

    def strand(name, pts, od, colour, cable, ends, attach=((), ()), moving=(False, False), skip=(2.5, 2.5),
               group="knob"):
        S[name] = dict(pts=pts, od=od, colour=COL[colour], cable=cable, group=group, ends=ends,
                       attach=(set(attach[0]), set(attach[1])), moving=moving, skip=skip)

    def conn(name, m, colour, moving=False, group="knob", seats=()):
        C[name] = dict(m=m, colour=COL[colour], moving=moving, group=group, seats=set(seats))

    def into_pin(k, dx=0.0):
        """The last two waypoints: the corner under pin k (dx beside it), then up into its sleeve."""
        return [(PIN_X[k] + dx, HY, RUN), (PIN_X[k] + 0.3 * dx, HY, 21.8)]

    plug_parts = {"header_plug", "pcb", "pcb_parts"}
    # ── the 8-pin plug: plastic, 8 short pins, a sleeve on each used pin ──
    body = K.box(-10.16, 10.16, HY - 1.27, HY + 1.27, PLUG_Z0, PLUG_Z0 + 2.5)
    pins = K.union([K.box(x - 0.32, x + 0.32, HY - 0.32, HY + 0.32, PIN_Z0, PLUG_Z0 + 0.01) for x in PIN_X.values()])
    conn("plug8", body, "plug", True, seats=plug_parts)
    conn("plug8_pins", pins, "gold", True, seats=plug_parts | {"plug8"})
    for k in (1, 2, 3, 4, 6, 7, 8):
        d = 2.3 if k == 2 else 1.5
        conn(f"sleeve_{k}", K.cyl(d, *SLEEVE, PIN_X[k], HY, seg=24), "shrink", True, seats={"plug8_pins", "plug8"})

    # ── TMAG5273 (under the plate, parts down) and its two Qwiic plugs ──
    c, d, n = tmag_frame()
    zt = K.Z_PLATE0 + K.TMAG_POCKET - K.ADA_T - 0.02  # its parts side
    jz = (zt - 2.95, zt + 0.02)
    jzc = (jz[0] + jz[1]) / 2
    for end, sgn in (("a", -1), ("b", 1)):  # a: -d end (Qwiic 1, to the plug), b: +d end (Qwiic 2, to the DRV)
        conn(f"jst_tmag_{end}", obox(c + sgn * 14.25 * d, d, (4.7, 6.0), *jz), "jst", True,
             seats={"tmag"})
    # INT pad: on the header row along the board's inner edge (ASSUMED position), soldered from the parts side
    int_pad = c - 6.35 * d + 7.62 * n
    conn("solder_int", blob((*int_pad, zt - 0.3), 0.6), "solder", True, seats={"tmag"})

    # ── DRV2605L (in the mid frame, parts up): Qwiic in at its +x end, the LRA on its motor pads ──
    dx, dy = K.DRV_AT
    jd = (K.Z_MID1 + 0.02, K.Z_MID1 + 2.97)
    conn("jst_drv", obox((dx + 14.65, dy), (1, 0), (4.7, 6.0), *jd), "jst", seats={"drv2605"})
    mpad = [(dx - 1.27, dy + 7.6), (dx + 1.27, dy + 7.6)]  # motor - / + (ASSUMED position)
    for i, (x, y) in enumerate(mpad):
        conn(f"solder_motor_{i}", blob((x, y, K.Z_MID1 + 0.3), 0.6), "solder", seats={"drv2605"})

    # ── Qwiic 1: the cut-off Qwiic cable, TMAG -> our plug (black 2, red 3, blue 6, yellow 7) ──
    qa = c - 16.6 * d  # where the strands leave the plug
    c1 = path((*qa, jzc), (*(qa - 1.5 * d), jzc), (*(qa - 2.6 * d + np.array([-1.0, 0])), RUN), (20.0, -26.0, RUN),
              (12.5, -26.0, RUN), r=4.0)
    q1 = ribbon(c1, 4, 1.0, lat0=(*n, 0))  # heading west the last strand lies furthest north
    order = ["black", "red", "blue", "yellow"]
    pin_of = {"yellow": 7, "blue": 6, "red": 3, "black": 2}
    for s, colour in zip(q1, order):
        k = pin_of[colour]
        off = 0.55 if k == 2 else 0.0
        pts = onward(s, (PIN_X[k] + off, s[-1][1], RUN), *into_pin(k, off), r=1.2)
        strand(f"q1_{colour}", pts, ODQ, colour, "qwiic_1", ("TMAG (Qwiic)", f"stift {k}"),
               attach=({"tmag", "jst_tmag_a", "plate"}, plug_parts | {"plug8_pins", f"sleeve_{k}"}),
               moving=(True, True), skip=(1.0, 4.0))

    # ── Qwiic 2: TMAG -> DRV2605L, plugs at both ends ──
    qb = c + 16.6 * d
    qd = np.array([dx + 17.0, dy])
    # the 100 mm cable is ~45 mm longer than the way across: the rest lies as one wide loop in the free north-east
    c2 = path((*qb, jzc), (*(qb + 1.5 * d), jzc), (*(qb + 3.5 * d + np.array([-2.5, 1.5])), RUN), (37.0, 22.0, RUN),
              (30.5, 31.0, RUN), (20.0, 30.0, RUN), (11.0, 24.0, RUN), (7.0, 16.5, RUN), (2.0, 13.5, RUN), (qd[0] + 4.0, 13.0, RUN),
              (qd[0] + 1.5, dy, sum(jd) / 2), (qd[0], dy, sum(jd) / 2), r=4.0)
    for s, colour in zip(ribbon(c2, 4, 1.0, lat0=(*(-n), 0)), ["black", "red", "blue", "yellow"]):
        strand(f"q2_{colour}", s, ODQ, colour, "qwiic_2", ("TMAG (Qwiic)", "DRV2605L (Qwiic)"),
               attach=({"tmag", "jst_tmag_b", "plate"}, {"drv2605", "jst_drv", "mid_frame"}),
               moving=(True, False), skip=(1.0, 1.0))

    # ── INT: TMAG's INT pad -> pin 8 ──
    pts = path((*int_pad, zt - 0.2), (*int_pad, RUN + 0.9), (14.0, HY + 2.2, RUN + 0.9), (PIN_X[8] + 2.0, HY, RUN),
               *into_pin(8), r=1.2)
    strand("int", pts, OD28, "white", "int_wire", ("TMAG INT", "stift 8"),
           attach=({"tmag", "solder_int", "plate"}, plug_parts | {"plug8_pins", "sleeve_8"}),
           moving=(True, True), skip=(1.5, 4.0))

    # ── the switch: COM (black) -> pin 2, NO (grey) -> pin 4; soldered under the mid frame, in the groove ──
    pc = sum(K.sw_body_x()) / 2
    tip = K.Z_SW0 - 3.5
    for name, px, gx, k, colour in (("com", pc - 5.08, pc - 1.2, 2, "black"), ("no", pc + 5.08, pc + 1.2, 4, "grey")):
        conn(f"solder_{name}", blob((px, 0.0, tip + 0.1), 0.55), "solder", seats={"switch"})
        pts = path((px, 0.0, tip + 0.9), (px, 0.0, ZG), (gx, 0.0, ZG), (gx, -11.6, ZG), (gx, -12.6, RUN),
                   (PIN_X[k] + 0.8 * (k == 2), HY + 2.6, RUN), *into_pin(k, 0.8 * (k == 2)), r=0.9)
        strand(f"sw_{name}", pts, OD30, colour, f"sw_{name}", ("brytaren " + name.upper(), f"stift {k}"),
               attach=({"switch", "mid_frame", f"solder_{name}"}, plug_parts | {"plug8_pins", f"sleeve_{k}"}),
               moving=(False, True), skip=(1.5, 4.0))

    # ── LRA (on the plate floor, in the post) -> DRV motor pads, a twisted pair down the plate's hole ──
    lx, ly = K.LRA_AT
    z_tab = K.Z_TOP - 1.5 + 0.02 + 0.63
    hole = (lx + K.LRA_D / 2 + 4.5, ly + 1.5)
    pads = [(lx + K.LRA_D / 2 + 2.6, ly - 1.2), (lx + K.LRA_D / 2 + 2.6, ly + 1.2)]
    for i, p in enumerate(pads):
        conn(f"solder_lra_{i}", blob((*p, z_tab + 0.15), 0.5), "solder", True, seats={"lra"})
    cl = path((hole[0], hole[1], z_tab + 1.4), (hole[0], hole[1], K.Z_PLATE0 - 1.6), (hole[0], 21.0, RUN + 1.5),
              (dx + 3.0, 21.2, RUN + 1.5), (dx, 21.2, RUN + 1.5), r=2.5)
    pair = ribbon(cl, 2, OD30, twist=1 / 7.0)
    for i, (s, colour) in enumerate(zip(pair, ["red", "black"])):
        s = back(s, (pads[i][0] - 0.6, pads[i][1], z_tab + 0.2), (hole[0] - 0.3, hole[1], z_tab + 0.5), r=0.8)
        s = onward(s, (mpad[1 - i][0], dy + 10.0, RUN), (mpad[1 - i][0], mpad[1 - i][1] + 0.3, K.Z_MID1 + 0.35), r=0.9)
        strand(f"lra_{colour}", s, OD30, colour, "lra_wires", ("LRA", "DRV2605L motor"),
               attach=({"lra", "plate", f"solder_lra_{i}"}, {"drv2605", "mid_frame", f"solder_motor_{1 - i}"}),
               moving=(True, False), skip=(1.5, 1.5))

    # ── charging: pogo half (flat, in the bottom) -> diode -> pin 1, pogo - -> pin 2 ──
    py = -K.BASE_W / 2 + K.POGO_AT
    pz = K.POGO_H + 0.9  # the PCB pins' tips, in the pocket in the boss
    plus, minus = (1.25, py), (-1.25, py)  # ASSUMED: + at +x (test the pair before gluing, guide ch. 8)
    conn("pogo_legs", K.union([K.box(x - 0.3, x + 0.3, py - 0.3, py + 0.3, K.POGO_H - 0.1, pz) for x in (-1.25, 1.25)]),
         "gold", seats={"pogo_pads"})
    dzc, dyc = K.FLOOR + 1.75, -41.8  # the diode, a bit up off the floor so its sleeve clears it
    ca, an = (0.2, dyc), (9.0, dyc)  # its lead ends: cathode (stripe) at -x, towards the notch; anode at +x
    leads = K.union([Manifold.cylinder(a1 - a0, 0.4, 0.4, 12).rotate((0, 90, 0)).translate((a0, dyc, dzc))
                     for a0, a1 in ((ca[0], 2.0), (7.2, an[0]))])
    conn("diode_leads", leads, "lead", seats={"diode"})
    conn("sleeve_diode", Manifold.cylinder(an[0] - ca[0] + 1.6, 1.6, 1.6, 32).rotate((0, 90, 0))
         .translate((ca[0] - 0.8, dyc, dzc)), "shrink", seats={"diode", "diode_leads"})
    for nm, p in (("pp", plus), ("pm", minus)):
        conn(f"solder_{nm}", blob((*p, pz - 0.2), 0.55), "solder", seats={"pogo_pads", "pogo_legs"})
    pts = path((plus[0], py, pz - 0.3), (plus[0], py, 6.4), (an[0] + 2.5, py + 2.4, 6.4), (an[0] + 2.5, dyc, dzc),
               (an[0] - 1.0, dyc, dzc), r=1.0)
    strand("pogo_plus", pts, OD28, "red", "pogo_plus", ("pogo +", "dioden"),
           attach=({"pogo_pads", "base", "pogo_legs", "solder_pp"}, {"diode", "diode_leads", "sleeve_diode"}),
           skip=(1.8, 3.0))
    # the notch at the front of the mid frame: battery lead west, VBUS, then pogo - east
    nx = {"vbus": -1.2, "gnd": 1.0}
    ny = -45.6
    pts = path((ca[0] + 1.0, dyc, dzc), (ca[0] - 1.6, dyc, dzc), (nx["vbus"], -44.3, 8.0), (nx["vbus"], ny + 0.6, RUN),
               (nx["vbus"], ny + 3.0, RUN), (nx["vbus"], -33.5, RUN), (PIN_X[1], -29.0, RUN), *into_pin(1), r=1.2)
    strand("pogo_vbus", pts, OD28, "red", "pogo_vbus", ("dioden (randen)", "stift 1"),
           attach=({"diode", "diode_leads", "sleeve_diode"}, plug_parts | {"plug8_pins", "sleeve_1"}),
           moving=(False, True), skip=(3.0, 4.0))
    pts = path((minus[0], py, pz - 0.3), (minus[0], py, 6.0), (nx["gnd"], ny - 0.8, 7.0), (nx["gnd"], ny - 0.8, RUN),
               (nx["gnd"], ny + 3.0, RUN), (nx["gnd"], -32.0, RUN), (PIN_X[2] - 0.6, -28.2, RUN),
               *into_pin(2, -0.6), r=1.2)
    strand("pogo_gnd", pts, OD28, "black", "pogo_gnd", ("pogo −", "stift 2"),
           attach=({"pogo_pads", "base", "pogo_legs", "solder_pm"}, plug_parts | {"plug8_pins", "sleeve_2"}),
           moving=(False, True), skip=(1.8, 4.0))

    # ── the battery lead: from the pack's -x end straight up in the gap between the mid frame's edge and the tray
    #    wall, over the frame, up the plate's window and the post to the board's BAT ──
    bx0 = K.BAT_AT[0] - K.BAT_L / 2  # the pack's -x end (the pocket's notch is on this side)
    bz = K.FLOOR + 0.1 + K.BAT_T - 1.2  # the tabs, near the top of the pack (ASSUMED: lead at its -x end, front)
    bat = (-6.5, 16.0)  # the board's BAT socket (ASSUMED: side entry, opening towards the centre)
    mz = K.Z_PCB0 - 3.0
    conn("mx_bat", K.box(bat[0] - 2.3, bat[0] + 2.3, bat[1] - 5.5, bat[1] + 0.6, mz - 1.6, mz + 1.6), "jst", True,
         seats={"pcb_parts", "pcb"})
    cb = path((bx0 + 0.5, -24.0, bz), (bx0 - 2.0, -24.0, bz), (-47.3, -24.0, bz + 1.5), (-47.3, -24.0, 17.6),
              (-43.5, -24.0, RUN + 0.1), (-11.5, -18.6, RUN + 0.1), (-9.6, -15.2, RUN + 0.1), (-9.6, -14.6, 23.0 + K.DECK_RAISE),
              (-9.6, -12.0, 29.4 + K.DECK_RAISE), (-9.6, 4.0, 29.4 + K.DECK_RAISE), (bat[0], bat[1] - 9.0, mz - 0.6), (bat[0], bat[1] - 5.5, mz),
              r=3.0)
    for s, colour in zip(ribbon(cb, 2, ODBAT + 0.05), ["red", "black"]):
        strand(f"bat_{colour}", s, ODBAT, colour, "bat_lead", ("batteriet", "kortets BAT"),
               attach=({"battery"}, {"mx_bat", "pcb_parts", "pcb"}), moving=(False, True), skip=(1.5, 1.5))

    # ── the dock: XIAO 5V -> polyfuse -> pogo +, XIAO GND -> pogo - (30 AWG, the groove over the fuse is tight) ──
    x0, x1, y0, y1, z0, z1 = K.xiao_pocket()
    yc = (y0 + y1) / 2 + 0.15
    v5, gnd = (8.0, yc + 7.62), (8.0, yc + 5.08)  # XIAO pads on the +x edge, from the USB end: 5V, GND (ASSUMED side)
    zx = K.XIAO_Z0 + K.XIAO_PCB
    ptc = K.ptc().bounding_box()  # x0 y0 z0 x1 y1 z1
    legs = [(-2.5, ptc[4] + 1.3), (2.5, ptc[4] + 1.3)]  # its two legs at the XIAO end: 5V in on -x, out on +x
    zl = (ptc[2] + ptc[5]) / 2
    conn("ptc_legs", K.union([K.box(x - 0.3, x + 0.3, ptc[4] - 0.5, y + 0.3, zl - 0.3, zl + 0.3) for x, y in legs]),
         "lead", group="dock", seats={"ptc"})
    over = ptc[5] + 0.5  # wires over the fuse: its top + 0.5, under the groove's roof (z1)
    M = K.dock_matrix()
    pin_end = {sx: (M @ np.array([sx * 1.25, py, -K.POGO_H - K.DOCK_CLEAR - 1.5, 1.0]))[:3] for sx in (-1, 1)}
    conn("dock_pogo_legs", K.union([Manifold.cylinder(1.6, 0.3, 0.3, 12).rotate((-45, 0, 0)).translate(
        tuple(float(v) for v in (M @ np.array([sx * 1.25, py, -K.POGO_H - K.DOCK_CLEAR - 0.05, 1.0]))[:3]))
        for sx in (-1, 1)]), "gold", group="dock", seats={"pogo_pins"})
    for nm, p in (("x5v", v5), ("xgnd", gnd)):
        conn(f"solder_{nm}", blob((*p, zx + 0.2), 0.5), "solder", group="dock", seats={"xiao"})
    for i, (x, y) in enumerate(legs):
        conn(f"solder_ptc_{i}", blob((x, y, zl), 0.5), "solder", group="dock", seats={"ptc", "ptc_legs"})
    for sx in (-1, 1):
        conn(f"solder_dpin_{sx}", blob(pin_end[sx], 0.5), "solder", group="dock", seats={"pogo_pins"})
    zw = zx + OD30 / 2 + 0.05
    pts = path((v5[0] + 0.3, v5[1], zw), (7.8, v5[1] - 0.8, zw + 0.9), (7.8, y0 + 2.2, zw + 0.9),
               (legs[0][0], y0 + 0.6, zl + 0.2),
               (legs[0][0], legs[0][1] - 0.6, zl), r=1.0)
    strand("dock_5v", pts, OD30, "red", "dock_5v", ("XIAO 5V", "säkringen"), group="dock",
           attach=({"xiao", "solder_x5v"}, {"ptc", "ptc_legs", "solder_ptc_0"}), skip=(1.2, 1.5))
    pts = path((legs[1][0], legs[1][1] - 0.6, zl), (legs[1][0], legs[1][1] + 0.6, zl + 0.5), (1.25, ptc[4], over),
               (1.25, ptc[1] - 0.8, over), (1.25, pin_end[1][1] + 0.4, pin_end[1][2] + 0.9), tuple(pin_end[1]), r=1.0)
    strand("dock_plus", pts, OD30, "red", "dock_plus", ("säkringen", "pogo +"), group="dock",
           attach=({"ptc", "ptc_legs", "solder_ptc_1"}, {"pogo_pins", "dock_pogo_legs", "solder_dpin_1", "dock"}),
           skip=(1.5, 1.8))
    pts = path((gnd[0] + 0.3, gnd[1], zw), (6.7, gnd[1] - 0.6, zw + 0.4), (6.7, y0 + 4.6, zw + 0.4),
               (6.0, y0 + 2.6, over), (-1.25, ptc[4] + 2.4, over), (-1.25, ptc[1] - 0.8, over),
               (-1.25, pin_end[-1][1] + 0.4, pin_end[-1][2] + 0.9), tuple(pin_end[-1]),
               r=1.0)
    strand("dock_gnd", pts, OD30, "black", "dock_gnd", ("XIAO GND", "pogo −"), group="dock",
           attach=({"xiao", "solder_xgnd"}, {"pogo_pins", "dock_pogo_legs", "solder_dpin_-1", "dock"}),
           skip=(1.2, 1.8))
    return S, C


# ── the check ───────────────────────────────────────────────────────────────

MOVING = {"plate", "tmag", "lra", "grub", "bearing", "ring", "ring_cap", "magnets_n", "magnets_s", "dowels", "bezel",
          "glass", "panel", "pcb", "pcb_parts", "header_plug"}


def trim(p, a, b):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    keep = (s >= a) & (s <= s[-1] - b)
    return p[keep] if keep.sum() >= 4 else p[len(p) // 2 - 2: len(p) // 2 + 2]


FREE = 12.0  # mm of strand from a moving end that follows it down; beyond that it lies on something fixed


def pressed(w):
    """The strand with the plate pressed: 0.5 down at each moving end, fading to nothing FREE mm along it."""
    p = w["pts"].copy()
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    a, b = w["moving"]
    f = np.zeros_like(s)
    if a:
        f = np.maximum(f, 1 - s / FREE)
    if b:
        f = np.maximum(f, 1 - (s[-1] - s) / FREE)
    z = p[:, 2].copy()
    p[:, 2] = np.maximum(z - K.PRESS_STOP * np.clip(f, 0, 1), np.minimum(z, RUN + 0.2))  # it bows, not dives
    return p


def where(a, b):
    """The overlap's box: x0 y0 z0 x1 y1 z1."""
    return [round(float(v), 1) for v in (a ^ b).bounding_box()]


def bb_near(m1, m2, pad):
    a, b = m1.bounding_box(), m2.bounding_box()
    return all(a[i] - pad <= b[i + 3] and b[i] - pad <= a[i + 3] for i in range(3))


def check(S, C, parts, dock_parts, tight=0.15):
    """Collisions (mm³) and the smallest gap (mm) for every strand and connector; problems first."""
    down = (0, 0, -K.PRESS_STOP)
    rows, bad = [], []
    world = {"knob": parts, "dock": dock_parts}
    for state in ("rest", "pressed"):
        solids = {g: {n: (m.translate(down) if state == "pressed" and g == "knob" and n in MOVING else m)
                      for n, m in ps.items()} for g, ps in world.items()}
        conns = {n: (c["m"].translate(down) if state == "pressed" and c["moving"] else c["m"]) for n, c in C.items()}
        for name, w in S.items():
            p = pressed(w) if state == "pressed" else w["pts"]
            body = to_manifold(tube(trim(p, *w["skip"]), w["od"]))
            seats = w["attach"][0] | w["attach"][1]
            others = dict(solids[w["group"]])
            others.update({n: conns[n] for n, c in C.items() if c["group"] == w["group"]})
            for pn, pm in others.items():
                if not bb_near(body, pm, 1.0):
                    continue
                vol = (body ^ pm).volume()
                gap = body.min_gap(pm, 1.0) if vol < 1e-3 else 0.0
                if vol > 1e-3 or (gap < tight and pn not in seats):
                    r = dict(state=state, what=name, cable=w["cable"], against=pn, overlap_mm3=round(vol, 3),
                             gap_mm=round(gap, 2), seat=pn in seats, where=where(body, pm) if vol > 1e-3 else None)
                    (bad if vol > 1e-3 else rows).append(r)
        for cn, c in C.items():
            for pn, pm in solids[c["group"]].items():
                if pn in c["seats"] or not bb_near(conns[cn], pm, 0.5):
                    continue
                vol = (conns[cn] ^ pm).volume()
                if vol > 1e-3:
                    bad.append(dict(state=state, what=cn, cable="connector", against=pn, overlap_mm3=round(vol, 3),
                                    gap_mm=0.0, seat=False, where=where(conns[cn], pm)))
    # strand against strand (rest): cables apart, the ends at a shared pin excepted
    names = list(S)
    tubes = {n: to_manifold(tube(trim(S[n]["pts"], 5.5, 5.5), S[n]["od"])) for n in names}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if S[a]["cable"] == S[b]["cable"] or S[a]["group"] != S[b]["group"] or not bb_near(tubes[a], tubes[b], 0):
                continue
            vol = (tubes[a] ^ tubes[b]).volume()
            if vol > 1e-3:
                bad.append(dict(state="rest", what=a, cable=S[a]["cable"], against=b, overlap_mm3=round(vol, 3),
                                gap_mm=0.0, seat=False, where=where(tubes[a], tubes[b])))
    return bad, rows


def length(p):
    return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())


# lengths to cut: the route + 3 mm stripped at each soldered end + slack. Everything to the board gets 20 mm: the
# board is plugged in held about 15 mm above the post (guide step 14), then lowered; the slack folds into the window.
SLACK = {"bat_lead": 25, "qwiic_1": 20, "int_wire": 20, "sw_com": 20, "sw_no": 20, "pogo_vbus": 20, "pogo_gnd": 20}


def summary(S):
    cut = {}
    for n, w in S.items():
        L = length(w["pts"])
        cut.setdefault(w["cable"], []).append(L)
    out = {}
    for cable, Ls in cut.items():
        L = max(Ls)
        extra = SLACK.get(cable, 10)
        out[cable] = {"route_mm": round(L), "cut_mm": int(5 * math.ceil((L + 6 + extra) / 5)), "slack_mm": extra}
    return out


def build_parts():
    parts = {"base": K.base(), "base_top": K.base_top(), "mid_frame": K.mid_frame(), "plate": K.plate(),
             "ring": K.ring(), "ring_cap": K.ring_cap(), "bezel": K.bezel(), **K.screen_parts(), "bearing": K.bearing(),
             "steel": K.steel(), "magnets_n": K.magnets(0), "magnets_s": K.magnets(1), "switch": K.switch(),
             "drv2605": K.drv2605(), "lra": K.lra(), "grub": K.grub(), "springs": K.springs(), "dowels": K.dowels(),
             "tmag": K.tmag(), "battery": K.battery(), "usb_c": K.usb_c(), "feet": K.feet(), "pogo_pads": K.pogo_pads(),
             "knob_magnets": K.knob_magnets(), "header_plug": K.header_plug(), "inserts": K.inserts(),
             "screws": K.screws(), "diode": K.diode()}
    dock_parts = {"dock": K.dock(), "dock_feet": K.dock_feet(), "xiao": K.xiao(), "xiao_usb": K.xiao_usb(),
                  "ptc": K.ptc(), "pogo_pins": K.pogo_pins(), "dock_magnets": K.dock_magnets(),
                  "dock_lid": K.dock_lid(), "dock_screws": K.dock_screws(), "dock_inserts": K.dock_inserts()}
    return parts, dock_parts


def merged(S):
    """One mesh per cable (the names knob.py's renders and the assembly film use), with a label anchor."""
    out = {}
    for cable in dict.fromkeys(w["cable"] for w in S.values() if w["group"] == "knob"):
        ws = [w for w in S.values() if w["cable"] == cable]
        m = trimesh.util.concatenate([tube(w["pts"], w["od"]) for w in ws])
        p = ws[0]["pts"]
        m.metadata["anchor"] = p[len(p) // 2].round(2).tolist()
        out[cable] = m
    return out


def write(out, S, C, bad, rows):
    d = os.path.join(out, "wiring")
    os.makedirs(d, exist_ok=True)
    for n, w in S.items():
        tube(w["pts"], w["od"]).export(os.path.join(d, f"{n}.stl"))
    for n, c in C.items():
        mesh = c["m"].to_mesh()
        trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)).export(
            os.path.join(d, f"{n}.stl"))
    cut = summary(S)
    def soldered(names):
        return any(n.startswith(("solder_", "sleeve_")) for n in names)

    data = {"strands": {n: {"cable": w["cable"], "group": w["group"], "od": w["od"], "colour": w["colour"],
                            "from": w["ends"][0], "to": w["ends"][1], "moving": w["moving"],
                            "attach": [sorted(w["attach"][0]), sorted(w["attach"][1])],
                            "solder": [soldered(w["attach"][0]), soldered(w["attach"][1])],
                            "length_mm": round(length(w["pts"]), 1),
                            "pts": np.round(w["pts"], 2).tolist(),
                            "pts_pressed": np.round(pressed(w), 2).tolist()} for n, w in S.items()},
            "connectors": {n: {"colour": c["colour"], "group": c["group"], "moving": c["moving"],
                               "seats": sorted(c["seats"])} for n, c in C.items()},
            "run_z": RUN, "cut": cut}
    with open(os.path.join(d, "wires.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))
    report = {"collisions": bad, "tight (gap < 0.15 mm, not where it is soldered/plugged)": rows, "cut": cut}
    with open(os.path.join(d, "report.json"), "w") as f:
        json.dump(report, f, indent=1)
    return report


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    S, C = build()
    parts, dock_parts = build_parts()
    bad, rows = check(S, C, parts, dock_parts)
    write(out, S, C, bad, rows)
    for r in bad:
        print("COLLIDES", r)
    for r in rows:
        print("tight   ", r)
    print(json.dumps(summary(S), indent=0))
    print(f"{len(S)} strands, {len(C)} connectors: {len(bad)} collisions, {len(rows)} tight spots")


if __name__ == "__main__":
    main()
