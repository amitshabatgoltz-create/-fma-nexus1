"""The whole monster, built from the parts that worked: the click of click_test4 and the lock of lock_test.
Usage: python monster2.py -> head_1.stl (light arm, 1.6), head_2.stl (strong arm, 2.2), legs_and_cap.stl
All in print orientation: the head is upside down, its top on the bed."""
import math
import trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm
from click_test4 import arm_cs, frame_cs, wheel_cs, bend, box, rnd, THICK, H, ARM_X, ARM_Y, LAND_R
import lock_test as lk

WALL   = 1.6
BACK   = 11.5            # left and back outer faces (the core needs 9.5 + 0.4 + wall)
HEAD   = 23.0            # head height, including the H = 5 mm plate with the click arm
RIM    = 10.6            # height of the head's lower edge above the feet
FL1    = RIM + HEAD - H  # the plate rests here, on the disc of the legs
CORE_R = 9.0

def outline(t):
    b = bend(t)
    return -BACK, ARM_Y-t-b["drop"]-0.4-WALL, ARM_X+t+b["end"]+0.4+WALL, BACK

def head(t, marks):
    """upright, lower edge at z=0"""
    x0, y0, x1, y1 = outline(t); cx = (x0+x1)/2
    full = rnd(box(x0,y0,x1,y1), 2)
    old  = box(-10.4, y0-1, x1+1, 10.4)                       # the proven plate, grown on the left and back
    plate = (frame_cs(t) ^ old) + (full - old)
    plate += rnd(box(x0,y0,x1,y1), 2) - box(x0+2.5, y0+WALL, x1-WALL, y1-2.5)     # fill the seam and the outer corners
    plate -= CS.circle(LAND_R, 128)
    plate += arm_cs(t)
    ring = full - rnd(box(x0+WALL, y0+WALL, x1-WALL, y1-WALL), 0.6)
    h = plate.extrude(H-0.2).translate([0,0,HEAD-H]) + plate.offset(-0.15, JoinType.Miter).extrude(0.2).translate([0,0,HEAD-0.2])
    h += ring.extrude(HEAD-H+0.01)
    horn = poly([(-1,0),(4.5,0),(4.5,1),(-1,9)]).extrude(5.5).translate([0,0,-2.75]).rotate([90,0,0]).mirror([0,0,1])   # widest at the top
    cy = (y0+y1)/2
    h += horn.translate([x1,cy,HEAD]) + horn.mirror([1,0,0]).translate([x0,cy,HEAD])
    for k in range(marks):                                     # hidden marks, seen from below
        h -= M.cylinder(0.8, 0.7, 0.7, 24).translate([-8.6+2.2*k, 9.0-0.6*k, HEAD-H-0.01])
    # face: (x, distance from the top)
    eyes = poly([(-8.6,6.4),(-1.9,9.2),(-2.2,12.4),(-7.6,12.4)]) + poly([(8.6,7.2),(2.3,9.4),(3.0,12.0),(7.4,12.0)])
    mouth = [(-8.4,14.4)]
    for x in (-6.4,-3.1,0.2,3.5): mouth += [(x-0.7,14.7),(x+0.7,17.2),(x+2.1,14.7)]
    mouth += [(8.2,14.0),(6.6,19.4),(-6.4,19.4)]
    face = (eyes + poly(mouth)).extrude(WALL+2).translate([0,0,-WALL-1]).rotate([90,0,0]).mirror([0,0,1])
    return h - face.translate([cx, y0, HEAD])

def legs():
    c, hub = M.cylinder, 4.0
    b  = c(10.6, hub, hub, 64) + c(CORE_R-hub, hub, CORE_R, 96).translate([0,0,10.6-(CORE_R-hub)])
    b += c(FL1-2-10.6, CORE_R, CORE_R, 96).translate([0,0,10.6])
    b += c(9.5-CORE_R, CORE_R, 9.5, 96).translate([0,0,FL1-2-(9.5-CORE_R)]) + c(2, 9.5, 9.5, 96).translate([0,0,FL1-2])
    foot = M.cube([4.2,lk.FOOT,1.6], True).translate([lk.FOOT_R,0,0.8])
    root = M.cube([3,lk.FOOT-1,1], True).translate([3,0,8.8])
    leg = M.batch_hull([foot, root])
    for i in range(lk.LEGS): b += leg.rotate([0,0,360/lk.LEGS*(i+0.5)])
    b += top_part().translate([0,0,FL1-lk.FL1])
    return b

def top_part():
    """gear, neck and barb exactly as printed in lock_test"""
    return lk.legs() ^ M.cube([40,40,40]).translate([-20,-20,lk.FL1-0.01])

if __name__ == "__main__":
    L, C = legs(), lk.cap(); gear_top = FL1 + H + 0.6
    for i, t in enumerate(THICK):
        h = head(t, i+1); parts = len(h.decompose())
        for z in (RIM+0.02, RIM+0.58):
            hh = h.translate([0,0,z])
            print(f"head {i+1}, height {z:.2f}: overlap legs {max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))):.3f}, cap {(hh^C.translate([0,0,gear_top])).volume():.3f}, pieces {parts}")
        # the legs without teeth must be free at every angle
        bare = L - M.cylinder(H+1, LAND_R, LAND_R, 64).translate([0,0,FL1])
        print("   whole turn, without the gear:", round(max((h.translate([0,0,RIM+0.02]) ^ bare.rotate([0,0,a])).volume() for a in range(0,45,3)),3))
        # same click geometry as the tested frame
        a = h.slice(HEAD-2) ^ box(-4,-14,13.5,10); b = frame_cs(t) ^ box(-4,-14,13.5,10)
        print("   plate differs from the tested frame by", round((a-b).area()+(b-a).area(),2), "mm2")
        m = tm(h.rotate([180,0,0]).translate([0,0,HEAD])); m.export(f"head_{i+1}.stl")
        print("   watertight", m.is_watertight, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g")
    m = tm(L + C.translate([28,0,0])); m.apply_translation(-m.bounds[0]); m.export("legs_and_cap.stl")
    print("legs+cap watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
