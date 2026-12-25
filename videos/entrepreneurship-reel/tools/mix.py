"""Soundtrack: the voice, effects and a small tabla-and-strings bed, all made here in code, no samples. Times are seconds of the recording.
mix.py -> out/mix.wav and out/mix-no-music.wav"""
import sys,os,subprocess,re;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
import numpy as np;from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from cams import T0,T1
SR=48000;DUR=T1-T0;N=int(DUR*SR);r=np.random.default_rng(11);db=lambda g:10**(g/20);FX=np.zeros((N,2));FS=np.zeros((N,2));MU=np.zeros((N,2));MS=np.zeros((N,2))
t_=lambda d:np.arange(int(d*SR))/SR;nz=lambda d:r.standard_normal(int(d*SR));norm=lambda x:x/(np.abs(x).max()+1e-9)
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def put(T,x,g,pan=0,wet=.18,bus=0,pan2=None):
    i=int(round((T-T0)*SR));x=np.asarray(x,float)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]
    if not len(x):return
    p=np.linspace(pan,pan if pan2 is None else pan2,len(x));y=x[:,None]*np.stack([np.sqrt((1-p)/2),np.sqrt((1+p)/2)],1)*1.414*db(g);a,b=((FX,FS),(MU,MS))[bus];a[i:i+len(x)]+=y;b[i:i+len(x)]+=y*wet
def modes(d,M,click=.2,lo=800,hi=5000):
    t=t_(d);x=norm(sum(a*np.sin(2*np.pi*f*t+k)*np.exp(-t*q) for k,(f,a,q) in enumerate(M)))*(1-np.exp(-t*3000));return norm(x+click*norm(bp(nz(d),lo,hi))*np.exp(-t*260))
def coin(s=1):return modes(.34,[(2950*s,1,20),(4680*s,.7,26),(7100*s,.45,34),(9200*s,.2,45)],.25,3000,9000)
def ting(f=1900,d=.9,k=6):return modes(d,[(f,1,k),(f*2.76,.35,k*2),(f*5.4,.12,k*4)],.06)
def wood(s=1):return modes(.22,[(190*s,1,30),(415*s,.55,42),(980*s,.25,75)],.35)
def tick(s=1):return modes(.07,[(1500*s,1,110),(3300*s,.5,140)],.5,1500,6000)
def thump(d=.5,a=120,b=48,k=9):t=t_(d);return np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*30))/SR)*np.exp(-t*k)
def whoosh(d,a=200,b=1500,pk=.6):
    n=int(d*SR);x=nz(d+.1);y=np.zeros(n+2048);w=np.hanning(1024);F=np.fft.rfftfreq(1024,1/SR)
    for i in range(0,n,256):q=i/n;c=a+(b-a)*(q/pk if q<pk else(1-q)/(1-pk));y[i:i+1024]+=np.fft.irfft(np.fft.rfft(x[i:i+1024]*w)*np.exp(-(np.log2(np.maximum(F,20)/c)/.75)**2))*w
    u=np.arange(n)/n;return .62*norm(y[:n]*np.where(u<pk,(u/pk)**2,np.maximum(0,(1-u)/(1-pk))**1.5))
def rattle(d,rate0,rate1):                                              # steel slats running over the drum
    x=np.zeros(int((d+.3)*SR));T=0
    while T<d:
        h=modes(.10,[(620*r.uniform(.85,1.15),1,50),(1430*r.uniform(.9,1.1),.7,60),(2700*r.uniform(.9,1.1),.4,80),(210,.6,45)],.6,700,5000)*r.uniform(.55,1);i=int(T*SR);x[i:i+len(h)]+=h;T+=1/(rate0+(rate1-rate0)*T/d)*r.uniform(.8,1.2)
    n=np.zeros(len(x));m=int(d*SR);n[:m]=norm(bp(nz(d),250,2600))[:m]*.16;return norm(x+n*np.abs(x).max())
def clang():return norm(modes(1.1,[(118,1,7),(236,.7,9),(395,.6,11),(720,.45,14),(1270,.35,18),(2210,.2,26)],.7,500,5000)+.9*np.pad(thump(.6,140,44,7),(0,int(.5*SR))))
def chalk(d):
    t=t_(d);x=norm(bp(nz(d),1800,6200))*(.55+.45*np.sin(2*np.pi*r.uniform(38,55)*t+r.uniform(0,6)))*np.sin(np.pi*np.minimum(1,t/d))**.35;k=wood(2.6)[:int(.06*SR)];x[:len(k)]+=k*.7;return norm(x)
def pour(d):                                                            # a thin stream into a small glass: the note climbs as it fills
    t=t_(d);q=t/d;c=norm(bp(nz(d),500,5200))*.45;out=np.zeros(len(t))
    for _ in range(int(d*95)):
        a=r.uniform(0,d-.05);f=(520+980*(a/d)**1.3)*r.uniform(.8,1.35);l=int(.045*SR);u=np.arange(l)/SR;i=int(a*SR);h=np.sin(2*np.pi*(f*u+f*1.5*u*u))*np.exp(-u*75)*r.uniform(.2,1);out[i:i+l]+=h[:len(out)-i]
    return norm(norm(out)+c*.6)*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.05)
def buzz(d,k=3):t=t_(d);return norm(bp(np.sign(np.sin(2*np.pi*100*t))+.4*nz(d),300,3200))*np.exp(-t*k)*(.6+.4*np.sign(np.sin(2*np.pi*23*t)))
# ---------- A
put(.70,rattle(.52,34,62),-17,0,.2);put(1.22,wood(.6),-13);put(1.22,thump(.3,100,55,14),-15);[put(1.0+.13*i,coin(.8+.05*i),-37,.5) for i in range(3)]
put(2.10,whoosh(.58,180,2600,.92),-13,-.3,.3,0,.0);[put(2.14+.022*i,tick(.7+.05*i),-25+r.uniform(-2,1),r.uniform(-.7,.7)) for i in range(22)]
put(2.66,thump(.55,150,46,8),-9);put(2.66,ting(1480,1.4,3.6),-19,0,.5);put(2.665,modes(.12,[(900,1,60),(2100,.6,80)],.5),-17)
put(3.46,whoosh(.62,220,1100,.5),-23,0,.3)
for i in range(18):put(4.66+1.25*i/18,chalk(.10+.05*(i%3)),-29,-.6+1.2*((i*5)%7)/6,.15)
for a,l in((8.30,.06),(8.60,.06),(8.80,.05)):put(a,buzz(.16,12),-27,0,.2);put(a,tick(1.6),-24)
put(9.06,modes(.16,[(2300,1,70),(3900,.7,90)],.8,2000,8000),-14,0,.45);t=t_(.7);put(9.07,np.sin(2*np.pi*np.cumsum(300*np.exp(-t*5)+40)/SR)*np.exp(-t*5),-17,0,.3)
for a in(6.42,6.80):put(a,wood(1.9),-24);put(a+.30,wood(1.1),-20)
for i in range(16):put(9.30+.018*i+r.uniform(0,.05),wood(r.uniform(2,3.4)),-27+r.uniform(-3,2),r.uniform(-.6,.6),.3)
# ---------- B, C
put(9.66,whoosh(.5,200,1400,.4),-22,0,.3)
for i in range(6):put(9.82+.095*i,ting([1175,1319,1480,1760,1976,2349][i],.7,7),-25,(-1)**i*.5,.45);put(9.82+.095*i,tick(1.2),-24,(-1)**i*.5)
for i in range(34):put(11.63+.92*i/34,coin(.86+.012*i+r.uniform(-.02,.02)),-24+r.uniform(-2,1.5),-.5+1.0*i/33,.2)
# ---------- D
for i in range(11):put(12.74+.055*i,chalk(.16),-26,-.5+.1*i,.15)
for i in range(4):put(13.72+.018*i,wood(.7+.1*i),-14-i,-.3+.2*i,.25)
put(13.76,thump(.4,110,50,10),-13);[put(13.80+.011*i,tick(.8+.03*i),-27,r.uniform(-.7,.7)) for i in range(26)];put(13.9,ting(1760,.8,6),-25,0,.4)
for a in(14.10,14.66):put(a,whoosh(.56,300,1500,.5),-25,-.8,.3,0,.8)
for i,a in enumerate((14.25,14.40,14.82,14.92)):put(a,wood(1.5+.1*i),-20,(-.5,.5)[i%2])
# ---------- E, F
for i in range(17):put(15.72+.095*i,tick(1.7-.05*i),-22,-.7+1.4*((i*7)%17)/16,.4);put(15.72+.095*i,modes(.2,[(1500-55*i,1,24)],0),-32,-.7+1.4*((i*7)%17)/16,.4)
put(18.34,buzz(.4,7),-27,0,.3);put(18.34,ting(988,1,5),-24,0,.45);put(18.96,buzz(.5,6),-23,0,.3);put(18.96,wood(.55),-14);put(18.96,ting(1175,1.2,4),-23,-.2,.5);put(19.60,buzz(.3,9),-26,.2,.3);put(19.60,ting(1480,1.2,4),-23,.2,.5)
put(19.30,wood(1.1),-21,-.1);put(19.90,wood(1.1),-22,-.1)
for i in range(4):put(17.72+.17*i,wood(1.9),-27,-.5+.1*i)
put(19.76,rattle(.60,30,60),-20,0,.2);put(20.42,wood(.6),-15)
# ---------- G, H, I
for i in range(9):put(20.95+.175*i,wood(1.7+.15*(i%2)),-25,-.6+.09*i,.2)
for i,f in enumerate((1175,1480,1760,2349)):put(22.45+.05*i,ting(f,1.1,5),-24,-.3+.2*i,.5)
for i in range(8):[put(23.72+.10*i+a,wood(1.25+.08*i),-19+2*(a>.3),-.6+.17*i,.2) for a in(.25,.50)]
for i in range(44):put(25.24+1.10*i/44,coin(.8+.25*((i*7)%5)/5),-26+r.uniform(-2,1.5),(-.55,0,.55)[i%3],.2)
# ---------- J
for i,(a,b) in enumerate(((26.62,27.12),(27.32,27.78),(27.98,28.42),(28.60,29.18))):put(a,pour(b-a),-21,-.5+.12*i,.12);put(b,ting(2600+140*i,.35,16),-30,-.5+.12*i)
# ---------- K
put(30.80,whoosh(.46,200,1700,.85),-19,0,.3);put(31.16,thump(.5,150,48,8),-10);put(31.16,ting(1480,1.3,4),-21,0,.5)
for i in range(46):put(31.42+.42*r.beta(2,2.4),wood(r.uniform(.9,2.4)) if i%3 else coin(r.uniform(.6,.9)),-24+r.uniform(-3,1.5),r.uniform(-.8,.8),.25)
for i,a in enumerate((31.86,31.98)):put(a,wood(1.2),-17,(-.6,.6)[i])
put(32.50,rattle(.30,60,95),-15,0,.2);put(32.80,clang(),-7.5,0,.35);put(32.92,rattle(.10,40,30),-26)
for i,f in enumerate((1175,1480,1760)):put(34.54+.05*i,ting(f,1.1,5),-26,-.2+.2*i,.5)
put(36.42,rattle(.40,24,40),-19,0,.2)
# ---------- the bed: 96 beats a minute, D. Plucked strings, tabla, a low drone
B=60/96;hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.5,b=.5):
    f=hz(m);p=int(SR/f);x=np.zeros(int(d*SR));e=lp(nz(p/SR+.001)[:p],5200);x[:p]=norm(e);a=np.zeros(p+2);a[0]=1;a[p]=-(1-b)*.996;a[p+1]=-b*.996;y=lfilter([1],a,x);return norm(bp(y,90,6500,1))*np.minimum(1,(d-t_(d))/.1)
def na():return modes(.28,[(392,1,14),(786,.8,18),(1180,.5,24),(1570,.25,30)],.35,1500,6000)
def tin():return modes(.45,[(392,1,8),(588,.35,14),(1180,.2,22)],.18,1200,5000)
def ge():t=t_(.55);return norm(np.sin(2*np.pi*np.cumsum(82+38*(1-np.exp(-t*9))*np.exp(-t*3)+50*np.exp(-t*70))/SR)*np.exp(-t*6.5))
def ke():return norm(bp(nz(.05),500,2600)*np.exp(-t_(.05)*90))
def drone(ms,d):t=t_(d);x=sum(np.sin(2*np.pi*hz(m)*k*(1+e)*t+r.uniform(0,6))/k**1.5 for m in ms for k in(1,2,3) for e in(-.0012,.0013));return norm(x)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.5)
CH=[(50,[62,66,69,74]),(48,[60,64,67,72]),(55,[62,67,71,74]),(50,[62,66,69,74])];AR=[0,2,1,3,2,3,1,2]
SEC=[(.70,2.10,1.),(2.70,3.6,.0),(3.6,8.3,.45),(8.3,9.7,.0),(9.75,15.3,1.),(15.3,17.7,.30),(17.7,18.9,.15),(18.96,20.5,.8),(20.5,29.2,.9),(29.2,31.1,.35),(31.16,32.5,1.15),(32.8,36.8,1.)]
lev=lambda T:next((k for a,b,k in SEC if a<=T<b),0)
G0=31.16-B*52                                                            # a bar line falls on the moment the shop bursts out
k=0;T=G0
while T<T0-B:T+=B/2;k+=1
while T<T1:
    bar=(k//8);root,ch=CH[bar%4];s=k%8;v=lev(T+.001)
    if v>0:
        g=20*np.log10(max(v,.05));put(T,pluck(ch[AR[s]],1.3),-21+g*.7+(1.5 if s==0 else 0),-.35 if s%2 else .3,.4,1)
        if s in(0,3,6) and v>.4:put(T,pluck(root-12 if root>50 else root-0,1.0,.55),-19+g*.7,0,.1,1)
        if v>=.8:
            {0:lambda:(put(T,ge(),-14,0,.08,1),put(T,na(),-23,.2,.2,1)),1:lambda:put(T,tin(),-27,.2,.25,1),2:lambda:put(T,na(),-23,.2,.2,1),3:lambda:(put(T,ge(),-18,0,.08,1),put(T+B/4,ke(),-27,-.2,.1,1)),4:lambda:put(T,na(),-22,.2,.2,1),5:lambda:put(T,ke(),-26,-.2,.1,1),6:lambda:(put(T,ge(),-15,0,.08,1),put(T+B/4,na(),-28,.2,.2,1)),7:lambda:(put(T,na(),-25,.2,.2,1),put(T+B/4,ke(),-28,-.2,.1,1))}[s]()
        elif v>=.4 and s in(0,4):put(T,ge(),-18,0,.1,1)
    if s==0 and any(lev(T+x)>0 for x in(.1,1.2)):put(T,drone([root,root+7],8*B/2+.5),-27,0,.4,1)
    T+=B/2;k+=1
# ---------- room, voice, balance
L_=int(1.1*SR);ir=np.stack([bp(r.standard_normal(L_),250,6000)*np.exp(-np.arange(L_)/SR*6.5) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));verb=lambda x:np.stack([fftconvolve(x[:,i],ir[:,i])[:N] for i in(0,1)],1)
fx=FX+verb(FS)*.9;mu=MU+verb(MS)*.9
EQ="highpass=f=85,equalizer=f=140:t=q:w=1:g=-6,equalizer=f=280:t=q:w=1:g=-4,equalizer=f=520:t=q:w=1.2:g=-1.5,equalizer=f=2700:t=q:w=.9:g=4.5,equalizer=f=4800:t=q:w=1:g=4,treble=g=4:f=8000,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=1,deesser=i=.25"
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(T0),'-i',R+'/assets/audio/voice.m4a','-af',EQ,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout;v=np.frombuffer(raw,np.float32).astype(float);v=np.pad(v,(0,max(0,N-len(v))))[:N];tl=int((35.55-T0)*SR);v[tl:]=0
act=np.sqrt(np.mean(v[np.abs(v)>.01]**2));v*=db(-17.5)/act
e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'));pres=np.clip(e/db(-26),0,1);a=np.exp(-1/(SR*.18));sm=np.maximum(lfilter([1-a],[1,-a],pres),pres*.0);sm=np.clip(sm*1.15,0,1)[:,None]
mu*=db(-3.5)*(1-.55*sm);fx*=db(.5)*(1-.60*sm)
fd=np.ones(N);fd[-480:]=np.linspace(1,0,480);V=np.stack([v,v],1);os.makedirs(R+'/out',exist_ok=True)
def save(p,x):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',p],input=x.astype(np.float32).tobytes(),check=True)
def lu(p):o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
for n,x in(('mix',V+fx+mu),('mix-no-music',V+fx)):
    x=x*fd[:,None];g=0
    for _ in range(3):
        save(R+'/out/_t.wav',x*db(g));subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/out/_t.wav','-af','aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false:latency=true,aresample=48000','-c:a','pcm_s16le',R+f'/out/{n}.wav'],check=True);l,p=lu(R+f'/out/{n}.wav');g+=-14-l
    print(n,l,'LUFS peak',p)
f=lambda x:20*np.log10(np.sqrt(np.convolve((bp(x[:,0],1000,5000))**2,np.ones(4800)/4800,'same'))+1e-6)
d=f(V)-f(fx+mu);m=pres>.6;print('voice over everything else, 1-5 kHz: median %.1f dB, worst tenth %.1f dB'%(np.median(d[m]),np.percentile(d[m],10)))
q=[(round(T0+i/SR,1)) for i in range(0,N,4800) if m[i] and d[i]<3];print('thin spots',q)
