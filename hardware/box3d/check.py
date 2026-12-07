import math
# all in INSIDE coords (x 0..150, y 0..84, z from floor 0..32 = lid underside)
LIN,WIN,HIN=150,84,32
LIP=2.5; LIPW=1.7            # lid lip hangs 2.5 down, 0.3..1.7 from the wall
P=[]  # (name, x0,y0,z0,x1,y1,z1)
P.append(('charger',125,9,0,150,29,10))
P.append(('battery',5,12,0,35,62,8))
P.append(('nano+jumpers',43,8,0,88,26,30))
P.append(('nano jumper bend zone',40,3,15,91,31,30))
P.append(('wago x3 stacked',92,2,0,111,32,27))
for i,x in enumerate((38,74,110)):
    P.append((f'IRF#{i+1} (transistor bent)',x,39,0,x+34,64,12))
    P.append((f'IRF#{i+1} pin jumpers',x+20,64,0,x+30,84,10))
sw_z=10+3; P.append(('switch body',150-38,19-9.6,sw_z,150,19+9.6,sw_z+13.2))
for y in (22,42,62): P.append((f'button y{y}',20-8.75,y-8.75,HIN-22,20+8.75,y+8.75,HIN))
posts=[(3.8,3.8),(146.2,3.8),(3.8,80.2),(146.2,80.2)]
def ov(a,b): return all(max(a[i],b[i])<min(a[i+3],b[i+3]) for i in range(3))
bad=0
for i in range(len(P)):
    for j in range(i+1,len(P)):
        a,b=P[i][1:],P[j][1:]
        if ('nano' in P[i][0] and 'nano' in P[j][0]) or ('IRF#' in P[i][0] and P[i][0][:5]==P[j][0][:5]): continue
        if ov(a,b): print('COLLIDE',P[i][0],'<->',P[j][0]); bad+=1
for n,*b in P:
    if b[0]<0 or b[1]<0 or b[3]>LIN or b[4]>WIN or b[5]>HIN: print('OUTSIDE',n,b); bad+=1
    for (px,py) in posts:
        cx=min(max(px,b[0]),b[3]); cy=min(max(py,b[1]),b[4])
        if math.hypot(cx-px,cy-py)<4.2 and 'button' not in n: print('POST',n); bad+=1
    if b[5]>HIN-LIP and (b[0]<LIPW or b[1]<LIPW or b[3]>LIN-LIPW or b[4]>WIN-LIPW) and 'switch' not in n: print('LIP',n); bad+=1
print('collisions:',bad)
# headroom above each part = room for wires
for n,*b in P:
    if 'zone' in n or 'jumpers' in n and 'nano' not in n: continue
    print(f'{n:28s} height {b[5]:5.1f}   free above {HIN-b[5]:5.1f} mm')
