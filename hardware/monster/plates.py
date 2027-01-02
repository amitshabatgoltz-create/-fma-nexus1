"""Print plates by colour (P2S, 256 x 256). Step 1: one test robot. Step 2: the parts for sale.
Usage: python plates.py -> plates/1_*.3mf and plates/2_*.3mf, every part is a separate named object, already turned the way it prints."""
import os, zipfile
import numpy as np, trimesh
from manifold3d import Manifold as M
import monster3 as m3, lock_test as lk
from monster import tm
from monster3 import HEAD, HALF, RIM
from click_test4 import bend, frame_cs, arm_cs, box

def monster_head(kind):
    """kind 1: light click (1.6 arm), 2: strong click (2.2 arm). Same outside, same legs; dots on the back tell them apart"""
    t = {1:1.6, 2:2.2}[kind]; old = m3.T, m3._b
    m3.T, m3._b = t, bend(t)
    try:
        h = m3.head("monster")
        for i in range(kind):
            x = (i-(kind-1)/2)*4.5
            h -= M.cylinder(1.6, 1.2, 1.2, 32).rotate([90,0,0]).translate([x, HALF+0.8, 4.0])        # 0.8 deep
        m3.check_click(h, m3.legs(), f"monster {kind}")
        L = m3.legs(); C = lk.cap().translate([0,0,m3.FL1+m3.H+0.6])
        for z in (RIM+0.02, RIM+0.58):
            hh = h.translate([0,0,z]); print("   overlap at rest", round(max(0,min((hh^L.rotate([0,0,a])).volume() for a in range(45))),3), "cap", round((hh^C).volume(),3), "pieces", len(h.decompose()))
        w = box(-7.9,-11.5,11.5,9.9); a, b = h.slice(HEAD-2)^w, frame_cs(t)^w
        print("   click plate vs tested", round((a-b).area()+(b-a).area(),3))
    finally: m3.T, m3._b = old
    return tm(h.rotate([180,0,0]).translate([0,0,HEAD]))

def split(f):
    return sorted(trimesh.load(f).split(only_watertight=True), key=lambda m: -m.extents[2])

def write(name, parts, gap=14):
    """parts: [(name, mesh)], laid out in rows around the middle of the plate"""
    rows, row, w = [], [], 0
    for n, m in parts:
        m = m.copy(); m.apply_translation(-m.bounds[0])
        if row and w+m.extents[0] > 170: rows.append(row); row, w = [], 0
        row.append((n,m)); w += m.extents[0]+gap
    rows.append(row)
    H = sum(max(m.extents[1] for _,m in r) for r in rows)+gap*(len(rows)-1); y = 128-H/2; placed = []
    for r in rows:
        x = 128-(sum(m.extents[0] for _,m in r)+gap*(len(r)-1))/2
        for n, m in r: m.apply_translation([x,y,0]); x += m.extents[0]+gap; placed.append((n,m))
        y += max(m.extents[1] for _,m in r)+gap
    res, items = [], []
    for i, (n, m) in enumerate(placed, 1):
        v = "".join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a,b,c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
        res.append(f'<object id="{i}" name="{n}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'); items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(res)}</resources><build>{"".join(items)}</build></model>')
    os.makedirs("plates", exist_ok=True)
    with zipfile.ZipFile(f"plates/{name}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
    print(name, [(n, m.is_watertight, round(float(m.bounds[0][2]),3)) for n,m in placed])
    return placed

def build():
    h1, h2 = monster_head(1), monster_head(2)
    h1.export("head_monster_1.stl"); h2.export("head_monster_2.stl")
    legs, cap = split("legs_and_cap.stl"); sk_head, sk_top = split("skull_head_and_top.stl"); L = trimesh.load
    two = lambda n, m: [(n+"_1", m), (n+"_2", m)]
    rl, rd, rh, sl = (L(f) for f in ("robot_legs.stl","robot_antenna_dish.stl","robot_head.stl","skull_legs.stl"))
    # step 1: one robot, to test before the rest (the skull was already printed)
    write("1_red_test", [("robot_legs_BRIM",rl),("robot_dish",rd)])
    write("1_grey_test", [("robot_head",rh)])
    # step 2: two more robots and skulls, one monster of each click kind
    write("2_red",   [("monster_head_1_dot",h1),("monster_head_2_dots",h2)]+two("robot_legs_BRIM",rl)+two("robot_dish",rd))
    write("2_black", two("skull_legs_BRIM",sl)+two("monster_legs_BRIM",legs)+two("monster_cap",cap))
    write("2_grey",  two("robot_head",rh))
    write("2_clear", two("skull_head",sk_head)+two("skull_top",sk_top))

if __name__ == "__main__": build()
