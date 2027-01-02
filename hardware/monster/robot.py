"""Robot (our own design): grey head, red legs and a red stepped turret with a short tapered mast that spins with the legs.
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
    """stepped turret with a gear edge and a short tapered mast: the tested snap ring at the bottom, hollow above it so the beams can move"""
    R = 12.8
    c = M.cylinder(5.0, R, R, 96)
    for i in range(12): c -= M.cube([3.4,3.0,12], True).translate([R+0.2,0,0]).rotate([0,0,30*i+15])
    for r, z0, z1 in ((10.6,4.9,9.6),(7.9,9.5,14.2),(5.2,14.1,18.8)):
        c += M.cylinder(z1-z0-0.6, r, r, 12).translate([0,0,z0]) + M.cylinder(0.61, r, r-0.6, 12).translate([0,0,z1-0.61])
    # a short thin mast standing on the last step: 5.6 mm wide at the bottom, 2 mm at the blunt tip
    c += M.cylinder(9.6, 2.8, 1.0, 32).translate([0,0,18.7]) + M.sphere(1.0, 32).translate([0,0,28.2])
    return snap(c, R)

def snap(c, R):
    """cut the tested snap ring into the bottom of a cap, and the hollow above it"""
    hollow = M.cylinder(9.6, 10.0, 0.4, 96).translate([0,0,lk.CAP_T])
    disc = CS.circle(R+1, 96)
    cut = disc - (lk.cap().slice(1.0) + (disc - CS.circle(lk.CAP_R-0.3, 128)))
    return c - hollow - cut.extrude(lk.CAP_T+0.1).translate([0,0,-0.01]) - cut.offset(0.15, JoinType.Miter).extrude(0.21).translate([0,0,-0.01])

def base(R=12.8):
    """low gear and a cone, shared by the other antennas"""
    c = M.cylinder(4.0, R, R, 96)
    for i in range(12): c -= M.cube([3.4,3.0,10], True).translate([R+0.2,0,0]).rotate([0,0,30*i+15])
    return c + M.cylinder(1.2, 11.0, 11.0, 12).translate([0,0,3.9]) + M.cylinder(7.0, 11.0, 4.2, 12).translate([0,0,5.0])

def dish():
    """satellite dish, tilted 45 degrees; solid at the back so it prints without supports"""
    place = lambda b: b.rotate([0,45,0]).translate([0,0,20.0])
    c = base() + M.batch_hull([M.cylinder(0.5, 4.2, 4.2, 48).translate([0,0,11.5]), place(M.cylinder(1.4, 8.6, 8.6, 64))])
    c -= place(M.sphere(11.5, 96).translate([0,0,1.4+8.6]))
    c += place(M.cylinder(8.3, 1.9, 1.3, 24).translate([0,0,-2.5]) + M.sphere(2.1, 32).translate([0,0,6.4]))
    return snap(c, 12.8)

def coil():
    """high voltage coil: rings on a thick post and a ball on top"""
    c = base() + M.cylinder(15, 2.6, 2.6, 32).translate([0,0,11.5])
    for z, q in ((13.6,5.6),(17.2,5.0),(20.8,4.4)):
        c += M.cylinder(q-2.4, 2.4, q, 32).translate([0,0,z-(q-2.4)+1]) + M.cylinder(0.8, q, q, 32).translate([0,0,z+0.99]) + M.cylinder(0.5, q, q-0.5, 32).translate([0,0,z+1.78])
    return snap(c + M.sphere(4.2, 64).translate([0,0,27.2]) + M.cylinder(1.6, 2.6, 3.6, 32).translate([0,0,23.6]), 12.8)

def claw():
    """three prongs around an energy core"""
    c = base() + M.cylinder(4.6, 3.6, 2.0, 32).translate([0,0,11.8]) + M.sphere(3.0, 48).translate([0,0,18.2])
    for i in range(3):
        p = M.batch_hull([M.cube([3.4,3.8,0.5], True).translate([3.0,0,11.0]), M.cube([3.4,3.8,0.5], True).translate([8.4,0,16.4])])
        p += M.batch_hull([M.cube([3.4,3.8,0.5], True).translate([8.4,0,16.4]), M.cube([3.0,3.4,0.5], True).translate([8.2,0,21.0])])
        p += M.batch_hull([M.cube([3.0,3.4,0.5], True).translate([8.2,0,21.0]), M.cube([1.8,2.0,0.5], True).translate([5.6,0,26.0])])
        c += p.rotate([0,0,120*i])
    return snap(c, 12.8)

CAPS = {"robot_antenna": cap, "robot_antenna_dish": dish, "robot_antenna_coil": coil, "robot_antenna_claw": claw}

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
    for n, b in [("robot_legs", L)] + [(n, f()) for n, f in CAPS.items()]:
        m = tm(b); m.export(n+".stl"); print(n, m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    # the exported files against the parts that were printed and worked
    d = lambda a,b: round((a-b).area()+(b-a).area(),3)
    fh, fl, fc = load("robot_head.stl"), load("robot_legs.stl"), load("robot_antenna.stl"); w = box(-7.9,-11.5,11.5,9.9); c = CS.circle(lk.CAP_R-0.4,128); near = CS.circle(9,64)
    print("click plate vs tested", [d(fh.slice(z).mirror([0,1])^w, frame_cs(m3.T)^w) for z in (1,2.5,4)],
          "gear and pin", [d(fl.slice(FL1+z)^near, lk.legs().slice(lk.FL1+z)^near) for z in (0.5,2.5,4.5,6,7.5,9,11)],
          "lock", [d(fc.slice(z)^c, lk.cap().slice(z)^c) for z in (0.1,1,2.2)])
    for n, f in CAPS.items():
        k, fc = f(), load(n+".stl")
        print(n, "lock vs tested", [d(fc.slice(z)^c, lk.cap().slice(z)^c) for z in (0.1,1,2.2)], "seated", round((k.translate([0,0,top+0.1])^L).volume(),3),
              "pulled", round((k.translate([0,0,top+0.6])^L).volume(),2), "touches head", round(max((h.translate([0,0,RIM+0.58])^k.rotate([0,0,a]).translate([0,0,top])).volume() for a in range(0,360,30)),3))
