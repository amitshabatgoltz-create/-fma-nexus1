"""Third click test, after the original toy: the wheel pulls an arm back, lets go at a sharp edge,
and the arm slams into a solid block (not into the next tooth).
Turns one way only: clockwise, seen from the handle side.
Usage: python click_test3.py -> click_test3.stl (3 frames + 1 wheel with a handle that fits all of them)"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm

TEETH, R_TOP, R_LOW = 8, 6.6, 4.8
H      = 5.0
HALF   = 13.0
ARM_X  = 7.0       # inner face of the arm
ROOT_Y = -11.0
END_Y  = 6.0       # the arm goes past the wheel, its end hits the block
TIP_R  = 5.2       # the point never reaches the bottom of the wheel: the block stops the arm first
STOP_GAP = 0.35    # printed gap between arm and block
LAND_R = R_TOP + 0.3
VERSIONS = ((1.2, 1), (1.6, 1), (1.2, 2))     # arm thickness, number of arms

def wheel_cs():
    pts, p = [], 2*math.pi/TEETH
    at = lambda r, f: (r*math.cos(f*p), r*math.sin(f*p))
    for i in range(TEETH):
        for k in range(13): pts.append(at(R_LOW+(R_TOP-R_LOW)*k/12, i+0.96*k/12))   # slow climb, sharp crest
        pts.append(at(R_LOW, i+0.86))                                               # cut back under the crest
    return CS([pts])

def pawl():   # flat on the side where the crest leaves, so nothing slows the fall
    return poly([(TIP_R,0),(ARM_X+0.2,-0.15),(ARM_X+0.2,2.2)])

def frame_cs(t, arms):
    sq = CS.square([2*HALF,2*HALF], True).offset(-2, JoinType.Round, 2, 48).offset(2, JoinType.Round, 2, 48)
    hole = CS.circle(LAND_R, 128)
    bend = (R_TOP-TIP_R)*(1+1.5*END_Y/-ROOT_Y)
    room = CS.square([ARM_X+t+bend+0.3-(ARM_X-STOP_GAP), END_Y+0.6-ROOT_Y]).translate([ARM_X-STOP_GAP, ROOT_Y])
    room += CS.square([1.0, 3.0-ROOT_Y]).translate([ARM_X-0.9, ROOT_Y])              # wider slot, except at the block
    near = CS.square([3.0, 4.0]).translate([ARM_X-2.5, -1.2])                       # space for the point
    arm = CS.square([t, END_Y-ROOT_Y+1]).translate([ARM_X, ROOT_Y-1]) + pawl()
    arm += poly([(ARM_X+t-0.1,ROOT_Y-0.1),(ARM_X+t+1,ROOT_Y-0.1),(ARM_X+t-0.1,ROOT_Y+1.5)])
    one = (room + near) - arm
    cut = hole - arm + one
    if arms == 2: cut = (hole - arm - arm.rotate(180)) + one + one.rotate(180)
    return sq - cut

def frame(t, arms, holes):
    c = frame_cs(t, arms)
    for k in range(holes): c -= CS.circle(0.8, 32).translate([2.6*(k-(holes-1)/2), 10.4])
    return c.offset(-0.15, JoinType.Miter).extrude(0.2) + c.extrude(H-0.2).translate([0,0,0.2])

def wheel():
    w = M.cylinder(2, 10, 10, 96) + wheel_cs().extrude(H+0.4).translate([0,0,2])
    return w + (CS.circle(4.4, 64) + CS.square([3.0, 11.4], True)).extrude(16).translate([0,0,2+H+0.3])

def soft(c, r=0.2): return c.offset(-r, JoinType.Round, 2, 48).offset(r, JoinType.Round, 2, 48)  # corners as a nozzle leaves them

def lift(w, pw):
    """arm position, coming from outside, when it first touches the wheel (0 = at rest, not touching)"""
    d = 2.2
    while d > 0 and (w ^ pw.translate([d-0.02,0])).area() < 1e-5: d -= 0.02
    return max(d, 0)

if __name__ == "__main__":
    w0, p0 = soft(wheel_cs()), soft(pawl())
    e = [lift(w0.rotate(-a/2), p0) for a in range(0, 91)]
    print("arm position every 2.5 deg, rounded corners:", *[f"{x:.2f}" for x in e[::5]])
    print("biggest fall within 1 degree:", round(max(e[i]-e[i+2] for i in range(89)), 2), "mm of", round(max(e),2))
    s = M(); L = -ROOT_Y; d = R_TOP-TIP_R
    for i, (t, arms) in enumerate(VERSIONS):
        f = frame(t, arms, i+1); k = 1800*H*t**3/(4*L**3)
        free = min((f ^ wheel().rotate([0,0,a/2]).translate([0,0,-2.2])).volume() for a in range(90))
        print(f"{i+1} holes: push {k*d:.1f} N, energy {k*d*d/2*arms:.1f} mJ, strain {150*t*d/L**2:.1f}%, pieces {len(f.decompose())}, overlap at rest {free:.3f}")
        s += f.translate([i*30,0,0])
    s += wheel().translate([30,27,0])
    m = tm(s); m.apply_translation(-m.bounds[0]); m.export("click_test3.stl")
    print("watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
