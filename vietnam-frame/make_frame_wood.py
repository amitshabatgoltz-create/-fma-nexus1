"""
Slim "wood grain" photo frame for a 300 x 245 mm print, split into 4 pieces that fit a 256x256x256 printer.

Print every piece FACE DOWN (the engraved front on the bed). No supports needed.
All sizes in mm. Change the parameters below and run:  python3 make_frame.py
"""
import math
import numpy as np
import trimesh, os
os.makedirs("wood", exist_ok=True)
os.chdir("wood")
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection
from shapely.geometry.polygon import orient

# ---------------- parameters ----------------
PHOTO_W, PHOTO_H = 300.0, 245.0   # the photo
FIT = 0.5                          # clearance around the photo, each side
LIP = 5.0                          # how much the frame covers the photo edge, each side
BORDER = 22.0                      # visible frame width (from window edge to outside)
T = 12.0                           # total thickness
RABBET_DEPTH = 6.0                 # pocket at the back for glass/acrylic + photo + backing
CH_IN, CH_OUT = 1.5, 1.5           # 45 deg bevels on the front (window edge / outer edge)

ENGRAVE_D = 0.4                    # engraving depth
LINE = 0.5                         # engraving line width

# dovetail joint
DT_NECK, DT_TAIL, DT_LEN = 6.0, 9.0, 8.0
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
# Wood grain: each side has its own grain running along its length, meeting
# the next side at a 45 deg mitre (like a real wooden frame). Lines wander
# gently, break off now and then, and bend around one or two small knots.
band_w = fx_out - fx_in
GRAIN_SPACING = 2.4
MITRE_GAP = 0.6


def grain_side(length, seed):
    rng = np.random.default_rng(seed)
    u = np.linspace(-length / 2 - 30, length / 2 + 30, 900)
    knots = []
    for _ in range(rng.integers(1, 3)):
        knots.append((rng.uniform(-length * 0.38, length * 0.38), rng.uniform(band_w * 0.35, band_w * 0.65),
                      rng.uniform(5.0, 8.0)))
    # shared slow "flow" of the whole board, plus a little per-line wobble
    flow = sum(rng.uniform(0.25, 0.6) * np.sin(2 * np.pi * u / rng.uniform(120, 300) + rng.uniform(0, 6.3))
               for _ in range(2))
    out = []
    v0s = np.arange(1.0, band_w - 0.6, GRAIN_SPACING) + rng.uniform(-0.4, 0.4)
    for v0 in v0s:
        v = v0 + flow + 0.25 * np.sin(2 * np.pi * u / rng.uniform(40, 90) + rng.uniform(0, 6.3))
        for (uk, vk, wk) in knots:
            dv = v0 - vk
            push = 2.2 * np.sign(dv if dv != 0 else 1) * np.exp(-(dv / 3.2) ** 2)
            v = v + push * np.exp(-((u - uk) / wk) ** 2)
        # break the line into long strokes with small gaps
        keep = np.ones_like(u, dtype=bool)
        pos = u[0] + rng.uniform(0, 60)
        while pos < u[-1]:
            gap = rng.uniform(3, 10)
            keep &= ~((u > pos) & (u < pos + gap))
            pos += gap + rng.uniform(40, 140)
        segs, cur = [], []
        for ui, vi, k in zip(u, v, keep):
            if k:
                cur.append((ui, vi))
            elif cur:
                segs.append(cur); cur = []
        if cur:
            segs.append(cur)
        for sg in segs:
            if len(sg) > 3:
                out.append(LineString(sg).buffer(LINE / 2, cap_style=1))
    for (uk, vk, wk) in knots:            # the knot itself: two small nested ovals
        for r in (1.0, 1.9):
            e = affinity.scale(Point(uk, vk).buffer(r, 32), 1.8, 1.0)
            out.append(e.exterior.buffer(LINE / 2))
    return unary_union(out)


def trapezoid(side):
    if side == "top":
        return Polygon([(-fx_in, fy_in), (fx_in, fy_in), (fx_out, fy_out), (-fx_out, fy_out)])
    if side == "bottom":
        return Polygon([(-fx_in, -fy_in), (fx_in, -fy_in), (fx_out, -fy_out), (-fx_out, -fy_out)])
    if side == "right":
        return Polygon([(fx_in, -fy_in), (fx_in, fy_in), (fx_out, fy_out), (fx_out, -fy_out)])
    return Polygon([(-fx_in, -fy_in), (-fx_in, fy_in), (-fx_out, fy_out), (-fx_out, -fy_out)])


placements = {   # local (u along side, v from inner edge) -> frame xy
    "top": (OW, lambda g: affinity.translate(g, 0, fy_in), 11),
    "bottom": (OW, lambda g: affinity.translate(affinity.scale(g, -1, -1, origin=(0, 0)), 0, -fy_in), 23),
    "right": (OH, lambda g: affinity.translate(affinity.rotate(g, -90, origin=(0, 0)), fx_in, 0), 37),
    "left": (OH, lambda g: affinity.translate(affinity.rotate(g, 90, origin=(0, 0)), -fx_in, 0), 53),
}
for side, (length, place_fn, seed) in placements.items():
    g = place_fn(grain_side(length, seed))
    lines.append(g.intersection(trapezoid(side).buffer(-MITRE_GAP, join_style=2)))
# fine mitre lines at the four corners, like the joints of a wooden frame
for sx in (1, -1):
    for sy in (1, -1):
        lines.append(LineString([(sx * fx_in, sy * fy_in), (sx * fx_out, sy * fy_out)]).buffer(LINE / 2 * 0.8))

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
vx = Manifold.extrude(CrossSection([np.array([(-0.9, -1), (0.9, -1), (0, 0.4)])]), OH + 10).rotate((90, 0, 0)).translate((0, (OH + 10) / 2, 0))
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


