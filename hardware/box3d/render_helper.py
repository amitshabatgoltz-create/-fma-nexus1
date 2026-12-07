import numpy as np
from PIL import Image, ImageDraw
def rot(elev,azim):
    a,e=np.radians(azim),np.radians(elev)
    Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Rx=np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])
    return Rx@Rz
def render(meshes,elev,azim,size=520,title=''):
    allv=np.vstack([v for v,f,c in meshes]); ctr=(allv.max(0)+allv.min(0))/2
    R=rot(-90+elev,azim)
    P=[( (v-ctr)@R.T ,f,c) for v,f,c in meshes]
    pts=np.vstack([p for p,_,_ in P]); span=max(np.ptp(pts[:,0]),np.ptp(pts[:,1]))*1.08
    s=size/span
    img=np.ones((size,size,3)); zb=np.full((size,size),-1e9)
    light=np.array([0.3,0.5,0.8]); light/=np.linalg.norm(light)
    for p,f,col in P:
        tri=p[f]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); nn=np.linalg.norm(n,axis=1)+1e-12; n=n/nn[:,None]
        shade=0.30+0.70*np.clip(n@light,0,1)
        xy=tri[:,:,:2]*s+size/2; xy[:,:,1]=size-xy[:,:,1]
        for t in range(len(f)):
            if n[t,2]<=0: continue
            a,b,c=xy[t]; z=tri[t,:,2]
            x0,x1=int(max(0,np.floor(min(a[0],b[0],c[0])))),int(min(size-1,np.ceil(max(a[0],b[0],c[0]))))
            y0,y1=int(max(0,np.floor(min(a[1],b[1],c[1])))),int(min(size-1,np.ceil(max(a[1],b[1],c[1]))))
            if x1<x0 or y1<y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
            d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-9: continue
            w1=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d
            w2=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d
            w3=1-w1-w2; ins=(w1>=-1e-6)&(w2>=-1e-6)&(w3>=-1e-6)
            if not ins.any(): continue
            Z=w1*z[0]+w2*z[1]+w3*z[2]
            sub=zb[y0:y1+1,x0:x1+1]; upd=ins&(Z>sub)
            sub[upd]=Z[upd]; img[y0:y1+1,x0:x1+1][upd]=np.array(col)*shade[t]
    im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
    if title: ImageDraw.Draw(im).text((10,8),title,fill=(60,60,60))
    return im
