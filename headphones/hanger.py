#!/usr/bin/env python3
"""
Headphone hanger under the desk, v4 ("the box"): model, print files, checks and render specs.

A closed box screwed under the desk. The arm turns UNDER it, on the rotor's tube: nothing that moves passes
through an opening in the case, and nothing in the case floats. Inside: a 28BYJ-48 (shaft up), a 52-tooth
gear on a rotor that runs on two 608 bearings on a fixed M8 bolt, the XIAO ESP32-C3, the driver board, an A3144
that finds "parked" (a magnet in the gear), and a TTP223 touch sensor behind the bottom: touch the ring on the
bottom's front right corner to swing the arm out or in.

    shell   grey   top plate (against the desk) + walls: the M8 nut, the motor's 2 posts, the Hall sensor;
                   2 wood screws through the top plate hold it to the desk
    cover   grey   the bottom: a lip locates it inside the walls, 4 wood screws through its corners and the
                   shell's corner tubes into the desk; the boards and the touch sensor sit on it
    rotor   white  gear + tube with both bearing seats (one print: they are coaxial); 3 heat-set inserts below
    arm     white  hub + tapered arm + saddle; 3 M3 into the rotor's inserts (swap it without opening the box)
    pinion  white  16 teeth on the motor's shaft (3.25:1 as before: the firmware's steps per degree are unchanged)
    spacer  white  between the bearings' inner races

v3 -> v4 (owner, 2026-12-09: "the arm may drag against the bottom", "things have play inside", "more
conventional, more premium, better encapsulated"):
  - the floating pan (the whole underside as a button, hung on 3 screws with designed play) is gone: the cover
    is fixed and located by a lip; the button is a touch sensor behind it (nothing moves, nothing rattles)
  - one thin 6810 on a printed ledge and crush ribs -> two 608s 18 mm apart, clamped on an M8 bolt
  - the arm swung through a slot at the gear's level, 2.8 mm over the moving pan; now it turns 1.5 mm under a
    fixed, closed bottom, on its own hub
  - the motor is located by 2 spigots in its ear holes: a fixed mesh, no slots
  Cost: 47 mm below the desk (v3: 35).

Coordinates: hub axis = z, z = 0 at the desk's underside (everything hangs below it), -y = towards you (the front
edge), x to the right. Arm angles in degrees from +x, seen from above.

Run:  python3 hanger.py OUTDIR     (needs the knob's helpers at /knob, see build.sh)
"""
import json
import math
import os
import sys

import numpy as np
from manifold3d import CrossSection, Manifold

sys.path.insert(0, "/knob")
from knob import HOLE_ADD, HOLE_SCALE, annulus, box, ccw, cyl, hole, rr_outline, size, tm, union  # noqa: E402

SEG = 160

# ── Parameters (change, rerun build.sh, look at report.json and the renders) ─────────────────────────────
# Where it goes: the owner's desk 1600 x 800, sits in the middle; the hub 430 right of the middle, 60-100 in from
# the front edge (owner, 2026-12-10). Modelled at 100, the far end: the band then clears the edge by 25 when out.
DESK_W, DESK_D, DESK_T = 1600.0, 800.0, 25.0
HUB_IN = 100.0
PIVOT = (430.0, -DESK_D / 2 + HUB_IN)
ARM_OUT, ARM_PARK = -90.0, 20.0  # out = straight towards you; parked = 110° round, towards the right side
# Momentum 4, measured by the owner: band 33 wide, 19 thick; 110 front to back (the cups). Inner radius assumed.
BAND_W, BAND_T, BAND_IN_R, PHONES_DEPTH = 33.0, 19.0, 79.0, 110.0
EDGE_FREE = 25.0  # the band's inner edge past the desk's edge when out (owner: 2-3 cm)
ARM_R = HUB_IN + EDGE_FREE + BAND_W / 2  # hub axis to the middle of the saddle
STOP_EXTRA = 4.0  # the swing check goes this far past out and parked

# The box
TOP_T = 3.5  # top plate, against the desk
WALL = 2.5
CLEAR = 1.5  # anything that turns, to anything that doesn't
CORNER_R = 16.0
COVER_T = 2.5
REVEAL = 0.4  # the cover is this much smaller all round than the shell: a shadow line at the seam
LIP_H, LIP_W, LIP_PLAY = 1.6, 1.4, 0.2  # the cover's lip inside the walls: it locates it (no sideways play)
TUBE_D = 9.0  # corner tubes for the cover's wood screws
WOOD_D, WOOD_HEAD, WOOD_L = 4.6, 8.6, 50.0  # 4 mm countersunk wood screws: hole, head; the corner ones 4 x 50
ARM_GAP = 1.5  # the arm's top to the cover's bottom
ARM_T = 9.0

# Gears: module 1.5 (fine for a 0.6 nozzle), 52 / 16 as v1-v3
MODULE, Z_RING, Z_PIN = 1.5, 52, 16
GEAR_THIN, CD_EXTRA = 0.12, 0.15  # backlash: each tooth thinner at the pitch circle; centre distance on top
GEAR_W = 5.8
MOTOR_AT = 180.0  # the pinion's direction from the hub: left (the arm only ever points front and right)

# 28BYJ-48 (Electrokit 41014801 drawing), shaft UP: can Ø28 x 19 hangs under its face, shaft 8 off the can's
# centre, ears 35 apart (Ø4.2), shaft Ø5 with 3.0 flats on its last 6 mm, 10 from the face, boss Ø9 x 1.5.
# The can points in, under the gear (only its face and the pinion are at the gear's height).
CAN_D, CAN_H, SHAFT_OFF, EAR_SPAN, SHAFT_L = 28.0, 19.0, 8.0, 35.0, 10.0
STEPS_REV = 4076  # half-steps per output turn (gearbox 63.68:1)

# Two 608 (8 x 22 x 7) on a fixed M8 x 35 hex bolt: its head under the lower bearing, its nut in the top plate's
# desk face. Bolt tight = inner races, spacer, collar, plate one solid stack; the rotor turns on the outer races.
B_ID, B_OD, B_W, B_IN_LAND = 8.0, 22.0, 7.0, 12.0
BOLT_L, BOLT_TIP = 35.0, -1.0  # the bolt's tip ends 1 mm under the desk, inside the nut
NUT_AF, NUT_H, HEAD_AF, HEAD_H, WASHER_D, WASHER_T = 13.0, 6.5, 13.0, 5.3, 16.0, 1.6
BOSS_D, BOSS_FLOOR, COLLAR_D, COLLAR_H = 20.0, 1.5, 11.5, 0.7  # the collar presses the upper inner race only
ROTOR_OD = 38.0
INSERT_D, INSERT_L, INSERT_R = 4.0, 5.5, 15.0  # M3 heat-set inserts in the rotor's lower end
ARM_SCREWS = (90.0, 200.0, 320.0)  # not evenly spaced: the arm goes on one way only (the magnet is in the rotor)
REG = 1.5  # the rotor's end sits this deep in the arm's hub (centres it)

# Saddle: the band lies across the arm's end, between two lips
SAD_R = 80.0  # convex top, follows the band
SAD_W, SAD_L = 28.0, BAND_W + 5.0  # across the arm / between the lips (owner: no more than 40)
LIP_IN, LIP_OUT, LIP_T = 5.0, 4.0, 3.5  # lip heights above the apex; thickness
FELT_T = 1.0
HUB_R = 25.0  # the arm's hub; the arm tapers from it to the saddle

# Hall + magnet: Ø5 x 2 in the gear's top face; an A3144 in the top plate looks down at it when parked
MAG_D, MAG_T, MAG_R = 5.0, 2.0, 30.0
HALL_HEAD = (4.1, 3.0, 1.55)  # A3144 (SIP-3 "UA"): face 4.1 x 3.0, 1.55 thick

# On the cover (z: its top face)
XIAO_XY, XIAO_PED = (19.0, 29.5), 2.0  # USB-C points back (+y) through a notch in the back wall
XIAO_W, XIAO_L, XIAO_T = 17.8, 21.0, 1.2
ULN_AT, ULN_SIZE = (-37.5, -27.5), (29.0, 21.0)  # Electrokit 41014801's board, long side along x, JST at -x
TTP_AT, TTP_SIZE = (30.0, -18.0), (14.0, 14.0)  # Electrokit TTP223B 41016201 (14 x 14 x 2.8), pad side down: 1.5 of cover under it
TOUCH_R = 12.0  # the ring on the bottom face you feel for
ANT_AT, ANT_SIZE = (0.0, -33.5), (32.0, 10.0)  # the XIAO's flat antenna, in a bay
SHELL_SCREWS = ((-35.0, 30.0), (-35.0, -30.0))  # 4 x 20 wood screws through the top plate, from inside

COLOURS = {
    "shell": "#d4d5d1", "cover": "#d9dad6", "rotor": "#eceeea", "arm": "#f4f5f3", "pinion": "#e4e6e2",
    "spacer": "#e4e6e2", "bearings": "#cfd3d7", "seals": "#1f2124", "bolt": "#8c9196", "nut": "#8c9196", "washer": "#9aa0a6",
    "motor": "#c3c8cd", "motor_cover": "#3b6fb6", "magnet": "#aeb4ba", "felt": "#4a4d52",
    "xiao": "#20262c", "xiao_parts": "#c7cacd", "uln": "#2f6b3a", "uln_parts": "#22252a", "hall": "#26272b",
    "ttp": "#b3262d", "ttp_parts": "#22252a", "antenna": "#c58b2a", "screws": "#8c9196", "arm_screws": "#8c9196",
    "inserts": "#b08d3c", "wood_screws": "#b0956a", "shell_screws": "#b0956a", "phones": "#2b2d31",
    "desk": "#e6ddd0", "legs": "#c9ced3", "monitor": "#2a2d31", "kb": "#f1f2f0", "knob": "#9aa3a8",
}

# ── derived ──────────────────────────────────────────────────────────────────────────────────────────────
RING_PD, PIN_PD = Z_RING * MODULE, Z_PIN * MODULE
TIP_R, PIN_TIP = RING_PD / 2 + MODULE, PIN_PD / 2 + MODULE
CD = (RING_PD + PIN_PD) / 2 + CD_EXTRA
U = np.array([math.cos(math.radians(MOTOR_AT)), math.sin(math.radians(MOTOR_AT))])
T = np.array([-U[1], U[0]])
SHAFT_XY = CD * U
CAN_XY = SHAFT_XY - SHAFT_OFF * U
EARS = [CAN_XY + s * EAR_SPAN / 2 * T for s in (-1, 1)]
STEPS_PER_DEG = STEPS_REV * Z_RING / Z_PIN / 360.0

Z_G1 = -TOP_T - 0.7  # gear's top
Z_G0 = Z_G1 - GEAR_W
Z_SHT = Z_G1 + 0.2  # the motor's shaft tip
Z_MF = Z_SHT - SHAFT_L  # its face (ears, shaft side)
Z_EAR1 = Z_MF + 0.8
Z_CAN0 = Z_MF - CAN_H
Z_CV1 = Z_CAN0 - 0.6  # cover's top
Z_CV0 = Z_CV1 - COVER_T  # its bottom
Z_A1 = Z_CV0 - ARM_GAP  # arm's top
Z_A0 = Z_A1 - ARM_T  # the bottom of it all
Z_TE = Z_A1 - REG  # rotor's lower end
Z_NUT0 = -(NUT_H + 0.3)
Z_BOSS = Z_NUT0 - BOSS_FLOOR
Z_B1T = Z_BOSS - COLLAR_H
Z_B1B = Z_B1T - B_W
Z_HEAD = BOLT_TIP - BOLT_L  # the bolt head's face (on the washer)
Z_HEADB = Z_HEAD - HEAD_H
Z_B2B = Z_HEAD + WASHER_T
Z_B2T = Z_B2B + B_W
X1 = TIP_R + CLEAR + WALL  # box: right, front and back sides
X0 = -(CD + PIN_TIP + CLEAR + WALL)  # left side
BW, BH, BCX = X1 - X0, 2 * X1, (X0 + X1) / 2
HALL_XY = (MAG_R * math.cos(math.radians(ARM_PARK)), MAG_R * math.sin(math.radians(ARM_PARK)))
assert Z_B2T < Z_B1B - 4 and Z_TE < Z_B2B - 1 and Z_HEADB > Z_A0 + 2, "the bearing stack doesn't fit"


# ── helpers ──────────────────────────────────────────────────────────────────────────────────────────────
def at_deg(r, deg):
    return np.array([r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))])


def obox(cx, cy, along, half_a, half_b, z0, z1):
    """A box centred at (cx, cy), its first axis along `along` (degrees)."""
    return box(-half_a, half_a, -half_b, half_b, z0, z1).rotate((0, 0, along)).translate((cx, cy, 0))


def cone(d0, d1, z0, z1, x=0.0, y=0.0):
    return Manifold.cylinder(z1 - z0, d0 / 2, d1 / 2, 48).translate((x, y, z0))


def hexagon(af, z0, z1, x=0.0, y=0.0):
    r = af / math.sqrt(3)
    return Manifold.cylinder(z1 - z0, r, r, 6).translate((x, y, z0))


def xcyl(r, x0, x1, zc):
    """A cylinder along x (the saddle's curve)."""
    return Manifold.cylinder(x1 - x0, r, r, 2 * SEG).rotate((0, 90, 0)).translate((x0, 0, zc))


def prism(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


def box_outline(inset=0.0):
    return CrossSection([ccw(rr_outline(BW - 2 * inset, BH - 2 * inset, CORNER_R - inset, 32))]).translate((BCX, 0))


def corners():
    """The 4 corner tubes: on each corner's diagonal, touching the wall's inside."""
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = np.array([BCX + sx * (BW / 2 - CORNER_R), sy * (BH / 2 - CORNER_R)])
            out.append(c + (CORNER_R - WALL - TUBE_D / 2) * np.array([sx, sy]) / math.sqrt(2))
    return out


def gear(z, m=MODULE, thin=GEAR_THIN, steps=7):
    """Involute spur gear, 20° pressure angle, as one outline; each tooth `thin` mm thinner (backlash)."""
    pa = math.radians(20.0)
    rp = z * m / 2
    ra, rf, rb = rp + m, rp - 1.25 * m, rp * math.cos(pa)

    def inv(a):
        return math.tan(a) - a

    half = math.pi / (2 * z) - thin / 2 / rp

    def th(r):  # angle from the tooth's centre line to its flank
        return half + inv(pa) - (inv(math.acos(rb / r)) if r > rb else 0.0)

    r0 = max(rf, rb)
    radii = ([rf] if rf < r0 - 1e-6 else []) + [r0 + (ra - r0) * k / steps for k in range(steps + 1)]
    pts = []
    for i in range(z):
        c = 2 * math.pi * i / z
        for r, a in [(r, c - th(r)) for r in radii] + [(r, c + th(r)) for r in reversed(radii)]:
            pts.append((r * math.cos(a), r * math.sin(a)))
    return CrossSection([ccw(pts)])


def pinion_phase(arm_deg):
    """The pinion's own rotation (deg) that meshes with the gear when the arm points at arm_deg."""
    return MOTOR_AT + 180.0 - 180.0 / Z_PIN - (arm_deg - MOTOR_AT) * Z_RING / Z_PIN


# ── printed parts ────────────────────────────────────────────────────────────────────────────────────────
def shell():
    """Top plate + walls down to the cover. Printed desk face on the bed: everything grows up from it."""
    out, inn = box_outline(0.0), box_outline(WALL)
    m = Manifold.batch_hull([prism(box_outline(0.5), -0.01, 0.0), prism(out, -0.51, -0.5)])  # 0.5 chamfer at the desk
    m += prism(out, Z_CV1, -0.5) - prism(inn, Z_CV1 - 1, -TOP_T)
    for c in corners():
        m += cyl(TUBE_D, Z_CV1, -TOP_T + 0.01, *c, seg=40)
        m -= cyl(WOOD_D, Z_CV1 - 1, 1, *c, seg=32)
    # the bolt: its nut in a hex pocket in the desk face, a boss under it, a collar on the upper inner race
    m += cyl(BOSS_D, Z_BOSS, -TOP_T + 0.01, seg=64) + cyl(COLLAR_D, Z_B1T, Z_BOSS + 0.01, seg=48)
    m -= cyl(8.5, Z_B1T - 1, 1, seg=32) + hexagon(NUT_AF + 0.3, Z_NUT0, 1)
    # motor: 2 posts down to its ears; a spigot in each ear hole locates it (fixed mesh); M3 self-taps up
    for e in EARS:
        m += cyl(8.0, Z_EAR1, -TOP_T + 0.01, *e, seg=40) + cyl(4.0, Z_MF + 0.1, Z_EAR1 + 0.01, *e, seg=32)
        m -= cyl(2.6, Z_MF - 1, Z_MF + 10.5, *e, seg=24)
    # Hall sensor: face down, flush with the plate's underside; its legs in a groove out past the gear
    hx, hy = HALL_XY
    m -= obox(hx, hy, ARM_PARK + 90, HALL_HEAD[0] / 2 + 0.15, HALL_HEAD[1] / 2 + 0.15, -TOP_T - 1,
              -TOP_T + HALL_HEAD[2] + 0.1)
    gx, gy = at_deg((MAG_R + 44.0) / 2, ARM_PARK)
    m -= obox(gx, gy, ARM_PARK, (44.0 - MAG_R) / 2, 1.5, -TOP_T - 1, -TOP_T + 1.2)
    # 2 wood screws into the desk, heads countersunk on the inside
    for p in SHELL_SCREWS:
        m -= cyl(WOOD_D, -TOP_T - 1, 1, *p, seg=32)
        m -= cone(WOOD_HEAD + 0.4, WOOD_D, -TOP_T - 0.01, -TOP_T + (WOOD_HEAD + 0.4 - WOOD_D) / 2, *p)
    # the XIAO's USB-C: a notch in the back wall, open at the bottom (the cover comes off with the cable in)
    m -= box(XIAO_XY[0] - 6.75, XIAO_XY[0] + 6.75, X1 - WALL - 1, X1 + 1, Z_CV1 - 1, Z_CV1 + 9.0)
    return m


def cover():
    """The bottom, printed face down. A lip inside the walls locates it; 4 wood screws through its corners and
    the shell's tubes into the desk; the boards sit in cradles on it; the touch sensor's pad lies on its floor."""
    ch = 0.8
    m = Manifold.batch_hull([prism(box_outline(REVEAL + ch), Z_CV0, Z_CV0 + 0.01),
                             prism(box_outline(REVEAL), Z_CV0 + ch, Z_CV0 + ch + 0.01)])
    m += prism(box_outline(REVEAL), Z_CV0 + ch, Z_CV1)
    li = WALL + LIP_PLAY
    lip = prism(box_outline(li), Z_CV1 - 0.01, Z_CV1 + LIP_H) - prism(box_outline(li + LIP_W), Z_CV1 - 1, Z_CV1 + 3)
    for c in corners():
        lip -= cyl(TUBE_D + 2 * LIP_PLAY, Z_CV1 - 1, Z_CV1 + 3, *c, seg=40)
    lip -= box(XIAO_XY[0] - 7.0, XIAO_XY[0] + 7.0, 0, X1 + 1, Z_CV1 - 1, Z_CV1 + 3)
    m += lip
    m -= cyl(ROTOR_OD + 2 * CLEAR, Z_CV0 - 1, Z_CV1 + 1)
    for c in corners():
        m -= cyl(WOOD_D, Z_CV0 - 1, Z_CV1 + 1, *c, seg=32)
        m -= cone(WOOD_HEAD + 0.4, WOOD_D, Z_CV0 - 0.01, Z_CV0 + (WOOD_HEAD + 0.4 - WOOD_D) / 2, *c)
    # touch: a pocket for the module (1.5 of cover left under its pad), a rim round it, a ring under it to feel for
    tx, ty = TTP_AT
    tw, th = TTP_SIZE[0] / 2, TTP_SIZE[1] / 2
    m += box(tx - tw - 1.4, tx + tw + 1.4, ty - th - 1.4, ty + th + 1.4, Z_CV1 - 0.01, Z_CV1 + 2.0) - \
        box(tx - tw - 0.2, tx + tw + 0.2, ty - th - 0.2, ty + th + 0.2, Z_CV1 - 1, Z_CV1 + 3)
    m -= box(tx - tw - 0.2, tx + tw + 0.2, ty - th - 0.2, ty + th + 0.2, Z_CV1 - 1.0, Z_CV1 + 1)
    m -= annulus(TOUCH_R - 0.4, TOUCH_R + 0.4, Z_CV0 - 1, Z_CV0 + 0.5).translate((tx, ty, 0))
    # XIAO: 2 rails under it, side walls, an end stop (the USB end goes to the notch)
    xx, xy = XIAO_XY
    xw, xl = XIAO_W / 2, XIAO_L / 2
    zx = Z_CV1 + XIAO_PED
    for s in (-1, 1):
        m += box(xx + s * (xw - 1.6) - 1.0, xx + s * (xw - 1.6) + 1.0, xy - xl, xy + xl, Z_CV1 - 0.01, zx)
        m += box(*sorted((xx + s * (xw + 0.3), xx + s * (xw + 1.8))), xy - xl, xy + xl - 3, Z_CV1 - 0.01,
                 zx + XIAO_T + 1.0)
    m += box(xx - 6, xx + 6, xy - xl - 2.0, xy - xl - 0.3, Z_CV1 - 0.01, zx + XIAO_T + 1.5)
    # driver board: rails along its long sides, a stop at its +x end (on 1 mm foam tape)
    ux, uy = ULN_AT
    uw, uh = ULN_SIZE[0] / 2, ULN_SIZE[1] / 2
    for s in (-1, 1):
        m += box(ux - uw, ux + uw, *sorted((uy + s * (uh + 0.3), uy + s * (uh + 1.8))), Z_CV1 - 0.01, Z_CV1 + 4.0)
    m += box(ux + uw + 0.3, ux + uw + 1.8, uy - uh - 0.3, uy + uh + 0.3, Z_CV1 - 0.01, Z_CV1 + 4.0)
    # antenna: a walled bay
    ax, ay = ANT_AT
    aw, ah = ANT_SIZE[0] / 2, ANT_SIZE[1] / 2
    m += box(ax - aw - 1.0, ax + aw + 1.0, ay - ah - 1.0, ay + ah + 1.0, Z_CV1 - 0.01, Z_CV1 + 2.0) - \
        box(ax - aw - 0.2, ax + aw + 0.2, ay - ah - 0.2, ay + ah + 0.2, Z_CV1, Z_CV1 + 3)
    return m


def rotor_local():
    """Gear + tube, the arm's direction along +x. Both bearing seats in this one print. Printed upside down:
    the gear's top face on the bed."""
    m = prism(gear(Z_RING), Z_G0, Z_G1) + cyl(ROTOR_OD, Z_TE, Z_G1)
    seat = hole(B_OD, -0.15)  # 22.0 modelled: prints ~0.15 tight, a press fit (the knob's 6810 seat rule)
    m -= cyl(BOSS_D + 4.0, Z_B1T, Z_G1 + 1)  # round the nut's boss
    m -= cyl(seat, Z_B1B, Z_B1T + 0.01)  # upper bearing, pressed in from the top
    m -= cone(15.0, seat, Z_B1B - (seat - 15.0) / 2, Z_B1B + 0.01)  # 45°: prints without support
    m -= cyl(15.0, Z_B2T - 0.01, Z_B1B - 3.0)  # between the bearings: the spacer goes through
    m -= cyl(seat, Z_TE - 1, Z_B2T)  # lower bearing, pressed in from below; under it the washer and the bolt's head
    for a in ARM_SCREWS:
        m -= cyl(INSERT_D, Z_TE - 1, Z_TE + INSERT_L, *at_deg(INSERT_R, a), seg=32)
    m -= cyl(hole(MAG_D, 0.1), Z_G1 - MAG_T - 0.2, Z_G1 + 1, MAG_R, 0, seg=32)
    return m


def arm_plan(g=0.0):
    x0, x1 = ARM_R - SAD_L / 2 - LIP_T, ARM_R + SAD_L / 2 + LIP_T
    return CrossSection.batch_hull([CrossSection.circle(HUB_R - g, 2 * SEG),
                                    CrossSection.square((x1 - x0 - 2 * g, SAD_W - 2 * g), True).translate(((x0 + x1) / 2, 0))])


def arm_local():
    """Hub + arm tapering to the saddle, edges chamfered 0.8; along +x. Printed bottom down (the lips stand up)."""
    ch = 0.8
    m = Manifold.batch_hull([prism(arm_plan(ch), Z_A0, Z_A0 + 0.01), prism(arm_plan(0), Z_A0 + ch, Z_A1 - ch),
                             prism(arm_plan(ch), Z_A1 - 0.01, Z_A1)])
    x_in = ARM_R - SAD_L / 2
    x0, x1 = x_in - LIP_T, ARM_R + SAD_L / 2 + LIP_T
    zc = Z_A1 - SAD_R
    m -= box(x_in, x1 - LIP_T, -SAD_W, SAD_W, Z_A0 - 1, Z_A1 + 1) - xcyl(SAD_R, x0 - 1, x1 + 1, zc)  # the band's bed
    plan = box(x0, x1, -SAD_W / 2, SAD_W / 2, Z_A0, Z_A1 + LIP_IN + 1)
    m += (plan ^ box(x0, x_in, -SAD_W, SAD_W, Z_A0, 0)) ^ xcyl(SAD_R + LIP_IN, x0 - 1, x1 + 1, zc)
    m += (plan ^ box(x1 - LIP_T, x1, -SAD_W, SAD_W, Z_A0, 0)) ^ xcyl(SAD_R + LIP_OUT, x0 - 1, x1 + 1, zc)
    m -= cyl(ROTOR_OD + 0.3 + HOLE_ADD, Z_TE, Z_A1 + 1)  # the rotor's end sits in this
    m -= cyl(HEAD_AF / math.cos(math.radians(30)) + 2.5, Z_HEADB - 0.7, Z_TE + 0.01)  # round the bolt's head (it stays still)
    for a in ARM_SCREWS:
        x, y = at_deg(INSERT_R, a)
        m -= cyl(3.4, Z_A0 - 1, Z_TE + 1, x, y, seg=24) + cone(6.6, 3.4, Z_A0 - 0.01, Z_A0 + 1.6, x, y)
    return m


def pinion_local():
    """16 teeth on the motor's shaft flats; double-D bore, snug (push on, a drop of CA)."""
    g = prism(gear(Z_PIN), Z_G0, Z_G1)
    bore = cyl(hole(5.0, 0.0), Z_G0 - 1, Z_G1 + 1, seg=48) ^ box(-5, 5, -(3.0 + HOLE_ADD) / 2, (3.0 + HOLE_ADD) / 2,
                                                                Z_G0 - 1, Z_G1 + 1)
    return g - bore


def spacer():
    return annulus(B_ID / 2 + 0.2, B_IN_LAND / 2 - 0.25, Z_B2T, Z_B1B)


# ── bought parts (stand-ins) ─────────────────────────────────────────────────────────────────────────────
def bearings(tops=(Z_B1T, Z_B2T)):
    """608-2RS stand-ins: steel rings and 7 balls (Ø3.97); the rubber seals are seals()."""
    def one(z1):
        z0 = z1 - B_W
        m = annulus(B_ID / 2 + 0.02, 5.5, z0 + 0.02, z1 - 0.02) + annulus(9.5, B_OD / 2 - 0.02, z0 + 0.02, z1 - 0.02)
        return m + union([Manifold.sphere(1.98, 24).translate((*at_deg(7.5, i * 360 / 7), z0 + B_W / 2)) for i in range(7)])
    return union([one(z1) for z1 in tops])


def seals(tops=(Z_B1T, Z_B2T)):
    return union([annulus(5.55, 9.45, z, z + 0.5) for z1 in tops for z in (z1 - B_W + 0.3, z1 - 0.8)])


def bolt_parts():
    bolt = hexagon(HEAD_AF, Z_HEADB, Z_HEAD) + cyl(7.9, Z_HEAD - 0.01, BOLT_TIP, seg=32)
    nut = hexagon(NUT_AF, Z_NUT0, Z_NUT0 + NUT_H) - cyl(6.6, Z_NUT0 - 1, 1, seg=32)
    washer = annulus(4.2, WASHER_D / 2, Z_HEAD, Z_B2B)
    return bolt, nut, washer


def motor():
    """28BYJ-48 shaft up: ears on the face (on top), the can hangs under it. (metal, blue cover)"""
    z = Z_MF
    can = cyl(CAN_D - 0.2, Z_CAN0, z, *CAN_XY)
    ears = obox(CAN_XY[0], CAN_XY[1], MOTOR_AT + 90, EAR_SPAN / 2, 3.4, z, z + 0.8)
    for e in EARS:
        ears += cyl(7.0, z, z + 0.8, *e, seg=32)
        ears -= cyl(4.2, z - 1, z + 2, *e, seg=24)
    shaft = cyl(9.0, z, z + 1.5, *SHAFT_XY, seg=48) + cyl(5.0, z + 1.5, z + 4.0, *SHAFT_XY, seg=48)
    shaft += cyl(5.0, z + 4.0, Z_SHT, *SHAFT_XY, seg=48) ^ obox(*SHAFT_XY, 0, 3, 1.5, z, Z_SHT + 1)
    cover_c = CAN_XY - 14.5 * U
    blue = obox(cover_c[0], cover_c[1], MOTOR_AT, 2.5, 7.3, z - 17.0, z - 1.0)
    return can + ears + shaft, blue


def boards():
    """XIAO, driver board, TTP223 (on the cover), A3144 (in the top plate), antenna."""
    xx, xy = XIAO_XY
    xw, xl = XIAO_W / 2, XIAO_L / 2
    z = Z_CV1 + XIAO_PED
    xiao = box(xx - xw, xx + xw, xy - xl, xy + xl, z, z + XIAO_T)
    xparts = box(xx - 6, xx + 6, xy - 8, xy + 4, z + XIAO_T, z + XIAO_T + 2.4)  # shield can
    xparts += box(xx - 4.5, xx + 4.5, xy + xl - 6.3, xy + xl + 1.0, z + XIAO_T, z + XIAO_T + 3.2)  # USB-C
    ux, uy = ULN_AT
    uw, uh = ULN_SIZE[0] / 2, ULN_SIZE[1] / 2
    z0 = Z_CV1 + 1.0  # on 1 mm foam tape
    uln = box(ux - uw, ux + uw, uy - uh, uy + uh, z0, z0 + 1.6)
    uparts = box(ux - uw + 0.5, ux - uw + 6.3, uy - 6.5, uy + 6.5, z0 + 1.6, z0 + 8.6)  # JST-XH 5 pin
    uparts += box(ux - 3, ux + 3, uy - 5, uy + 5, z0 + 1.6, z0 + 3.2)  # ULN2003 (SO-16)
    uparts += box(ux + uw - 3.2, ux + uw - 0.7, uy - 7.6, uy + 7.6, z0 + 1.6, z0 + 10.1)  # IN1–IN4, −, + pins
    tx, ty = TTP_AT
    tw, th = TTP_SIZE[0] / 2, TTP_SIZE[1] / 2
    zt = Z_CV1 - 1.0 + 0.05
    ttp = box(tx - tw, tx + tw, ty - th, ty + th, zt, zt + 1.6)
    tparts = box(tx - 3, tx + 3, ty - 2.5, ty + 2.5, zt + 1.6, zt + 2.8) + box(tx + tw - 2.6, tx + tw - 0.4, ty - 4, ty + 4, zt + 1.6, zt + 3.0)
    hx, hy = HALL_XY
    hall = obox(hx, hy, ARM_PARK + 90, HALL_HEAD[0] / 2, HALL_HEAD[1] / 2, -TOP_T + 0.05, -TOP_T + 0.05 + HALL_HEAD[2])
    gx, gy = at_deg((MAG_R + 44.0) / 2 + 1.5, ARM_PARK)
    hall += obox(gx, gy, ARM_PARK, (44.0 - MAG_R) / 2 - 2.0, 1.0, -TOP_T + 0.2, -TOP_T + 1.0)  # legs + wires in the groove
    ax, ay = ANT_AT
    ant = box(ax - ANT_SIZE[0] / 2, ax + ANT_SIZE[0] / 2, ay - ANT_SIZE[1] / 2, ay + ANT_SIZE[1] / 2, Z_CV1 + 0.05, Z_CV1 + 0.35)
    return {"xiao": xiao, "xiao_parts": xparts, "uln": uln, "uln_parts": uparts, "ttp": ttp, "ttp_parts": tparts,
            "hall": hall, "antenna": ant}


def screws():
    """M3 x 10 pan head up through the motor's ears into the posts; 4 x 50 countersunk wood screws through the
    cover's corners and the tubes into the desk; 2 x 4 x 20 through the top plate."""
    s = Manifold()
    for e in EARS:
        s += cyl(5.5, Z_MF - 1.65, Z_MF, *e, seg=24) + cyl(2.9, Z_MF - 0.01, Z_MF + 10.0, *e, seg=16)
    wood, sh = Manifold(), Manifold()
    for c in corners():
        wood += cone(WOOD_HEAD - 0.2, 3.9, Z_CV0 + 0.05, Z_CV0 + 2.2, *c) + cyl(3.9, Z_CV0 + 2.2, Z_CV0 + WOOD_L, *c, seg=16)
    for p in SHELL_SCREWS:
        sh += cone(WOOD_HEAD - 0.2, 3.9, -TOP_T + 0.05, -TOP_T + 2.2, *p) + cyl(3.9, -TOP_T + 2.2, -TOP_T + 20.0, *p, seg=16)
    return s, wood, sh


def arm_hardware_local():
    """3 M3 heat-set inserts in the rotor's end, 3 M3 x 12 countersunk up through the arm into them."""
    ins, sc = Manifold(), Manifold()
    for a in ARM_SCREWS:
        x, y = at_deg(INSERT_R, a)
        ins += cyl(INSERT_D, Z_TE, Z_TE + 4.0, x, y, seg=24) - cyl(2.6, Z_TE - 1, Z_TE + 5, x, y, seg=16)
        sc += cone(6.0, 2.9, Z_A0 + 0.05, Z_A0 + 1.65, x, y) + cyl(2.9, Z_A0 + 1.6, Z_A0 + 12.0, x, y, seg=16)
    return ins, sc


def magnet_local():
    return cyl(MAG_D, Z_G1 - MAG_T - 0.15, Z_G1 - 0.15, MAG_R, 0, seg=32)


def felt_local():
    x_in = ARM_R - SAD_L / 2
    zc = Z_A1 - SAD_R
    pad = box(x_in + 0.3, ARM_R + SAD_L / 2 - 0.3, -SAD_W / 2 + 4, SAD_W / 2 - 4, Z_A0, 0)
    return (pad ^ xcyl(SAD_R + FELT_T, x_in, ARM_R + SAD_L, zc)) - xcyl(SAD_R + 0.01, x_in - 1, ARM_R + SAD_L, zc)


def phones_local():
    """Momentum 4 stand-in: the band's inside rests on the felt; cups across the arm."""
    band_t, band_w = BAND_T, BAND_W
    band_r = BAND_IN_R + band_t / 2  # the band's middle
    cup, cup_x, cup_z = (16.0, PHONES_DEPTH / 2, 39.0), 75.0, -42.0
    sec = CrossSection.circle(1.0, 48).scale((band_t / 2, band_w / 2)).translate((band_r, 0))
    m = Manifold.revolve(sec, 96, 180.0).rotate((90, 0, 0))
    for s in (1, -1):
        m += Manifold.cylinder(14.0, 1.0, 1.0, 48).scale((band_t / 2, band_w / 2, 1)).translate((s * band_r, 0, -14))
        m += Manifold.sphere(1.0, 48).scale(cup).translate((s * cup_x, 0, cup_z))
    top = Z_A1 + FELT_T + 0.1  # facets
    return m.translate((0, 0, -(band_r - band_t / 2))).rotate((0, 0, 90)).translate((ARM_R, 0, top))


# ── poses ────────────────────────────────────────────────────────────────────────────────────────────────
LOCAL = {}


def pose(arm_deg):
    """The moving parts with the arm at arm_deg."""
    if not LOCAL:
        ins, sc = arm_hardware_local()
        LOCAL.update(rotor=rotor_local(), arm=arm_local(), magnet=magnet_local(), felt=felt_local(),
                     phones=phones_local(), inserts=ins, arm_screws=sc, pinion=pinion_local())
    out = {k: v.rotate((0, 0, arm_deg)) for k, v in LOCAL.items() if k != "pinion"}
    out["pinion"] = LOCAL["pinion"].rotate((0, 0, pinion_phase(arm_deg))).translate((SHAFT_XY[0], SHAFT_XY[1], 0))
    return out


def scene():
    """Stand-ins in hub coordinates (the hub at PIVOT): desk, legs, monitor, keyboard, knob."""
    px, py = PIVOT
    s = {"desk": box(-DESK_W / 2, DESK_W / 2, -DESK_D / 2, DESK_D / 2, 0, DESK_T)}
    legs = Manifold()
    for sx in (1, -1):
        legs += box(sx * 720 - 35, sx * 720 + 35, -35, 35, -665, -30) + box(sx * 720 - 35, sx * 720 + 35, -350, 350, -700, -665)
        legs += box(sx * 720 - 30, sx * 720 + 30, -30, 30, -30, 0)
    s["legs"] = legs
    s["monitor"] = box(-600, 600, 250, 280, DESK_T + 150, DESK_T + 510)
    s["kb"] = box(-218, 78, -228, -122, DESK_T, DESK_T + 25)
    s["knob"] = box(368, 472, -162, -58, DESK_T, DESK_T + 40)
    return {k: v.translate((-px, -py, 0)) for k, v in s.items()}


# ── checks + files ───────────────────────────────────────────────────────────────────────────────────────
def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    adir = os.path.join(out, "assembly")
    os.makedirs(adir, exist_ok=True)
    metal, blue = motor()
    sc, wood, sh = screws()
    bolt, nut, washer = bolt_parts()
    fixed = {"shell": shell(), "cover": cover(), "bearings": bearings(), "seals": seals(), "spacer": spacer(), "bolt": bolt, "nut": nut,
             "washer": washer, "motor": metal, "motor_cover": blue, "screws": sc, "wood_screws": wood,
             "shell_screws": sh, **boards()}
    poses = {"out": pose(ARM_OUT), "park": pose(ARM_PARK)}
    world = scene()
    for n, m in fixed.items():
        tm(m).export(os.path.join(adir, f"{n}.stl"))
    for p, parts in poses.items():
        for n, m in parts.items():
            tm(m).export(os.path.join(adir, f"{n}-{p}.stl"))
    for n, m in world.items():
        tm(m).export(os.path.join(adir, f"{n}.stl"))
    for i, z1 in enumerate((Z_B1T, Z_B2T), 1):  # one by one, for the exploded view
        tm(bearings((z1,))).export(os.path.join(adir, f"bearings{i}.stl"))
        tm(seals((z1,))).export(os.path.join(adir, f"seals{i}.stl"))

    # ── print files, each the way it prints (no supports), scaled for the printer's shrink like the knob's ──
    pdir = os.path.join(out, "print")
    os.makedirs(pdir, exist_ok=True)
    prints = {
        "hanger-shell": fixed["shell"].rotate((180, 0, 0)),  # desk face on the bed
        "hanger-cover": fixed["cover"],  # the bottom face on the bed (textured plate or ironing: it's the face you see)
        "hanger-rotor": LOCAL["rotor"].rotate((180, 0, 0)),  # the gear's top face on the bed
        "hanger-arm": LOCAL["arm"],  # bottom on the bed, the saddle's lips up
        "hanger-pinion": LOCAL["pinion"],
        "hanger-spacer": fixed["spacer"],
    }
    grow = 1 / (1 - HOLE_SCALE)
    printed = {}
    for name, m in prints.items():
        bb = m.bounding_box()
        m = m.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2])).scale((grow, grow, 1))
        mesh = tm(m)
        mesh.export(os.path.join(pdir, f"{name}.stl"))
        n, cz = mesh.face_normals, mesh.triangles_center[:, 2]
        bad = (n[:, 2] < -0.72) & (cz > 0.4)  # facing down, steeper than ~45°, not on the bed (bridges count)
        printed[name] = {"size_mm": size(m), "fits_bed_250": bool(size(m)[0] <= 250 and size(m)[1] <= 250),
                         "steep_overhang_mm2 (bridges)": round(float(mesh.area_faces[bad].sum()), 1),
                         "volume_cm3": round(m.volume() / 1000, 1)}

    # ── overlaps: every pair, in both poses (mm³; touching = 0). Meant: threads, screws in plastic ──
    meant = {("bolt", "nut"), ("pinion", "motor"), ("motor", "motor_cover"), ("screws", "shell"),
             ("inserts", "arm_screws"), ("rotor", "inserts")}  # inserts are melted in, wider than their holes
    checks = {}
    for p, moving in poses.items():
        parts = {**fixed, **{k: v for k, v in moving.items() if k != "phones"}}
        names = list(parts)
        bbs = {k: parts[k].bounding_box() for k in names}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if (a, b) in meant or (b, a) in meant:
                    continue
                if any(bbs[a][j + 3] < bbs[b][j] or bbs[b][j + 3] < bbs[a][j] for j in range(3)):
                    continue
                v = round((parts[a] ^ parts[b]).volume(), 2)
                if v:
                    checks[f"{p}: {a} vs {b}"] = v
        for k in ("desk", "legs"):
            for n in ("arm", "phones", "felt"):
                v = round((world[k] ^ moving[n]).volume(), 2)
                if v:
                    checks[f"{p}: {k} vs {n}"] = v
    # the swing, every 5°: what turns against everything that stands still; the pinion against the gear
    still = union([v for k, v in fixed.items()])
    sweep_hits = []
    for a in list(np.arange(ARM_OUT - STOP_EXTRA, ARM_PARK + STOP_EXTRA, 5.0)) + [ARM_PARK + STOP_EXTRA]:
        mv = pose(a)
        turning = union([mv[k] for k in ("rotor", "arm", "magnet", "felt", "inserts", "arm_screws")])
        hit = (turning ^ still).volume()
        ph_v = (mv["phones"] ^ (still + world["desk"] + world["legs"])).volume()
        mesh_v = (mv["pinion"] ^ mv["rotor"]).volume()
        if hit > 0.01 or ph_v > 0.01 or mesh_v > 0.01:
            sweep_hits.append({"deg": round(float(a), 1), "rotor/arm": round(hit, 2), "phones": round(ph_v, 2),
                               "gear teeth": round(mesh_v, 3)})
    checks["swing: hits (rotor + arm / headphones / gear teeth), every 5°"] = sweep_hits or 0

    # wires: straight distance between their ends + 40 mm slack (+ 80 for what crosses from the shell to the
    # cover, so the cover can come off), rounded up to 10
    xx, xy = XIAO_XY
    xpad = {"left": xx - 7.6, "right": xx + 7.6}
    py_ = lambda i: xy + XIAO_L / 2 - 3.0 - 2.54 * i  # noqa: E731  pad i from the USB end
    ux, uy = ULN_AT
    ends = {"TTP223 OUT / VCC / GND -> D10 / 3V3 / GND": (TTP_AT, (xpad["right"], py_(3)), 40),
            "A3144 VCC / GND / OUT -> 5V / GND / D5 (shell to cover)": ((44.0 * math.cos(math.radians(ARM_PARK)), 44.0 * math.sin(math.radians(ARM_PARK))), (xpad["right"], py_(0.5)), 120),
            "ULN IN1–IN4 -> D1–D4 (ribbon)": ((ux + ULN_SIZE[0] / 2 - 2, uy), (xpad["left"], py_(2.5)), 40),
            "ULN + / − -> 5V / GND": ((ux + ULN_SIZE[0] / 2 - 2, uy + 7), (xpad["right"], py_(0.5)), 40)}
    wires = {k: int(math.ceil((math.dist(a_, b_) + s_) / 10) * 10) for k, (a_, b_, s_) in ends.items()}

    def at(deg, r):
        x, y = PIVOT[0] + r * math.cos(math.radians(deg)), PIVOT[1] + r * math.sin(math.radians(deg))
        return {"x_from_middle": round(x), "in_front_of_edge": round(-DESK_D / 2 - y)}

    parked_behind = poses["park"]["phones"].bounding_box()[1] - (-HUB_IN)  # the edge is at y = -HUB_IN from the hub
    spacing = (Z_B1T + Z_B1B) / 2 - (Z_B2T + Z_B2B) / 2
    info = {
        "checks": checks,
        "height_below_desk_mm": {"top plate": TOP_T, "gear": [round(-Z_G1, 1), round(-Z_G0, 1)],
                                 "cover (the box's bottom)": round(-Z_CV0, 1), "arm's top": round(-Z_A1, 1),
                                 "arm's bottom (the bottom of it all)": round(-Z_A0, 1), "v3": 34.8},
        "box_mm (x, y)": [round(BW, 1), round(BH, 1)],
        "hub_from_box_middle_mm (x)": round(-BCX, 1),
        "gaps_mm": {"arm's top to the cover": ARM_GAP, "rotor tube to the cover's hole (radial)": CLEAR,
                    "gear's tip to the walls": round(X1 - WALL - TIP_R, 2), "gear's top to the top plate": round(-TOP_T - Z_G1, 2),
                    "cover's lip to the walls": LIP_PLAY},
        "bearings": {"centre to centre_mm": round(spacing, 1),
                     "tilt from 0.02 mm radial clearance: arm's end moves_mm": round(0.02 / spacing * ARM_R, 2),
                     "same at the box's edge (the gap is 1.5)_mm": round(0.02 / spacing * math.hypot(X0, X1), 3)},
        "bolt M8 x 35": {"thread in the nut_mm": round(BOLT_TIP - Z_NUT0, 1), "tip below the desk_mm": -BOLT_TIP,
                         "head's bottom above the arm's bottom_mm": round(Z_HEADB - Z_A0, 1)},
        "swing_deg": ARM_PARK - ARM_OUT,
        "saddle": {"out": at(ARM_OUT, ARM_R), "parked": at(ARM_PARK, ARM_R)},
        "headphones_mm": {"band's top below the desk": round(-(Z_A1 + FELT_T + BAND_T), 1),
                          "band's inner edge past the desk's edge, out (hub 100 / 60 in)": [EDGE_FREE, EDGE_FREE + HUB_IN - 60],
                          "front-most point behind the edge, parked (hub 100 / 60 in)": [round(parked_behind), round(parked_behind - HUB_IN + 60)]},
        "gears": {"ratio": round(Z_RING / Z_PIN, 3), "module": MODULE, "centre_distance_mm": round(CD, 2),
                  "steps_per_deg (firmware)": round(STEPS_PER_DEG, 3),
                  "steps_for_the_swing": round(STEPS_PER_DEG * (ARM_PARK - ARM_OUT))},
        "torque_Nm": {"motor (datasheet, >)": 0.034, "at the arm": round(0.034 * Z_RING / Z_PIN, 3),
                      "headphones' weight x reach (the bearings take this, not the motor)": round(0.3 * 9.81 * ARM_R / 1000, 2)},
        "wires_mm": wires,
        "wood_screws_into_the_desk_mm": {"4 x 50 (corners)": round(Z_CV0 + WOOD_L, 1), "4 x 20 (top plate)": round(-TOP_T + 20.0, 1)},
        "print_files": printed,
    }
    with open(os.path.join(out, "info.json"), "w") as f:
        json.dump(info, f, indent=1)
    write_specs(out, list(fixed), list(world))
    print(json.dumps(info, indent=1))


def write_specs(out, fixed_names, world_names):
    a = "/out/assembly/"
    common = {"out": "/renders", "bg": "#e9ecef", "exposure": 1.35, "shadowBias": -0.0004, "normalBias": 0.4}
    moving_names = ("rotor", "arm", "magnet", "felt", "pinion", "inserts", "arm_screws")

    def hanger(p, skip=(), phones=True):
        parts = [{"file": a + f"{n}.stl", "color": COLOURS[n]} for n in fixed_names if n not in skip]
        return parts + [{"file": a + f"{n}-{p}.stl", "color": COLOURS[n]}
                        for n in moving_names + (("phones",) if phones else ()) if n not in skip]

    world = [{"file": a + f"{n}.stl", "color": COLOURS[n]} for n in world_names]
    low = {"dir": [0.45, -1.0, -0.12], "zoom": 0.2, "target": [-40.0, -150.0, -90.0], "ground": False}
    eye = np.array([-PIVOT[0], -DESK_D / 2 - 600 - PIVOT[1], DESK_T + 450.0])  # from the chair
    tgt = np.array([-160.0, -205.0, -40.0])
    chair = {"dir": [round(float(v), 3) for v in (eye - tgt) / np.linalg.norm(eye - tgt)], "zoom": 0.27,
             "target": tgt.tolist(), "ground": False}
    on_cover = ("cover", "wood_screws", "xiao", "xiao_parts", "uln", "uln_parts", "ttp", "ttp_parts", "antenna")
    specs = {
        "desk": dict(common, size=[1600, 1100], shadow=500, parts=world + hanger("out"),
                     views=[dict(low, name="desk-out"), dict(chair, name="chair-out")]),
        "desk-park": dict(common, size=[1600, 1100], shadow=500, parts=world + hanger("park"),
                          views=[dict(low, name="desk-parked"), dict(chair, name="chair-parked")]),
        "below": dict(common, size=[1500, 1100], shadow=200, parts=hanger("out", phones=False), views=[
            {"name": "below", "dir": [0.55, -0.75, -0.9], "zoom": 0.42, "target": [30.0, -40.0, -35.0], "ground": False},
            {"name": "side", "dir": [-0.35, -1.0, -0.2], "zoom": 0.33, "target": [10.0, -20.0, -25.0], "ground": False}]),
        "gears": dict(common, size=[1500, 1100], shadow=160, parts=hanger("park", phones=False, skip=on_cover), views=[
            {"name": "gears", "dir": [0.3, -0.6, -1.0], "zoom": 0.4, "target": [-12.0, 0.0, -25.0], "ground": False}]),
        "inside": dict(common, size=[1500, 1100], shadow=160, parts=[
            {"file": a + f"{n}.stl", "color": COLOURS[n]} for n in on_cover if n != "wood_screws"], views=[
            {"name": "inside", "dir": [0.0, -0.45, 1.0], "up": [0, 1, 0], "zoom": 0.4, "target": [-12.0, 0.0, -33.0], "ground": False}]),
        "cutaway": dict(common, size=[1500, 1000], shadow=160, parts=hanger("park", phones=False, skip=(
            "xiao", "xiao_parts", "uln", "uln_parts", "antenna", "ttp", "ttp_parts")), views=[
            {"name": "cutaway", "dir": [0.12, -1.0, 0.1], "zoom": 0.42, "target": [-12.0, 0.0, -24.0], "ground": False,
             "section": {"normal": [0.0, 1.0, 0.0], "at": 0.0}},
            {"name": "bearings", "dir": [0.35, -1.0, 0.3], "zoom": 0.2, "target": [0.0, 0.0, -24.0], "ground": False,
             "section": {"normal": [0.0, 1.0, 0.0], "at": 0.0}}]),
    }
    # exploded: down the axis in the order it goes together (the nut goes in from the desk side; the upper
    # bearing into the gear's side, the spacer and the lower bearing into the tube's end)
    ex = {"nut": 30, "shell": 0, "shell_screws": 0, "hall": 0, "motor": -45, "motor_cover": -45, "screws": -60,
          "pinion": -30, "bearings1": -55, "seals1": -55, "rotor": -90, "magnet": -90, "inserts": -90,
          "spacer": -119, "bearings2": -125, "seals2": -125, "washer": -131, "bolt": -175,
          "cover": -215, "xiao": -215, "xiao_parts": -215, "uln": -215, "uln_parts": -215, "ttp": -215,
          "ttp_parts": -215, "antenna": -215, "arm": -255, "felt": -255, "arm_screws": -280, "wood_screws": -330}
    parts = [{"file": a + f"{n}.stl", "color": COLOURS[n], "offset": [0, 0, ex[n]]} for n in fixed_names if n in ex]
    parts += [{"file": a + f"{n}{i}.stl", "color": COLOURS[n], "offset": [0, 0, ex[f"{n}{i}"]]}
              for n in ("bearings", "seals") for i in (1, 2)]
    parts += [{"file": a + f"{n}-park.stl", "color": COLOURS[n], "offset": [0, 0, ex[n]]} for n in moving_names]
    specs["exploded"] = dict(common, size=[1500, 1500], shadow=260, parts=parts, views=[
        {"name": "exploded", "dir": [-0.5, -1.0, 0.42], "zoom": 0.88, "target": [10.0, 10.0, -168.0], "ground": False}])
    for k, s in specs.items():
        with open(os.path.join(out, f"spec-{k}.json"), "w") as f:
            json.dump(s, f)


if __name__ == "__main__":
    main()
