"""Monster v3: legs in the exact middle, and the black tower runs in a fitted hole at the bottom of the head too.
Click arm: only the strong one (2.2 mm), exactly as tested. Faces are interchangeable, same mechanism.
Usage: python monster3.py [face ...] -> head_<face>.stl (upside down, as printed) and legs_and_cap.stl"""
import math, sys
from manifold3d import Manifold as M, CrossSection as CS, JoinType
from monster import poly, tm
from click_test4 import arm_cs, frame_cs, bend, box, rnd, H, ARM_X, ARM_Y, LAND_R
import lock_test as lk

T, WALL, FIT = 2.2, 1.6, 0.35
_b = bend(T)
HALF   = round(max(ARM_X+T+_b["end"]+0.4, -(ARM_Y-T-_b["drop"]-0.4)) + WALL, 2)     # square head, wheel in the middle
IN     = HALF - WALL
CORE_R = 9.5
FACE_END = 18.2                                  # nothing is cut lower than this (from the top)
GUIDE  = IN - (CORE_R+FIT)/math.sqrt(2)          # height needed to grow the guide inward at 45 degrees
HEAD   = round(FACE_END + 0.3 + GUIDE + 1.2, 1)
RIM    = 10.9
FL1    = RIM + HEAD - H

def bar(x0,y0,x1,y1): return box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))

def face_monster():
    f = poly([(-10,6.2),(-2.2,9.0),(-2.5,11.6),(-8.8,11.6)]) + poly([(10,6.9),(2.6,9.1),(3.4,11.3),(8.6,11.3)])
    m = [(-9.8,13.3)]
    for x in (-7.5,-3.6,0.3,4.2): m += [(x-0.8,13.6),(x+0.8,16.2),(x+2.4,13.6)]
    return f + poly(m + [(9.6,13.0),(7.8,FACE_END),(-7.6,FACE_END)])

def face_cyclops():
    eye = CS.circle(4.6, 64).translate([0,9.0]) ^ bar(-9,7.0,9,20)
    eye = eye - (CS.circle(1.7, 48).translate([1.2,8.6]) + bar(-0.1,5,2.5,8.6))       # pupil hangs from the eyelid
    m = [(-8.5,14.6),(-6.2,14.8),(-4.9,17.6),(-3.6,14.8),(3.6,14.8),(4.9,17.6),(6.2,14.8),(8.5,14.6),(7.0,FACE_END),(-7.0,FACE_END)]
    return eye + poly(m)

def face_skull():
    e = CS.circle(3.5, 64).translate([-5.2,9.0]) + CS.circle(3.5, 64).translate([5.2,9.0])
    f = e + poly([(0,10.6),(1.7,13.2),(-1.7,13.2)])
    for i in range(6): f += bar(-7.6+2.7*i, 14.6, -6.0+2.7*i, FACE_END-0.2)
    return f

def face_robot():
    f = bar(-9.5,7.0,-1.6,11.0) + bar(1.6,7.0,9.5,11.0)
    f -= bar(-5.0,6,-3.0,9.2) + bar(6.2,6,8.2,9.2)                                     # square pupils
    for k in range(2): f += bar(-7.5,13.4+2.5*k,-0.6,14.7+2.5*k) + bar(0.6,13.4+2.5*k,7.5,14.7+2.5*k)
    return f

FACES = dict(monster=(face_monster, (4.5,9,5.5)), cyclops=(face_cyclops, (3.0,6,9.0)),
             skull=(face_skull, None), robot=(face_robot, (2.5,10,7.0)))    # cut-outs, side horns (out, down, wide)

def head(name):
    """upright, lower edge at z=0"""
    face, horn = FACES[name]
    full = rnd(CS.square([2*HALF,2*HALF], True), 2.5)
    x1, y0 = ARM_X+T+_b["end"]+0.4, ARM_Y-T-_b["drop"]-0.4
    tested = frame_cs(T) ^ box(-10.4, y0, x1, 10.0)                  # the tested plate, without its outer walls
    plate = full - box(-10.4, y0, x1, 10.0) + tested
    plate += bar(-9.4, 7.4, -3.0, 9.0) + bar(-10.5, 7.9, -8.3, 10.1)     # close the old version holes and corner
    plate = (plate - CS.circle(LAND_R, 128)) + arm_cs(T)             # the arm last: its point sits inside the hole
    h = plate.extrude(H-0.2).translate([0,0,HEAD-H]) + plate.offset(-0.15, JoinType.Miter).extrude(0.2).translate([0,0,HEAD-0.2])
    inner = rnd(CS.square([2*IN,2*IN], True), 1)
    h += (full - inner).extrude(HEAD-H+0.01)
    # guide: grows from the walls inward at 45 degrees (no supports), ends in a fitted round hole
    block = full.extrude(GUIDE+1.2)
    funnel = M.batch_hull([CS.square([2*(IN-GUIDE),2*(IN-GUIDE)], True).extrude(0.01).translate([0,0,1.2]),
                           CS.square([2*IN,2*IN], True).extrude(0.01).translate([0,0,1.2+GUIDE])])
    hole = M.cylinder(HEAD-H, CORE_R+FIT, CORE_R+FIT, 128)
    h += block - funnel - hole.translate([0,0,-0.01])
    if horn:
        o, d, w = horn
        k = poly([(-1,0),(o,0),(o,1),(-1,d)]).extrude(w).translate([0,0,-w/2]).rotate([90,0,0]).mirror([0,0,1])
        h += k.translate([HALF,0,HEAD]) + k.mirror([1,0,0]).translate([-HALF,0,HEAD])
    cut = face().extrude(WALL+2).translate([0,0,-WALL-1]).rotate([90,0,0]).mirror([0,0,1])
    return h - cut.translate([0,-HALF,HEAD])

def legs():
    c, hub = M.cylinder, 4.0
    b  = c(10.6, hub, hub, 64) + c(CORE_R-hub, hub, CORE_R, 128).translate([0,0,10.6-(CORE_R-hub)])
    b += c(FL1-10.6, CORE_R, CORE_R, 128).translate([0,0,10.6])
    foot = M.cube([4.2,lk.FOOT,1.6], True).translate([12.5,0,0.8])
    root = M.cube([3,lk.FOOT-1,1], True).translate([4,0,8.8])
    leg = M.batch_hull([foot, root])
    # a fin behind every leg, down to the plate: a robot leg snapped in a fall, and the feet came loose without a brim
    fin = M.batch_hull([M.cube([11.2,3.0,0.4], True).translate([8.4,0,0.2]), M.cube([2,3.0,0.5], True).translate([3.6,0,8.6]), M.cube([1,3.0,0.4], True).translate([13.5,0,1.3])])
    for i in range(lk.LEGS): b += (leg + fin).rotate([0,0,360/lk.LEGS*(i+0.5)])
    top = lk.legs() ^ M.cube([40,40,40]).translate([-20,-20,lk.FL1-0.01])       # gear and lock as tested
    return b + top.translate([0,0,FL1-lk.FL1])

def check_click(h, L, name):
    """the plate must contain the whole tested arm, and the teeth must really reach its point"""
    missing = (arm_cs(T) - h.slice(HEAD-2)).area()
    v = [(h.translate([0,0,RIM+0.3]) ^ L.rotate([0,0,-a])).volume() for a in range(45)]
    print(f"   {name}: arm missing {missing:.2f} mm2, free angles {sum(x<0.01 for x in v)}/45, teeth push the arm at {sum(x>0.01 for x in v)}/45")
    assert missing < 0.01 and min(v) < 0.01 and max(v) > 0.5, "NO CLICK"

if __name__ == "__main__":
    L, C = legs(), lk.cap(); gear_top = FL1+H+0.6
    print("head", 2*HALF, "x", 2*HALF, "x", HEAD, " guide starts", round(HEAD-GUIDE-1.2,1), "below the top")
    for n in (sys.argv[1:] or ["monster"]):
        h = head(n)
        for z in (RIM+0.02, RIM+0.58):
            hh = h.translate([0,0,z]); bare = L - M.cylinder(H+1, LAND_R, LAND_R, 64).translate([0,0,FL1])
            print(n, f"z {z:.2f}: legs {max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))):.3f}, whole turn {max((hh^bare.rotate([0,0,a])).volume() for a in range(0,45,5)):.3f}, cap {(hh^C.translate([0,0,gear_top])).volume():.3f}, pieces {len(h.decompose())}")
        check_click(h, L, n)
        w = box(-7.9,-13,13,9.9) ; a, b = h.slice(HEAD-2)^w, frame_cs(T)^w
        print("   plate vs tested:", round((a-b).area()+(b-a).area(),2), "mm2 (old version holes =", round(2*math.pi*0.64,1),")")
        m = tm(h.rotate([180,0,0]).translate([0,0,HEAD])); m.export(f"head_{n}.stl")          # the monster itself is exported by plates.py, gentle and strong
        print("   watertight", m.is_watertight, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
    m = tm(L + C.translate([30,0,0])); m.apply_translation(-m.bounds[0]); m.export("legs_and_cap.stl")
    print("legs+cap watertight", m.is_watertight, "bodies", m.body_count, m.extents.round(1), f"{m.volume/1000*1.27:.1f} g if solid")
