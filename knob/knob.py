#!/usr/bin/env python3
"""
Desk knob: model, print files and renders. v2 (2026-12-03) after the first test print.

A big printed ring with a finger dimple turns around a fixed round touch
screen, on a square base that holds the battery. A small dock with a 45° slot
holds it like a mixing-desk control (think headphone charging stand). See
README.md for the why, ../BUY.md for the parts list.

    base      slate  square shell (tray + top ring): battery and steel balls on
                     the floor, a mid frame with the click switch and the haptic
                     driver, USB-C in the back
    plate     grey   press plate + centre post (one part): sits on 4 springs that
                     hold it up against the top ring; one switch in the middle
                     clicks wherever you press. Carries the bearing, the screen,
                     the sensor and the LRA
    ring      white  the knob, 2 prints glued together: a knurled body with 24
                     magnets (alternating N/S) underneath, and a top with the dimple
    bezel     black  holds the screen module; glued on the post, it locks the bearing
    dock      light  a small block, narrower than the knob, with a V-shaped
                     slot: the knob's front edge drops in, its bottom rests on
                     the slot's back face. Since 2026-11-28 it is the HUB: the
                     XIAO nRF52840 (the keyboard's dongle) lies in a pocket open
                     at the bottom, its USB-C through the back wall to the
                     computer; its 5 V goes through a 0.75 A polyfuse to the
                     magnetic pogo pins (Electrokit 41035991) in the back face.
                     The knob has the flat half (41035992) flush in its bottom.
                     2 + 2 magnets 10 x 1.6 (the owner's) snap it in place

Stand-ins (bought parts): Waveshare ESP32-S3-Touch-AMOLED-1.75 board (sizes from
Waveshare's drawing), 6810-ZZ bearing, 5x2 mm magnets, 3 mm steel balls, flat LiPo,
Omron D2FC switch, 4 springs, M3 grub screw, Adafruit DRV2605L + TMAG5273 boards,
VG1040003D LRA, panel-mount USB-C, silicone feet, pogo connector.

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

# Printer fit, measured on the first test print (2026-12-03): the Ø5.2 magnet holes printed under 5.03, the
# Ø65.1 bearing seat at 64.5, and the plate's 0.8 designed play came out 0.9 (so outsides shrink too).
# Model: everything prints HOLE_SCALE small in x/y, holes another HOLE_ADD. The print files are scaled up by
# HOLE_SCALE in x/y (main), and hole() adds HOLE_ADD. Measure again after changing printer or filament.
HOLE_ADD, HOLE_SCALE = 0.15, 0.006


def hole(d, play=0.1):
    """The diameter to model for a hole that prints as d + play (the print files get the x/y scale)."""
    return d + play + HOLE_ADD


# Base: a square with soft corners, sides leaning in a little
BASE_W = 104.0  # footprint
BASE_TOP_W = 100.0  # width at the top
BASE_R = 20.0  # corner radius at the bottom (scales with the width)
# Owner (12-08): the tray walls are 2.3 mm too short for the top ring. The whole top section moves up with
# the tray seam (ring, plate, springs, pillars): the springs keep their length and preload.
DECK_RAISE = 2.3
BASE_H = 24.0 + DECK_RAISE
TOP_CHAMFER = 2.0  # top edge
WALL, FLOOR = 2.4, 3.0  # floor 2.0 until 12-03: the 1.6 bottom magnets left a 0.3 skin, which printed as holes
# The base is two prints: the TRAY (floor + walls) and the TOP RING, which traps the press plate's flange.
# 4 screws come in from UNDERNEATH (nothing shows on top): through the tray's corner bosses and the mid
# frame into heat-set inserts in 4 bosses hanging down from the top ring. The feet sit over the heads.
Z_DECK_U = 22.2 + DECK_RAISE  # top ring underside = the plate flange's top at rest (the springs push it up)
FLANGE_R, FLANGE_T = 45.2, 1.2
CORNER = 40.0            # screws at (±CORNER, ±CORNER)
INSERT_D, INSERT_L = 4.0, 6.0   # hole for an M3 heat-set insert (about 4.6 OD, 5.7 long; melts into a 4.0 hole)
SCREW_D = 3.4
HEAD_D, HEAD_SINK = 6.2, 2.4   # counterbore for an M3 pan head (5.5 x 2), 0.4 inside the bottom (dock lid)
TRAY_HEAD_SINK = 4.9           # the tray's: deeper, so an M3 x 16 still reaches 4.9 mm into the insert
# The dock's LID closes the XIAO pocket and the wire groove from below; 2 x M3 x 8 into inserts, under the back feet
LID_T = 4.0  # 4 (was 3): the lid is the dock's whole bottom; the screw counterbores need the room (owner 12-08)
LID_RIM = 1.5  # the dock's wall round the lid
FOOT_D, FOOT_H, FOOT_AT = 12.0, 1.5, 40.0  # silicone feet at (±FOOT_AT, ±FOOT_AT): right over the screw heads
# The 3 mm steel balls (~220) fill a closed box at the back of the tray; the mid frame is its lid. They sat in
# an open channel in the ring until 12-03 and fell out. A few drops of thin CA stop them rattling.
STEEL_BOX = (-33.0, 33.0, 32.0, 45.0)  # x0, x1, y0, y1 inside its walls

# Ring (the knob)
RING_OD = 90.0  # 94 until 12-03 (the steel channel left); 90 covers the top ring's opening
RING_H = 16.0
RING_LIFT = 1.5  # gap between the base top and the ring (a press at the edge tips the ring down ~1.3)
RING_GAP = 0.6  # ring bore ↔ bezel
# The ring's TOP is its own print, dimple up (ironed), glued onto the body (printed upside down: flat joint
# face, no supports). 3 loose printed KEYS in pockets in both joint faces line them up while the glue sets
# (owner 12-10: the poles on the body stopped it printing upside down). A key is KEY_GAP shorter than its two
# pockets together, so a sagged pocket ceiling can't hold the cap off the body.
CAP_T = 4.0
KEY_L, KEY_W = 6.0, 3.0              # along the ring, across it
KEY_IN_BODY, KEY_IN_CAP = 2.5, 1.5   # pocket depths
KEY_GAP = 0.6
KEY_ANGLES = (10.0, 130.0, 250.0)
DIMPLE_D, DIMPLE_DEPTH = 15.0, 2.2
DIMPLE_ANGLE = -50.0  # degrees from +x: front right
KNURL_N, KNURL_W, KNURL_DEPTH = 84, 1.1, 0.5

# Screen: Waveshare ESP32-S3-Touch-AMOLED-1.75 (466x466), from Waveshare's drawing (12-03); check with calipers
# Seen from above (the board's back mirrored): the USB-C at -x on the BACK of the board, reaching 23.8 (it dips
# into a notch in the post top: flashing means lifting the screen out, charging goes through the pogo pads);
# the BAT and SPK sockets at +y on the back; PWR/BOOT at ±34° on the +x edge; the 8-pin header at -y.
GLASS_D, GLASS_T = 48.96, 1.1
ACTIVE_D = 44.16
DISPLAY_T = 2.05  # glass + AMOLED
STACK_T = 6.9  # glass front to the board's back (the old model had 4.1)
PCB_D, PCB_T = 46.0, 1.6
PARTS_W, PARTS_H = 30.0, 2.0  # small parts on the back (ASSUMED); the tall ones are drawn on their own
HEADER_Y = -18.68  # the 8-pin socket's row, 2.54 pitch, centred in x; its plug hangs down through the post
STANDOFFS = ((0.0, 20.5), (13.75, -14.7), (-13.75, -14.7))  # 3 x M2 standoffs, 3.5 long, on the back
USB_H = 3.2  # the board's USB-C below its back (side view, ~)
# The bezel holds the board on 3 narrow pads that reach PAD_IN under its edge. Placed from the owner's photos
# (12-10) where the board's back edge is bare: seen from the back with the header at 12 o'clock, at 12 (past the
# header), 3 (beside the red part) and half past 7 (on the little round hole beside BAT). The 4 pads at 45° steps
# (12-08) all landed on the 4 small silver parts at the edge (PWR, BOOT and the two by the USB-C).
PCB_PADS = (350.0, 270.0, 132.0)
PAD_W, PAD_IN = 3.5, 1.8
# Bezel test round (12-10 evening): the owner's two photos fitted to the 3 standoffs (to ~0.3 mm) place the parts
# at the board's back edge (edge_parts()). Three more ways to hold the board, printed side by side to pick from:
# A "ring": one ledge right round, 1.0 under the edge; B "standoffs": the two standoffs by the header drop into
# holes, a ledge piece either side of the third; C "cone": a 45° cone the board's bottom edge sits in (owner's idea).
# Each skips EDGE_NOTCHES (model angle, half-width): BOOT, PWR, MIC1, MIC2, the header's ends, SPK, BAT.
PCB_FIT = 46.08  # owner's calipers, 12-10
LEDGE_IN = 22.0
EDGE_NOTCHES = ((-34, 9), (34, 9), (147.6, 8), (-146, 8), (-117, 5), (-63, 5), (62, 8), (114, 11))
BEZEL_STYLE = "pads"  # knob-bezel.stl; the test round prints knob-bezel-A-ring / -B-standoffs / -C-cone too
BEZEL_RIM = 1.9  # its bottom ends 0.8 inside the bearing's shield
# Bezel ↔ post register (owner 12-11: on the flat post top the bezel slid and turned while gluing). 3 tabs on the
# post top drop into 3 slots in the bezel's bottom: it goes on centred, and only one way round (uneven spacing),
# with its USB relief over the post's USB notch. The tabs stand where the board's back edge is bare (photos 12-10),
# 0.4 under the board, outboard of every part.
TAB_ANGLES = (17.0, 200.0, 258.0)
TAB_W, TAB_R0, TAB_UP = 4.0, 23.4, 1.2  # width, inner radius, height above the post top

# Bearing 6810-ZZ (metal shields, not 2RS rubber seals: those drag). On its side faces only Ø50.6–54.7 (inner
# race) and Ø61.6–64.4 (outer race) are metal; the shields lie between and must not be touched (FAG/SKF data).
BRG_ID, BRG_OD, BRG_W = 50.0, 65.0, 7.0
CRUSH_N, CRUSH_D = 8, 1.6  # crush ribs on the bearing seat (the headphone hanger's hub uses them too)
BRG_IN_EDGE, BRG_OUT_EDGE = 54.7, 61.6
POST_ID = 46.0

# Press: the plate (+ post, bearing, ring, screen) sits on springs that push its flange up against the top
# ring, so a light touch moves nothing. ONE switch in the middle clicks wherever you press: the plate tips
# about its far edge. Until 12-03 it rested on 3 mouse switches: its own weight nearly pressed them, and
# when it rocked each one clicked on its own.
PLATE_D, PLATE_T = 87.0, 3.0  # 84 until 12-03
PLATE_PLAY = 0.25  # total side play in the top ring (0.8 designed, 0.9 measured until 12-03)
# The 12-08 plate is kept: it still has 2 index holes (for pins the mid frame no longer has) and 4 spring cups
# at r 37.8, ±71.25° / ±108.75°. The new springs stay clear of the holes, or stand right under a cup.
PIN_D, PIN_IN = 3.5, 1.0
PINS = ((0.0, -6.6), (-2.0, 6.6))
OLD_CUPS = tuple((sx * 37.8 * math.cos(math.radians(71.25)), sy * 37.8 * math.sin(math.radians(71.25)))
                 for sy in (1, -1) for sx in (1, -1))
OLD_CUP_D, OLD_CUP_T = 7.0 + 0.4 + HOLE_ADD, 1.0
# Springs (owner 12-10): the 7 x 12.5 kit springs were far too stiff. Now keyboard (MX) switch springs in a ring of
# cups in the mid frame, pushing straight up on the plate's flat underside. Fit as many as feel right. Pairs:
# the two holes of a pair are 22.5° or 37.5° apart (x 24 magnets = 540° or 900°: half a magnet pitch out of step),
# so the ring magnets' pull on one spring cancels its partner's: fit both of a pair and turning stays smooth.
SPRING_OD = 3.85     # the owner's keyboard springs (12-10); the cup prints SPRING_OD + 0.3
SPRING_CUP = 3.0     # cup depth in the 3.5 mid frame
SPRING_FREE = 14.4   # owner, 12-10 (free length; the same for every weight)
SPRING_G = 62        # a spring's rated weight (g): about its force at bottom-out in a switch, ~8 mm compressed
SPRING_K = SPRING_G * 0.00981 / 8.0  # N/mm, ESTIMATED from the rating
# (radius, angle, angle): the free spots between the TMAG, the DRV board, the wires and the old plate's cups (a
# scan of every angle, 12-10). Pair 2 and 7 stand right under the old cups: their frame cups are OLD_CUP_T
# shallower, so every spring stands at the same length. Pair numbers 1-8 = the order here (PRINT-TEST.md).
SPRING_PAIRS = ((32.0, 11.0, 48.5), (37.8, 71.25, 108.75), (39.5, 82.0, 119.5), (39.5, 98.0, 135.5),
                (39.5, 184.0, 221.5), (39.5, 196.0, 233.5), (37.8, 251.25, 288.75), (39.5, 278.5, 301.0))
SPRINGS = tuple((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
                for r, *pair in SPRING_PAIRS for a in pair)


def in_old_cup(x, y):
    return min(math.dist((x, y), c) for c in OLD_CUPS) < 0.5
# No stop pins (owner 12-10): the plate goes down until the switch's plunger bottoms out. The switch sits sunk
# in the frame, so its body never reaches the plate's pocket (the plate is no longer indexed and may turn a bit).
PRESS_STOP = 0.65  # centre travel: the plunger's last 0.65 once the grub is set (in to the click, back 1/2 turn)

# Magnets (ring underside) + the TMAG5273 under them
MAG_N, MAG_D, MAG_T, MAG_AT = 24, 5.03, 2.0, 36.0  # 5.03 measured
TMAG_ANGLE, TMAG_R = -20.0, 35.0  # where the sensor sits: 1 mm inside the magnet track, so the board's
# outer corners (r 45) need only a shallow recess in the top ring
# Adafruit 6490 (TMAG5273 A2) and 2305 (DRV2605L) are the same board: 25.4 x 17.78, 4 holes Ø2.5 at
# (±10.16, ±6.35) from the centre, all parts on one side, JST-SH sockets 2.9 tall at the short ends.
# The TMAG lies fully sunk, back up, in a pocket under the plate (parts facing down); the DRV fully sunk,
# parts up, in the mid frame. Printed pins go through all 4 holes. The DRV's stick out 1.5: melt them over.
# The TMAG's only 0.4 (the plate's bed face): a drop of CA on each.
ADA_L, ADA_W, ADA_T = 25.4, 17.78, 1.6
ADA_HOLES = ((10.16, 6.35), (-10.16, 6.35), (10.16, -6.35), (-10.16, -6.35))
TMAG_POCKET = 2.0  # board 1.6 + 0.4 of pin tip below it
DRV_AT = (-26.0, 12.0)  # DRV2605L board on the mid frame, long side along x

# Click switch: Omron D2FC-F-7N (datasheet): body 12.8 x 5.8 x 6.5, plunger 4.45 from the COM end, free at
# 7.35 and operating at 6.9 ± 0.2 above the body's base, pretravel 0.3 ± 0.2, overtravel ≥ 0.2, 0.44–0.74 N.
SW_L, SW_W, SW_H = 12.94, 5.93, 6.5  # owner's measurements (12-08)
SW_FREE, SW_OP, SW_PLUNGER = 7.35, 6.9, 4.45
SW_SINK = 0.5  # its base sits this far down in the frame (12-08: on a 0.5 pedestal); its pins end 0.5 under the frame
SW_RIM = 2.0   # depth of its pocket (12-08: 1.0 and 0.3 play a side: it fell out). Now a push fit
GRUB_L = 5.0  # M3 x 5 set screw (grub screw) in the plate's bridge, over the plunger: turn it to set the click

# LRA: Vybronics VG1040003D, Ø10 x 4.05, a flex tab 5.7 wide x 0.63 sticks out 3.9 past the edge (pads on it).
# It stands in a cup on the plate's floor, inside the post; the tab points +x, its wires go down a hole.
LRA_AT = (-12.0, 9.0)
LRA_D, LRA_T = 10.0, 4.05

# Flat LiPo pack, largest that fits
# Flat LiPo, owner's measurements (12-08): 52 long (x), 39.5 wide (y), 7.76 thick. It sits in a pocket
# of walls on the tray floor (open at the top: the mid frame closes it), under the plate's post window,
# so its lead runs straight up. The pocket holds it on all four sides: no sliding.
BAT_L, BAT_W, BAT_T = 52.0, 39.5, 7.76
BAT_AT = (0.0, -8.0)  # clear of the front spring pillars (x ±12, y -36, r 4.7)
POCKET_T, POCKET_Z1, POCKET_GAP = 1.6, 12.0, 0.4  # wall, top (0.5 under the mid frame), play around the pack

# 45° dock: a slot the knob drops into. Narrower than the knob, and narrower
# than the gap between its feet, so it hides behind the knob and the feet hang
# past its sides.
DOCK_ANGLE = 45.0
DOCK_W = 60.0
DOCK_H0 = 8.0  # material under the bottom of the slot (was 5: the base is thicker, room for cables)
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
POGO_W, POGO_D, POGO_H, POGO_AT = 14.46, 4.0, 4.0, 5.0  # the pogo is 14.46 wide (owner)
POGO_FIT = 0.1  # per side (was 0.15)

# 2 magnets in the dock (MAG_SKIN under the back face) + 2 flush in the knob's bottom,
# opposite poles facing: it snaps into the slot. The owner's 10 x 1.6 mm discs
# (1.6 fits the knob's 2 mm floor without moving the battery).
DOCK_MAG_D, DOCK_MAG_T = 10.0, 1.6
KMAG_D, KMAG_T = 10.0, 1.6
DOCK_MAG_X, DOCK_MAG_AT = 16.0, 22.0  # ±x; this far in from the knob's front edge
# (the dock's magnets sit flush in the face, glued: no print pause needed to bury them)

# The hub: XIAO nRF52840 (21 x 17.8, 1.0 board; USB-C receptacle 8.94 x 7.35 x 3.26 on
# top, 1.3 past the board's end), in a pocket open at the bottom, USB-C out the back.
XIAO_W, XIAO_L, XIAO_PCB = 18.63, 21.0, 1.0  # width measured by the owner (12-08)
XIAO_Z0 = LID_T     # board bottom = the lid's top: the lid holds it in
USB_OVER = 1.3
PTC_W, PTC_T, PTC_H = 11.2, 3.6, 9.0   # 0.75 A polyfuse body (Electrokit 41012197), lying in the groove

# ── Derived heights ─────────────────────────────────────────────────────────

Z_TOP = BASE_H  # base top = press plate top
Z_PLATE0 = Z_TOP - PLATE_T
Z_DECK0 = Z_DECK_U
Z_MID0, Z_MID1 = 12.5, 16.0  # mid frame, 3.5 thick (2.0 sagged ~0.1 mm per N under the stops)
Z_SW0 = Z_MID1 - SW_SINK  # the switch's base
Z_BAR1 = Z_TOP + 3.5     # top of the bridge over the switch (the grub screw's thread)
Z_RING0 = Z_TOP + RING_LIFT
Z_RING1 = Z_RING0 + RING_H
Z_CAP0 = Z_RING1 - CAP_T
Z_BRG0, Z_BRG1 = Z_RING0, Z_RING0 + BRG_W
Z_POST1 = Z_BRG1 - 0.1  # post top: the bezel sits on the inner race (and is glued to the post top)
Z_BEZEL1 = Z_RING1 - 0.4
Z_GLASS1 = Z_BEZEL1 - 0.2
Z_GLASS0 = Z_GLASS1 - GLASS_T
Z_PCB0 = Z_GLASS1 - STACK_T
Z_MOD0 = Z_PCB0 + PCB_T
Z_PARTS0 = Z_PCB0 - PARTS_H
GLASS_SEAT = hole(GLASS_D, -0.05)  # owner: screen 48.98, bezel was 49.33
BEZEL_OD = GLASS_SEAT + 2 * BEZEL_RIM
RING_BORE = BEZEL_OD + 2 * RING_GAP
DIMPLE_AT = (RING_BORE / 2 + 0.6 + RING_OD / 2 - 1.2) / 2  # middle of the ring's flat top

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


def ada_board(cx, cy, angle, z0, grow=0.0, z1=None):
    """An Adafruit 25.4 x 17.78 board's outline (R2.54 corners), long side along the angle."""
    m = rr_prism(ADA_L + 2 * grow, ADA_W + 2 * grow, 2.54 + grow, z0, z1 if z1 is not None else z0 + ADA_T)
    return m.rotate((0, 0, angle)).translate((cx, cy, 0))


def ada_pins(cx, cy, angle, z0, z1, d=2.2):
    """Pins through the board's 4 holes (Ø2.5): heat-staked, so the board can't move or fall out."""
    return union([cyl(d, z0, z1, x, y, seg=20) for x, y in ADA_HOLES]).rotate((0, 0, angle)).translate((cx, cy, 0))


def tmag_at():
    a = math.radians(TMAG_ANGLE)
    return TMAG_R * math.cos(a), TMAG_R * math.sin(a), TMAG_ANGLE + 90  # long side along the track


def base():
    """The TRAY: floor, walls up to the top ring, corner bosses, the battery pocket, the steel box, the pogo boss."""
    wf, wd = base_width(FLOOR) - 2 * WALL, base_width(Z_DECK_U) - 2 * WALL
    cavity = Manifold.batch_hull([rr_slab(wf, corner_r(wf) - WALL, FLOOR),
                                  rr_slab(wd, corner_r(wd) - WALL, Z_DECK_U + 1.0)])
    m = (base_outer() ^ box(-60, 60, -60, 60, -1, Z_DECK_U)) - cavity
    m -= box(-4.6, 4.6, 40.0, 60.0, 16.9, 20.1)  # USB-C (optional charging breakout)
    bx, by = BAT_AT  # the battery's pocket; the notch on its -x side is the way out for the lead
    px, py = hole(BAT_L, POCKET_GAP) / 2, hole(BAT_W, POCKET_GAP) / 2
    m += box(bx - px - POCKET_T, bx + px + POCKET_T, by - py - POCKET_T, by + py + POCKET_T, FLOOR - 0.01, POCKET_Z1) \
        - box(bx - px, bx + px, by - py, by + py, FLOOR, POCKET_Z1 + 1)
    m -= box(bx - px - POCKET_T - 0.5, bx - px + 0.5, -28.0, -20.0, FLOOR, 10.8)  # the lead leaves at y -24 (wiring.py)
    m += pogo_box(1.4, FLOOR - 0.01, POGO_H + 1.2)  # boss inside: the socket is 4 tall
    m -= pogo_box(POGO_FIT, -0.01, POGO_H + 0.05)  # the flat pogo half, flush with the bottom
    m -= pogo_box(-0.6, POGO_H, POGO_H + 1.3)  # its two PCB pins + solder (wires go up into the base)
    for sx in (-1, 1):  # magnets, flush with the bottom, 1.25 of floor left over them
        m -= cyl(hole(KMAG_D), -0.01, KMAG_T + 0.15, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT, seg=48)
    # the steel box: walls round it; the mid frame is its lid
    x0, x1, y0, y1 = STEEL_BOX
    m += box(x0 - 1.2, x1 + 1.2, y0 - 1.2, y1 + 1.2, FLOOR - 0.01, Z_MID0 - 0.2) - box(x0, x1, y0, y1, FLOOR, Z_MID0)
    for sx in (-1, 1):  # corner bosses: the screws come up through them from the bottom
        for sy in (-1, 1):
            m += cyl(8.4, FLOOR - 0.01, Z_MID0, CORNER * sx, CORNER * sy, seg=48)
            m -= cyl(SCREW_D, -0.01, Z_MID0 + 0.1, CORNER * sx, CORNER * sy, seg=32)
            m -= cyl(HEAD_D, -0.01, TRAY_HEAD_SINK, CORNER * sx, CORNER * sy, seg=32)
    return m


def base_top():
    """The TOP RING: the base's top, round opening for the press plate (6 guide ribs), a locating lip
    inside the tray's wall, 4 bosses hanging down to the mid frame with heat-set inserts. The springs push
    the plate's flange up against its underside."""
    wd = base_width(Z_DECK_U) - 2 * WALL
    m = base_outer() ^ box(-60, 60, -60, 60, Z_DECK_U, BASE_H + 1)
    lip = rr_prism(wd - 0.4, wd - 0.4, corner_r(wd) - WALL - 0.2, Z_DECK_U - 1.5, Z_DECK_U + 0.01) - \
        rr_prism(wd - 2.8, wd - 2.8, corner_r(wd) - WALL - 1.4, Z_DECK_U - 2, Z_DECK_U + 1)
    for sx in (-1, 1):  # clear of the corner bosses
        for sy in (-1, 1):
            lip -= cyl(9.0, Z_DECK_U - 3, Z_DECK_U + 0.5, CORNER * sx, CORNER * sy, seg=48)
    x, y, a = tmag_at()
    m += lip
    m -= ada_board(x, y, a, Z_DECK_U - 3, 0.8, Z_PLATE0 + TMAG_POCKET + 0.3)  # recess for the TMAG board's corners
    bore, tip = hole(PLATE_D, 1.2), hole(PLATE_D, PLATE_PLAY)
    m -= cyl(bore, Z_DECK_U - 2, BASE_H + 1)
    rib = cyl(2.0, Z_DECK_U - 0.01, BASE_H - 0.3, seg=20)  # ribs: the fit, sand them if tight
    m += union([polar(rib, tip / 2 + 1.0, 15 + i * 60) for i in range(6)]) ^ cyl(bore + 0.1, Z_DECK_U, BASE_H)
    for sx in (-1, 1):  # bosses hanging down to the mid frame, a heat-set insert in each end: nothing on top
        for sy in (-1, 1):
            m += cyl(8.0, Z_MID1, Z_DECK_U + 0.01, CORNER * sx, CORNER * sy, seg=48)
            m -= cyl(INSERT_D, Z_MID1 - 0.01, Z_MID1 + INSERT_L, CORNER * sx, CORNER * sy, seg=32)
    return m


def sw_body_x():
    """x range of the switch body: its plunger is on the axis, the COM end towards -x."""
    return -SW_PLUNGER, SW_L - SW_PLUNGER


def mid_frame():
    """Carries the switch (sunk in a pocket, pins down into a slot), the ring of spring cups and the DRV2605L
    board (pinned). Clamped at the corners between the tray's bosses and the top ring's bosses."""
    m = rr_prism(92, 92, 12, Z_MID0, Z_MID1)
    m -= box(-5, 5, -49, -43, Z_MID0 - 1, Z_MID1 + 1)  # notch at the front: charging wires from the floor
    m -= box(-10, 10, -16, -9, Z_MID0 - 1, Z_MID1 + 1)  # wires up to the board (under the plate's window)
    for x, y in SPRINGS:  # blind cups, 0.5 of floor under them
        m -= cyl(hole(SPRING_OD, 0.3), Z_MID1 - SPRING_CUP + OLD_CUP_T * in_old_cup(x, y), Z_MID1 + 1, x, y, seg=32)
    bx0, bx1 = sw_body_x()
    sl, sw = hole(SW_L, 0.05) / 2, hole(SW_W, 0.05) / 2  # prints 0.05 over the switch: a push fit
    pc = (bx0 + bx1) / 2
    m += box(pc - sl - 1.5, pc + sl + 1.5, -sw - 1.5, sw + 1.5, Z_MID1 - 0.01, Z_SW0 + SW_RIM)  # the rim
    m -= box(pc - sl, pc + sl, -sw, sw, Z_SW0, Z_SW0 + SW_RIM + 1)
    m -= box(pc - 6.0, pc + 6.0, -1.3, 1.3, Z_MID0 - 1, Z_SW0 + 0.1)  # pin slot, open below: solder there
    m -= box(pc - 2.0, pc + 2.0, -12.0, -1.0, Z_MID0 - 1, Z_MID0 + 1.0)  # groove underneath: its wires
    dx, dy = DRV_AT  # the DRV2605L board fully sunk, parts up, on 4 pins (1.5 above it: melt them over)
    m -= ada_board(dx, dy, 0, Z_MID1 - ADA_T, 0.2, Z_MID1 + 1)
    m += ada_pins(dx, dy, 0, Z_MID1 - ADA_T - 0.01, Z_MID1 + 1.5)
    m -= box(dx - 4.5, dx + 4.5, dy + 6.0, dy + 10.5, Z_MID1 - ADA_T, Z_MID1 + 1)  # room for the LRA wires on its pads
    for sx in (-1, 1):
        for sy in (-1, 1):
            m -= cyl(SCREW_D, Z_MID0 - 1, Z_MID1 + 1, CORNER * sx, CORNER * sy, seg=32)
    return m


def plate():
    """Press plate + centre post (one part), solid across the post (a floor). Flange under the top ring;
    underneath: spring cups and the TMAG pocket; on the floor, inside the post: the LRA cup and the bridge
    with the grub screw over the switch; a window for the header plug and the wires."""
    m = cyl(PLATE_D, Z_PLATE0, Z_TOP)
    m += annulus(PLATE_D / 2 - 1.0, FLANGE_R, Z_PLATE0, Z_PLATE0 + FLANGE_T)
    m += annulus(POST_ID / 2, BRG_ID / 2 - 0.05, Z_TOP - 0.01, Z_POST1)  # post Ø49.9: slides in the bore (49.90-49.95)
    m += annulus(POST_ID / 2, 53.5 / 2, Z_TOP - 0.01, Z_BRG0)  # shoulder: carries the inner race only
    win = box(-12.0, 12.0, -30.0, -12.5, Z_PLATE0 - 1, Z_TOP + 1) ^ cyl(POST_ID - 0.02, Z_PLATE0 - 2, Z_TOP + 2)
    m -= win  # the header plug and every wire to the board go through here
    m -= box(-27.0, -15.5, -5.5, 5.5, Z_PCB0 - USB_H - 0.5, Z_POST1 + 1)  # notch for the board's USB-C
    tab = annulus(TAB_R0, BRG_ID / 2 - 0.05, Z_POST1 - 0.01, Z_POST1 + TAB_UP) ^ box(0, 30, -TAB_W / 2, TAB_W / 2, Z_POST1 - 1, Z_POST1 + TAB_UP + 1)
    m += union([tab.rotate((0, 0, a)) for a in TAB_ANGLES])  # the bezel's register (the bearing slides over them)
    bx0, bx1 = sw_body_x()
    sl, sh = hole(SW_L, 0.2) / 2, hole(SW_W, 0.2) / 2  # the switch's pocket: body + 0.2 play (was 0.6 a side)
    m -= box((bx0 + bx1) / 2 - sl, (bx0 + bx1) / 2 + sl, -sh, sh, Z_PLATE0 - 1, Z_TOP + 0.01)
    for px, py in PINS:  # the plate's index holes: 0.1 smaller than the pins' sum (pretty much no play)
        m -= cyl(hole(PIN_D, -0.1), Z_PLATE0 - 1, Z_PLATE0 + PIN_IN + 0.5, px, py, seg=32)
    m += box(-3.5, 3.5, -SW_W / 2 - 2.6, SW_W / 2 + 2.6, Z_TOP - 0.01, Z_BAR1)  # the bridge
    m -= cyl(2.6, Z_PLATE0 - 1, Z_BAR1 + 1, seg=24)  # the grub screw cuts its own thread here
    lx, ly = LRA_AT
    lra_hole = hole(LRA_D, 0.2)
    m += cyl(lra_hole + 2.4, Z_TOP - 0.01, Z_TOP - 1.5 + LRA_T + 0.4, lx, ly, seg=48)
    m -= cyl(lra_hole, Z_TOP - 1.5, Z_BAR1 + 5, lx, ly, seg=48)  # 1.5 into the floor
    m -= box(lx, lx + LRA_D / 2 + 4.5, ly - 3.1, ly + 3.1, Z_TOP - 1.5, Z_BAR1 + 5)  # its flex tab + pads
    m -= cyl(3.2, Z_PLATE0 - 1, Z_TOP + 1, lx + LRA_D / 2 + 4.5, ly + 1.5, seg=24)  # LRA wires down to the DRV
    for x, y in OLD_CUPS:  # unused since 12-10 (the springs push on the flat underside)
        m -= cyl(OLD_CUP_D, Z_PLATE0 - 1, Z_PLATE0 + OLD_CUP_T, x, y, seg=48)
    x, y, a = tmag_at()
    m -= ada_board(x, y, a, Z_PLATE0 - 1, 0.2, Z_PLATE0 + TMAG_POCKET)
    m += ada_pins(x, y, a, Z_PLATE0, Z_PLATE0 + TMAG_POCKET + 0.01)
    for turn in (0, 180):  # the Qwiic plugs stand past the board's ends, 0.4 proud of its face (wiring.py found it)
        m -= box(12.0, 17.8, -3.6, 3.6, Z_PLATE0 - 1, Z_PLATE0 + 1.0).rotate((0, 0, a + turn)).translate((x, y, 0))
    return m


def ring_keys(play, z0, z1):
    """The 3 keys across the ring's joint (or, with play > 0, their pockets)."""
    r = (RING_BORE / 2 + RING_OD / 2) / 2
    k = box(-KEY_W / 2, KEY_W / 2, -KEY_L / 2, KEY_L / 2, z0, z1)
    if play:
        k = box(-hole(KEY_W, play) / 2, hole(KEY_W, play) / 2, -hole(KEY_L, play) / 2, hole(KEY_L, play) / 2, z0, z1)
    return union([polar(k, r, a) for a in KEY_ANGLES])


def ring():
    """The ring's BODY. Printed upside down (the joint face on the bed). The bearing's outer race presses in
    from below up to a ledge (on its metal, past the shield); 24 magnets in the underside; 3 key pockets on top."""
    ro, rb, z0, z1 = RING_OD / 2, RING_BORE / 2, Z_RING0, Z_CAP0
    rs = hole(BRG_OD, -0.25) / 2  # the seat: 64.9 for the 64.97 bearing (owner: 65.45 let it spin and rock)
    rl = 63.0 / 2  # the ledge reaches in to here: outer race metal only (Ø61.6–64.4)
    m = revolve([(rs + 0.6, z0), (ro - 0.6, z0), (ro, z0 + 0.6), (ro, z1 - 0.5), (ro - 0.5, z1),
                 (rb + 0.5, z1), (rb, z1 - 0.5), (rb, Z_BRG1 + (rl - rb)), (rl, Z_BRG1), (rs, Z_BRG1),
                 (rs, z0 + 0.6)])
    m -= union([box(ro - KNURL_DEPTH, ro + 1, -KNURL_W / 2, KNURL_W / 2, z0 + 1.6, z1 - 1.5)
                .rotate((0, 0, i * 360 / KNURL_N)) for i in range(KNURL_N)])
    m -= union([polar(cyl(hole(MAG_D), z0 - 0.01, z0 + MAG_T + 0.2, seg=32), MAG_AT, i * 360 / MAG_N)
                for i in range(MAG_N)])
    return m - ring_keys(0.1, z1 - KEY_IN_BODY, z1 + 0.01)


def ring_cap():
    """The ring's TOP: dimple up, ironed. Glued onto the body; 3 key pockets underneath."""
    ro, rb, z0, z1 = RING_OD / 2, RING_BORE / 2, Z_CAP0, Z_RING1
    m = revolve([(rb + 0.5, z0), (ro - 0.5, z0), (ro, z0 + 0.5), (ro, z1 - 1.2), (ro - 1.2, z1),
                 (rb + 0.6, z1), (rb, z1 - 0.6), (rb, z0 + 0.5)])
    a = DIMPLE_D / 2
    rs = (a * a + DIMPLE_DEPTH ** 2) / (2 * DIMPLE_DEPTH)
    ang = math.radians(DIMPLE_ANGLE)
    m -= Manifold.sphere(rs, 96).translate(
        (DIMPLE_AT * math.cos(ang), DIMPLE_AT * math.sin(ang), z1 + rs - DIMPLE_DEPTH))
    return m - ring_keys(0.1, z0 - 0.01, z0 + KEY_IN_CAP)


def wedge(deg, half, z0, z1, r=40.0):
    pts = [(0.0, 0.0)] + [(r * math.cos(math.radians(deg + t)), r * math.sin(math.radians(deg + t)))
                          for t in np.linspace(-half, half, 9)]
    return CrossSection([ccw(pts)]).extrude(z1 - z0).translate((0, 0, z0))


def bezel(style=BEZEL_STYLE):
    """Holds the glass and rests the board on its ledge. Its flat bottom sits on the bearing's inner race
    (Ø50.6–54.3, metal only) and the post top: glued there, it locks the bearing down."""
    seat = GLASS_SEAT / 2 + 0.01
    m = annulus(GLASS_SEAT / 2, BEZEL_OD / 2, Z_BRG1, Z_BEZEL1)
    if style == "pads":
        pad = annulus(PCB_D / 2 - PAD_IN, seat, Z_BRG1, Z_PCB0) ^ box(0, 30, -PAD_W / 2, PAD_W / 2, Z_BRG1 - 1, Z_PCB0 + 1)
        m += union([pad.rotate((0, 0, a)) for a in PCB_PADS])
    else:
        free = STANDOFFS  # standoffs that pass a round clearance
        if style == "ring":
            s = annulus(LEDGE_IN, seat, Z_BRG1, Z_PCB0)
        elif style == "cone":  # the board's bottom edge (PCB_FIT) sits on it at Z_PCB0
            rc = hole(PCB_FIT, 0) / 2
            s = revolve([(rc - 0.4, Z_BRG1), (seat, Z_BRG1), (seat, Z_PCB0 + seat - rc), (rc - 0.4, Z_PCB0 - 0.4)])
        else:  # "standoffs"
            s = annulus(LEDGE_IN, seat, Z_BRG1, Z_PCB0) ^ wedge(90, 10, Z_BRG1 - 1, Z_PCB0 + 1)
            for x, y in STANDOFFS[1:]:
                r, a = math.hypot(x, y), math.degrees(math.atan2(y, x))
                tab = (box(r, 30, -2.7, 2.7, Z_BRG1, Z_PCB0) + cyl(5.4, Z_BRG1, Z_PCB0, r, 0, seg=32)).rotate((0, 0, a))
                s += (tab ^ cyl(2 * seat, Z_BRG1 - 1, Z_PCB0 + 1)) - cyl(hole(3.5, 0.3), Z_BRG1 - 1, Z_PCB0 + 1, x, y, seg=32)
            free = STANDOFFS[:1]
        s -= union([wedge(a, w, Z_BRG1 - 1, Z_PCB0 + 2) for a, w in EDGE_NOTCHES + tuple((a, 6) for a in TAB_ANGLES)])
        m += s - union([cyl(3.5 + 1.0, Z_BRG1 - 1, Z_PCB0 + 0.01, x, y, seg=32) for x, y in free])
    # relief for the USB-C (it reaches past the board's edge, 23.8): it can't catch the wall; it also marks
    # which way round the board goes and lines up with the post's USB notch when gluing
    w = hole(TAB_W, 0.3) / 2  # 0.15 a side round the post's tabs
    slot = annulus(TAB_R0 - 1.0, hole(BRG_ID - 0.1, 0.3) / 2, Z_BRG1 - 1, Z_POST1 + TAB_UP + 0.3) ^ box(0, 30, -w, w, Z_BRG1 - 2, Z_PCB0)
    m -= union([slot.rotate((0, 0, a)) for a in TAB_ANGLES])
    return m - box(-GLASS_SEAT / 2 - 1.0, -15.0, -5.5, 5.5, Z_BRG1 - 1, Z_PCB0 + 0.5)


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
    m += box(-DOCK_W / 2, DOCK_W / 2, y0, y0 + DOCK_ROUND + 0.5, 0.0, DOCK_ROUND + 0.5)  # the bottom runs flat to the front (no rounded notch)
    m ^= rr_prism(DOCK_W, y1 - y0, 8.0, -1, top + 1, y=(y0 + y1) / 2)  # soft corners seen from above
    M = dock_matrix()
    m -= base_outer().transform(M)  # exact seat for the knob
    m -= pogo_box(POGO_FIT, -POGO_H - DOCK_CLEAR - 0.05, 0.5).transform(M)  # the spring pogo half, face flush
    m -= pogo_box(-0.6, -POGO_H - DOCK_CLEAR - 4.5, -POGO_H).transform(M)  # its pins + solder + wires (1.5 deeper: the legs)
    m -= union([cyl(DOCK_MAG_D + 0.3, -DOCK_CLEAR - DOCK_MAG_T - 0.1, 0.5, sx * DOCK_MAG_X,
                    -BASE_W / 2 + DOCK_MAG_AT, seg=48) for sx in (-1, 1)]).transform(M)  # magnets, flush with the face
    m -= lid_shape(0.0, -0.01, LID_T)  # recess for the lid
    for x, y in LID_SCREWS:
        m -= cyl(INSERT_D, LID_T - 0.01, LID_T + INSERT_L, x, y, seg=32)
    x0, x1, y0, y1, z0, z1 = xiao_pocket()
    m -= box(x0, x1, y0, y1, -0.01, z1)  # XIAO pocket: goes in from below, the lid closes it
    zc = XIAO_Z0 + XIAO_PCB + 3.26 / 2
    m -= box(-4.7, 4.7, y1 - 0.01, dock_back_face() + 0.5, zc - 1.8, zc + 1.8)  # USB-C hole (9.4 x 3.6)
    # wire groove (open at the bottom) from the XIAO to under the pogo pocket, room for the polyfuse
    py0, py1, pz = pogo_bottom()
    m -= box(-PTC_W / 2 - 0.6, PTC_W / 2 + 0.6, py0 - 1.0, y0 + 0.5, -0.01, LID_T + PTC_T + 1.0)
    m -= box(-3.0, 3.0, py0 - 1.0, py1 + 2.0, -0.01, pz + 3.0)  # up to the pins (the legs' tops are above pz)
    return m


def lid_outline():
    """The lid's footprint in dock coordinates: x, y ranges."""
    py0, _, _ = pogo_bottom()
    y0 = dock_outline()[0][0]
    return -DOCK_W / 2 + LID_RIM, DOCK_W / 2 - LID_RIM, y0 + LID_RIM, dock_back_face() - LID_RIM


def lid_shape(grow, z0, z1):
    x0, x1, y0, y1 = lid_outline()
    return rr_prism(x1 - x0 + 2 * grow, y1 - y0 + 2 * grow, 3.0, z0, z1, y=(y0 + y1) / 2)




def dock_lid():
    m = lid_shape(-0.4, 0.0, LID_T - 0.02)  # 0.4 clearance a side (was 0.2: it popped out where there are no screws)
    for x, y in LID_SCREWS:
        m -= cyl(SCREW_D, -0.01, LID_T + 0.1, x, y, seg=32)
        m -= cyl(HEAD_D, -0.01, HEAD_SINK, x, y, seg=32)
    py0, py1, _ = pogo_bottom()  # the pogo's wires come down through the lid
    m -= box(-3.5, 3.5, py0 - 1.0, py1 + 1.0, -1.0, LID_T + 1.0)
    return m


def dock_screws():
    """2 x M3 x 6 pan head through the lid into inserts in the dock; the back feet cover them."""
    one = cyl(5.5, HEAD_SINK - 2.0, HEAD_SINK - 0.02, seg=32) + cyl(2.9, HEAD_SINK - 0.03, HEAD_SINK + 6.0, seg=24)
    return union([one.translate((x, y, 0)) for x, y in LID_SCREWS])


def dock_inserts():
    return union([cyl(4.6, LID_T + 0.02, LID_T + INSERT_L, x, y, seg=32) for x, y in LID_SCREWS])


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
    return box(-PTC_W / 2, PTC_W / 2, y0 - PTC_H - 1.0, y0 - 1.0, LID_T + 0.02, LID_T + PTC_T)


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
    top = -DOCK_CLEAR - 0.02
    return union([cyl(DOCK_MAG_D, top - DOCK_MAG_T, top, sx * DOCK_MAG_X, -BASE_W / 2 + DOCK_MAG_AT, seg=48)
                  for sx in (-1, 1)]).transform(dock_matrix())


# 4 screws, under the 4 silicon feet (front and back): the lid is the whole bottom
LID_SCREWS = [(sx * (DOCK_W / 2 - 8), y) for sx in (-1, 1) for y in (dock_outline()[0][0] + 8, dock_back_face() - 8)]


# ── Stand-ins for the bought parts ──────────────────────────────────────────


def screen_parts():
    return {
        "glass": cyl(GLASS_D, Z_GLASS0, Z_GLASS1),
        "panel": cyl(GLASS_D - 1.0, Z_GLASS1 - DISPLAY_T, Z_GLASS0),
        "pcb": cyl(PCB_D, Z_PCB0, Z_MOD0),
        "pcb_parts": box(-PARTS_W / 2, PARTS_W / 2, -PARTS_W / 2, PARTS_W / 2, Z_PARTS0, Z_PCB0)
        - union([cyl(5.4, Z_PARTS0 - 1, Z_PCB0 + 1, x, y) for x, y in STANDOFFS])  # bare round each standoff (photos)
        + union([cyl(3.5, Z_PCB0 - 3.5, Z_PCB0, x, y, seg=6) for x, y in STANDOFFS])
        + box(-9.5, -3.5, 16.0, 20.5, Z_PCB0 - 4.0, Z_PCB0) + box(3.0, 9.0, 16.0, 20.5, Z_PCB0 - 4.0, Z_PCB0)  # BAT, SPK
        + box(-23.8, -16.5, -4.5, 4.5, Z_PCB0 - USB_H, Z_PCB0)  # the board's USB-C
        + edge_parts(),
    }


def edge_parts():
    """Parts at the board's back edge, measured on the owner's photos (12-10, fitted to the standoffs)."""
    sw = box(17.8, 22.9, -1.5, 1.5, Z_PCB0 - 2.0, Z_PCB0)  # BOOT (-34°) and PWR (+34°): side switches, actuator out
    return (sw.rotate((0, 0, -34)) + sw.rotate((0, 0, 34))
            + cyl(4.0, Z_PCB0 - 1.0, Z_PCB0, -16.9, 10.7) + cyl(4.0, Z_PCB0 - 1.0, Z_PCB0, -16.7, -11.3)  # MIC1, MIC2
            + box(19.7, 21.3, -1.7, 3.3, Z_PCB0 - 1.0, Z_PCB0))  # the red chip by the edge


def bearing():
    m = annulus(BRG_ID / 2 + 0.02, BRG_OD / 2 - 0.02, Z_BRG0 + 0.02, Z_BRG1 - 0.02)
    shield = annulus(BRG_IN_EDGE / 2 + 0.05, BRG_OUT_EDGE / 2 - 0.05, 0, 1)
    return m - shield.translate((0, 0, Z_BRG1 - 0.32)) - shield.translate((0, 0, Z_BRG0 - 0.68))


def magnets(pole):
    return union([polar(cyl(MAG_D, Z_RING0 + 0.05, Z_RING0 + MAG_T, seg=32), MAG_AT, i * 360 / MAG_N)
                  for i in range(MAG_N) if i % 2 == pole])


def steel():
    """The 3 mm balls in their box at the back of the tray (drawn as a block)."""
    x0, x1, y0, y1 = STEEL_BOX
    return box(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, FLOOR + 0.05, Z_MID0 - 0.4)


def switch():
    """The Omron D2FC on its pedestal in the middle: plunger on the axis, 3 pins down into the slot."""
    bx0, bx1 = sw_body_x()
    m = (box(bx0, bx1, -SW_W / 2, SW_W / 2, Z_SW0, Z_SW0 + SW_H)
         + box(-0.6, 0.6, -1.45, 1.45, Z_SW0 + SW_H - 0.01, Z_SW0 + SW_FREE))
    pc = (bx0 + bx1) / 2
    for px in (-5.08, 0.0, 5.08):
        m += box(pc + px - 0.45, pc + px + 0.45, -0.2, 0.2, Z_SW0 - 3.5, Z_SW0 + 0.01)
    return m


def grub():
    """M3 set screw in the bridge, its tip just touching the plunger at rest."""
    z0 = Z_SW0 + SW_FREE + 0.05
    return cyl(2.55, z0, z0 + GRUB_L, seg=24)  # its core: the thread cuts into the plastic


def springs():
    """Keyboard springs, one in every cup (fit fewer to taste), from the cup floor to the plate: drawn as tubes."""
    z0, z1 = Z_MID1 - SPRING_CUP + 0.02, Z_PLATE0 - 0.02
    return union([annulus(SPRING_OD / 2 - 0.6, SPRING_OD / 2 - 0.05, z0, z1, seg=32)
                  .translate((x, y, OLD_CUP_T * in_old_cup(x, y))) for x, y in SPRINGS])


def keys():
    """The 3 loose keys, resting in the body's pockets (KEY_GAP short: the gap is in the cap's pockets)."""
    z0 = Z_CAP0 - KEY_IN_BODY + 0.02
    return ring_keys(0, z0, z0 + KEY_IN_BODY + KEY_IN_CAP - KEY_GAP)


def header_plug():
    """Waveshare's 8-pin female header (about 8 mm tall). Our plug, its sleeves and wires: wiring.py."""
    return box(-10.2, 10.2, HEADER_Y - 1.25, HEADER_Y + 1.25, Z_PCB0 - 8.5, Z_PCB0)


def adafruit(cx, cy, angle, zb, up, socket_x=9.65):
    """An Adafruit 25.4 x 17.78 board: chip in the middle, JST-SH sockets (2.9 tall) at the short ends."""
    s = 1 if up else -1
    zp = zb + ADA_T if up else zb  # the parts side
    m = ada_board(0, 0, 0, zb)
    for x, y in ADA_HOLES:
        m -= cyl(2.5, zb - 1, zb + ADA_T + 1, x, y, seg=20)
    m += box(-1.5, 1.5, -1.5, 1.5, min(zp, zp + s * 1.1), max(zp, zp + s * 1.1))
    for sx in (-1, 1):
        m += box(sx * socket_x - 3.0, sx * socket_x + 3.0, -2.1, 2.1, min(zp, zp + s * 2.9), max(zp, zp + s * 2.9))
    return m.rotate((0, 0, angle)).translate((cx, cy, 0))


def drv2605():
    """Adafruit DRV2605L, parts up, sunk in the mid frame on its 4 pins."""
    dx, dy = DRV_AT
    return adafruit(dx, dy, 0, Z_MID1 - ADA_T, True, socket_x=10.03)


def tmag():
    """Adafruit TMAG5273, back up in its pocket under the plate, chip and sockets facing down."""
    x, y, a = tmag_at()
    return adafruit(x, y, a, Z_PLATE0 + TMAG_POCKET - ADA_T - 0.02, False)


def lra():
    """VG1040003D in its cup on the plate's floor, the flex tab towards +x."""
    lx, ly = LRA_AT
    z0 = Z_TOP - 1.5 + 0.02
    return cyl(LRA_D, z0, z0 + LRA_T, lx, ly, seg=48) + box(lx, lx + LRA_D / 2 + 3.9, ly - 2.85, ly + 2.85, z0, z0 + 0.63)


def battery():
    bx, by = BAT_AT
    return box(bx - BAT_L / 2, bx + BAT_L / 2, by - BAT_W / 2, by + BAT_W / 2, FLOOR + 0.1, FLOOR + 0.1 + BAT_T)


def usb_c():
    return box(-6, 6, 42.0, 47.6, 16.5, 20.5) + box(-4.4, 4.4, 47.59, 50.3, 17.1, 19.9)


def inserts():
    """M3 heat-set inserts, melted into the ends of the top ring's hanging bosses."""
    return union([cyl(4.6, Z_MID1 + 0.02, Z_MID1 + INSERT_L, CORNER * sx, CORNER * sy, seg=32)
                  for sx in (-1, 1) for sy in (-1, 1)])


def screws():
    """4 x M3 x 16 pan head from underneath: tray boss -> mid frame -> insert in the top ring. Feet over them."""
    h = TRAY_HEAD_SINK
    one = cyl(5.5, h - 2.0, h - 0.02, seg=32) + cyl(2.9, h - 0.03, h + 16.0, seg=24)
    return union([one.translate((CORNER * sx, CORNER * sy, 0)) for sx in (-1, 1) for sy in (-1, 1)])


def diode():
    """1N5819 on the pogo socket's + lead, lying on the floor near the front."""
    z = FLOOR + 1.4
    return (Manifold.cylinder(5.2, 1.35, 1.35, 24).rotate((0, 90, 0)).translate((2.0, -41.8, z))
            + Manifold.cylinder(0.8, 1.38, 1.38, 24).rotate((0, 90, 0)).translate((6.4, -41.8, z)))


def cables():
    """One mesh per cable, with a label anchor. Every strand's route, thickness and the check: wiring.py."""
    import wiring
    return wiring.merged(wiring.build()[0])


def feet():
    return union([cyl(FOOT_D, -FOOT_H, 0.0, FOOT_AT * sx, FOOT_AT * sy, seg=48)
                  for sx in (-1, 1) for sy in (-1, 1)])


# ── Output ──────────────────────────────────────────────────────────────────

COLOURS = {  # Shoko: white caps, slate 5425 C, aqua 2975 C
    "ring": "#f4f5f3", "base": "#62808f", "dock": "#dde5ed", "bezel": "#1c1f23",
    "pogo_pads": "#2a2c30", "pogo_pins": "#2a2c30", "dock_feet": "#2b2d31", "xiao": "#2f5d9e",
    "xiao_usb": "#c7cacd", "ptc": "#e3b23c", "knob_magnets": "#aeb4ba", "dock_magnets": "#aeb4ba",
    "header_plug": "#f4c542", "base_top": "#62808f", "dock_lid": "#c7d0d8", "dock_screws": "#8c9196",
    "dock_inserts": "#c9a64b", "inserts": "#c9a64b", "screws": "#8c9196", "diode": "#3a3a3a",
    "qwiic_1": "#2b2b2b", "qwiic_2": "#2b2b2b", "int_wire": "#f2f2f2", "lra_wires": "#c0392b", "sw_com": "#1b1b1b",
    "sw_no": "#8d99ae", "pogo_plus": "#d62828", "pogo_vbus": "#d62828", "pogo_gnd": "#1b1b1b", "bat_lead": "#d62828",
    "glass": "#08090b", "panel": "#15181c", "pcb": "#1b1e22", "pcb_parts": "#3b4650",
    "plate": "#62808f", "mid_frame": "#a9b4bc", "bearing": "#cfd3d7", "steel": "#7b8188",
    "magnets_n": "#c4575b", "magnets_s": "#4d7db5", "battery": "#c9d0d6", "switch": "#26272b",
    "ring_cap": "#f4f5f3", "grub": "#5d6166", "springs": "#b9c0c6", "keys": "#e8e2c8",
    "drv2605": "#1f2d3a", "lra": "#9aa1a8", "tmag": "#2d6cb5", "usb_c": "#d9dadc", "feet": "#2b2d31",
}

# Exploded view: how far each part moves up (mm)
EXPLODE = {
    "feet": -46, "screws": -26, "base": 0, "usb_c": 0, "pogo_pads": -10, "knob_magnets": -10, "steel": 20,
    "battery": 34, "diode": 34, "mid_frame": 60, "switch": 60, "drv2605": 60, "springs": 74, "inserts": 98,
    "plate": 88, "lra": 88, "tmag": 88, "grub": 100, "base_top": 112, "bearing": 146, "magnets_n": 158,
    "magnets_s": 158, "ring": 172, "keys": 186, "ring_cap": 196, "bezel": 214, "header_plug": 204,
    "pcb_parts": 234, "pcb": 234, "panel": 234, "glass": 234,
}


def tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts),
                           process=True)


def size(m):
    bb = m.bounding_box()
    return [round(float(bb[i + 3] - bb[i]), 1) for i in range(3)]


def press_info(parts):
    """The press, worked out (ESTIMATES: weigh the parts and measure a spring to know)."""
    pla = 1.24 * 0.7  # g/cm³ x how solid a print is (walls + infill), roughly
    w_g = sum(parts[n].volume() / 1000 * pla for n in ("ring", "ring_cap", "plate", "bezel")) \
        + 52 + 20 + MAG_N * 0.3 + 2.5  # 6810-ZZ, screen board, magnets, LRA + TMAG
    w = w_g * 0.00981
    f_sw = 0.6  # the switch's operating force
    rf = FLANGE_R
    length = Z_PLATE0 - (Z_MID1 - SPRING_CUP)  # installed spring length
    one = SPRING_K * (SPRING_FREE - length)  # preload per spring

    def force(n, r):  # press at radius r: the plate tips about the flange's far edge
        return round((n * one - w + f_sw) * rf / (rf + r), 1)

    return {
        "floating_part_g (ring, plate, bearing, screen…)": round(w_g),
        "installed_spring_length_mm": round(length, 1),
        f"preload_per_spring_N (ESTIMATED, {SPRING_G} g spring)": round(one, 2),
        "spring_cups": len(SPRINGS),
        "fewest_springs_that_hold_the_weight": math.ceil(w / one),
        "press_to_click_N by springs fitted (centre, dimple, ring edge)":
            {n: [force(n, 0), force(n, DIMPLE_AT), force(n, RING_OD / 2)]
             for n in range(math.ceil(w / one) + 1, len(SPRINGS) + 1)},
        "centre_travel_until_the_switch_bottoms_mm": PRESS_STOP,
        "click_after_mm (grub: in until it clicks, then back 1/2 turn)": 0.25,
        "ring_edge_drop_when_bottomed_mm (must be < RING_LIFT)":
            round(PRESS_STOP * (rf + RING_OD / 2) / rf, 2),
        "ring_lift_mm": RING_LIFT,
        "tmag_chip_to_magnets_mm": round(Z_RING0 - (Z_PLATE0 + TMAG_POCKET - ADA_T - 0.6), 1),
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    flat_dir, dock_dir = os.path.join(out, "assembly", "flat"), os.path.join(out, "assembly", "dock")
    os.makedirs(flat_dir, exist_ok=True)
    os.makedirs(dock_dir, exist_ok=True)

    parts = {"base": base(), "mid_frame": mid_frame(), "plate": plate(), "ring": ring(), "bezel": bezel(),
             **screen_parts(), "bearing": bearing(), "steel": steel(), "magnets_n": magnets(0),
             "magnets_s": magnets(1), "switch": switch(), "drv2605": drv2605(), "lra": lra(),
             "ring_cap": ring_cap(), "grub": grub(), "springs": springs(), "keys": keys(),
             "tmag": tmag(), "battery": battery(), "usb_c": usb_c(), "feet": feet(), "pogo_pads": pogo_pads(),
             "knob_magnets": knob_magnets(), "header_plug": header_plug(), "base_top": base_top(),
             "inserts": inserts(), "screws": screws(), "diode": diode()}
    M = dock_matrix()
    dock_parts = {"dock": dock(), "dock_feet": dock_feet(), "xiao": xiao(), "xiao_usb": xiao_usb(), "ptc": ptc(),
                  "pogo_pins": pogo_pins(), "dock_magnets": dock_magnets(), "dock_lid": dock_lid(),
                  "dock_screws": dock_screws(), "dock_inserts": dock_inserts()}
    for name, m in parts.items():
        tm(m).export(os.path.join(flat_dir, f"{name}.stl"))
        tm(m.transform(M)).export(os.path.join(dock_dir, f"{name}.stl"))
    for name, m in dock_parts.items():
        tm(m).export(os.path.join(dock_dir, f"{name}.stl"))
    st = dock_parts["dock"]
    wires = cables()
    M4 = np.vstack([M, [0, 0, 0, 1]])
    for name, m in wires.items():
        m.export(os.path.join(flat_dir, f"{name}.stl"))
        m.copy().apply_transform(M4).export(os.path.join(dock_dir, f"{name}.stl"))

    # ── print files, each in the way it prints (no supports anywhere) ──
    pdir = os.path.join(out, "print")
    os.makedirs(pdir, exist_ok=True)
    prints = {
        "knob-tray": parts["base"],
        "knob-top-ring": parts["base_top"].rotate((180, 0, 0)),          # its top face on the bed
        "knob-mid-frame": parts["mid_frame"],
        "knob-press-plate": parts["plate"],
        "knob-ring": parts["ring"].rotate((180, 0, 0)),     # upside down: the joint face on the bed, no supports
        "knob-ring-cap": parts["ring_cap"],                   # dimple up: iron the top
        "knob-bezel": parts["bezel"],
        **{f"knob-bezel-{k}": bezel(st) for k, st in (("A-ring", "ring"), ("B-standoffs", "standoffs"), ("C-cone", "cone"))},
        "dock": st,                                # standing, as it lives: the 45-degree slot is open at the top
        "dock-lid": dock_parts["dock_lid"],
        "knob-ring-keys": union([box(0, KEY_L, 0, KEY_W, 0, KEY_IN_BODY + KEY_IN_CAP - KEY_GAP).translate((0, 5.0 * i, 0))
                                 for i in range(4)]),  # 3 + a spare, flat on the bed
    }
    overhang = {}
    grow = 1 / (1 - HOLE_SCALE)  # the printer's shrink, measured (see hole())
    for name, m in prints.items():
        bb = m.bounding_box()
        m = m.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2])).scale((grow, grow, 1))
        mesh = tm(m)
        mesh.export(os.path.join(pdir, f"{name}.stl"))
        n = mesh.face_normals
        cz = mesh.triangles_center[:, 2]
        bad = (n[:, 2] < -0.72) & (cz > 0.4)  # facing down, steeper than about 45 degrees, not on the bed
        overhang[name] = {"size_mm": size(m), "steep_overhang_mm2": round(float(mesh.area_faces[bad].sum()), 1)}

    # Every pair of parts must not overlap (mm³; touching faces count as 0). Only overlaps are listed.
    names = list(parts)
    bbs = {n: parts[n].bounding_box() for n in names}

    def apart(p, q):
        return any(bbs[p][i + 3] < bbs[q][i] or bbs[q][i + 3] < bbs[p][i] for i in range(3))

    meant = {("base_top", "inserts"), ("inserts", "screws"), ("ring", "bearing")}  # melted in; screwed in; press fit
    checks = {}
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            if not apart(p, q) and (p, q) not in meant and (q, p) not in meant:
                v = round((parts[p] ^ parts[q]).volume(), 2)
                if v:
                    checks[f"{p} vs {q}"] = v
    for k in ("ring", "standoffs", "cone"):  # the bezel test round: each one against everything else
        bz = bezel(k)
        for q in names:
            v = round((bz ^ parts[q]).volume(), 2) if q != "bezel" else 0
            if v:
                checks[f"bezel-{k} vs {q}"] = v
    knob_all = union([parts[n].transform(M) for n in parts])
    for n, m in dock_parts.items():
        checks[f"{n} vs docked knob"] = round((m ^ knob_all).volume(), 2)
    for n in ("xiao", "xiao_usb", "ptc", "pogo_pins", "dock_magnets", "dock_lid", "dock_screws"):
        checks[f"dock vs {n}"] = round((st ^ dock_parts[n]).volume(), 2)
    for n in ("xiao", "ptc", "dock_screws", "dock_feet"):
        checks[f"dock_lid vs {n}"] = round((dock_parts["dock_lid"] ^ dock_parts[n]).volume(), 2)
    checks["xiao vs ptc"] = round((dock_parts["xiao"] ^ dock_parts["ptc"]).volume(), 2)
    # the pins must reach the knob's half: touching (0 overlap) but not 0.2 mm short
    pads_docked = parts["pogo_pads"].transform(M)
    checks["pogo pins reach the pads (must be > 0)"] = round(
        (dock_parts["pogo_pins"] ^ pads_docked.translate((0, 0.2 * math.sin(math.radians(DOCK_ANGLE)),
                                                           -0.2 * math.cos(math.radians(DOCK_ANGLE))))).volume(), 3)

    import wiring  # every strand, plug and joint against every part, at rest and pressed: wiring/report.json
    strands, conns = wiring.build()
    bad, tight = wiring.check(strands, conns, parts, dock_parts)
    wiring.write(out, strands, conns, bad, tight)
    checks["wires: collisions + tight spots (wiring/report.json)"] = len(bad) + len(tight)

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
        "press": press_info(parts),
        "docked": {"angle_deg": DOCK_ANGLE, "screen_centre_above_desk_mm": round(float(screen_c[2]), 1),
                   "tip_margin_mm (centre of mass in front of the slot's back edge, rough)":
                       round(float(back_end - com[1]), 1)},
        "volume_cm3": {n: round(parts[n].volume() / 1000, 1)
                       for n in ("base", "base_top", "ring", "ring_cap", "plate", "bezel", "mid_frame")}
        | {"dock": round(st.volume() / 1000, 1)},
        "print_files": overhang,
    }
    v = [0.0, math.cos(a), math.sin(a)]
    info["bbox"] = {n: [round(float(x), 2) for x in parts[n].bounding_box()] for n in parts}
    info["bbox_dock"] = {n: [round(float(x), 2) for x in m.bounding_box()] for n, m in dock_parts.items()}
    info["anchor"] = {}
    for n, m in wires.items():
        info["bbox"][n] = [round(float(x), 2) for x in np.concatenate(m.bounds)]
        info["anchor"][n] = m.metadata["anchor"]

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
    write_specs(out, list(parts), info, list(wires))
    print(json.dumps({k: v for k, v in info.items() if k not in ("decal", "bbox", "scene")}, indent=1))


# ── Render specs (tools in ../tools/render.js) ───────────────────────────


def write_specs(out, names, info, wire_names=()):
    a = "/out/assembly/"
    d = info["decal"]

    def decal(which, dz=0.0):
        x = {"image": "/ui/screen.png", "w": d["size"], "h": d["size"], "alphaTest": 0.5, **d[which]}
        if dz:
            x["offset"] = [0, 0, dz]
        return [x]

    flat = [{"file": a + f"flat/{n}.stl", "color": COLOURS[n]} for n in names]
    dock_names = ("dock", "dock_feet", "xiao", "xiao_usb", "ptc", "pogo_pins", "dock_magnets", "dock_lid", "dock_screws")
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
        "exploded": dict(common, size=[1900, 1700], cameraOut="/out", parts=exploded, decals=decal("flat", EXPLODE["glass"]),
                         shadow=170, views=[{"name": "exploded", "dir": [-0.85, -1.1, 0.5], "zoom": 1.0, "target": [44.0, -34.0, 112.0]}]),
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
            {"file": a + "dock/xiao.stl", "color": COLOURS["xiao"], "offset": [0, 0, -30]},
            {"file": a + "dock/xiao_usb.stl", "color": COLOURS["xiao_usb"], "offset": [0, 0, -30]},
            {"file": a + "dock/ptc.stl", "color": COLOURS["ptc"], "offset": [0, 0, -18]},
            {"file": a + "dock/pogo_pins.stl", "color": COLOURS["pogo_pins"], "offset": [0, -16, 16]},
            {"file": a + "dock/dock_magnets.stl", "color": COLOURS["dock_magnets"], "offset": [0, -28, 28]},
            {"file": a + "dock/dock_lid.stl", "color": COLOURS["dock_lid"], "offset": [0, 0, -46]},
            {"file": a + "dock/dock_screws.stl", "color": COLOURS["dock_screws"], "offset": [0, 0, -58]},
            {"file": a + "dock/dock_feet.stl", "color": COLOURS["dock_feet"], "offset": [0, 0, -70]}],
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
    # ── the electronics on their own, in place, with a ghost of the tray ──
    elec = ("pcb", "pcb_parts", "panel", "header_plug", "tmag", "drv2605", "lra", "switch", "battery",
            "pogo_pads", "diode", "usb_c")
    see_through = {"pcb": 0.3, "pcb_parts": 0.3, "panel": 0.25}   # the board is see-through: what's under it shows
    E = [dict({"file": a + f"flat/{n}.stl", "color": COLOURS[n]}, **({"opacity": see_through[n]} if n in see_through else {}))
         for n in elec] + [{"file": a + f"flat/{n}.stl", "color": COLOURS[n]} for n in wire_names]
    specs["electronics"] = dict(common, size=[1700, 1300], cameraOut="/out", shadow=90, parts=E + [
        {"file": a + "flat/base.stl", "color": "#9fb3bf", "opacity": 0.16}], views=[
        {"name": "electronics", "dir": [-0.55, -1.0, 0.85], "zoom": 0.78, "ground": False}])
    specs["electronics-top"] = dict(common, size=[1500, 1400], cameraOut="/out", shadow=90, parts=E, views=[
        {"name": "electronics-top", "dir": [0.0, -0.08, 1.0], "zoom": 0.72, "ground": False}])

    # ── how to put it together: one picture per step; the parts that go in now hover where they come from ──
    def P(n, off=(0, 0, 0), where="flat", colour=None, opacity=None):
        d_ = {"file": a + f"{where}/{n}.stl", "color": colour or COLOURS[n], "offset": [float(v) for v in off]}
        if opacity is not None:
            d_["opacity"] = opacity
        return d_

    TRAY = ["base", "pogo_pads", "knob_magnets"]
    INSIDE = ["battery", "usb_c", "diode", "pogo_plus", "pogo_vbus", "pogo_gnd", "steel"]
    FRAME = ["mid_frame", "switch", "drv2605", "sw_com", "sw_no"]
    PLATE = ["springs", "plate", "tmag", "lra", "grub"]
    WIRES_UP = ["qwiic_1", "qwiic_2", "int_wire", "lra_wires", "bat_lead"]
    TOP = ["base_top", "inserts"]
    RING = ["ring", "bearing", "magnets_n", "magnets_s", "keys", "ring_cap"]
    SCREEN = ["glass", "panel", "pcb", "pcb_parts"]
    above = {"dir": [-0.62, -1.0, 0.85], "zoom": 0.9}
    below = {"dir": [0.35, -0.6, -1.0], "zoom": 0.85, "ground": False}
    BASE_DONE = TRAY + INSIDE + FRAME + PLATE + WIRES_UP + TOP
    DONE = BASE_DONE + ["screws", "feet"]
    steps = [
        # 1 the tray from below: magnets + the flat pogo half
        ("steg-01", [P("base"), P("pogo_pads", (0, 0, -16)), P("knob_magnets", (0, 0, -16))], below),
        # 2 inside the tray: battery, diode + charging wires, steel balls in their box, (USB-C)
        ("steg-02", [P(n) for n in TRAY] + [P("battery", (0, 0, 34)), P("diode", (0, 0, 24)),
                                            P("pogo_plus", (0, 0, 24)), P("pogo_vbus", (0, 0, 24)),
                                            P("pogo_gnd", (0, 0, 24)), P("steel", (0, 0, 28)),
                                            P("usb_c", (0, 16, 0))], above),
        # 3 the mid frame: the switch on its pedestal, the DRV on its 4 pins
        ("steg-03", [P("mid_frame"), P("switch", (0, 0, 16)), P("drv2605", (0, 0, 16))],
         {"dir": [-0.55, -1.0, 1.1], "zoom": 0.85}),
        # 4 the frame into the tray, over the spring pillars
        ("steg-04", [P(n) for n in TRAY + INSIDE] + [P(n, (0, 0, 34)) for n in FRAME], above),
        # 5 under the press plate: the TMAG on its 4 pins
        ("steg-05", [P("plate"), P("tmag", (0, 0, -14))],
         {"dir": [0.45, -0.75, -1.0], "zoom": 0.8, "ground": False}),
        # 6 springs in the cups, the plate on them; LRA in its cup, grub screw in the bridge, wires
        ("steg-06", [P(n) for n in TRAY + INSIDE + FRAME] + [P("springs", (0, 0, 16))] +
         [P(n, (0, 0, 34)) for n in ("plate", "tmag")] + [P("lra", (0, 0, 52)), P("grub", (0, 0, 58))] +
         [P(n) for n in WIRES_UP], above),
        # 7 the top ring from below: melt the 4 inserts into its corner bosses
        ("steg-07", [P("base_top"), P("inserts", (0, 0, -14))],
         {"dir": [0.4, -0.7, -1.0], "zoom": 0.8, "ground": False}),
        # 8 the top ring on
        ("steg-08", [P(n) for n in TRAY + INSIDE + FRAME + PLATE + WIRES_UP] + [P(n, (0, 0, 22)) for n in TOP], above),
        # 9 screws from underneath, feet over them
        ("steg-09", [P(n) for n in BASE_DONE] + [P("screws", (0, 0, -20)), P("feet", (0, 0, -40))], below),
        # 10 the ring body from below: bearing, 24 magnets
        ("steg-10", [P("ring"), P("bearing", (0, 0, -18)), P("magnets_n", (0, 0, -9)), P("magnets_s", (0, 0, -9))],
         {"dir": [0.35, -0.65, -1.0], "zoom": 0.85, "ground": False}),
        # 11 the top onto the body: 3 keys in the pockets, glue
        ("steg-11", [P("ring"), P("bearing"), P("magnets_n"), P("magnets_s"), P("keys"),
                     P("ring_cap", (0, 0, 20))], above),
        # 12 the ring onto the post
        ("steg-12", [P(n) for n in DONE] + [P(n, (0, 0, 30)) for n in RING], above),
        # 13 the bezel onto the post (glue); set the click with the grub screw
        ("steg-13", [P(n) for n in DONE + RING] + [P("bezel", (0, 0, 22))], above),
        # 14 plug, screen
        ("steg-14", [P(n) for n in DONE + RING + ["bezel"]] +
         [P("header_plug", (0, 0, 22))] + [P(n, (0, 0, 44)) for n in SCREEN], above),
    ]
    for name, parts_, view in steps:
        specs[name] = dict(common, size=[1400, 1100], shadow=150, parts=parts_, views=[dict(view, name=name)])
    specs["steg-14"]["decals"] = decal("flat", 44.0)
    # the dock, from below: inserts, XIAO, polyfuse; then the lid, its screws and the feet; then the face
    dock_below = {"dir": [0.5, 0.7, -1.0], "zoom": 0.95, "ground": False}
    specs["dock-steg-01"] = dict(common, size=[1400, 1100], shadow=150, parts=[
        P("dock", where="dock"), P("dock_inserts", (0, 0, -8), "dock"), P("xiao", (0, 0, -20), "dock"),
        P("xiao_usb", (0, 0, -20), "dock"), P("ptc", (0, 0, -14), "dock")],
        views=[dict(dock_below, name="dock-steg-01")])
    specs["dock-steg-02"] = dict(common, size=[1400, 1100], shadow=150, parts=[
        P(n, where="dock") for n in ("dock", "dock_inserts", "xiao", "xiao_usb", "ptc")] + [
        P("dock_lid", (0, 0, -14), "dock"), P("dock_screws", (0, 0, -26), "dock"), P("dock_feet", (0, 0, -36), "dock")],
        views=[dict(dock_below, name="dock-steg-02")])
    nrm = [0.0, -math.sin(math.radians(DOCK_ANGLE)), math.cos(math.radians(DOCK_ANGLE))]
    specs["dock-steg-03"] = dict(common, size=[1400, 1100], shadow=150, parts=[
        P(n, where="dock") for n in ("dock", "xiao", "xiao_usb", "ptc", "dock_lid", "dock_screws", "dock_feet")] + [
        P("pogo_pins", [14 * v for v in nrm], "dock"), P("dock_magnets", [14 * v for v in nrm], "dock")],
        views=[{"name": "dock-steg-03", "dir": [-0.75, -1.0, 0.9], "zoom": 0.95}])

    for name, s in specs.items():
        with open(os.path.join(out, f"spec-{name}.json"), "w") as f:
            json.dump(s, f)


if __name__ == "__main__":
    main()
