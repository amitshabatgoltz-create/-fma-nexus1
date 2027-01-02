"""Robot (our own design): grey head, red legs and a red turret with a radar antenna that spins with the legs.
Same click, gear, lock and fits as monster3 / skull (both parts compared with the printed tests at the end).
Usage: python robot.py -> robot_head.stl (grey), robot_legs.stl, robot_antenna.stl (red)"""
import math
import numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS, Mesh, JoinType
from monster import poly, tm
from click_test4 import arm_cs, frame_cs, box, rnd, H, LAND_R
import lock_test as lk, monster3 as m3
from monster3 import bar, HEAD, HALF, RIM, FL1, CORE_R, GUIDE

OUT = HALF + 1.3                                               # armour around the tested box
def octa(h, c): return poly([(-h,-h+c),(-h+c,-h),(h-c,-h),(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c)])
def mir(c): return c + c.mirror([1,0])

def face():
    """holes: stern eyes, and a mouth like a sound meter. Distances are from the top of the head"""
    f = mir(poly([(2.2,8.6),(3.4,7.4),(9.6,6.2),(10.2,7.0),(10.2,10.4),(8.8,11.8),(3.4,11.8),(2.2,10.6)]))
    for i, k in enumerate((0.8,1.5,2.2,1.2,2.2,1.5,0.8)):
        x = 2.7*(i-3); f += bar(x-0.85, 15.9-k, x+0.85, 15.9+k)
    return f

def front(c, a, b):
    """drawing on the face, from a mm inside the surface to b mm outside"""
    return c.extrude(a+b).translate([0,0,-a]).rotate([90,0,0]).mirror([0,0,1]).translate([0,-HALF,HEAD])

def window(w, y0, y1):
    """opening in the armour; its lower edge slopes at 45 degrees so it prints upside down without supports"""
    d = OUT-HALF+0.5
    def sl(t, e): return front(poly([(-w-t,y0+1.5),(-w-t+1.5,y0),(w+t-1.5,y0),(w+t,y0+1.5),(w+t,y1+t-1.5),(w+t-1.5,y1+t),(-w-t+1.5,y1+t),(-w-t,y1+t-1.5)]), -e, e+0.01)
    return M.batch_hull([sl(0,0.0), sl(d,d)])

def head():
    m3.FACES["robot2"] = (face, None)
    h = m3.head("robot2")
    full = rnd(CS.square([2*HALF,2*HALF], True), 2.5)
    plates = (octa(OUT,3.0) - full.offset(-0.3)).extrude(HEAD)
    plates -= window(11.2, 4.2, 19.0)
    for a in (90,180,270): plates -= window(10.5, 4.2, 19.0).rotate([0,0,a])
    for a in (0,90,180,270):                                              # grooves in the chin plate, and corner rivets
        g = bar(-6.0,21.9,6.0,22.6) + bar(-6.0,23.4,6.0,24.1)
        plates -= g.extrude(3).translate([0,0,OUT-0.7]).rotate([90,0,0]).mirror([0,0,1]).translate([0,0,HEAD]).rotate([0,0,a])
        for x in (-11.4,11.4): plates += M.cylinder(1.1, 1.5, 0.7, 6).rotate([90,0,0]).translate([x,-OUT+0.2,HEAD-22.9]).rotate([0,0,a])
    h += plates - front(face(), 2, 3)                                     # the armour must not cover the eyes and mouth
    for x in (-7.5,-5,-2.5,0,2.5,5,7.5): h += front(bar(x-0.5,6.5,x+0.5,17.5), 0.3, 0.8).rotate([0,0,180])     # cooling fins, back
    for s in (1,-1):                                                      # ear units, every step has a 45 degree edge
        b = M.cylinder(3.3, 7.3, 4.0, 8).translate([0,0,-0.2]) + M.cylinder(1.6, 3.2, 3.2, 8).translate([0,0,2.0]) + M.cylinder(1.4, 3.2, 1.8, 8).translate([0,0,3.6])
        h += b.rotate([0,0,22.5]).rotate([0,90*s,0]).translate([s*HALF,0,HEAD-11.5])
    return h

def legs():
    b = m3.legs()
    z0, z1 = RIM+GUIDE+2.0, FL1-1.2                                       # deep slots behind the eyes: they flicker when it spins
    for i in range(lk.LEGS):
        b -= M.cube([6,3.4,z1-z0], True).translate([CORE_R+1.4,0,(z0+z1)/2]).rotate([0,0,360/lk.LEGS*i])
        pad = M.batch_hull([M.cube([6.4,6.2,1.6], True).translate([13.2,0,0.8]), M.cube([4.0,4.0,0.2], True).translate([12.8,0,2.9])])
        knee = M.cylinder(5.4, 2.7, 2.7, 6, True).rotate([90,0,0]).translate([8.9,0,5.0]) + M.cylinder(6.2, 1.3, 1.3, 6, True).rotate([90,0,0]).translate([8.9,0,5.0])
        b += (pad + knee).rotate([0,0,360/lk.LEGS*(i+0.5)])
    return b

def cap():
    """stepped turret with a gear edge and a radar: the tested snap ring at the bottom, hollow above it so the beams can move"""
    R = 12.8
    c = M.cylinder(4.0, R, R, 96)
    for i in range(12): c -= M.cube([3.4,3.0,10], True).translate([R+0.2,0,0]).rotate([0,0,30*i+15])
    for r, z0, z1 in ((10.6,3.9,6.8),(7.9,6.7,9.6),(5.2,9.5,12.6)):
        c += M.cylinder(z1-z0-0.6, r, r, 12).translate([0,0,z0]) + M.cylinder(0.61, r, r-0.6, 12).translate([0,0,z1-0.61])
    # radar: a thick plate that opens at 45 degrees, with pointed windows
    p = poly([(-4,12.3),(4,12.3),(9.6,17.9),(9.6,22.8),(8.2,24.2),(-8.2,24.2),(-9.6,22.8),(-9.6,17.9)])
    for x in (-5.4,0,5.4):
        lo = 16.2 if x == 0 else 18.4
        p -= poly([(x,lo-1.4),(x+1.5,lo+0.1),(x+1.5,20.6),(x,22.1),(x-1.5,20.6),(x-1.5,lo+0.1)])
    c += p.extrude(4.4).translate([0,0,-2.2]).rotate([90,0,0])
    c += M.cylinder(3.2, 1.5, 1.5, 6).translate([-6.4,0,24.1]) + M.cylinder(1.6, 1.5, 1.5, 6).translate([6.4,0,24.1])
    hollow = M.cylinder(9.6, 10.0, 0.4, 96).translate([0,0,lk.CAP_T])
    disc = CS.circle(R+1, 96)
    cut = disc - (lk.cap().slice(1.0) + (disc - CS.circle(lk.CAP_R-0.3, 128)))
    return c - hollow - cut.extrude(lk.CAP_T+0.1).translate([0,0,-0.01]) - cut.offset(0.15, JoinType.Miter).extrude(0.21).translate([0,0,-0.01])

def load(f):
    t = trimesh.load(f); return M(Mesh(np.asarray(t.vertices,np.float32), np.asarray(t.faces,np.uint32)))

if __name__ == "__main__":
    h, L, C = head(), legs(), cap(); top = FL1+H+0.6
    bare = L - M.cylinder(H+1, LAND_R, LAND_R, 64).translate([0,0,FL1])
    for z in (RIM+0.02, RIM+0.58):
        hh = h.translate([0,0,z])
        print(f"z {z:.2f}: legs {max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))):.3f}, whole turn {max((hh^bare.rotate([0,0,a])).volume() for a in range(0,45,5)):.3f}, cap {max((hh^C.rotate([0,0,a]).translate([0,0,top])).volume() for a in range(0,360,30)):.3f}, pieces {len(h.decompose())}")
    m3.check_click(h, L, "robot")
    print("face open:", round((front(face(), 1.5, 3) ^ h).volume(),3))
    print("cap on legs: seated", round((C.translate([0,0,top+0.1])^L).volume(),3), " pulled 0.6 up", round((C.translate([0,0,top+0.6])^L).volume(),2), "pieces", len(C.decompose()))
    m = tm(h.rotate([180,0,0]).translate([0,0,HEAD])); m.export("robot_head.stl"); print("head", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    for n, b in (("robot_legs", L), ("robot_antenna", C)):
        m = tm(b); m.export(n+".stl"); print(n, m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    # the exported files against the parts that were printed and worked
    d = lambda a,b: round((a-b).area()+(b-a).area(),3)
    fh, fl, fc = load("robot_head.stl"), load("robot_legs.stl"), load("robot_antenna.stl"); w = box(-7.9,-11.5,11.5,9.9); c = CS.circle(lk.CAP_R-0.4,128); near = CS.circle(9,64)
    print("click plate vs tested", [d(fh.slice(z).mirror([0,1])^w, frame_cs(m3.T)^w) for z in (1,2.5,4)],
          "gear and pin", [d(fl.slice(FL1+z)^near, lk.legs().slice(lk.FL1+z)^near) for z in (0.5,2.5,4.5,6,7.5,9,11)],
          "lock", [d(fc.slice(z)^c, lk.cap().slice(z)^c) for z in (0.1,1,2.2)])
