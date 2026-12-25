"""No two words may touch. Draws every word on its own at quarter-second steps and measures the gaps; also checks the safe area."""
import sys,os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
from words import *
import cv2
GAP=12;bad=0;worst=99
for T in np.arange(T0+.02,T1,.25):
    M=[]
    for l in L:
        if not(shot(T)==l.shot and T<l.out-.15):continue
        P,r,u,f,Dd,h=basis(T,l.shot);P,r,u,f=map(np.array,(P,r,u,f));K=H/(h/Dd)
        for w,G,k,p,b in l.it:
            if T<w[3]+.26:continue
            m=np.zeros((H//2,W//2),np.uint8)
            for g in G:
                for c in g:
                    qx=(c[:,0]*k+p)*l.px+l.ox;qy=c[:,1]*k*l.px
                    if l.screen:q=np.stack([qx,l.y-qy],1)
                    else:X=l.c+np.outer(qx-l.cx,l.U)+np.outer(qy,l.V)-P;z=X@f;q=np.stack([W/2+(X@r)/z*K,H/2-(X@u)/z*K],1)
                    cv2.fillPoly(m,[np.round(q/2).astype(np.int32)],255)
            if m.any():
                ys,xs=np.where(m);bx=(xs.min()*2,ys.min()*2,xs.max()*2,ys.max()*2);M.append((w[0],m,bx))
                if (bx[0]<50 or bx[2]>1030 or bx[1]<196) :print('EDGE',round(T,2),w[0],bx)
    for i in range(len(M)):
        dt=cv2.distanceTransform(255-M[i][1],cv2.DIST_L2,5)
        for j in range(i+1,len(M)):
            d=dt[M[j][1]>0].min()*2;worst=min(worst,d)
            if d<GAP:bad+=1;print('CLOSE',round(T,2),M[i][0],M[j][0],round(float(d)))
print('closest gap',round(float(worst)),'px; pairs too close:',bad)
