"""Lock test: the spinning legs + a snap-on cap. Uses either frame already printed from click_test4.stl.
Legs go in from below, the cap snaps on the stud above the frame, so nothing falls apart.
Usage: python lock_test.py -> lock_test.stl (legs + cap)"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import tm
from click_test4 import wheel_cs, frame_cs, frame, THICK, H, box

LEGS, FOOT, FOOT_R = 8, 3.8, 12.0
FL0, FL1 = 11.0, 13.0          # disc the frame rests on
GEAR1    = FL1 + H + 0.6       # cap sits here, clear of the frame
CAP_T, PLAY = 2.4, 0.3
NECK_R, BARB_R = 3.3, 4.1
BEAM_X, BEAM_W, BEAM_L, SLIT = 3.55, 1.0, 15.0, 0.6     # cap beams bend sideways, along the layers
CAP_R    = 10.5

def legs():
    c, hub = M.cylinder, 4.0
    b = c(FL0, hub, hub, 64) + c(9.5-hub, hub, 9.5, 96).translate([0,0,FL0-(9.5-hub)]) + c(FL1-FL0, 9.5, 9.5, 96).translate([0,0,FL0])
    foot = M.cube([4.2,FOOT,1.6], True).translate([FOOT_R,0,0.8])
    root = M.cube([3,FOOT-1,1], True).translate([3,0,FL0-1.2])
    leg = M.batch_hull([foot, root])
    for i in range(LEGS): b += leg.rotate([0,0,360/LEGS*(i+0.5)])
    b += wheel_cs().extrude(GEAR1-FL1+0.01).translate([0,0,FL1-0.01])
    z = GEAR1 + CAP_T + PLAY
    b += c(z-GEAR1+0.1, NECK_R, NECK_R, 64).translate([0,0,GEAR1-0.1])
    b += c(0.8, BARB_R, BARB_R, 64).translate([0,0,z]) + c(2.8, BARB_R, 2.0, 64).translate([0,0,z+0.8])
    return b

def cap():
    d = CS.circle(CAP_R, 128)
    cut = box(-BEAM_X, -BEAM_L/2, BEAM_X, BEAM_L/2)
    t = BARB_R + 0.25
    for s in (1,-1):
        cut -= box(-(BEAM_X-SLIT), t, BEAM_X-SLIT, BEAM_L) if s > 0 else box(-(BEAM_X-SLIT), -BEAM_L, BEAM_X-SLIT, -t)
        x = s*(BEAM_X+BEAM_W); cut += box(min(x,x+s*SLIT), -BEAM_L/2, max(x,x+s*SLIT), BEAM_L/2)
    c = d - cut
    return c.offset(-0.15, JoinType.Miter).extrude(0.2) + c.extrude(CAP_T-0.2).translate([0,0,0.2])

if __name__ == "__main__":
    L, C = legs(), cap()
    print("cap pieces", len(C.decompose()), " snap hold", round(BARB_R-BEAM_X,2), "mm each side, strain", round(1200*BEAM_W*(BARB_R-BEAM_X)/BEAM_L**2,1), "%")
    for i, t in enumerate(THICK):
        for name, z in (("low", FL1+0.02), ("high", GEAR1-H-0.02)):
            f = frame(t, i+1).translate([0,0,z])
            print(f"frame {i+1} {name}: legs overlap {min((f ^ L.rotate([0,0,a])).volume() for a in range(45)):.3f}, cap overlap {(f ^ C.translate([0,0,GEAR1])).volume():.3f}")
    print("cap seated:", round((C.translate([0,0,GEAR1+0.1]) ^ L).volume(),3), " cap pulled 0.6 up:", round((C.translate([0,0,GEAR1+0.6]) ^ L).volume(),2), "(must be > 0)")
    m = tm(L + C.translate([28,0,0])); m.apply_translation(-m.bounds[0]); m.export("lock_test.stl")
    print("watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
