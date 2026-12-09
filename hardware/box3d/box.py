import manifold3d as m, numpy as np, trimesh, math
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(64)
# ================= measured / tested values (mm) =================
LIN,WIN,HIN = 150,84,32         # inside size
T=2.0; T_USB=1.5; FLOOR=2.0; LID=2.5
R=5; ROUND=2.0                  # corner radius, edge rounding
L,W = LIN+2*T, WIN+2*T          # 140 x 88
HB = FLOOR+HIN                  # base height 34
PILOT=3.4; CLEAR=3.5; HEAD=7.0  # screw: post hole, lid hole, countersink top
POST=8.4; PIN=5.8               # post diameter, post centre from outside edge
BTN=14.4; CABLE=5.0
USB_W,USB_H = 9.2,3.2; USB_Z = 11.25
SW_W,SW_H = 19.2,13.2
PK_H,PK_T,GAP = 4.0,1.2,0.5     # pocket walls: height, thickness, clearance
# layout, inside coordinates (x from the Type-C wall, y from the IRF-side wall)
CHG=(125,9,150,29); BAT=(5,12,35,62); NANO=(43,8,88,26); WAGO=(92,2,111,32)
IRF=[(38,39,72,64),(74,39,108,64),(110,39,144,64)]
USB_Y=19; SW_Y=19; CABLE_Y=35.5
BTN_X=(20,20,20); BTN_YS=(22,42,62)

# ================================================================
def ix(x): return x+T
def iy(y): return y+T
def rrect(l,w,r): return CS.square([l-2*r,w-2*r]).translate([r,r]).offset(r,m.JoinType.Round)
def rounded_slab(l,w,h,r,rt,rb,z=0):
    """rounded box, vertical corner radius r, top edge round rt, bottom edge round rb"""
    zs=[]; n=6
    for k in range(n+1):   # bottom fillet
        a=math.pi/2*k/n; zs.append((rb-rb*math.sin(a), rb-rb*math.cos(a)) if rb>0 else None)
    prof=[]
    if rb>0:
        for k in range(n+1):
            a=math.pi/2*k/n; prof.append((rb-rb*math.cos(a), rb-rb*math.sin(a)))  # (z, inset), bottom up
    else: prof.append((0,0))
    if rt>0:
        for k in range(n+1):
            a=math.pi/2*k/n; prof.append((h-rt+rt*math.sin(a), rt-rt*math.cos(a)))
    else: prof.append((h,0))
    sl=[]
    for zz,ins in prof:
        cs=rrect(l-2*ins,w-2*ins,max(0.5,r-ins)).translate([ins,ins])
        sl.append(cs.extrude(0.01).translate([0,0,min(zz,h-0.01)]))
    out=None
    for a,b in zip(sl[:-1],sl[1:]):
        h_=M.batch_hull([a,b]); out=h_ if out is None else out+h_
    return out.translate([0,0,z])
def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cyl(d,h,x,y,z=0,d2=None): return M.cylinder(h,d/2,(d2 if d2 is not None else d)/2).translate([x,y,z])
def rslot(w,h): r=min(w,h)/2*0.95; return CS.square([w-2*r,h-2*r]).translate([-w/2+r,-h/2+r]).offset(r,m.JoinType.Round)
def corners(x0,y0,x1,y1,leg=6,skip=()):
    """L-shaped corner brackets around a part footprint (inside coords)"""
    x0-=GAP;y0-=GAP;x1+=GAP;y1+=GAP; t=PK_T; out=[]
    for i,(cx,cy,sx,sy) in enumerate(((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1))):
        if i in skip: continue
        ax=min(cx,cx-sx*t); bx=ax+leg+t if sx>0 else cx+t
        if sx<0: ax=cx-leg; bx=cx+t
        else: ax=cx-t; bx=cx+leg
        ay,by=(cy-t,cy+leg) if sy>0 else (cy-leg,cy+t)
        out.append(box(ix(ax) if False else ax+T, ay+T, FLOOR, bx+T, by+T, FLOOR+PK_H) if False else None)
        # L = two bars
        out.append(box(T+min(ax,bx),T+(cy-t if sy>0 else cy),FLOOR,T+max(ax,bx),T+(cy if sy>0 else cy+t),FLOOR+PK_H))
        out.append(box(T+(cx-t if sx>0 else cx),T+min(ay,by),FLOOR,T+(cx if sx>0 else cx+t),T+max(ay,by),FLOOR+PK_H))
    return [o for o in out if o is not None]
def walls(x0,y0,x1,y1,open_side=None,h=PK_H):
    """full low walls around a footprint; open_side in 'xmin','xmax','ymin','ymax'"""
    x0-=GAP;y0-=GAP;x1+=GAP;y1+=GAP; t=PK_T; o=[]
    if open_side!='ymin': o.append(box(T+x0-t,T+y0-t,FLOOR,T+x1+t,T+y0,FLOOR+h))
    if open_side!='ymax': o.append(box(T+x0-t,T+y1,FLOOR,T+x1+t,T+y1+t,FLOOR+h))
    if open_side!='xmin': o.append(box(T+x0-t,T+y0-t,FLOOR,T+x0,T+y1+t,FLOOR+h))
    if open_side!='xmax': o.append(box(T+x1,T+y0-t,FLOOR,T+x1+t,T+y1+t,FLOOR+h))
    return o
posts=[(PIN,PIN),(L-PIN,PIN),(PIN,W-PIN),(L-PIN,W-PIN)]

# ---------------- BASE ----------------
outer=rounded_slab(L,W,HB,R,0,ROUND)
cav=rrect(LIN,WIN,R-T).translate([T,T]).extrude(HB).translate([0,0,FLOOR])
base=outer-cav
# thin the Type-C wall to 1.5 from the inside
base=base-box(L-T-0.01,T+R,FLOOR,L-T_USB,W-T-R,HB+1)
# posts
for (px,py) in posts:
    base=base+cyl(POST,HB-FLOOR,px,py,FLOOR)
    base=base-cyl(PILOT,28.5,px,py,HB-28)
# pockets
parts=[]
parts+=walls(*CHG,open_side='xmax',h=7.5)   # taller: the board sits on the USB-A, about 5.3 mm up
# two small posts under the back of the charger board (the side without the USB-A), level with the USB-A
CHG_POST_H=5.3
for py in (CHG[1]+2.5, CHG[3]-2.5):
    parts.append(cyl(3.0,CHG_POST_H,ix(CHG[0]+2.5),iy(py),FLOOR))
parts+=walls(*BAT)
parts+=walls(*WAGO,open_side='ymin',h=2.0)   # low: the wires go into the bottom Wago over these walls
parts+=corners(*NANO)
for r in IRF: parts+=corners(*r)
for p in parts: base=base+p
# re-clear the cavity near the walls (pocket bars must not poke through walls)
# Type-C slot + switch window in the Type-C wall (x=0)
base=base-rslot(USB_W,USB_H).extrude(T+2).rotate([0,90,0]).translate([-1,iy(USB_Y),USB_Z]) if False else base

# rotate maps (x,y,z)->(z,y,-x): build slot so its long side runs along y
usb=rslot(USB_H,USB_W).extrude(T+2)          # w along x(=z after rot), h along y
usb=usb.rotate([0,90,0]).translate([L-T-1,iy(USB_Y),USB_Z])
base=base-usb
sw_z=FLOOR+10+3.0+SW_H/2                      # above the charger (10 high) with 3 mm gap
base=base-box(L-T-1,iy(SW_Y)-SW_W/2,sw_z-SW_H/2,L+1,iy(SW_Y)+SW_W/2,sw_z+SW_H/2)
# cable U-slot at the far end wall, open at the top (lid closes it)
cz=HB-CABLE/2
base=base-box(L-T-1,iy(CABLE_Y)-CABLE/2,cz,L+1,iy(CABLE_Y)+CABLE/2,HB+1)
base=base-cyl(CABLE,T+2,0,0).rotate([0,90,0]).translate([L-T-1,iy(CABLE_Y),cz])

# ---------------- LID (assembled position, z from HB) ----------------
lid=rounded_slab(L,W,LID,R,ROUND*0.8,0,HB)
# alignment lip under the lid, inside the walls, skipping corners and the cable
lo=rrect(LIN-0.6,WIN-0.6,R-T).translate([T+0.3,T+0.3]); li=rrect(LIN-3.4,WIN-3.4,R-T).translate([T+1.7,T+1.7])
lip=(lo.extrude(2.5)-li.extrude(2.5)).translate([0,0,HB-2.5])
for (px,py) in posts: lip=lip-box(px-9,py-9,HB-3,px+9,py+9,HB+0.1)
lip=lip-box(L-T-3,iy(CABLE_Y)-5,HB-3,L,iy(CABLE_Y)+5,HB+0.1)
lip=lip-box(L-T-3,iy(SW_Y)-12,HB-3,L+1,iy(SW_Y)+12,HB+0.1)    # clear the switch body
lid=lid+lip
for (px,py) in posts:
    lid=lid-cyl(CLEAR,LID+4,px,py,HB-3)
    cs_d=(HEAD-CLEAR)/2
    lid=lid-cyl(CLEAR,0.01,px,py,HB+LID-cs_d,HEAD)  # placeholder
    lid=lid-M.cylinder(cs_d+0.01,CLEAR/2,HEAD/2).translate([px,py,HB+LID-cs_d])
for x,y in zip(BTN_X,BTN_YS): lid=lid-cyl(BTN,LID+2,ix(x),iy(y),HB-1)
# engraved logo FMΛ on the lid (top face), letters 30 high, stroke 5
LX,LY,LH,ST,DEP=59,29,26,4.5,0.8
def bar(x0,y0,x1,y1): return box(ix(x0),iy(y0),HB+LID-DEP,ix(x1),iy(y1),HB+LID+1)
def slant(xa,ya,xb,yb,w):
    pts=[(ix(xa)-w/2,iy(ya)),(ix(xa)+w/2,iy(ya)),(ix(xb)+w/2,iy(yb)),(ix(xb)-w/2,iy(yb))]
    a=sum(pts[i][0]*pts[(i+1)%4][1]-pts[(i+1)%4][0]*pts[i][1] for i in range(4))
    if a<0: pts=pts[::-1]
    cs=CS([pts])
    return cs.extrude(DEP+1).translate([0,0,HB+LID-DEP])
LW=18; G=5
x=LX   # F
logo=[bar(x,LY,x+ST,LY+LH), bar(x,LY+LH-ST,x+LW,LY+LH), bar(x,LY+LH/2-ST/2+2,x+LW-5,LY+LH/2+ST/2+2)]
x+=LW+G  # M
logo+=[bar(x,LY,x+ST,LY+LH), bar(x+LW-ST,LY,x+LW,LY+LH), slant(x+ST/2,LY+LH,x+LW/2,LY+LH*0.38,ST*1.1), slant(x+LW-ST/2,LY+LH,x+LW/2,LY+LH*0.38,ST*1.1)]
x+=LW+G  # Λ
logo+=[slant(x+2,LY,x+LW/2,LY+LH,ST*1.15), slant(x+LW-2,LY,x+LW/2,LY+LH,ST*1.15)]
for p in logo: lid=lid-p

# ---------------- export ----------------
def tm(man):
    me=man.to_mesh(); return trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts)
tb=tm(base); tl=tm(lid)
tb.export('fma_box_bottom.stl')
tlp=tl.copy(); tlp.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); tlp.apply_translation([0,0,-tlp.bounds[0][2]])
tlp.export('fma_box_lid.stl')
for n,t in (('bottom',tb),('lid',tlp)):
    print(f"{n}: watertight={t.is_watertight} {t.volume/1000*1.27:.0f} g PETG  size={np.round(t.extents,1)}")
np.save('b3_v.npy',tb.vertices); np.save('b3_f.npy',tb.faces); np.save('l3_v.npy',tl.vertices); np.save('l3_f.npy',tl.faces)
