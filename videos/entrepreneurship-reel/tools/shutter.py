"""Paints the shutter the way a signwriter would: straight on to the steel. -> assets/shutter.png"""
import sys,os,math;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
from type import *
import cv2
SW,SH=2400,2265;A=np.zeros((SH,SW,4),np.uint8);A[:]=(196,220,236,255);cv=skia.Surface(A,colorType=skia.kBGRA_8888_ColorType).getCanvas()
def P(c,**k):return skia.Paint(AntiAlias=True,Color=skia.Color(*c),**k)
def flat(t,k,cx,y,px,c,sh=None,maxw=1e9,off=.055,ls=0):                  # painted lettering, with an optional signwriter's drop shade
    G,adv,b=word(t,k);px=min(px,maxw/(b[2]-b[0]));q=skia.Path();x0=cx-(b[0]+b[2])/2*px
    for g in G:
        for a in g:q.addPoly([skia.Point(float(x0+X*px),float(y-Y*px)) for X,Y in a],True)
    if sh:
        n=14
        for i in range(n,0,-1):cv.save();cv.translate(px*off*i/n,px*off*i/n);cv.drawPath(q,P(sh));cv.restore()
    cv.drawPath(q,P(c));return px
def flower(x,y,r,c1,c2,n=6,a0=0):
    for i in range(n):cv.save();cv.translate(x,y);cv.rotate(a0+360*i/n);cv.drawOval(skia.Rect.MakeXYWH(-r*.30,-r*1.05,r*.60,r*.86),P(c1));cv.drawOval(skia.Rect.MakeXYWH(-r*.11,-r*.86,r*.22,r*.52),P(c2));cv.restore()
    cv.drawCircle(x,y,r*.25,P((238,132,42)));cv.drawCircle(x,y,r*.12,P((93,22,77)))
def leaf(x,y,r,a,c=(31,107,110)):
    cv.save();cv.translate(x,y);cv.rotate(a);p=skia.Path();p.moveTo(0,0);p.quadTo(r*.42,-r*.5,0,-r);p.quadTo(-r*.42,-r*.5,0,0);cv.drawPath(p,P(c));cv.drawLine(0,-r*.1,0,-r*.8,P((236,220,196),StrokeWidth=r*.045));cv.restore()
Mg,Pl,Or,Rs=(167,36,141),(93,22,77),(238,132,42),(226,150,186)
for sx in(0,1):                                                          # truck-art flowers in the top corners
    cv.save()
    if sx:cv.translate(SW,0);cv.scale(-1,1)
    for a,l,x,y in((100,190,330,170),(60,150,330,150),(178,190,170,330),(215,150,150,330),(135,210,250,250)):leaf(x,y,l,a)
    flower(190,190,185,Mg,Rs,8);flower(420,140,84,Or,(255,214,150),6,15);flower(140,430,84,Or,(255,214,150),6,15);[cv.drawCircle(x,y,14,P(Pl)) for x,y in((540,120),(585,150),(120,550),(150,598))];cv.restore()
flat('PMYP',"X",SW/2,330,230,Mg);flat('DIGITAL YOUTH HUB','N',SW/2,610,250,Mg,maxw=1560)
flat('pmyp.gov.pk','E',SW/2-10,1090,520,Pl,Or,maxw=2080,off=.05)
def logo(f,cx,cy,h,white=False):
    v=cv2.imread(f'{D}/logos/{f}',-1);v=v if v.shape[2]==4 else np.dstack([v,np.full(v.shape[:2],255,np.uint8)])
    if white:a=255-v[...,:3].min(2).astype(float);a=np.clip(a*1.9,0,255);v=np.dstack([v[...,:3],a.astype(np.uint8)])
    ys,xs=np.where(v[...,3]>12);v=np.ascontiguousarray(v[ys.min():ys.max()+1,xs.min():xs.max()+1]);im=skia.Image.fromarray(v,colorType=skia.kBGRA_8888_ColorType,copy=True);w=h*im.width()/im.height();cv.drawImageRect(im,skia.Rect.MakeXYWH(cx-w/2,cy-h/2,w,h),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));return w
print(logo('vso-standard.png',650,1420,230),logo('pmyp.png',1690,1420,270),logo('ukid.png',650,1790,230),logo('bargad.png',1690,1790,250,True))
cv2.imwrite(R+'/assets/shutter.png',A[...,:3]);cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else '/dev/null',cv2.resize(A[...,:3],(800,755),interpolation=cv2.INTER_AREA)) if len(sys.argv)>1 else None
