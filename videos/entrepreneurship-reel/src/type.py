"""Lettering. Words are shaped with HarfBuzz, stand on the walls of the 3D set, take its light and cast shadows. Nothing sits in a box."""
import os,math,numpy as np,skia,uharfbuzz as hb
from cams import *
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets');W,H=1080,1920
_f={}
def font(k):
    if k not in _f:
        n,v=('nastaliq-700',{}) if k=='U' else('archivo-var',{'E':dict(wght=860,wdth=100),'N':dict(wght=860,wdth=78),'S':dict(wght=720,wdth=104),'X':dict(wght=900,wdth=118)}[k]);f=hb.Font(hb.Face(hb.Blob.from_file_path(f'{D}/fonts/{n}.ttf')))
        if v:f.set_variations(v)
        _f[k]=(f,f.face.upem)
    return _f[k]
class Pen:
    def __init__(s):s.C=[];s.c=[]
    def moveTo(s,p):s.c=[p]
    def lineTo(s,p):s.c.append(p)
    def qCurveTo(s,*P):
        P=list(P);a=s.c[-1]
        for i in range(len(P)-1):
            b=P[i];c=P[i+1] if i==len(P)-2 else((P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2);s.c+=[((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in(.2,.4,.6,.8,1)];a=c
    def curveTo(s,b,c,d):a=s.c[-1];s.c+=[tuple((1-t)**3*a[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*d[i] for i in(0,1)) for t in(.14,.28,.42,.57,.71,.86,1)]
    def closePath(s):
        if len(s.c)>2:s.C.append(np.array(s.c,float))
        s.c=[]
    endPath=closePath
_w={}
def word(txt,k):                                                        # -> glyph outlines in ems, advance, ink box
    if (txt,k) in _w:return _w[txt,k]
    f,u=font(k);b=hb.Buffer();b.add_str(txt);b.guess_segment_properties();hb.shape(f,b,{'kern':True,'liga':True});x=0;y=0;G=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        assert i.codepoint,('missing glyph',txt);q=Pen();f.draw_glyph_with_pen(i.codepoint,q);G.append([(c+[x+p.x_offset,y+p.y_offset])/u for c in q.C]);x+=p.x_advance;y+=p.y_advance
    A=np.concatenate([c for g in G for c in g]);r=(G,x/u,(*A.min(0),*A.max(0)));_w[txt,k]=r;return r
CREAM,ORG,MAG,PLUM,GOLD=(255,246,230),(255,150,48),(196,42,140),(74,16,62),(255,206,130)
def unproj(x,y,T,s,P0,N):                                               # pixel -> point on a wall
    P,r,u,f,Dd,h=basis(T,s);k=h/Dd/H;d=np.array(f)+np.array(r)*(x-W/2)*k-np.array(u)*(y-H/2)*k;P=np.array(P);N=np.array(N,float);return P+d*(np.dot(np.array(P0)-P,N)/np.dot(d,N))
class Line:
    """words: [(text, style, colour, time spoken)], in reading order. x,y,px are pixels at camera time ref; the line then lives in the set."""
    def __init__(s,words,y,px,ref,wall,rtl=None,x=540,al='c',out=99,shade=1.,gap=.26,fx='pop',maxw=900,screen=False,lit='lamp',thick=.055,anchor=None):
        s.words=words;s.out=out;s.shot=shot(ref);s.screen=screen;s.fx=fx;s.lit=lit;s.shade=shade;s.ref=ref;s.end=[b for n,a,b in SHOTS if n==s.shot][0]
        rtl=any(w[1]=='U' for w in words) if rtl is None else rtl;SC={'U':1.0,'E':.80,'N':.86,'S':.80,'X':.78};its=[];x0=0;order=[]
        # keep runs of English left to right inside a right-to-left line
        L=list(words)
        if rtl:
            i=0;R=[]
            while i<len(L):
                if L[i][1]=='U':R.append(L[i]);i+=1
                else:
                    j=i
                    while j<len(L) and L[j][1]!='U':j+=1
                    R+=L[i:j][::-1];i=j
            L=R[::-1]
        pos=0
        for w in L:
            G,adv,box=word(w[0],w[1]);k=SC[w[1]];its.append([w,G,k,pos-box[0]*k,box]);pos+=(box[2]-box[0])*k+gap*(1 if w[1]=='U' else .92)
        tot=pos-gap*(1 if L[-1][1]=='U' else .92);px=min(px,maxw/tot);s.px=px;ox={'c':x-tot*px/2,'l':x,'r':x-tot*px}[al];s.it=its;s.ox=ox;s.y=y;s.box=[]
        for w,G,k,p,b in its:s.box.append((w[0],ox+(p+b[0]*k)*px,y-b[3]*k*px-(0 if w[1]=='U' else 0),ox+(p+b[2]*k)*px,y-b[1]*k*px))
        s.wall=wall;s.tot=tot;s.thick=thick;s.place()
    def profile(s,bin=4):                                               # ink top and bottom for each column, relative to the baseline
        n=W//bin+2;top=np.full(n,1e9);bot=np.full(n,-1e9)
        for w,G,k,p,b in s.it:
            for g in G:
                for c in g:
                    q=np.concatenate([c,c[:1]]);X=(q[:,0]*k+p)*s.px+s.ox;Y=-q[:,1]*k*s.px
                    for i in range(len(X)-1):
                        m=max(2,int(abs(X[i+1]-X[i])/bin)+2);xi=np.clip((np.linspace(X[i],X[i+1],m)/bin).astype(int),0,n-1);yi=np.linspace(Y[i],Y[i+1],m);np.minimum.at(top,xi,yi);np.maximum.at(bot,xi,yi)
        return top,bot
    def place(s):
        ox,tot,px,y,ref,wall,screen=s.ox,s.tot,s.px,s.y,s.ref,s.wall,s.screen
        P0,N=wall if not screen else((0,0,0),(0,0,0))
        if not screen:
            c=unproj(ox+tot*px/2,y,ref,s.shot,P0,N);U=(unproj(ox+tot*px,y,ref,s.shot,P0,N)-unproj(ox,y,ref,s.shot,P0,N))/(tot*px);V=(unproj(ox+tot*px/2,y-60,ref,s.shot,P0,N)-unproj(ox+tot*px/2,y+60,ref,s.shot,P0,N))/120;m=(np.linalg.norm(U)+np.linalg.norm(V))/2
            s.U=U/np.linalg.norm(U)*m;s.V=V/np.linalg.norm(V)*m;s.N=np.array(N,float)/np.linalg.norm(N);s.N*=1 if np.dot(s.N,np.array(basis(ref,s.shot)[0])-c)>0 else -1;s.c=c;s.cx=ox+tot*px/2;s.m=m
    def draw(s,cv,T,light):
        if not(s.words and s.out>T>=min(w[3] for w in s.words)-.02):return
        if shot(T)!=s.shot:return
        P,r,u,f,Dd,h=basis(T,s.shot);P,r,u,f=map(np.array,(P,r,u,f));K=H/(h/Dd)
        def proj(X):v=X-P;z=v@f;return np.stack([W/2+(v@r)/z*K,H/2-(v@u)/z*K],1)
        ex=ei(T,s.out-.13,s.out,2)
        for w,G,k,p,b in s.it:
            n=max(1,len(G));q0=T-w[3]
            if q0<-.02:continue
            sides=[];face=[];cxw=p+(b[0]+b[2])/2*k;cyw=(b[1]+b[3])/2*k
            for gi,g in enumerate(G):
                d=(.012*gi if w[1]!='U' else 0);q=q0-d+.05;a=back(q,0,.24,2.0) if s.fx=='pop' else 1.
                if q<=0:continue
                z=(1-cl(q/.20))**2;sc=.55+.45*a;sc*=1-ex*.35;lift=z*.9+ex*.25
                for c in g:
                    X=c*k;X=np.stack([X[:,0]+p,X[:,1]],1);X=(X-[cxw,cyw])*sc+[cxw,cyw];qx=X[:,0]*s.px+s.ox;qy=X[:,1]*s.px
                    if s.screen:
                        base=np.stack([qx,s.y-qy],1);face.append((base,None))
                    else:
                        B=s.c+np.outer(qx-s.cx,s.U)+np.outer(qy,s.V);face.append((B,lift))
            if not face:continue
            al=(1-ex)*cl((q0+.05)/.08);fl=light(T,s.lit)*s.shade;col=w[2];hot=col is ORG
            lum=fl if not hot else max(fl,.92);C=tuple(min(255,int(v*lum)) for v in col)
            def mk(poly):
                q=skia.Path()
                for a in poly:q.addPoly([skia.Point(float(i),float(j)) for i,j in a],True)
                return q
            pt=skia.Paint(AntiAlias=True)
            if s.screen:
                F=[a for a,_ in face];top=mk(F);t=max(3,s.px*.045)
                pt.setColor(skia.Color(20,4,24,int(150*al)));pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s.px*.07));cv.save();cv.translate(0,t*2.2);cv.drawPath(top,pt);cv.restore();pt=skia.Paint(AntiAlias=True)
                pt.setColor(skia.Color(*[int(v*.40) for v in((150,30,110) if not hot else(190,70,30))],int(255*al)))
                for i in range(6):cv.save();cv.translate(0,t*(1-i/6));cv.drawPath(top,pt);cv.restore()
            else:
                th=s.thick*(s.px*s.m/.36)**.6;lp=LAMP.get(s.shot)
                if lp is not None:                                      # real cast shadow: every outline point thrown from the lamp on to the wall
                    Q=[]
                    for B,l in face:
                        X=B+s.N*(th+l*s.px*s.m);v=X-lp;t=((s.c-lp)@s.N)/(v@s.N);Q.append(proj(lp+v*np.clip(t,1,1.6)[:,None]))
                    pt.setColor(skia.Color(16,2,22,int(170*al)));pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,max(2.5,s.px*.032)));cv.drawPath(mk(Q),pt);pt=skia.Paint(AntiAlias=True)
                sd=(112,20,84) if not hot else(176,66,18);pt.setColor(skia.Color(*[min(255,int(v*(.35+.65*fl))) for v in sd],int(255*al)));nl=7
                for i in range(nl):cv.drawPath(mk([proj(B+s.N*(l*s.px*s.m+th*i/nl)) for B,l in face]),pt)
                F=[proj(B+s.N*(l*s.px*s.m+th)) for B,l in face];top=mk(F)
            if hot or s.lit=='sign':
                g=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus);g.setColor(skia.Color(*((255,120,30) if hot else(255,150,80)),int(105*al*min(1.3,lum if hot else fl)*.8)));g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s.px*.16));cv.drawPath(top,g)
            y0=min(a[:,1].min() for a in F);y1=max(a[:,1].max() for a in F);lo=tuple(int(v*(.84 if not hot else .88)) for v in C);pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0,float(y0)),skia.Point(0,float(y1))],[skia.Color(*C),skia.Color(*lo)]));pt.setAlphaf(al);cv.drawPath(top,pt)
def stack(top,gap,*lines,bottom=None):
    """Set lines under each other so the closest ink between neighbours is exactly `gap` px."""
    a=lines[0].profile();ink=a[0].min();lines[0].y=top-ink;prev=lines[0]
    for l in lines[1:]:
        t,b=l.profile();pb=prev.profile()[1];k=9;pb=np.array([pb[max(0,i-k):i+k+1].max() for i in range(len(pb))]);d=(pb-t)[(pb>-1e8)&(t<1e8)];need=(d.max() if len(d) else 0)+gap;need=max(need,prev.profile()[1].max()*0+l.px*.62);l.y=prev.y+need;prev=l
    end=prev.y+prev.profile()[1].max()
    for l in lines:l.place()
    if bottom and end>bottom:print('stack runs to',round(end),'limit',bottom,[w[0] for w in lines[-1].words])
    return list(lines)
LAMP={'A':np.array((.3,-3.2,6.4)),'F':np.array((.3,-3.2,6.4)),'K':np.array((.3,-3.4,6.6)),'C':np.array((-.8,-1.4,3.2)),'I':np.array((-1.0,-1.8,4.0)),'H':np.array((-1.6,-3,8.)),'J':np.array((-.6,-1.2,4.6)),'G':np.array((-2.,1.2,8.)),'B':None,'E':None,'D':None}
