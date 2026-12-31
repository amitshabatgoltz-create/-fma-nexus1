"""Small, quick test of the click only: 3 plates (the top of the head) + 3 knobs (the top of the legs).
v1 bent its spring beams by only 0.15-0.25 mm, which print tolerance swallowed: no click.
v2: a tooth on each beam drops into grooves on the stem.
Usage: python click_test.py -> click_test.stl"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm, TOP

LOBES, R_PEAK, R_VALLEY = 6, 3.1, 2.5
BARB_R = 3.2
BEAM_IN, BEAM_W, BEAM_L, SLIT = 3.3, 1.2, 15.0, 0.6
BENDS  = (0.35, 0.5, 0.65)     # how far each beam is pushed per click: 1 / 2 / 3 holes
PLATE  = (18, 20)

def stem_cs():
    n = 240
    return CS([[((R_VALLEY+(R_PEAK-R_VALLEY)*abs(math.cos(LOBES/2*a)))*math.cos(a),
                 (R_VALLEY+(R_PEAK-R_VALLEY)*abs(math.cos(LOBES/2*a)))*math.sin(a))
                for a in (2*math.pi*i/n for i in range(n))]])

def spring_cut(bend):
    """What is removed from the plate: leaves two beams with a tooth each, and two centring tongues."""
    cut = CS.square([2*BEAM_IN, BEAM_L], True)
    t_end = BARB_R + 0.25
    tl = BEAM_L/2 - t_end + 1
    for s in (1,-1):
        cut -= CS.square([2*(BEAM_IN-SLIT), tl], True).translate([0, s*(t_end+tl/2)])
        cut += CS.square([SLIT, BEAM_L], True).translate([s*(BEAM_IN+BEAM_W+SLIT/2), 0])
        tip = R_PEAK - bend
        cut -= poly([(s*(BEAM_IN+0.1),-1.3),(s*tip,-0.3),(s*tip,0.3),(s*(BEAM_IN+0.1),1.3)])
    return cut

def plate(bend, holes):
    p = CS.square(list(PLATE), True).offset(-2, JoinType.Round, 2, 48).offset(2, JoinType.Round, 2, 48) - spring_cut(bend)
    for k in range(holes): p -= CS.circle(0.8, 32).translate([7, 7-2.6*k])
    return p.extrude(TOP)

def knob():
    grip = CS.circle(8, 96)
    for i in range(12): grip -= CS.circle(1.0, 24).translate([8.2,0]).rotate(30*i)
    k = grip.extrude(3)
    top = 3 + TOP + 0.4
    k += stem_cs().extrude(top-2.9).translate([0,0,2.9])
    k += M.cylinder(0.6, BARB_R, BARB_R, 64).translate([0,0,top])
    return k + M.cylinder(2.4, BARB_R, 1.6, 64).translate([0,0,top+0.6])

if __name__ == "__main__":
    s = M()
    for i, b in enumerate(BENDS):
        p = plate(b, i+1)
        # needed beam movement at each angle, measured on the real shapes
        need = []
        for a in range(0, 60, 5):
            st = stem_cs().rotate(a); d = 0.0
            while (st ^ (CS.square([1.2,0.6], True).translate([R_PEAK-b+d+0.6,0]))).area() > 1e-4: d += 0.01
            need.append(round(d,2))
        print(f"{i+1} holes: beam movement every 5 deg", need, "pieces", len(p.decompose()),
              f"barb hold {BARB_R-(R_PEAK-b):.2f} mm each side, strain {12*BEAM_W*b/BEAM_L**2*100:.1f}%")
        s += p.translate([i*22, 0, 0]) + knob().translate([i*22, 21, 0])
    t = tm(s); t.apply_translation(-t.bounds[0]); t.export("click_test.stl")
    print("watertight", t.is_watertight, "bodies", t.body_count, t.extents.round(1), f"{t.volume/1000*1.27:.1f} g if solid")
