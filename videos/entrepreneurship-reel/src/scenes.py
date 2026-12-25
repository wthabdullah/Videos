"""Every shot: build() makes the set once, pose(T) puts everything where it is at recording time T."""
from world import *
from cams import *
import cams
from lib import _mesh
class Shot:
    def __init__(s):s.vals=[]                                            # extra animated values: (owner, path, index)
    def strength(s,m):
        e=m.node_tree.nodes['E'].inputs[1];s.vals.append((e,'default_value'));return e
    def energy(s,l):s.vals.append((l.data,'energy'));return l.data
def founder(loc,s=1.45,rot=0):return person(loc,1,OCHRE,CREAM,head='dupatta',hc='#2A8C8C',s=s,rot=rot)
def walk(p,T,sp=7,a=1,ph=0):
    q=T*sp+ph;p['body'].location.z=abs(math.sin(q))*.045*a;p['body'].rotation_euler=(0,math.sin(q)*.055*a,0)
    for i,m in enumerate(p['arms']):m.rotation_euler=(math.sin(q+i*math.pi)*.5*a,-(i*2-1)*.2,0)
def idle(p,T,ph=0):p['body'].rotation_euler=(0,math.sin(T*2.2+ph)*.022,0);p['body'].scale=(1,1,1+.010*math.sin(T*3.1+ph));p['head'].rotation_euler.z=.12*math.sin(T*1.3+ph)
def hop(p,T,a,b,A,B,h=.35):
    q=lin(T,a,b);p['root'].location=(A[0]+(B[0]-A[0])*q,A[1]+(B[1]-A[1])*q,A[2]+(B[2]-A[2])*q+4*h*q*(1-q));u=T-b;k=.14*math.exp(-u*9)*math.cos(u*24) if u>0 else 0
    if T<a:k=.10*ss(T,a-.14,a)
    p['body'].scale=(1+k*.5,1+k*.5,1-k)
def put(b,target,body):
    a=b;d=Vector(target)-a.location;a.rotation_euler=d.to_track_quat('-Z','Y').to_euler('XYZ',a.rotation_euler)
def night(k=1,warm=110):
    a=lamp((-3,-5,6),330*k,'#7C8CFF',kind='AREA',size=3,rot=(math.radians(50),0,math.radians(-30)));b=lamp((1.0,-2.2,4.9),warm,'#FFB070',.12);a.visible_glossy=False;return a,b
def fill(e=26,loc=(0,-1.6,1.9),size=1.6,rot=(1.45,0,0),c='#FFC890'):
    q=lamp(loc,e,c,kind='AREA',size=size,rot=rot);q.visible_camera=False;q.visible_glossy=False;return q
def steam(n,parent,seed=1):                                              # soft curls, drawn as thin see-through ribbons
    pass
# ---------------------------------------------------------------- A: the hook, the question, the dark
class A(Shot):
    def __init__(s):
        super().__init__();room();s.G=Goods();s.sh=Shutter();s.f=founder((0,1.02,.0));s.c=[person((-1.16,-.95,0),0,CREAM,PLUM,head='cap',hc=CREAM,s=1.22,rot=2.55),person((1.2,-.9,0),3,ROSE,PLUM,head='dupatta',hc=MAG,s=1.18,rot=-2.4)]
        s.B=bulb(power=72,s=1.25,cord=.43);s.B['root'].location=(0,.55,3.0);s.pw=s.energy(s.B['light']);s.em=s.strength(s.B['mat']);night();s.fl=s.energy(fill(26));s.kick=s.energy(lamp((0,.9,1.0),0,'#FFC890',.3));s.G.home[0]
        m=mat('#FFF4E6',.9,emit=.30);s.ch=[];y=1.885;J=lambda x,z,w,h:[(x-w,y,z),(x-w,y,z+h*.75),(x-w*.8,y,z+h*.85),(x-w*.8,y,z+h),(x+w*.8,y,z+h),(x+w*.8,y,z+h*.85),(x+w,y,z+h*.75),(x+w,y,z),(x-w,y,z)]
        r=random.Random(5);L=[]
        for i,z in enumerate((1.30,1.84,2.38)):
            L.append([(-1.4,y,z+.0),(-.7,y,z+.008),(0,y,z-.004),(.7,y,z+.006),(1.4,y,z)]);x=-1.22
            while x<1.3:
                w=r.uniform(.06,.10);h=r.uniform(.2,.33)
                if not(z<1.4 and abs(x)<.42) and not(1.7<z<2.5 and abs(x)<.30):L.append(J(x,z+.02,w,h))
                x+=r.uniform(.24,.33)
        for i,p in enumerate(L):
            o=tube(p,.0085,m,res=1);s.ch.append((o,4.66+1.25*i/len(L),r.uniform(0,.16),r.uniform(-1,1)));s.vals+=[(o.data,'bevel_factor_end')]
            s.vals+=[(o.data,'bevel_depth')]
    def pose(s,T):
        s.sh.set(shut(T));on=bulb_on(T);s.pw.energy=72*on;s.em.default_value=7*on+.02;s.fl.energy=26*min(1,on)+3;s.B['root'].rotation_euler=(.0,swing(T),0)
        a=swing(T);r=(3.0-BZ);bp=(-math.sin(a)*r,.55,3.0-math.cos(a)*r);s.G.set(lambda d,i:1-ei(T,2.14+.20*d,2.42+.24*d,2.4),bp);s.kick.energy=0
        f=s.f;idle(f,T);q=ss(T,3.6,4.4)
        jump=.16*math.sin(math.pi*lin(T,2.2,2.55));f['root'].location=(0,1.02,jump-.55*ss(T,2.5,2.62)*(1-ss(T,3.46,3.72)))
        look=ss(T,3.5,4.2)*(1-ss(T,8.9,9.35));sad=ss(T,9.0,9.4);f['head'].rotation_euler=(-.30*look+.34*sad,.10*math.sin(T*2.4)*look+.14*(ss(T,5.2,5.5)-ss(T,6.3,6.6)),.12*math.sin(T*1.3))
        sh=back(T,5.24,5.5)-ss(T,6.3,6.6);n=ss(T,8.45,8.65)*(1-ss(T,9.05,9.3))
        put(f['arms'][0],(-.30-.05*sh,-.12-.12*sh,.42+.18*sh+.10*n),f['body']);put(f['arms'][1],(.30+.05*sh,-.12-.12*sh,.42+.18*sh+.10*n),f['body'])
        if T<2.3:w=math.sin(T*13)*.10;put(f['arms'][0],(-.42+w,-.1,.98),f['body']);put(f['arms'][1],(.25,-.3,.62),f['body'])
        for a in(6.42,6.80):
            q=lin(T,a,a+.30);f['root'].location.z+=.30*4*q*(1-q);rc=back(T,a-.08,a+.08)*(1-ss(T,a+.24,a+.36))
            if a-.08<T<a+.36:put(f['arms'][0],(-.30+.03*rc,-.12+.10*rc,.42+.75*rc),f['body']);put(f['arms'][1],(.30-.03*rc,-.12+.10*rc,.42+.75*rc),f['body'])
        f['body'].scale=(1+.03*sad,1+.03*sad,1-.05*sad)
        for i,c in enumerate(s.c):
            idle(c,T,i*2);x0,y0=((-1.16,-.95),(1.2,-.9))[i];q=ei(T,2.12,2.55,2);c['root'].location=(x0+(i*2-1)*2.2*q,y0-.4*q,.22*abs(math.sin(q*9)))
        for o,t,dl,k in s.ch:
            d=o.data;q=eo(T,t,t+.34,2);d.bevel_factor_end=max(1e-4,q);d.bevel_depth=.0085 if q>0 else 0;g=max(0,T-9.08-dl);o.location=(.12*k*g,-.35*g,max(-4.5,-5.2*g*g));o.rotation_euler=(0,.35*k*g,0)
# ---------------------------------------------------------------- the bazaar, shared by B and G
def fruit(c,g,r=.055,seed=0,rows=(5,4,3),w=.62):
    q=random.Random(seed);me=ballm(r,mat(c,.4,var=.25,scale=12),14)
    for k,n in enumerate(rows):
        for i in range(n):
            for j in range(3-k):obj(me,((i-(n-1)/2)*r*2.05,(j-(2-k)/2)*r*2.0,k*r*1.5+r),g,(q.random()*6,q.random()*6,0))
def stall(loc,rot,c1,c2,kind,seed=0,lit=True):
    g=grp(loc);g.rotation_euler.z=rot;W=WOOD();box((0,0,0),(1.7,.62,.72),mat(c1,.7,var=.2,bump=.15,scale=4),g);box((0,0,.72),(1.8,.72,.05),W,g)
    for x in(-.86,.86):
        for y,h in((-.38,1.72),(.42,2.02)):cyl((x,y,0),.028,h,W,g)
    ma=[mat(c1,.8),mat(c2,.8)];n=8
    for i in range(n):
        a,b=-.98+1.96*i/n,-.98+1.96*(i+1)/n;o=obj(quad([(a,-.72,1.56),(b,-.72,1.56),(b,.46,2.06),(a,.46,2.06)],ma[i%2]),parent=g);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.02
        me=lathem([(0,0),((b-a)/2,0),((b-a)/2,.02),(0,.02)],ma[i%2],16);o=obj(me,((a+b)/2,-.725,1.565),g,(math.pi/2,0,0))
    q=random.Random(seed)
    if kind=='fruit':
        for i,c in enumerate((ORG,'#C8372D','#7FA63A')):h=grp(((i-1)*.56,-.05,.77),g);fruit(c,h,.052,seed+i,(4,3,2))
    elif kind=='jars':
        for i in range(8):jar(q.choice([OCHRE,CLAY,TEAL,ROSE,JUN]),q.choice([MAG,CREAM]),q.uniform(.2,.32),.08,g,(-.7+.2*i,q.uniform(-.1,.12),.77))
    elif kind=='cloth':
        for i in range(6):
            for k in range(2+i%3):box((-.65+.26*i,0,.77+.07*k),(.23,.4,.065),mat(q.choice([MAG,TEAL,OCHRE,CREAM,ROSE,ORG]),.85),g,bev=.02)
    else:
        for i in range(6):lathe([(0,0),(.05,0),(.095,.07),(.09,.13),(.05,.17),(.045,.2),(.065,.22),(.055,.22),(0,.19)],mat(q.choice([CLAY,TEAL,CREAM,OCHRE]),.5,coat=.3),(-.65+.26*i,0,.77),g,s=q.uniform(.9,1.35))
    m=glow('#FFC47A',0);b=ball((0,-.15,1.55),.055,m,g,14);tube([(0,-.15,1.6),(0,-.15,1.83)],.005,mat(INK,.5),g);l=lamp((0,-.32,1.42),0,'#FFB468',.06,g);l.visible_camera=False;return g,m,l
def bazaar(s,gap=None):
    mg=mat('#6B5A6E',.9,var=.3,scale=1.4,bump=.3);box((0,8,-.1),(16,30,.1),mg,bev=0);K=['fruit','jars','cloth','pots'];C=[(MAG,CREAM),(TEAL,CREAM),(ORG,CREAM),(PLUM,OCHRE),(OCHRE,CREAM)];s.st=[];wl=mat('#6A2B60',.9,var=.25,scale=1.2,bump=.3)
    for i in range(5):
        for sd in((-1,1) if gap is None else (1,)):
            y=-.0+2.4*i
            if gap==(i,sd):continue
            c=C[(i*2+(sd>0)+i//2)%5];s.st.append((i,)+stall((sd*(2.35 if gap is None else 3.0),y,0),-sd*math.pi/2,c[0],c[1],K[(i+(sd>0)*2)%4],i*2+sd))
    q=random.Random(3);wm=glow('#FFB45E',1.6)
    if gap:box((4.9,5,0),(1.6,40,8),mat('#6A2B60',.9,var=.25,scale=1.2,bump=.3),bev=0)
    for sd in((-1,1) if gap is None else ()):
        for i in range(6):
            h=q.uniform(3.4,5.0) if gap is None else 6.4;d=.0 if gap else q.uniform(0,.3)
            if gap and sd<0:continue
            box((sd*(4.9+d-(.62 if gap is None else 0)),-1.2+2.6*i,0),(1.6,2.58,h),mat(q.choice(['#5D164D','#6A2B60','#4B2A63','#7A3154']),.9,var=.25,scale=1.2,bump=.3),bev=.02 if gap is None else 0)
            if gap is None:
                for z in(2.6,3.5):
                    if z<h-.5 and q.random()<.8:box((sd*(3.47+d),-1.2+2.6*i+q.uniform(-.4,.4),z),(.02,.42,.6),wm,bev=0)
    if gap is None:
        for i in range(7):box((-6+2*i,15+q.uniform(-1,1),0),(1.9,1.5,q.uniform(4,7)),mat('#3A2A5E',.95),bev=0)
        s.str=[]
        for i in range(6):
            m=glow('#FFD28A',0);s.str.append(m);y=-.9+2.1*i;P=[(-2.7+5.4*k/14,y+(.5 if i%2 else -.5)*(k/7-1),3.05-.5*(1-(k/7-1)**2)) for k in range(15)];tube(P,.006,mat(INK,.6));me=ballm(.045,m,10);[obj(me,(p[0],p[1],p[2]-.05)) for p in P]
HC=['dupatta','cap','hair']
def folk(n,seed,s=1.25):
    q=random.Random(seed);o=[];T=[CREAM,TEAL,ROSE,'#4B6FA5',CLAY,JUN,MAG,OAT]
    for i in range(n):
        h=HC[(i+seed)%3];t=T[(i*3+seed)%8];o.append(person((0,0,0),(i*2+seed)%5,t,PLUM if t in(CREAM,OAT,ROSE) else CREAM,hair='#1E1210' if i%4 else '#6A5A55',head=h,hc=[MAG,CREAM,ORG,ROSE][(i+seed)%4] if h=='dupatta' else CREAM,s=s*q.uniform(.93,1.04),beard=h!='dupatta' and i%2==0))
    return o
class B(Shot):
    def __init__(s):
        super().__init__();sky('#2B2F78',.16);bazaar(s);s.p=folk(13,1);s.f=founder((0,-2.5,0),1.4,math.pi);r=random.Random(8);s.w=[(r.uniform(-1.35,1.35),r.uniform(-2,9),r.choice([-1,1]),r.uniform(.8,1.3),r.uniform(0,6)) for _ in s.p];s.w=[(x if abs(x)>.55 else x+.9,)+w[1:] for w in s.w for x in(w[0],)]
        s.e=[(i,s.strength(m),s.energy(l)) for i,g,m,l in s.st];s.se=[s.strength(m) for m in s.str];lamp((-3,-6,9),1500,'#9A8CFF',kind='AREA',size=4,rot=(math.radians(45),0,math.radians(-30)));s.q=s.energy(fill(170,(0,-5.6,3.4),2.5,(1.25,0,0)))
    def pose(s,T):
        for i,e,l in s.e:q=back(T,9.80+.10*i,9.94+.10*i,3);e.default_value=9*q;l.energy=95*q
        for i,e in enumerate(s.se):e.default_value=9*back(T,9.84+.09*i,9.98+.09*i,3)
        for p,(x,y,d,v,ph) in zip(s.p,s.w):p['root'].location=(x,y+d*v*(T-10.4),0);p['root'].rotation_euler.z=0 if d<0 else math.pi;walk(p,T,8,1,ph)
        f=s.f;f['root'].location=(0,-2.7+.55*(T-9.72),0);walk(f,T,8);f['head'].rotation_euler.z=.55*math.sin((T-9.8)*4.2)
# ---------------------------------------------------------------- C: the khata and the coins
class C(Shot):
    def __init__(s):
        super().__init__();sky('#2B1430',.2);box((0,.4,-.08),(7,3.6,.08),WOOD(),bev=0);box((0,2.0,-.1),(9,.1,5),mat('#7A2464',.9,var=.2,scale=1.5,bump=.25),bev=0);k=grp((0,-.12,0));k.rotation_euler.z=-.05
        box((0,0,0),(1.02,.66,.018),mat(MAG,.6),k,bev=.008);pg=mat('#F3E9D4',.85,bump=.05,scale=30);r=random.Random(2);ink=mat('#3B2A6B',.6);rl=mat('#C9A9B9',.8);red=mat('#C0506A',.8)
        for sd in(-1,1):
            box((sd*.248,0,.018),(.485,.62,.022),pg,k,bev=.008)
            for i in range(9):box((sd*.248,.24-.058*i,.0402),(.44,.0025,.0008),rl,k,bev=0)
            box((sd*.248+.09,0,.0402),(.003,.58,.0008),red,k,bev=0);box((sd*.248-.13,0,.0402),(.003,.58,.0008),red,k,bev=0)
            for i in range(8):
                x=sd*.248-.115;P=[(x+.017*j,.225-.058*i+r.uniform(-.010,.012),.0415) for j in range(int(r.uniform(6,11)))];tube(spline(P,3),.0022,ink,k,res=1)
                P=[(sd*.248+.11+.012*j,.225-.058*i+r.uniform(-.011,.013),.0415) for j in range(int(r.uniform(4,8)))];tube(spline(P,3),.0024,ink,k,res=1)
        me=coinm(.082,.024);s.n=[];x=(-.36,-.12,.12,.36);H=(3,6,10,15)
        for a,h in zip(x,H):
            for i in range(h):o=obj(me,(a,.0,.042+.0245*i),rot=(0,0,r.uniform(0,6)));s.n.append((o,Vector((a+r.uniform(-.006,.006),.02+r.uniform(-.006,.006),.042+.0245*i)),i,x.index(a)))
        s.n.sort(key=lambda q:(q[3],q[2]));p=grp((.60,-.36,.02));p.rotation_euler=(0,math.pi/2,.9);cyl((0,0,-.3),.017,.55,mat(TEAL,.3,coat=.5),p);cyl((0,0,.25),.017,.05,mat('#C9B79A',.3,metal=1),p,r2=.004)
        lamp((-.8,-1.0,1.9),120,'#FFC890',.09);lamp((.9,1.3,1.8),60,'#FF9A50',.15);fill(60,(1.4,-1.8,1.6),1.4,(1.0,0,.6),'#E0B0FF');fill(30,(0,.2,3.2),1.5,(.9,0,0),'#FFB0C8');q=cup(loc=(-.66,-.2,0),s=1.5)
    def pose(s,T):
        n=len(s.n)
        for j,(o,h,i,c) in enumerate(s.n):
            t=11.46+.92*j/n;q=lin(T,t,t+.17);z=h.z+1.3*(1-q*q);u=T-t-.17;o.location=(h.x,h.y,z+(0 if u<0 else .010*math.exp(-u*18)*abs(math.sin(u*50))));o.rotation_euler=((1-q)*1.3,(1-q)*.8,o.rotation_euler.z);v=1 if T>t else 1e-4;o.scale=(v,)*3
# ---------------------------------------------------------------- D: the plan, and the shop that lasts
class D(Shot):
    def __init__(s):
        super().__init__();s.wb=bpy.context.scene.world.node_tree.nodes['Background'];s.vals+=[(s.wb.inputs[0],'default_value'),(s.wb.inputs[1],'default_value')];g=mat('#6B3470',.9,var=.25,scale=1.5,bump=.2);box((0,0,-.12),(500,500,.1),mat('#5A1F58',.9),bev=0);box((0,0,-.12),(.1,.1,.01),g);box((0,.95,-.02),(3.3,2.1,.02),mat('#8A3F7C',.85,var=.15,scale=3,bump=.15),bev=0)
        s.G=Goods();w=mat('#A2467F',.85,var=.18,scale=2.2,bump=.22);tr=mat('#D8B48A',.7);s.w=[box((0,1.95,0),(3.4,.1,3.0),w,bev=0),box((1.65,.95,0),(.1,2.1,3.0),w,bev=0)];s.w[0].name='w'
        m=mat('#FFF4E6',.9,emit=.9);y=lambda P:[(a,b,.012) for a,b in P];R=lambda a,b,c,d:y([(a,b),(c,b),(c,d),(a,d),(a,b)]);L=[R(-1.62,-.08,1.62,1.92),R(-1.28,.14,1.28,.72),R(-1.45,1.57,1.45,1.9)]+[y([(x+.19*math.cos(a*.3142),-.58+.19*math.sin(a*.3142)) for a in range(21)]) for x in(-1.05,1.05)]+[y([(-1.62,-1.02),(1.62,-1.02)]),y([(-1.62,-1.10),(-1.62,-.94)]),y([(1.62,-1.10),(1.62,-.94)]),y([(2.0,-.08),(2.0,1.92)]),y([(1.92,-.08),(2.08,-.08)]),y([(1.92,1.92),(2.08,1.92)])]
        s.ch=[]
        for i,p in enumerate(L):o=tube(p,.017,m,res=1);s.ch.append((o.data,12.74+.055*i));s.vals+=[(o.data,'bevel_factor_end'),(o.data,'bevel_depth')]
        s.f=founder((0,1.05,0));s.B=bulb(power=0,s=1.35,cord=.5);s.pw=s.energy(s.B['light']);s.em=s.strength(s.B['mat']);s.bar=box((0,.55,3.0),(3.4,.07,.07),WOOD());s.bar2=box((-1.62,.95,0),(.07,.07,3.0),WOOD())
        s.p=folk(4,5,1.2);l=bpy.data.lights.new('sun','SUN');l.angle=.06;s.sun=link(bpy.data.objects.new('sun',l));s.vals+=[(l,'energy'),(l,'color')];s.l=l;s.k=s.energy(fill(0,(-3.5,-3.5,4.5),2.5,(.9,0,-.75),'#FFC0A0'));s.mo=s.energy(lamp((-4,-6,8),420,'#7C8CFF',kind='AREA',size=4,rot=(math.radians(45),0,math.radians(-30))))
    def pose(s,T):
        for d,t in s.ch:q=eio(T,t,t+.30,2);d.bevel_factor_end=max(1e-4,q);d.bevel_depth=.017 if q>0 else 0
        r=back(T,13.42,13.86,1.2)
        for w in s.w+[s.bar2]:w.scale=(1,1,max(.001,r)) if w.name!='x' else 1
        s.w[0].location.z=s.w[1].location.z=0 if r>.001 else -.2;s.bar2.location.z=0 if r>.001 else -3.2
        dr=eo(T,13.62,13.9);s.bar.location.z=3.0+30*(1-dr)*(T<13.62)+2*(1-dr);s.B['root'].location=(0,.55,s.bar.location.z);s.B['root'].rotation_euler.y=.12*math.sin((T-13.9)*5)*math.exp(-max(0,T-13.9)*2)
        on=back(T,13.88,14.02,3);night_=1.
        # two days go by while the shop stays open
        ph=max(0,(T-14.10)/.56);cyc=.5-.5*math.cos(2*math.pi*ph) if 0<ph<2 else 0;day=cyc
        s.l.energy=5.2*day;az=math.radians(-75+150*((ph%1)));el=math.radians(20+38*math.sin(math.pi*(ph%1)));s.sun.rotation_euler=(math.pi/2-el,0,az*.9);s.l.color=mix(srgb('#FF9A50'),srgb('#FFF0D8'),day**2);s.wb.inputs[0].default_value=(*mix(srgb('#3A3F8A'),srgb('#6FA6EA'),day),1);s.wb.inputs[1].default_value=.14+.62*day;s.mo.energy=1500*(1-day);s.k.energy=190*(1-day)
        s.pw.energy=110*on*(1-.55*day);s.em.default_value=7*on+.02
        s.G.set(lambda d,i:back(T,13.44+.10*i/6,13.80+.10*i/6,1.3) if i<4 else back(T,13.60+.26*d,13.92+.28*d,1.3),(0,.55,-.35) if T<13.6 else (0,.55,.2))
        f=s.f;q=back(T,13.70,13.98,1.4);f['root'].scale=(max(.001,1.45*q),)*3;f['root'].location=(0,1.05,.35*math.sin(math.pi*cl(q)));idle(f,T);put(f['arms'][0],(-.42+.08*math.sin(T*14),-.1,.98),f['body']);put(f['arms'][1],(.28,-.28,.6),f['body'])
        A=[(-1.0,-1.0,2.7),(1.05,-1.0,-2.6),(-.2,-1.15,3.1),(.5,-1.5,2.8)]
        for i,p in enumerate(s.p):
            x,y,ro=A[i];t=(13.95,14.10,14.52,14.62)[i];a=(-1.5 if i%2==0 else 1.5);hop(p,T,t,t+.30,(x+a*1.6,y-2.0,0),(x,y,0),.35);p['root'].rotation_euler.z=ro
            for k,m in enumerate(p['arms']):m.rotation_euler=(-.9*lin(T,t+.3,t+.5) if k==0 else 0,-(k*2-1)*.2,0)
            if T<t-.03:p['root'].location=(x+a*4.5,y-6,-4)
# ---------------------------------------------------------------- E: most people, each with an idea that goes out
class E(Shot):
    def __init__(s):
        super().__init__();sky('#2B2F78',.10);box((0,3,-.1),(40,30,.1),mat('#4B2350',.85,var=.25,scale=1.2,bump=.2),bev=0);s.p=folk(17,2,1.3);s.r=[];k=0;r=random.Random(6);s.f=founder((0,0,0),1.4)
        P=[(0,.0)]+[((j-(n-1)/2)*1.12+r.uniform(-.08,.08),1.15*i+r.uniform(-.1,.1)) for i,n in enumerate((4,4,5,5)) for j in range(n)];P=[P[0],(-1.45,.55),(1.42,.62)]+[p for p in P[1:] if p[1]>.9 or abs(p[0])>1.3]
        for i,(x,y) in enumerate(P[:18]):
            p=s.f if i==0 else s.p[i-1];y-=.2*(i==0);p['root'].location=(x,y,0);b=bulb(power=0,s=.86,cord=2.4,idea=i==0);z=1.40*1.18+.42+2.67*.86;b['root'].location=(x,y-.05,z);off=99 if i==0 else 15.72+.095*((i*7)%17);s.r.append((p,b,s.energy(b['light']),s.strength(b['mat']),off,i))
        lamp((-4,-6,8),1700,'#8C8CFF',kind='AREA',size=4,rot=(math.radians(45),0,math.radians(-30)))
    def pose(s,T):
        for p,b,l,e,off,i in s.r:
            o=1. if T<off else .0
            if off-.18<T<off:o=.35+.65*(int((T-off)*40)%2)
            if i==0:o=1-.75*ss(T,16.9,17.5)+.10*math.sin(T*31)*(T>16.9)
            l.energy=30*o;e.default_value=8*o+.01;b['root'].rotation_euler=(0,.05*math.sin(T*2+i),0);idle(p,T,i);u=ss(T,off-.05,off+.3) if i else ss(T,17.0,17.5);p['head'].rotation_euler=(-.32*(1-u)+.30*u,.0,.15*math.sin(T*1.1+i))
            for k,m in enumerate(p['arms']):m.rotation_euler=(-.55*back(T,off+.05,off+.3)*(1-ss(T,off+.6,off+1)) if i else 0,-(k*2-1)*(.2+.55*back(T,off+.05,off+.3)*(1-ss(T,off+.6,off+1))*(i>0)),0)
# ---------------------------------------------------------------- F: the course sign lights up, the shutter goes up
class F(Shot):
    def __init__(s):
        super().__init__();room();lamp((-2.5,-4,5),260,'#8C8CFF',kind='AREA',size=3,rot=(math.radians(50),0,math.radians(-25)));s.sh=Shutter();s.f=founder((0,0,0),1.38);s.H=bulb(power=0,s=1.35,cord=.02);s.hp=s.energy(s.H['light']);s.H['mat'].node_tree.nodes['E'].inputs[1].default_value=7
        s.B=bulb(power=72,s=1.1,cord=.43,idea=False);s.B['root'].location=(0,.75,3.0);s.pw=s.energy(s.B['light']);s.em=s.strength(s.B['mat']);a,b=night(1,0);s.w=s.energy(b);s.sg=[s.energy(fill(0,(x,-1.3,4.2),1.1,(1.35,0,0),'#FFB066')) for x in(-1.0,1.0)];s.fl=s.energy(fill(0));stool(loc=(-1.25,-.5,0));plant(loc=(1.35,-.5,0),s=2.4,c=CLAY)
    def pose(s,T):
        s.sh.set(shut(T));o=ss(T,19.65,20.2);s.pw.energy=80*o;s.em.default_value=9*o;s.fl.energy=20*o
        for i,e in enumerate(s.sg):e.energy=16*sign_on(T,i*.12)
        s.w.energy=60*sign_on(T,.1);f=s.f;c=1.38;q=eo(T,17.5,18.5,2);x=-1.5+1.2*q;mv=1-ss(T,18.2,18.5);a=math.pi*.62*(1-ss(T,18.3,18.7))+math.pi*.80*ss(T,18.3,18.7);h=0
        for t in(19.02,19.62):h+=.20*4*lin(T,t,t+.28)*(1-lin(T,t,t+.28))
        turn=ss(T,20.05,20.35);a=a*(1-turn)+math.pi*2.04*turn;f['root'].location=(x,-.85,h);walk(f,T,9,mv);f['root'].rotation_euler.z=a;f['head'].rotation_euler=(-.42*ss(T,18.3,18.6)*(1-turn),0,0)
        put(f['arms'][0],(-.17,-.28,.74),f['body']);put(f['arms'][1],(.17,-.28,.74),f['body']);d=.40*c;s.H['root'].location=(x+d*math.sin(a),-.85-d*math.cos(a),1.50*c+.19+h);s.hp.energy=60
def sign_on(T,d=0):
    t=T-18.96-d
    return 0 if t<0 else .5 if t<.05 else .15 if t<.10 else 1+.5*math.exp(-t*6)
# ---------------------------------------------------------------- G: the gap in the bazaar where people are waiting
class G(Shot):
    def __init__(s):
        super().__init__();sky('#2B2F78',.14);bazaar(s,(1,1))
        for i,g,m,l in s.st:m.node_tree.nodes['E'].inputs[1].default_value=8;l.data.energy=70
        s.p=folk(6,3,1.22);s.A=[(2.6,1.55),(3.3,2.0),(2.55,3.25),(3.35,2.95),(1.7,1.15),(1.65,3.65)];s.f=founder((0,0,0),1.42);s.B=bulb(power=0,s=1.45,cord=.02);s.pw=s.energy(s.B['light']);s.em=s.strength(s.B['mat']);lamp((-6,-3,9),1700,'#7C8CFF',kind='AREA',size=4,rot=(math.radians(42),0,math.radians(-60)));s.q=s.energy(fill(150,(-3.5,2.2,3.0),2.5,(math.radians(80),0,math.radians(-90))))
        for i in range(2):box((3.6,1.9+1.0*i,0),(.02,.02,.02),WOOD())
    def pose(s,T):
        q=eio(T,20.9,22.45,1.8);x=-1.6+3.0*q;y=.0+2.4*q;f=s.f;f['root'].location=(x,y,0);mv=1-ss(T,22.2,22.55);walk(f,T,9,mv);f['root'].rotation_euler.z=1.05*mv-.95*(1-mv);h=(.0,-.30,1.02);put(f['arms'][0],(-.17,-.28,.74),f['body']);put(f['arms'][1],(.17,-.28,.74),f['body'])
        on=1+.9*math.exp(-max(0,T-22.5)*3)*(T>22.5);s.pw.energy=130*on;s.em.default_value=7*on;a=f['root'].rotation_euler.z;c=1.42;d=.40*c;s.B['root'].location=(x+d*math.sin(a),y-d*math.cos(a),1.48*c+.17+f['body'].location.z*c);s.B['root'].rotation_euler=(0,0,-1.2)
        for i,p in enumerate(s.p):
            X,Y=s.A[i];idle(p,T,i*1.7);t=22.45+.05*i;u=ss(T,21.6+.1*i,22.2+.1*i);j=.20*abs(math.sin((T-t)*7))*math.exp(-max(0,T-t)*2.2)*(T>t);p['root'].location=(X,Y,j);w=math.atan2(-(x-X),(y-Y)) ;w=math.atan2(x-X,-(y-Y));p['root'].rotation_euler.z=w
            for k,m in enumerate(p['arms']):m.rotation_euler=(-2.6*back(T,t,t+.25)*(1-ss(T,23.3,23.7)),-(k*2-1)*.35,0)
# ---------------------------------------------------------------- H: three drinks, and where people line up
class H(Shot):
    def __init__(s):
        super().__init__();sky('#3A1A44',.22);box((0,3,-.1),(30,16,.1),mat('#7A2A66',.85,var=.15,scale=1.4,bump=.15),bev=0);box((0,4.2,-.1),(30,.1,12),mat('#7A2A66',.9,var=.15,scale=1.2,bump=.15),bev=0);W=WOOD();s.x=(-1.15,0,1.15)
        for x,c in zip(s.x,(TEAL,OCHRE,MAG)):cyl((x,1.0,0),.36,1.05,mat(CREAM,.6),bev=.02);cyl((x,1.0,1.05),.46,.06,W,bev=.02);[cyl((x,1.0,.12+.2*k),.366,.09,mat(c,.6),bev=.004) for k in range(5)]
        g=grp((s.x[0],1.0,1.11));lathe([(0,0),(.12,0),(.17,.42),(.16,.42),(0,.40)],mat('#E9A0B4',.25,coat=.5),parent=g);tube([(0,0,.3),(.09,0,.66)],.016,mat(CREAM,.4),g)
        c=cup(loc=(s.x[1],1.0,1.11),s=4.6);g=grp((s.x[2],1.0,1.11));lathe([(0,0),(.12,0),(.16,.1),(.165,.26),(.15,.26),(0,.24)],mat('#F2EDE2',.25,coat=.6),parent=g);cyl((0,0,.235),.15,.01,mat('#8FA83C',.3),g);tube(arc(.18,.14,.07,-100,100,12),.017,mat('#F2EDE2',.25,coat=.6),g)
        s.p=folk(8,4,1.02);D=[(1,0),(1,1),(0,0),(1,2),(2,0),(1,3),(0,1),(1,4)];s.d=[((s.x[a]+(.10 if b%2 else -.10)*(b>0),.18-.62*b,0)) for a,b in D];r=random.Random(1);s.o=[(x*2.6+r.uniform(-.4,.4),-3.6 if x else -4.2,0) for x in[(-1)**i for i in range(8)]]
        lamp((-1.6,-2.8,5.2),2200,'#FFD0A0',.2);lamp((2.8,-.6,4.2),700,'#FF9A60',.2);lamp((-4,-6,8),900,'#8C8CFF',kind='AREA',size=4,rot=(math.radians(45),0,math.radians(-30)))
    def pose(s,T):
        for i,p in enumerate(s.p):
            t=23.72+.10*i;A,B=s.o[i],s.d[i];n=2;u=lin(T,t,t+.50)
            m=[A[k]+(B[k]-A[k])*.5 for k in range(3)]
            if T<t+.25:hop(p,T,t,t+.25,A,m,.32)
            else:hop(p,T,t+.25,t+.50,m,B,.32)
            p['root'].rotation_euler.z=math.pi;f=ss(T,t+.55,t+.8);p['head'].rotation_euler.z=.25*math.sin(T*3+i)*f
            for k,a in enumerate(p['arms']):a.rotation_euler=(-1.6*back(T,t+.5,t+.7)*(i in(0,2,4)) if k else 0,-(k*2-1)*.25,0)
# ---------------------------------------------------------------- I: the same money, split three ways
class I(Shot):
    def __init__(s):
        super().__init__();sky('#7A4A70',.5);box((0,.6,-.08),(8,4,.08),WOOD(),bev=0);box((0,2.4,-.1),(9,.1,6),mat('#7A2464',.9,var=.2,scale=1.5,bump=.25),bev=0);s.c=[];me=coinm(.066,.02);r=random.Random(7);gl=clear(edge=.45);X=(-.52,0,.52);N=(30,18,40)
        for j,(x,n) in enumerate(zip(X,N)):
            g=lathe([(0,.004),(.17,.004),(.19,.02),(.19,.44),(.165,.50),(.165,.55),(.158,.55),(.158,.50),(.182,.435),(.182,.024)],gl,(x,0,0),n=48);g.visible_shadow=False;tube([(x+.17*math.cos(a*.2618),.17*math.sin(a*.2618),.545) for a in range(24)],.012,mat((TEAL,MAG,OCHRE)[j],.4),closed=True)
            for i in range(n):
                a=i*2.4;q=.105*math.sqrt((i%5)/4);h=Vector((x+q*math.cos(a),q*math.sin(a),.03+.046*(i//5)+.009*(i%5)));s.c.append([obj(me,h),h,24.98+1.12*(i+.33*j)/N[j],(r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(0,6)),r.uniform(-1,1)])
        g=grp((X[0],-.36,0));carton(TEAL,(.13,.09,.16),p=g,loc=(-.09,0,0));tin(ORG,h=.13,r=.055,p=g,loc=(.07,-.02,0));g.location.y=-.5;g=grp((0,-.5,0));box((0,0,0),(.2,.14,.13),mat(CREAM,.6),g)
        bm=bmesh.new();v=[bm.verts.new(q) for q in((-.13,-.09,.13),(.13,-.09,.13),(.13,.09,.13),(-.13,.09,.13),(-.13,0,.23),(.13,0,.23))];[bm.faces.new([v[i] for i in f]) for f in((0,1,2,3),(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5))];obj(_mesh(bm,mat(MAG,.6),False),parent=g);box((0,-.072,0),(.05,.01,.085),mat(PLUM,.6),g,bev=.003);plant(loc=(X[2],-.5,0),s=.8,c=OCHRE)
        lamp((-1.0,-1.6,2.5),210,'#FFC890',.1);lamp((1.2,1.5,1.9),110,'#FF9A50',.15);fill(130,(1.8,-2.4,1.8),1.6,(1.1,0,.6),'#E0B0FF')
    def pose(s,T):
        for o,h,t,ro,k in s.c:
            q=lin(T,t,t+.26);v=1 if T>t else 1e-4;o.scale=(v,)*3;o.location=(h.x*(1-(1-q)**2*.0)+(1-q)*(h.x*-.0+k*.05),h.y+(1-q)*.04*k,h.z+(1.75)*(1-q*q));a=(1-q)*6*k;o.rotation_euler=(ro[0]*q+a,ro[1]*q+a*.6,ro[2])
# ---------------------------------------------------------------- J: she pours, from a height, the way chai is poured
class J(Shot):
    def __init__(s):
        super().__init__();sky('#7A4A70',.3);w=mat('#A2467F',.85,var=.18,scale=2.2,bump=.22);box((0,1.95,-.5),(9,.1,6),w,bev=0);box((0,1,-.1),(9,4,.1),w,bev=0);g=grp((0,.42,0));box((0,0,0),(3.1,.5,.92),mat('#7A2A62',.7,var=.2,bump=.2,scale=4),g);box((0,-.01,.92),(3.2,.6,.06),WOOD(),g)
        h=grp((0,1.74,1.28));box((0,0,-.04),(3.6,.34,.04),WOOD(),h)
        s.f=founder((.12,.95,.08),1.45);s.cx=(-.98,-.76,-.54,-.32);s.c=[cup(loc=(x,.26,.98),fill=False,s=1.45) for x in s.cx];s.tea=[[q for q in c.children if q.name.startswith('tea')][0] for c in s.c];s.k=kettle(s=1.05,c=ORG,metal=0);s.m=mat(CHAI,.2,emit=.12);s.st=cyl((0,0,0),1,1,s.m,bev=0,n=16);tray(loc=(.80,.36,.98),kind='samosa');jar('#C98A4A',MAG,.34,.12,loc=(1.12,.5,.98))
        s.B=bulb(power=72,s=1.25,cord=.30);s.B['root'].location=(0,0,-9);lamp((-.5,-.2,3.3),95,'#FFC07A',.08);night(.6,40);fill(40);r=random.Random(3)
        for i in range(9):
            if abs(i-4)>1:tin([TEAL,ORG,CREAM,OCHRE][i%4],h=.22,loc=(-1.2+.3*i,1.72,1.28))
    def x(s,T):                                                          # the spout travels along the glasses
        t=[26.62,27.12,27.32,27.78,27.98,28.42,28.60,29.3];X=s.cx
        for i in range(4):
            if T<=t[2*i+1]:return X[i] if T>=t[2*i] or i==0 else X[i-1]+(X[i]-X[i-1])*ss(T,t[2*i-1],t[2*i]),(T>=t[2*i]),i,lin(T,t[2*i],t[2*i+1])
        return X[3],True,3,1.
    def pose(s,T):
        x,p,i,q=s.x(T);up=.21*math.sin(math.pi*q) if p else 0;tz=1.46+up;tilt=.62+.10*math.sin(math.pi*q)*p-.12*(not p);s.k.rotation_euler=(0,tilt,math.pi)
        # spout tip in the kettle's own space is (.27,0,.21)*1.05
        M=s.k.rotation_euler.to_matrix();tip=M@Vector((.28,0,.21));sx=x+.0;s.k.location=Vector((sx,.26,tz))-tip
        L=max(.02,tz-1.02);s.st.location=(sx,.26,1.02) if p and q<.98 else (sx,.26,-5);w=.0085*(1+.12*math.sin(T*47));s.st.scale=(w,w,L)
        for k,t in enumerate(s.tea):v=(1. if k<i else q if k==i and p else .0);t.scale=(.86+.14*v,.86+.14*v,max(.02,v))
        f=s.f;idle(f,T);h=M@Vector((0,0,.30));H=s.k.location+h;b=Vector((H.x-.10,H.y-.95,H.z-.08))/1.45;b=Vector((H.x-.12+.02,H.y-.95,H.z-.08-.06))/1.45;put(f['arms'][0],b,f['body']);put(f['arms'][1],(.24,-.30,.60),f['body']);f['head'].rotation_euler=(.16,0,-.35+.12*math.sin(T*2)+(x*.3));s.B['root'].rotation_euler.y=swing(T)
        for k,a in enumerate(f['arms']):a.scale=(1,1,1)
        d=(b-f['arms'][0].location).length;f['arms'][0].scale=(1,1,max(.8,min(2.6,d/.292)))
# ---------------------------------------------------------------- K: the idea goes up, the shop comes out, the shutter comes down
class K(Shot):
    def __init__(s):
        super().__init__();room();s.G=Goods();s.sh=Shutter(tex=SHUTTER_TEX);s.f=founder((0,1.02,0));s.c=[person((-1.16,-.95,0),0,CREAM,PLUM,head='cap',hc=CREAM,s=1.22,rot=2.55),person((1.2,-.9,0),3,ROSE,PLUM,head='dupatta',hc=MAG,s=1.18,rot=-2.4)]
        s.B=bulb(power=72,s=1.25,cord=.43);s.pw=s.energy(s.B['light']);s.em=s.strength(s.B['mat']);night();s.fl=s.energy(fill(26));s.sg=s.energy(fill(0,(0,-2.6,3.4),2.4,(1.2,0,0),'#FFD0A0'))
    def pose(s,T):
        s.sh.set(shut(T));on=bulb_on(T);s.em.default_value=7*on;s.fl.energy=26
        up=eio(T,30.86,31.22,2.6);y=.62-.07*up;z=1.60+(3.0-1.60)*up;zz=1.70+(BZ-1.70)*up;r=3.0-BZ;s.B['root'].location=(0,y,zz+r);s.B['root'].rotation_euler.y=swing(T)*up+.10*math.exp(-max(0,T-31.22)*3)*math.sin((T-31.22)*12)*(T>31.22);s.pw.energy=72*on*(.55+.45*up);q=.05+.95*up;s.B['cord'].scale.z=q;s.B['cord'].location.z=-s.B['cl']*(1-q)
        s.G.set(lambda d,i:back(T,31.16+.26*d,31.52+.30*d,1.5),(0,.55,BZ))
        f=s.f;idle(f,T);hold=1-ss(T,30.86,31.05);w=math.sin(T*13)*.10;ch=ss(T,31.3,31.5);f['head'].rotation_euler=(.10*hold-.35*ss(T,30.9,31.1)*(1-ch),0,.08*math.sin(T*1.6))
        for i,a in enumerate(f['arms']):
            sg=i*2-1;h=Vector((sg*.10,-.27,.80));u=Vector((sg*.22,-.2,1.0));v=Vector((-.42+w,-.1,.98)) if i==0 else Vector((.25,-.3,.62));q=h.lerp(u,1-hold).lerp(v,ch);put(a,q,f['body'])
        for i,c in enumerate(s.c):
            x,y=((-1.16,-.95),(1.2,-.9))[i];sg=i*2-1;t=31.52+.12*i;idle(c,T,i*2);hop(c,T,t,t+.34,(x+sg*1.9,y-.5,0),(x,y,0),.45)
            for k,m in enumerate(c['arms']):m.rotation_euler=(-2.5*back(T,t+.34,t+.55)*(1-ss(T,32.5,32.8)),-(k*2-1)*.3,0)
            if T>32.7:q=ss(T,32.62,33.05);c['root'].location=(x+sg*1.9*q,y-.4*q,.12*abs(math.sin(q*9)))
        s.sg.energy=42*ss(T,32.62,33.0)
SHUTTER_TEX=None
