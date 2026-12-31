"""Monster spinner: a hollow head with cut-out eyes and mouth, and legs that spin inside it.
Two parts, one colour each, no colour changes: the dark core of the legs shows through the face.
Usage: python monster.py -> heads_test.stl (2 heads), legs.stl (in print orientation)"""
import math, trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType

S      = 22.0   # head width and height
WALL   = 1.6
TOP    = 2.0    # head top plate (first on the print bed)
GAP    = 0.4    # core to head wall, each side
TRAVEL = 3.0    # the legs can also be pushed in and out
STEM_R, BARB_R = 2.95, 3.2   # the stem is a hexagon: its 6 corners push the beams -> 6 clicks a turn
BEAM_X = (2.8, 2.7)   # inner face of the spring beams: soft click (1 hole), strong click (2 holes)
BEAM_W = 1.2
BEAM_L = 15.0
SLIT   = 0.6
LEGS, FOOT, FOOT_R = 6, 4.4, 12.0
CORE_R = S/2 - WALL - GAP
CORE_Z = 11.0   # the core starts here, below it are the legs
CORE_T = 8.0 + (S - TOP)     # core top: pushed fully in, the head rim stops 8 mm above the feet

def poly(pts):
    a = sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return CS([pts if a > 0 else pts[::-1]])
def rsq(w, r): return CS.square([w-2*r, w-2*r], True).offset(r, JoinType.Round, 2, 48)

def head(beam_x=BEAM_X[0], holes=0):
    """z=0 is the top of the head, so the face is printed upside down. Face at -y."""
    h = rsq(S, 2).extrude(S)
    # side horns: widest on the print bed, no overhang
    horn = poly([(S/2-1, 0), (S/2+4, 0), (S/2+4, 1), (S/2-1, 8)]).extrude(5).translate([0,0,-2.5]).rotate([90,0,0])
    h += horn + horn.mirror([1,0,0])
    h -= rsq(S-2*WALL, 0.6).extrude(S).translate([0,0,TOP])
    # spring beams: they bend sideways, along the layers
    cut = CS.square([2*beam_x, BEAM_L], True)
    t_end = BARB_R + 0.3                                # tongues between the beams keep the stem centred
    tl = BEAM_L/2 - t_end
    for s in (1,-1):
        cut -= CS.square([2*(beam_x-SLIT), tl+1], True).translate([0, s*(t_end+(tl+1)/2)])
        cut += CS.square([SLIT, BEAM_L], True).translate([s*(beam_x+BEAM_W+SLIT/2), 0])
    h -= cut.extrude(TOP+2).translate([0,0,-1])
    for k in range(holes):   # marks the test version, next to the back edge
        h -= M.cylinder(TOP+2, 0.8, 0.8, 32).translate([6.5, 7.5-3*k, -1])
    # face, drawn as (x, distance from the top of the head)
    eye_l = poly([(-7.4,4.6),(-1.6,7.2),(-1.9,10.4),(-6.6,10.4)])
    eye_r = poly([(7.4,5.4),(2.0,7.4),(2.6,10.0),(6.4,10.0)])
    mouth = [(-7,12.6)]
    for x in (-5.4,-2.6,0.2,3.0): mouth += [(x-0.6,12.9),(x+0.6,15.2),(x+1.8,12.9)]
    mouth += [(7,12.2),(5.6,17.2),(-5.4,17.2)]
    face = eye_l + eye_r + poly(mouth)
    return h - face.extrude(WALL+4).translate([0,0,-WALL-2]).rotate([90,0,0]).translate([0,-S/2,0])

def legs():
    c, hub = M.cylinder, 3.6
    b = c(CORE_Z, hub, hub, 64)
    b += c(CORE_R-hub, hub, CORE_R, 96).translate([0,0,CORE_Z-(CORE_R-hub)])
    b += c(CORE_T-CORE_Z-0.6, CORE_R, CORE_R, 96).translate([0,0,CORE_Z])
    b += c(0.6, CORE_R, CORE_R-0.6, 96).translate([0,0,CORE_T-0.6])
    top = CORE_T + TRAVEL + TOP + 0.3
    hexa = CS.circle(STEM_R-0.3, 6).offset(0.3, JoinType.Round, 2, 48).rotate(30)
    b += hexa.extrude(top-CORE_T+0.1).translate([0,0,CORE_T-0.1])
    b += c(0.6, BARB_R, BARB_R, 64).translate([0,0,top])
    b += c(2.4, BARB_R, 1.6, 64).translate([0,0,top+0.6])
    foot = M.cube([FOOT,FOOT,1.6], True).translate([FOOT_R,0,0.8])
    root = M.cube([3,FOOT-1,1], True).translate([2.5,0,CORE_Z-1.0])
    leg = M.batch_hull([foot, root])
    for i in range(LEGS): b += leg.rotate([0,0,360/LEGS*i])
    return b

def assembled(pull=0.0, ang=0.0, beam_x=BEAM_X[0]):
    """Head in print orientation, legs turned over and put in. pull: 0 = pushed in, TRAVEL = out."""
    return head(beam_x), legs().rotate([0,0,ang]).rotate([180,0,0]).translate([0,0,TOP+CORE_T+pull])

def tm(x):
    me = x.to_mesh(); t = trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts); t.merge_vertices(); return t

if __name__ == "__main__":
    heads = head(BEAM_X[0],1) + head(BEAM_X[1],2).translate([S+16,0,0])
    for f, p in (("heads_test.stl", heads), ("legs.stl", legs())):
        t = tm(p); t.export(f)
        print(f, "watertight", t.is_watertight, "bodies", t.body_count, t.extents.round(1), f"{t.volume/1000*1.27:.1f} g if solid")
    for bx in BEAM_X:
        for pull in (0.02, TRAVEL/2, TRAVEL):
            v = [(lambda h,l: (h^l).volume())(*assembled(pull, a, bx)) for a in range(0,60,5)]
            print(f"beams {bx}, pull {pull:.1f}, overlap every 5 deg:", *[f"{x:.2f}" for x in v])
        h, l = assembled(TRAVEL+0.6, 0, bx); print(f"  pulled past the stop: {(h^l).volume():.2f} mm3 (should be > 0)")
