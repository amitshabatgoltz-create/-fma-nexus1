"""Subject tag v2: a clip like the one on a pen cap. Two teeth sit on both sides of the cover
and press on it gently; the cover stays flat. The name sticks out past the edge.
Printed standing on its side (the profile lies on the bed), so the teeth bend along the layers.
Usage: python clip.py                 -> test: 2 clips, tip gap 0.4 (1 dot) and 0.6 (2 dots)
       python clip.py מתמטיקה=10 ...   -> plates, tip gap TIP_GAP"""
import sys, numpy as np, trimesh, manifold3d as m
from manifold3d import Manifold as M, CrossSection as CS
from tags import text_cs   # reuse the Hebrew text from tags.py

TAG_W   = 40     # along the notebook edge (print height)
TOOTH_L = 10     # how far the teeth reach into the notebook
TOOTH_W = 14     # clip width along the edge: only the teeth part, the name flag stays TAG_W wide
TOOTH_T = 1.2    # tooth thickness: thin = gentle
BASE_GAP= 1.0    # gap at the spine
TIP_GAP = 0.5    # gap near the tips (the cover is pressed here)
LIP     = 0.9    # tips flare outward so the cover slides in without a crease
SPINE   = 2.0
FLAG    = 14     # sticks out past the edge
FLAG_T  = 1.6
TXT     = 0.6
TXT_H   = 9.0

def P(pts):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return CS([pts if a>0 else pts[::-1]])

def profile(tip_gap):
    g0, g1, L, t = BASE_GAP/2, tip_gap/2, TOOTH_L, TOOTH_T
    front = P([(0.5,g0),(-(L-2.5),g1),(-L,g1+LIP),(-L,g1+LIP+t),(-(L-2.5),g1+t),(0.5,g0+t)])
    back  = P([(x,-y) for x,y in [(0.5,g0),(-(L-2.5),g1),(-L,g1+LIP),(-L,g1+LIP+t),(-(L-2.5),g1+t),(0.5,g0+t)]])
    spine = P([(0,-(g0+t)),(SPINE,-(g0+t)),(SPINE,g0+t),(0,g0+t)])
    flag  = P([(SPINE-0.5,-FLAG_T/2),(SPINE+FLAG,-FLAG_T/2),(SPINE+FLAG,FLAG_T/2),(SPINE-0.5,FLAG_T/2)])
    return front+back+spine, flag

def clip(name, tip_gap, dots=0):
    teeth, flag = profile(tip_gap)
    # teeth only at the bottom TOOTH_W (they start on the bed, so no supports); the flag runs the full width
    body = teeth.extrude(TOOTH_W) + flag.extrude(TAG_W)
    cs,(x0,y0,x1,y1) = text_cs(name)
    s = min(TXT_H/(y1-y0), (TAG_W-4)/(x1-x0))
    cs = cs.translate([-(x0+x1)/2,-(y0+y1)/2]).scale([s,s])
    # text (u along the word, v up the letters) onto the flag's front face: z=u, x=v, y=w
    txt = cs.extrude(TXT).transform([[0,1,0,SPINE+FLAG/2],[0,0,1,FLAG_T/2-0.01],[1,0,0,TAG_W/2]])
    body += txt
    for k in range(dots):     # small dots on the back of the flag mark the test version
        body += M.cylinder(0.6,1.0).rotate([90,0,0]).translate([SPINE+FLAG-2.5,-FLAG_T/2+0.01,4+k*3.5])
    return body

def tm(x):
    me=x.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts); t.merge_vertices(); return t
def plate(items, fname, cols=6):
    parts=[]
    for i,(n,g,d) in enumerate(items):
        t=tm(clip(n,g,d)); t.apply_translation([(i%cols)*(TOOTH_L+SPINE+FLAG+6), (i//cols)*9, 0]); parts.append(t)
    a=trimesh.util.concatenate(parts); a.apply_translation(-a.bounds[0]); a.export(fname)
    print(f"{fname}: {len(items)} clips, {a.volume/1000*1.27:.1f} g PETG, size {np.round(a.extents,1)}")

if __name__ == "__main__":
    args=[a for a in sys.argv[1:] if '=' in a]
    if not args:
        plate([("מתמטיקה",0.4,1),("עברית",0.6,2)], "clip_test.stl")
    else:
        order=[]
        for a in args: n,c=a.split('='); order += [(n,TIP_GAP,0)]*int(c)
        for k in range(0,len(order),36): plate(order[k:k+36], f"clip_plate_{k//36+1}.stl")
