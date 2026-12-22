# Synthesises every effect (no samples, nothing to license) and mixes it under the voiceover.
import numpy as np,subprocess,wave,sys
SR=48000;N=int(27.7*SR);r=np.random.default_rng(4);out=np.zeros((N,2))
def noise(d):return r.standard_normal(int(d*SR))
def band(x,lo,hi):
    f=np.fft.rfftfreq(len(x),1/SR);X=np.fft.rfft(x);X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);y=np.fft.irfft(X,len(x));return y/(np.abs(y).max()+1e-9)
def T(d):return np.arange(int(d*SR))/SR
def put(t,x,db,pan=0):
    db+=0 if db>-6 else 9 if -23<db<=-17 else 5   # scratches need more lift than hits
    i=int(t*SR);x=x[:N-i]*10**(db/20);out[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.414;out[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.414
def whoosh(d,lo=250,hi=2600):
    t=T(d);e=np.sin(np.pi*(t/d)**.75)**2.2;a=band(noise(d),lo,hi*.45);b=band(noise(d),lo*2,hi*1.6);m=np.sin(np.pi*t/d);return e*(a*(1-m*.6)+b*m*.6)*.9
def tap(f=190,d=.16,snap=.6):   # plastic card meeting a table
    t=T(d);return .8*np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*60))/6))*np.exp(-t*38)+snap*band(noise(d),1400,6500)*np.exp(-t*140)
def flip():                      # flexed plastic: quick air, then a snap
    x=np.zeros(int(.6*SR));w=whoosh(.42);x[:len(w)]+=w*.75;k=tap(320,.12,.95);i=int(.3*SR);x[i:i+len(k)]+=k*.8;return x
def pen(d,strokes):
    t=T(d);x=band(noise(d),1700,5200)*.7+band(noise(d),600,1500)*.3;e=np.zeros(len(t));p=np.sort(r.uniform(0,.85,strokes))*d;p[0]=0
    for q in p:
        l=r.uniform(.07,.15);m=(t>=q)&(t<q+l);e[m]=np.maximum(e[m],np.sin(np.pi*(t[m]-q)/l)**.6*r.uniform(.6,1))
    return x*e*(1+.35*np.sin(2*np.pi*31*t))/1.35
def thump(d=.5,f0=120,f1=48):
    t=T(d);ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*28))/SR;return np.sin(ph)*np.exp(-t*9)
def stamp():
    d=.7;t=T(d);return .85*thump(d,150,46)+.55*band(noise(d),500,3200)*np.exp(-t*55)+.25*band(noise(d),150,700)*np.exp(-t*16)
def tick():t=T(.04);return np.sin(2*np.pi*1500*t)*np.exp(-t*170)
put(0,whoosh(.55),-17,-.2);put(.42,tap(),-12)
put(3.42,tap(210),-13);put(4.33,whoosh(.55),-15)
put(5.3,pen(.65,5),-19,.15)
for k in range(3):put(7.1+.52*k,tick(),-25,.25)
put(8.0,thump(.4,110,55),-13)
put(8.27,flip(),-11);put(8.75,pen(.7,6),-20,.15)
for a,d,n in[(9.85,.5,3),(10.3,.25,2),(11.2,.55,5),(11.78,.28,2),(12.5,.42,4),(12.95,.6,5)]:put(a,pen(d,n),-19,.15)
put(14.0,flip(),-11);put(14.36,thump(.35,130,60),-14);put(14.78,thump(.35,130,60),-13)
put(16.6,flip(),-11,.1)
put(18.25,whoosh(.72,200,3000),-10);put(18.93,tap(170,.18,.8),-10)
put(19.98,flip(),-12);put(20.42,pen(.55,4),-22,.1)
put(20.82,whoosh(.28,300,1800),-18);put(21.1,stamp(),-4.5)
put(22.16,flip(),-12);put(22.75,pen(.75,6),-17,.15)
put(23.66,flip(),-12);put(24.1,whoosh(.36),-17);put(24.4,tap(240,.1,.5),-15);put(25.4,pen(.5,4),-22);put(26.02,tap(230,.12,.6),-15)
raw=subprocess.run(['ffmpeg','-v','error','-i','assets/voiceover.m4a','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
v=np.frombuffer(raw,np.float32).reshape(-1,2)[:N].astype(float);v=np.pad(v,((0,N-len(v)),(0,0)))
v*=.62/np.percentile(np.abs(v),99.9)              # bring the voice up first, then sit effects under it
def save(p,x):
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
mix=v+out;mix=np.where(np.abs(mix)>.7,np.sign(mix)*(.7+.27*np.tanh((np.abs(mix)-.7)/.27)),mix)
d=sys.argv[1];save(d+'/sfx.wav',out);save(d+'/mix.wav',mix);save(d+'/voice.wav',v)
def rms(x):return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('peak',np.abs(mix).max());
for a,b,n in[(0.8,3.9,'hook'),(5.3,5.95,'pen on name'),(8.27,8.87,'flip'),(11.2,11.75,'pen'),(18.3,18.9,'turn'),(21.1,21.5,'stamp'),(22.75,23.5,'pen')]:
    s=slice(int(a*SR),int(b*SR));print(f'{n:12s} voice {rms(v[s]):6.1f}  sfx {rms(out[s]):6.1f} dB')
