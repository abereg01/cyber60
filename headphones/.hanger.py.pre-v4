#!/usr/bin/env python3
"""
Headphone hanger under the desk, v2 ("the puck"): model, print files, checks and render specs.

A small closed puck screwed under the desk. Inside: a 28BYJ-48 stepper, a XIAO ESP32-C3, the driver board,
and under its floor the spare 6810-ZZ on a fixed hub with a ring gear round it that carries the arm. The
motor swings the arm 110°: parked under the desk, or out past the front edge with the Momentum 4 hanging on
a felt saddle. A Hall sensor finds "parked" (a magnet in the arm). The whole underside is the button: a
floating pan that hangs on 3 screws and clicks the switch in the hub when you push it up anywhere. The light
bar's radar swings the arm out when you sit down and in when you leave. See guide/README.md.

    base    light grey  floor + walls up to the desk: motor, boards, Hall sensor
    hub     light grey  post through the bearing, flange under it; 3 wood screws through it and the floor into
                        the desk; the switch hangs upside down in its middle
    rotor   white       ring gear (teeth only where the pinion ever meets it) + bearing seat + arm + saddle,
                        ONE print (diagonal on the bed)
    pinion  white       16 teeth on the motor's shaft (the ring has 52: 3.25:1, as v1: the firmware is unchanged)
    pan     white       the underside and the walls round the gears; hangs on 3 M3 screws; push it up anywhere
                        and it clicks; an M3 grub in its middle sets the click

v1 -> v2 (owner, 2026-12-05: "a lot of air inside", "I dislike the exposed pinion and rotor"): the tray shrank
from 194 x 130 to the gear pair plus the boards, the gears are closed in, the cap became the whole underside,
the rotor now hangs ON the outer race (v1 only had the press fit holding it up), the Hall module became a bare
A3144, the retainer and the 4 desk screws are gone (the hub's 3 screws hold everything).

Bought parts are stand-ins: 6810-ZZ, 28BYJ-48 (sizes from Electrokit's drawing), XIAO ESP32-C3, ULN2003 board
(Electrokit 41014801: 29 x 21), A3144 Hall switch, Omron D2F switch, Ø5 x 2 magnet, screws, felt.

Coordinates: hub axis = z, z = 0 at the desk's underside (everything hangs below it), -y = towards you
(the front edge), x to the right. Arm angles in degrees from +x, seen from above.

Run:  python3 hanger.py OUTDIR     (needs the knob's helpers at /knob, see build.sh)
"""
import json
import math
import os
import sys

import numpy as np
from manifold3d import CrossSection, Manifold

sys.path.insert(0, "/knob")
from knob import (BRG_ID, BRG_IN_EDGE, BRG_OD, BRG_OUT_EDGE, BRG_W, CRUSH_D, CRUSH_N, HOLE_ADD,  # noqa: E402
                  HOLE_SCALE, SW_FREE, SW_H, SW_L, SW_OP, SW_PLUNGER, SW_W, annulus, box, ccw, cyl, hole,
                  polar, size, tm, union)

SEG = 160

# ── Parameters (change, rerun build.sh, look at report.json and the renders) ─────────────────────────────

# Where it goes. The owner's desk: 1600 x 800, sits in the middle. The hub 430 mm right of the middle (past
# the right knee) and 150 mm in from the front edge. Move it: change PIVOT, rerun, check the desk renders.
DESK_W, DESK_D, DESK_T = 1600.0, 800.0, 25.0
PIVOT = (430.0, -318.0)  # moved 68 towards the desk's middle with the shorter arm (the saddle stays 55 past the edge)
ARM_OUT, ARM_PARK = -90.0, 20.0  # out = straight towards you; parked = 110° round, towards the right side
ARM_R = 137.0  # hub axis to the middle of the saddle (was 205: 2/3 of the arm, owner 12-08); out, ~55 in front of the edge
STOP_EXTRA = 4.0  # the pan's opening lets the arm go this far past out and parked; further, it meets the pan

# Heights. The motor's can (19) stands up through the floor to 1 under the desk and its shaft (10) points
# down: the 28BYJ-48 sets the height. Under it only the bearing's retention, the click travel and the pan.
TRAY_H = 20.0  # desk to the floor's underside
FLOOR_T = 2.5
WALL = 2.0
GAP = 0.8  # floor's underside to the rotor's top
LEDGE_T = 1.6  # the rotor's ledge ON the outer race: it hangs on it
PRESS = 0.8  # the pan's travel in the middle, to its stop: its boss meets the web under the switch
ROTOR_GAP = 2.8  # the pan's floor under the rotor and the hub's flange: a tipped push still reaches the stop
PAN_T, PAN_WALL = 1.8, 1.8
PAN_PLAY = 0.5  # sideways between the pan's walls and the base's
OVERLAP = 3.0  # the pan's walls reach this far up over the base's
SUPPORT_PLAY = 2.4  # the pan's support bosses hang this far under the floor (a push stops at the switch first)
ROTOR_CLEAR = 1.5  # ring's tip circle to the pan's walls

# Gears: module 1.5 (fine for a 0.6 nozzle), ring 52 / pinion 16 (as v1)
MODULE, Z_RING, Z_PIN = 1.5, 52, 16
GEAR_THIN = 0.12  # each tooth this much thinner at the pitch circle (backlash)
CD_EXTRA = 0.15  # centre distance on top of the pitch radii
MOTOR_AT = 135.0  # the pinion's direction from the hub: back left, away from the arm's opening
MOTOR_SLOT = 2.0  # the motor slides ±2 along that line: set the mesh by hand

# 28BYJ-48 (Electrokit 41014801 drawing): can Ø28 x 19, shaft 8 off its centre, ears 35 apart (Ø4.2),
# shaft Ø5 with 3.0 flats on its last 6 mm, 10 from the face, boss Ø9 x 1.5, blue cover 14.6 wide to 17 out.
# v2 turns the can round its shaft so it points IN, over the ring (the can is above the floor, the ring under it).
CAN_D, CAN_H, SHAFT_OFF, EAR_SPAN, SHAFT_L = 28.0, 19.0, 8.0, 35.0, 10.0
STEPS_REV = 4076  # half-steps per output turn (gearbox 63.68:1)

# The button: the Omron D2F hangs upside down in the hub, plunger down; the pan's grub pushes it
GRUB_L = 6.0  # M3 x 6 grub (set screw) in the pan's middle: turn it to set the click
WEB_T = 1.0  # under the switch, the plunger and the grub meet in its hole
PAN_BOSS_D = 6.0
SUPPORT_R, SUPPORTS = 47.5, (66.0, 175.0, 230.0)  # the pan hangs on 3 M3 x 10 here, outside the ring and the opening
# The switch sits in the hub but NOT on its axis: in the middle of the 3 supports, so a push anywhere lifts it
# (the arm's opening is so wide that the hub's axis lies outside the supports' triangle). Body tangential.
SW_R, SW_DEG = 17.0, 169.0
SUPPORT_D = 11.0  # the pan's support bosses are tubes: the screw head sits high in them (the pan tips about it)
SUPPORT_ROOF = 1.6
# A printed top-hat sleeve on each M3 x 10 sets its depth: screwed home it clamps the sleeve against the
# floor, the pan's roof rests on the sleeve's flange and slides up its tube when pushed (it can't be screwed tight).
SLEEVE_D, SLEEVE_ID, FLANGE_D, FLANGE_T = 5.0, 3.2, 8.0, 1.0

# The hub's 3 wood screws (4 x 40 countersunk): through the flange, the post, the floor and a boss, 8 into the desk
HUB_SCREW_R, HUB_SCREWS = 19.5, (110.0, 230.0, 350.0)
HUB_BOSS_D, WOOD_D, WOOD_HEAD, WOOD_L = 9.0, 4.5, 8.6, 40.0

# Saddle: the band (Momentum 4 stand-in: ~30 wide, inner radius ~79) lies across the arm's end
SAD_R = 80.0  # convex top, follows the band
SAD_W, SAD_L = 28.0, 48.0  # across the arm / between the lips (was 56: placeholder, the owner measures the headband tomorrow)
LIP_IN, LIP_OUT, LIP_T = 5.0, 4.0, 3.5  # lip heights above the apex; thickness
FELT_T = 1.0
ARM_W0, ARM_W1 = 32.0, 24.0  # arm width at the ring / at the saddle

# Hall + magnet: Ø5 x 2 in the arm's root (inside the puck); an A3144 in the floor looks down at it when parked
MAG_D, MAG_T, MAG_R = 5.0, 2.0, 37.0
HALL_HEAD = (4.1, 3.0, 1.55)  # A3144 (SIP-3 "UA"): face 4.1 x 3.0, 1.55 thick; printed face down

# Boards (taped or in a cradle on the floor)
XIAO_XY, XIAO_PED = (6.0, 34.75), 2.0  # USB-C points back (+y): the connector end 0.5 short of the back wall (inside face y 46.75); x 6 clears the 66° support boss (19.3, 43.4)
XIAO_W, XIAO_L, XIAO_T = 17.8, 21.0, 1.2
ULN_AT, ULN_SIZE = (16.0, -24.0), (29.0, 21.0)  # Electrokit 41014801's board: 29 x 21 (their page); JST on the left
ANT_AT, ANT_DEG, ANT_SIZE = (-22.0, -22.0), 135.0, (32.0, 10.0)
 # the XIAO's flat antenna, taped on the floor

COLOURS = {
    "base": "#d9dad6", "hub": "#cfd0cc", "pan": "#f4f5f3", "rotor": "#f4f5f3",
    "pinion": "#eceeea", "bearing": "#cfd3d7", "motor": "#c3c8cd", "motor_cover": "#3b6fb6", "switch": "#26272b",
    "grub": "#5d6166", "magnet": "#aeb4ba", "felt": "#4a4d52", "xiao": "#20262c", "xiao_parts": "#c7cacd",
    "uln": "#2f6b3a", "uln_parts": "#22252a", "hall": "#26272b", "antenna": "#c58b2a",
    "screws": "#8c9196", "nuts": "#8c9196", "sleeves": "#f4f5f3", "wood_screws": "#b0956a", "phones": "#2b2d31",
    "desk": "#e6ddd0", "legs": "#c9ced3", "monitor": "#2a2d31", "kb": "#f1f2f0", "knob": "#9aa3a8",
}

# ── derived ──────────────────────────────────────────────────────────────────────────────────────────────
Z_FLOOR0 = -TRAY_H
Z_FLOOR1 = Z_FLOOR0 + FLOOR_T
Z_TOP = Z_FLOOR0 - GAP  # rotor top
Z_BRG1 = Z_TOP - LEDGE_T
Z_BRG0 = Z_BRG1 - BRG_W
Z_BOT = min(Z_BRG0, Z_FLOOR0 - SHAFT_L - 0.2)  # rotor bottom: the ring covers the pinion (the bearing goes in from below)
Z_FL0 = Z_BOT  # hub bottom: its flange under the inner race, flush with the ring's bottom
Z_PAN1 = Z_BOT - ROTOR_GAP  # the pan's inside floor
Z_PAN0 = Z_PAN1 - PAN_T  # the bottom of it all
Z_PANW = Z_FLOOR0 + OVERLAP  # top of the pan's walls
Z_HEAD = Z_FLOOR0 - SUPPORT_PLAY - SUPPORT_ROOF  # the sleeves' flanges = the pan's roofs: it tips about them
Z_SW1 = Z_FLOOR0 - 0.05  # switch top, just under the floor (the floor holds it)
Z_SWF = Z_SW1 - SW_H  # its plunger face (it hangs upside down)
PL_TIP = Z_SWF - (SW_FREE - SW_H)  # plunger tip at rest
PL_OP = PL_TIP + (SW_FREE - SW_OP)  # where it clicks
Z_GRUB1 = PL_OP - PRESS + 0.25  # grub tip at rest: pushed to the stop it is 0.25 (2 quarter turns) past the click
Z_GRUB0 = Z_GRUB1 - GRUB_L
Z_POCKET1 = Z_SWF - WEB_T  # the pan's boss rises into a pocket under the web
Z_BOSS1 = Z_POCKET1 - PRESS  # ... and meets its ceiling (the web, backed by the switch and the floor) after PRESS
RING_PD, PIN_PD = Z_RING * MODULE, Z_PIN * MODULE
TIP_R, PIN_TIP = RING_PD / 2 + MODULE, PIN_PD / 2 + MODULE
CD = (RING_PD + PIN_PD) / 2 + CD_EXTRA
U = np.array([math.cos(math.radians(MOTOR_AT)), math.sin(math.radians(MOTOR_AT))])
T = np.array([-U[1], U[0]])
SHAFT_XY = CD * U
CAN_XY = SHAFT_XY - SHAFT_OFF * U  # v2: the can points in, over the ring
STEPS_PER_DEG = STEPS_REV * Z_RING / Z_PIN / 360.0
SW_PC = (SW_L - 2 * SW_PLUNGER) / 2  # the body's middle along its length (the plunger at 0)
SW_XY = (SW_R * math.cos(math.radians(SW_DEG)), SW_R * math.sin(math.radians(SW_DEG)))
SW_ROT = SW_DEG + 90.0  # the body's length along the tangent
HALL_XY = (MAG_R * math.cos(math.radians(ARM_PARK)), MAG_R * math.sin(math.radians(ARM_PARK)))
Z_XIAO = Z_FLOOR1 + XIAO_PED
EARS = [CAN_XY + s * EAR_SPAN / 2 * T for s in (-1, 1)]


def arm_half(x):
    """The arm's half width at x (from the hub) in its own frame."""
    x_end = ARM_R - SAD_L / 2 - LIP_T
    return ARM_W0 / 2 + (ARM_W1 / 2 - ARM_W0 / 2) * (x - 30.0) / (x_end - 30.0)


R_WALL_IN = TIP_R + ROTOR_CLEAR  # the pan's wall, inside, round the ring
HALF_OPEN = math.degrees(math.asin((arm_half(R_WALL_IN) + 1.5) / R_WALL_IN))
OPEN0, OPEN1 = ARM_OUT - STOP_EXTRA - HALF_OPEN, ARM_PARK + STOP_EXTRA + HALF_OPEN  # the pan's opening
TEETH = (MOTOR_AT - ARM_PARK - STOP_EXTRA - 30.0, MOTOR_AT - ARM_OUT + STOP_EXTRA + 30.0)  # rotor frame


def at_deg(r, deg):
    return np.array([r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))])


def at_sw(m):
    """m built with the plunger at the origin and the body along +x, moved to the switch's place."""
    return m.rotate((0, 0, SW_ROT)).translate((SW_XY[0], SW_XY[1], 0))


# ── helpers ──────────────────────────────────────────────────────────────────────────────────────────────
def obox(cx, cy, along, half_a, half_b, z0, z1):
    """A box centred at (cx, cy), its first axis along `along` (degrees)."""
    return box(-half_a, half_a, -half_b, half_b, z0, z1).rotate((0, 0, along)).translate((cx, cy, 0))


def stadium(d, slot, deg, z0, z1, x=0.0, y=0.0):
    """A round hole of Ø d, stretched ±slot along `deg`."""
    a = math.radians(deg)
    return Manifold.batch_hull([cyl(d, z0, z1, x + s * slot * math.cos(a), y + s * slot * math.sin(a), seg=48)
                                for s in (-1, 1)])


def xcyl(r, x0, x1, zc):
    """A cylinder along x (the saddle's curve)."""
    return Manifold.cylinder(x1 - x0, r, r, 2 * SEG).rotate((0, 90, 0)).translate((x0, 0, zc))


def pie(deg0, deg1, r=400.0):
    n = max(8, int((deg1 - deg0) / 2))
    return CrossSection([ccw([(0.0, 0.0)] + [tuple(at_deg(r, deg0 + (deg1 - deg0) * i / n)) for i in range(n + 1)])])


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
    """The pinion's own rotation (deg) that meshes with the ring when the arm points at arm_deg."""
    # ring tooth 0 points along the arm; when a ring tooth sits on the hub-motor line, a pinion GAP faces it.
    # The ring turns +d, the pinion -d * 52/16.
    return MOTOR_AT + 180.0 - 180.0 / Z_PIN - (arm_deg - MOTOR_AT) * Z_RING / Z_PIN


def outline(grow=0.0):
    """The pan's inside outline (grow 0): the hull round the ring, the pinion, the motor's ears, the pan's
    supports and the boards above the floor. The base is this minus PAN_PLAY, the pan's outside plus PAN_WALL."""
    inner = PAN_PLAY + WALL  # things inside the base need the base's wall and the pan's play round them
    c = [((0.0, 0.0), R_WALL_IN)]
    for s in (-1, 1):
        c.append((SHAFT_XY + s * MOTOR_SLOT * U, PIN_TIP + ROTOR_CLEAR))
        c.append((CAN_XY + s * MOTOR_SLOT * U, CAN_D / 2 + 0.4 + inner))
        c += [(e + s * MOTOR_SLOT * U, 3.5 + 1.0) for e in EARS]
    c += [(at_deg(SUPPORT_R, a), SUPPORT_D / 2) for a in SUPPORTS]
    xw, xl = XIAO_W / 2 + 1.8, XIAO_L / 2  # the cradle's side walls
    c += [((XIAO_XY[0] + sx * xw, XIAO_XY[1] + dy), inner) for sx in (-1, 1) for dy in (-xl, xl - 3)]
    c += [((XIAO_XY[0] + sx * XIAO_W / 2, XIAO_XY[1] + xl), inner) for sx in (-1, 1)]
    ux, uy = ULN_AT
    c += [((ux + sx * ULN_SIZE[0] / 2, uy + sy * ULN_SIZE[1] / 2), inner + 0.5) for sx in (-1, 1) for sy in (-1, 1)]
    return CrossSection.batch_hull([CrossSection.circle(r + grow, 96).translate(tuple(p)) for p, r in c])


def prism(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


# ── printed parts ────────────────────────────────────────────────────────────────────────────────────────
def motor_hole(z0, z1):
    """The can (Ø28 + its blue cover) goes up through the floor; stretched ±MOTOR_SLOT along the motor line."""
    can = stadium(CAN_D + 0.8, MOTOR_SLOT, MOTOR_AT, z0, z1, *CAN_XY)
    cover_c = CAN_XY - 9.0 * U
    cover = obox(cover_c[0], cover_c[1], MOTOR_AT, 9.0 + MOTOR_SLOT, 8.0, z0, z1)
    return can + cover


def base():
    """Floor down on the bed, walls up to the desk. The hub's screws clamp it to the desk through 3 bosses."""
    out, inn = outline(-PAN_PLAY), outline(-PAN_PLAY - WALL)
    m = Manifold.batch_hull([prism(outline(-PAN_PLAY - 0.5), Z_FLOOR0, Z_FLOOR0 + 0.01),
                             prism(out, Z_FLOOR0 + 0.5, Z_FLOOR0 + 0.51)])  # a 0.5 chamfer: no elephant foot
    m += prism(out, Z_FLOOR0 + 0.5, 0.0) - prism(inn, Z_FLOOR1, 1.0)
    # switch: its pins come up through a slot in the floor (it hangs in the hub, its top against the floor)
    m -= at_sw(box(SW_PC - 5.9, SW_PC + 5.9, -1.8, 1.8, Z_FLOOR0 - 1, Z_FLOOR1 + 1))
    # the hub's wood screws: bosses floor to desk (they take the clamping), holes through
    for a in HUB_SCREWS:
        x, y = at_deg(HUB_SCREW_R, a)
        m += cyl(HUB_BOSS_D, Z_FLOOR1 - 0.01, 0.0, x, y, seg=48)
        m -= cyl(WOOD_D, Z_FLOOR0 - 1, 1, x, y, seg=32)
    # the pan's 3 screws (M3, self-tapping into a boss)
    for a in SUPPORTS:
        x, y = at_deg(SUPPORT_R, a)
        m += cyl(7.0, Z_FLOOR1 - 0.01, Z_FLOOR1 + 6.0, x, y, seg=40) ^ prism(out, Z_FLOOR0, 0.0)
        m -= cyl(2.6, Z_FLOOR0 - 1, Z_FLOOR1 + 6.5, x, y, seg=24)
    # motor: can up through the floor, ears under it on 2 slots (M3 x 10 up from below, nuts on top)
    m -= motor_hole(Z_FLOOR0 - 1, Z_FLOOR1 + 1)
    for side, e in zip((-1, 1), EARS):
        m -= stadium(3.4, MOTOR_SLOT, MOTOR_AT, Z_FLOOR0 - 1, Z_FLOOR1 + 1, *e)
        # a rib beside the nut: it slides along the slot but can't turn, so the mesh is set from below
        c = e + side * (5.5 / 2 + 0.1 + 0.8) * T
        m += obox(c[0], c[1], MOTOR_AT, MOTOR_SLOT + 3.4, 0.8, Z_FLOOR1 - 0.01, Z_FLOOR1 + 2.2) ^ prism(inn, Z_FLOOR0, 0.0)
    # Hall sensor: dropped in from above, face down and flush with the floor's underside, a drop of glue
    hx, hy = HALL_XY
    m -= obox(hx, hy, ARM_PARK + 90, HALL_HEAD[0] / 2 + 0.15, HALL_HEAD[1] / 2 + 0.15, Z_FLOOR0 - 1, Z_FLOOR1 + 1)
    # XIAO: a cradle (2 rails + side walls + an end stop) and its USB-C through the back wall
    xx, xy = XIAO_XY
    xw, xl = XIAO_W / 2, XIAO_L / 2
    for s in (-1, 1):
        m += box(xx + s * (xw - 1.6) - 1.0, xx + s * (xw - 1.6) + 1.0, xy - xl, xy + xl, Z_FLOOR1 - 0.01, Z_XIAO)
        m += box(*sorted((xx + s * (xw + 0.3), xx + s * (xw + 1.8))), xy - xl, xy + xl - 3, Z_FLOOR1 - 0.01,
                 Z_XIAO + XIAO_T + 1.0)
    m += box(xx - 6, xx + 6, xy - xl - 2.0, xy - xl - 0.3, Z_FLOOR1 - 0.01, Z_XIAO + XIAO_T + 1.5)
    # the driver board: 2 rails along its long sides (it drops in between) and a stop at its +x end
    ux, uy = ULN_AT
    zu = Z_FLOOR1 + XIAO_PED
    for s_ in (-1, 1):
        m += box(ux - ULN_SIZE[0] / 2, ux + ULN_SIZE[0] / 2, *sorted((uy + s_ * (ULN_SIZE[1] / 2 + 0.3), uy + s_ * (ULN_SIZE[1] / 2 + 1.8))),
                 Z_FLOOR1 - 0.01, zu + 3.0)
    m += box(ux + ULN_SIZE[0] / 2 + 0.3, ux + ULN_SIZE[0] / 2 + 1.8, uy - ULN_SIZE[1] / 2 - 0.3, uy + ULN_SIZE[1] / 2 + 0.3,
             Z_FLOOR1 - 0.01, zu + 3.0)
    # the antenna: a walled bay on the floor (no tape)
    ao, ai = (ANT_SIZE[0] / 2 + 1.0, ANT_SIZE[1] / 2 + 1.0), (ANT_SIZE[0] / 2 + 0.2, ANT_SIZE[1] / 2 + 0.2)
    ax, ay = ANT_AT
    bay = obox(ax, ay, ANT_DEG, ao[0], ao[1], Z_FLOOR1 - 0.01, Z_FLOOR1 + 2.5) - \
        obox(ax, ay, ANT_DEG, ai[0], ai[1], Z_FLOOR1 - 0.01, Z_FLOOR1 + 3.0)
    m += bay
    # the pan's key groove, in the base's outer wall at the back
    # motor bay: a ring round the can (0.8 clearance), 8 high. The motor drops in and is held sideways; the ears and
    # their nuts stay clear (cut out of the ring). Checked: no overlap with the nuts, the pan or the motor's own holes.
    bay = cyl(CAN_D + 4.0, Z_FLOOR1 - 0.01, Z_FLOOR1 + 8.0, *CAN_XY, seg=64) - cyl(CAN_D + 0.8, Z_FLOOR0 - 1, Z_FLOOR1 + 9, *CAN_XY, seg=64)
    for e in EARS:
        bay -= cyl(9.0, Z_FLOOR1 - 1, Z_FLOOR1 + 9, *e, seg=40)
    m += bay ^ prism(out, Z_FLOOR0, Z_FLOOR1 + 9)
    m -= motor_hole(Z_FLOOR0 - 1, Z_FLOOR1 + 9)
    for e in EARS:
        m -= stadium(3.4, MOTOR_SLOT, MOTOR_AT, Z_FLOOR0 - 1, Z_FLOOR1 + 9, *e)
    usb_z = Z_XIAO + XIAO_T + 1.6
    m -= box(xx - 6.75, xx + 6.75, xy + xl - 1, xy + 80, Z_PANW + 0.3, usb_z + 5.0)  # 13.5 wide for the plug
    return m


def hub():
    """Post from the floor down through the bearing (crush ribs), a flange under the inner race (metal only).
    Printed flange down. The switch drops into its middle from the top; under its web, a pocket for the pan's
    boss; the 3 wood screws go up through it, countersunk in the flange."""
    m = cyl(BRG_ID - 0.05, Z_BRG0, Z_FLOOR0)  # the post: 49.95 for the 6810's 49.97 bore (owner 12-08: 49.56 was loose)
    rib = cyl(CRUSH_D, Z_BRG0, Z_BRG1 - 0.8, seg=16)  # lead-in at the top: the bearing slides on from above
    m += union([polar(rib, BRG_ID / 2 - 0.05 - CRUSH_D / 2, 22.5 + i * 360 / CRUSH_N) for i in range(CRUSH_N)])
    m += cyl(BRG_IN_EDGE - 0.3, Z_FL0, Z_BRG0 + 0.01)  # flange: the inner race sits on it
    bx0, bx1 = -SW_PLUNGER, SW_L - SW_PLUNGER
    m -= at_sw(box(bx0 - 0.2, bx1 + 0.2, -SW_W / 2 - 0.2, SW_W / 2 + 0.2, Z_SWF, Z_FLOOR0 + 1)
               + cyl(3.6, Z_POCKET1 - 0.5, Z_SWF + 0.5, seg=32)  # the grub reaches the plunger through the web
               + cyl(PAN_BOSS_D + 1.4, Z_FL0 - 1, Z_POCKET1, seg=48))
    for a in HUB_SCREWS:
        x, y = at_deg(HUB_SCREW_R, a)
        m -= cyl(WOOD_D, Z_FL0 - 1, Z_FLOOR0 + 1, x, y, seg=32)
        m -= Manifold.cylinder((WOOD_HEAD - WOOD_D) / 2 + 0.01, WOOD_HEAD / 2, WOOD_D / 2, 48).translate(
            (x, y, Z_FL0 - 0.01))
    return m


def sleeve(x=0.0, y=0.0, z=0.0):
    """Top hat: flange (the pan rests on it) + tube through the pan's roof up to the floor. Flange on the bed."""
    t = Z_FLOOR0 - Z_HEAD
    return (cyl(FLANGE_D, z, z + FLANGE_T, x, y, seg=40) + cyl(SLEEVE_D, z + FLANGE_T - 0.01, z + FLANGE_T + t, x, y, seg=32)
            - cyl(SLEEVE_ID, z - 1, z + FLANGE_T + t + 1, x, y, seg=24))


def sleeves():
    return union([sleeve(*at_deg(SUPPORT_R, a), Z_HEAD - FLANGE_T) for a in SUPPORTS])


def pan():
    """The underside: a plate with walls round the gears (open where the arm goes out), up over the base's
    walls. Hangs on 3 M3 screws through its bosses; push it up anywhere: the middle meets the flange after
    PRESS, and the grub in its boss has clicked the switch on the way. Printed plate down."""
    inn, out = outline(0.0), outline(PAN_WALL)
    m = Manifold.batch_hull([prism(outline(PAN_WALL - 0.6), Z_PAN0, Z_PAN0 + 0.01),
                             prism(out, Z_PAN0 + 0.6, Z_PAN0 + 0.61)])  # a 0.6 chamfer round the bottom edge
    m += prism(out, Z_PAN0 + 0.6, Z_PANW) - prism(inn, Z_PAN1, Z_PANW + 1)
    m -= prism(pie(OPEN0, OPEN1), Z_PAN1 + 0.01, Z_PANW + 1)  # the arm's opening
    for a in SUPPORTS:
        x, y = at_deg(SUPPORT_R, a)
        m += cyl(SUPPORT_D, Z_PAN1 - 0.01, Z_FLOOR0 - SUPPORT_PLAY, x, y, seg=40)
        m -= cyl(SLEEVE_D + 0.6, Z_PAN0 - 1, Z_FLOOR0, x, y, seg=32)  # round the sleeve's tube
        m -= cyl(FLANGE_D + 0.8, Z_PAN0 - 1, Z_HEAD, x, y, seg=40)  # a tube up to the flange (PH1 screwdriver)
    m += at_sw(cyl(PAN_BOSS_D, Z_PAN1 - 0.01, Z_BOSS1, seg=48))
    return m - at_sw(cyl(2.6, Z_PAN0 - 1, Z_BOSS1 + 1, seg=24))  # the grub cuts its own thread


def rotor_local():
    """Ring gear + bearing seat + arm + saddle, arm along +x. Printed as it hangs (bottom on the bed). The
    ledge on top sits ON the outer race (the bearing goes in from below). Teeth only where the pinion can meet
    the ring; a smooth drum where you can see it through the opening."""
    rs = hole(BRG_OD, -0.25) / 2  # the seat: 64.9 for the 6810's 64.97 (owner 12-08: 65.40 spun free)
    teeth = pie(*TEETH)
    ring2d = (gear(Z_RING) ^ teeth) + (CrossSection.circle(TIP_R, 2 * SEG) - teeth)
    ring = prism(ring2d, Z_BOT, Z_TOP)
    x_in = ARM_R - SAD_L / 2  # the inner lip's saddle-side face
    arm = prism(CrossSection([ccw([(30.0, -ARM_W0 / 2), (x_in - LIP_T, -ARM_W1 / 2), (x_in - LIP_T, ARM_W1 / 2),
                                   (30.0, ARM_W0 / 2)])]), Z_BOT, Z_TOP)
    zc = Z_TOP - SAD_R
    x0, x1 = x_in - LIP_T, ARM_R + SAD_L / 2 + LIP_T
    plan = prism(CrossSection.square((x1 - x0, SAD_W), True).translate(((x0 + x1) / 2, 0)), Z_BOT, Z_TOP + LIP_IN + 1)
    saddle = plan ^ xcyl(SAD_R, x0 - 1, x1 + 1, zc)
    saddle += (plan ^ box(x0, x_in, -SAD_W, SAD_W, Z_BOT, 0)) ^ xcyl(SAD_R + LIP_IN, x0 - 1, x1 + 1, zc)
    saddle += (plan ^ box(x1 - LIP_T, x1, -SAD_W, SAD_W, Z_BOT, 0)) ^ xcyl(SAD_R + LIP_OUT, x0 - 1, x1 + 1, zc)
    m = ring + arm + saddle
    m -= cyl(2 * rs, Z_BOT - 1, Z_BRG1)  # bearing seat, open at the bottom
    m -= cyl(BRG_OUT_EDGE + 0.4, Z_BRG1 - 0.01, Z_TOP + 1)  # the ledge reaches in over the outer race's metal only
    tip = hole(BRG_OD, -0.25) / 2
    rib = cyl(CRUSH_D, Z_BOT + 1.0, Z_BRG1, seg=16)  # lead-in at the bottom
    m += union([polar(rib, tip + CRUSH_D / 2, 11.25 + i * 360 / CRUSH_N) for i in range(CRUSH_N)])
    m -= cyl(hole(MAG_D, 0.1), Z_TOP - MAG_T - 0.2, Z_TOP + 1, MAG_R, 0, seg=32)
    return m


def pinion_local():
    """16 teeth on the motor's shaft; double-D bore, snug (push on, a drop of CA: no bearing near it)."""
    z0, z1 = Z_FLOOR0 - SHAFT_L, Z_FLOOR0 - 4.1
    g = prism(gear(Z_PIN), z0, z1)
    bore = cyl(hole(5.0, 0.0), z0 - 1, z1 + 1, seg=48) ^ box(-5, 5, -(3.0 + HOLE_ADD) / 2, (3.0 + HOLE_ADD) / 2, z0 - 1, z1 + 1)
    return g - bore


# ── bought parts (stand-ins) ─────────────────────────────────────────────────────────────────────────────
def bearing():
    m = annulus(BRG_ID / 2 + 0.02, BRG_OD / 2 - 0.02, Z_BRG0 + 0.02, Z_BRG1 - 0.02)
    shield = annulus(BRG_IN_EDGE / 2 + 0.05, BRG_OUT_EDGE / 2 - 0.05, 0, 1)
    return m - shield.translate((0, 0, Z_BRG1 - 0.32)) - shield.translate((0, 0, Z_BRG0 - 0.68))


def motor():
    """28BYJ-48: face (and ears) on the floor's underside, can up through it, shaft down. (metal, cover)"""
    z = Z_FLOOR0
    can = cyl(CAN_D - 0.2, z, z + CAN_H, *CAN_XY)
    ears = obox(CAN_XY[0], CAN_XY[1], MOTOR_AT + 90, EAR_SPAN / 2, 3.4, z - 0.8, z)
    for e in EARS:
        ears += cyl(7.0, z - 0.8, z, *e, seg=32)
        ears -= cyl(4.2, z - 2, z + 1, *e, seg=24)
    shaft = cyl(9.0, z - 1.5, z, *SHAFT_XY, seg=48)
    shaft += cyl(5.0, z - 4.0, z - 1.5, *SHAFT_XY, seg=48)
    shaft += cyl(5.0, z - SHAFT_L, z - 4.0, *SHAFT_XY, seg=48) ^ obox(*SHAFT_XY, 0, 3, 1.5, z - SHAFT_L - 1, z)
    cover_c = CAN_XY - 14.5 * U
    cover = obox(cover_c[0], cover_c[1], MOTOR_AT, 2.5, 7.3, z + 1.0, z + 17.0)
    return can + ears + shaft, cover


def switch():
    """Omron D2F upside down: plunger down on the axis, pins up through the floor's slot."""
    bx0, bx1 = -SW_PLUNGER, SW_L - SW_PLUNGER
    m = box(bx0, bx1, -SW_W / 2, SW_W / 2, Z_SWF, Z_SW1) + box(-0.6, 0.6, -1.45, 1.45, PL_TIP, Z_SWF + 0.01)
    for px in (-5.08, 0.0, 5.08):
        m += box(SW_PC + px - 0.45, SW_PC + px + 0.45, -0.2, 0.2, Z_SW1 - 0.01, Z_FLOOR1 + 1.5)
    return at_sw(m)


def grub():
    return cyl(2.55, Z_GRUB0, Z_GRUB1, *SW_XY, seg=24)


def magnet_local():
    return cyl(MAG_D, Z_TOP - MAG_T - 0.15, Z_TOP - 0.15, MAG_R, 0, seg=32)


def felt_local():
    x_in = ARM_R - SAD_L / 2
    zc = Z_TOP - SAD_R
    pad = box(x_in + 0.3, ARM_R + SAD_L / 2 - 0.3, -SAD_W / 2 + 4, SAD_W / 2 - 4, Z_BOT, 0)
    return (pad ^ xcyl(SAD_R + FELT_T, x_in, ARM_R + SAD_L, zc)) - xcyl(SAD_R + 0.01, x_in - 1, ARM_R + SAD_L, zc)


def phones_local():
    """Momentum 4 stand-in (as in the concept renders): the band's inside rests on the felt; cups across the arm."""
    band_r, band_t, band_w = 85.0, 12.0, 30.0
    cup, cup_x, cup_z = (16.0, 31.0, 39.0), 75.0, -42.0
    sec = CrossSection.circle(1.0, 48).scale((band_t / 2, band_w / 2)).translate((band_r, 0))
    m = Manifold.revolve(sec, 96, 180.0).rotate((90, 0, 0))
    for s in (1, -1):
        m += Manifold.cylinder(14.0, 1.0, 1.0, 48).scale((band_t / 2, band_w / 2, 1)).translate((s * band_r, 0, -14))
        m += Manifold.sphere(1.0, 48).scale(cup).translate((s * cup_x, 0, cup_z))
    top = Z_TOP + FELT_T + 0.1  # facets
    return m.translate((0, 0, -(band_r - band_t / 2))).rotate((0, 0, 90)).translate((ARM_R, 0, top))


def boards():
    """XIAO (in its cradle), ULN2003 board (taped), the A3144 in the floor, the XIAO's antenna (taped)."""
    xx, xy = XIAO_XY
    xw, xl = XIAO_W / 2, XIAO_L / 2
    z = Z_XIAO
    xiao = box(xx - xw, xx + xw, xy - xl, xy + xl, z, z + XIAO_T)
    xparts = box(xx - 6, xx + 6, xy - 8, xy + 4, z + XIAO_T, z + XIAO_T + 2.4)  # shield can
    xparts += box(xx - 4.5, xx + 4.5, xy + xl - 6.3, xy + xl + 1.0, z + XIAO_T, z + XIAO_T + 3.2)  # USB-C
    ux, uy = ULN_AT
    uw, uh = ULN_SIZE[0] / 2, ULN_SIZE[1] / 2
    z0 = Z_FLOOR1 + 1.0  # on 1 mm foam tape
    uln = box(ux - uw, ux + uw, uy - uh, uy + uh, z0, z0 + 1.6)
    uparts = box(ux - uw + 0.5, ux - uw + 6.3, uy - 6.5, uy + 6.5, z0 + 1.6, z0 + 8.6)  # JST-XH 5 pin
    uparts += box(ux - 3, ux + 3, uy - 5, uy + 5, z0 + 1.6, z0 + 3.2)  # ULN2003 (SO-16)
    uparts += box(ux + uw - 3.2, ux + uw - 0.7, uy - 7.6, uy + 7.6, z0 + 1.6, z0 + 10.1)  # IN1–IN4, −, + pins
    hx, hy = HALL_XY
    hall = obox(hx, hy, ARM_PARK + 90, HALL_HEAD[0] / 2, HALL_HEAD[1] / 2, Z_FLOOR0 + 0.05, Z_FLOOR0 + 0.05 + HALL_HEAD[2])
    hall += obox(hx, hy, ARM_PARK + 90, 1.6, 0.4, Z_FLOOR0 + 1.55, Z_FLOOR1 + 4.0)  # its legs, up through the hole
    ax, ay = ANT_AT
    ant = obox(ax, ay, ANT_DEG, ANT_SIZE[0] / 2, ANT_SIZE[1] / 2, Z_FLOOR1 + 0.05, Z_FLOOR1 + 0.35)
    return {"xiao": xiao, "xiao_parts": xparts, "uln": uln, "uln_parts": uparts, "hall": hall, "antenna": ant}


def screws():
    """M3 x 10 motor (heads under the ears, nuts on top), M3 x 10 the pan's (up in its tubes, clamping the
    sleeves to the floor), 3 x 4 x 40 countersunk wood screws through the hub and the floor into the desk."""
    s, nuts = Manifold(), Manifold()
    for e in EARS:
        s += cyl(5.5, Z_FLOOR0 - 0.8 - 1.65, Z_FLOOR0 - 0.8, *e, seg=24) + cyl(2.9, Z_FLOOR0 - 0.81, Z_FLOOR0 - 0.8 + 8.35, *e, seg=16)
        nuts += Manifold.cylinder(2.4, 3.15, 3.15, 6).rotate((0, 0, (math.degrees(math.atan2(T[1], T[0])) - 30) % 60)).translate((e[0], e[1], Z_FLOOR1))  # a flat on the rib - cyl(3.0, Z_FLOOR1 - 1, Z_FLOOR1 + 3, *e, seg=16)
    for a in SUPPORTS:
        x, y = at_deg(SUPPORT_R, a)
        zh = Z_HEAD - FLANGE_T  # the head's top, under the sleeve's flange
        s += cyl(5.5, zh - 1.65, zh, x, y, seg=24) + cyl(2.9, zh - 0.01, zh + 10.0, x, y, seg=16)
    wood = Manifold()
    for a in HUB_SCREWS:
        x, y = at_deg(HUB_SCREW_R, a)
        wood += Manifold.cylinder((WOOD_HEAD - WOOD_D) / 2, WOOD_HEAD / 2 - 0.1, 2.0, 32).translate((x, y, Z_FL0 + 0.05))
        wood += cyl(3.9, Z_FL0 + 2.0, Z_FL0 + WOOD_L, x, y, seg=16)
    return s, nuts, wood


# ── poses ────────────────────────────────────────────────────────────────────────────────────────────────
def pose(arm_deg):
    """The moving parts with the arm at arm_deg."""
    r = rotor_local()
    return {"rotor": r.rotate((0, 0, arm_deg)), "magnet": magnet_local().rotate((0, 0, arm_deg)),
            "felt": felt_local().rotate((0, 0, arm_deg)), "phones": phones_local().rotate((0, 0, arm_deg)),
            "pinion": pinion_local().rotate((0, 0, pinion_phase(arm_deg))).translate((SHAFT_XY[0], SHAFT_XY[1], 0))}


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


def tilted(m, pivot_xy, axis_xy, lift_at, lift):
    """m rotated about a horizontal axis through pivot (z = Z_PAN0) so that the point lift_at rises by lift."""
    p = np.array([pivot_xy[0], pivot_xy[1], Z_HEAD])  # the screw head in the support's tube
    a = np.array([axis_xy[0], axis_xy[1], 0.0])
    a /= np.linalg.norm(a)
    q = np.array([lift_at[0], lift_at[1], Z_PAN0]) - p
    d = np.cross(a, q)  # the direction the lifted point moves for a positive turn
    ang = lift / np.linalg.norm(q - a * a.dot(q)) * (1 if d[2] > 0 else -1)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    r = np.eye(3) + math.sin(ang) * k + (1 - math.cos(ang)) * k @ k
    mat = np.hstack([r, (p - r @ p).reshape(3, 1)])
    return m.transform(mat)


def press_poses(p):
    """The pan pushed up, straight or tipped: over one support (pushed on the far side of it: the other two
    lift) or over two (pushed near the third, which lifts). Each tip goes until the first thing meets: the boss
    under the web (the stop), the floor under the hub's flange, the rotor, or a support's boss under the base's
    floor. Returns {name: (pan, rise of the middle, what stopped it)}."""
    out = {"straight": (p.translate((0, 0, PRESS)), PRESS, "the stop")}
    sw = np.array(SW_XY)
    sup = [at_deg(SUPPORT_R, a) for a in SUPPORTS]
    rim = np.array(outline(0.0).to_polygons()[0])
    ang = np.degrees(np.arctan2(rim[:, 1], rim[:, 0]))
    under_arm = rim[(ang > OPEN0) & (ang < OPEN1)]  # the pan's edge under the arm's way out
    tips = []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        tips.append((f"pushed near the {SUPPORTS[i]:.0f}° support", sup[j], sup[k] - sup[j]))
        tips.append((f"pushed opposite the {SUPPORTS[i]:.0f}° support", sup[i], np.array([-sup[i][1], sup[i][0]])))
    for name, a, u in tips:
        u = u / np.linalg.norm(u)
        sd = lambda x: (np.asarray(x, float) - a) @ np.array([-u[1], u[0]])  # noqa: E731
        sgn = 1 if sd(sw) > 0 else -1
        s = lambda x: sgn * sd(x)  # noqa: E731  (distance from the axis, + on the switch's side)
        d = s(sw)
        limits = {"the stop": PRESS / (d + PAN_BOSS_D / 2),
                  "the rotor or the hub": ROTOR_GAP / max([s((0, 0)) + TIP_R] + [s(q) for q in under_arm]),
                  "the walls (sideways)": PAN_PLAY / (Z_PANW - Z_HEAD)}
        for m, q in zip(SUPPORTS, sup):
            if s(q) > 1:
                limits[f"the {m:.0f}° support's boss"] = SUPPORT_PLAY / s(q)
        why = min(limits, key=limits.get)
        rise = limits[why] * d * 0.999
        out[name] = (tilted(p, a, u, sw, rise), rise, why)
    return out


# ── checks + files ───────────────────────────────────────────────────────────────────────────────────────
def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    adir = os.path.join(out, "assembly")
    os.makedirs(adir, exist_ok=True)
    metal, cover = motor()
    sc, nuts, wood = screws()
    fixed = {"base": base(), "hub": hub(), "pan": pan(), "bearing": bearing(), "motor": metal, "motor_cover": cover,
             "switch": switch(), "grub": grub(), "sleeves": sleeves(), "screws": sc, "nuts": nuts, "wood_screws": wood, **boards()}
    poses = {"out": pose(ARM_OUT), "park": pose(ARM_PARK)}
    world = scene()
    for n, m in fixed.items():
        tm(m).export(os.path.join(adir, f"{n}.stl"))
    for p, parts in poses.items():
        for n, m in parts.items():
            tm(m).export(os.path.join(adir, f"{n}-{p}.stl"))
    for n, m in world.items():
        tm(m).export(os.path.join(adir, f"{n}.stl"))

    # ── print files, each the way it prints (no supports), scaled for the printer's shrink like the knob's ──
    pdir = os.path.join(out, "print")
    os.makedirs(pdir, exist_ok=True)
    prints = {
        "hanger-base": fixed["base"],                                     # floor on the bed
        "hanger-hub": fixed["hub"],                                       # flange on the bed
        "hanger-pan": fixed["pan"],                                       # the bottom on the bed (iron it)
        "hanger-rotor": rotor_local().rotate((0, 0, 45)),                 # as it hangs, diagonal: 26 cm long
        "hanger-pinion": pinion_local(),
        "hanger-sleeves": union([sleeve(dx) for dx in (-11.0, 0.0, 11.0)]),  # 3 top hats, flange down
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

    # ── overlaps: every pair, in both poses (mm³; touching = 0). Meant: crush ribs, screws in plastic ──
    meant = {("hub", "bearing"), ("rotor", "bearing"), ("pan", "grub"), ("base", "screws"), ("motor", "nuts"),
             ("motor", "screws"), ("pinion", "motor"), ("motor", "motor_cover"), ("nuts", "screws"),
             ("sleeves", "screws")}
    checks = {}
    for p, moving in poses.items():
        parts = {**fixed, **moving}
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
            for n in ("rotor", "phones", "felt"):
                v = round((world[k] ^ moving[n]).volume(), 2)
                if v:
                    checks[f"{p}: {k} vs {n}"] = v
    # the swing, every 5°: the arm, the headphones and the pinion against everything that stands still
    still = union([fixed[k] for k in ("base", "hub", "pan", "motor", "screws", "nuts", "wood_screws")])
    sweep_hits = []
    for a in list(np.arange(ARM_OUT - STOP_EXTRA, ARM_PARK + STOP_EXTRA, 5.0)) + [ARM_PARK + STOP_EXTRA]:
        mv = pose(a)
        arm_v = (mv["rotor"] ^ still).volume()
        ph_v = (mv["phones"] ^ (still + world["desk"] + world["legs"])).volume()
        mesh_v = (mv["pinion"] ^ mv["rotor"]).volume()
        if arm_v > 0.01 or ph_v > 0.01 or mesh_v > 0.01:
            sweep_hits.append({"deg": round(float(a), 1), "arm": round(arm_v, 2), "phones": round(ph_v, 2), "gears": round(mesh_v, 3)})
    checks["swing: hits (arm / headphones / gear teeth), every 5°"] = sweep_hits or 0
    # the press: the pan pushed up, straight and tipped, must touch nothing but the flange (and its own screws)
    press_hits, no_click = {}, {}
    click_at = PL_OP - Z_GRUB1  # the middle's rise at which the grub clicks the switch
    for name, (pp, rise, why) in press_poses(fixed["pan"]).items():
        if rise < click_at + 0.05:
            no_click[name] = f"stopped by {why}: the middle rises {rise:.2f}, the click needs {click_at:.2f}"
        for p, moving in poses.items():
            for k, m in {**{k: fixed[k] for k in ("base", "hub", "motor", "nuts", "wood_screws", "switch")},
                         "rotor": moving["rotor"], "pinion": moving["pinion"]}.items():
                v = round((pp ^ m).volume(), 2)
                if v > 0.01:
                    press_hits[f"{name}, {p}: pan vs {k}"] = v
    checks["press anywhere: hits"] = press_hits or 0
    checks["press: where it does not click (info)"] = no_click or "clicks everywhere"

    # the click: pushed to the stop, the grub has pushed the plunger past its click point (0.1–0.5: D2F over-travel)
    pressed_tip = Z_GRUB1 + PRESS
    press = {"travel_in_the_middle_mm": PRESS, "plunger_free_gap_at_rest_mm": round(PL_TIP - Z_GRUB1, 2),
             "past_click_at_stop_mm (0.1–0.5)": round(pressed_tip - PL_OP, 3),
             "grub_bottom_above_the_pan's_face_mm": round(Z_GRUB0 - Z_PAN0, 2)}

    # wires: straight distance between their ends + 40 mm slack, rounded up to 10 (cut them this long)
    xx, xy = XIAO_XY
    xpad = {"left": xx - 7.6, "right": xx + 7.6}
    py_ = lambda i: xy + XIAO_L / 2 - 3.0 - 2.54 * i  # pad i from the USB end  # noqa: E731
    ux, uy = ULN_AT
    ends = {"switch COM/NO -> D10/GND": (SW_XY, (xpad["right"], py_(3))),
            "A3144 VCC / GND / OUT -> 5V / GND / D5": (HALL_XY, (xpad["right"], py_(0.5))),
            "ULN IN1–IN4 -> D1–D4 (ribbon)": ((ux + ULN_SIZE[0] / 2 - 2, uy), (xpad["left"], py_(2.5))),
            "ULN + / − -> 5V / GND": ((ux + ULN_SIZE[0] / 2 - 2, uy + 7), (xpad["right"], py_(0.5)))}
    wires = {k: int(math.ceil((math.dist(a_, b_) + 40) / 10) * 10) for k, (a_, b_) in ends.items()}

    def at(deg, r):
        x, y = PIVOT[0] + r * math.cos(math.radians(deg)), PIVOT[1] + r * math.sin(math.radians(deg))
        return {"x_from_middle": round(x), "in_front_of_edge": round(-DESK_D / 2 - y)}

    bb = fixed["pan"].bounding_box()
    info = {
        "checks": checks,
        "height_below_desk_mm": {"floor": TRAY_H, "rotor_bottom": round(-Z_BOT, 1), "pan (the bottom of it all)": round(-Z_PAN0, 1)},
        "puck_mm (x, y)": [round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1)],
        "v1_tray_mm (x, y)": [194.0, 130.0],
        "footprint_vs_v1": f"{round(100 * outline(PAN_WALL).area() / (194 * 130 - (4 - math.pi) * 16 ** 2))} %",
        "swing_deg": ARM_PARK - ARM_OUT,
        "pan_opening_deg": [round(OPEN0, 1), round(OPEN1, 1)],
        "ring_teeth_rotor_frame_deg": [round(TEETH[0], 1), round(TEETH[1], 1)],
        "saddle": {"out": at(ARM_OUT, ARM_R), "parked": at(ARM_PARK, ARM_R)},
        "gears": {"ratio": round(Z_RING / Z_PIN, 3), "module": MODULE, "centre_distance_mm": round(CD, 2),
                  "steps_per_deg (firmware)": round(STEPS_PER_DEG, 3),
                  "steps_for_the_swing": round(STEPS_PER_DEG * (ARM_PARK - ARM_OUT))},
        "torque_Nm": {"motor (datasheet, >)": 0.034, "at the arm": round(0.034 * Z_RING / Z_PIN, 3),
                      "headphones' weight x reach (the bearing takes this, not the motor)": round(0.3 * 9.81 * ARM_R / 1000, 2)},
        "press": press,
        "wires_mm": wires,
        "wood_screw_into_the_desk_mm": round(Z_FL0 + WOOD_L, 1),
        "print_files": printed,
    }
    with open(os.path.join(out, "info.json"), "w") as f:
        json.dump(info, f, indent=1)
    write_specs(out, list(fixed), list(world))
    print(json.dumps(info, indent=1))


def write_specs(out, fixed_names, world_names):
    a = "/out/assembly/"
    common = {"out": "/renders", "bg": "#e9ecef", "exposure": 1.35, "shadowBias": -0.0004, "normalBias": 0.4}

    def hanger(p, skip=(), phones=True):
        parts = [{"file": a + f"{n}.stl", "color": COLOURS[n]} for n in fixed_names if n not in skip]
        return parts + [{"file": a + f"{n}-{p}.stl", "color": COLOURS[n]}
                        for n in ("rotor", "magnet", "felt", "pinion") + (("phones",) if phones else ())]

    world = [{"file": a + f"{n}.stl", "color": COLOURS[n]} for n in world_names]
    low = {"dir": [0.45, -1.0, -0.12], "zoom": 0.2, "target": [-40.0, -150.0, -90.0], "ground": False}
    # from the chair: eyes ~450 above the desk, 600 back from the edge, in the middle
    eye = np.array([-PIVOT[0], -DESK_D / 2 - 600 - PIVOT[1], DESK_T + 450.0])
    tgt = np.array([-160.0, -205.0, -40.0])
    chair = {"dir": [round(float(v), 3) for v in (eye - tgt) / np.linalg.norm(eye - tgt)], "zoom": 0.27,
             "target": tgt.tolist(), "ground": False}
    inside_skip = ("pan", "wood_screws", "screws")
    specs = {
        "desk": dict(common, size=[1600, 1100], shadow=500, parts=world + hanger("out"),
                     views=[dict(low, name="desk-out"), dict(chair, name="chair-out")]),
        "desk-park": dict(common, size=[1600, 1100], shadow=500, parts=world + hanger("park"),
                          views=[dict(low, name="desk-parked"), dict(chair, name="chair-parked")]),
        "below": dict(common, size=[1500, 1100], shadow=160, parts=hanger("out", phones=False), views=[
            {"name": "below", "dir": [0.55, -0.75, -0.9], "zoom": 0.5, "target": [20.0, -30.0, -30.0], "ground": False},
            {"name": "side", "dir": [-0.35, -1.0, -0.2], "zoom": 0.36, "target": [-5.0, 5.0, -18.0], "ground": False}]),
        "gears": dict(common, size=[1500, 1100], shadow=160, parts=hanger("park", phones=False, skip=inside_skip), views=[
            {"name": "gears", "dir": [0.3, -0.6, -1.0], "zoom": 0.38, "target": [-5.0, 5.0, -25.0], "ground": False}]),
        "inside": dict(common, size=[1500, 1100], shadow=160, parts=hanger("park", phones=False, skip=("wood_screws",)), views=[
            {"name": "inside", "dir": [0.0, -0.35, 1.0], "up": [0, 1, 0], "zoom": 0.36, "target": [-5.0, 5.0, -10.0], "ground": False}]),
        "cutaway": dict(common, size=[1500, 1000], shadow=160, parts=hanger("park", phones=False, skip=(
            "xiao", "xiao_parts", "uln", "uln_parts", "antenna")), views=[
            {"name": "cutaway", "dir": [-0.7, -0.7, 0.12], "zoom": 0.4, "target": [-5.0, 5.0, -17.0], "ground": False,
             "section": {"normal": [0.7071, 0.7071, 0.0], "at": 0.0}}]),
    }
    # exploded: the base's insides go up, the stack under it comes down, in the order it goes together
    ex = {"base": 0, "motor": -45, "motor_cover": -45, "nuts": 25, "switch": -25, "hub": -70, "bearing": -95,
          "rotor": -110, "magnet": -100, "felt": -100, "pinion": -70, "pan": -150, "grub": -175, "sleeves": -165, "screws": 0,
          "wood_screws": -200, "xiao": 25, "xiao_parts": 25, "uln": 25, "uln_parts": 25, "hall": 25, "antenna": 25}
    parts = []
    for n in fixed_names:
        if n in ex and n != "screws":
            parts.append({"file": a + f"{n}.stl", "color": COLOURS[n], "offset": [0, 0, ex[n]]})
    for n in ("rotor", "magnet", "felt", "pinion"):
        parts.append({"file": a + f"{n}-park.stl", "color": COLOURS[n], "offset": [0, 0, ex[n]]})
    specs["exploded"] = dict(common, size=[1500, 1500], shadow=220, parts=parts, views=[
        {"name": "exploded", "dir": [-0.5, -1.0, 0.42], "zoom": 0.9, "target": [10.0, 10.0, -95.0], "ground": False}])
    for k, s in specs.items():
        with open(os.path.join(out, f"spec-{k}.json"), "w") as f:
            json.dump(s, f)


if __name__ == "__main__":
    main()
