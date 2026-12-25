"""Timing and cameras, in seconds of the original recording (T). Plain Python: the 3D scenes and the lettering both read it, so they always agree."""
import math
T0,T1,FPS=.70,36.80,30;NF=round((T1-T0)*FPS)
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
lin=lambda T,a,b:cl((T-a)/(b-a))
def ss(T,a,b):x=lin(T,a,b);return x*x*(3-2*x)
def eo(T,a,b,p=3):return 1-(1-lin(T,a,b))**p
def ei(T,a,b,p=3):return lin(T,a,b)**p
def eio(T,a,b,p=3):x=lin(T,a,b);return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def back(T,a,b,s=1.7):x=lin(T,a,b)-1;return 1+x*x*((s+1)*x+s) if T>a else 0.
def spring(T,a,f=2.6,k=5.5):t=T-a;return 0. if t<=0 else 1-math.exp(-k*t)*math.cos(2*math.pi*f*t)
mix=lambda a,b,q:[x+(y-x)*q for x,y in zip(a,b)]
SHOTS=[('A',.70,9.72),('B',9.72,11.42),('C',11.42,12.72),('D',12.72,15.32),('E',15.32,17.72),('F',17.72,20.78),('G',20.78,23.84),('H',23.84,25.12),('I',25.12,26.42),('J',26.42,29.20),('K',29.20,36.80)]
BZ=2.107;BULB=(0,.55,BZ)                                                  # where the bulb hangs in the shop
def keys(T,K):                                                          # K: [(T, pos, look, height seen at the look point, ease)]
    if T<=K[0][0]:return K[0][1:4]
    for a,b in zip(K,K[1:]):
        if T<=b[0]:
            q=(b[4] if len(b)>4 else ss)(T,a[0],b[0]);h=math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*q);return mix(a[1],b[1],q),mix(a[2],b[2],q),h
    return K[-1][1:4]
def shot(T):
    for n,a,b in SHOTS:
        if a<=T<b:return n
    return SHOTS[-1][0] if T>=T1 else 'A'
def cam(T,s=None):
    s=s or shot(T);d=lambda a,f,p=0:a*math.sin(T*f+p)
    if s=='A':
        P,L,h=keys(T,[(.70,(0,-9,2.35),(0,0,2.35),6.35),(2.20,(0,-8.6,2.35),(0,0,2.38),5.95),(2.74,(0,-3.0,2.08),(0,.55,2.09),1.50,lambda t,a,b:eio(t,a,b,3)),(3.44,(0,-2.8,2.08),(0,.55,2.09),1.40,lin),(4.16,(0,-8,2.0),(0,.0,2.30),5.75,lambda t,a,b:eio(t,a,b,3)),(6.3,(-1.3,-7.9,2.0),(0,0,2.32),5.5,lin),(7.5,(-2.9,-7.2,1.5),(-.02,0,2.36),5.4),(8.9,(1.9,-7.6,1.6),(0,0,2.36),5.3),(9.72,(2.5,-7.4,1.5),(0,0,2.36),5.2,lin)])
    elif s=='B':P,L,h=keys(T,[(9.72,(0,-5.6,1.9),(0,3,2.0),6.6),(10.7,(0,-7.2,4.0),(0,3,1.95),8.3,lambda t,a,b:eo(t,a,b,3)),(11.42,(0,-6.9,4.15),(0,3,1.95),8.0,lin)])
    elif s=='C':P,L,h=keys(T,[(11.42,(.35,-3.0,1.15),(.0,0,.56),1.55),(12.72,(-.25,-2.9,.98),(0,0,.58),1.45,lambda t,a,b:eo(t,a,b,2))])
    elif s=='D':P,L,h=keys(T,[(12.72,(0,-.35,11),(0,.55,0),6.9),(13.30,(0,-.6,10.9),(0,.55,0),6.6,lin),(14.15,(-5.6,-8.2,6.2),(.1,.35,2.35),7.0,lambda t,a,b:eio(t,a,b,2.4)),(15.32,(-4.9,-8.6,5.9),(.1,.35,2.35),6.8,lin)])
    elif s=='E':P,L,h=keys(T,[(15.32,(-.6,-5.2,2.2),(0,.5,1.35),4.2),(17.72,(.5,-7.4,3.3),(0,1.6,1.35),6.2,lambda t,a,b:ss(t,a,b))])
    elif s=='F':P,L,h=keys(T,[(17.72,(-2.6,-8.2,1.3),(0,0,2.45),5.6),(19.0,(-1.2,-8.6,1.7),(0,0,2.48),5.6,lambda t,a,b:eo(t,a,b,2)),(20.78,(0,-8.6,2.0),(0,0,2.50),5.75)])
    elif s=='G':P,L,h=keys(T,[(20.78,(-6.4,-1.0,3.4),(3.0,2.2,2.0),7.2),(22.3,(-6.0,.9,2.8),(3.0,2.4,2.05),6.5,lambda t,a,b:eo(t,a,b,2)),(23.84,(-5.8,2.0,2.5),(3.0,2.4,2.10),6.1)])
    elif s=='H':P,L,h=keys(T,[(23.84,(.9,-7.2,4.2),(0,.4,1.42),5.0),(25.12,(-.5,-7.2,3.9),(0,.4,1.42),4.7,lambda t,a,b:eo(t,a,b,2))])
    elif s=='I':P,L,h=keys(T,[(25.12,(-.30,-4.2,1.75),(0,0,.80),2.7),(26.42,(.20,-4.2,1.35),(0,0,.80),2.4,lambda t,a,b:eo(t,a,b,2))])
    elif s=='J':P,L,h=keys(T,[(26.42,(-.75,-4.6,1.75),(0,.3,1.80),3.25),(29.20,(.55,-4.4,1.70),(.0,.3,1.78),3.0)])
    else:P,L,h=keys(T,[(29.20,(-.25,-3.9,1.6),(0,.9,1.66),2.70),(30.92,(.1,-3.7,1.55),(0,.9,1.66),2.48),(31.62,(0,-8.4,2.2),(0,0,2.42),6.0,lambda t,a,b:eio(t,a,b,3)),(32.55,(0,-8.6,2.2),(0,0,2.40),5.85,lin),(36.8,(0,-9,2.35),(0,0,2.35),6.35)])
    if s=='K' and 32.80<=T<33.4:P=[P[0],P[1],P[2]+.035*math.exp(-(T-32.80)*9)*math.sin((T-32.80)*70)]
    return P,L,h
def basis(T,s=None):
    P,L,h=cam(T,s);f=[l-p for l,p in zip(L,P)];D=math.sqrt(sum(x*x for x in f));f=[x/D for x in f];r=[f[1],-f[0],0];n=math.hypot(r[0],r[1]);r=[x/n for x in r];u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]];return P,r,u,f,D,h
# ---------- how bright the shop's own bulb is, 0..1 (the lettering dims with it)
def bulb_on(T):
    if T<9.72:
        b=1+1.3*math.exp(-max(0,T-2.62)*4)*(T>=2.62)
        if T>8.30:
            for a,z,v in((8.30,8.36,.35),(8.36,8.44,.95),(8.60,8.66,.25),(8.66,8.80,.8),(8.80,8.84,.2),(8.84,9.06,.6)):
                if a<=T<z:b=v
            if T>=9.06:b=.0+.10*math.exp(-(T-9.06)*5)
        return b
    if T>=29.2:
        b=1.
        if 31.15<T:b=1+1.2*math.exp(-(T-31.15)*5)
        return b
    return 1.
def swing(T):
    s=.035*math.sin(T*2.1)*(1 if T>4 or T<2.3 else .3)
    if T<9.72:s+=.075*math.exp(-max(0,T-2.74)*1.1)*math.sin((T-2.74)*5.2)*(T>2.74)+.13*math.exp(-max(0,T-3.9)*.6)*math.sin((T-3.9)*3.4)*(T>3.9)
    return s
def shut(T):                                                            # shutter: 0 closed, 1 open
    if T<9.72:return .42+.58*eo(T,.70,1.22,2.2)-.03*math.exp(-max(0,T-1.22)*7)*abs(math.sin((T-1.22)*16))*(T>1.22)
    if 17.7<T<20.8:return .0+1.0*eio(T,19.72,20.42,2.5)
    if T>29.1:
        if T<32.52:return 1.
        if T<36.42:
            d=ei(T,32.52,32.80,2.2);return 1-d+.045*math.exp(-(T-32.80)*7)*abs(math.sin((T-32.80)*15))*(T>32.80)
        return .42*ei(T,36.42,36.80,1.7)
    return 1.
