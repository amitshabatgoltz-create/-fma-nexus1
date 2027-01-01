"""Sugar-skull head (an original face in the folk-art style), skeleton legs and a flower cap.
Same mechanism and fits as monster3. Made for a clear / white head with dark bones inside.
Usage: python skull.py -> head_skull.stl, skull_legs_and_cap.stl"""
import math
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm
from click_test4 import box, LAND_R, H
import lock_test as lk, monster3 as m3
from monster3 import bar, HEAD, HALF, WALL, RIM, FL1, CORE_R, GUIDE, FACE_END

def flower(r, n, pr):
    f = CS.circle(r, 48)
    for i in range(n): f += CS.circle(pr, 32).translate([r,0]).rotate(360/n*(i+0.5))
    return f

def smile(x): return 15.9 - 1.9*(x/8.6)**2          # distance from the top of the head

def face():
    f = flower(2.9, 8, 1.15).translate([-5.6,8.9]) + flower(2.9, 8, 1.15).translate([5.6,8.9])
    # nose: two drops leaning on each other
    f += poly([(-0.35,10.8),(-0.35,13.2),(-1.9,13.2),(-1.9,12.4)]) + poly([(0.35,10.8),(0.35,13.2),(1.9,13.2),(1.9,12.4)])
    xs = [-8.6+17.2*i/24 for i in range(25)]
    f += poly([(x,smile(x)-0.5) for x in xs] + [(x,smile(x)+0.5) for x in reversed(xs)])
    for x in (-6.9,-4.6,-2.3,0,2.3,4.6,6.9): f += bar(x-0.5, smile(x)-1.5, x+0.5, smile(x)+1.5)
    return f

def carving():
    """0.6 deep decoration"""
    c = flower(1.3, 6, 0.85).translate([0,4.2]) - CS.circle(0.7, 24).translate([0,4.2])
    for s in (1,-1):
        for k in range(4): c += CS.circle(0.75-0.1*k, 24).translate([s*(3.9+2.2*k), 3.1+0.35*k*k*0.6])
        for p in ((11.6,8.0),(11.9,10.6),(11.3,13.2)): c += CS.circle(0.65, 24).translate([s*p[0],p[1]])
        for k in range(3): c += CS.circle(0.8-0.12*k, 24).translate([s*(2.4*k+1.2), 20.6-0.5*k])
    return c

def front(c, depth): return c.extrude(depth+1).translate([0,0,-depth]).rotate([90,0,0]).mirror([0,0,1]).translate([0,-HALF,HEAD])

def head():
    m3.FACES["skull2"] = (face, None)
    return m3.head("skull2") - front(carving(), 0.6)

def legs():
    b = m3.legs()
    # behind the face the smooth tower becomes a cage of 8 standing bones that run past the eyes
    z0, z1 = RIM+GUIDE+1.2+0.8, FL1-2.0
    h = z1-z0
    b -= M.cylinder(h, CORE_R+1, CORE_R+1, 96).translate([0,0,z0])
    b += M.cylinder(h+0.6, 5.6, 5.6, 64).translate([0,0,z0-0.3]) + M.cylinder(2.3, CORE_R-2.3, CORE_R, 96).translate([0,0,z1-2.2])
    bone = CS([[(0,-0.3),(1.9,-0.3),(1.9,1.4),(1.2,2.6),(1.2,h-3.4),(1.9,h-2.4),(1.9,h+0.3),(0,h+0.3)]])
    bone = M.revolve(bone, 48).translate([7.5,0,z0])
    for i in range(lk.LEGS): b += bone.rotate([0,0,360/lk.LEGS*(i+0.5)])
    # bone ends on the feet
    for i in range(lk.LEGS):
        e = (CS.circle(2.0, 32).translate([13.2,1.7]) + CS.circle(2.0, 32).translate([13.2,-1.7])).extrude(2.2)
        b += e.rotate([0,0,360/lk.LEGS*(i+0.5)])
    return b

def cap():
    c = lk.cap(); ring = flower(10.6, 12, 2.6) - CS.circle(10.2, 128)
    return c + ring.offset(-0.15, JoinType.Miter).extrude(0.2) + ring.extrude(lk.CAP_T-0.2).translate([0,0,0.2])

if __name__ == "__main__":
    h, L, C = head(), legs(), cap(); top = FL1+H+0.6
    bare = L - M.cylinder(H+1, LAND_R, LAND_R, 64).translate([0,0,FL1])
    for z in (RIM+0.02, RIM+0.58):
        hh = h.translate([0,0,z])
        print(f"z {z:.2f}: legs {max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))):.3f}, whole turn {max((hh^bare.rotate([0,0,a])).volume() for a in range(0,45,5)):.3f}, cap {(hh^C.translate([0,0,top])).volume():.3f}, pieces {len(h.decompose())}")
    m = tm(h.rotate([180,0,0]).translate([0,0,HEAD])); m.export("head_skull.stl"); print("head", m.is_watertight, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g")
    m = tm(L + C.translate([32,0,0])); m.apply_translation(-m.bounds[0]); m.export("skull_legs_and_cap.stl"); print("legs+cap", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g")
