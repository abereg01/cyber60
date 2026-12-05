#!/usr/bin/env python3
"""Monitor light bar, 700 mm version for a 49" super-wide screen.

Starts from "DIY Monitor Light Bar" by Made by Jade (MakerWorld, personal use),
read from IN/Monitor_Light_Bar.3mf and IN/Monitor+Light+Bar+-+Diffuser.stl.
Her files are NOT in git (licence); this script is, and so are the two parts
that are ours (controller pod + end cap).

What changes (nothing else):
  * Bar 350 -> 700 mm: two more plain tube segments (copies of her plain
    100 mm piece, stretched to 175 mm) and two more joiners. The mount stays
    on her centre piece, so it ends up at the middle of the bar.
  * Diffuser 350 -> 700 mm (printed in 3 x 233.3 mm; one 700 mm STL as well).
  * Her left end cap becomes a CONTROLLER POD: a hollow end piece in the same
    outline with a bore for the ESP32-C3 + level-shifter board, a wire hole into
    the tube, and an end cap. The encoder is not built (the KNOB steers it).
  * 2026-12-04: the USB-C port sits in the MIDDLE, on the back, under the camera (owner: a cable from the pod's
    end is hard to hide). Her centre piece already has a cable channel behind the strip's web and a slot into it at
    x = 0: the breakout lies in that channel, jack straight back through a slot in the wall and a window in the
    clamp's ring, and four wires run along the channel into the pod (a second hole in its floor).
  * 2026-11-28: the pod also holds the presence RADAR (Hi-Link LD2410C, 22 x 16
    mm). It lies against the inside of the pod's flat face (the face the light
    comes out of, so it looks where the light goes: down and forward), between
    two rails and a stop, 6 mm in from the floor so the strip's wires can turn.
    In front of it the face has a window: a recess with a 13 x 19 opening,
    closed by a separate 1.2 mm insert printed in the diffuser's natural/white
    filament (black filament is often carbon-black filled, which soaks up
    24 GHz). The pod grew 64 -> 92 mm for it.

Run:  python3 lightbar.py <in_dir> <out_dir>
Everything in millimetres, bar axis = x, x = 0 at the centre of the mount.
"""
import json, re, sys, zipfile
import numpy as np
import trimesh
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely.affinity as A

IN, OUT = sys.argv[1], sys.argv[2]

# ---------------------------------------------------------------- dimensions
BAR_HALF = 352.0          # tube run -352..352 = 704 mm (diffuser = 700, 2 mm wall each end)
SEG_NEW = 175.0           # the two new plain segments
JOINT_X = [-250.0, -75.0, 75.0, 250.0]      # joiner centres (her two + two new)
POD_LEN = 92.0            # pod body length, beyond the bar's left end (64 before the radar)
POD_WALL = 2.4            # pod wall (her tube wall is 3.4)
CAP_FLANGE = 2.0          # end cap thickness
CAP_PLUG = 8.0            # how far the cap's ring goes into the pod
CAP_CLEAR = 0.25          # press-fit clearance
CAP_RING = 1.6            # ring wall
DIFF_LEN = 700.0
DIFF_PARTS = 3
# stand-ins for the hardware, for the fit check (length along the bar, width, height)
HW = {"ESP32-C3-Zero stacked over the level-shifter perfboard (5 + 7 tall)": (30.0, 18.0, 12.0),
      "polyfuse + 470 uF cap + 100 nF": (14.0, 18.0, 13.0)}
# Radar bay (Hi-Link LD2410C: 22 x 16 mm board, about 4.5 mm thick with parts; check yours)
RADAR_L, RADAR_W, RADAR_T = 22.0, 16.0, 4.5
# Where the radar looks, as an angle in the bar's cross-section: 180 = straight forward, 270 = straight
# down. The light (the flat diffuser face) points at 225. With the light aimed at the keyboard you sit
# about 35-40 degrees above the light's line, so the radar is turned that much towards you (2026-11-28,
# was 225 = along the light). The board is placed by a search: as far out as fits the bore.
RADAR_AIM = 190.0
WIRE_GAP = 6.0            # floor -> radar stop: room for the strip's wires to turn
STOP_T = 1.2              # stop rib along the bar
FRAME_T = 1.2             # the frame the board's face rests on
FIN_T = 1.6               # side fins: hold the board's long edges and tie the frame to the pod wall
RAIL_CLEAR = 0.35         # per side, board to fin
SLOT_L = RADAR_L + 0.4    # bay length (board + clearance)
WIN_OPEN = (19.0, 13.0)   # the frame's opening in front of the antennas (along the bar, across)
WIN_LEN, WIN_HALF, WIN_TAPER = 20.0, 7.0, 0.25  # the window cut in the pod wall: length, half-width at the frame, widening
WIN_CLEAR = 0.2           # window plug fit, per side

# ------------------------------------------------------------------ helpers
z3 = zipfile.ZipFile(f"{IN}/Monitor_Light_Bar.3mf")


def load_obj(n):
    t = z3.read(f"3D/Objects/object_{n}.model").decode()
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', t), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', t), int)
    return trimesh.Trimesh(v, f, process=False)


def section_poly(m, x):
    s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    polys = list(polygonize(unary_union([LineString(s.vertices[e.points][:, 1:]) for e in s.entities])))
    return polys


def outer_of(polys):
    return max(polys, key=lambda p: p.area)


def extrude_x(poly, x0, x1):
    """Extrude a (y,z) polygon along x from x0 to x1."""
    m = trimesh.creation.extrude_polygon(poly, x1 - x0)      # along +z, polygon in (x,y)
    v = m.vertices.copy()
    nv = np.column_stack([v[:, 2] + x0, v[:, 0], v[:, 1]])   # (z,x,y) -> (x,y,z)
    out = trimesh.Trimesh(nv, m.faces, process=True)
    if out.volume < 0:
        out.invert()
    return out


def rrect(cx, cy, w, h, r, ang_deg):
    core = Polygon([(-w / 2 + r, -h / 2 + r), (w / 2 - r, -h / 2 + r), (w / 2 - r, h / 2 - r), (-w / 2 + r, h / 2 - r)])
    p = core.buffer(r, 16)
    p = A.rotate(p, ang_deg, origin=(0, 0))
    return A.translate(p, cx, cy)


def boolean(a, b, op):
    return trimesh.boolean.boolean_manifold([a, b], op)


def write_stl(m, name):
    m.export(f"{OUT}/{name}")


# ------------------------------------------------------------ her meshes
P1, P3, P4, P5, P6, P8, P7 = (load_obj(n) for n in (1, 2, 3, 4, 6, 8, 9))
DIF = trimesh.load(f"{IN}/Monitor+Light+Bar+-+Diffuser.stl")
report = {}

# New plain tube segment: her 100 mm plain piece (only 2 distinct x values),
# stretched to SEG_NEW. Same profile, so the diffuser channel lines up.
N = P4.copy()
vx = N.vertices.copy()
vx[:, 0] *= SEG_NEW / 100.0
N = trimesh.Trimesh(vx, N.faces, process=False)
assert abs(N.bounds[1][0] - N.bounds[0][0] - SEG_NEW) < 1e-6

# ----------------------------------------------------------------- the pod
outline = outer_of(section_poly(P8, -1.5))            # her end-cap disc outline
bore = outline.buffer(-POD_WALL)
x_disc0 = -BAR_HALF                                   # disc outer face -352
x_pod0 = x_disc0 - POD_LEN
shell = extrude_x(outline, x_pod0, x_disc0)
hole = extrude_x(bore, x_pod0 - 1, x_disc0)
pod = boolean(shell, hole, "difference")
# her cap (disc + plug) shifted to the new bar end, welded on as the pod's floor
# her cap's disc outer face goes to x_disc0 (-352)
P8s = P8.copy(); P8s.apply_translation([x_disc0 - P8.bounds[0][0], 0, 0])
pod = boolean(pod, P8s, "union")

# wire hole through the disc: biggest slot in the cavity not blocked by her plug
cav_tube = [p for p in section_poly(P4, 0.0)]
tube_body = outer_of(cav_tube)
cavity = [q for q in Point(0, 0).buffer(15).difference(tube_body).geoms if q.area > 50][0]
plug_blocks = unary_union([p for x in (-0.1, 0.4, 1.0, 1.9)
                           for p in section_poly(P8, x) if p.area < outline.area * 0.9])
free = cavity.intersection(bore.buffer(-0.8)).difference(plug_blocks.buffer(0.4))
best = None
for ang in range(0, 180, 15):
    for w, h in [(10, 4.5), (9, 4), (8, 4), (7, 3.5), (6, 3)]:
        for cx in np.arange(-14, 14, 0.5):
            for cy in np.arange(-14, 14, 0.5):
                r = rrect(cx, cy, w, h, 1.0, ang)
                if free.contains(r):
                    a = w * h
                    if best is None or a > best[0]:
                        best = (a, w, h, cx, cy, ang)
report["wire_hole"] = None if best is None else dict(w=best[1], h=best[2], y=best[3], z=best[4], angle=best[5])
if best is not None:
    _, w, h, cx, cy, ang = best
    wh = extrude_x(rrect(cx, cy, w, h, 1.0, ang), x_disc0 - 0.5, x_disc0 + 2.0)
    pod = boolean(pod, wh, "difference")
assert best is not None, "no free slot for the wire hole"
# 2026-12-04: a second hole into her cable channel (behind the web), for the USB-C's four wires from the middle. Her
# cap's D-shaped plug fills the channel there: the hole goes through it. At the channel's lower-back end, so the wires
# come out beside the boards' free edge (the +v gap in wiring.py), away from the strip's wires and hole.
chan_free = [q for q in Point(0, 0).buffer(15).difference(tube_body).geoms if q.area > 50 and q.centroid.x + q.centroid.y > 6][0]
chan_free = chan_free.intersection(bore.buffer(-0.8))
T2 = np.array([9.5, -2.5])
best2 = None
for w, h in [(7, 3.6), (6, 3.2)]:
    for ang in range(0, 180, 15):
        for cx in np.arange(-2, 13, 0.25):
            for cy in np.arange(-8, 12, 0.25):
                if chan_free.contains(rrect(cx, cy, w, h, 1.0, ang)):
                    d = float(np.hypot(cx - T2[0], cy - T2[1]))
                    if best2 is None or d < best2[0]:
                        best2 = (d, w, h, cx, cy, ang)
    if best2 is not None:
        break
assert best2 is not None, "no room for the USB wires' hole"
_, w, h, cx, cy, ang = best2
report["usb_wire_hole"] = dict(w=w, h=h, y=round(float(cx), 2), z=round(float(cy), 2), angle=ang)
pod = boolean(pod, extrude_x(rrect(cx, cy, w, h, 1.0, ang), x_disc0 - 0.5, x_disc0 + 5.0), "difference")

# ------------------------------------------------------------ the radar bay
# Local frame: u = along the radar's aim (from the bar's axis), v = across the board, x = along the bar.
_a = np.radians(RADAR_AIM)
NY, NZ = float(np.cos(_a)), float(np.sin(_a))
TY, TZ = -NZ, NY


def lbox(x0, x1, u0, u1, v0, v1):
    """Box given in the radar frame, returned in bar coordinates."""
    b = trimesh.creation.box(extents=[x1 - x0, u1 - u0, v1 - v0])
    b.apply_translation([(x0 + x1) / 2, (u0 + u1) / 2, (v0 + v1) / 2])
    M = np.eye(4)
    M[1, 1:3] = [NY, TY]
    M[2, 1:3] = [NZ, TZ]
    b.apply_transform(M)
    return b


def uv(u, v):
    return (u * NY + v * TY, u * NZ + v * TZ)


def fbox(angle, x0, x1, u0, u1, v0, v1):
    """Box in a frame turned to `angle` (the hardware stand-ins sit square to the flat face, 225)."""
    a = np.radians(angle)
    b = trimesh.creation.box(extents=[x1 - x0, u1 - u0, v1 - v0])
    b.apply_translation([(x0 + x1) / 2, (u0 + u1) / 2, (v0 + v1) / 2])
    M = np.eye(4)
    M[1, 1:3] = [np.cos(a), -np.sin(a)]
    M[2, 1:3] = [np.sin(a), np.cos(a)]
    b.apply_transform(M)
    return b


# place the board: the face as far out along the aim as the bore allows
fit = bore.buffer(-RAIL_CLEAR)
D_FACE = V_OFF = None
for d in np.arange(12.0, 2.0, -0.1):
    for off in np.arange(-6.0, 6.01, 0.25):
        poly = Polygon([uv(d, off - RADAR_W / 2), uv(d, off + RADAR_W / 2), uv(d - RADAR_T, off + RADAR_W / 2),
                        uv(d - RADAR_T, off - RADAR_W / 2)])
        if fit.contains(poly):
            D_FACE, V_OFF = float(d), float(off)
            break
    if D_FACE is not None:
        break
assert D_FACE is not None, "the radar board does not fit at this aim"

stop_x1 = x_disc0 - WIRE_GAP                 # stop rib, floor side
stop_x0 = stop_x1 - STOP_T
bay_x1, bay_x0 = stop_x0, stop_x0 - SLOT_L   # where the board lies
xc = (bay_x0 + bay_x1) / 2
VH = RADAR_W / 2 + RAIL_CLEAR                # half the channel between the fins
VO = VH + FIN_T
solid = extrude_x(outline, x_pod0, x_disc0)  # clip everything added to the pod's own outline
U_OUT = 18.0                                 # beyond the pod's outside: clipped
ol, ow = WIN_OPEN
frame = lbox(bay_x0, stop_x1, D_FACE, D_FACE + FRAME_T, V_OFF - VO, V_OFF + VO)
frame = boolean(frame, lbox(xc - ol / 2, xc + ol / 2, D_FACE - 1, D_FACE + FRAME_T + 1, V_OFF - ow / 2, V_OFF + ow / 2), "difference")
adds = [frame, lbox(stop_x0, stop_x1, D_FACE - 2.0, D_FACE + FRAME_T, V_OFF - VO, V_OFF + VO)]   # + the stop
for sgn in (-1, 1):
    v0, v1 = sorted((V_OFF + sgn * VH, V_OFF + sgn * VO))
    fin = lbox(bay_x0, stop_x1, D_FACE - 3.0, U_OUT, v0, v1)
    # a 45-degree underside towards the wall, so the fin grows out of the wall when the pod prints standing
    root = lbox(bay_x0 - (U_OUT - (D_FACE - 3.0)), bay_x0 + 0.01, U_OUT - 0.5, U_OUT, v0, v1)
    wedge = trimesh.convex.convex_hull(np.vstack([fin.vertices, root.vertices]))
    # keep clear of the C3 stack that sits just past the bay (same stand-in as below, + 0.4)
    keep = fbox(225, bay_x0 - 2.0 - 30.0 - 0.4, bay_x0 - 2.0 + 0.4, -7.4, 5.4, -9.4, 9.4)
    adds.append(boolean(wedge, keep, "difference"))
for a_ in adds:
    pod = boolean(pod, boolean(a_, solid, "intersection"), "union")


def window_prism(shrink=0.0, x_half=WIN_LEN / 2):
    u0, u1 = D_FACE + FRAME_T, U_OUT
    w0, w1 = WIN_HALF - shrink, WIN_HALF + WIN_TAPER * (u1 - u0) - shrink
    poly = Polygon([uv(u0, V_OFF - w0), uv(u1, V_OFF - w1), uv(u1, V_OFF + w1), uv(u0, V_OFF + w0)])
    return extrude_x(poly, xc - x_half, xc + x_half)


pod_full = pod.copy()
pod = boolean(pod, window_prism(), "difference")
# the window plug: exactly the wall that was cut out, a little smaller; it wedges in from outside
window = boolean(pod_full, window_prism(WIN_CLEAR, WIN_LEN / 2 - WIN_CLEAR), "intersection")
win_in_place = window.copy()
# chord of the bore across the board's face: the board must fit
chord = lambda u: bore.intersection(LineString([uv(u, -30), uv(u, 30)])).length
report["radar_bay"] = {
    "aim_deg (180 forward, 225 the light, 270 down)": RADAR_AIM,
    "turned_towards_you_from_the_light_deg": round(225.0 - RADAR_AIM, 1),
    "board_face_from_axis_mm": round(D_FACE, 2), "board_offset_mm": V_OFF,
    "bore_width_at_board_face_mm": round(chord(D_FACE - 0.05), 2),
    "board_x_range": [round(bay_x0, 1), round(bay_x1, 1)], "stop_x": [round(stop_x0, 1), round(stop_x1, 1)],
    "frame_opening_mm": list(WIN_OPEN), "window_plug_mm": [round(float(v), 1) for v in window.extents]}

# ----------------------------------------------------------------- the cap
flange = extrude_x(outline, x_pod0 - CAP_FLANGE, x_pod0)
ring_o = bore.buffer(-CAP_CLEAR)
ring = extrude_x(ring_o, x_pod0, x_pod0 + CAP_PLUG)
ring_i = extrude_x(ring_o.buffer(-CAP_RING), x_pod0 - 0.01, x_pod0 + CAP_PLUG + 0.5)
cap = boolean(boolean(flange, ring, "union"), ring_i, "difference")   # plain since 2026-12-04: the USB-C is in the middle

# ------------------------------------------------------- the USB-C port in the middle (2026-12-04)
# The breakout (Electrokit EKA-USB-C, 41036209: 20 x 12 x 1.6 board, the jack 8.94 x 3.26 x 7.47 on top, 1.4 past the
# board's front edge; pins VBUS GND CC1 D- D+ CC2 at 2.54 along the back edge, 10.5 behind the front edge) lies flat
# in her cable channel (the closed D behind the strip's web) at x = 0, jack pointing straight back (+y). It slides in
# from behind through a slot in the tube's wall until its back edge stops on the web. The channel is only ~10 mm deep
# there, so the board's front sticks ~1 mm out of the tube: the clamp's ring takes it in two shallow pockets (and so
# holds the board in) and has a window for the plug. Placed by a search: as low as it goes while the ring keeps
# USB_SKIN outside the pockets; the jack then ends about flush with the clamp's outside.
USB_BOARD = (20.0, 12.0, 1.6, 1.4)                    # width, depth, thickness, jack overhang
JACK = (8.94, 3.26, 7.47)                             # receptacle: width, height, length
PLUG = (12.4, 6.5, 28.0)                              # ASSUMED: a plug's overmould w x h, and its length with the boot
USB_CLEAR = 0.2
USB_SKIN = 1.4                                        # the clamp's ring outside the board's pockets (her ring: 2.76)


def box2(y0, z0, y1, z1):
    return Polygon([(y0, z0), (y1, z0), (y1, z1), (y0, z1)])


_faces = section_poly(P1, -40.0)
web = outer_of(_faces).intersection(Point(0, 0).buffer(12.4))   # her web and the channel's walls, not the outer wall
channel = min(_faces, key=lambda p: p.area)
assert 120 < channel.area < 150 and channel.centroid.x + channel.centroid.y > 6, "her cable channel not found"
bw, bd, bt, bo = USB_BOARD


def usb_bands(yb, zb, c, y_out=30.0):
    """(y, z) of the board's and the jack's paths in, from outside to (yb, zb): the board's back edge, its bottom."""
    yj = yb + bd + bo - JACK[2]
    return box2(yb - c, zb - c, y_out, zb + bt + c), box2(yj - c, zb + bt - c, y_out, zb + bt + JACK[1] + c)


def tube_y(z):                                        # the tube's outside at height z (back side)
    return float(np.sqrt(max(0.0, 15.0 ** 2 - z ** 2)))


usb_mid = None
for zb in np.arange(0.0, 9.0, 0.05):
    yb = 16.0
    while yb > -10 and unary_union(usb_bands(yb - 0.05, zb, USB_CLEAR)).intersection(web).area < 1e-6:
        yb -= 0.05
    mouth = yb + bd + bo
    zc = zb + bt + JACK[1] / 2
    need = max(tube_y(z) for z in np.linspace(zc - PLUG[1] / 2, zc + PLUG[1] / 2, 41)) + 0.2
    corner = max(np.hypot(yb + bd, zb), np.hypot(yb + bd, zb + bt))    # the board's front corners, in the ring
    if mouth >= need and corner + USB_CLEAR <= 17.74 - USB_SKIN:        # (her clamp's ring: outer R 17.74, RING_RO)
        usb_mid = dict(yb=round(float(yb), 2), zb=round(float(zb), 2), mouth_y=round(float(mouth), 2),
                       jack_zc=round(float(zc), 2), proud_of_tube=round(float(mouth - tube_y(zc)), 2),
                       board_corner_r=round(float(corner), 2),
                       mouth_past_clamp=round(float(mouth - np.sqrt(17.74 ** 2 - zc ** 2)), 2))
        break
assert usb_mid is not None, "the USB-C board does not fit in her channel"
UYB, UZB, UZC = usb_mid["yb"], usb_mid["zb"], usb_mid["jack_zc"]
_bb, _jb = usb_bands(UYB, UZB, USB_CLEAR)
P1_her = P1
P1 = boolean(boolean(P1, extrude_x(_bb, -bw / 2 - USB_CLEAR, bw / 2 + USB_CLEAR), "difference"),
             extrude_x(_jb, -JACK[0] / 2 - USB_CLEAR, JACK[0] / 2 + USB_CLEAR), "difference")
assert abs(P1.volume - P1_her.volume) > 1 and P1.is_watertight
usb_mid["slot_mm"] = [round(bw + 2 * USB_CLEAR, 1), round(bt + JACK[1] + 2 * USB_CLEAR, 1)]
usb_mid["wall_removed_mm3"] = round(float(P1_her.volume - P1.volume), 1)
# the board and the jack in place, for the pictures and wiring.py
usb_board_m = extrude_x(box2(UYB, UZB, UYB + bd, UZB + bt), -bw / 2, bw / 2)
usb_jack_m = extrude_x(box2(UYB + bd + bo - JACK[2], UZB + bt, UYB + bd + bo, UZB + bt + JACK[1]), -JACK[0] / 2, JACK[0] / 2)
usb_plug_m = extrude_x(box2(usb_mid["mouth_y"], UZC - PLUG[1] / 2, usb_mid["mouth_y"] + PLUG[2], UZC + PLUG[1] / 2),
                       -PLUG[0] / 2, PLUG[0] / 2)
report["usb_c_middle"] = usb_mid

# ------------------------------------------------------- the mount and the camera (2026-12-04)
# Her clamp (P6: a C ring round the tube + an arm to the M3 hinge) and her plate (P7, hangs down the monitor's back),
# placed as they sit on the monitor. The owner's Logitech Brio 100 goes on top of the clamp, in the middle of the bar:
# "3DView Stand Brio 100" (BRIO, not ours, not in git) is a monitor-top stand whose top is a square cup holding a
# friction ring, a turntable ("hinge") and a claw for the camera. We keep those three as they are and grow the cup,
# cut exactly from his stand, onto a short neck on the top of her ring: CLAMP_CAM replaces her clamp.
# Numbers measured from her clamp (section at x = 10, fitted 2026-12-04), in its own (y, z):
RING_C, RING_RI, RING_RO = np.array([-25.39, 8.52]), 14.98, 17.74   # ring centre, inner/outer radius
EYE_C = np.array([39.24, -22.42])                                    # the hinge eye (M3)
SUPPORT = np.array([[-5.14, -17.35], [34.66, -25.11]])               # the arm's underside, resting on the monitor top
PLATE_HOLE, PLATE_TILT = np.array([5.528, 21.294]), 14.56           # her plate's hinge hole, its long axis off vertical
CAM_W = 2 * 16.1                     # the cup is 32.2 wide: the clamp is widened from 28 to match (prints standing on it)
NECK_W = 14.0                        # neck under the cup (y); the rest of the ring still flexes to snap on
BRIO_FILE = sys.argv[3] if len(sys.argv) > 3 else f"{IN}/3DView+Stand+Brio+100.3mf"
CUP_BOX = (61.15, 93.37, -1.10, 31.11, 190.9, 203.7)   # his stand's cup, in his coordinates (x0 x1 y0 y1 z0 z1)
CUP_C = np.array([(61.16 + 93.36) / 2, 15.0])           # its centre (x, y); floor bottom = CUP_BOX z0
CAMERA = (72.9, 30.0, 32.0)          # Brio 100 body w x d x h (Logitech: 72.9 x 66.6 x 31.9 with the clip): ASSUMED box
MON_R, MON_W, MON_H = 1000.0, 1200.0, 365.0   # ASSUMED: 49" 32:9, 1000R (Odyssey G9 class), arc length, height
TH = float(np.degrees(np.arctan2(SUPPORT[0, 1] - SUPPORT[1, 1], SUPPORT[1, 0] - SUPPORT[0, 0])))  # arm level: +11.0


def rot_x(deg, about=(0.0, 0.0), to=(0.0, 0.0)):
    """4x4: about x, turning (y, z) by deg around `about`, then moving `about` to `to`."""
    a = np.radians(deg)
    M = np.eye(4)
    M[1:3, 1:3] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    T0, T1 = np.eye(4), np.eye(4)
    T0[1:3, 3] = -np.asarray(about)
    T1[1:3, 3] = to
    return T1 @ M @ T0


def moved(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c


def yz(M, p):
    return (M @ np.r_[0.0, p, 1.0])[1:3]


M_CLAMP = rot_x(TH, RING_C)                       # her clamp -> world: ring on the bar's axis, arm level
EYE_W = yz(M_CLAMP, EYE_C)
MON_TOP = float(yz(M_CLAMP, SUPPORT[0])[1])       # the monitor's top surface (z)
MON_FRONT = float(yz(M_CLAMP, SUPPORT[0])[0]) - 2.8          # ASSUMED: the arm's front pad just behind the top edge
clamp_her = moved(P6, M_CLAMP)
# widen her clamp to the cup's width: her full profile (x = 10, no cable slot) over +-16.1, plus her own mesh for the
# hinge tongue (|x| < 6, it goes between the plate's lugs)
prof = unary_union(section_poly(P6, 10.0)).intersection(Polygon([(-60, -40), (34.5, -40), (34.5, 40), (-60, 40)]))
# (stops 2 mm short of the arm's end: the screw head and nut turn there, outside her 28 mm)
wide = moved(extrude_x(prof, -CAM_W / 2, CAM_W / 2), M_CLAMP)
cup_z0 = RING_RO + 0.8                            # the cup's floor bottom, just above the ring
neck = trimesh.creation.box(extents=[CAM_W, NECK_W, cup_z0 + 0.5 - 15.5])
neck.apply_translation([0, 0, (cup_z0 + 0.5 + 15.5) / 2])
neck = boolean(neck, trimesh.creation.cylinder(radius=RING_RI, height=CAM_W + 2, sections=128,
                                               transform=trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])),
               "difference")
brio = trimesh.load(BRIO_FILE)
B = {}
for node in brio.graph.nodes_geometry:
    T, g = brio.graph[node]
    B[g.replace("Brio100_", "")] = moved(brio.geometry[g], T)
M_BRIO = np.eye(4)
M_BRIO[:3, 3] = [-CUP_C[0], -CUP_C[1], cup_z0 - CUP_BOX[4]]   # his cup -> on the neck, centred over the bar's axis
x0, x1, y0, y1, z0, z1 = CUP_BOX
cup = boolean(B["Stand"], trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]), "intersection")
cup = moved(cup, M_BRIO)
clamp_cam = boolean(boolean(boolean(wide, clamp_her, "union"), neck, "union"), cup, "union")
# 2026-12-04: a window in the ring for the USB-C plug (its overmould + 0.5 all round), straight back over the jack;
# the ring's two outer bands (|x| > 6.7) still grip the tube and hold the board's ends in
plug_win = extrude_x(box2(8.0, UZC - PLUG[1] / 2 - 0.5, usb_mid["mouth_y"] + 12.0,
                          UZC + PLUG[1] / 2 + 0.5), -PLUG[0] / 2 - 0.5, PLUG[0] / 2 + 0.5)
clamp_cam = boolean(clamp_cam, plug_win, "difference")
# The ring snaps on from behind and above: the tube enters through its gap (front and bottom). In the ring's frame the
# board and the jack therefore come in from the gap's side, so the pockets are their whole path, not only where they
# end (a pocket open 2 mm straight down left the jack's lower corner 0.5 mm in the ring halfway on). 7 mm of travel:
# by then both are inside the bore. A box swept along a line is the convex hull of its two ends.
_gap = np.radians(((164.8 + TH) + (310.2 + TH)) / 2)
SNAP = (7.0 * np.cos(_gap), 7.0 * np.sin(_gap))


def snap_path(y0, z0, y1, z1, c=USB_CLEAR):
    b = box2(y0 - c, z0 - c, y1 + c, z1 + c)
    return unary_union([b, A.translate(b, *SNAP)]).convex_hull


board_pk = extrude_x(snap_path(12.0, UZB, UYB + bd, UZB + bt), -bw / 2 - USB_CLEAR, bw / 2 + USB_CLEAR)
jack_pk = extrude_x(snap_path(12.0, UZB + bt, usb_mid["mouth_y"], UZB + bt + JACK[1]),
                    -JACK[0] / 2 - USB_CLEAR, JACK[0] / 2 + USB_CLEAR)
clamp_cam = boolean(boolean(clamp_cam, board_pk, "difference"), jack_pk, "difference")
# check: along that path neither the board nor the jack touches the ring
for _k in np.linspace(0.0, 1.0, 15):
    _m = np.eye(4); _m[1:3, 3] = [_k * SNAP[0], _k * SNAP[1]]
    for _n, _p in (("board", usb_board_m), ("jack", usb_jack_m)):
        _v = boolean(clamp_cam, _p.copy().apply_transform(_m), "intersection")
        assert _v.is_empty or _v.volume < 0.01, f"the {_n} hits the ring {_k * 7:.1f} mm before it is on"
# her plate hangs from the hinge, recess towards the monitor. Straight down it meets the arm's end, so it rests at
# the nearest angle that clears (the hinge's stop); the monitor's back is taken to lie against it there.
def plate_at(deg):
    return moved(P7, rot_x(deg, PLATE_HOLE, EYE_W))


plate_deg = min((d for d in np.arange(PLATE_TILT - 25, PLATE_TILT + 25.01, 0.5)
                 if boolean(plate_at(d), clamp_cam, "intersection").volume < 0.05), key=lambda d: abs(d - PLATE_TILT))
plate_her = plate_at(plate_deg)
MON_BACK = float(plate_her.bounds[0][1])           # the plate's front face (recess side) on the monitor's back
friction, turntable, claw = (moved(B[n], M_BRIO) for n in ("Friction", "hinge", "Claw"))
cw, cd, ch = CAMERA
camera = trimesh.creation.box(extents=[cw, cd, ch])
camera.apply_translation([0, 0, claw.bounds[1][2] + ch / 2])   # ASSUMED: sits on the claw, lens to -y (you)
# the M3 hinge screw (M3 x 35: 28 mm of lugs + nut), head against the -x lug
def xcyl(r, x0, x1, n=24):
    c = trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=n)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    c.apply_translation([(x0 + x1) / 2, 0, 0])
    return c


screw = trimesh.util.concatenate([xcyl(1.5, -14, 21), xcyl(2.75, -17, -14), xcyl(3.2, 14.05, 16.45, 6)])
screw.apply_translation([0, EYE_W[0], EYE_W[1]])


def monitor(front_y, top_z, depth, height, inset=0.0):
    """The curved monitor (concave towards you): an arc of radius MON_R through (0, front_y), MON_W long."""
    th = np.linspace(-MON_W / 2 / MON_R, MON_W / 2 / MON_R, 121)
    cy = front_y - MON_R                    # the centre of the curve, in front of you
    r0, r1 = MON_R + inset, MON_R + depth
    ring = [(r0 * np.sin(t), cy + r0 * np.cos(t)) for t in th] + [(r1 * np.sin(t), cy + r1 * np.cos(t)) for t in th[::-1]]
    m = trimesh.creation.extrude_polygon(Polygon(ring), height)
    m.apply_translation([0, 0, top_z - height])
    return m


mon = monitor(MON_FRONT, MON_TOP, MON_BACK - MON_FRONT, MON_H)
screen = monitor(MON_FRONT - 0.6, MON_TOP - 12, 1.0, MON_H - 24)   # the glass, a hair in front of the body
sag = lambda x: MON_R - np.sqrt(MON_R ** 2 - x ** 2)
# where the light's middle ray (from the diffuser's centre, at 225 deg) lands on the monitor's top instead of the desk
diff_c = np.array([-6.0, -6.0])
hit_y = diff_c[0] - (diff_c[1] - MON_TOP)        # 45 deg down: y drops as much as z
x_shade = float(np.sqrt(max(0.0, MON_R ** 2 - (MON_R - (MON_FRONT - hit_y)) ** 2)))
report["mount"] = {
    "clamp_turned_deg (her arm level on the monitor top)": round(TH, 2),
    "bar_axis_above_monitor_top_mm": round(-MON_TOP, 1),
    "bar_axis_in_front_of_monitor_mm (middle)": round(MON_FRONT, 1),
    "monitor_top_depth_mm (ASSUMED: arm flat on top, plate on the back)": round(MON_BACK - MON_FRONT, 1),
    "hinge_yz": [round(float(v), 1) for v in EYE_W],
    "plate_off_vertical_deg (rests on the arm's end, + = bottom towards the monitor)": round(float(plate_deg - PLATE_TILT), 1),
    "ring_gap_deg (light comes out here, 180-270)": [round((164.8 + TH) % 360, 1), round((310.2 + TH) % 360, 1)],
    "monitor ASSUMED": f"{MON_R:.0f}R, {MON_W:.0f} x {MON_H:.0f}",
    "light_lands_on_monitor_top_beyond_x_mm": round(x_shade, 0) if x_shade < BAR_HALF else None,
    "monitor_front_ahead_of_bar_at_ends_mm": round(float(sag(BAR_HALF) - MON_FRONT), 1),
    "bar_bottom_above_monitor_top_mm": round(-15.0 - MON_TOP, 1)}
report["camera"] = {
    "cup_floor_z": round(cup_z0, 2),
    "lens_above_bar_axis_mm (ASSUMED camera on the claw)": round(float(camera.bounds[0][2] + ch / 2), 1),
    "lens_above_monitor_top_mm": round(float(camera.bounds[0][2] + ch / 2 - MON_TOP), 1),
    "clamp_cam_watertight": bool(clamp_cam.is_watertight),
    "clamp_cam_volume_cm3": round(clamp_cam.volume / 1000, 2)}

# --------------------------------------------------------- diffuser pieces
PW, PT = 22.5, 1.6                                    # her plate: 22.5 x 1.6
seg = DIFF_LEN / DIFF_PARTS
diff_piece = trimesh.creation.box([seg, PW, PT])
# full 700 STL: same cross-section as hers (copy her mesh, stretch the two end faces)
dv = DIF.vertices.copy()
dv[:, 0] *= DIFF_LEN / 350.0
diff_full = trimesh.Trimesh(dv, DIF.faces.copy(), process=False)

# -------------------------------------------------------------- write STLs
write_stl(pod, "lightbar-pod.stl")
write_stl(cap, "lightbar-cap.stl")
# the window plug, standing up (the bar's x = up), like it prints
_w = window.copy()
_w.apply_transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float))
_w.apply_translation(-_w.bounds[0])
write_stl(_w, "lightbar-radar-window.stl")
write_stl(N, "lightbar-tube-175.stl")
# her centre piece with the USB-C slot, standing like she prints it (the bar's x = up)
_t = P1.copy()
_t.apply_transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float))
_t.apply_translation(-_t.bounds[0])
write_stl(_t, "lightbar-tube-middle.stl")
write_stl(diff_full, "Monitor+Light+Bar+-+Diffuser-700.stl")
write_stl(diff_piece, "lightbar-diffuser-233.stl")
# the clamp with the camera cup, as it prints: on its side like her clamp (the bar's x = up), so the ring, the arm and
# the neck are all walls and only the cup's top side bridges (26 mm)
clamp_local = moved(clamp_cam, np.linalg.inv(M_CLAMP))      # her clamp's own frame (for her 3MF placement)
_c = clamp_local.copy()
_c.apply_transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float))
_c.apply_translation(-_c.bounds[0])
write_stl(_c, "lightbar-clamp-cam.stl")

# ------------------------------------------------------------ fit / checks
bounds = lambda m: [round(float(v), 2) for v in (m.bounds[1] - m.bounds[0])]
report["parts_mm"] = {"pod": bounds(pod), "cap": bounds(cap), "tube175": bounds(N), "diffuser_full": bounds(diff_full),
                      "diffuser_piece": bounds(diff_piece)}
report["pod_watertight"] = bool(pod.is_watertight)
report["cap_watertight"] = bool(cap.is_watertight)
report["pod_volume_cm3"] = round(pod.volume / 1000, 2)

# what fits in the bore? largest rectangle (width x height) at any 15-degree rotation
inner = bore.buffer(-0.4)
def max_h(wid):
    best_h = 0
    for ang in range(0, 180, 15):
        for h in np.arange(4, 24, 0.5):
            ok = False
            for cx in np.arange(-13, 13, 0.5):
                for cy in np.arange(-13, 13, 0.5):
                    r = A.translate(A.rotate(Polygon([(-wid/2, -h/2), (wid/2, -h/2), (wid/2, h/2), (-wid/2, h/2)]), ang, origin=(0, 0)), cx, cy)
                    if inner.contains(r):
                        ok = True; break
                if ok: break
            if ok: best_h = max(best_h, h)
    return best_h
report["bore_fit"] = {f"{w} mm wide board": f"{max_h(w)} mm tall max" for w in (18.0, 20.0)}
need = sum(v[0] for v in HW.values()) + WIRE_GAP + STOP_T + SLOT_L + 2 * 2.0   # + radar bay + 2 mm gaps
report["hardware_row_length_mm"] = round(need, 1)
report["pod_interior_length_mm"] = round(POD_LEN - 0 - CAP_PLUG, 1)
report["hardware_standins"] = {k: list(v) for k, v in HW.items()}
report["bar_tube_run_mm"] = 2 * BAR_HALF
report["bar_with_pod_mm"] = 2 * BAR_HALF + POD_LEN + CAP_FLANGE
report["diffuser_mm"] = DIFF_LEN

# assembly interference (volume of pairwise overlap, mm3; touching = 0)
def at(m, dx):
    c = m.copy(); c.apply_translation([dx, 0, 0]); return c
# hardware stand-ins in the pod, from the floor outwards: radar, C3 stack, fuse group
radar_sb = lbox(bay_x0 + 0.2, bay_x1 - 0.2, D_FACE - RADAR_T, D_FACE, V_OFF - RADAR_W / 2, V_OFF + RADAR_W / 2)
c3_x1 = bay_x0 - 2.0; c3_x0 = c3_x1 - HW[list(HW)[0]][0]
c3_sb = fbox(225, c3_x0, c3_x1, -7.0, 5.0, -9.0, 9.0)       # 18 wide (across the flat) x 12 tall
fu_x1 = c3_x0 - 2.0; fu_x0 = fu_x1 - HW[list(HW)[1]][0]
fuse_sb = fbox(225, fu_x0, fu_x1, -7.5, 5.5, -9.0, 9.0)     # 18 x 13
report["hardware_x"] = {"radar": [round(bay_x0, 1), round(bay_x1, 1)], "c3_stack": [round(c3_x0, 1), round(c3_x1, 1)],
                        "fuse_group": [round(fu_x0, 1), round(fu_x1, 1)], "cap_plug_ends_at": round(x_pod0 + CAP_PLUG, 1),
                        "spare_mm": round(fu_x0 - (x_pod0 + CAP_PLUG), 1)}
assert fu_x0 > x_pod0 + CAP_PLUG, "hardware row runs into the cap"
asm = {"P4": at(P4, -300), "N1": at(N, -162.5), "P1": P1, "N2": at(N, 162.5), "P3": at(P3, 301),
       "pod": pod, "cap": cap, "window": win_in_place, "radar": radar_sb, "c3": c3_sb, "fuse": fuse_sb}
for i, x in enumerate(JOINT_X):
    c = P5.copy(); c.apply_translation([x, 3.657, 3.657]); asm[f"J{i}"] = c
names = list(asm)
ov = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = asm[names[i]], asm[names[j]]
        if (a.bounds[1] < b.bounds[0]).any() or (b.bounds[1] < a.bounds[0]).any():
            continue
        try:
            v = boolean(a, b, "intersection").volume
        except Exception:
            v = float("nan")
        if v > 1.0:
            ov[f"{names[i]}-{names[j]}"] = round(v, 1)
report["overlaps_mm3"] = ov
# the mount + camera: what touches what (mm3 of overlap; the ring's grip on the tube is by design: inner R 14.98 on 15)
mnt = {"tube_P1": P1, "clamp_cam": clamp_cam, "plate": plate_her, "screw": screw, "friction": friction,
       "turntable": turntable, "claw": claw, "camera": camera, "monitor": mon, "pod": pod, "P4": at(P4, -300),
       "P3": at(P3, 301), "N1": at(N, -162.5), "N2": at(N, 162.5),
       "usb_board": usb_board_m, "usb_jack": usb_jack_m, "usb_plug": usb_plug_m}
GRIP = {("tube_P1", "clamp_cam"), ("friction", "turntable")}   # by design: the ring's grip, the turntable's detents
mo, grip = {}, {}
for i, a in enumerate(mnt):
    for b in list(mnt)[i + 1:]:
        ma, mb = mnt[a], mnt[b]
        if (ma.bounds[1] < mb.bounds[0]).any() or (mb.bounds[1] < ma.bounds[0]).any():
            continue
        try:
            v = boolean(ma, mb, "intersection").volume
        except Exception:
            v = float("nan")
        if v > 0.5:
            (grip if (a, b) in GRIP else mo)[f"{a}-{b}"] = round(v, 1)
report["mount"]["overlaps_mm3"] = mo
report["mount"]["grip_mm3"] = grip
report["camera"]["clamp_cam_mm"] = bounds(clamp_cam)
xs = [m.bounds for m in asm.values()]
report["assembled_x_range"] = [round(min(b[0][0] for b in xs), 1), round(max(b[1][0] for b in xs), 1)]

# ------------------------------------------------- render parts + specs (guide pictures)
# Bar frame = render frame: z up, -y towards you, the light (and the radar) face down-forward.
import os
AS = f"{OUT}/assembly"
os.makedirs(AS, exist_ok=True)
for nm, m in {"pod": pod, "cap": cap, "window": win_in_place, "radar": radar_sb, "c3": c3_sb, "fuse": fuse_sb,
              "tube": at(P4, -300)}.items():
    m.export(f"{AS}/{nm}.stl")
BLACK, WHITE, GREEN, NAVY, AMBER = "#454b52", "#ece6d6", "#2e9b5f", "#3d5a99", "#e0a24a"
NV = np.array([0, NY, NZ]); TV = np.array([0, TY, TZ])


def P(nm, color, off=(0, 0, 0), opacity=1.0, glow=None):
    d = {"file": f"/out/assembly/{nm}.stl", "color": color, "offset": [float(v) for v in off], "opacity": opacity}
    if glow:
        d["emissive"], d["emissiveIntensity"] = glow, 0.9
    return d


inside = [P("radar", GREEN), P("c3", NAVY), P("fuse", AMBER)]
base = {"out": "/renders", "size": [2200, 1400], "shadow": 120, "exposure": 1.5}   # build.sh crops them
specs = {
    "pod": dict(base, parts=[P("pod", BLACK), P("cap", BLACK), P("window", WHITE), P("tube", BLACK)] + inside, views=[
        # looking at the flat face from the front, below: the white radar window
        {"name": "pod-window", "dir": [-0.35, -1.0, -0.55], "zoom": 0.7, "ground": False},
        # cut lengthwise through the middle: radar, C3, fuse group, cap in a row
        {"name": "pod-cutaway", "dir": [0.12, -TY, -TZ], "zoom": 0.5, "ground": False,
         "section": {"normal": [0.0, float(TY), float(TZ)], "at": 0.0}},
    ]),
    # pulled out of the open end in the order they go in (radar first, deepest)
    "exploded": dict(base, size=[2400, 1200], parts=[
        P("pod", BLACK), P("tube", BLACK),
        P("window", WHITE, tuple(16 * NV)),
        P("cap", BLACK, (-22, 0, 0)), P("fuse", AMBER, (-62, 0, 0)),
        P("c3", NAVY, (-118, 0, 0)), P("radar", GREEN, (-185, 0, 0))], views=[
        {"name": "pod-exploded", "dir": [-0.25, -1.0, -0.45], "zoom": 0.62, "ground": False}]),
}
# The whole bar, put together (pictures only: her tubes are not in git), and a 49" monitor stand-in.
# The diffuser for the pictures: a plate in the tube's opening, facing the light's direction (225).
diffuser_vis = trimesh.creation.box(extents=[700, 1.6, 22.0])
diffuser_vis.apply_translation([0, 8.2, 0])
diffuser_vis.apply_transform(trimesh.transformations.rotation_matrix(np.radians(225), [1, 0, 0]))
# Since 2026-12-04 with the mount (her plate, our clamp with the camera cup, the Brio's parts and a camera stand-in).
joints = trimesh.util.concatenate([at(P5, x).copy() for x in JOINT_X])
joints.apply_translation([0, 3.657, 3.657])
bar_parts = {"bar_p4": at(P4, -300), "bar_n1": at(N, -162.5), "bar_p1": P1, "bar_n2": at(N, 162.5),
             "bar_p3": at(P3, 301), "bar_joints": joints,
             "diffuser": diffuser_vis, "clamp_cam": clamp_cam, "plate": plate_her, "screw": screw,
             "friction": friction, "turntable": turntable, "claw": claw, "camera": camera,
             "usb_board": usb_board_m, "usb_jack": usb_jack_m}
lens = trimesh.creation.cylinder(radius=7.0, height=2.0, sections=48,
                                 transform=trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
lens.apply_translation([0, camera.bounds[0][1] - 0.9, (camera.bounds[0][2] + camera.bounds[1][2]) / 2])
bar_parts["lens"] = lens
for nm, m in bar_parts.items():
    m.export(f"{AS}/{nm}.stl")
usb_plug_m.export(f"{AS}/usb_plug.stl")
# what wiring.py (the pod's cables) needs to know about the pod
json.dump({"x_pod0": x_pod0, "x_disc0": x_disc0, "bore_r": 15.0 - POD_WALL,
           "flat_in": round(13 / np.sqrt(2) - POD_WALL, 2),   # her outline: R 15, the diffuser flat x + y = -13
           "bay_x": [bay_x0, bay_x1], "stop_x": [stop_x0, stop_x1], "c3_x": [c3_x0, c3_x1],
           "fuse_x": [fu_x0, fu_x1], "cap_plug_end": x_pod0 + CAP_PLUG, "cap_flange": [x_pod0 - CAP_FLANGE, x_pod0],
           "radar": {"aim": RADAR_AIM, "face": D_FACE, "v_off": V_OFF, "size": [RADAR_L, RADAR_W, RADAR_T]},
           "wire_hole": report["wire_hole"], "usb_wire_hole": report["usb_wire_hole"],
           "usb_mid": dict(usb_mid, board=list(USB_BOARD), jack=list(JACK)),
           "diffuser_c": 8.2, "mon_top": MON_TOP, "mon_front": MON_FRONT, "eye": [float(v) for v in EYE_W]},
          open(f"{AS}/info.json", "w"), indent=1)
MON = {"monitor": mon, "screen": screen}       # curved since 2026-12-04 (ASSUMED 1000R)
for nm, m in MON.items():
    m.export(f"{AS}/{nm}.stl")
TONE = {"diffuser": None, "camera": "#2b2e33", "lens": "#0d0f12", "screw": "#9aa1a8", "usb_board": "#1f1f22",
        "usb_jack": "#b8bcc2"}
BAR = [P(n, "#fffaf0", glow="#fff4e0") if n == "diffuser" else P(n, TONE.get(n, BLACK)) for n in bar_parts] + \
      [P("pod", BLACK), P("cap", BLACK), P("window", WHITE)]   # the diffuser glows: the light is on
SCREEN = [P("monitor", "#2a2d31"), P("screen", "#101317")]
specs["bar"] = dict(base, size=[2400, 900], shadowBias=-0.0005, normalBias=0.6, parts=BAR, views=[
    {"name": "bar-whole", "dir": [-0.18, -1.0, -0.42], "zoom": 0.5, "ground": False}])
# near: the screen is 0.6 mm in front of the body, too close for the depth buffer with a tiny near plane (stripes)
specs["bar-monitor"] = dict(base, size=[2200, 1100], near=40, far=9000, shadow=800, shadowBias=-0.0005, normalBias=0.6,
                           parts=BAR + SCREEN, views=[
    # from your chair: eyes about 65 cm away and a little below the bar
    {"name": "bar-monitor", "dir": [0.0, -1.0, -0.17], "zoom": 0.68, "ground": False}])
# the pod end, close: the white radar window looks the same way as the light (no monitor: its curved end would be in
# front of the pod)
specs["bar-pod-end"] = dict(base, size=[2200, 1100], shadowBias=-0.0005, normalBias=0.6, parts=BAR, views=[
    {"name": "bar-pod-end", "dir": [-0.55, -1.0, -0.45], "zoom": 0.2, "ground": False, "target": [-395.0, 0.0, 0.0]}])
# Across the pod at the radar: which way the light and the radar point (arrows), seen from the left end
def arrow(angle, length, x, start):
    a = np.radians(angle)
    d = np.array([0.0, np.cos(a), np.sin(a)])
    shaft = trimesh.creation.cylinder(radius=0.9, height=length, sections=24)
    head = trimesh.creation.cone(radius=2.6, height=6.0, sections=24)
    head.apply_translation([0, 0, length / 2])
    m = trimesh.util.concatenate([shaft, head])
    m.apply_translation([0, 0, length / 2])        # starts at the origin, points +z
    R = trimesh.geometry.align_vectors([0, 0, 1], d)
    m.apply_transform(R)
    m.apply_translation(np.array([x, 0, 0]) + start * d)
    return m
arrow(225, 34, xc, 10).export(f"{AS}/arrow_light.stl")
arrow(RADAR_AIM, 34, xc, 16).export(f"{AS}/arrow_radar.stl")
specs["pod-section"] = dict(base, size=[1600, 1400], parts=[P("pod", BLACK), P("window", WHITE), P("radar", GREEN),
                            P("arrow_light", "#f0b400", glow="#f0b400"), P("arrow_radar", "#2e9b5f", glow="#1f7a46")],
                            views=[{"name": "pod-section", "dir": [-1.0, -0.02, 0.05], "zoom": 0.9, "ground": False,
                                    "target": [float(xc), -8.0, -8.0], "section": {"normal": [1, 0, 0], "at": float(xc)}}])
# the camera on the clamp: close up from your side, cut through the middle (ring, neck, cup, turntable, claw), and
# its parts pulled up in the order they go on
CAM = [P("bar_p1", BLACK), P("bar_n1", BLACK), P("bar_n2", BLACK), P("diffuser", "#fffaf0", glow="#fff4e0"),
       P("clamp_cam", "#5a6068"), P("plate", BLACK), P("screw", "#9aa1a8"), P("friction", AMBER),
       P("turntable", GREEN), P("claw", NAVY), P("camera", "#2b2e33"), P("lens", "#0d0f12"),
       P("usb_board", "#1f1f22"), P("usb_jack", "#b8bcc2"), *SCREEN]
up = lambda n, dz: [q for q in CAM if q["file"].endswith(f"/{n}.stl")][0] | {"offset": [0.0, 0.0, dz]}
specs["camera"] = dict(base, size=[1800, 1400], near=20, shadow=160, shadowBias=-0.0005, normalBias=0.6, parts=CAM, views=[
    # (zoom is a share of the whole scene, and the monitor is 1.2 m wide: these frame about 150 mm)
    {"name": "cam-mount", "dir": [-0.7, -1.0, 0.45], "zoom": 0.13, "ground": False, "target": [0.0, 20.0, 40.0]},
    {"name": "cam-section", "dir": [-1.0, 0.0, 0.0], "zoom": 0.15, "ground": False, "target": [0.0, 30.0, 20.0],
     "section": {"normal": [1, 0, 0], "at": 0.0}}])
specs["camera-exploded"] = dict(base, size=[1400, 1800], shadow=160, parts=[
    P("bar_p1", BLACK), P("clamp_cam", "#5a6068"), up("friction", 22), up("turntable", 42), up("claw", 64),
    up("camera", 100), up("lens", 100)], views=[
    {"name": "cam-exploded", "dir": [-0.8, -1.0, 0.35], "zoom": 0.85, "ground": False, "target": [0.0, 0.0, 82.0]}])
# the USB-C port in the middle, from behind the monitor's top: the jack in the ring's window, the plug pulled back
specs["usb-middle"] = dict(base, size=[1800, 1300], near=20, shadow=160, shadowBias=-0.0005, normalBias=0.6, parts=[
    q for q in CAM if not q["file"].endswith(("/monitor.stl", "/screen.stl"))] + [
    P("usb_plug", "#d9dcdf", (0.0, 12.0, 0.0))], views=[
    {"name": "usb-middle", "dir": [1.0, 0.9, 0.3], "zoom": 0.3, "ground": False, "target": [0.0, 18.0, 8.0]}])
for nm, s in specs.items():
    json.dump(s, open(f"{OUT}/spec-{nm}.json", "w"))

# ---------------------------------------------------------------- the 3MF
# Build a modified copy of her 3mf: new objects added, her end cap removed.
src = {n: z3.read(n) for n in z3.namelist()}
header = src["3D/Objects/object_5.model"].decode().split("<resources>")[0]


def mesh_xml(oid, uuid, m):
    v = m.vertices; f = m.faces
    s = [header, "<resources>\n", f'  <object id="{oid}" p:UUID="{uuid}" type="model">\n   <mesh>\n    <vertices>\n']
    s += [f'     <vertex x="{a:.6g}" y="{b:.6g}" z="{c:.6g}"/>\n' for a, b, c in v]
    s += ["    </vertices>\n    <triangles>\n"]
    s += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in f]
    s += ["    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n"]
    return "".join(s)


def uid(kind, n):
    return {"w": f"{n:08x}-61cb-4c03-9d28-80fed5dfa1dc", "c": f"{n:04x}0000-b206-40ff-9872-83e8017abed1",
            "i": f"{n:08x}-b1ec-4553-aec9-835e5b724bb4", "m": f"{n:04x}0000-81cb-4c03-9d28-80fed5dfa1dc"}[kind]


new_mesh = {10: (16, N), 11: (17, pod), 12: (18, cap), 13: (19, diff_piece), 14: (40, window), 15: (41, clamp_local)}   # file -> (mesh object id, mesh)
# her clamp's own placement on plate 2 (lying on its side), for ours; z: our clamp is 32.2 wide, hers 28
HER_CLAMP = "1.35210515e-16 -2.07173834e-17 -1 0.154606851 0.987976073 1.23259516e-32 0.987976073 -0.154606851 2.11898069e-16"
# her standing transform (x -> z): rows (0,0,1)(-1,0,0)(0,-1,0)
STAND = "0 0 1 -1 0 0 0 -1 0"
FLAT = "1 0 0 0 1 0 0 0 1"
# wrapper id -> (mesh object id, component file, instance placement)
PLATE_DX = 307.2
items = []   # (wrapper_id, mesh_id, file, matrix, (x, y, z), plate)
def stand(n_len_half, x, y, plate): return (STAND, (x + (plate - 1) * PLATE_DX, y, n_len_half))
nid = 20
spec = [
    ("N1", 16, 10, *stand(SEG_NEW / 2, 185, 112, 1), 1),
    ("N2", 16, 10, *stand(SEG_NEW / 2, 185, 150, 1), 1),
    # extra joiners (her mesh object 4 / id 11); 2026-12-04: they were at x 250 and 275 on plate 2, off her bed
    ("J-a", 11, 4, *stand(5, 30, 30, 2), 2),
    ("J-b", 11, 4, *stand(5, 55, 30, 2), 2),
    # 2026-12-04: our clamp with the camera cup instead of hers, where hers was
    ("CLAMP", 41, 15, HER_CLAMP, (463.038264, 118.938117, CAM_W / 2), 2),
    # plate 3 (fixed 2026-11-28: the pod and cap used to stand on top of the diffusers)
    ("POD", 17, 11, *stand(-pod.bounds[0][0], 40, 175, 3), 3),    # raw x coordinates: min x (open end) on the bed
    ("CAP", 18, 12, *stand(-cap.bounds[0][0], 85, 175, 3), 3),    # flange (min x) on the bed
    ("D1", 19, 13, FLAT, (128 + 2 * PLATE_DX, 30, PT / 2), 3),
    ("D2", 19, 13, FLAT, (128 + 2 * PLATE_DX, 62, PT / 2), 3),
    ("D3", 19, 13, FLAT, (128 + 2 * PLATE_DX, 94, PT / 2), 3),
    ("WIN", 40, 14, *stand(-window.bounds[0][0], 130, 175, 3), 3),   # standing like the pod; white or clear filament
]
model = src["3D/3dmodel.model"].decode()
res_add, build_add, settings_obj, plates = [], [], [], {1: [], 2: [], 3: []}
for k, (name, mesh_id, fno, mat, (tx, ty, tz), plate) in enumerate(spec):
    wid = nid + k
    res_add.append(f' <object id="{wid}" p:UUID="{uid("w", 100 + k)}" type="model">\n  <components>\n'
                   f'   <component p:path="/3D/Objects/object_{fno}.model" objectid="{mesh_id}" p:UUID="{uid("c", 100 + k)}" transform="1 0 0 0 1 0 0 0 1 0 0 0" />\n'
                   f'  </components>\n </object>\n')
    build_add.append(f' <item objectid="{wid}" p:UUID="{uid("i", 100 + k)}" transform="{mat} {tx:.6f} {ty:.6f} {tz:.6f}" printable="1" />\n')
    plates[plate].append((wid, 900 + k))
    nm = {"N1": "Tube 175 (A)", "N2": "Tube 175 (B)", "J-a": "Joiner (new)", "J-b": "Joiner (new)",
          "POD": "Controller pod (radar)", "CAP": "End cap", "D1": "Diffuser 233 (1)", "D2": "Diffuser 233 (2)",
          "D3": "Diffuser 233 (3)", "WIN": "Radar window (white)", "CLAMP": "Clamp + camera cup"}[name]
    ext = (name in ("POD",))
    settings_obj.append(f'  <object id="{wid}">\n    <metadata key="name" value="{nm}"/>\n    <metadata key="extruder" value="1"/>\n'
                        f'    <part id="{mesh_id}" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n'
                        f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n    </part>\n  </object>\n')

# drop her end cap (object 10 wrapper, mesh file 8): the pod contains it; and her clamp (wrapper 8, mesh file 6):
# CLAMP replaces it
her_items = dict(re.findall(r'<item objectid="(\d+)" [^>]*transform="([^"]+)"', model))
for w in ("10", "8"):
    model = re.sub(rf' <object id="{w}" .*?</object>\n', "", model, flags=re.S)
    model = re.sub(rf' <item objectid="{w}" [^>]*/>\n', "", model)
model = model.replace(" </resources>", "".join(res_add) + " </resources>")
model = model.replace(" </build>", "".join(build_add) + " </build>")

ms = src["Metadata/model_settings.config"].decode()
for w in ("10", "8"):
    ms = re.sub(rf'  <object id="{w}">.*?  </object>\n', "", ms, flags=re.S)
    ms = re.sub(rf'    <model_instance>\n      <metadata key="object_id" value="{w}"/>.*?</model_instance>\n', "", ms, flags=re.S)
ms = ms.replace("  <plate>", "".join(settings_obj) + "  <plate>", 1)
# add instances to plates 1 and 2, then a new plate 3
def inst(wid, ident): return (f'    <model_instance>\n      <metadata key="object_id" value="{wid}"/>\n'
                              f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{ident}"/>\n    </model_instance>\n')
for pl in (1, 2):
    marker = f'<metadata key="plater_id" value="{pl}"/>'
    i = ms.index(marker); j = ms.index("  </plate>", i)
    ms = ms[:j] + "".join(inst(w, d) for w, d in plates[pl]) + ms[j:]
plate3 = ('  <plate>\n    <metadata key="plater_id" value="3"/>\n    <metadata key="plater_name" value="Pod, cap, diffuser"/>\n'
          '    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
          '    <metadata key="filament_maps" value="1"/>\n    <metadata key="filament_volume_maps" value="0"/>\n'
          + "".join(inst(w, d) for w, d in plates[3]) + "  </plate>\n")
# assembly section follows the plates; insert before <assemble> if present, else before </config>
k = ms.rfind("  </plate>") + len("  </plate>\n")
ms = ms[:k] + plate3 + ms[k:]

rels = src["3D/_rels/3dmodel.model.rels"].decode()
add = "".join(f' <Relationship Target="/3D/Objects/object_{n}.model" Id="rel-{n + 20}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for n in new_mesh)
rels = rels.replace("</Relationships>", add + "</Relationships>")
for n in (8, 6):
    rels = re.sub(rf' <Relationship Target="/3D/Objects/object_{n}.model"[^>]*/>\n', "", rels)

out3 = {}
for n, b in src.items():
    if n in ("3D/Objects/object_8.model", "3D/Objects/object_6.model") or n.startswith("Auxiliaries/Model Pictures") or n.startswith("Auxiliaries/Profile Pictures"):
        continue                                   # her cap (now in the pod) and her photos stay out
    out3[n] = b
_o1 = src["3D/Objects/object_1.model"].decode()
_id, _uu = re.search(r'<object id="(\d+)" p:UUID="([^"]+)"', _o1).groups()
out3["3D/Objects/object_1.model"] = mesh_xml(int(_id), _uu, P1).encode()   # her centre piece, with the USB-C slot
out3["3D/3dmodel.model"] = model.encode()
out3["Metadata/model_settings.config"] = ms.encode()
out3["3D/_rels/3dmodel.model.rels"] = rels.encode()
for n, (oid, m) in new_mesh.items():
    out3[f"3D/Objects/object_{n}.model"] = mesh_xml(oid, uid("m", 200 + n), m).encode()
with zipfile.ZipFile(f"{OUT}/Monitor_Light_Bar-700.3mf", "w", zipfile.ZIP_DEFLATED) as zo:
    zo.writestr("[Content_Types].xml", out3.pop("[Content_Types].xml"))
    for n, b in out3.items():
        zo.writestr(n, b)

# plates 2 and 3: footprints must not overlap, and stay on a 256 bed (plate 2 also holds her plate and 2 joiners)
MESH = {16: N, 17: pod, 18: cap, 19: diff_piece, 40: window, 41: clamp_local, 11: P5}
on = [(name, MESH[mesh_id], mat, t, plate) for name, mesh_id, fno, mat, t, plate in spec if plate in (2, 3)]
for w, m in (("12", P5), ("13", P5), ("15", P7)):                  # hers on plate 2
    t = [float(v) for v in her_items[w].split()]
    on.append((f"her-{w}", m, " ".join(map(str, t[:9])), t[9:], 2))
for pl in (2, 3):
    foot = {}
    for name, m, mat, (tx, ty, tz), plate in on:
        if plate != pl:
            continue
        R = np.array([float(v) for v in mat.split()]).reshape(3, 3)       # 3MF: p' = p . R + t
        v = m.vertices @ R + np.array([tx, ty, tz]) - [(pl - 1) * PLATE_DX, 0, 0]
        foot[name] = (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max(), v[:, 2].min())
    bad = [f"{a}-{b}" for i, a in enumerate(foot) for b in list(foot)[i + 1:]
           if foot[a][0] < foot[b][2] and foot[b][0] < foot[a][2] and foot[a][1] < foot[b][3] and foot[b][1] < foot[a][3]]
    report[f"plate{pl}_overlaps"] = bad
    report[f"plate{pl}_on_bed"] = {k: round(float(f[4]), 3) for k, f in foot.items()}
    report[f"plate{pl}_inside_256"] = all(f[0] >= 0 and f[1] >= 0 and f[2] <= 256 and f[3] <= 256 for f in foot.values())
    report[f"plate{pl}_footprints"] = {k: [round(float(v), 1) for v in f[:4]] for k, f in foot.items()}
# sanity: reload it
sc = trimesh.load(f"{OUT}/Monitor_Light_Bar-700.3mf")
report["3mf_reload_geometries"] = len(sc.geometry)
report["3mf_plates"] = {str(k): len(v) for k, v in plates.items()}
print(json.dumps(report, indent=1))
