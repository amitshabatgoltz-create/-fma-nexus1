"""Fourth click test (replaces test 3): ONE long, loose L-shaped arm.
It starts on the left, runs under the wheel and up the right side. Each tooth drags it far back,
lets go at a sharp edge, and its end slams into the solid body. Long arm = light to turn and little strain.
Turns clockwise only, seen from the handle side.
Usage: python click_test4.py -> click_test4.stl (2 frames + 1 wheel with a handle)"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm

TEETH, R_TOP, R_LOW = 8, 7.0, 4.6
H      = 5.0
LAND_R = R_TOP + 0.3
ARM_X  = 7.4                     # inner face of the upright part
ARM_Y  = -(LAND_R + 1.6 + 0.8)   # upper face of the part under the wheel
ROOT_X = -7.0
END_Y  = 6.0
TIP_R  = 5.0
STOP_GAP = 0.35
E_PETG = 1800
THICK  = (1.6, 2.2)              # 1 hole: light, 2 holes: strong

def wheel_cs():
    pts, p = [], 2*math.pi/TEETH
    at = lambda r, f: (r*math.cos(f*p), r*math.sin(f*p))
    for i in range(TEETH):
        for k in range(13): pts.append(at(R_LOW+(R_TOP-R_LOW)*k/12, i+0.96*k/12))
        pts.append(at(R_LOW, i+0.84))
    return CS([pts])

def pawl(): return poly([(TIP_R,0),(ARM_X+0.2,-0.15),(ARM_X+0.2,2.6)])
def box(x0,y0,x1,y1): return CS.square([x1-x0,y1-y0]).translate([x0,y0])
def rnd(c, r): return c.offset(-r, JoinType.Round, 2, 48).offset(r, JoinType.Round, 2, 48)

def bend(t):
    """tip pushed out by d = R_TOP-TIP_R: force, strain, corner drop, end travel"""
    a, b, d = -ARM_Y + t/2, ARM_X + t/2 - ROOT_X, R_TOP - TIP_R
    EI = E_PETG*H*t**3/12
    F = d*EI/(a**3/3 + a*a*b)
    return dict(F=F, strain=F*a*t/2/EI*100, drop=F*a*b*b/2/EI, end=d + END_Y*F*(a*a/2+a*b)/EI, turn=F*a*b/EI, energy=F*d/2)

def arm_cs(t):
    up, low = box(ARM_X, ARM_Y-t, ARM_X+t, END_Y), box(ROOT_X-1, ARM_Y-t, ARM_X+t, ARM_Y)
    a = up + low + poly([(ARM_X-1.5,ARM_Y-0.1),(ARM_X+0.1,ARM_Y-0.1),(ARM_X+0.1,ARM_Y+1.5)])      # strong inner corner
    a -= box(ARM_X+t-2, ARM_Y-t-1, ARM_X+t+1, ARM_Y-t+2) - CS.circle(2, 64).translate([ARM_X+t-2, ARM_Y-t+2])
    return a + pawl()

def frame_cs(t):
    b = bend(t)
    x1, y0 = ARM_X+t+b["end"]+0.4, ARM_Y-t-b["drop"]-0.4
    body = rnd(box(-10.5, y0-1.6, x1+1.6, 10.5), 2)
    room = box(ARM_X-STOP_GAP, y0, x1, END_Y+0.6) + box(ARM_X-1.1, y0, x1, 3.0)   # slot is narrow only at the block
    room += box(ROOT_X, y0, x1, ARM_Y+0.8) + box(ARM_X-3.0, -1.5, ARM_X, 3.2)
    cut = CS.circle(LAND_R, 128) + room
    root = poly([(ROOT_X-0.1,ARM_Y-t+0.1),(ROOT_X-0.1,y0-0.1),(ROOT_X+0.8,ARM_Y-t+0.1)])
    return (body - cut) + arm_cs(t) + root

def frame(t, holes):
    c = frame_cs(t)
    for k in range(holes): c -= CS.circle(0.8, 32).translate([-7+2.6*k, 8.2])
    return c.offset(-0.15, JoinType.Miter).extrude(0.2) + c.extrude(H-0.2).translate([0,0,0.2])

def wheel():
    w = M.cylinder(2, 9.5, 9.5, 96) + wheel_cs().extrude(H+0.4).translate([0,0,2])
    return w + (CS.circle(4.3, 64) + CS.square([3.0, 11.6], True)).extrude(16).translate([0,0,2+H+0.3])

def position(w, pw, slide):
    d = 2.6
    while d > 0 and (w ^ pw.translate([d-0.02, -slide*(d-0.02)])).area() < 1e-5: d -= 0.02
    return max(d, 0)

if __name__ == "__main__":
    s = M(); w0, p0 = rnd(wheel_cs(), 0.2), rnd(pawl(), 0.2)
    for i, t in enumerate(THICK):
        b = bend(t); sl = b["drop"]/(R_TOP-TIP_R); f = frame(t, i+1)
        e = [position(w0.rotate(-a/2), p0, sl) for a in range(91)]
        print(f"{i+1} holes:", {k: round(v,2) for k,v in b.items()}, "fall in 1 deg", round(max(e[j]-e[j+2] for j in range(89)),2), "of", round(max(e),2))
        # the arm fully pulled back must not touch the walls
        c = (ARM_X+t/2, ARM_Y-t/2)
        up = box(ARM_X, ARM_Y, ARM_X+t, END_Y).translate([-c[0],-c[1]]).rotate(-math.degrees(b["turn"]+b["F"]*c[1]**2/2/(E_PETG*H*t**3/12))).translate([c[0], c[1]-b["drop"]])
        walls = frame_cs(t) - arm_cs(t).offset(0.01, JoinType.Miter)
        print("   arm pulled back touches walls:", round((up ^ walls).area(),3), " pieces", len(f.decompose()),
              " overlap at rest", round(min((f ^ wheel().rotate([0,0,a]).translate([0,0,-2.2])).volume() for a in range(45)),3))
        s += f.translate([i*32,0,0])
    s += wheel().translate([62,0,0])
    m = tm(s); m.apply_translation(-m.bounds[0]); m.export("click_test4.stl")
    print("watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
