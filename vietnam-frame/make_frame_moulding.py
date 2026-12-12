"""
Slim "wooden moulding" photo frame for a 300 x 241 mm photo, fully printable:
4 frame pieces (dovetail joints), 2 back-panel halves, 8 snap-in turn buttons,
one sawtooth hanger in the middle of the top.

Print the frame pieces BACK DOWN (as exported). No supports: the only overhang is
the 3.5 mm ledge that the photo rests against, which is hidden behind the photo.
Wood-PLA gives the real wood look.   Run:  python3 make_frame_moulding.py
"""
import math, os
import numpy as np
import trimesh
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection, Mesh

os.makedirs("moulding", exist_ok=True)
os.chdir("moulding")

# ---------------- parameters ----------------
PHOTO_W, PHOTO_H = 300.0, 241.0
FIT = 0.5             # clearance around the photo, each side
LIP = 3.0             # frame covers this much of the photo edge, each side
B = 18.0              # visible frame width
PHOTO_T = 3.0         # the photo is 3 mm thick (mounted)
PANEL_BASE = 2.4     # back panel thickness
RABBET_D = PHOTO_T + PANEL_BASE - 0.1   # pocket depth; panel stands 0.1 mm proud
PANEL_T = RABBET_D - PHOTO_T + 0.1   # back panel stands 0.1 mm proud so the buttons press it
PANEL_FIT = 0.3       # panel clearance in the pocket, each side

# dovetail (only in the back part of the thickness, invisible from the front)
DT_NECK, DT_TAIL, DT_LEN, DT_H = 5.0, 7.5, 7.0, 5.0
CLEAR = 0.15
EF = 0.3              # elephant-foot relief on the tenon's first 0.4 mm

# ---------------- derived ----------------
RW, RH = PHOTO_W + 2 * FIT, PHOTO_H + 2 * FIT        # pocket
WW, WH = PHOTO_W - 2 * LIP, PHOTO_H - 2 * LIP        # window
OW, OH = WW + 2 * B, WH + 2 * B
S_RAB = (RW - WW) / 2                                 # pocket edge, measured from window edge


LIP_MIN = 3.0         # thickness of the lip in front of the photo
ZUP = max(0.0, RABBET_D + LIP_MIN - 7.0)   # raise the front so the lip stays strong

# ---------------- profile (s = outward from window edge, z = up from the back) ----------------
def front_curve():
    Z = ZUP
    pts = []
    # small round bead at the window edge
    for t in np.linspace(math.pi, 0, 16):
        pts.append((1.5 + 1.5 * math.cos(t), Z + 7.0 + 1.2 * math.sin(t)))
    pts.append((3.6, Z + 7.0))
    # cove rising to the top
    for th in np.linspace(0, math.pi / 2, 20)[1:]:
        pts.append((3.6 + 7.4 * math.sin(th), Z + 7.0 + 3.0 * (1 - math.cos(th))))
    # flat top, then round over to the outer side
    for ph in np.linspace(0, math.pi / 2, 14):
        pts.append((15.0 + 3.0 * math.sin(ph), Z + 7.0 + 3.0 * math.cos(ph)))
    return pts


T = 10.0 + ZUP
prof = [(0.0, 0.0), (B, 0.0)] + front_curve()[::-1]   # closed: back, outer side, front (outer->inner)
# drop exact duplicates
clean = []
for p in prof:
    if not clean or (abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6):
        clean.append(p)
prof = clean
print(f"outside {OW:.0f} x {OH:.0f} x {T:.0f} mm, window {WW:.0f} x {WH:.0f}, photo pocket {RW} x {RH}")


def sweep(profile):
    """mitred sweep of a closed (s,z) profile around the window rectangle."""
    n = len(profile)
    verts = []
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for (s, z) in profile:
        for (cx, cy) in corners:
            verts.append((cx * (WW / 2 + s), cy * (WH / 2 + s), z))
    tris = []
    for i in range(n):
        j = (i + 1) % n
        for k in range(4):
            l = (k + 1) % 4
            a, b, c, d = i * 4 + k, i * 4 + l, j * 4 + l, j * 4 + k
            tris += [(a, b, c), (a, c, d)]
    v = np.array(verts, dtype=np.float32)
    t = np.array(tris, dtype=np.uint32)
    tm = trimesh.Trimesh(v, t, process=True)
    if tm.volume < 0:
        tm.invert()
    return Manifold(Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                         tri_verts=np.asarray(tm.faces, dtype=np.uint32)))


def cs(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    rings = []
    for p in polys:
        p = orient(p, 1.0)
        rings.append(np.array(p.exterior.coords[:-1]))
        rings += [np.array(h.coords[:-1]) for h in p.interiors]
    return CrossSection(rings)


def prism(geom, z0, z1):
    return Manifold.extrude(cs(geom), z1 - z0).translate((0, 0, z0))


frame = sweep(prof)
pocket = Manifold.cube((RW, RH, RABBET_D + 1), center=True).translate((0, 0, (RABBET_D - 1) / 2))
frame = frame - pocket

# ---------------- back features ----------------
s_wall = (S_RAB + B) / 2                  # middle of the solid wall behind the pocket
y_wall, x_wall = WH / 2 + s_wall, WW / 2 + s_wall
cuts = []

# IKEA-style sawtooth hanger in the middle of the top: a pocket in the back whose
# upper edge has small teeth; the nail head goes in, the shank rests in a notch.
HANG_W, HANG_D, PITCH, TOOTH = 44.0, 4.5, 4.0, 1.6
s_lo, s_hi = S_RAB + 2.5, B - 4.0          # pocket from / to (measured from window edge)
pts = [(-HANG_W / 2, WH / 2 + s_lo)]
xs = np.arange(-HANG_W / 2, HANG_W / 2 + 1e-6, PITCH / 2)
for i, x in enumerate(xs):
    pts.append((x, WH / 2 + s_hi - (TOOTH if i % 2 == 0 else 0)))
pts.append((HANG_W / 2, WH / 2 + s_lo))
cuts.append(prism(Polygon(pts), -1, HANG_D))

# snap holes for the turn buttons: narrow mouth, wider chamber above (barbed peg clicks in)
HOLE_MOUTH, HOLE_CH, MOUTH_H, CH_H = 4.9, 5.7, 1.4, 2.2
BTN_OFF = S_RAB + 5.0                     # hole centre, from window edge
btn_xy = [(x, sy * (WH / 2 + BTN_OFF)) for x in (-85, 85) for sy in (1, -1)]
btn_xy += [(sx * (WW / 2 + BTN_OFF), y) for y in (-65, 65) for sx in (1, -1)]
for (x, y) in btn_xy:
    cuts.append(prism(Point(x, y).buffer(HOLE_MOUTH / 2, 32), -1, MOUTH_H))
    cuts.append(prism(Point(x, y).buffer(HOLE_CH / 2, 32), MOUTH_H, MOUTH_H + CH_H))
    # 45 deg cone roof so the chamber prints without support
    cuts.append(Manifold.cylinder(HOLE_CH / 2 - 0.2, HOLE_CH / 2, 0.2, 32).translate((x, y, MOUTH_H + CH_H - 0.01)))

# ---------------- dovetail joints ----------------
def dovetail(grow=0.0):
    p = Polygon([(-2, -DT_NECK / 2), (0, -DT_NECK / 2), (DT_LEN, -DT_TAIL / 2),
                 (DT_LEN, DT_TAIL / 2), (0, DT_NECK / 2), (-2, DT_NECK / 2)])
    return p.buffer(grow, join_style=2) if grow else p


def place(g, seam):
    cx, cy, ang = seam
    return affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), cx, cy)


def tenon(seam):
    return (prism(place(dovetail().buffer(-EF, join_style=2), seam), 0, 0.4)
            + prism(place(dovetail(), seam), 0.4, DT_H))


def socket(seam):
    return prism(place(dovetail(CLEAR), seam), -1, DT_H + CLEAR)


# seams 30 mm off centre (pinwheel), so the hanger is free and all 4 pieces have the same length
SHIFT = 30.0
S_TOP, S_RIGHT = (SHIFT, y_wall, 0), (x_wall, -SHIFT, -90)
S_BOT, S_LEFT = (-SHIFT, -y_wall, 180), (-x_wall, SHIFT, 90)
BIG = 1000


def quad(sx, sy):
    """pinwheel quarters: TL = x<SHIFT & y>SHIFT ... rotationally symmetric."""
    cx = {(-1, 1): SHIFT, (1, 1): SHIFT, (1, -1): -SHIFT, (-1, -1): -SHIFT}[(sx, sy)]
    cy = {(-1, 1): SHIFT, (1, 1): -SHIFT, (1, -1): -SHIFT, (-1, -1): SHIFT}[(sx, sy)]
    x0 = cx if sx > 0 else cx - BIG
    y0 = cy if sy > 0 else cy - BIG
    return Manifold.cube((BIG, BIG, BIG)).translate((x0, y0, -BIG / 2))


def export(m, name):
    me = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts))
    tm.apply_translation(-tm.bounds[0])
    e = tm.extents
    print(f"{name}: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm  watertight={tm.is_watertight}")
    assert max(e) <= 256
    tm.export(name)
    return tm


pieces = {
    "frame_1_top_left.stl": ((-1, 1), S_TOP, S_LEFT),
    "frame_2_top_right.stl": ((1, 1), S_RIGHT, S_TOP),
    "frame_3_bottom_right.stl": ((1, -1), S_BOT, S_RIGHT),
    "frame_4_bottom_left.stl": ((-1, -1), S_LEFT, S_BOT),
}
solid = {}
for name, ((sx, sy), male, female) in pieces.items():
    p = (frame ^ quad(sx, sy)) + tenon(male)
    p = p - socket(female)
    for c in cuts:
        p = p - c
    solid[name] = p
    export(p, name)

# ---------------- back panel: two halves with a half-lap in the middle ----------------
PW, PH = RW - 2 * PANEL_FIT, RH - 2 * PANEL_FIT
LAP = 10.0
half_t = PANEL_T / 2
# left half: full thickness up to x=-LAP/2, lower half-thickness tongue to x=+LAP/2
left = (Manifold.cube((PW / 2 - LAP / 2, PH, PANEL_T)).translate((-PW / 2, -PH / 2, 0))
        + Manifold.cube((LAP, PH, half_t)).translate((-LAP / 2, -PH / 2, 0)))
# right half: full thickness from x=+LAP/2, upper half-thickness tongue back to x=-LAP/2 (+fit)
right = (Manifold.cube((PW / 2 - LAP / 2, PH, PANEL_T)).translate((LAP / 2, -PH / 2, 0))
         + Manifold.cube((LAP - 0.2, PH, half_t)).translate((-LAP / 2 + 0.2, -PH / 2, half_t)))
export(left, "back_panel_left.stl")
# print the right half upside down so its tongue lies on the bed
export(right.rotate((180, 0, 0)), "back_panel_right.stl")

# ---------------- turn button with snap peg (print 8, peg up) ----------------
BTN_T = 2.0
lever = LineString([(0, 0), (13, 0)]).buffer(3.8, 32)
btn = prism(lever, 0, BTN_T)
shaft_r = (HOLE_MOUTH - 0.3) / 2
peg = (Manifold.cylinder(MOUTH_H + 0.3, shaft_r, shaft_r, 40).translate((0, 0, BTN_T))
       + Manifold.cylinder(1.6, HOLE_CH / 2 - 0.15, shaft_r - 0.4, 40).translate((0, 0, BTN_T + MOUTH_H + 0.3)))
PEG_TOP = BTN_T + MOUTH_H + 0.3 + 1.6
slit = Manifold.cube((1.0, 10, 3.5)).translate((-0.5, -5, PEG_TOP - 3.0))
button = btn + peg - slit
export(button, "turn_button_x8.stl")

# ---------------- assembled preview ----------------
full = frame
for c in cuts:
    full = full - c
me = full.to_mesh()
trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts)).export("preview_assembled.stl")

# assembled back preview: panel halves in the pocket + buttons turned inwards
z_panel = RABBET_D - PHOTO_T - PANEL_T
back = full + left.translate((0, 0, z_panel)) + right.translate((0, 0, z_panel))
for (x, y) in btn_xy:
    ang = math.degrees(math.atan2(-y, -x)) if abs(abs(y) - (WH / 2 + BTN_OFF)) > 1 else (-90 if y > 0 else 90)
    if abs(abs(x) - (WW / 2 + BTN_OFF)) < 1:
        ang = 180 if x > 0 else 0
    back = back + button.rotate((180, 0, 0)).rotate((0, 0, ang)).translate((x, y, 0))
me = back.to_mesh()
trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts)).export("preview_back.stl")
