#!/usr/bin/env python3
"""
Desk knob, CONCEPT model (renders only, nothing here is ready to print).

A big printed ring with a finger dimple turns around a fixed round touch
screen, on a square base that holds the battery. A small dock with a 45° slot
holds it like a mixing-desk control (think headphone charging stand). See
../../KNOB.md for the why and the parts list.

    base      slate  square shell: battery on the floor, a mid frame with the
                     click switches and the haptic driver, USB-C in the back
    plate     grey   press plate + centre post (one part): floats on 3 mouse
                     switches, carries the bearing, the screen and the sensor
    ring      white  the knob: dimple on top, knurled side; a steel weight and
                     24 magnets (alternating N/S) sit in its underside
    bezel     black  holds the screen module on top of the post
    dock      light  a small block, narrower than the knob, with a V-shaped
                     slot: the knob's front edge drops in, its bottom rests on
                     the slot's back face. Since 2026-11-28 it is the HUB: the
                     XIAO nRF52840 (the keyboard's dongle) lies in a pocket open
                     at the bottom, its USB-C through the back wall to the
                     computer; its 5 V goes through a 0.75 A polyfuse to the
                     magnetic pogo pins (Electrokit 41035991) in the back face.
                     The knob has the flat half (41035992) flush in its bottom.
                     2 + 2 magnets 10 x 1.6 (the owner's) snap it in place

Stand-ins (bought parts): Waveshare ESP32-S3-Touch-AMOLED-1.75 board (sizes
ASSUMED until we have the drawing), 6810-ZZ bearing, 5x2 mm magnets, steel
weight, flat LiPo, 3 mouse switches (Omron D2F-size body), DRV2605L board,
10 mm LRA, TMAG5273 board, panel-mount USB-C, silicone feet, pogo connector.

Coordinates: knob axis = z, z = 0 at the bottom of the base, -y = towards you.
Docked: the bottom of the slot is at y = 0.

Run:  python3 knob.py OUTDIR
Writes OUTDIR/assembly/{flat,dock}/*.stl, info.json and the render specs.
"""
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

SEG = 160

# ── Parameters (change these, rerun build.sh, look at the renders) ──────────

# Base: a square with soft corners, sides leaning in a little
BASE_W = 104.0  # footprint
BASE_TOP_W = 100.0  # width at the top
BASE_R = 20.0  # corner radius at the bottom (scales with the width)
BASE_H = 24.0
TOP_CHAMFER = 2.0  # top edge
WALL, FLOOR, DECK_T = 2.4, 2.0, 2.4
FOOT_D, FOOT_H, FOOT_AT = 12.0, 1.5, 38.0  # silicone feet at (±FOOT_AT, ±FOOT_AT)

# Ring (the knob)
RING_OD = 94.0
RING_H = 16.0
RING_LIFT = 1.0  # gap between the base top and the ring
RING_GAP = 0.6  # ring bore ↔ bezel
DIMPLE_D, DIMPLE_DEPTH = 17.0, 2.5
DIMPLE_AT = 37.0  # dimple centre from the axis
DIMPLE_ANGLE = -50.0  # degrees from +x: front right
KNURL_N, KNURL_W, KNURL_DEPTH = 90, 1.1, 0.5

# Screen: Waveshare ESP32-S3-Touch-AMOLED-1.75 (466x466). ASSUMED sizes.
GLASS_D, GLASS_T = 48.0, 1.5
ACTIVE_D = 44.5  # 1.75" round
MODULE_T = 2.5  # glass + panel
PCB_D, PCB_T = 46.0, 1.6
PARTS_W, PARTS_H = 30.0, 6.0  # parts on the back of the board
BEZEL_RIM = 3.0

# Bearing 6810-ZZ (metal shields, not 2RS rubber seals: those drag)
BRG_ID, BRG_OD, BRG_W = 50.0, 65.0, 7.0
POST_ID = 46.0

# Press plate (floats on the switches)
PLATE_D, PLATE_T = 84.0, 3.0
PRESS_TRAVEL = 0.6

# Magnets (ring underside) + the TMAG5273 under them
MAG_N, MAG_D, MAG_T, MAG_AT = 24, 5.0, 2.0, 38.0
STEEL_IN, STEEL_OUT, STEEL_H = 41.5, 44.9, 9.6  # weight channel: 3.4 wide, 3 layers of 3 mm steel balls (220 pcs)
TMAG_ANGLE = 60.0

# Click switches: mouse micro switches, Omron D2F-size body
SW_L, SW_W, SW_H = 12.8, 5.8, 6.5
SW_AT = 33.0
SW_ANGLES = (90.0, 210.0, 330.0)

# Flat LiPo pack, largest that fits
BAT_W, BAT_L, BAT_T = 60.0, 86.0, 8.5

# 45° dock: a slot the knob drops into. Narrower than the knob, and narrower
# than the gap between its feet, so it hides behind the knob and the feet hang
# past its sides.
DOCK_ANGLE = 45.0
DOCK_W = 60.0
DOCK_H0 = 5.0  # material under the bottom of the slot
DOCK_BACK = 52.0  # the slot's back face: supports the knob's bottom this far
DOCK_FRONT = 16.0  # the slot's front face: supports the knob's front this far
DOCK_TOP = 6.0  # flat top either side of the slot
DOCK_ROUND = 3.0
DOCK_CLEAR = 0.3
COM_H = 15.0  # rough height of the knob's centre of mass (battery low, ring high)

# Charging: Electrokit's magnetic 2-pin pogo pair (Samzo PR5L-2P, datasheet: body
# 14.5 x 4.0, 4.0 tall, pins 2.5 apart; the spring half's pins stand 1.0 proud and
# travel 1.1). The flat half sits flush in the knob's bottom near the front edge
# (hidden on the desk), the spring half in the dock's back face.
POGO_W, POGO_D, POGO_H, POGO_AT = 14.5, 4.0, 4.0, 5.0
POGO_FIT = 0.15  # per side

# 2 magnets in the dock (MAG_SKIN under the back face) + 2 flush in the knob's bottom,
# opposite poles facing: it snaps into the slot. The owner's 10 x 1.6 mm discs
# (1.6 fits the knob's 2 mm floor without moving the battery).
DOCK_MAG_D, DOCK_MAG_T = 10.0, 1.6
KMAG_D, KMAG_T = 10.0, 1.6
DOCK_MAG_X, DOCK_MAG_AT = 16.0, 22.0  # ±x; this far in from the knob's front edge
MAG_SKIN = 0.8  # plastic over the dock's magnets (2 layers at 0.4; 0.3 printed as one weak layer)

# The hub: XIAO nRF52840 (21 x 17.8, 1.0 board; USB-C receptacle 8.94 x 7.35 x 3.26 on
# top, 1.3 past the board's end), in a pocket open at the bottom, USB-C out the back.
XIAO_W, XIAO_L, XIAO_PCB = 17.8, 21.0, 1.0
XIAO_Z0 = 1.2       # board bottom above the dock's bottom face (clear of the desk)
USB_OVER = 1.3
PTC_W, PTC_T, PTC_H = 7.5, 3.6, 9.0   # 0.75 A polyfuse body (Electrokit 41012197), lying in the groove

# ── Derived heights ─────────────────────────────────────────────────────────

Z_TOP = BASE_H  # base top = press plate top
Z_PLATE0 = Z_TOP - PLATE_T
Z_DECK0 = Z_TOP - DECK_T
Z_MID0, Z_MID1 = 11.5, 13.5  # mid frame
Z_RING0 = Z_TOP + RING_LIFT
Z_RING1 = Z_RING0 + RING_H
Z_BRG0, Z_BRG1 = Z_RING0, Z_RING0 + BRG_W
Z_SHOULDER = Z_BRG1 + 1.0
Z_POST1 = Z_SHOULDER + 0.4  # post top = bezel bottom
Z_BEZEL1 = Z_RING1 - 0.4
Z_GLASS1 = Z_BEZEL1 - 0.2
Z_GLASS0 = Z_GLASS1 - GLASS_T
Z_MOD0 = Z_GLASS1 - MODULE_T
Z_PCB0 = Z_MOD0 - PCB_T
Z_PARTS0 = Z_PCB0 - PARTS_H
BEZEL_OD = GLASS_D + 2 * BEZEL_RIM
RING_BORE = BEZEL_OD + 2 * RING_GAP

# ── Shape helpers ───────────────────────────────────────────────────────────


def ccw(poly):
    poly = [(float(x), float(y)) for x, y in poly]
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if a > 0 else poly[::-1]


def rr_outline(w, h, r, n=24):
    r = max(0.01, min(r, w / 2 - 0.01, h / 2 - 0.01))
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, cy = sx * (w / 2 - r), sy * (h / 2 - r)
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rr_slab(w, r, z, t=0.01):
    return CrossSection([rr_outline(w, w, r)]).extrude(t).translate((0, 0, z))


def rr_prism(w, h, r, z0, z1, x=0.0, y=0.0):
    return CrossSection([rr_outline(w, h, r)]).extrude(z1 - z0).translate((x, y, z0))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(d, z0, z1, x=0.0, y=0.0, seg=SEG):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, seg).translate((x, y, z0))


def annulus(r0, r1, z0, z1, seg=SEG):
    return cyl(2 * r1, z0, z1, seg=seg) - cyl(2 * r0, z0 - 0.01, z1 + 0.01, seg=seg)


def revolve(profile_rz):
    return CrossSection([ccw(profile_rz)]).revolve(2 * SEG, 360.0)


def polar(m, r, deg):
    a = math.radians(deg)
    return m.rotate((0, 0, deg)).translate((r * math.cos(a), r * math.sin(a), 0))


def sweep_x(cs, x0, x1):
    """A (y, z) cross-section swept along x."""
    return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def union(ms):
    return Manifold.compose(ms) if ms else Manifold()


# ── Printed parts ───────────────────────────────────────────────────────────


def base_width(z):
    """Outer width of the base at height z (straight part of the side)."""
    z0, z1 = 0.8, BASE_H - TOP_CHAMFER
    return BASE_W + (BASE_TOP_W - BASE_W) * (z - z0) / (z1 - z0)


def corner_r(w):
    return BASE_R * w / BASE_W


def base_outer():
    c = TOP_CHAMFER
    return Manifold.batch_hull([
        rr_slab(BASE_W - 1.6, corner_r(BASE_W) - 0.8, 0.0),
        rr_slab(BASE_W, corner_r(BASE_W), 0.8),
        rr_slab(BASE_TOP_W, corner_r(BASE_TOP_W), BASE_H - c),
        rr_slab(BASE_TOP_W - 2 * c, corner_r(BASE_TOP_W) - c, BASE_H - 0.01)])


def pogo_box(grow, z0, z1):
    """The pogo connector's footprint on the knob's bottom (knob coordinates)."""
    y = -BASE_W / 2 + POGO_AT
    return box(-POGO_W / 2 - grow, POGO_W / 2 + grow, y - POGO_D / 2 - grow, y + POGO_D / 2 + grow, z0, z1)


def base():
    wf, wd = base_width(FLOOR) - 2 * WALL, base_width(Z_DECK0) - 2 * WALL
    cavity = Manifold.batch_hull([rr_slab(wf, corner_r(wf) - WALL, FLOOR),
                                  rr_slab(wd, corner_r(wd) - WALL, Z_DECK0 - 0.01)])
    m = base_outer() - cavity
    m -= cyl(PLATE_D + 0.8, Z_DECK0 - 0.5, BASE_H + 1)  # press plate opening
    m -= box(-4.6, 4.6, 40.0, 60.0, 14.4, 17.6)  # USB-C
    m += pogo_box(1.4, FLOOR - 0.01, POGO_H + 1.2)  # boss inside: the socket is 4 tall, the floor 2
    m -= pogo_box(POGO_FIT, -0.01, POGO_H + 0.05)  # the flat pogo half, flush with the bottom
    m -= pogo_box(-0.6, POGO_H, POGO_H + 1.3)  # its two PCB pins + solder (wires go up into the base)
    for sx in (-1, 1):  # magnets, flush with the bottom
        m -= cyl(KMAG_D + 0.3, -0.01, KMAG_T + 0.1, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT, seg=48)
    for sx in (-1, 1):  # bosses for the mid frame
        for sy in (-1, 1):
            m += cyl(7.0, FLOOR - 0.01, Z_MID0, 40.0 * sx, 40.0 * sy, seg=48)
    return m


def mid_frame():
    m = rr_prism(92, 92, 12, Z_MID0, Z_MID1)
    m -= cyl(30, Z_MID0 - 1, Z_MID1 + 1)  # wires
    for sx in (-1, 1):
        for sy in (-1, 1):
            m -= cyl(3.2, Z_MID0 - 1, Z_MID1 + 1, 40.0 * sx, 40.0 * sy, seg=32)
    return m


def plate():
    """Press plate + centre post: one printed part."""
    m = cyl(PLATE_D, Z_PLATE0, Z_TOP)
    m += cyl(BRG_ID - 0.04, Z_TOP - 0.01, Z_POST1)  # post: bearing seat
    m += cyl(54.8, Z_TOP - 0.01, Z_BRG0)  # flange under the bearing's inner race
    m -= cyl(POST_ID, Z_PLATE0 - 1, Z_POST1 + 1)
    m -= polar(box(-6.8, 6.8, -6.8, 6.8, Z_TOP - 2.0, Z_TOP + 0.1), MAG_AT, TMAG_ANGLE)
    return m


def ring():
    ro, rb, z0, z1 = RING_OD / 2, RING_BORE / 2, Z_RING0, Z_RING1
    rh = BRG_OD / 2 + 0.05  # holds the bearing's outer race
    m = revolve([(rh, z0), (ro - 0.6, z0), (ro, z0 + 0.6), (ro, z1 - 1.6), (ro - 1.6, z1),
                 (rb + 0.8, z1), (rb, z1 - 0.8), (rb, Z_SHOULDER), (28.5, Z_SHOULDER),
                 (28.5, Z_BRG1), (rh, Z_BRG1)])
    m -= union([box(ro - KNURL_DEPTH, ro + 1, -KNURL_W / 2, KNURL_W / 2, z0 + 1.6, z1 - 2.6)
                .rotate((0, 0, i * 360 / KNURL_N)) for i in range(KNURL_N)])
    a = DIMPLE_D / 2
    rs = (a * a + DIMPLE_DEPTH ** 2) / (2 * DIMPLE_DEPTH)
    ang = math.radians(DIMPLE_ANGLE)
    m -= Manifold.sphere(rs, 96).translate(
        (DIMPLE_AT * math.cos(ang), DIMPLE_AT * math.sin(ang), z1 + rs - DIMPLE_DEPTH))
    m -= annulus(STEEL_IN, STEEL_OUT, z0 - 0.01, z0 + STEEL_H)
    m -= union([polar(cyl(MAG_D + 0.2, z0 - 0.01, z0 + MAG_T + 0.2, seg=32), MAG_AT, i * 360 / MAG_N)
                for i in range(MAG_N)])
    return m


def bezel():
    wall = annulus(GLASS_D / 2 + 0.2, BEZEL_OD / 2, Z_POST1, Z_BEZEL1)
    ledge = annulus(PCB_D / 2 - 1.0, GLASS_D / 2 + 0.21, Z_POST1, Z_PCB0)
    return wall + ledge


def dock_matrix():
    """Knob → docked: tilted DOCK_ANGLE back, its front bottom edge in the bottom
    of the slot (y = 0, z = DOCK_H0), DOCK_CLEAR off both faces of the slot."""
    a = math.radians(DOCK_ANGLE)
    c, s, t = math.cos(a), math.sin(a), DOCK_CLEAR
    ty = BASE_W / 2 * c + t * (c - s)
    tz = DOCK_H0 + BASE_W / 2 * s + t * (c + s)
    return np.array([[1, 0, 0, 0], [0, c, -s, ty], [0, s, c, tz]], float)


def dock_outline():
    """Side view (y, z) of the dock: two flat tops either side of a 90° V-slot."""
    a = math.radians(DOCK_ANGLE)
    c, s = math.cos(a), math.sin(a)
    v = np.array([0.0, DOCK_H0])
    back = v + DOCK_BACK * np.array([c, s])
    front = v + DOCK_FRONT * np.array([-s, c])
    return [(front[0] - DOCK_TOP, 0.0), (front[0] - DOCK_TOP, front[1]), front, v, back,
            (back[0] + DOCK_TOP, back[1]), (back[0] + DOCK_TOP, 0.0)]


def dock_back_face():
    return dock_outline()[-1][0]


def dock():
    poly = dock_outline()
    y0, y1 = poly[0][0], poly[-1][0]
    top = max(z for _, z in poly)
    cs = CrossSection([ccw(poly)]).offset(-DOCK_ROUND, JoinType.Round).offset(DOCK_ROUND, JoinType.Round)
    m = sweep_x(cs, -DOCK_W / 2, DOCK_W / 2)
    m ^= rr_prism(DOCK_W, y1 - y0, 8.0, -1, top + 1, y=(y0 + y1) / 2)  # soft corners seen from above
    M = dock_matrix()
    m -= base_outer().transform(M)  # exact seat for the knob
    m -= pogo_box(POGO_FIT, -POGO_H - DOCK_CLEAR - 0.05, 0.5).transform(M)  # the spring pogo half, face flush
    m -= pogo_box(-0.6, -POGO_H - DOCK_CLEAR - 3.0, -POGO_H).transform(M)  # its pins + solder + wires
    top = -DOCK_CLEAR - MAG_SKIN
    m -= union([cyl(DOCK_MAG_D + 0.3, top - DOCK_MAG_T - 0.1, top, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT,
                    seg=48) for sx in (-1, 1)]).transform(M)  # magnets, MAG_SKIN under the face
    x0, x1, y0, y1, z0, z1 = xiao_pocket()
    m -= box(x0, x1, y0, y1, -0.01, z1)  # XIAO pocket, open at the bottom: it goes in from below
    zc = XIAO_Z0 + XIAO_PCB + 3.26 / 2
    m -= box(-4.7, 4.7, y1 - 0.01, dock_back_face() + 0.5, zc - 1.8, zc + 1.8)  # USB-C hole (9.4 x 3.6)
    m -= box(-6.4, 6.4, dock_back_face() - 0.8, dock_back_face() + 0.5, zc - 3.6, zc + 3.6)  # plug overmould recess
    # wire groove (open at the bottom) from the XIAO to under the pogo pocket, room for the polyfuse
    py0, py1, pz = pogo_bottom()
    m -= box(-PTC_W / 2 - 0.6, PTC_W / 2 + 0.6, py0 - 1.0, y0 + 0.5, -0.01, PTC_T + 1.4)
    m -= box(-3.0, 3.0, py0 - 1.0, py1 + 1.0, -0.01, pz + 0.5)  # up to the pins
    return m


def xiao_pocket():
    """The XIAO's pocket in dock coordinates, USB-C end towards the back (+y). The board's end
    stops 0.3 short of the pocket's back wall; only the receptacle goes on through the USB hole,
    its face 1.1 inside the back face (0.3 inside the plug recess), so a plug seats fully."""
    y_end = dock_back_face() - 1.1 - USB_OVER + 0.3
    return (-XIAO_W / 2 - 0.3, XIAO_W / 2 + 0.3, y_end - XIAO_L - 0.6, y_end, XIAO_Z0, XIAO_Z0 + XIAO_PCB + 3.6)


def pogo_bottom():
    """y range and the lowest z of the spring pogo pocket's back end (where the wires leave)."""
    M = dock_matrix()
    c = [M @ np.array([x, y, -POGO_H - DOCK_CLEAR - 3.0, 1.0])
         for x in (-POGO_W / 2, POGO_W / 2) for y in (-BASE_W / 2 + POGO_AT - 2, -BASE_W / 2 + POGO_AT + 2)]
    ys, zs = [float(p[1]) for p in c], [float(p[2]) for p in c]
    return min(ys), max(ys), max(zs)


def dock_feet():
    y0, y1 = dock_outline()[0][0], dock_back_face()
    return union([cyl(10.0, -1.5, 0.0, (DOCK_W / 2 - 8) * sx, y, seg=48)
                  for sx in (-1, 1) for y in (y0 + 8, y1 - 8)])


def xiao():
    x0, x1, y0, y1, z0, z1 = xiao_pocket()
    yb1 = y1 - 0.3  # board end; the receptacle hangs USB_OVER past it
    zb = XIAO_Z0
    m = box(-XIAO_W / 2, XIAO_W / 2, yb1 - XIAO_L, yb1, zb, zb + XIAO_PCB)
    m += box(-5.0, 5.0, yb1 - 18.0, yb1 - 8.0, zb + XIAO_PCB, zb + XIAO_PCB + 1.8)  # the nRF52840 module can
    return m


def xiao_usb():
    x0, x1, y0, y1, z0, z1 = xiao_pocket()
    yb1, zb = y1 - 0.3, XIAO_Z0 + XIAO_PCB
    return box(-4.47, 4.47, yb1 - 7.35 + USB_OVER, yb1 + USB_OVER - 0.05, zb, zb + 3.26)


def ptc():
    x0, x1, y0, y1, z0, z1 = xiao_pocket()
    return box(-PTC_W / 2, PTC_W / 2, y0 - PTC_H - 1.0, y0 - 1.0, 0.4, 0.4 + PTC_T)


def pogo_pins():
    """The spring half, its face flush with the slot's back face; pins pressed into the knob's half."""
    body = pogo_box(0.0, -POGO_H - DOCK_CLEAR, -DOCK_CLEAR)
    y = -BASE_W / 2 + POGO_AT
    pins = union([cyl(0.9, -DOCK_CLEAR - 0.01, -0.01, sx * 1.25, y, seg=24) for sx in (-1, 1)])
    return (body + pins).transform(dock_matrix())


def pogo_pads():
    """The flat half, flush in the knob's bottom."""
    return pogo_box(0.0, 0.0, POGO_H)


def knob_magnets():
    return union([cyl(KMAG_D, 0.0, KMAG_T, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT, seg=48) for sx in (-1, 1)])


def dock_magnets():
    top = -DOCK_CLEAR - MAG_SKIN - 0.02
    return union([cyl(DOCK_MAG_D, top - DOCK_MAG_T, top, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT, seg=48)
                  for sx in (-1, 1)]).transform(dock_matrix())


# ── Stand-ins for the bought parts ──────────────────────────────────────────


def screen_parts():
    return {
        "glass": cyl(GLASS_D, Z_GLASS0, Z_GLASS1),
        "panel": cyl(PCB_D, Z_MOD0, Z_GLASS0),
        "pcb": cyl(PCB_D, Z_PCB0, Z_MOD0),
        "pcb_parts": box(-PARTS_W / 2, PARTS_W / 2, -PARTS_W / 2, PARTS_W / 2, Z_PARTS0, Z_PCB0),
    }


def bearing():
    m = annulus(BRG_ID / 2 + 0.02, BRG_OD / 2 - 0.02, Z_BRG0 + 0.02, Z_BRG1 - 0.02)
    shield = annulus(BRG_ID / 2 + 2.8, BRG_OD / 2 - 2.8, 0, 1)
    return m - shield.translate((0, 0, Z_BRG1 - 0.45)) - shield.translate((0, 0, Z_BRG0 - 0.55))


def magnets(pole):
    return union([polar(cyl(MAG_D, Z_RING0 + 0.05, Z_RING0 + MAG_T, seg=32), MAG_AT, i * 360 / MAG_N)
                  for i in range(MAG_N) if i % 2 == pole])


def steel():
    return annulus(STEEL_IN + 0.1, STEEL_OUT - 0.1, Z_RING0 + 0.1, Z_RING0 + STEEL_H - 0.1)


def switches():
    one = (box(-SW_L / 2, SW_L / 2, -SW_W / 2, SW_W / 2, Z_MID1, Z_MID1 + SW_H)
           + box(-1.0, 1.0, -0.8, 0.8, Z_MID1 + SW_H - 0.01, Z_PLATE0 - 0.2))
    return union([polar(one.rotate((0, 0, 90)), SW_AT, a) for a in SW_ANGLES])


def header_plug():
    """Waveshare's 8-pin female header (about 8 mm tall) and our 8-pin plug with its wires,
    hanging down through the hollow post. Position on the board ASSUMED."""
    return (box(-10.2, 10.2, 15.5, 18.0, Z_PCB0 - 8.5, Z_PCB0)
            + box(-10.0, 10.0, 15.7, 17.8, Z_PCB0 - 17.0, Z_PCB0 - 8.5))


def drv2605():
    return (box(-12.5, 12.5, -9, 9, Z_MID1, Z_MID1 + 1.6)
            + box(-2, 2, -1.5, 1.5, Z_MID1 + 1.59, Z_MID1 + 2.6)).translate((0, -31, 0))


def lra():
    return cyl(10.0, Z_PLATE0 - 4.0, Z_PLATE0 - 0.02, -10.0, -28.0, seg=48)  # VG1040003D: 10 x 4 mm


def tmag():
    m = box(-6.5, 6.5, -6.5, 6.5, Z_TOP - 1.8, Z_TOP - 0.2) + box(-1.5, 1.5, -1.5, 1.5, Z_TOP - 0.21, Z_TOP - 0.05)
    return polar(m, MAG_AT, TMAG_ANGLE)


def battery():
    return box(-BAT_W / 2, BAT_W / 2, -BAT_L / 2, BAT_L / 2, FLOOR + 0.1, FLOOR + 0.1 + BAT_T)


def usb_c():
    return box(-6, 6, 42.0, 47.6, 14.0, 18.0) + box(-4.4, 4.4, 47.59, 50.3, 14.6, 17.4)


def feet():
    return union([cyl(FOOT_D, -FOOT_H, 0.0, FOOT_AT * sx, FOOT_AT * sy, seg=48)
                  for sx in (-1, 1) for sy in (-1, 1)])


# ── Output ──────────────────────────────────────────────────────────────────

COLOURS = {  # Shoko: white caps, slate 5425 C, aqua 2975 C
    "ring": "#f4f5f3", "base": "#62808f", "dock": "#dde5ed", "bezel": "#1c1f23",
    "pogo_pads": "#2a2c30", "pogo_pins": "#2a2c30", "dock_feet": "#2b2d31", "xiao": "#2f5d9e",
    "xiao_usb": "#c7cacd", "ptc": "#e3b23c", "knob_magnets": "#aeb4ba", "dock_magnets": "#aeb4ba",
    "header_plug": "#f4c542",
    "glass": "#08090b", "panel": "#15181c", "pcb": "#1b1e22", "pcb_parts": "#3b4650",
    "plate": "#c3cad0", "mid_frame": "#a9b4bc", "bearing": "#cfd3d7", "steel": "#7b8188",
    "magnets_n": "#c4575b", "magnets_s": "#4d7db5", "battery": "#c9d0d6", "switches": "#26272b",
    "drv2605": "#1f2d3a", "lra": "#9aa1a8", "tmag": "#b33a3a", "usb_c": "#d9dadc", "feet": "#2b2d31",
}

# Exploded view: how far each part moves up (mm)
EXPLODE = {
    "feet": -16, "base": 0, "usb_c": 0, "pogo_pads": -10, "knob_magnets": -10, "battery": 34, "mid_frame": 58,
    "switches": 58, "drv2605": 58, "header_plug": 150,
    "plate": 84, "lra": 84, "tmag": 84, "bearing": 108, "steel": 118, "magnets_n": 118,
    "magnets_s": 118, "ring": 134, "bezel": 156, "pcb_parts": 174, "pcb": 174, "panel": 174, "glass": 174,
}


def tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts),
                           process=True)


def size(m):
    bb = m.bounding_box()
    return [round(float(bb[i + 3] - bb[i]), 1) for i in range(3)]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    flat_dir, dock_dir = os.path.join(out, "assembly", "flat"), os.path.join(out, "assembly", "dock")
    os.makedirs(flat_dir, exist_ok=True)
    os.makedirs(dock_dir, exist_ok=True)

    parts = {"base": base(), "mid_frame": mid_frame(), "plate": plate(), "ring": ring(), "bezel": bezel(),
             **screen_parts(), "bearing": bearing(), "steel": steel(), "magnets_n": magnets(0),
             "magnets_s": magnets(1), "switches": switches(), "drv2605": drv2605(), "lra": lra(),
             "tmag": tmag(), "battery": battery(), "usb_c": usb_c(), "feet": feet(), "pogo_pads": pogo_pads(),
             "knob_magnets": knob_magnets(), "header_plug": header_plug()}
    M = dock_matrix()
    dock_parts = {"dock": dock(), "dock_feet": dock_feet(), "xiao": xiao(), "xiao_usb": xiao_usb(), "ptc": ptc(),
                  "pogo_pins": pogo_pins(), "dock_magnets": dock_magnets()}
    for name, m in parts.items():
        tm(m).export(os.path.join(flat_dir, f"{name}.stl"))
        tm(m.transform(M)).export(os.path.join(dock_dir, f"{name}.stl"))
    for name, m in dock_parts.items():
        tm(m).export(os.path.join(dock_dir, f"{name}.stl"))
    st = dock_parts["dock"]

    # Every pair that must not overlap (mm³; touching faces count as 0).
    pairs = [("ring", "bezel"), ("ring", "bearing"), ("ring", "base"), ("ring", "plate"),
             ("ring", "tmag"), ("ring", "magnets_n"), ("ring", "steel"), ("bezel", "glass"),
             ("bezel", "panel"), ("bezel", "pcb_parts"), ("plate", "pcb_parts"), ("plate", "base"),
             ("plate", "switches"), ("plate", "bearing"), ("plate", "tmag"), ("mid_frame", "battery"),
             ("mid_frame", "base"), ("mid_frame", "switches"), ("drv2605", "lra"), ("lra", "switches"),
             ("battery", "base"), ("usb_c", "base"), ("usb_c", "mid_frame"), ("feet", "base"),
             ("pogo_pads", "base"), ("pogo_pads", "battery"), ("knob_magnets", "base"),
             ("knob_magnets", "battery"), ("knob_magnets", "feet"), ("header_plug", "plate"),
             ("header_plug", "bezel"), ("header_plug", "pcb_parts"), ("header_plug", "mid_frame"),
             ("header_plug", "battery"), ("pogo_pads", "knob_magnets")]
    checks = {f"{a} vs {b}": round((parts[a] ^ parts[b]).volume(), 2) for a, b in pairs}
    knob_all = union([parts[n].transform(M) for n in parts])
    for n, m in dock_parts.items():
        checks[f"{n} vs docked knob"] = round((m ^ knob_all).volume(), 2)
    for n in ("xiao", "xiao_usb", "ptc", "pogo_pins", "dock_magnets"):
        checks[f"dock vs {n}"] = round((st ^ dock_parts[n]).volume(), 2)
    checks["xiao vs ptc"] = round((dock_parts["xiao"] ^ dock_parts["ptc"]).volume(), 2)
    # the pins must reach the knob's half: touching (0 overlap) but not 0.2 mm short
    pads_docked = parts["pogo_pads"].transform(M)
    checks["pogo pins reach the pads (must be > 0)"] = round(
        (dock_parts["pogo_pins"] ^ pads_docked.translate((0, 0.2 * math.sin(math.radians(DOCK_ANGLE)),
                                                           -0.2 * math.cos(math.radians(DOCK_ANGLE))))).volume(), 3)

    bb_st = st.bounding_box()
    a = math.radians(DOCK_ANGLE)
    screen_c = M @ np.array([0, 0, Z_GLASS1, 1.0])
    com = M @ np.array([0, 0, COM_H, 1.0])
    back_end = dock_outline()[4][0]  # where the slot's back face ends
    info = {
        "checks": checks,
        "size_mm": {"knob (w, d, h incl. feet)": [BASE_W, BASE_W, round(Z_RING1 + FOOT_H, 1)],
                    "ring": [RING_OD, RING_H], "dock (w, d, h)": size(st)},
        "ring_top_above_desk_mm": round(Z_RING1 + FOOT_H, 1),
        "screen_glass_d_mm": GLASS_D, "ring_width_mm": round((RING_OD - RING_BORE) / 2, 1),
        "press_travel_mm": PRESS_TRAVEL,
        "docked": {"angle_deg": DOCK_ANGLE, "screen_centre_above_desk_mm": round(float(screen_c[2]), 1),
                   "tip_margin_mm (centre of mass in front of the slot's back edge, rough)":
                       round(float(back_end - com[1]), 1)},
        "volume_cm3": {n: round(parts[n].volume() / 1000, 1) for n in ("base", "ring", "plate", "bezel", "mid_frame")}
        | {"dock": round(st.volume() / 1000, 1)},
    }
    v = [0.0, math.cos(a), math.sin(a)]
    info["bbox"] = {n: [round(float(x), 2) for x in parts[n].bounding_box()] for n in parts}
    info["bbox_dock"] = {n: [round(float(x), 2) for x in m.bounding_box()] for n, m in dock_parts.items()}

    def bbox_all(ms):
        b = np.array([m.bounding_box() for m in ms], float)
        return b[:, :3].min(axis=0), b[:, 3:].max(axis=0)

    lo_f, hi_f = bbox_all([m.transform(M) for m in parts.values()] + list(dock_parts.values()))
    lo_e, hi_e = bbox_all(list(dock_parts.values()))
    info["scene"] = {"docked_centre": ((lo_f + hi_f) / 2).tolist(),
                     "radius_ratio": float(np.linalg.norm(hi_f - lo_f) / np.linalg.norm(hi_e - lo_e))}
    info["decal"] = {
        "flat": {"center": [0.0, 0.0, Z_GLASS1 + 0.05], "u": [1, 0, 0], "v": [0, 1, 0]},
        "dock": {"center": (M @ np.array([0, 0, Z_GLASS1 + 0.05, 1.0])).tolist(), "u": [1, 0, 0], "v": v},
        "size": ACTIVE_D,
    }
    with open(os.path.join(out, "assembly", "info.json"), "w") as f:
        json.dump(info, f, indent=1)
    write_specs(out, list(parts), info)
    print(json.dumps({k: v for k, v in info.items() if k not in ("decal", "bbox", "scene")}, indent=1))


# ── Render specs (tools in ../3d/tools/render.js) ───────────────────────────


def write_specs(out, names, info):
    a = "/out/assembly/"
    d = info["decal"]

    def decal(which, dz=0.0):
        x = {"image": "/ui/screen.png", "w": d["size"], "h": d["size"], "alphaTest": 0.5, **d[which]}
        if dz:
            x["offset"] = [0, 0, dz]
        return [x]

    flat = [{"file": a + f"flat/{n}.stl", "color": COLOURS[n]} for n in names]
    dock_names = ("dock", "dock_feet", "xiao", "xiao_usb", "ptc", "pogo_pins", "dock_magnets")
    dock_only = [{"file": a + f"dock/{n}.stl", "color": COLOURS[n]} for n in dock_names]
    docked = [{"file": a + f"dock/{n}.stl", "color": COLOURS[n]} for n in names] + dock_only
    sc = info["scene"]
    hero_dock = {"name": "hero-dock", "dir": [-0.7, -1.0, 0.42], "zoom": 0.95}
    exploded = [{"file": a + f"flat/{n}.stl", "color": COLOURS[n], "offset": [0, 0, EXPLODE[n]]} for n in names]
    common = {"out": "/renders", "bg": "#e9ecef", "exposure": 1.4, "shadowBias": -0.0004, "normalBias": 0.4}
    specs = {
        "flat": dict(common, size=[1400, 1000], parts=flat, decals=decal("flat"), shadow=90, views=[
            {"name": "hero", "dir": [-0.62, -1.0, 0.66], "zoom": 0.82},
            {"name": "front", "dir": [0.0, -1.0, 0.32], "zoom": 0.95},
            {"name": "top", "dir": [0.0, 0.0, 1.0], "up": [0, 1, 0], "zoom": 0.8}]),
        "cutaway": dict(common, size=[1400, 1000], parts=flat, shadow=90, views=[
            {"name": "cutaway", "dir": [1.0, -0.75, 0.55], "zoom": 0.85,
             "section": {"normal": [-1, 0, 0], "at": 0.0}}]),
        "exploded": dict(common, size=[1900, 1500], cameraOut="/out", parts=exploded, decals=decal("flat", EXPLODE["glass"]),
                         shadow=170, views=[{"name": "exploded", "dir": [-0.85, -1.1, 0.5], "zoom": 1.0, "target": [44.0, -34.0, 98.5]}]),
        "dock": dict(common, size=[1400, 1000], parts=docked, decals=decal("dock"), shadow=110, views=[
            hero_dock,
            {"name": "dock-side", "dir": [1.0, 0.0, 0.02], "zoom": 0.95},
            {"name": "dock-back", "dir": [0.75, 1.0, 0.55], "zoom": 0.95}]),
        # From below: the magnets and the flat pogo half in the knob's bottom
        "bottom": dict(common, size=[1400, 1000], parts=flat, shadow=90, views=[
            {"name": "bottom", "dir": [0.25, -0.55, -1.0], "zoom": 0.85, "ground": False}]),
        # The dock on its own, parts pulled out downwards (they go in from below / from the slot)
        "dock-exploded": dict(common, size=[1500, 1300], cameraOut="/out", shadow=110, parts=[
            {"file": a + "dock/dock.stl", "color": COLOURS["dock"]},
            {"file": a + "dock/xiao.stl", "color": COLOURS["xiao"], "offset": [0, 0, -34]},
            {"file": a + "dock/xiao_usb.stl", "color": COLOURS["xiao_usb"], "offset": [0, 0, -34]},
            {"file": a + "dock/ptc.stl", "color": COLOURS["ptc"], "offset": [0, 0, -22]},
            {"file": a + "dock/pogo_pins.stl", "color": COLOURS["pogo_pins"], "offset": [0, -16, 16]},
            {"file": a + "dock/dock_magnets.stl", "color": COLOURS["dock_magnets"], "offset": [0, -28, 28]},
            {"file": a + "dock/dock_feet.stl", "color": COLOURS["dock_feet"], "offset": [0, 0, -52]}],
            views=[{"name": "dock-exploded", "dir": [-0.9, -0.75, 0.35], "zoom": 1.25, "ground": False}]),
        # Docked, cut through the middle: pins on pads, magnets on magnets, the XIAO and its groove
        "docked-cutaway": dict(common, size=[1400, 1000], parts=docked, shadow=110, views=[
            {"name": "docked-cutaway", "dir": [1.0, 0.0, 0.05], "zoom": 0.9,
             "section": {"normal": [-1, 0, 0], "at": 0.0}}]),
        # Same camera as hero-dock, knob taken away: how much is left on the desk
        "dock-empty": dict(common, size=[1400, 1000], parts=dock_only, shadow=110, views=[
            dict(hero_dock, name="dock-empty", target=sc["docked_centre"],
                 zoom=hero_dock["zoom"] * sc["radius_ratio"]),
            {"name": "dock-close", "dir": [-0.7, -1.0, 0.7], "zoom": 1.0}]),
    }
    for name, s in specs.items():
        with open(os.path.join(out, f"spec-{name}.json"), "w") as f:
            json.dump(s, f)


if __name__ == "__main__":
    main()
