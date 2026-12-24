"""Soundtrack of the Job Attainment reel: voice, paper sounds and a quiet beat built from the same paper sounds.
python3 tools/mix.py            -> assets/audio/mix.wav (everything) and assets/audio/mix-no-beat.wav (voice and effects only)
All cue times are in voice-recording seconds; the film starts OFF seconds into the recording.
Everything is synthesised here except the CC0 samples in assets/sfx (see credits.txt)."""
import os,re,subprocess,sys,tempfile,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SR=48000;OFF=.2;DUR=35.6;N=int(DUR*SR);r=np.random.default_rng(20);db=lambda g:10**(g/20)
dry=np.zeros((N,2));send=np.zeros((N,2));bdry=np.zeros((N,2));bsend=np.zeros((N,2))
def T(d):return np.arange(int(d*SR))/SR
def band(x,lo,hi,p=4):
    f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(np.fft.rfft(x)/(1+(lo/np.maximum(f,1))**p)/(1+(f/hi)**p),len(x))
def norm(x):return x/(np.abs(x).max()+1e-9)
def noise(n):return r.standard_normal(int(n))
def put(t,x,level,pan=0,wet=.2,pan2=None,bus=0):
    i=int(round((t-OFF)*SR));x=np.asarray(x,float)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]
    if not len(x):return
    p=np.linspace(pan,pan if pan2 is None else pan2,len(x));g=np.stack([np.sqrt((1-p)/2),np.sqrt((1+p)/2)],1)*1.414;y=x[:,None]*g*db(level);d,s=((dry,send),(bdry,bsend))[bus];d[i:i+len(x)]+=y;s[i:i+len(x)]+=y*wet
def load(name,a=0,l=None):
    c=['ffmpeg','-v','error','-ss',str(a),'-i',f'{ROOT}/assets/sfx/{name}.mp3']+(['-t',str(l)] if l else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'];x=np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).astype(float)
    n=len(x);f=min(int(.03*SR),n//3);x=x.copy();x[:96]*=np.linspace(0,1,96);x[-f:]*=np.linspace(1,0,f);return norm(x)
# ---------- paper
def modal(d,modes,click=.25,lo=700,hi=4200):
    t=T(d);x=sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t*k) for f,a,k,p in modes);return norm(norm(x)*(1-np.exp(-t*2500))+click*norm(band(noise(len(t)),lo,hi))*np.exp(-t*240))
def flick(l=.05,lo=900,hi=5200,k=60):
    t=T(l);return norm(band(noise(len(t)),lo,hi)*(1-np.exp(-t/.0012))*np.exp(-t*k))
def tap(s=1):return modal(.18,[(170*s,1,38,0),(430*s,.5,58,1),(990*s,.25,90,2)],.34)
def crackle(d,n=60,lo=600,hi=5200,k=3.2):                               # a sheet being crushed or opened: a rain of tiny snaps
    L=int(d*SR);x=np.zeros(L+800)
    for q in r.beta(1.2,1.8,n)*L*.96:
        q=int(q);m=int(r.uniform(90,620));x[q:q+m]+=noise(m)*np.exp(-np.arange(m)/(m*.24))*r.uniform(.2,1)**1.6
    x=band(x[:L],lo,hi);return norm(x*np.exp(-np.arange(L)/L*k*.6))
def slap(b=1):
    t=T(.2);return norm(.9*norm(band(noise(len(t)),420,3600))*np.exp(-t*46)+.7*np.sin(2*np.pi*(150*b)*t*(1+.5*np.exp(-t*60)))*np.exp(-t*30)+.35*np.sin(2*np.pi*395*b*t)*np.exp(-t*52))
def sub(d=.5,a=105,b=46,k=8):
    t=T(d);return np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*26))/SR)*np.exp(-t*k)*(1-np.exp(-t*700))
def crease(d=.18):                                                      # thumbnail along a fold, ends in a small press
    t=T(d);q=t/d;g=.55+.45*np.sign(np.sin(2*np.pi*np.cumsum(70+70*q)/SR));x=norm(band(noise(len(t)),900,4200))*np.sin(np.pi*q**.8)**.7*np.convolve(g,np.ones(60)/60,'same');e=np.zeros(len(t)+int(.1*SR));e[:len(t)]+=x*.75;p=tap(1.25)[:int(.1*SR)];e[len(t)-int(.012*SR):len(t)-int(.012*SR)+len(p)]+=p*.8;return norm(e)
def swoosh(d,peak=.6,lo=160,hi=1500,f=900):                             # moving air, kept low so it never hisses
    n=int(d*SR);w=1024;h=256;x=noise(n+w);y=np.zeros(n+w);F=np.fft.rfftfreq(w,1/SR);win=np.hanning(w)
    for i in range(0,n,h):
        q=i/n;c=lo+(hi-lo)*((q/peak)**1.5 if q<peak else ((1-q)/(1-peak))**.8);y[i:i+w]+=np.fft.irfft(np.fft.rfft(x[i:i+w]*win)*np.exp(-(np.log2(np.maximum(F,20)/c)/.8)**2))*win
    u=np.arange(n)/n;return norm(y[:n]*np.where(u<peak,(u/peak)**2.1,np.maximum(0,(1-u)/(1-peak))**1.6))
def glass(s=1):return modal(.24,[(236*s,1,34,0),(640*s,.6,48,1),(1390*s,.32,70,2),(2300*s,.12,120,0)],.42,900,4200)
def strokes(d,n,lo=700,hi=3000):
    t=T(d);x=norm(band(noise(len(t)),lo,hi,3));e=np.zeros(len(t))
    for i in range(n):
        a,l=i*d/n,d/n*1.02;m=(t>=a)&(t<a+l);e[m]=np.maximum(e[m],np.sin(np.pi*(t[m]-a)/l)**.7*r.uniform(.72,1))
    return norm(x*e)
def ratchet(t,n,dt,level,pan=0,s=1,spread=.3):
    for i in range(n):put(t+i*dt,flick(.035,1100,4800,95),level+r.uniform(-1.5,1.2),pan+spread*(i/max(1,n-1)-.5),.15)
def word(t,level=-29,pan=0):put(t-.005,tap(r.uniform(1.15,1.5)),level,pan,.25)
def turn(t0,t1,level=-20,a=-.5,b=.5):put(t0,swoosh(t1-t0+.16,.72,170,1250),level,a,.3,b);put(t0+.02,load('slide_470189'),level-1,a,.2,b);put(t1-.02,tap(.72),level+1,b*.3,.35);put(t1-.02,sub(.25,90,55,16),level+2)
def roll(t0,t1,level=-20,a=-.5,b=.5):                                   # a sheet rolling out across the frame: low air, a soft rattle, then it is gone
    d=t1-t0;t=T(d);q=t/d;put(t0,swoosh(d+.1,.58,150,1000),level,a,.3,b)
    m=.6+.4*np.sin(2*np.pi*np.cumsum(30+14*q)/SR);put(t0,norm(band(noise(len(t)),380,2400,2)*np.sin(np.pi*q)**.9*m),level-6,a,.2,b)
    put(t0+.03,crackle(d*.9,30,500,3200,.5),level-8,a,.2,b);put(t1-.05,tap(.72),level+.5,b*.6,.35);put(t1-.05,sub(.25,90,55,16),level+2)
# ---------- hook: planes against the glass
for i,(h,p,go) in enumerate([(.327,-.2,.78),(.627,.45,1.04),(.827,-.5,1.22),(.994,.1,1.44),(1.16,.55,1.62),(1.377,-.25,1.84)]):
    s=1+.09*((i*7)%5-2);put(h-.16,swoosh(.2,.8,260,1500),-24,p*.4,.2,p);put(h,glass(s),-11.5 if i else -8,p,.32);put(h,sub(.32,120,52,13),-9 if i else -6,p*.4,.1);put(h+.004,crackle(.16,46),-18 if i else -15,p,.25);put(h+.02,load('thud_879272',0,.3),-16,p*.5,.1);put(go,load('slide_470189'),-27,p,.3)
for h,p in((.5,-.8),(.74,.8),(1.12,-.8),(1.36,.8)):put(h-.12,swoosh(.3,.5,240,1300),-26,p*.4,.3,p)
for i in range(7):put(1.68+i*.018,flick(.03,1200,4600,110),-29,.4-.12*i,.2)
word(2.1,-26);word(2.42,-26,-.1);word(2.58,-26,-.2)
ratchet(2.94,4,.03,-30)
put(2.72,swoosh(.44,.86,200,1100),-22,-.3,.3,0);put(3.12,glass(.8),-10,0,.5);put(3.12,sub(.4,100,48,10),-10,0,.1);put(3.13,crackle(.2,40),-15,0,.35)
put(3.36,crackle(.5,120,500,4600,1.4),-17,-.1,.3,.1);put(3.4,load('cloth_718668',1.2,.5),-20,0,.3)
# ---------- the turn
for t,p in((3.44,.5),(3.78,.3),(3.97,0),(4.13,-.2),(4.52,-.3),(4.62,-.5)):word(t,-31,p)
ratchet(4.22,6,.03,-30,.3)
for i in range(4):put(4.28+i*.085,load('marker_850820',(.42,1.5,5.2,7.4)[i],.09),-22,(-.4,-.4,.35,.35)[i],.2);put(4.32+i*.085,tap(1.6+.08*i),-26,(-.4,-.4,.35,.35)[i],.2)
for i in range(4):put(5.05+i*.036,flick(.05,800,4200,55),-18+i,.5-.3*i,.25)
put(5.2,slap(.85),-9.5,0,.4);put(5.2,sub(.6,130,44,6.5),-5,0,.1);put(5.2,load('thud_405705',0,.6),-13);put(5.2,load('stamp_683031',.15,.45),-15)
ratchet(5.9,5,.03,-24,-.2);turn(5.98,6.32,-21,.6,-.4);put(6.26,strokes(.5,2,300,1500),-29,-.3,.2,.3)
for t,p in((6.33,.5),(6.5,.3),(6.64,.1)):word(t,-31,p)
for i in range(22):put(6.86+i*.031,tap(1.9+.02*i),-33+r.uniform(-1,1),-.2+.4*((i//5)%2),.15)     # the dashed line being set down
ratchet(7.27,6,.035,-29,-.3);ratchet(7.58,8,.03,-29,-.3)
put(7.6,flick(.12,500,3000,20),-22,.3,.2);put(7.66,crease(.17),-20,.3,.25);put(7.76,flick(.12,500,3000,20),-22,-.3,.2);put(7.83,crease(.17),-21,-.3,.25)
ratchet(8.19,6,.02,-30)
# ---------- VSO
put(8.24,swoosh(.46,.55,170,1300),-20,-.4,.3,.3);put(8.3,crackle(.24,26,500,3400),-27,0,.3)
for t,p in((8.46,.3),(8.63,.1),(8.78,-.1)):word(t,-30,p)
put(9.11,swoosh(.31,.92,220,1300),-18);put(9.409,slap(.8),-9,0,.4);put(9.409,sub(.5,120,46,7),-7,0,.1);put(9.409,load('stamp_683031',.15,.45),-13,0,.2);put(9.42,crackle(.1,20),-22)
for t,p in((9.83,.3),(9.95,0),(10.16,-.3)):word(t,-30,p)
roll(10.36,10.7,-19,-.6,.6);word(10.86,-29,.4)
for i in range(3):put(11.16+i*.05,tap(.75+.12*i),-14+i*.5,-.35+.35*i,.3);put(11.16+i*.05,sub(.22,110,60,17),-15)
ratchet(11.37,10,.032,-26,-.1,spread=.9)
for t,p in((11.73,.4),(11.84,.2),(12.02,-.1)):word(t,-30,p)
roll(12.0,12.3,-20,.6,-.6)
for t,p in((12.38,.5),(12.52,.3),(12.76,.1)):word(t,-31,p)
cr=strokes(.66,11);put(12.76,cr*np.linspace(1,.5,len(cr)),-22.5,-.55,.15,.55);put(12.78,load('marker_850820',5.0,.64),-28,-.5,.1,.5)
word(13.38,-30,.4);word(13.8,-30,.1)
# ---------- job portals
roll(13.86,14.2,-19,0,0)
for i,t in enumerate((14.31,14.49)):put(t-.06,load('slide_470189'),-23+i,.6,.2,-.6);put(t,tap(1.1),-27,-.2+.4*i,.2)
put(14.2,swoosh(.5,.62,200,1150),-23,.5,.2,-.2);put(14.68,slap(1.15),-17,0,.3);put(14.66,load('marker_850820',.42,.1),-19,.2,.2);put(14.7,tap(1.8),-20,.25,.3)
for t,p in((14.34,.5),(14.49,.3),(14.68,.1),(15.16,.2),(15.47,-.1),(15.82,-.4)):word(t,-32,p)
ratchet(14.95,3,.024,-30,.4)
for i,t in enumerate((14.99,15.2,15.5)):put(t+.05,tap(1+.16*i),-16,-.1+.1*i,.3);put(t+.05,flick(.05,700,3200,50),-24,0,.2);put(t+.14,tap(1.2+.16*i),-27,0,.3)
# ---------- a CV for each job, the letter, the envelope
roll(15.94,16.28,-19,0,0);put(16.2,flick(.1,400,2200,22),-25,0,.25)
for t in(16.525,16.825):put(t,flick(.16,450,2800,16),-22,0,.2);put(t+.15,slap(1.2),-14.5,0,.3);put(t+.15,tap(1.1),-18,0,.3)
for t,p in((16.36,.5),(16.71,.1),(16.8,-.1),(17.09,-.4),(17.57,.1)):word(t,-32,p)
ratchet(17.26,2,.03,-29,.4);ratchet(17.71,11,.028,-31,-.2,spread=.5)
put(17.62,load('slide_470189'),-19,0,.2,.4);put(17.9,tap(1),-23,.3,.3);put(18.1,swoosh(.24,.7,200,1100),-23);put(18.16,crease(.14),-20,0,.25);put(18.33,tap(.9),-22,0,.3)
for i in range(4):put(18.42+i*.052,flick(.07,600,3400,34),-19.5+i*.7,(-.4,.4,0,0)[i],.25);put(18.52+i*.052,tap(1.05+.1*i),-23,(-.3,.3,0,0)[i],.25)
put(18.62,swoosh(.34,.6,170,1200),-21,0,.3)
# ---------- STAR
ratchet(18.95,9,.03,-29,-.2,spread=.9);word(19.31,-30,.4);word(19.45,-30,.1)
for i,t in enumerate((19.74,19.88,20.02,20.16)):put(t,flick(.09,500,3000,26),-17,(0,.45,0,-.45)[i],.3);put(t+.09,slap(1.05+.1*i),-17.5,(0,.45,0,-.45)[i],.35)
for i in range(4):put(21.0+i*.03,flick(.09,500,3000,26),-20,(-.4,0,.4,0)[i],.25);put(21.14+i*.03,tap(1+.08*i),-22,(-.4,0,.4,0)[i],.3)
# ---------- the team and the tag
put(21.1,swoosh(.4,.62,170,1250),-20,.5,.3,-.3);put(21.2,swoosh(.34,.45,260,1300),-22);put(21.6,tap(.7),-22,0,.3)
word(21.4,-31,.5);word(21.48,-31,.3);word(21.77,-31,.1)
for i in range(8):put(22.21+i*.034,flick(.05,650,3600,48),-18+.5*(i%2)-.5*i,(-1)**i*(.12+.09*i),.25)
put(22.5,tap(.8),-22,-.5,.3);put(22.54,tap(.9),-22,.5,.3)
ratchet(22.25,9,.045,-30,-.1,spread=.9);ratchet(22.78,7,.042,-29,-.1,spread=.9)
put(22.86,crackle(.22,22,500,3000),-26,-.5,.3,.5);ratchet(23.44,4,.03,-30)
put(23.5,crackle(.24,26,500,3200),-24,0,.3);put(23.6,swoosh(.44,.5,200,1350),-20,0,.3);put(23.76,load('slide_470189'),-23);put(24.04,tap(.8),-19,0,.35)
word(24.18,-30,.5);ratchet(24.44,12,.03,-30,-.1,spread=.9);ratchet(24.9,8,.034,-29,-.1,spread=.7);word(25.26,-29,-.5)
put(24.38,flick(.12,450,2000,20),-27.5,0,.25);put(24.54,slap(.95),-21,0,.35);put(24.84,flick(.12,450,2600,20),-19,0,.25);put(24.97,slap(1.1),-15,0,.35)
# ---------- the fold done properly
put(25.48,swoosh(.42,.6,170,1250),-20,-.6,.3,.4)
for t,p in((25.98,.4),(26.3,.1),(26.44,-.3),(26.95,.5),(27.44,.5)):word(t,-31,p)
ratchet(25.7,3,.026,-29,.4)
for i,(t,p) in enumerate(((25.86,.35),(26.0,-.35),(26.34,.35),(26.48,-.35))):put(t,flick(.14,450,2600,18),-21,p,.2);put(t+.08,crease(.16),-15-.4*(i%2)-1.6*(i==0),p,.28)
for i in range(5):put(26.68+i*.04,tap(.8+.09*i),-17,-.4+.2*i,.3)
put(26.68,sub(.4,115,50,9),-10)
put(27.12,flick(.2,400,2400,14),-19,0,.2);put(27.22,crease(.2),-13,0,.3);put(27.5,crease(.18),-15,0,.3)
put(27.88,tap(.7),-15,0,.35);put(27.88,sub(.4,120,52,9),-11)
for t,p in((28.16,.4),(28.45,.1),(28.73,-.2)):word(t,-30,p)
put(27.75,swoosh(.95,.5,170,700),-27,-.4,.3,.4)
put(28.74,swoosh(.74,.74,200,1300),-14.5,-.35,.35,.75);put(29.1,load('cloth_718668',2.5,.5),-21,0,.3,.8);put(29.08,swoosh(.36,.6,160,1000),-21)
# ---------- the card
word(29.46,-28,.5);word(29.63,-28,.1);word(30.0,-28,-.3)
for i in range(4):put(30.06+i*.036,flick(.05,800,3800,55),-21+i,.5-.3*i,.25)
put(30.24,slap(.85),-11.5,0,.4);put(30.24,sub(.55,130,45,7),-7,0,.1);put(30.24,load('stamp_683031',.15,.45),-16)
ratchet(30.36,4,.02,-31,-.5);ratchet(30.95,7,.02,-30,-.2);ratchet(31.33,5,.02,-30,.1);ratchet(31.55,3,.02,-30,.4)
put(31.2,load('slide_470189'),-23,0,.2);put(31.5,tap(.9),-23,0,.3)
for i,t in enumerate((31.8,31.96,32.1)):ratchet(t,5,.012,-30,-.3+.2*i,spread=.2)
ratchet(32.3,8,.012,-32,-.2)
put(32.02,swoosh(1.0,.62,200,1300),-20,-.8,.3,.4)
for i in range(16):put(32.3+i*.088,flick(.06,400,2200,40),-30-.35*i,.0,.2)
for i in range(3):put(33.27+(0,.285,.571)[i],tap(.95+.1*i),-15-4*i,-.4,.3)
put(33.82,crackle(.18,16,500,3000),-26)
# ---------- the beat: cardboard thump, paper slap, page flicks, a soft wooden mallet. At 100.5 beats a minute the spoken key words fall on it
BPM=100.5;b=60/BPM;T0=5.203
def mallet(f,k=5.5,a=1):
    t=T(1.3);return a*(np.sin(2*np.pi*f*t)*np.exp(-t*k)+.22*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*k*4)+.05*np.sin(2*np.pi*9.1*f*t)*np.exp(-t*k*9))*(1-np.exp(-t*900))
def bass(f,l):
    t=T(l);return np.tanh(1.3*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*(1-np.exp(-t*160))*np.minimum(1,np.maximum(0,(l-t)/.05))*np.exp(-t*1.4)
def pad(fs,l):
    t=T(l);x=sum(np.sin(2*np.pi*f*(1+d)*t+r.uniform(0,6)) for f in fs for d in(-.0016,.0017));return norm(x)*np.minimum(1,t/.35)*np.minimum(1,(l-t)/.35)
hz=lambda m:440*2**((m-69)/12)
CH={'Dm':(38,[62,65,69,74]),'Bb':(34,[62,65,70,74]),'F':(41,[60,65,69,72]),'C':(36,[60,64,67,72])}
SEQ=['Dm','Bb','F','C','Dm','Bb','F','C','Dm','Bb','F','C']
REST=((8.25,9.35),(10.3,11.1),(18.5,19.8),(21.0,22.18),(25.5,26.65),(28.8,29.35))                     # drums and bass hold their breath
on=lambda t:not any(a<t<z for a,z in REST)
kickS=norm(sub(.26,118,50,15)+.12*np.pad(tap(.6),(0,max(0,int(.26*SR)-len(tap(.6)))))[:int(.26*SR)]);PAT=[0,2,1,3,2,1,2,3]
for i,c in enumerate(SEQ):
    root,ch=CH[c];t0=T0+i*4*b;full=t0>29
    put(t0,pad([hz(m-12) for m in ch[:3]],4*b+.3),-27+(2 if full else 0),0,.5,bus=1)
    for q,l in((0,.9),(1.5,.45),(2.5,.45),(3,.8)):
        t=t0+q*b
        if on(t):put(t,bass(hz(root),l*b),-15.5 if q in(0,3) else -18,0,.05,bus=1)
    for k in range(8):
        t=t0+k*b/2+r.uniform(-.004,.004)
        if on(t):
            if k in(0,4) or(k==7 and i%2):put(t,kickS,-11 if k<7 else -16,0,.05,bus=1)
            if k in(2,6):put(t,slap(1.25),-19.5,.05,.4,bus=1)
            put(t,flick(.03,2200,6200,130),-33+(3 if k%2 else 0)+r.uniform(-1,1),.25*(-1)**k,.2,bus=1)
            if full and k%2==0:put(t+b/4,flick(.025,2600,6200,150),-37,-.25*(-1)**k,.2,bus=1)
        if not 28.8<t<29.05:put(t,mallet(hz(ch[PAT[k]]),6),-23.5+(3 if full else 0)+(1.5 if k in(0,3,6) else 0)+r.uniform(-1,1),.3*np.sin(k*1.3),.6,bus=1)
for k,m in((3,50),(2,57),(1,62)):put(T0-k*b,mallet(hz(m),4.5),-22,0,.6,bus=1)                      # three notes leading in
for t,m in((19.74,65),(19.88,69),(20.02,72),(20.16,77)):put(t+.09,mallet(hz(m),4.5),-15.5,0,.6,bus=1)     # S T A R
t=T(1.75);dr=(np.sin(2*np.pi*73.4*t)+.5*np.sin(2*np.pi*110.2*t)+.3*np.sin(2*np.pi*77.8*t))*(t/1.75)**1.4;dr[-600:]*=np.linspace(1,0,600);put(.21,norm(dr),-19,0,.1,bus=1)
END=T0+12*4*b
for j,m in enumerate((53,60,65,69,72,77)):put(END+j*.022,mallet(hz(m),2.4),-15.5,(-.4,.4,-.2,.2,-.1,.1)[j],.8,bus=1)
put(END,pad([hz(53),hz(60),hz(65)],1.9),-25,0,.5,bus=1);put(END,bass(hz(29+12),1.1),-13,bus=1);put(END,kickS,-11,bus=1)
# ---------- one small room for everything
n=int(.7*SR);tt=T(.7);ir=np.stack([band(noise(n),240,3800,2)*np.exp(-tt*9) for _ in(0,1)],1);ir[:int(.010*SR)]=0;ir/=np.sqrt((ir**2).sum(0));L=2**int(np.ceil(np.log2(N+n)));room=lambda d,s:d+np.fft.irfft(np.fft.rfft(s,L,0)*np.fft.rfft(ir,L,0),L,0)[:N]
fx,bt=room(dry,send),room(bdry,bsend)
# ---------- voice: less boom, steady level, consonants clear but never sharp
def hann(x,sec):
    k=max(3,int(sec*SR));h=np.hanning(k);h/=h.sum();n=2**int(np.ceil(np.log2(len(x)+k)));y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(h,n),n);return y[k//2:k//2+len(x)]
lev=lambda x,sec:10*np.log10(np.maximum(hann(x*x,sec),1e-12))                  # smoothed level in dB
EQ='highpass=f=85:p=2,equalizer=f=190:t=q:w=0.9:g=-1.5,equalizer=f=430:t=q:w=0.8:g=-5,equalizer=f=780:t=q:w=1.1:g=-1,equalizer=f=3300:t=q:w=0.9:g=1.5,treble=f=7500:g=3'
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(OFF),'-i',f'{ROOT}/assets/audio/voice.m4a','-af',EQ,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
v=np.frombuffer(raw,np.float32).astype(float)[:N];v=np.pad(v,(0,N-len(v)))
loud=np.percentile(lev(v,.05),88);v*=db(-20-loud)                                   # loud speech now sits at -20 dB
def level(x,thr,ratio,det,smooth):g=-(1-1/ratio)*np.maximum(0,lev(x,det)-thr);return x*db(hann(g,smooth))
v=level(v,-27,2.6,.03,.05)                                                           # phrase to phrase, zero-latency smoothing so nothing overshoots
def split(x,f):F=np.fft.rfftfreq(len(x),1/SR);H=1/(1+(F/f)**8);lo=np.fft.irfft(np.fft.rfft(x)*H,len(x));return lo,x-lo
lo,hi=split(v,4300);top=np.percentile(lev(v,.05),88);v=lo+level(hi,top-13,5,.008,.006)      # de-esser: only the hiss band, only when it sticks out
def limit(x,c):
    k=int(.004*SR);p=np.abs(x);m=np.max(np.stack([np.roll(p,j) for j in range(-k,k+1,8)]),0);return x*hann(np.minimum(1,c/np.maximum(m,1e-9)),.006)
v=limit(v,db(top+9.5));v=np.stack([v,v],1)
tmp=tempfile.mkdtemp()
def save(p,x):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=x.astype(np.float32).tobytes(),check=True)
def lufs(x):
    save(tmp+'/l.wav',x);o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',tmp+'/l.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
vi=lufs(v)[0];v*=db(-17-vi)
env=np.abs(v).max(1);k=int(.03*SR);env=np.convolve(env,np.ones(k)/k,'same');talk=np.clip((20*np.log10(env+1e-6)+42)/12,0,1);k=int(.12*SR);h=np.hanning(k);talk=np.convolve(talk,h/h.sum(),'same')
FX=float(os.environ.get('FX','-3'));fx*=(db(FX)*db(-6.5*talk))[:,None]
s=slice(int(5.3*SR),int(28.5*SR));bi=lufs(bt[s])[0];bt*=db(-17-float(os.environ.get('BED','16.5'))-bi)*db(-2.5*talk+1.5*(1-talk))[:,None]
def master(x,p):
    i=lufs(x)[0];save(tmp+'/p.wav',x*db(-14+float(os.environ.get('PUSH','0.1'))-i));subprocess.run(['ffmpeg','-v','error','-y','-i',tmp+'/p.wav','-af','aresample=192000,alimiter=limit=0.80:attack=3:release=50:level=false:latency=true,aresample=48000','-c:a','pcm_s16le','-ar',str(SR),p],check=True)
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-'],capture_output=True,check=True).stdout;y=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float);print(os.path.basename(p),'%.1f LUFS, true peak %.1f dBTP, %.2f s'%(*lufs(y),len(y)/SR))
A=f'{ROOT}/assets/audio';master(v+fx+bt,A+'/mix.wav');master(v+fx,A+'/mix-no-beat.wav')
if len(sys.argv)>1:save(sys.argv[1]+'/voice.wav',v);save(sys.argv[1]+'/fx.wav',fx);save(sys.argv[1]+'/beat.wav',bt)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);sp=np.percentile([rms(v[i:i+4800]) for i in range(0,N-4800,4800)],80);print('speech level %.1f dB'%sp)
print('effect  over speech level | over voice at that moment')
for q,nm in((.33,'hit 1'),(.82,'hit 3'),(1.44,'hit 6'),(3.12,'last plane'),(4.28,'ticks'),(5.2,'the method'),(7.7,'corner'),(9.4,'VSO'),(11.16,'JOB'),(12.96,'crayon'),(14.68,'portal'),(15.04,'listing'),(16.67,'CV flap'),(18.45,'envelope'),(19.83,'STAR'),(22.25,'team'),(24.95,'CV opens'),(26.0,'fold'),(27.3,'fold body'),(29.1,'launch'),(30.24,'strip'),(33.27,'JOB'),(34.8,'end')):
    i=int((q-OFF)*SR);j=slice(i,i+int(.25*SR));print('  %-11s %5.2f  fx %6.1f  beat %6.1f | fx %6.1f'%(nm,q,rms(fx[j])-sp,rms(bt[j])-sp,rms(fx[j])-rms(v[j])))
