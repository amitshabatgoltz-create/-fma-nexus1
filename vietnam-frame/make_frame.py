"""
Vietnam photo frame for a 300 x 245 mm print, split into 4 pieces that fit a 256x256x256 printer.

Print every piece FACE DOWN (the engraved front on the bed). No supports needed.
All sizes in mm. Change the parameters below and run:  python3 make_frame.py
"""
import math
import numpy as np
import trimesh
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection
from shapely.geometry.polygon import orient

# ---------------- parameters ----------------
PHOTO_W, PHOTO_H = 300.0, 245.0   # the photo
FIT = 0.5                          # clearance around the photo, each side
LIP = 5.0                          # how much the frame covers the photo edge, each side
BORDER = 28.0                      # visible frame width (from window edge to outside)
T = 14.0                           # total thickness
RABBET_DEPTH = 6.0                 # pocket at the back for glass/acrylic + photo + backing
CH_IN, CH_OUT = 2.5, 3.0           # 45 deg bevels on the front (window edge / outer edge)

ENGRAVE_D = 0.6                    # engraving depth
LINE = 0.8                         # engraving line width (2 lines of a 0.4 nozzle)

# dovetail joint
DT_NECK, DT_TAIL, DT_LEN = 8.0, 12.0, 10.0
CLEAR = 0.15                       # gap per side between tenon and socket
EF = 0.3                           # elephant-foot relief on the tenon's first 0.5 mm

# ---------------- derived ----------------
RW, RH = PHOTO_W + 2 * FIT, PHOTO_H + 2 * FIT          # rabbet (photo pocket)
WW, WH = PHOTO_W - 2 * LIP, PHOTO_H - 2 * LIP          # visible window
OW, OH = WW + 2 * BORDER, WH + 2 * BORDER              # outside
LIP_T = T - RABBET_DEPTH
print(f"outside {OW:.1f} x {OH:.1f} x {T}, window {WW} x {WH}, rabbet {RW} x {RH}")


def cs_from_shapely(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    rings = []
    for p in polys:
        p = orient(p, 1.0)
        rings.append(np.array(p.exterior.coords[:-1]))
        for h in p.interiors:
            rings.append(np.array(h.coords[:-1]))
    return CrossSection(rings)


def rect_cs(w, h):
    return CrossSection.square((w, h), center=True)


def prism(geom, z0, z1):
    return Manifold.extrude(cs_from_shapely(geom), z1 - z0).translate((0, 0, z0))


# ---------------- plain frame body ----------------
body = (Manifold.extrude(rect_cs(OW - 2 * CH_OUT, OH - 2 * CH_OUT), CH_OUT,
                         scale_top=(OW / (OW - 2 * CH_OUT), OH / (OH - 2 * CH_OUT)))
        + Manifold.extrude(rect_cs(OW, OH), T - CH_OUT).translate((0, 0, CH_OUT)))
win_bevel = Manifold.extrude(rect_cs(WW + 2 * CH_IN + 0.02, WH + 2 * CH_IN + 0.02), CH_IN + 0.01,
                             scale_top=(WW / (WW + 2 * CH_IN), WH / (WH + 2 * CH_IN))).translate((0, 0, -0.01))
win = Manifold.extrude(rect_cs(WW, WH), T + 2).translate((0, 0, -1))
rabbet = Manifold.extrude(rect_cs(RW, RH), RABBET_DEPTH + 1).translate((0, 0, LIP_T))
frame = body - win_bevel - win - rabbet

# ---------------- front decoration (2D) ----------------
# flat band on the front, between the two bevels
fx_in, fx_out = WW / 2 + CH_IN, OW / 2 - CH_OUT
fy_in, fy_out = WH / 2 + CH_IN, OH / 2 - CH_OUT
INSET = 1.6
lines = []

# two fine border lines running all round
for xi, yi in [(fx_in + INSET, fy_in + INSET), (fx_out - INSET, fy_out - INSET)]:
    lines.append(Polygon([(-xi, -yi), (xi, -yi), (xi, yi), (-xi, yi)]).exterior.buffer(LINE / 2))

# Dong Son bronze-drum motif: ringed circles with a centre dot, linked by tangent lines
R_RING, R_DOT, PITCH = 3.6, 1.1, 14.0


def dongson_chain(n_half, length_axis, band_c, sign):
    """circles along one side, mirrored about the middle (where the seam is)."""
    out = []
    for side in (+1, -1):
        centres = [side * (PITCH / 2 + k * PITCH) for k in range(n_half)]
        for c in centres:
            p = (c, band_c) if length_axis == "x" else (band_c, c)
            out.append(Point(p).buffer(R_RING + LINE / 2).difference(Point(p).buffer(R_RING - LINE / 2)))
            out.append(Point(p).buffer(R_DOT))
        a = math.acos(2 * R_RING / PITCH)
        for c1, c2 in zip(centres[:-1], centres[1:]):
            d = 1 if c2 > c1 else -1
            # internal tangent, mirrored on each half so the pattern is symmetric
            s = side * sign
            p1 = (c1 + d * R_RING * math.cos(a), band_c + s * R_RING * math.sin(a))
            p2 = (c2 - d * R_RING * math.cos(a), band_c - s * R_RING * math.sin(a))
            if length_axis == "y":
                p1, p2 = (p1[1], p1[0]), (p2[1], p2[0])
            out.append(LineString([p1, p2]).buffer(LINE / 2))
    return out


band_y = (fy_in + fy_out) / 2
band_x = (fx_in + fx_out) / 2
corner_gap = 3.0
n_top = int((WW / 2 - PITCH / 2 - R_RING - corner_gap) // PITCH) + 1
n_side = int((WH / 2 - PITCH / 2 - R_RING - corner_gap) // PITCH) + 1
for s in (+1, -1):
    lines += dongson_chain(n_top, "x", s * band_y, s)
    lines += dongson_chain(n_side, "y", s * band_x, s)


# lotus (hoa sen) in each corner, side view, outline only
def petal(h, w, bend=0.0):
    t = np.linspace(0, 1, 60)
    half = w / 2 * np.sin(np.pi * t ** 0.85) ** 1.1 * (1 - 0.25 * t)
    xc = bend * h * t ** 2
    L = [(xc[i] - half[i], t[i] * h) for i in range(len(t))]
    R = [(xc[i] + half[i], t[i] * h) for i in range(len(t))][::-1]
    return Polygon(L + R).buffer(0)


def lotus(S):
    layers = [affinity.rotate(petal(S * 0.70, S * 0.34, 0.25), 52, (0, 0)),
              affinity.rotate(petal(S * 0.70, S * 0.34, -0.25), -52, (0, 0)),
              affinity.rotate(petal(S * 0.88, S * 0.40, 0.12), 24, (0, 0)),
              affinity.rotate(petal(S * 0.88, S * 0.40, -0.12), -24, (0, 0)),
              petal(S, S * 0.42)]
    out = covered = None
    for p in reversed(layers):           # front petal first; hide the edges behind it
        e = p.exterior.buffer(LINE / 2)
        if covered is not None:
            e = e.difference(covered.buffer(-LINE / 2))
        out = e if out is None else out.union(e)
        covered = p if covered is None else covered.union(p)
    a = np.linspace(math.radians(200), math.radians(340), 40)
    arc = LineString([(S * 0.42 * math.cos(x), S * 0.10 + S * 0.42 * math.sin(x) * 0.55) for x in a]).buffer(LINE / 2)
    return out.union(arc)


LOTUS_SIZE = 13.0
lot = affinity.translate(lotus(LOTUS_SIZE), 0, -LOTUS_SIZE * 0.40)   # centre it
for sx in (+1, -1):
    for sy in (+1, -1):
        lines.append(affinity.translate(lot, sx * band_x, sy * band_y))

engraving2d = unary_union(lines)
engrave = prism(engraving2d, -1, ENGRAVE_D)

# ---------------- back features ----------------
back_feats = []
# keyhole hangers on the top side (screw head up to ~8 mm)
rab_y = RH / 2
back_band_y = (rab_y + OH / 2) / 2
for kx in (-70.0, 70.0):
    entry = Point(kx - 6 * np.sign(kx), back_band_y).buffer(4.6)
    chamber = unary_union([LineString([(kx - 6 * np.sign(kx), back_band_y), (kx + 6 * np.sign(kx), back_band_y)]).buffer(4.5), entry])
    slot = unary_union([LineString([(kx - 6 * np.sign(kx), back_band_y), (kx + 6 * np.sign(kx), back_band_y)]).buffer(2.3), entry])
    back_feats.append(prism(chamber, T - 7, T - 3))
    back_feats.append(prism(slot, T - 3, T + 1))
# pilot holes for the turn-buttons that hold the back board (2 per side)
PILOT_D, PILOT_DEPTH, PILOT_OFF = 2.2, 7.0, 4.5
pilots = [(x, s * (RH / 2 + PILOT_OFF)) for x in (-95, 95) for s in (1, -1)]
pilots += [(s * (RW / 2 + PILOT_OFF), y) for y in (-70, 70) for s in (1, -1)]
for (x, y) in pilots:
    back_feats.append(prism(Point(x, y).buffer(PILOT_D / 2, 24), T - PILOT_DEPTH, T + 1))

# ---------------- dovetail joints ----------------
rab_x = RW / 2
back_band_x = (rab_x + OW / 2) / 2


def dovetail_2d(grow=0.0):
    # along +u, centred on v=0; neck at u=0
    p = Polygon([(-2, -DT_NECK / 2), (0, -DT_NECK / 2), (DT_LEN, -DT_TAIL / 2),
                 (DT_LEN, DT_TAIL / 2), (0, DT_NECK / 2), (-2, DT_NECK / 2)])
    return p.buffer(grow, join_style=2) if grow else p


def place(geom, seam):
    """seam: (cx, cy, direction_angle_deg) the tenon points along direction."""
    cx, cy, ang = seam
    return affinity.translate(affinity.rotate(geom, ang, origin=(0, 0)), cx, cy)


def tenon(seam):
    lo = place(dovetail_2d().buffer(-EF, join_style=2), seam)
    hi = place(dovetail_2d(), seam)
    return prism(lo, 0, 0.5) + prism(hi, 0.5, T)


def socket(seam):
    return prism(place(dovetail_2d(CLEAR), seam), -1, T + 1)


# seams (male piece -> direction it points into its neighbour)
S_TOP = (0, back_band_y, 0)        # TL male -> TR
S_RIGHT = (back_band_x, 0, -90)    # TR male -> BR
S_BOT = (0, -back_band_y, 180)     # BR male -> BL
S_LEFT = (-back_band_x, 0, 90)     # BL male -> TL

BIG = 1000


def quad(sx, sy):
    return Manifold.cube((BIG, BIG, BIG)).translate((0 if sx > 0 else -BIG, 0 if sy > 0 else -BIG, -BIG / 2))


# small V-groove along every seam on the front (hides elephant foot, makes a clean line)
vx = Manifold.extrude(CrossSection([np.array([(-1.2, -1), (1.2, -1), (0, 0.5)])]), OH + 10).rotate((90, 0, 0)).translate((0, (OH + 10) / 2, 0))
vy = vx.rotate((0, 0, 90))
seam_v = vx + vy

pieces = {
    "1_top_left": ((-1, 1), S_TOP, S_LEFT),
    "2_top_right": ((1, 1), S_RIGHT, S_TOP),
    "3_bottom_right": ((1, -1), S_BOT, S_RIGHT),
    "4_bottom_left": ((-1, -1), S_LEFT, S_BOT),
}

out = {}
for name, ((sx, sy), male, female) in pieces.items():
    p = (frame ^ quad(sx, sy)) + tenon(male)
    p = p - socket(female)
    p = p - engrave - seam_v
    for f in back_feats:
        p = p - f
    mesh = p.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    b = tm.bounds
    tm.apply_translation(-b[0])  # put on the bed at origin, face down
    size = tm.extents
    print(f"{name}: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, watertight={tm.is_watertight}, "
          f"volume={tm.volume/1000:.0f} cm3")
    assert max(size) <= 256, "piece does not fit the printer"
    tm.export(f"frame_{name}.stl")
    out[name] = tm

# turn buttons (print 8)
tb = Polygon(LineString([(0, 0), (16, 0)]).buffer(5).exterior).difference(Point(0, 0).buffer(1.7))
tbm = prism(tb, 0, 2.5).to_mesh()
trimesh.Trimesh(np.asarray(tbm.vert_properties)[:, :3], np.asarray(tbm.tri_verts)).export("turn_button_x8.stl")

# whole frame, assembled, for preview
full = frame - engrave - seam_v
for f in back_feats:
    full = full - f
fm = full.to_mesh()
trimesh.Trimesh(np.asarray(fm.vert_properties)[:, :3], np.asarray(fm.tri_verts)).export("preview_assembled.stl")


