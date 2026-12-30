"""Subject tag v3: two parts.
- Label: flat, printed lying down, raised text -> one filament change for coloured letters.
- Clip: like the clip on a pen cap, printed standing on its side so the teeth bend along the layers.
  The label's edge pushes into a slot in the clip.
Usage: python clip.py                  -> test: 2 clips (tip gap 0.4 = 1 dot, 0.6 = 2 dots) + 2 labels
       python clip.py מתמטיקה=10 ...    -> production plates of labels and clips"""
import sys, numpy as np, trimesh, manifold3d as m
from manifold3d import Manifold as M, CrossSection as CS
from tags import text_cs

# ---- clip ----
CLIP_W   = 14     # along the notebook edge (print height)
TOOTH_L  = 10     # how far the teeth reach into the notebook
TOOTH_T  = 1.2
BASE_GAP = 1.0
TIP_GAP  = 0.5
LIP      = 0.9    # tips flare outward so the cover slides in without a crease
SPINE    = 6.0    # block at the notebook edge that holds the label
# ---- label ----
LABEL_W  = 40
OUT      = 14     # sticks out past the notebook edge (text area)
INSERT   = 3.0    # goes into the clip's slot
LABEL_T  = 1.2    # 6 layers of 0.2; text starts at layer 7
TXT, TXT_H = 0.6, 9.0
SLOT     = LABEL_T + 0.1   # slot width; two small ribs inside squeeze the label
RIB      = 0.12

def P(pts):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return CS([pts if a>0 else pts[::-1]])

def clip(tip_gap, dots=0):
    g0, g1, L, t = BASE_GAP/2, tip_gap/2, TOOTH_L, TOOTH_T
    tooth = [(0.5,g0),(-(L-2.5),g1),(-L,g1+LIP),(-L,g1+LIP+t),(-(L-2.5),g1+t),(0.5,g0+t)]
    front, back = P(tooth), P([(x,-y) for x,y in tooth])
    h = g0 + t
    spine = P([(0,-h),(SPINE,-h),(SPINE,h),(0,h)])
    slot = P([(SPINE-INSERT,-SLOT/2),(SPINE+1,-SLOT/2),(SPINE+1,SLOT/2),(SPINE-INSERT,SLOT/2)])
    ribs = CS.circle(0.4).translate([SPINE-1.0, SLOT/2+0.4-RIB]) + CS.circle(0.4).translate([SPINE-2.4, -SLOT/2-0.4+RIB])
    body = (front + back + spine - (slot - ribs)).extrude(CLIP_W)
    for k in range(dots):   # dots on the side of the spine mark the test version
        body += M.cylinder(0.5,0.8).rotate([90,0,0]).translate([SPINE/2,-h+0.01,3+k*3])
    return body

def label(name):
    p = CS.square([LABEL_W, OUT+INSERT])
    p = p.offset(-2,m.JoinType.Round).offset(2,m.JoinType.Round)       # round corners
    p = p + CS.square([LABEL_W, 3])                                      # keep the inserted edge square
    cs,(x0,y0,x1,y1) = text_cs(name)
    s = min(TXT_H/(y1-y0), (LABEL_W-4)/(x1-x0))
    cs = cs.translate([-(x0+x1)/2,-(y0+y1)/2]).scale([s,s]).translate([LABEL_W/2, INSERT+OUT/2])
    return p.extrude(LABEL_T) + cs.extrude(TXT).translate([0,0,LABEL_T-0.01])

def tm(x):
    me=x.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts); t.merge_vertices(); return t
def save(parts, fname, dx, dy, cols):
    out=[]
    for i,p in enumerate(parts):
        t=tm(p); t.apply_translation([(i%cols)*dx, (i//cols)*dy, 0]); out.append(t)
    a=trimesh.util.concatenate(out); a.apply_translation(-a.bounds[0]); a.export(fname)
    print(f"{fname}: {len(parts)} parts, {a.volume/1000*1.27:.1f} g PETG, size {np.round(a.extents,1)}")

if __name__ == "__main__":
    args=[a for a in sys.argv[1:] if '=' in a]
    if not args:
        save([clip(0.4,1), clip(0.6,2)], "clip_test.stl", 25, 0, 2)
        save([label("מתמטיקה"), label("עברית")], "label_test.stl", LABEL_W+5, 0, 2)
    else:
        names=[]
        for a in args: n,c=a.split('='); names += [n]*int(c)
        for k in range(0,len(names),30):
            save([label(n) for n in names[k:k+30]], f"labels_{k//30+1}.stl", LABEL_W+4, OUT+INSERT+4, 5)
        save([clip(TIP_GAP) for _ in names], "clips.stl", 20, 9, 10)
