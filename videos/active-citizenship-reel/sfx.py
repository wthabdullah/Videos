# python sfx.py OUT_DIR : synthesises every effect (no samples, nothing to license), cleans the voice, mixes.
import numpy as np,subprocess,wave,sys,re
SR=48000;N=int(27.7*SR);r=np.random.default_rng(11);dry=np.zeros((N,2));send=np.zeros((N,2));db=lambda x:10**(x/20)
def T(d):return np.arange(int(d*SR))/SR
def band(x,lo,hi,p=4):
    f=np.fft.rfftfreq(len(x),1/SR);y=np.fft.irfft(np.fft.rfft(x)/(1+(lo/np.maximum(f,1))**p)/(1+(f/hi)**p),len(x));return y/(np.abs(y).max()+1e-9)
def put(t,x,level,pan=0,wet=.25,pan2=None):
    i=int(t*SR);x=x[:N-i];p=np.linspace(pan,pan if pan2 is None else pan2,len(x));g=np.stack([np.sqrt((1-p)/2),np.sqrt((1+p)/2)],1)*1.414;y=x[:,None]*g*db(level);dry[i:i+len(x)]+=y;send[i:i+len(x)]+=y*wet
def norm(x):return x/(np.abs(x).max()+1e-9)
def whoosh(d,f0=260,f1=1500,f2=420,peak=.55):  # air moving past: a noise band whose pitch rises then falls
    n=int(d*SR);w=1024;h=256;x=r.standard_normal(n+w);y=np.zeros(n+w);F=np.fft.rfftfreq(w,1/SR);win=np.hanning(w)
    for i in range(0,n,h):
        q=i/n;c=f0+(f1-f0)*(q/peak)**1.6 if q<peak else f1+(f2-f1)*((q-peak)/(1-peak))**.7
        m=np.exp(-(np.log2(np.maximum(F,20)/c)/.75)**2)+.18*np.exp(-(np.log2(np.maximum(F,20)/(c*2.6))/.6)**2);y[i:i+w]+=np.fft.irfft(np.fft.rfft(x[i:i+w]*win)*m)*win
    t=np.arange(n)/n;e=np.where(t<peak,(t/peak)**2.2,np.maximum(0,1-(t-peak)/(1-peak))**1.7);return norm(y[:n]*e)
def modal(d,modes,click=.25,lo=900,hi=5000):    # struck object: a few damped resonances plus a contact click
    t=T(d);x=sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t*k) for f,a,k,p in modes);return norm(x*(1-np.exp(-t*2500))+click*band(r.standard_normal(len(t)),lo,hi)*np.exp(-t*260))
def card_tap(s=1):return modal(.22,[(165*s,1,34,0),(412*s,.55,52,1),(980*s,.28,85,2),(1720*s,.14,120,0)],.3)
def snap():return modal(.14,[(620,.7,70,0),(1480,.5,95,1),(2450,.25,130,2)],.5,1500,6500)
def sub(d=.6,a=105,b=44,k=7):
    t=T(d);return np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*24))/SR)*np.exp(-t*k)*(1-np.exp(-t*600))
def key(j=0):                                    # one keyboard press, slightly different each time
    s=1+r.uniform(-.08,.08);x=modal(.09,[(330*s,1,70,0),(1150*s,.5,110,1),(2700*s,.3,170,2)],.55,1800,6000);u=int(.045*SR);y=np.zeros(len(x)+u);y[:len(x)]+=x;y[u:]+=.22*modal(.09,[(520*s,1,110,0),(1900*s,.4,170,0)],.4);return y
def pen(d,n):
    t=T(d);x=band(r.standard_normal(len(t)),1300,4200);e=np.zeros(len(t))
    for q in np.linspace(0,d*.86,n):l=r.uniform(.8,1.1)*d/n;m=(t>=q)&(t<q+l);e[m]=np.maximum(e[m],np.sin(np.pi*(t[m]-q)/l)**.8*r.uniform(.65,1))
    return norm(x*e)
def bell(f,d=1.3,k=4.2):
    t=T(d);return (np.sin(2*np.pi*f*t)+.32*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*9))*np.exp(-t*k)*(1-np.exp(-t*500))
def riser(d):
    t=T(d);q=t/d;return norm(whoosh(d,300,2600,2600,.985)*q**1.5+.35*np.sin(2*np.pi*np.cumsum(90+150*q**2)/SR)*q**2)
def flip(t,pan=0,level=-14,d=.6):                 # whoosh across the stereo field, plastic snap as it lands
    put(t,whoosh(d),level,-.45+pan,.35,.45+pan);put(t+d*.86,snap(),level-1,.2+pan,.3);put(t+d*.88,card_tap(.9),level+1,.1+pan,.35)
# --- the score: every sound belongs to something on screen ---
put(0,whoosh(.5,300,1700,500),-13,-.4,.3,.1);put(.36,card_tap(),-10,0,.4);put(.36,sub(.5),-14,0,.1)      # card lands
put(1.62,pen(.45,4),-25,.2);put(3.42,sub(.5,120,50),-11,0,.2);put(3.42,card_tap(1.15),-13,0,.3)          # CNIC
put(4.28,whoosh(.68,220,1300,300,.6),-14,0,.35)                                                          # push in
for k in range(9):put(5.3+.62*(k+.02)/9,key(),-11+r.uniform(-1.5,1),-.25+.05*k,.2)                       # Your Name
for k in range(4):put(6.7+.52*k,modal(.05,[(1250,1,150,0)],.1),-20,-.3,.3)                               # empty cursor
put(8.0,sub(.55,95,42,6),-13,0,.25)
flip(8.2)
for a,d,n in[(8.75,.7,5),(9.85,.5,3),(10.3,.25,2),(11.2,.55,4),(11.78,.28,2),(12.5,.42,3),(12.95,.6,4)]:put(a,pen(d,n),-21,.2,.2)
for t,f in((10.2,392),(11.75,440),(12.92,523.25)):put(t,bell(f,.9,6),-26,.15,.6)                         # three answers, rising
flip(13.93,level=-13,d=.58);put(14.36,sub(.45,130,55),-10,0,.2);put(14.78,sub(.5,120,48),-9,0,.2);put(14.78,snap(),-18,0,.4)
flip(16.48,.1,-14,.57)
put(18.27,whoosh(.7,240,1900,350,.52),-13,-.7,.4,.7);put(18.9,card_tap(.85),-9,0,.4);put(18.9,sub(.4,110,50),-12)  # ملک / آپ swap
flip(19.9,0,-15,.62)
put(20.5,riser(.56),-14,0,.4)
put(21.09,sub(.9,150,40,5),-7,0,.15);put(21.09,modal(.35,[(118,1,18,0),(236,.6,26,1),(510,.35,45,0),(1130,.16,70,1)],.55,500,3800),-7,0,.6);put(21.1,band(r.standard_normal(int(.3*SR)),200,1500)*np.exp(-T(.3)*20),-14,0,.6)  # stamp
flip(21.86,0,-14,.54)
for k in range(14):put(22.42+.84*(k+.02)/14,key(),-15+r.uniform(-1.5,1),-.25+.035*k,.2)                   # Active Citizen
for t,f,l in((23.27,523.25,-32),(23.36,659.25,-32),(23.45,783.99,-31)):put(t,bell(f,1.6,3.3),l,0,.8)       # the line is filled
put(23.6,whoosh(.55,260,1300,350),-22,.3,.35,-.3);put(24.1,whoosh(.34,350,1600,700,.7),-25,-.6,.3,.5);put(24.4,card_tap(1.2),-20,.2,.3)
put(25.4,pen(.5,4),-32,.1);put(25.98,sub(.4,115,52),-17);put(25.98,bell(783.99,1.5,3.5),-27,0,.8)
# one small room for everything, so the sounds share a space
n=int(.75*SR);t=T(.75);ir=np.stack([band(r.standard_normal(n),220,4200,2)*np.exp(-t*8.5) for _ in(0,1)],1);ir[:int(.011*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
L=2**int(np.ceil(np.log2(N+n)));out=dry+np.fft.irfft(np.fft.rfft(send,L,0)*np.fft.rfft(ir,L,0),L,0)[:N]
# Voice: remove rumble and boom, bring consonants forward, quiet the gaps, even out the level. 25 ms delay matches the picture edit.
CHAIN=('highpass=f=95:p=2,highpass=f=70:p=1,equalizer=f=210:t=q:w=0.9:g=-2.5,equalizer=f=400:t=q:w=0.9:g=-5.5,equalizer=f=750:t=q:w=1.2:g=-2,'
 'equalizer=f=2600:t=q:w=0.8:g=1.5,equalizer=f=4300:t=q:w=1.0:g=0.5,treble=f=8500:g=3,'
 'agate=threshold=0.006:ratio=2.2:range=0.12:attack=4:release=180:knee=4,deesser=i=0.25:m=0.4:f=0.5,'
 'acompressor=threshold=0.06:ratio=3:attack=8:release=120:makeup=2.4:knee=5,adelay=25:all=1')
raw=subprocess.run(['ffmpeg','-v','error','-i','assets/voiceover.m4a','-af',CHAIN,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
v=np.frombuffer(raw,np.float32).reshape(-1,2)[:N].astype(float);v=np.pad(v,((0,N-len(v)),(0,0)))
# effects step back 9 dB while someone is speaking
env=np.abs(v).max(1);k=int(.03*SR);env=np.convolve(env,np.ones(k)/k,'same');talk=np.clip((20*np.log10(env+1e-6)+38)/10,0,1)
k=int(.1*SR);talk=np.convolve(talk,np.hanning(k)/np.hanning(k).sum(),'same');out*=db(-4.5)*db(-9*talk)[:,None]
d=sys.argv[1]
def save(p,x):
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
save(d+'/sfx.wav',out);save(d+'/voice.wav',v);save(d+'/pre.wav',(v+out)*.5)
# fixed gain to -14 LUFS plus a peak limiter; a dynamic normaliser would pump the effects up in the pauses
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-i',d+'/pre.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
subprocess.run(['ffmpeg','-v','error','-y','-i',d+'/pre.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.8:attack=3:release=60:level=false','-ar',str(SR),d+'/mix.wav'],check=True)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);sp=np.percentile([rms(v[i:i+4800]) for i in range(0,N-4800,4800)],80)
for t,n_ in((.3,'landing'),(3.42,'CNIC'),(5.3,'typing 1'),(6.7,'cursor'),(8.4,'flip'),(11.3,'pen'),(13.95,'flip'),(18.4,'swap'),(20.7,'riser'),(21.09,'stamp'),(22.42,'typing 2'),(23.27,'chime'),(26,'end')):
    s=slice(int(t*SR),int((t+.35)*SR));print(f'{n_:9s} {t:5.2f}s  vs normal speech {rms(out[s])-sp:6.1f} dB   vs voice at that moment {rms(out[s])-rms(v[s]):6.1f} dB')
