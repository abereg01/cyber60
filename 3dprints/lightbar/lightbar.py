#!/usr/bin/env python3
"""Monitor light bar, 700 mm version for a 49" super-wide screen.

Starts from "DIY Monitor Light Bar" by Made by Jade (MakerWorld, personal use),
read from IN/Monitor_Light_Bar.3mf and IN/Monitor+Light+Bar+-+Diffuser.stl.
Her files are NOT in git (licence); this script is, and so are the two parts
that are ours (controller pod + USB-C cap).

What changes (nothing else):
  * Bar 350 -> 700 mm: two more plain tube segments (copies of her plain
    100 mm piece, stretched to 175 mm) and two more joiners. The mount stays
    on her centre piece, so it ends up at the middle of the bar.
  * Diffuser 350 -> 700 mm (printed in 3 x 233.3 mm; one 700 mm STL as well).
  * Her left end cap becomes a CONTROLLER POD: a hollow end piece in the same
    outline with a bore for the ESP32-C3 + level-shifter board, a wire hole into
    the tube, and a USB-C end cap. The encoder is not built (the KNOB steers it).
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
USB_W, USB_H = 9.4, 3.6   # receptacle shell 8.94 x 3.26 + 0.3 fit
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
cap = boolean(boolean(flange, ring, "union"), ring_i, "difference")
usb_ang = -45.0                                       # long side parallel to the diffuser face
usb = extrude_x(rrect(0, 0, USB_W, USB_H, 1.0, usb_ang), x_pod0 - CAP_FLANGE - 1, x_pod0 + 1)
cap = boolean(cap, usb, "difference")
# shelf behind the flange so the breakout's board has something to push against: a plain
# flange face. (Breakout is glued; its jack goes through the hole, flush with the outside.)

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
write_stl(diff_full, "Monitor+Light+Bar+-+Diffuser-700.stl")
write_stl(diff_piece, "lightbar-diffuser-233.stl")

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
report["usb_c_hole_mm"] = [USB_W, USB_H]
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
# The clip and arm from her original are left out: they hang the bar on the monitor's top edge.
joints = trimesh.util.concatenate([at(P5, x).copy() for x in JOINT_X])
joints.apply_translation([0, 3.657, 3.657])
bar_parts = {"bar_p4": at(P4, -300), "bar_n1": at(N, -162.5), "bar_p1": P1, "bar_n2": at(N, 162.5),
             "bar_p3": at(P3, 301), "bar_joints": joints,
             "diffuser": diffuser_vis}
for nm, m in bar_parts.items():
    m.export(f"{AS}/{nm}.stl")
MON = {"monitor": trimesh.creation.box(extents=[1200, 30, 360]), "screen": trimesh.creation.box(extents=[1180, 1, 340])}
MON["monitor"].apply_translation([0, 20 + 15, -25 - 180])
MON["screen"].apply_translation([0, 19.4, -25 - 180])
for nm, m in MON.items():
    m.export(f"{AS}/{nm}.stl")
BAR = [P(n, "#fffaf0", glow="#fff4e0") if n == "diffuser" else P(n, BLACK) for n in bar_parts] + \
      [P("pod", BLACK), P("cap", BLACK), P("window", WHITE)]   # the diffuser glows: the light is on
SCREEN = [P("monitor", "#2a2d31"), P("screen", "#101317")]
specs["bar"] = dict(base, size=[2400, 900], shadowBias=-0.0005, normalBias=0.6, parts=BAR, views=[
    {"name": "bar-whole", "dir": [-0.18, -1.0, -0.42], "zoom": 0.5, "ground": False}])
specs["bar-monitor"] = dict(base, size=[2200, 1100], far=9000, shadow=800, shadowBias=-0.0005, normalBias=0.6,
                           parts=BAR + SCREEN, views=[
    # from your chair: eyes about 65 cm away and a little below the bar
    {"name": "bar-monitor", "dir": [0.0, -1.0, -0.17], "zoom": 0.68, "ground": False},
    # the pod end, close: the white radar window looks the same way as the light
    {"name": "bar-pod-end", "dir": [-0.55, -1.0, -0.45], "zoom": 0.16, "ground": False,
     "target": [-395.0, 0.0, 0.0]}])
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


new_mesh = {10: (16, N), 11: (17, pod), 12: (18, cap), 13: (19, diff_piece), 14: (40, window)}   # file -> (mesh object id, mesh)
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
    ("J-a", 11, 4, *stand(5, 250, 140, 2), 2),   # extra joiners (her mesh object 4 / id 11)
    ("J-b", 11, 4, *stand(5, 275, 140, 2), 2),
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
          "POD": "Controller pod (radar)", "CAP": "USB-C end cap", "D1": "Diffuser 233 (1)", "D2": "Diffuser 233 (2)",
          "D3": "Diffuser 233 (3)", "WIN": "Radar window (white)"}[name]
    ext = (name in ("POD",))
    settings_obj.append(f'  <object id="{wid}">\n    <metadata key="name" value="{nm}"/>\n    <metadata key="extruder" value="1"/>\n'
                        f'    <part id="{mesh_id}" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n'
                        f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n    </part>\n  </object>\n')

# drop her end cap (object 10 wrapper, mesh file 8): the pod contains it
model = re.sub(r' <object id="10" .*?</object>\n', "", model, flags=re.S)
model = re.sub(r' <item objectid="10" [^>]*/>\n', "", model)
model = model.replace(" </resources>", "".join(res_add) + " </resources>")
model = model.replace(" </build>", "".join(build_add) + " </build>")

ms = src["Metadata/model_settings.config"].decode()
ms = re.sub(r'  <object id="10">.*?  </object>\n', "", ms, flags=re.S)
ms = ms.replace("  <plate>", "".join(settings_obj) + "  <plate>", 1)
ms = re.sub(r'    <model_instance>\n      <metadata key="object_id" value="10"/>.*?</model_instance>\n', "", ms, flags=re.S)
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
rels = re.sub(r' <Relationship Target="/3D/Objects/object_8.model"[^>]*/>\n', "", rels)

out3 = {}
for n, b in src.items():
    if n == "3D/Objects/object_8.model" or n.startswith("Auxiliaries/Model Pictures") or n.startswith("Auxiliaries/Profile Pictures"):
        continue                                   # her cap (now in the pod) and her photos stay out
    out3[n] = b
out3["3D/3dmodel.model"] = model.encode()
out3["Metadata/model_settings.config"] = ms.encode()
out3["3D/_rels/3dmodel.model.rels"] = rels.encode()
for n, (oid, m) in new_mesh.items():
    out3[f"3D/Objects/object_{n}.model"] = mesh_xml(oid, uid("m", 200 + n), m).encode()
with zipfile.ZipFile(f"{OUT}/Monitor_Light_Bar-700.3mf", "w", zipfile.ZIP_DEFLATED) as zo:
    zo.writestr("[Content_Types].xml", out3.pop("[Content_Types].xml"))
    for n, b in out3.items():
        zo.writestr(n, b)

# plate 3 is all ours: footprints must not overlap
MESH = {16: N, 17: pod, 18: cap, 19: diff_piece, 40: window}
foot = {}
for name, mesh_id, fno, mat, (tx, ty, tz), plate in spec:
    if plate != 3:
        continue
    R = np.array([float(v) for v in mat.split()]).reshape(3, 3)       # 3MF: p' = p . R + t
    v = MESH[mesh_id].vertices @ R + np.array([tx, ty, tz]) - [2 * PLATE_DX, 0, 0]
    foot[name] = (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max(), v[:, 2].min())
bad = [f"{a}-{b}" for i, a in enumerate(foot) for b in list(foot)[i + 1:]
       if foot[a][0] < foot[b][2] and foot[b][0] < foot[a][2] and foot[a][1] < foot[b][3] and foot[b][1] < foot[a][3]]
report["plate3_overlaps"] = bad
report["plate3_on_bed"] = {k: round(float(f[4]), 3) for k, f in foot.items()}
report["plate3_inside_256"] = all(f[0] >= 0 and f[1] >= 0 and f[2] <= 256 and f[3] <= 256 for f in foot.values())
# sanity: reload it
sc = trimesh.load(f"{OUT}/Monitor_Light_Bar-700.3mf")
report["3mf_reload_geometries"] = len(sc.geometry)
report["3mf_plates"] = {str(k): len(v) for k, v in plates.items()}
print(json.dumps(report, indent=1))
