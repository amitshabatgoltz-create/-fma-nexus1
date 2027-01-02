"""Robot (our own design): grey head, red legs and a red turret with a double antenna that spins with the legs.
Same click, gear, lock and fits as monster3 / skull (both parts compared with the printed tests at the end).
Usage: python robot.py -> robot_head.stl (grey), robot_legs.stl, robot_antenna.stl (red)"""
import math
import numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS, Mesh, JoinType
from monster import poly, tm
from click_test4 import arm_cs, frame_cs, box, rnd, H, LAND_R
import lock_test as lk, monster3 as m3
from monster3 import bar, HEAD, HALF, RIM, FL1, CORE_R, GUIDE

EYES  = ((-10.2,6.6,-1.5,12.0), (2.2,7.6,9.4,12.0))            # one big eye, one smaller
MOUTH = (-8.6,14.3,8.6,17.9)

def face():
    """holes. Pupils hang from the top edge and the mouth bars are pillars, so nothing starts in the air"""
    f = bar(*EYES[0]) + bar(*EYES[1])
    f -= bar(-6.2,6,-3.4,9.4) + bar(5.0,7,7.2,9.9)
    for i in range(6): f += bar(-8.6+3.0*i, MOUTH[1], -6.4+3.0*i, MOUTH[3])
    return f

def front(c, a, b):
    """drawing on the face, from a mm inside the surface to b mm outside"""
    return c.extrude(a+b).translate([0,0,-a]).rotate([90,0,0]).mirror([0,0,1]).translate([0,-HALF,HEAD])

def rim(r, w): x0,y0,x1,y1 = r; return bar(x0-w,y0-w,x1+w,y1+w) - bar(*r)

def head():
    m3.FACES["robot2"] = (face, None)
    h = m3.head("robot2")
    h += front(rim(EYES[0],0.9) + rim(EYES[1],0.9) + rim(MOUTH,0.9), 0.3, 0.6)
    for x in (-12.4,12.4):                                                # rivets
        for y in (2.6,22.9): h += M.cylinder(1.0, 1.5, 0.8, 32).rotate([90,0,0]).translate([x,-HALF+0.2,HEAD-y])
    full = rnd(CS.square([2*HALF,2*HALF], True), 2.5)                     # the line of the jaw, all around
    h -= (full.offset(1) - full.offset(-0.6)).extrude(0.8).translate([0,0,HEAD-20.4])
    for s in (1,-1):                                                      # big bolts on the sides, 45 degree edges
        b = M.cylinder(2.4, 5.4, 3.0, 8).translate([0,0,-0.2]) + M.cylinder(1.9, 2.4, 1.6, 6).translate([0,0,2.1])
        h += b.rotate([0,90*s,0]).translate([s*HALF,0,HEAD-11])
    return h

def legs():
    b = m3.legs()
    z0, z1 = RIM+GUIDE+2.0, FL1-1.2                                       # deep slots behind the eyes: they flicker when it spins
    for i in range(lk.LEGS):
        b -= M.cube([6,3.4,z1-z0], True).translate([CORE_R+1.4,0,(z0+z1)/2]).rotate([0,0,360/lk.LEGS*i])
        pad = M.batch_hull([M.cube([6.4,6.0,1.4], True).translate([13,0,0.7]), M.cube([4.2,4.0,0.2], True).translate([12.6,0,2.5])])
        b += pad.rotate([0,0,360/lk.LEGS*(i+0.5)])
    return b

def cap():
    """turret and antenna: the tested snap ring at the bottom, hollow above it so the beams can move"""
    R = 12.2
    c = M.cylinder(3.8, R, R, 96) + M.cylinder(8.2, R, R-8.2, 96).translate([0,0,3.8])
    for i in range(12): c -= M.cube([2.4,1.6,10], True).translate([R+0.2,0,3.8]).rotate([0,0,30*i+15])   # grip notches
    rod = lambda x,z,r: M.sphere(r, 32).translate([x,0,z])
    c += M.cylinder(3, 3.9, 2.9, 48).translate([0,0,11.5])
    for s in (1,-1):
        c += M.batch_hull([rod(0,12.5,2.3), rod(s*7.2,19.7,2.0)])
        c += M.sphere(3.1, 48).translate([s*7.6,0,20.1]) 
    c += M.batch_hull([rod(0,12.5,1.5), rod(3.6,16.1,1.5), rod(-3.6,16.1,1.5)])                            # web, so the arms do not snap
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
