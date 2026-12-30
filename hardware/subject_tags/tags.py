"""Subject tags that clip onto a notebook or workbook cover and stick out past its edge,
so the right one is easy to find in a locker. Flat, printed lying down, raised text for a colour change.
Usage: python tags.py              -> the sample subjects below
       python tags.py מתמטיקה אנגלית  -> your own list"""
import sys, manifold3d as m, numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

SUBJECTS = [a for a in sys.argv[1:] if "=" not in a] or ["מתמטיקה", "אנגלית", "עברית", "מדעים", "היסטוריה", 'תנ"ך']
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------- sizes (mm) ----------
W        = 46     # tag width
CLIP_H   = 20     # part that sits on the cover
FLAG_H   = 14     # part that sticks out past the edge, with the text
T        = 1.2    # plate thickness (6 layers of 0.2)
TXT      = 0.6    # raised text (3 layers) - change filament here for coloured letters
TXT_MAXH = 8.5    # letter height; shrinks for long words
MARGIN   = 2.0
SLIT     = 1.0    # the U slit that makes the tongue
TONGUE_W = 17
SLOT_Y0  = 3.0    # bottom of the U, from the bottom edge

def rect(x0,y0,x1,y1): return CS.square([x1-x0,y1-y0]).translate([x0,y0])

# ---- plate with a U slit: the cover slides in under the tongue ----
def plate():
    H = CLIP_H + FLAG_H
    p = rect(-W/2,0,W/2,H).offset(-2.5,m.JoinType.Round).offset(2.5,m.JoinType.Round)   # round corners
    a = TONGUE_W/2
    u = rect(-a-SLIT,SLOT_Y0,-a,CLIP_H-1) + rect(a,SLOT_Y0,a+SLIT,CLIP_H-1) + rect(-a-SLIT,SLOT_Y0,a+SLIT,SLOT_Y0+SLIT)
    return p - u

# ---- text from the font ----
class Flat(BasePen):
    def __init__(s, gs): super().__init__(gs); s.polys=[]; s.cur=[]
    def _moveTo(s,p): s.cur=[p]
    def _lineTo(s,p): s.cur.append(p)
    def _curveToOne(s,p1,p2,p3):
        p0=s.cur[-1]
        for t in np.linspace(0,1,9)[1:]:
            s.cur.append(tuple((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t**2*np.array(p2)+t**3*np.array(p3)))
    def _qCurveToOne(s,p1,p2):
        p0=s.cur[-1]
        for t in np.linspace(0,1,7)[1:]:
            s.cur.append(tuple((1-t)**2*np.array(p0)+2*(1-t)*t*np.array(p1)+t**2*np.array(p2)))
    def _closePath(s):
        if len(s.cur)>2: s.polys.append(s.cur)
        s.cur=[]
    _endPath=_closePath
font = TTFont(FONT); gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font['head'].unitsPerEm
def text_cs(txt):
    """Hebrew reads right to left: lay the letters out from the right."""
    polys, x = [], 0.0
    for ch in reversed(txt):            # leftmost glyph is the last letter
        g = cmap.get(ord(ch))
        if g is None: continue
        pen = Flat(gs); gs[g].draw(pen)
        polys += [[(px+x, py) for px,py in poly] for poly in pen.polys]
        x += gs[g].width
    cs = CS(polys, m.FillRule.NonZero)
    b = cs.bounds()  # (xmin, ymin, xmax, ymax)
    return cs, b

def tag(txt):
    cs, (x0,y0,x1,y1) = text_cs(txt)
    s = min(TXT_MAXH/(y1-y0), (W-2*MARGIN)/(x1-x0))
    cs = cs.translate([-(x0+x1)/2,-(y0+y1)/2]).scale([s,s]).translate([0, CLIP_H+FLAG_H/2])
    return plate().extrude(T) + cs.extrude(TXT).translate([0,0,T])

def tm(x):
    me=x.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts); t.merge_vertices(); return t
def make_plate(names, fname, cols=5, gap=4):
    parts=[]; total=0
    for i,n in enumerate(names):
        t = tm(tag(n)); total += t.volume
        t.apply_translation([(i%cols)*(W+gap), -(i//cols)*(CLIP_H+FLAG_H+gap), 0]); parts.append(t)
    allt = trimesh.util.concatenate(parts); allt.apply_translation(-allt.bounds[0]); allt.export(fname)
    print(f"{fname}: {len(names)} tags, {total/1000*1.27:.1f} g PETG, size {np.round(allt.extents,1)} mm")

if __name__ == "__main__":
    # usage: python tags.py name=count name=count ...   (count per subject; 30 tags fit on one plate)
    if any('=' in a for a in sys.argv[1:]):
        order=[]
        for a in sys.argv[1:]:
            n,c=a.split('='); order += [n]*int(c)
        for k in range(0,len(order),30):
            make_plate(order[k:k+30], f"tags_plate_{k//30+1}.stl")
    else:
        make_plate(SUBJECTS, 'tags_plate.stl')
    print(f"colour change: at {T:.1f} mm, the start of layer {int(round(T/0.2))+1}")
