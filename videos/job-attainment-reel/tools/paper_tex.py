# Tileable paper surface: R,G = fibre normal, B = tone mottling. python tools/paper_tex.py -> assets/tex/paper.png
import numpy as np
from PIL import Image
from pathlib import Path
N=1024;rng=np.random.default_rng(11)
fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.fftfreq(N)[None,:]*N;r=np.hypot(fx,fy)+1e-6
def band(lo,hi,p=1.0,seed=0):
    w=np.random.default_rng(seed).normal(size=(N,N));F=np.fft.fft2(w)
    m=(1/(1+(lo/r)**4))*np.exp(-(r/hi)**2)*r**(-p);m[0,0]=0
    x=np.fft.ifft2(F*m).real;return x/x.std()
def fibres(seed,k=40):
    out=np.zeros((N,N));g=np.random.default_rng(seed)
    for i in range(k):
        a=g.uniform(0,np.pi);u=fx*np.cos(a)+fy*np.sin(a);v=-fx*np.sin(a)+fy*np.cos(a)
        F=np.fft.fft2(np.random.default_rng(seed*97+i).normal(size=(N,N)))
        m=np.exp(-(u/14)**2-((np.abs(v)-90)/55)**2);x=np.fft.ifft2(F*m).real;x/=x.std()
        out+=np.maximum(x-1.7,0)
    return (out-out.mean())/out.std()
h=.55*fibres(3)+.5*band(30,240,.4,5)+.35*band(4,40,1,6)
nx=np.roll(h,-1,1)-np.roll(h,1,1);ny=np.roll(h,-1,0)-np.roll(h,1,0)
s=1/(3.2*max(nx.std(),ny.std()));tone=.6*band(2,24,1.2,8)+.45*band(60,300,.2,9)+.35*fibres(12,18);tone/=tone.std()
im=np.stack([.5+.5*np.clip(nx*s,-1,1),.5-.5*np.clip(ny*s,-1,1),np.clip(.5+tone*.14,0,1)],-1)
out=Path(__file__).parent.parent/'assets/tex/paper.png';Image.fromarray((im*255+.5).astype(np.uint8)).save(out,optimize=True);print(out,out.stat().st_size//1024,'KB')
