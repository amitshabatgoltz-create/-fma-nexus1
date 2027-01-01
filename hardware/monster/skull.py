"""Skull-shaped head (an original face in the sugar-skull folk style): rounded cranium, cheekbones, narrow jaw.
The round top of the skull is the snap-on cap. Same mechanism and fits as monster3.
Made for a clear / white skull with dark bones inside.
Usage: python skull.py -> skull_head_and_top.stl (clear), skull_legs.stl (dark)"""
import math
from manifold3d import Manifold as M, CrossSection as CS, JoinType, OpType
from monster import poly, tm
from click_test4 import box, LAND_R, H
import lock_test as lk, monster3 as m3
from monster3 import bar, HEAD, HALF, WALL, RIM, FL1, CORE_R, GUIDE, FACE_END

def flower(r, n, pr):
    f = CS.circle(r, 48)
    for i in range(n): f += CS.circle(pr, 32).translate([r,0]).rotate(360/n*(i+0.5))
    return f

def smile(x): return 20.0 - 2.2*(x/8.0)**2          # distance from the top of the head
TEETH_X = [-7.8+2.6*i for i in range(7)]

def petals(r, n, pr): return flower(r, n, pr) - CS.circle(r-0.3, 64)

def arc(cx, cy, r0, r1, a0, a1, w, n=28):
    """a curl: a round stroke whose radius changes from r0 to r1"""
    p = []
    for i in range(n+1):
        a = math.radians(a0+(a1-a0)*i/n); r = r0+(r1-r0)*i/n
        p.append(CS.circle(w/2, 16).translate([cx+r*math.cos(a), cy+r*math.sin(a)]))
    return CS.batch_boolean([CS.batch_hull([a,b]) for a,b in zip(p,p[1:])], OpType.Add)

def leaf(l, w): return (CS.circle(l, 64).translate([0,l-w/2]) ^ CS.circle(l, 64).translate([0,-l+w/2]))

def both(c): return c + c.mirror([1,0])

def face():
    """holes: round sockets, upside-down heart nose, slots between clenched teeth (every tooth is a pillar, so it prints)"""
    f = both(CS.circle(3.5, 64).translate([6.1,10.8]))
    f += both(CS.batch_hull([CS.circle(0.3, 16).translate([0.55,13.3]), CS.circle(0.85, 32).translate([1.25,15.6])]))
    for x in TEETH_X:
        f += CS.batch_hull([CS.circle(0.45, 24).translate([x, smile(x)-1.75]), CS.circle(0.45, 24).translate([x, smile(x)+1.75])])
    return f

def carving():
    """grooves: the line between upper and lower teeth"""
    return CS.batch_boolean([CS.batch_hull([CS.circle(0.3, 12).translate([a,smile(a)]), CS.circle(0.3, 12).translate([a+0.6,smile(a+0.6)])])
                             for a in [-9.0+0.6*k for k in range(30)]], OpType.Add)

def raised():
    """ornaments that stick out"""
    c = both(petals(4.3, 11, 1.15).translate([6.1,10.8]) - CS.circle(3.9, 64).translate([6.1,10.8]))
    c += petals(1.25, 6, 0.85).translate([0,5.0]) + CS.circle(0.55, 24).translate([0,5.0])
    c += both(leaf(2.6, 1.5).rotate(-12).translate([4.4,3.6])) + both(leaf(2.2, 1.3).rotate(-4).translate([8.1,3.1]))
    c += both(arc(11.2, 17.0, 2.0, 0.5, 250, -150, 0.75))
    c += CS.batch_hull([CS.circle(0.8,24).translate([0,23.6]), CS.circle(0.2,12).translate([0,25.2])])
    c += both(CS.circle(0.65, 24).translate([2.2,23.9])) + both(CS.circle(0.5, 24).translate([4.0,23.5]))
    return c

# outline at each distance from the top: half width, half depth, corner radius
R = 18.0                                        # round, and just big enough for the click arm inside
KEYS = ((0,R,R,R), (H,R,R,R), (10.5,16.6,16.6,15.5), (14.0,16.5,16.3,13.5),
        (18.5,13.6,15.2,12.6), (22.5,12.4,14.2,11.8), (HEAD,11.9,13.2,11.4))

def _smooth(n=26):
    """the same outline as a smooth curve instead of flat bands"""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    k = np.array(KEYS[1:]); f = PchipInterpolator(k[:,0], k[:,1:])
    return (KEYS[0],) + tuple((float(d), *map(float, f(d))) for d in np.linspace(H, HEAD, n))
SHAPE = _smooth()

def sect(hx, hy, r, inset=0.0):
    return CS.square([2*(hx-r)+0.02,2*(hy-r)+0.02], True).offset(r-inset, JoinType.Round, 2, 96)

def loft(secs):
    """secs: [(distance from top, outline)], joined by straight sides"""
    b = M()
    for (d0,c0),(d1,c1) in zip(secs, secs[1:]):
        e = 0.001
        b += M.batch_hull([c0.extrude(e).translate([0,0,HEAD-d0-(e if d0==0 else 0)]), c1.extrude(e).translate([0,0,HEAD-d1])])
    return b

def outer(inset=0.0): return loft([(d, sect(x,y,r,inset)) for d,x,y,r in SHAPE])

def front(c, depth): return c.extrude(depth).translate([0,0,-depth]).rotate([90,0,0]).mirror([0,0,1]).translate([0,-R-2,HEAD])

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
    half = M.cube([60,30,60]).translate([-30,-30,-10])
    h += front(raised(), R+2) ^ (outer(-0.65) - outer(0.3)) ^ half
    return h - front(face(), R+2-6.0) - (front(carving(), R+2) ^ (outer() - outer(0.6)) ^ half)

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
    Z = 15.0
    def ell(k): return M.sphere(1, 160).scale([R-k,R-k,Z-k]) ^ M.cube([60,60,20]).translate([-30,-30,0])
    dome = ell(0)
    # a big flower from the top, and a row of petals above the seam (0.65 deep grooves)
    line = CS()
    for k in range(8):
        p = leaf(6.4, 4.6).translate([7.0,0]); line += (p - p.offset(-0.75, JoinType.Round, 2, 32)).rotate(45*k)
    line += CS.circle(2.6, 48) - CS.circle(1.85, 48)
    for k in range(8): line += CS.circle(0.8, 24).translate([11.2,0]).rotate(45*k+22.5)
    dome -= line.extrude(30) ^ (ell(-1) - ell(0.65))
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
    m = tm(h.rotate([180,0,0]).translate([0,0,HEAD]) + C.translate([41,0,0])); m.export("skull_head_and_top.stl"); print("head+top", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    m = tm(L); m.export("skull_legs.stl"); print("legs", m.is_watertight, m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
