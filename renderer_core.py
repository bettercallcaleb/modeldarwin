import numpy as np
from numba import njit,prange

RES=.75
SHAPE=(256,24,256)
PALETTE=np.array([[173,216,240],[70,77,90],[190,190,180],[245,240,230],[175,169,155],[175,169,155],[175,169,155],[190,170,120],[65,150,70],[100,100,100],[100,100,100],[55,140,225],[60,110,220],[150,155,125],[230,140,55]],np.uint8)
GROUP=np.array([0,1,2,2,4,4,4,7,8,9,9,11,12,13,14],np.uint8)
STATIC=np.array([1,2,4,7,8,9,13],np.uint8)

def group(lab):
    return np.where(lab<15,GROUP[np.minimum(lab,14)],255).astype(np.uint8)

def stylize(buf):
    rgb,z,lab=buf
    lab=group(lab)
    im=np.full_like(rgb,105)
    m=lab<15
    im[m]=PALETTE[lab[m]]
    return im,z.copy(),lab

def rays(n,fov,offset=0.5,step=None):
    step=256/n if step is None else step
    u=(np.arange(n)*step+offset)*2/256-1
    x,y=np.meshgrid(u,-u)
    f=1/np.tan(np.deg2rad(fov)/2)
    return np.stack([x/f,y/f,-np.ones_like(x)],-1).astype(np.float32)


import math
from types import SimpleNamespace
S=256
GR=.5
GN=384
R=.75
SIZE=960
GCL=np.array([1,2,13],np.uint8)
M=SimpleNamespace(PALETTE=PALETTE)
F=SimpleNamespace(M=M)
@njit(cache=True,parallel=True)
def voxel_render(odds,labels,origin,pose,ray):
    h,w=ray.shape[:2]
    rgb=np.full((h,w,3),105,np.uint8);dep=np.full((h,w),np.inf,np.float32);lab=np.full((h,w),255,np.uint8)
    center=pose[:3,3]
    nx,ny,nz=odds.shape
    dims=np.array([nx,ny,nz])
    o=(center-origin)/RES
    for y in prange(h):
        for x in range(w):
            v=(pose[:3,:3]@ray[y,x])/RES
            enter=.05;leave=100.
            for k in range(3):
                if abs(v[k])<1e-8:
                    if o[k]<0 or o[k]>=dims[k]:leave=-1.
                else:
                    t1=(0-o[k])/v[k];t2=(dims[k]-o[k])/v[k]
                    enter=max(enter,min(t1,t2));leave=min(leave,max(t1,t2))
            if leave<=enter:continue
            t=enter+1e-4
            q=o+v*t
            i=int(np.floor(q[0]));j=int(np.floor(q[1]));k=int(np.floor(q[2]))
            sx=1 if v[0]>0 else -1;sy=1 if v[1]>0 else -1;sz=1 if v[2]>0 else -1
            tx=(i+(1 if sx>0 else 0)-o[0])/v[0] if abs(v[0])>1e-8 else 1e9
            ty=(j+(1 if sy>0 else 0)-o[1])/v[1] if abs(v[1])>1e-8 else 1e9
            tz=(k+(1 if sz>0 else 0)-o[2])/v[2] if abs(v[2])>1e-8 else 1e9
            dx=abs(1/v[0]) if abs(v[0])>1e-8 else 1e9
            dy=abs(1/v[1]) if abs(v[1])>1e-8 else 1e9
            dz=abs(1/v[2]) if abs(v[2])>1e-8 else 1e9
            while t<leave and 0<=i<nx and 0<=j<ny and 0<=k<nz:
                if odds[i,j,k]>0:
                    c=labels[i,j,k]
                    if c>0:
                        lab[y,x]=c;dep[y,x]=t
                        for ch in range(3):rgb[y,x,ch]=PALETTE[c,ch]
                        break
                if tx<=ty and tx<=tz:t=tx;tx+=dx;i+=sx
                elif ty<=tz:t=ty;ty+=dy;j+=sy
                else:t=tz;tz+=dz;k+=sz
    return rgb,dep,lab
@njit(cache=True,parallel=True)
def raycast(origin,sdf,weight,support,pose,rays,min_support):
    h,w=rays.shape[:2]
    rgb=np.full((h,w,3),105,np.uint8)
    dep=np.full((h,w),np.inf,np.float32);lab=np.full((h,w),255,np.uint8)
    center=pose[:3,3]
    nx,ny,nz=sdf.shape
    dims=np.array([nx,ny,nz])
    o=(center-origin)/R-.5
    for y in prange(h):
        for x in range(w):
            v=(pose[:3,:3]@rays[y,x])/R
            enter=.05;leave=100.
            for k in range(3):
                if abs(v[k])<1e-8:
                    if o[k]<0 or o[k]>=dims[k]-1:leave=-1.
                else:
                    t1=(0-o[k])/v[k];t2=(dims[k]-1-o[k])/v[k]
                    enter=max(enter,min(t1,t2));leave=min(leave,max(t1,t2))
            if leave<=enter:continue
            delta=.45/np.sqrt((v*v).sum())
            t=enter+1e-4;prev=0.;pt=0.;known=False
            while t<leave:
                q=o+v*t
                i=int(np.floor(q[0]+.5));j=int(np.floor(q[1]+.5));k=int(np.floor(q[2]+.5))
                if not(0<=i<nx and 0<=j<ny and 0<=k<nz):break
                good=weight[i,j,k]>.1 and support[i,j,k]>=min_support
                if good:
                    val=sdf[i,j,k]
                    if known and prev>=0 and val<0:
                        dep[y,x]=pt+(t-pt)*prev/max(1e-6,prev-val)
                        lab[y,x]=4
                        for c in range(3):rgb[y,x,c]=PALETTE[4,c]
                        break
                    known=True;prev=val;pt=t
                else:known=False
                t+=delta
    return rgb,dep,lab
def ground_draw(self,B,ray):
    v=ray@B[:3,:3].T
    z=(B[1,3]-self.height)/np.maximum(-v[...,1],1e-6)
    x=B[0,3]+v[...,0]*z;y=B[2,3]+v[...,2]*z
    i=np.floor((x-self.origin[0])/GR).astype(np.int64);j=np.floor((y-self.origin[1])/GR).astype(np.int64)
    good=(v[...,1]<0)&(z>.05)&(z<100)&(i>=0)&(i<GN)&(j>=0)&(j<GN)
    ii=np.clip(i,0,GN-1);jj=np.clip(j,0,GN-1)
    evidence=self.scores[:,ii,jj]
    cl=GCL[evidence.argmax(0)]
    good &= evidence.max(0)>0
    lab=np.where(good,cl,255).astype(np.uint8)
    dep=np.where(good,z,np.inf).astype(np.float32)
    rgb=np.full((*lab.shape,3),105,np.uint8);rgb[good]=M.PALETTE[lab[good]]
    return rgb,dep,lab
def merge(base,front):
    a=tuple(v.copy() for v in base);m=front[1]<a[1]
    for dst,src in zip(a,front):dst[m]=src[m]
    return a
def paint_draw(self,mask,rendered,B,ray):
    im,dep,lab=rendered
    v=ray@B[:3,:3].T
    z=(self.height-B[1,3])/np.where(abs(v[...,1])>1e-8,v[...,1],1e-8)
    x=B[0,3]+v[...,0]*z;y=B[2,3]+v[...,2]*z
    i=np.floor((x-self.origin[0])/.20).astype(np.int64);j=np.floor((y-self.origin[1])/.20).astype(np.int64)
    good=(v[...,1]<0)&(z>0)&(z<56)&(i>=0)&(i<SIZE)&(j>=0)&(j<SIZE)&(lab==1)&(abs(z-dep)<.45)
    m=good&mask[np.clip(i,0,SIZE-1),np.clip(j,0,SIZE-1)]
    im=im.copy();im[m]=[240,234,196]
    return im,m
@njit(cache=True)
def triangle(xy,z,rgb,sem,a,b,c,canvas,buf,lab):
    x0,y0=xy[a];x1,y1=xy[b];x2,y2=xy[c]
    den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
    if abs(den)<1e-6:return
    l=max(0,int(math.ceil(min(x0,x1,x2))));r=min(S-1,int(math.floor(max(x0,x1,x2))))
    u=max(0,int(math.ceil(min(y0,y1,y2))));v=min(S-1,int(math.floor(max(y0,y1,y2))))
    for y in range(u,v+1):
        for x in range(l,r+1):
            wa=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den
            wb=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den
            wc=1-wa-wb
            if min(wa,wb,wc)<-1e-5:continue
            zz=1/(wa/z[a]+wb/z[b]+wc/z[c])
            if zz>=buf[y,x]:continue
            buf[y,x]=zz;lab[y,x]=sem[a]
            for ch in range(3):canvas[y,x,ch]=min(255,max(0,(wa*rgb[a,ch]/z[a]+wb*rgb[b,ch]/z[b]+wc*rgb[c,ch]/z[c])*zz+.5))
def box(buf,inv,pos,yaw,size,color,cls):
    w,h,l=size
    corners=np.array([[x,y,z] for x in [-w/2,w/2] for y in [0,h] for z in [-l/2,l/2]],np.float32)
    co=np.cos(yaw);si=np.sin(yaw)
    rot=np.array([[co,0,si],[0,1,0],[-si,0,co]],np.float32)
    world=corners@rot.T+pos
    q=world@inv[:3,:3].T+inv[:3,3];z=-q[:,2]
    if np.min(z)<=.05:return
    f=1/np.tan(np.deg2rad(68)/2)
    xy=np.stack([(q[:,0]*f/z+1)*128-.5,(1-q[:,1]*f/z)*128-.5],-1).astype(np.float32)
    labels=np.full(8,cls,np.uint8)
    for n,face in enumerate([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]):
        rgb=np.tile(np.array(color)*[.82,.9,.72,1,.86,.95][n],(8,1)).astype(np.uint8)
        i,j,k,l=face
        triangle(xy,z.astype(np.float32),rgb,labels,i,j,k,*buf)
        triangle(xy,z.astype(np.float32),rgb,labels,i,k,l,*buf)
def actor_draw(buf,inv,pred):
    for q in pred:
        pos=np.array(q[1:4]);yaw=q[8]
        if q[0]==0:
            color=(55,140,225) if np.linalg.norm(np.array(q)[[5,7]])>.65 else (130,155,178)
            box(buf,inv,pos,yaw,(1.8,.8,3.7),color,11)
            pos[1]+=.8;box(buf,inv,pos,yaw,(1.5,.7,1.9),(95,160,220),11)
        else:
            box(buf,inv,pos,yaw,(.65,1.4,.45),(230,140,55),14)
            pos[1]+=1.4;box(buf,inv,pos,yaw,(.48,.49,.48),(235,187,130),14)
def draw(buf,inv,W,actors):
    q=tuple(x.copy() for x in buf)
    ego=W[0,:3,3].copy();ego[1]-=1.65
    box(q,inv,ego,0,(.65,1.4,.45),(60,110,220),12)
    ego[1]+=1.4;box(q,inv,ego,0,(.49,.49,.48),(235,187,130),12)
    actor_draw(q,inv,actors)
    return stylize(q)
