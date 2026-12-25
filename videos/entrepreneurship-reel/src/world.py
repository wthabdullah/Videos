"""The shop, and what fills it. World: x right, y into the shop, z up, metres. The opening is 3.2 wide and 3.0 high, front wall at y=0."""
from lib import *
from lib import _mesh
def reset(samples=8,pct=100,fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True);import lib;lib._m.clear();s=bpy.context.scene;r=s.render;r.engine='CYCLES';r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=pct;r.fps=fps;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.compression=15
    y=s.cycles;y.device='CPU';y.samples=samples;y.use_adaptive_sampling=False;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.denoising_input_passes='RGB_ALBEDO_NORMAL';y.max_bounces=5;y.diffuse_bounces=2;y.glossy_bounces=2;y.transparent_max_bounces=10;y.transmission_bounces=0;y.caustics_reflective=False;y.caustics_refractive=False;y.sample_clamp_indirect=4;y.sample_clamp_direct=0;y.blur_glossy=1;y.use_light_tree=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*srgb('#3A3F8A'),1);w.node_tree.nodes['Background'].inputs[1].default_value=.10
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);s.collection.objects.link(o);s.camera=o;c.sensor_fit='VERTICAL';c.clip_end=200;return s
def sky(c,k):
    b=bpy.context.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(*srgb(c),1);b.inputs[1].default_value=k
def room(fascia=True,wall='#A2467F',wall2='#8A2F6A'):
    P=empty('room');w=mat(wall,.85,var=.18,scale=2.2,bump=.22);tile=mat('#D8C6AE',.4,kind='tile',scale=3.0,c2='#8E3C6C',coat=.2)
    box((0,.95,-.1),(3.3,2.1,.1),tile,P,bev=0);box((0,1.95,0),(3.4,.1,3.1),w,P,bev=0);box((-1.65,.95,0),(.1,2.1,3.1),w,P,bev=0);box((1.65,.95,0),(.1,2.1,3.1),w,P,bev=0);box((0,.95,3.0),(3.4,2.1,.1),mat('#C98BB0',.9),P,bev=0)
    if fascia:
        f=mat('#6A1D58',.9,var=.22,scale=1.6,bump=.3);box((0,-.05,3.0),(6.4,.1,3.4),f,P,bev=0);box((-2.4,-.05,-.1),(1.6,.1,3.1),f,P,bev=0);box((2.4,-.05,-.1),(1.6,.1,3.1),f,P,bev=0)
        t=mat('#D8B48A',.7,var=.2,scale=5,bump=.2);box((-1.655,-.11,0),(.09,.06,3.09),t,P);box((1.655,-.11,0),(.09,.06,3.09),t,P);box((0,-.12,3.0),(3.4,.09,.1),t,P)      # frame round the opening
        box((0,-.9,-.12),(9,1.6,.12),mat('#8A7C86',.85,var=.25,scale=3,bump=.3),P,bev=.02);box((0,-5.2,-.24),(14,7.2,.12),mat('#4A4250',.9,var=.3,scale=2,bump=.3),P,bev=0)
    return P
class Shutter:
    """Steel roller shutter: 46 slats. up=0 closed, 1 fully open."""
    def __init__(s,c='#E9DCC6',base=MAG,tex=None,y=-.06):
        s.root=empty('shutter',(0,y,0));H=3.02;s.H=H;n=38;h=H/n;bm=bmesh.new();uv=bm.loops.layers.uv.new();W=1.6;prof=[(0,0),(-.012,.18),(-.018,.5),(-.012,.82),(0,1)]
        for i in range(n):
            R=[[bm.verts.new((x,q,(i+t)*h)) for x in(-W,W)] for q,t in prof]
            for k in range(4):
                f=bm.faces.new((R[k][0],R[k][1],R[k+1][1],R[k+1][0]))
                for l in f.loops:l[uv].uv=((l.vert.co.x+W)/(2*W),l.vert.co.z/H)
        m=image_mat(tex,.45) if tex else mat(c,.45,var=.1,scale=3)
        me=_mesh(bm,m);s.o=obj(me,(0,0,0),s.root);box((0,-.01,-.03),(3.2,.05,.07),mat('#7A5A3A',.4,metal=.6),s.root);cyl((0,-.05,.05),.03,.03,mat('#C79A45',.3,metal=1),s.root,rot=(1.57,0,0))
    def set(s,up,jit=0):s.root.location.z=up*3.06+jit
class Goods:
    """Everything the shop sells. items: [(object, home, size order)]; k in 0..1 puts each thing between the bulb (0) and its home (1)."""
    def __init__(s,detail=1):
        s.items=[];s.furn=[];r=random.Random(4);W=WOOD()
        for i,z in enumerate((1.28,1.80,2.32)):
            g=grp((0,1.74,z));box((0,0,-.04),(2.9,.34,.04),W,g);[box((x,.05,-.16),(.04,.2,.12),W,g) for x in(-1.2,0,1.2)];s.furn.append(g)
        cols=[OCHRE,TEAL,ORG,CREAM,CLAY,ROSE,JUN,MAG]
        for i,z in enumerate((1.28,1.80,2.32)):
            x=-1.36
            while x<1.38:
                k=r.random();loc=(x+.07,1.70+r.uniform(-.02,.02),z);c=cols[r.randrange(8)]
                if i==1 and abs(x-.0)<.28:x+=.1;continue
                if k<.42:g=jar(c,r.choice([MAG,CREAM,INK,ORG]),r.uniform(.23,.32),.085,loc=loc);w=.2
                elif k<.72:g=tin(c,r.choice([CREAM,PLUM,OCHRE]),r.uniform(.17,.3),.075,loc=loc);w=.18
                elif k<.88:g=carton(c,(.14,.1,r.uniform(.18,.3)),r.choice([CREAM,PLUM]),loc=loc);w=.17
                else:g=plant(loc=loc,s=1.05,c=r.choice([CLAY,CREAM]),seed=i);w=.24
                s.items.append(g);x+=w+r.uniform(.0,.03)
        g=grp((0,.42,0));box((0,0,0),(2.5,.5,.92),mat('#7A2A62',.7,var=.2,bump=.2,scale=4),g);box((0,-.01,.92),(2.62,.6,.06),W,g)
        n=11;pm=[mat(c,.6) for c in(OCHRE,CREAM)]
        for i in range(n):box((-1.25+2.5*(i+.5)/n,-.262,.06),(2.5/n-.03,.02,.8),pm[i%2],g,bev=.006)
        s.counter=g;s.furn.append(g);T=.98
        for f,l in((lambda l:stove(loc=l),(.72,.42,T)),(lambda l:kettle(loc=l,s=1.25,c=ORG,metal=0),(.72,.42,T+.12)),(lambda l:tray(loc=l,kind='samosa'),(-.98,.36,T)),(lambda l:tray(loc=l),(-.52,.34,T)),(lambda l:jar('#C98A4A',MAG,.34,.12,loc=l),(-1.08,.6,T)),(lambda l:jar(CREAM,ORG,.3,.11,loc=l),(1.12,.52,T))):s.items.append(f(l))
        for i in range(4):s.items.append(cup(loc=(.10+.12*i,.26+.015*(i%2),T),s=1.05))
        for i,x in enumerate((-1.32,-1.0,1.0,1.32)):
            g=grp((x,.28,3.0));z=-.42-.1*(i%2);tube([(0,0,0),(0,0,z)],.005,mat(INK,.5),g)
            lathe([(0,0),(.06,.0),(.1,-.06),(.105,-.14),(.09,-.16),(0,-.165)] if i in(1,2) else [(0,0),(.13,-.01),(.15,-.05),(.15,-.06),(0,-.02)],mat(('#C9CDD2','#C98A4A',ORG,'#C9CDD2')[i],.28,metal=.9),(0,0,z),g);s.items.append(g)
        s.stools=[stool(loc=(-1.05,-.55,0),c=TEAL),stool(loc=(1.05,-.6,0),c=ORG)];s.items+=s.stools
        s.flags=[];fm=[mat(c,.8) for c in(OCHRE,CREAM,MAG,ORG,TEAL)]
        P=[(-1.55+3.1*i/26,.02,2.93-.24*(1-((i/13)-1)**2)) for i in range(27)];g=grp((0,.05,0));tube(P,.004,mat(CREAM,.6),g)
        for i in range(1,26,1):
            x,y,z=P[i];me=quad([(-.05,0,0),(.05,0,0),(0,0,-.13)],fm[i%5],((0,0),(1,0),(0,1)));obj(me,(x,y-.004,z),g)
        g['far']=1;s.items.append(g);s.all=s.furn+s.items;s.home=[(o.location.copy(),o.rotation_euler.copy(),o.scale.x) for o in s.all]
        rr=random.Random(9);s.del_=[rr.random() for _ in s.all];s.ang=[rr.uniform(-1,1) for _ in s.all]
    def set(s,fn,bulb):
        """fn(delay 0..1, i) -> k. 0 = inside the bulb, 1 = at home. Overshoot above 1 gives a little hop."""
        B=Vector(bulb)
        for i,o in enumerate(s.all):
            h,ro,sc=s.home[i];k=fn(s.del_[i],i);q=min(1,max(0,k))
            if i<len(s.furn) or o.get('far'):P0=h+Vector((0,0,0));c=P0
            p=B.lerp(h,q);side=Vector((s.ang[i]*.9,-.75,.35*s.ang[(i*7)%len(s.ang)]))*math.sin(math.pi*q);o.location=p+side*(1-q*.35)+Vector((0,0,max(0,k-1)))
            a=(1-q);o.rotation_euler=(ro.x+a*2.2*s.ang[i],ro.y+a*3*s.ang[(i*5)%len(s.ang)],ro.z+a*5*s.ang[(i*3)%len(s.ang)]);z=max(1e-4,sc*min(1,q**.75*1.0));o.scale=(z,)*3
