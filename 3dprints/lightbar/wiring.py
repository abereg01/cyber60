#!/usr/bin/env python3
"""The light bar's wires, in the pod: real routes, real thicknesses, and a check that every one of them fits.

    python3 wiring.py OUTDIR        (in the cadtools image, after lightbar.py; build.sh runs it)

Reads OUTDIR/assembly (lightbar.py: the pod, cap, window, tubes, clamp and info.json with the positions) and draws
the boards as they sit (the guide's chapters 5-9: power block, C3-Zero back to back with the level-shifter board,
the radar and the strip's end in and at the pod; since 2026-12-04 the USB-C board in the middle of the bar, in her
cable channel behind the strip's web), then 17 wires between their real pads: four of them run 0.4 m along the
channel from the middle to the pod. Each wire is a centre line through waypoints with round bends, swept with its outside diameter (the knob's
wiring.py does the geometry: imported, not copied).

The check (OUTDIR/wiring/report.json): every wire against every part and board (it may touch what it is soldered
to, within its last few mm), and every wire against every other wire. Writes wires.json (centre lines, colours,
lengths, cut lengths: the light bar's films read it) and one STL per wire and board.

Coordinates as lightbar.py: the bar's axis = x (the pod at -x), -y towards you, z up; the light faces 225 degrees
in the (y, z) section. Positions only the real parts can settle are marked ASSUMED.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np
import trimesh
from shapely.geometry import LineString
from shapely.ops import unary_union

sys.path.insert(0, "/knob")                                   # the knob's wiring.py imports knob.py
_spec = importlib.util.spec_from_file_location("knob_wiring", "/knob/wiring.py")
KW = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(KW)
path, join, tube, to_manifold, trim, length, where, bb_near = (KW.path, KW.join, KW.tube, KW.to_manifold, KW.trim,
                                                               KW.length, KW.where, KW.bb_near)

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
AS = f"{OUT}/assembly"
I = json.load(open(f"{AS}/info.json"))
OD22, OD28 = 1.6, 0.9          # 22 AWG silicone (power), 28 AWG hookup wire (signals, small power)
COL = {"red": "#c62828", "black": "#1b1b1b", "yellow": "#e6c229", "green": "#2e9b5f", "grey": "#b9c0c7",
       "purple": "#7b4fb0", "blue": "#1f6fd1", "white": "#f2f2f2", "board": "#2f6b3a", "perf": "#c9a46a", "chip": "#1d1f22", "metal": "#b8bcc2",
       "strip": "#f4f1e8", "led": "#fafafa", "cap470": "#2a4f9a", "fuse": "#e3b23c", "radar": "#25563a",
       "pin": "#d4a72c", "solder": "#c9ccd1"}


# ── frames: u along an angle in the (y, z) section, v across it ─────────────────────────────────────────────────
def UV(a):
    a = math.radians(a)
    return np.array([0.0, math.cos(a), math.sin(a)]), np.array([0.0, -math.sin(a), math.cos(a)])


U5, V5 = UV(225)                          # square to the diffuser's flat: the C3 stack, the power block
UR, VR = UV(I["radar"]["aim"])            # the radar's frame (190)


def at(x, u, v, a=225):
    U, V = (U5, V5) if a == 225 else (UR, VR)
    return np.array([x, 0.0, 0.0]) + u * U + v * V


def box(x0, x1, u0, u1, v0, v1, a=225):
    """A box given in a frame (x along the bar, u, v), returned in bar coordinates."""
    U, V = (U5, V5) if a == 225 else (UR, VR)
    b = trimesh.creation.box(extents=[x1 - x0, u1 - u0, v1 - v0])
    b.apply_translation([(x0 + x1) / 2, (u0 + u1) / 2, (v0 + v1) / 2])
    M = np.eye(4)
    M[1:3, 1] = U[1:]
    M[1:3, 2] = V[1:]
    b.apply_transform(M)
    return b


def cyl(r, p0, p1, n=20):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    return trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=n)


# ── the boards (ASSUMED sizes from the parts' listings; check with a caliper) ───────────────────────────────────
c3x0, c3x1 = I["c3_x"]
fx0, fx1 = I["fuse_x"]
bx0, bx1 = I["bay_x"]
FACE, VOFF = I["radar"]["face"], I["radar"]["v_off"]
P2 = 2.54
parts = {}

# C3-Zero (23.5 x 18), components and USB-C on its front, which faces the back of the pod (-u); its USB-C points to
# the open end (only used for the first flash, on the bench: the power block is in front of it in the pod). Pads
# 5V GND 3V3 GP0..GP5 on the v = -9 edge, 21 20 19 18 10.. on the v = +9 edge (guide 7.3: seen from the back with the
# USB-C up, 5V... is the right row), pad 1 nearest the USB-C.
C3_PCB = (-4.0, -3.0)
parts["c3_board"] = box(c3x0, c3x0 + 23.5, *C3_PCB, -9, 9)
parts["c3_parts"] = trimesh.util.concatenate([
    box(c3x0 - 0.6, c3x0 + 7.3, -7.0, -4.0, -4.5, 4.5),                 # USB-C receptacle, 0.6 over the edge
    box(c3x0 + 9.5, c3x0 + 21.5, -5.2, -4.0, -6.5, 6.5)])                # the ESP32-C3 + its parts
C3_PAD = {n: at(c3x0 + 1.9 + k * P2, -3.5, -8.75) for k, n in enumerate(("5V", "GND", "3V3", "GP0", "GP1", "GP2", "GP3",
                                                                       "GP4", "GP5"))}
C3_PAD.update({n: at(c3x0 + 1.9 + k * P2, -3.5, 8.75) for k, n in enumerate(("GP21", "GP20", "GP19", "GP18"))})
parts["tape"] = box(c3x0 + 0.5, c3x0 + 23.0, -3.0, -2.0, -8, 8)

# level shifter: 7 x 12 holes (18 x 30), solder side against the tape, the 74AHCT125 on top (+u). Rows 1-12 from
# the open end, columns A-G from v = -7.62 (the C3's pad side).
SH_PCB = (-2.0, -0.4)
parts["shifter_board"] = box(c3x0, c3x1, *SH_PCB, -9, 9)


def hole(row, col, x0=c3x0):
    return x0 + 1.27 + (row - 1) * P2, (("ABCDEFG".index(col)) - 3) * P2


r3, r6 = hole(3, "A")[0], hole(6, "A")[0]
parts["shifter_parts"] = trimesh.util.concatenate([
    box(r3 - 0.4, r6 + 0.4, SH_PCB[1] + 0.5, SH_PCB[1] + 4.0, -9.65, 9.65),          # DIP-14 body, across the board
    box(hole(2, "A")[0] - 1.3, hole(2, "A")[0] + 1.3, SH_PCB[1], SH_PCB[1] + 5.0, -8.8, -3.8),   # C1 100 nF (A2-B2)
    box(hole(8, "A")[0] - 1.2, hole(8, "A")[0] + 1.2, SH_PCB[1], SH_PCB[1] + 6.5, -8.0, -4.8),   # R2 10 k, standing
    box(hole(7, "C")[0], hole(10, "C")[0], SH_PCB[1], SH_PCB[1] + 2.4, -3.75, -1.35)])          # R1 330, lying


def sh_hole(row, col):
    x, v = hole(row, col)
    return at(x, SH_PCB[1] + 0.45, v)


# power block: 7 x 4 holes (18 x 10) on the back side, parts towards the flat (+u). Rows 1-4 from the C3's end
# (row 1, +5 V, nearest the boards it feeds; rows 3-4, the inputs, nearest the USB-C); columns A-G from v = +7.62
# (so F and G, to the C3 and the shifter, are on the C3's pad side). The USB-C, radar and strip wires are lap-soldered
# on the rails underneath (-u, the back of the pod); the C3 and shifter wires go in from the top (+u).
PB_X0, PB_PCB = fx0 + 2.0, (-7.5, -5.9)
parts["power_board"] = box(PB_X0, PB_X0 + 10.2, *PB_PCB, -9, 9)


def pb(row, col, side=-1):
    x = PB_X0 + 1.27 + (4 - row) * P2
    v = (3 - "ABCDEFG".index(col)) * P2
    return at(x, (PB_PCB[0] - 0.45) if side < 0 else (PB_PCB[1] + 0.45), v)


parts["power_parts"] = trimesh.util.concatenate([
    box(pb(2, "A")[0] - 1.5, pb(1, "A")[0] + 1.5, PB_PCB[1], PB_PCB[1] + 11.5, 4.5, 9.0),     # F1 polyfuse, standing
    box(pb(4, "C")[0] - 1.0, pb(1, "C")[0] + 1.0, PB_PCB[1], PB_PCB[1] + 8.0, -1.5, 6.5),     # C2 470 uF, lying (8 x 9)
    box(pb(3, "D")[0] - 1.0, pb(2, "D")[0] + 1.0, PB_PCB[1], PB_PCB[1] + 5.0, -1.6, 1.6)])    # C3 100 nF

# USB-C board in the middle (Electrokit EKA-USB-C, from its drawing; placed by lightbar.py): 20 x 12 x 1.6 lying flat
# in her cable channel at x = 0, the jack (8.94 x 3.26 x 7.47) on top, pointing straight back (+y), 1.4 past the
# board's front edge. Pins VBUS GND CC1 D- D+ CC2 at 2.54 along x, 10.5 behind the front edge: all four wires
# soldered from the top (under the board the web is too close), behind the jack.
UM = I["usb_mid"]
UYB, UZB = UM["yb"], UM["zb"]
(UBW, UBD, UBT, UBO), (UJW, UJH, UJL) = UM["board"], UM["jack"]


def ybox(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
    return b


parts["usb_board"] = ybox(-UBW / 2, UBW / 2, UYB, UYB + UBD, UZB, UZB + UBT)
parts["usb_jack"] = ybox(-UJW / 2, UJW / 2, UYB + UBD + UBO - UJL, UYB + UBD + UBO, UZB + UBT, UZB + UBT + UJH)
USB_PIN = {n: (k - 2.5) * P2 for k, n in enumerate(("VBUS", "GND", "CC1", "D-", "D+", "CC2"))}
USB_PAD = lambda n, od: np.array([USB_PIN[n], UYB + UBD - 10.5, UZB + UBT + od / 2 + 0.05])

# radar: the board's antenna face on the frame (u = FACE), parts behind it; the 5-pin header (TX RX OUT GND VCC)
# along its open-end edge, pins cut short behind the board. ASSUMED: header at the open end, TX nearest the top.
parts["radar_board"] = box(bx0 + 0.2, bx1 - 0.2, FACE - 1.0, FACE, VOFF - 8, VOFF + 8, a=190)
parts["radar_parts"] = box(bx0 + 4.0, bx1 - 1.5, FACE - 3.5, FACE - 1.0, VOFF - 6.5, VOFF + 6.5, a=190)
RPIN = {n: (bx0 + 1.6, VOFF + (k - 2) * P2) for k, n in enumerate(("TX", "RX", "OUT", "GND", "VCC"))}
parts["radar_pins"] = trimesh.util.concatenate([
    box(x - 0.32, x + 0.32, FACE - 3.5, FACE - 1.0, v - 0.32, v + 0.32, a=190) for x, v in RPIN.values()] + [
    box(bx0 + 0.3, bx0 + 2.9, FACE - 3.5, FACE - 1.0, VOFF - 6.6, VOFF + 6.6, a=190)])   # header plastic


def rpin(n):
    x, v = RPIN[n]
    return at(x, FACE - 3.95, v, a=190)


# the strip's end in the tube: on the web, facing the diffuser; pads +5V DIN GND across it, 2 mm from its end
tube_m = trimesh.load(f"{AS}/tube.stl")
X_STRIP = -347.0                                  # ASSUMED: starts just past the pod's plug (-347.5)
_sec = tube_m.section(plane_origin=[X_STRIP + 10, 0, 0], plane_normal=[1, 0, 0])
_edges = unary_union([LineString(_sec.vertices[e.points][:, 1:]) for e in _sec.entities])
_hit = LineString([(-6.0, -6.0), (12.0, 12.0)]).intersection(_edges)   # from the diffuser's middle up the light's line
_pts = [np.array(g.coords[0]) for g in getattr(_hit, "geoms", [_hit])]
web = min(_pts, key=lambda q: np.linalg.norm(q - [-6.0, -6.0]))
WEB_D = float(np.dot(web, [-0.7071, -0.7071]))           # the web's face, along u (225)
parts["strip"] = box(X_STRIP, X_STRIP + 60, WEB_D, WEB_D + 0.3, -5.0, 5.0)        # on the web, LEDs to the diffuser
parts["leds"] = trimesh.util.concatenate([box(X_STRIP + 8.3 + k * 16.67 - 2.5, X_STRIP + 8.3 + k * 16.67 + 2.5,
                                              WEB_D + 0.3, WEB_D + 1.9, -2.5, 2.5) for k in range(3)])
STRIP_PAD = {n: at(X_STRIP + 2.0, WEB_D + 0.75, v) for n, v in (("5V", -3.2), ("DIN", 0.0), ("GND", 3.2))}

# the printed parts (tube = her end piece next to the pod; the USB wires also pass the 175 piece, her centre piece,
# the two joiners between them and the clamp's ring)
for n in ("pod", "cap", "window", "tube", "bar_n1", "bar_p1", "clamp_cam"):
    parts[n] = trimesh.load(f"{AS}/{n}.stl")
_j = trimesh.load(f"{AS}/bar_joints.stl")
parts["joints"] = _j.slice_plane([-60.0, 0, 0], [-1.0, 0, 0], cap=True)        # the two at -250 and -75
dif = trimesh.creation.box(extents=[700, 1.6, 22.0])     # the diffuser in its grooves (as lightbar.py draws it)
dif.apply_translation([0, I["diffuser_c"], 0])
dif.apply_transform(trimesh.transformations.rotation_matrix(math.radians(225), [1, 0, 0]))
parts["diffuser"] = dif

# ── the wires ────────────────────────────────────────────────────────────────────────────────────────────────────
WH = I["wire_hole"]
_wa = math.radians(WH["angle"])
HOLE = np.array([0.0, WH["y"], WH["z"]])
HOLE_T = np.array([0.0, math.cos(_wa), math.sin(_wa)])          # the slot's long side


def through(k):
    """Point k (-1, 0, 1) across the floor's wire hole, at x."""
    return lambda x: np.array([x, 0, 0]) + HOLE + k * 2.6 * HOLE_T


xf = I["x_disc0"]               # the floor's face, inside the pod (-352)
S = {}


def wire(name, cable, colour, od, ends, attach, *pts, r=1.5, skip=(3.0, 3.0)):
    S[name] = dict(cable=cable, colour=colour, od=od, ends=ends, attach=attach, skip=skip,
                   pts=path(*[np.asarray(p, float) for p in pts], r=r))


# Lanes (u, v in the 225 frame) where wires run along the pod, sorted so that none cross:
#   behind the C3 stack and the radar (the back of the pod): the strip's three, the radar's power
#   the gap along the C3's pad side (v = -10.4): C3 power, radar signals, the shifter's wires
BACK = {"strip_5v": (-11.0, -2.2), "strip_gnd": (-11.0, -0.4), "strip_din": (-8.5, -1.3),
        "radar_gnd": (-9.4, 1.8), "radar_vcc": (-9.4, 3.0)}
SIDE_V = -10.4


def lane(x, name):
    return at(x, *BACK[name])


# USB-C (middle) -> the pod, 2026-12-04: four wires along her cable channel behind the strip's web, out of it through
# the floor's second hole (lightbar.py: usb_wire_hole). In the channel: D+/D- (28 AWG, twist them) in a row just over
# the board, VBUS/GND (22 AWG) above them, clear of the joiners (they only line the channel's walls). In the
# floor's slot they lie in a row, D+ D- at its lower-back end, then VBUS GND. In the pod: D+ -> GP19, D- -> GP18
# along the gap beside the C3's other edge (v = +10.4, as before); VBUS, GND behind the boards to the power block's
# A3/A4 underneath.
WH2 = I["usb_wire_hole"]
_wa2 = math.radians(WH2["angle"])
HOLE2 = np.array([0.0, WH2["y"], WH2["z"]])
HOLE2_T = np.array([0.0, math.cos(_wa2), math.sin(_wa2)])
SLOT2 = {"usb_dp": -2.3, "usb_dn": -1.3, "usb_vbus": 0.05, "usb_gnd": 1.75}          # along the slot (mm)
CH = {"usb_dn": (6.0, UZB + UBT + 0.85), "usb_dp": (7.1, UZB + UBT + 0.85),               # channel lanes (y, z)
      "usb_gnd": (5.0, UZB + UBT + 3.7), "usb_vbus": (6.9, UZB + UBT + 2.3)}    # GND over VBUS, as in the slot
XCH = -322.0                                   # where they leave their lanes, down towards the floor's slot


def slot2(name, x):
    return np.array([x, 0, 0]) + HOLE2 + SLOT2[name] * HOLE2_T


def chan(name, x):
    return np.array([x, *CH[name]])


def usb_head(name, pin, od):
    pad = USB_PAD(pin, od)
    y, z = CH[name]
    return [pad, pad + [0, 0, 0.9], np.array([pad[0] - 2.0, y, z]), chan(name, pad[0] - 4.5)]


def usb_tail(name):
    return [chan(name, XCH), slot2(name, xf + 6.0), slot2(name, xf + 1.0), slot2(name, xf - 2.5)]


# D+ D- -> GP19, GP18 (D- ends first from this side, so it runs nearer the pads)
for n, gp, colour, u in (("D+", "GP19", "blue", -0.5), ("D-", "GP18", "white", -1.6)):   # USB colours: not the radar's
    nm = "usb_dp" if n == "D+" else "usb_dn"
    x = C3_PAD[gp][0]
    wire(nm, "usb_data", colour, OD28, ("usb", "c3"), ({"usb_board"}, {"c3_board"}),
         *usb_head(nm, n, OD28), *usb_tail(nm), at(xf - 7.0, u, 10.4), at(x + 1.2, u, 10.4), at(x, -3.5, 9.9),
         C3_PAD[gp], r=1.2)
# VBUS GND -> power block A3, A4 (underneath), 22 AWG, behind the boards
for n, row, colour, lane_uv in (("VBUS", 3, "red", (-8.4, 7.2)), ("GND", 4, "black", (-9.6, 6.0))):
    nm = "usb_vbus" if n == "VBUS" else "usb_gnd"
    wire(nm, nm, colour, OD22, ("usb", "power"), ({"usb_board"}, {"power_board"}),
         *usb_head(nm, n, OD22), *usb_tail(nm), at(xf - 7.0, *lane_uv), at(pb(row, "A")[0] + 2.0, *lane_uv),
         at(pb(row, "A")[0], -8.6, 7.62), pb(row, "A"), r=1.2)

# power block (top) -> C3 pads 5V, GND (F1, F4), 28 AWG, in the gap along the C3's pad side
C3_IN = lambda pad, u: [at(C3_PAD[pad][0] - 1.2, u, SIDE_V), at(C3_PAD[pad][0], -3.5, SIDE_V + 0.5), C3_PAD[pad]]
wire("c3_5v", "c3_power", "red", OD28, ("power", "c3"), ({"power_board"}, {"c3_board"}),
     pb(1, "F", 1), at(pb(1, "F")[0] + 1.0, -4.5, -8.0), at(fx1 - 0.5, -3.5, SIDE_V), *C3_IN("5V", -3.5))
wire("c3_gnd", "c3_power", "black", OD28, ("power", "c3"), ({"power_board"}, {"c3_board"}),
     pb(4, "F", 1), at(pb(4, "F")[0] + 1.3, -4.6, -7.4), at(pb(1, "F")[0], -4.6, -9.9), at(fx1, -4.5, SIDE_V),
     *C3_IN("GND", -4.5))

# power block (top) -> shifter A1 (+5V in, G1), D11 (GND in, G4): up the side gap to the shifter's top
A1 = sh_hole(1, "A")
wire("sh_5v", "shifter_power", "red", OD28, ("power", "shifter"), ({"power_board"}, {"shifter_board"}),
     pb(1, "G", 1), at(pb(1, "G")[0] + 1.2, -3.8, -9.4), at(fx1 + 0.8, 1.5, SIDE_V), at(A1[0] - 1.0, 1.5, SIDE_V),
     at(A1[0], 1.6, -8.4), at(A1[0], 1.3, -7.62), A1)
D11 = sh_hole(11, "D")
wire("sh_gnd", "shifter_power", "black", OD28, ("power", "shifter"), ({"power_board"}, {"shifter_board"}),
     pb(4, "G", 1), at(pb(4, "G")[0] + 1.3, -4.0, -9.6), at(pb(1, "G")[0], -1.0, SIDE_V), at(fx1 + 0.3, 3.0, SIDE_V),
     at(D11[0] - 1.5, 3.0, SIDE_V), at(D11[0], 3.0, -7.0), at(D11[0], 2.0, 0.0), D11)

# C3 GP0 -> shifter B9 (data in), over the radar's lanes
B9 = sh_hole(9, "B")
wire("data_in", "data_in", "yellow", OD28, ("c3", "shifter"), ({"c3_board"}, {"shifter_board"}),
     C3_PAD["GP0"], at(C3_PAD["GP0"][0], -3.5, SIDE_V), at(C3_PAD["GP0"][0] + 1.6, 0.6, SIDE_V),
     at(B9[0] + 1.0, 0.6, SIDE_V), at(B9[0] + 1.0, 1.5, -6.2), at(B9[0], 1.4, -5.08), B9)

# radar TX RX OUT -> C3 GP3 GP4 GP5: off the pins behind the radar, into the side gap one after the other (TX first,
# lowest lane, so the wire to the nearest pad never crosses another)
SIG = {"OUT": ("GP5", "purple", -3.5, -383.4), "RX": ("GP4", "grey", -2.4, -382.8), "TX": ("GP3", "green", -1.4, -382.2)}
for n, (gp, colour, u, xin) in SIG.items():
    p, (xp, vp) = rpin(n), RPIN[n]
    wire(f"radar_{n.lower()}", "radar_signal", colour, OD28, ("radar", "c3"), ({"radar_pins", "radar_board"}, {"c3_board"}),
         p, at(bx0 + 0.6, FACE - 5.0, vp, a=190), at(xin + 0.7, FACE - 5.0, vp, a=190), at(xin - 0.3, u, SIDE_V),
         at(C3_PAD[gp][0] + 1.2, u, SIDE_V), at(C3_PAD[gp][0], -3.5, SIDE_V + 0.5), C3_PAD[gp])

# radar GND VCC -> power block B4, B1 (underneath), behind the stack
for n, row in (("GND", 4), ("VCC", 1)):
    p, (xp, vp) = rpin(n), RPIN[n]
    nm = f"radar_{n.lower()}"
    end = [pb(row, "B")] if n == "VCC" else [at(pb(1, "B")[0], -10.8, 2.6), at(pb(4, "B")[0] + 1.3, -10.4, 3.8), pb(row, "B")]
    wire(nm, "radar_power", "black" if n == "GND" else "red", OD28, ("radar", "power"),
         ({"radar_pins", "radar_board"}, {"power_board"}),
         p, at(bx0 + 0.6, FACE - 5.0, vp, a=190), at(bx0 - 0.4, FACE - 8.0, vp, a=190), lane(c3x1 - 1.5, nm),
         lane(pb(1, "B")[0] + 2.5 + (n == "GND") * 1.0, nm), *end)

# the strip: 22 AWG +5V (E1) and GND (E4) from under the block, deep behind the stack; the yellow DIN from the
# shifter's C11, over the stack's end into a shallower lane above them (it can't drop between them). Behind the
# radar there is room: the three sort into the floor hole's order (+5V, DIN, GND), through it, onto the strip's pads
C11 = sh_hole(11, "C")
for n, k in (("5v", 1), ("din", 0), ("gnd", -1)):
    nm = f"strip_{n}"
    t = through(k)
    pad = STRIP_PAD[{"5v": "5V", "din": "DIN", "gnd": "GND"}[n]]
    if n == "din":
        head = [C11, at(C11[0], 0.9, -2.54), at(c3x1 + 0.6, 1.0, -1.6), at(c3x1 + 1.2, -8.5, -1.3)]
        attach0, od, colour, src = {"shifter_board"}, OD28, "yellow", "shifter"
    else:
        row = 1 if n == "5v" else 4
        head = [pb(row, "E"), at(pb(row, "E")[0] + 1.3, -9.4, BACK[nm][1])]
        attach0, od, colour, src = {"power_board"}, OD22, ("red" if n == "5v" else "black"), "power"
    wire(nm, nm, colour, od, (src, "strip"), (attach0, {"strip"}), *head,
         lane(bx0 + 4.0, nm), (lane(bx1, nm) + t(bx1)) / 2, t(xf - 4.0), t(xf + 1.5),   # turn in past the radar's parts
         pad + np.array([-1.6, 0, 0]) + 0.9 * U5, pad, r=1.2)

# ── check ────────────────────────────────────────────────────────────────────────────────────────────────────────
M = {n: to_manifold(m) for n, m in parts.items()}


def check(tight=0.15):
    bad, rows = [], []
    for name, w in S.items():
        body = to_manifold(tube(trim(w["pts"], *w["skip"]), w["od"]))
        seats = w["attach"][0] | w["attach"][1]
        for pn, pm in M.items():
            if not bb_near(body, pm, 1.0):
                continue
            vol = (body ^ pm).volume()
            gap = body.min_gap(pm, 1.0) if vol < 1e-3 else 0.0
            if vol > 1e-3 or (gap < tight and pn not in seats):
                r = dict(what=name, against=pn, overlap_mm3=round(vol, 3), gap_mm=round(gap, 2), seat=pn in seats,
                         where=where(body, pm) if vol > 1e-3 else None)
                (bad if vol > 1e-3 else rows).append(r)
    names = list(S)
    tubes = {n: to_manifold(tube(trim(S[n]["pts"], 4.0, 4.0), S[n]["od"])) for n in names}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if S[a]["cable"] == S[b]["cable"] or not bb_near(tubes[a], tubes[b], 0):
                continue
            vol = (tubes[a] ^ tubes[b]).volume()
            if vol > 1e-3:
                bad.append(dict(what=a, against=b, overlap_mm3=round(vol, 3), gap_mm=0.0, seat=False,
                                where=where(tubes[a], tubes[b])))
    return bad, rows


SLACK = {"strip_5v": 25, "strip_gnd": 25, "strip_din": 25,     # the strip's wires are fed through the hole first
         # the USB wires are soldered to the pod's boards while those hang out of the pod's open end (9.3)
         "usb_vbus": 60, "usb_gnd": 60, "usb_dp": 60, "usb_dn": 60}


def cut(S):
    out = {}
    for n, w in S.items():
        L = length(w["pts"])
        extra = SLACK.get(n, 15)
        out[n] = {"route_mm": round(L), "cut_mm": int(5 * math.ceil((L + 6 + extra) / 5)), "slack_mm": extra}
    return out


def main():
    bad, rows = check()
    d = f"{OUT}/wiring"
    os.makedirs(d, exist_ok=True)
    for n, w in S.items():
        tube(w["pts"], w["od"]).export(f"{d}/{n}.stl")
        if n.startswith("usb_"):           # the pod's picture frames itself on its parts: only the wires' pod end
            tube(w["pts"], w["od"]).slice_plane([-340.0, 0, 0], [-1.0, 0, 0], cap=True).export(f"{d}/{n}-pod.stl")
    PRINTED = ("pod", "cap", "window", "tube", "diffuser", "bar_n1", "bar_p1", "clamp_cam", "joints")
    for n, m in parts.items():
        if n not in PRINTED:
            m.export(f"{d}/{n}.stl")
    c = cut(S)
    json.dump({"strands": {n: {"cable": w["cable"], "colour": w["colour"], "od": w["od"], "from": w["ends"][0],
                               "to": w["ends"][1], "attach": [sorted(w["attach"][0]), sorted(w["attach"][1])],
                               "length_mm": round(length(w["pts"]), 1), "pts": np.round(w["pts"], 2).tolist()}
                           for n, w in S.items()},
               "boards": [n for n in parts if n not in PRINTED], "cut": c},
              open(f"{d}/wires.json", "w"), separators=(",", ":"))
    # a render of it (build.sh renders every OUTDIR/spec-*.json): the pod see-through, boards and wires in colour
    BOARD_COL = {"c3_board": COL["board"], "c3_parts": COL["chip"], "tape": "#c98a2a", "shifter_board": COL["perf"],
                 "shifter_parts": COL["chip"], "power_board": COL["perf"], "power_parts": COL["cap470"],
                 "usb_jack": COL["metal"], "usb_board": "#1f1f22", "radar_board": COL["radar"], "radar_parts": "#16351f",
                 "radar_pins": COL["pin"], "strip": COL["strip"], "leds": COL["led"]}
    F = lambda f, c, op=1.0: {"file": f, "color": c, "offset": [0.0, 0.0, 0.0], "opacity": op}
    parts_r = [F(f"/out/assembly/{n}.stl", "#2b2e33", op) for n, op in (("pod", 0.16), ("cap", 0.22), ("tube", 0.12),
                                                                         ("window", 0.5))]
    pod_boards = {n: c for n, c in BOARD_COL.items() if not n.startswith("usb_")}
    parts_r += [F(f"/out/wiring/{n}.stl", c) for n, c in pod_boards.items()]
    parts_r += [F(f"/out/wiring/{n}{'-pod' if n.startswith('usb_') else ''}.stl", COL[w["colour"]]) for n, w in S.items()]
    xc = float((I["cap_flange"][0] + I["x_disc0"]) / 2) + 6
    json.dump({"out": "/renders", "size": [2400, 1300], "shadow": 120, "exposure": 1.5, "parts": parts_r, "views": [
        {"name": "pod-wiring", "dir": [0.15, 0.75, 0.62], "zoom": 0.55, "ground": False, "target": [xc, 0.0, 0.0]},
        {"name": "pod-wiring-under", "dir": [0.1, -0.55, -0.8], "zoom": 0.55, "ground": False, "target": [xc, 0.0, 0.0]}]},
        open(f"{OUT}/spec-pod-wiring.json", "w"))
    # the middle: the USB-C board in her channel, its four wires leaving along it (tube and clamp see-through)
    mid = [F("/out/assembly/bar_p1.stl", "#2b2e33", 0.14), F("/out/assembly/clamp_cam.stl", "#5a6068", 0.22),
           F("/out/wiring/usb_board.stl", BOARD_COL["usb_board"]), F("/out/wiring/usb_jack.stl", BOARD_COL["usb_jack"])]
    mid += [F(f"/out/wiring/{n}.stl", COL[S[n]["colour"]]) for n in ("usb_vbus", "usb_gnd", "usb_dp", "usb_dn")]
    json.dump({"out": "/renders", "size": [2200, 1300], "near": 4, "shadow": 120, "exposure": 1.5, "parts": mid,
               "views": [{"name": "usb-wiring", "dir": [0.35, 0.9, 0.75], "zoom": 0.09, "ground": False,
                          "target": [-12.0, 6.0, 6.0]}]}, open(f"{OUT}/spec-usb-wiring.json", "w"))
    report = {"collisions": bad, "tight (gap < 0.15 mm, not where it is soldered)": rows, "cut": c,
              "strip_web_from_axis_mm": round(WEB_D, 2)}
    json.dump(report, open(f"{d}/report.json", "w"), indent=1)
    for r in bad:
        print("COLLIDES", r)
    for r in rows:
        print("tight   ", r)
    print(json.dumps(c))
    print(f"{len(S)} wires, {len(parts)} parts: {len(bad)} collisions, {len(rows)} tight spots")


if __name__ == "__main__":
    main()
