"""Skull-shaped head (an original face in the sugar-skull folk style): rounded cranium, cheekbones, narrow jaw.
The round top of the skull is the snap-on cap. Same mechanism and fits as monster3.
Made for a clear / white skull with dark bones inside.
Usage: python skull.py -> skull_head_and_top.stl (clear), skull_legs.stl (dark)"""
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

def smile(x): return 17.5 - 1.3*(x/8.6)**2          # distance from the top of the head

def face():
    f = flower(3.2, 8, 1.25).translate([-5.9,10.1]) + flower(3.2, 8, 1.25).translate([5.9,10.1])      # starts below the plate
    # nose: two drops leaning on each other
    f += poly([(-0.35,11.9),(-0.35,14.4),(-1.7,14.4),(-1.7,13.7)]) + poly([(0.35,11.9),(0.35,14.4),(1.7,14.4),(1.7,13.7)])
    xs = [-8.6+17.2*i/24 for i in range(25)]
    f += poly([(x,smile(x)-0.5) for x in xs] + [(x,smile(x)+0.5) for x in reversed(xs)])
    for x in (-6.9,-4.6,-2.3,0,2.3,4.6,6.9): f += bar(x-0.5, smile(x)-1.15, x+0.5, smile(x)+1.15)
    return f

def carving():
    """0.6 deep decoration"""
    c = flower(1.3, 6, 0.85).translate([0,4.2]) - CS.circle(0.7, 24).translate([0,4.2])
    for s in (1,-1):
        for k in range(4): c += CS.circle(0.75-0.1*k, 24).translate([s*(3.9+2.2*k), 3.1+0.35*k*k*0.6])
        for p in ((12.2,8.0),(12.6,10.6),(12.0,13.2)): c += CS.circle(0.65, 24).translate([s*p[0],p[1]])
        for k in range(3): c += CS.circle(0.8-0.12*k, 24).translate([s*(2.4*k+1.2), 21.6-0.5*k])
    return c

# outline at each distance from the top: half width, half depth, corner radius
KEYS = ((0,HALF,HALF,8.3), (H,HALF,HALF,8.3), (8.8,13.7,14.4,8.5), (12.6,15.0,14.6,9.0),
         (16.8,12.7,13.8,9.5), (21.0,11.9,13.2,9.8), (HEAD,11.7,12.4,10.0))

def _smooth(n=26):
    """the same outline as a smooth curve instead of flat bands"""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    k = np.array(KEYS[1:]); f = PchipInterpolator(k[:,0], k[:,1:])
    return (KEYS[0],) + tuple((float(d), *map(float, f(d))) for d in np.linspace(H, HEAD, n))
SHAPE = _smooth()

def sect(hx, hy, r, inset=0.0):
    return CS.square([2*(hx-r),2*(hy-r)], True).offset(r-inset, JoinType.Round, 2, 96)

def loft(secs):
    """secs: [(distance from top, outline)], joined by straight sides"""
    b = M()
    for (d0,c0),(d1,c1) in zip(secs, secs[1:]):
        e = 0.001
        b += M.batch_hull([c0.extrude(e).translate([0,0,HEAD-d0-(e if d0==0 else 0)]), c1.extrude(e).translate([0,0,HEAD-d1])])
    return b

def outer(inset=0.0): return loft([(d, sect(x,y,r,inset)) for d,x,y,r in SHAPE])

def front(c, depth): return c.extrude(depth).translate([0,0,-depth]).rotate([90,0,0]).mirror([0,0,1]).translate([0,-HALF-1,HEAD])

def head():
    from click_test4 import frame_cs, arm_cs
    x1, y0 = m3.ARM_X+m3.T+m3._b["end"]+0.4, m3.ARM_Y-m3.T-m3._b["drop"]-0.4
    full, inner = sect(*SHAPE[0][1:]), sect(*SHAPE[0][1:], WALL)
    win = box(-10.4, y0, x1, 10.0)
    plate = (full - win) + (frame_cs(m3.T) ^ win) + bar(-9.4,7.4,-3.0,9.0) + bar(-10.5,7.9,-8.3,10.1)
    plate = (plate + (full - inner)) ^ full                            # keep the outer wall in the round corners
    plate = (plate - CS.circle(LAND_R, 128)) + arm_cs(m3.T)
    h = plate.extrude(H-0.2).translate([0,0,HEAD-H]) + plate.offset(-0.15, JoinType.Miter).extrude(0.2).translate([0,0,HEAD-0.2])
    ring = CS.circle(CORE_R+m3.FIT, 128)
    room = loft([(d, sect(x,y,r,WALL)) for d,x,y,r in SHAPE[1:] if d < 17.0] + [(20.2, ring), (HEAD, ring)])
    room += ring.extrude(0.02).translate([0,0,-0.01])
    below = outer() ^ M.cube([60,60,HEAD-H], False).translate([-30,-30,0])
    h += below - room
    shell = (outer() - outer(0.6)) ^ M.cube([60,30,60]).translate([-30,-30,-10])
    return h - front(face(), HALF-9.0) - (front(carving(), HALF) ^ shell)

def legs():
    b = m3.legs()
    # behind the face the smooth tower becomes a cage of 8 standing bones that run past the eyes
    z0, z1 = RIM+GUIDE+1.2+0.8, FL1-2.0
    h = z1-z0
    b -= M.cylinder(h, CORE_R+1, CORE_R+1, 96).translate([0,0,z0])
    b += M.cylinder(h+0.6, 5.9, 5.9, 64).translate([0,0,z0-0.3]) + M.cylinder(2.3, CORE_R-2.3, CORE_R, 96).translate([0,0,z1-2.2])
    bone = CS([[(0,-0.3),(1.9,-0.3),(1.9,1.4),(1.2,2.6),(1.2,h-3.4),(1.9,h-2.4),(1.9,h+0.3),(0,h+0.3)]])
    bone = M.revolve(bone, 48).translate([7.5,0,z0])
    for i in range(lk.LEGS): b += bone.rotate([0,0,360/lk.LEGS*(i+0.5)])
    # bone ends on the feet
    for i in range(lk.LEGS):
        e = (CS.circle(2.0, 32).translate([13.2,1.7]) + CS.circle(2.0, 32).translate([13.2,-1.7])).extrude(2.2)
        b += e.rotate([0,0,360/lk.LEGS*(i+0.5)])
    return b

def cap():
    """round top of the skull: the tested snap ring at the bottom, hollow above it so the beams can move"""
    R, Z = 15.7, 14.0
    dome = M.sphere(1, 128).scale([R,R,Z]) ^ M.cube([40,40,20]).translate([-20,-20,0])
    hollow = M.cylinder(9.6, 10.0, 0.4, 96).translate([0,0,lk.CAP_T])
    cut = CS.circle(R+1, 96) - (lk.cap().slice(1.0) + (CS.circle(R+1, 96) - CS.circle(lk.CAP_R-0.3, 128)))
    d = dome - hollow - cut.extrude(lk.CAP_T+0.1).translate([0,0,-0.01])
    low = cut.offset(0.15, JoinType.Miter).extrude(0.21).translate([0,0,-0.01])
    return d - low

if __name__ == "__main__":
    h, L, C = head(), legs(), cap(); top = FL1+H+0.6
    bare = L - M.cylinder(H+1, LAND_R, LAND_R, 64).translate([0,0,FL1])
    for z in (RIM+0.02, RIM+0.58):
        hh = h.translate([0,0,z])
        print(f"z {z:.2f}: legs {max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))):.3f}, whole turn {max((hh^bare.rotate([0,0,a])).volume() for a in range(0,45,5)):.3f}, cap {(hh^C.translate([0,0,top])).volume():.3f}, pieces {len(h.decompose())}")
    m3.check_click(h, L, "skull")
    print("cap on legs: seated", round((C.translate([0,0,top+0.1])^L).volume(),3), " pulled 0.6 up", round((C.translate([0,0,top+0.6])^L).volume(),2), "pieces", len(C.decompose()))
    # the click arm, at rest and pulled back, must stay inside the round corners
    from click_test4 import arm_cs, frame_cs
    b, t = m3._b, m3.T; cx, cy = m3.ARM_X+t/2, m3.ARM_Y-t/2
    walls = (h.slice(HEAD-2) - arm_cs(t).offset(0.02, JoinType.Miter)) ^ box(-6,-20,20,20)
    for turn, drop in ((0,0),(b["turn"]/2,b["drop"]/2),(b["turn"],b["drop"])):
        ang = -math.degrees(turn*1.35)
        up = box(m3.ARM_X, m3.ARM_Y-t, m3.ARM_X+t, 6.0) - (box(m3.ARM_X+t-2, m3.ARM_Y-t-1, m3.ARM_X+t+1, m3.ARM_Y-t+2) - CS.circle(2,64).translate([m3.ARM_X+t-2, m3.ARM_Y-t+2]))
        up = up.translate([-cx,-cy]).rotate(ang).translate([cx,cy-drop])
        print("   arm pulled", round(turn/b["turn"],1), "touches walls:", round((up ^ walls).area(),3))
    w = box(-7.9,-11.5,11.5,9.9); p, q = h.slice(HEAD-2)^w, frame_cs(t)^w
    print("   plate vs tested", round((p-q).area()+(q-p).area(),2), "mm2 (old holes)")
    m = tm(h.rotate([180,0,0]).translate([0,0,HEAD]) + C.translate([36,0,0])); m.export("skull_head_and_top.stl"); print("head+top", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    m = tm(L); m.export("skull_legs.stl"); print("legs", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
