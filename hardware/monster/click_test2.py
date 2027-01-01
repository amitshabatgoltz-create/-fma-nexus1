"""Second click test: long spring arms (free at one end) that fall off sharp teeth on a bigger wheel.
Test 1 used short beams fixed at both ends, on a 6 mm stem with wavy lobes: no sudden fall, so no click.
Usage: python click_test2.py -> click_test2.stl (3 frames + 3 wheels with a handle)"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm

TEETH, R_TOP, R_LOW = 8, 6.0, 4.8
H       = 4.0      # frame and tooth height
HALF    = 12.0     # frame is 24 x 24
ARM_X   = 6.6      # inner face of the arm
ROOT_Y  = -9.5     # the arm is attached here, its tip touches the wheel at y=0
TIP_R   = R_LOW + 0.05
LAND_R  = R_TOP + 0.3
# (ramp share of each tooth, arm thickness): 0.5 = same both ways, 0.78 = slow climb, sudden fall
VERSIONS = ((0.5, 1.2), (0.78, 1.2), (0.78, 1.5))

def wheel_cs(ramp):
    pts, p = [], 2*math.pi/TEETH
    for i in range(TEETH):
        for k in range(12):                          # low point at angle 0, climbs over `ramp` of the pitch
            f = k/12*ramp; r = R_LOW+(R_TOP-R_LOW)*k/12
            pts.append((r*math.cos((i+f)*p), r*math.sin((i+f)*p)))
        pts.append((R_TOP*math.cos((i+ramp)*p), R_TOP*math.sin((i+ramp)*p)))
    return CS([pts])

def pawl(t):
    """tooth at the end of the right arm"""
    return poly([(ARM_X+0.2,-1.1),(TIP_R,-0.25),(TIP_R,0.25),(ARM_X+0.2,1.1)])

def frame_cs(t):
    sq = CS.square([2*HALF,2*HALF], True).offset(-2, JoinType.Round, 2, 48).offset(2, JoinType.Round, 2, 48)
    room = ARM_X + t + 1.6
    hole = CS.square([2*ARM_X, 2*abs(ROOT_Y)], True)
    lands = CS.square([8, 2*HALF], True) - CS.circle(LAND_R, 128)        # keep the wheel centred
    side = CS.square([room-ARM_X, abs(ROOT_Y)*2]).translate([ARM_X, ROOT_Y])
    arm = CS.square([t, 1.3-ROOT_Y+1]).translate([ARM_X, ROOT_Y-1]) + pawl(t)
    fillet = poly([(ARM_X+t-0.1,ROOT_Y-0.1),(ARM_X+t+0.8,ROOT_Y-0.1),(ARM_X+t-0.1,ROOT_Y+1.2)])
    cut = (hole - lands) + side + side.rotate(180)
    keep = arm + fillet
    return sq - (cut - keep - keep.rotate(180))

def frame(t, holes):
    c = frame_cs(t)
    for k in range(holes): c -= CS.circle(0.8, 32).translate([2.6*(k-(holes-1)/2), 9.7])
    return c.offset(-0.15, JoinType.Miter).extrude(0.2) + c.extrude(H-0.2).translate([0,0,0.2])   # first layer a bit narrower

def wheel(ramp):
    w = M.cylinder(2, 9.5, 9.5, 96)
    w += wheel_cs(ramp).extrude(H+0.4).translate([0,0,2])
    grip = CS.circle(4.4, 64) + CS.square([3.0, 11.4], True)
    return w + grip.extrude(18).translate([0,0,2+H+0.3])

def lift(ramp, t, a):
    """how far the arm tip must move out when the wheel is at angle a"""
    w = wheel_cs(ramp).rotate(a); lo, hi = 0.0, 3.0
    for _ in range(14):
        m = (lo+hi)/2
        if (w ^ pawl(t).translate([m,0])).area() > 1e-5: lo = m
        else: hi = m
    return hi

if __name__ == "__main__":
    s = M()
    for i, (ramp, t) in enumerate(VERSIONS):
        L = -ROOT_Y; e = [lift(ramp, t, -a) for a in range(0, 46)]
        fall = max(e[k]-e[k+1] for k in range(45)); rise = max(e[k+1]-e[k] for k in range(45))
        d = max(e); k = 1800*H*t**3/(4*L**3)
        f = frame(t, i+1); w = wheel(ramp)
        rest = (f ^ w.translate([0,0,-2.2])).volume()
        print(f"{i+1} holes: tip moves {d:.2f} mm, biggest step per degree: up {rise:.2f} down {fall:.2f}, "
              f"push {k*d:.1f} N, strain {150*t*d/L**2:.1f}%, overlap at rest {rest:.3f}, pieces {len(f.decompose())}")
        print("   ", *[f"{x:.2f}" for x in e[::3]])
        s += f.translate([i*28,0,0]) + w.translate([i*28,26,0])
    m = tm(s); m.apply_translation(-m.bounds[0]); m.export("click_test2.stl")
    print("watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
