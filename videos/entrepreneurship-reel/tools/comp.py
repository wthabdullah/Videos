"""Finishes frames: comp.py DIR3D still out.png frame...   |   comp.py DIR3D film out.mp4 [from to]"""
import sys,os,subprocess;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
import numpy as np,cv2,skia;from words import *
d,mode,out=sys.argv[1:4];cv2.setNumThreads(1);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.30*np.clip((((xx-W/2)/(W*.78))**2+((yy-H/2)/(H*.72))**2)-.30,0,1))[...,None];rg=np.random.default_rng(1);GR=[rg.normal(0,1.6,(H,W,1)).astype(np.float32) for _ in range(6)]
_v=cv2.imread(f'{D}/logos/vso-onblack.png',-1);_v=np.ascontiguousarray(np.dstack([_v[...,:3],np.where(_v[...,3]>250,np.clip(_v[...,:3].max(2).astype(int)*255//140,0,255),0)]).astype(np.uint8))   # the file has a black panel baked in: only the mark is kept
VSO=skia.Image.fromarray(_v,colorType=skia.kBGRA_8888_ColorType,copy=True)
def logo(cv,T):                                                         # VSO on the shop front, lit with the sign
    t=T-18.34
    if shot(T)!='F' or t<0:return
    P0,N=FAS;P,r,u,f,Dd,h=basis(T,'F');P,r,u,f=map(np.array,(P,r,u,f));K=H/(h/Dd);w,hh=560,560*VSO.height()/VSO.width();x0,y0=540-w/2,235
    q=[unproj(a,b,19.8,'F',P0,N) for a,b in((x0,y0),(x0+w,y0),(x0+w,y0+hh),(x0,y0+hh))];dst=[]
    for X in q:v=X-P;z=v@f;dst.append(skia.Point(float(W/2+(v@r)/z*K),float(H/2-(v@u)/z*K)))
    m=skia.Matrix();iw,ih=VSO.width(),VSO.height();m.setPolyToPoly([skia.Point(0,0),skia.Point(iw,0),skia.Point(iw,ih),skia.Point(0,ih)],dst);a=1. if t>.14 else(.7 if t<.05 else .25);cv.save();cv.concat(m)
    g=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus,Alphaf=.35*a);g.setImageFilter(skia.ImageFilters.Blur(40,40));o=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear);cv.drawImage(VSO,0,0,o,g);cv.drawImage(VSO,0,0,o,skia.Paint(AntiAlias=True,Alphaf=a));cv.restore()
def frame(i,path=None):
    T=T0+i/FPS;im=cv2.imread(path or f'{d}/{i:04d}.png').astype(np.float32);s=shot(T)
    if im.shape[0]!=H:im=np.clip(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4),0,255)
    l=im/255;sm=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA);lu=sm.max(2,keepdims=True);b=sm*np.clip((lu-.80)/.2,0,1);g=cv2.GaussianBlur(b,(0,0),4)*.55+cv2.GaussianBlur(b,(0,0),15)*.75+cv2.GaussianBlur(b,(0,0),42)*.6;g*=np.float32([.55,.8,1.05]);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
    l=1-(1-l)*(1-np.clip(g*.55,0,.9));l=l*VG;im=np.clip(l*255,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    cv=skia.Surface(A,colorType=skia.kBGRA_8888_ColorType).getCanvas();logo(cv,T)
    for L_ in L:L_.draw(cv,T,light)
    cv.flush() if hasattr(cv,'flush') else None;return np.clip(A[...,:3].astype(np.float32)+GR[i%6],0,255).astype(np.uint8)
if __name__=='__main__':
    if mode=='still':
        for a in sys.argv[4:]:cv2.imwrite(f'{out}/{int(a):04d}.png',frame(int(a)))
    else:
        a,b=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>4 else(0,NF);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait()
