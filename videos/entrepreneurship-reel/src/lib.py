"""Modelling kit for the little chai shop. Everything is built from code: no downloaded models."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
def srgb(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v)
MAG,ORG,PLUM,CREAM,OAT,INK='#A7248D','#EE842A','#5D164D','#F6F1E9','#E7DFCF','#1A1418'
OCHRE,TEAL,ROSE,CLAY,JUN='#D9A02E','#1F6B6E','#D9A8BE','#B4573A','#5E7153'
_m={}
def mat(c,rough=.55,emit=0,metal=0,bump=0,scale=8,var=0,coat=0,kind='',c2=None):
    key=(c,rough,emit,metal,bump,scale,var,coat,kind,c2)
    if key in _m:return _m[key]
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']
    col=(*srgb(c),1);b.inputs['Base Color'].default_value=col;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    if emit:b.inputs['Emission Color'].default_value=col;b.inputs['Emission Strength'].default_value=emit
    if var or bump or kind:
        tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');L.new(tc.outputs['Object'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2;L.new(mp.outputs[0],n.inputs['Vector']);fac=n.outputs[0]
        d=(*srgb(c2),1) if c2 else(*[x*(1-var) for x in col[:3]],1)
        if kind=='wood':mp.inputs['Scale'].default_value=(.35,4,4);n.inputs['Distortion'].default_value=1.2
        if kind=='tile':
            k=N.new('ShaderNodeTexChecker');k.inputs['Scale'].default_value=scale;L.new(tc.outputs['Object'],k.inputs['Vector']);k.inputs['Color1'].default_value=col;k.inputs['Color2'].default_value=d;L.new(k.outputs[0],b.inputs['Base Color'])
        else:
            r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=d;r.color_ramp.elements[1].color=col;L.new(fac,r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
        if bump:
            u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;L.new(fac,u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    _m[key]=m;return m
def glow(c,s):                                                          # plain emitter, strength can be animated through .node_tree
    m=bpy.data.materials.new('g');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=(*srgb(c),1);e.inputs[1].default_value=s;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);return m
def glass(tint='#FFF4E2',op=.10,rough=.03):                              # thin glass: mostly clear, bright at the rim. No refraction, so no noise
    m=bpy.data.materials.new('gl');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;t=N('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*srgb(tint),1);g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=rough;f=N('ShaderNodeLayerWeight');f.inputs[0].default_value=.22;a=N('ShaderNodeMath');a.operation='ADD';a.inputs[1].default_value=op;x=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');k=nt.links.new;k(f.outputs['Fresnel'],a.inputs[0]);k(a.outputs[0],x.inputs[0]);k(t.outputs[0],x.inputs[1]);k(g.outputs[0],x.inputs[2]);k(x.outputs[0],o.inputs[0]);return m
def clear(tint='#FFFFFF',edge=.5,c='#FFE9D6'):                           # jar and tumbler glass: clear, with a pale rim that never goes black
    m=bpy.data.materials.new('cl');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;k=nt.links.new;t=N('ShaderNodeBsdfTransparent');e=N('ShaderNodeEmission');e.inputs[0].default_value=(*srgb(c),1);e.inputs[1].default_value=edge;g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.05;a=N('ShaderNodeAddShader');k(e.outputs[0],a.inputs[0]);k(g.outputs[0],a.inputs[1]);f=N('ShaderNodeLayerWeight');f.inputs[0].default_value=.12;p=N('ShaderNodeMath');p.operation='MULTIPLY_ADD';p.inputs[1].default_value=.55;p.inputs[2].default_value=-.02;x=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');k(f.outputs['Facing'],p.inputs[0]);k(p.outputs[0],x.inputs[0]);k(t.outputs[0],x.inputs[1]);k(a.outputs[0],x.inputs[2]);k(x.outputs[0],o.inputs[0]);return m
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:o.parent=parent
    return o
def empty(name='e',loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None);o.location=loc;return link(o,parent)
def _mesh(bm,m,smooth=True,name='o'):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for x in(m if isinstance(m,(list,tuple)) else[m]):me.materials.append(x)
    if smooth:
        me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
    return me
def obj(me,loc=(0,0,0),parent=None,rot=(0,0,0),s=1):
    o=bpy.data.objects.new(me.name,me);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3 if isinstance(s,(int,float)) else s;return link(o,parent)
def boxm(dx,dy,dz,m,bev=.012,seg=2):                                     # origin at the centre of the base
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(dx,dy,dz),verts=bm.verts);bmesh.ops.translate(bm,vec=(0,0,dz/2),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,dx*.4,dy*.4,dz*.4),segments=seg,affect='EDGES',profile=.5)
    return _mesh(bm,m)
def box(loc,d,m,parent=None,rot=(0,0,0),bev=.012):return obj(boxm(*d,m,bev),loc,parent,rot)
def lathem(prof,m,n=32,mi=None):                                         # prof: [(radius,z)...]; mi: material index for each span
    bm=bmesh.new();R=[]
    for r,z in prof:R.append([bm.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)] if r>1e-5 else[bm.verts.new((0,0,z))])
    for k in range(len(R)-1):
        a,b=R[k],R[k+1]
        for i in range(n):
            j=(i+1)%n
            if len(a)==1 and len(b)==1:continue
            v=[a[0],b[j],b[i]] if len(a)==1 else[a[i],a[j],b[0]] if len(b)==1 else[a[i],a[j],b[j],b[i]]
            f=bm.faces.new(v)
            if mi:f.material_index=mi[k]
    return _mesh(bm,m)
def lathe(prof,m,loc=(0,0,0),parent=None,n=32,rot=(0,0,0),s=1,mi=None):return obj(lathem(prof,m,n,mi),loc,parent,rot,s)
def cylm(r,h,m,bev=.008,n=28,r2=None):
    r2=r if r2 is None else r2;b=min(bev,h*.3,r*.5);return lathem([(0,0),(r-b,0),(r-b*.3,b*.3),(r,b),(r2,h-b),(r2-b*.3,h-b*.3),(r2-b,h),(0,h)],m,n)
def cyl(loc,r,h,m,parent=None,rot=(0,0,0),bev=.008,n=28,r2=None):return obj(cylm(r,h,m,bev,n,r2),loc,parent,rot)
def ballm(r,m,seg=24,sz=1):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+2,radius=r);bmesh.ops.scale(bm,vec=(1,1,sz),verts=bm.verts);return _mesh(bm,m)
def ball(loc,r,m,parent=None,seg=24,sz=1):return obj(ballm(r,m,seg,sz),loc,parent)
def tube(pts,r,m,parent=None,loc=(0,0,0),closed=False,res=3,kind='POLY',rot=(0,0,0)):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True;S=pts if isinstance(pts[0][0],(list,tuple,Vector)) else[pts]
    for P in S:
        s=c.splines.new('POLY');s.points.add(len(P)-1)
        for q,p in zip(s.points,P):q.co=(*p,1)
        s.use_cyclic_u=closed;s.use_smooth=True
    c.materials.append(m);o=bpy.data.objects.new('t',c);o.location=loc;o.rotation_euler=rot;return link(o,parent)
def arc(cx,cz,r,a0,a1,n=16,y=0):return[(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),y,cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def spline(P,n=8):                                                      # Catmull-Rom through points
    P=[Vector(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for k in range(n):
            t=k/n;a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return[tuple(v) for v in o+[P[-1]]]
def quad(p,m,uv=((0,0),(1,0),(1,1),(0,1))):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new(q) for q in p]);l=bm.loops.layers.uv.new();
    for lp,u in zip(f.loops,uv):lp[l].uv=u
    me=bpy.data.meshes.new('q');bm.to_mesh(me);bm.free();me.materials.append(m);return me
def image_mat(path,rough=.6,emit=0,alpha=False,base=None):
    m=bpy.data.materials.new('im');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='CLIP';b.inputs['Roughness'].default_value=rough;nt.links.new(i.outputs[0],b.inputs['Base Color'])
    if alpha:nt.links.new(i.outputs[1],b.inputs['Alpha'])
    return m
def cutball(r,planes,m,thick=.012,offs=1,seg=48,sz=1):                  # a sphere cut by planes (point, normal pointing at what is removed)
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r)
    if sz!=1:bmesh.ops.scale(bm,vec=(1,1,sz),verts=bm.verts)
    for co,no in planes:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    me=_mesh(bm,m);return me
def shell(me,loc,parent,thick=.012,rot=(0,0,0)):
    o=obj(me,loc,parent,rot);d=o.modifiers.new('s','SOLIDIFY');d.thickness=thick;d.offset=1;b=o.modifiers.new('b','BEVEL');b.width=thick*.42;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.9;return o
# ---------- light
def lamp(loc,power,c,r=.05,parent=None,kind='POINT',size=1,rot=(0,0,0)):
    l=bpy.data.lights.new('l',kind);l.energy=power;l.color=srgb(c)
    if kind=='AREA':l.size=size
    else:l.shadow_soft_size=r
    o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=rot;return link(o,parent)
# ---------- the bulb, with "idea" written in its filament
def idea_path():
    """'idea' as four single strokes of wire, in x-heights: (list of strokes)."""
    A=lambda cx,cy,r,a0,a1,n=18:[(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),0,cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    return[[(-2.25,0,1.0),(-2.25,0,0)],A(-1.42,.5,.5,40,320,24)[::-1]+[(-.98,0,.80),(-.92,0,1.0)][:0],[(-.92,0,1.75),(-.92,0,0)],A(-1.42,.5,.5,-40,40,6),[(-.38,0,.52),(.60,0,.52)]+A(.11,.5,.49,4,312,24),A(1.44,.5,.5,0,360,28),[(1.94,0,1.0),(1.94,0,0)]]
def bulb(parent=None,power=60,s=1.0,idea=True,cord=1.2):
    """Origin at the cord's top. The glass centre is at z=-(cord+.16)*s."""
    R=empty('bulb',parent=parent);b=empty('b',(0,0,-cord),R);black=mat(INK,.35);brass=mat('#C79A45',.28,metal=1)
    cb=tube([(0,0,0),(0,0,-cord)],.007,black,R);lathe([(0,.05),(.02,.05),(.03,.03),(.034,-.03),(.0,-.032)],black,(0,0,0),b);lathe([(0,-.03)]+[(.028+(.003 if i%2 else 0),-.03-.006*i) for i in range(8)]+[(0,-.078)],brass,(0,0,0),b)
    g=glass();pro=[(.024,-.075),(.028,-.095),(.045,-.125),(.075,-.165),(.105,-.21),(.12,-.26),(.115,-.305),(.09,-.345),(.05,-.37),(0,-.378)]
    pr=[(p[0],p[2]) for p in spline([(a,0,c) for a,c in pro],5)];pr[-1]=(0,pr[-1][1]);G=lathe([(max(0,a),c) for a,c in pr],g,(0,0,0),b,n=48);G.visible_shadow=False
    f=glow('#FFA040',7);fo=empty('f',(.006,0,-.285),b);k=.0385
    if idea:
        o=tube([[(x*k,0,z*k) for x,_,z in w] for w in idea_path()],.0040,f,fo);d=ball((-2.25*k,0,1.45*k),.0066,f,fo,12);o.visible_shadow=d.visible_shadow=False
        wire=mat('#8A6A40',.4,metal=1);tube([[(-2.25*k,0,0),(-2.25*k,0,-.014),(-2.7*k,0,-.012),(-2.75*k,0,.05),(-.012,0,.17),(-.012,0,.2)],[(1.94*k,0,0),(1.94*k,0,-.014),(2.4*k,0,-.012),(2.6*k,0,.05),(.012,0,.17),(.012,0,.2)],[(-2.25*k,0,-.0),(1.94*k,0,-.0)]],.0014,wire,fo).visible_shadow=False
    else:
        o=tube([(-.03,0,0),(-.02,0,.03),(-.01,0,0),(0,0,.03),(.01,0,0),(.02,0,.03),(.03,0,0)],.003,f,fo,);o.visible_shadow=False
    l=lamp((0,0,-.255),power,'#FFC07A',.045,b);l.visible_camera=False;l.visible_glossy=False;R.scale=(s,)*3
    return dict(root=R,body=b,mat=f,light=l,power=power,glass=G,cord=cb,cl=cord)
# ---------- people: small turned-wood figures
SK=['#D29A6E','#BD7F54','#9C6440','#E0AE86','#7F4E32']
def person(loc=(0,0,0),skin=1,top=OCHRE,leg=CREAM,hair='#1E1210',head='dupatta',hc=CREAM,s=1,rot=0,beard=False,mood=1,parent=None,apron=None):
    R=empty('p',loc,parent);R.rotation_euler.z=rot;R.scale=(s,)*3;B=empty('pb',(0,0,0),R);sk=mat(SK[skin],.5);t=mat(top,.75,bump=.15,scale=60);l=mat(leg,.8);dk=mat(INK,.4)
    for x in(-.075,.075):cyl((x,0,.03),.052,.2,l,B,r2=.062);lathe([(0,0),(.05,0),(.058,.02),(.05,.045),(0,.055)],mat(PLUM if leg!=PLUM else INK,.4),(x,-.02,0),B,s=(1,1.45,1))
    lathe([(0,.2),(.205,.2),(.212,.215),(.19,.34),(.165,.46),(.158,.56),(.15,.64),(.115,.70),(.055,.725),(0,.725)],t,parent=B,n=40)
    if apron:lathe([(.214,.21),(.193,.34),(.169,.46),(.164,.56)],mat(apron,.8),parent=B,n=40)
    H=empty('h',(0,0,.72),B);cyl((0,0,-.02),.05,.07,sk,H);ball((0,0,.165),.155,sk,H,32,1.04)
    hm=mat(hair,.45)
    for x in(-.055,.055):
        e=ball((x,-.143,.17),.0165,dk,H,14);e.scale=(1,.5,1.25);w=ball((x+.005,-.1505,.178),.0048,mat('#FFFFFF',.3,emit=.6),H,8)
        tube(arc(x,.205,.026,150,30,8,-.1445),.0045,hm,H)
        c=ball((x*1.72,-.122,.125),.024,mat('#D9756A' if skin!=4 else '#A24A3C',.7),H,12);c.scale=(1,.3,.7)
    tube(arc(0,.128 if mood>0 else .075,.034,205 if mood>0 else 145,335 if mood>0 else 35,10,-.1485),.0052,mat('#5A1F1C',.5),H);ball((0,-.156,.145),.016,sk,H,12)
    for x in(-.155,.155):ball((x,0,.16),.026,sk,H,12)
    HP=[((0,-.075,.055),(0,-1,-.62))]                                     # hairline: keeps everything behind and above it
    if head=='dupatta':
        d=mat(hc,.85,bump=.12,scale=50);shell(cutball(.163,[((0,-.10,.07),(0,-1,-.75))],hm),(0,.006,.172),H,.010)
        shell(cutball(.176,[((0,-.062,.06),(0,-1,-.42)),((0,0,-.12),(0,0,-1))],d,sz=1.03),(0,.010,.172),H,.013)
        lathe([(.118,.735),(.15,.72),(.178,.67),(.192,.60),(.192,.52),(.184,.505),(.172,.52)],d,parent=B,n=44)
        o=box((.075,-.183,.28),(.095,.016,.27),d,B,rot=(-.10,0,.05),bev=.007)
    elif head=='cap':
        shell(cutball(.160,[((0,-.10,.075),(0,-1,-.9)),((0,0,-.07),(0,-.3,-1))],hm),(0,.006,.172),H,.010);lathe([(.170,.0),(.174,.012),(.170,.085),(.15,.112),(.08,.125),(0,.128)],mat(hc,.8,bump=.2,scale=70),(0,.010,.236),H,rot=(-.10,0,0))
    elif head=='hair':shell(cutball(.162,[((0,-.10,.075),(0,-1,-.85)),((0,0,-.07),(0,-.3,-1))],hm),(0,.006,.172),H,.016)
    if beard:shell(cutball(.158,[((0,0,-.052),(0,-.12,1)),((0,.05,0),(0,1,0))],hm),(0,-.004,.165),H,.012)
    arms=[]
    for x in(-1,1):
        a=empty('a',(x*.145,-.0,.645),B);lathe([(0,.012),(.035,.005),(.047,-.03),(.046,-.12),(.052,-.225),(0,-.228)],t,parent=a,n=20);ball((0,0,-.252),.038,sk,a,16);a.rotation_euler=(0,-x*.22,0);arms.append(a)
    return dict(root=R,body=B,head=H,arms=arms)
def aim(arm,target,body):                                               # point an arm at a spot given in the body's own space
    d=(Vector(target)-arm.location);arm.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# ---------- chai-shop goods. Each returns a mesh list under one empty
def grp(loc=(0,0,0),parent=None):return empty('g',loc,parent)
def jar(c,lid=MAG,h=.24,r=.085,p=None,loc=(0,0,0)):
    g=grp(loc,p);lathe([(0,0),(r*.9,0),(r,.012),(r,h*.78),(r*.8,h*.86),(r*.8,h*.9),(0,h*.9)],mat(c,.18,coat=.6,var=.35,scale=26,bump=.25),parent=g,n=28);cyl((0,0,h*.88),r*.86,h*.15,mat(lid,.35),g);return g
def tin(c,band=CREAM,h=.2,r=.075,p=None,loc=(0,0,0)):
    g=grp(loc,p);cyl((0,0,0),r,h,mat(c,.32,coat=.4),g);cyl((0,0,h*.28),r*1.012,h*.4,mat(band,.5),g,bev=.002);cyl((0,0,h),r*1.03,.018,mat('#C9B79A',.3,metal=1),g);return g
def carton(c,d=(.14,.1,.2),band=CREAM,p=None,loc=(0,0,0)):
    g=grp(loc,p);box((0,0,0),d,mat(c,.6),g,bev=.006);box((0,-d[1]/2-.001,d[2]*.3),(d[0]*.98,.004,d[2]*.36),mat(band,.6),g,bev=.001);return g
CHAI='#B06A36'
def cup(p=None,loc=(0,0,0),fill=True,s=1):                              # the small glass chai is served in. Child 'tea' scales up as it fills
    g=grp(loc,p);g.scale=(s,)*3;o=lathe([(.034,0),(.04,.05),(.046,.10),(.048,.115)],clear(edge=.35),parent=g,n=24);o.visible_shadow=False;cyl((0,0,0),.034,.012,mat('#E8E2D8',.2),g)
    f=lathe([(0,.012),(.032,.012),(.0385,.05),(.0425,.092),(0,.092)],mat(CHAI,.25),parent=g,n=24);f.name='tea'
    if not fill:f.scale=(1,1,.02)
    return g
def kettle(p=None,loc=(0,0,0),c='#C9CDD2',s=1,metal=1):
    g=grp(loc,p);g.scale=(s,)*3;m=mat(c,.24,metal=metal,coat=.6);k=mat(INK,.4)
    lathe([(0,0),(.12,0),(.15,.02),(.165,.07),(.15,.13),(.10,.18),(.075,.195),(.07,.2),(.072,.21),(.05,.235),(0,.24)],m,parent=g,n=44);ball((0,0,.255),.018,k,g)
    tube(spline([(.13,0,.07),(.2,0,.10),(.225,0,.16),(.27,0,.21)],6),.022,m,g);tube(arc(0,.17,.125,20,160,16),.0095,k,g);return g
def pan(p=None,loc=(0,0,0),r=.17,c='#B9BEC4'):
    g=grp(loc,p);m=mat(c,.3,metal=1);lathe([(0,0),(r*.86,0),(r,.02),(r*1.02,.13),(r*1.07,.135),(r*1.0,.14),(r*.97,.03),(0,.02)],m,parent=g,n=40);cyl((0,0,.1),r*.98,.004,mat(CHAI,.3),g,bev=.001);tube([(r,0,.11),(r+.2,0,.13)],.011,mat(INK,.5),g);return g
def stove(p=None,loc=(0,0,0)):
    g=grp(loc,p);box((0,0,0),(.42,.34,.1),mat('#3A3038',.4),g);tube([(.13*math.cos(a*.3927),.13*math.sin(a*.3927),.115) for a in range(16)],.008,mat(INK,.5),g,closed=True)
    f=glow('#5A8CFF',4);[cyl((.09*math.cos(a*.5236),.09*math.sin(a*.5236),.1),.011,.04,f,g,r2=.002) for a in range(12)];return g
def tray(p=None,loc=(0,0,0),kind='biscuit',seed=1):
    g=grp(loc,p);r=random.Random(seed);lathe([(0,0),(.17,0),(.2,.02),(.205,.022),(.17,.008),(0,.008)],mat('#C9CDD2',.25,metal=1),parent=g,n=40)
    if kind=='biscuit':
        me=cylm(.045,.018,mat('#D9A05A',.7,var=.3,scale=30),n=18)
        for i,(x,y,z) in enumerate([(-.09,-.05,0),(0,-.09,0),(.09,-.05,0),(-.09,.05,0),(0,.01,0),(.09,.05,0),(0,.1,0),(-.05,-.03,.018),(.045,-.03,.018),(0,.05,.018),(0,-.005,.036)]):obj(me,(x,y,.01+z),g,(r.uniform(-.1,.1),r.uniform(-.1,.1),0))
    else:
        bm=bmesh.new();v=[bm.verts.new(q) for q in((-.055,-.035,0),(.055,-.035,0),(0,.05,0),(0,0,.08))];[bm.faces.new([v[i] for i in f]) for f in((0,1,2),(0,1,3),(1,2,3),(2,0,3))];bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.012,segments=3,affect='EDGES');me=_mesh(bm,mat('#D48A3A',.6,var=.35,scale=22,bump=.3))
        for i,(x,y,z) in enumerate([(-.09,-.06,0),(.02,-.09,0),(.1,0,0),(-.1,.05,0),(0,.02,0),(.04,.1,0),(-.03,-.03,.06),(.045,.02,.06),(0,.03,.11)]):obj(me,(x,y,.01+z),g,(0,0,r.uniform(0,6)))
    return g
def plant(p=None,loc=(0,0,0),c=CLAY,s=1,seed=3):
    g=grp(loc,p);g.scale=(s,)*3;r=random.Random(seed);lathe([(0,0),(.06,0),(.082,.12),(.09,.12),(.09,.145),(.075,.145),(.07,.12),(0,.12)],mat(c,.7),parent=g);l=mat('#4F8A4B',.5,var=.35,scale=9)
    for i in range(16):
        a=i*2.4;q=.35+.55*(i/16);bm=bmesh.new();L=.17+.05*r.random();n=7;A=[];B=[]
        for k in range(n):
            t=k/(n-1);w=.034*math.sin(math.pi*min(1,t*.94+.05))**.8;x=L*(math.sin(q)*t+.25*t*t);z=L*(math.cos(q)*t*1.2-.35*t*t);A.append(bm.verts.new((x,-w,z)));B.append(bm.verts.new((x,w,z+.004)))
        [bm.faces.new((A[k],A[k+1],B[k+1],B[k])) for k in range(n-1)];o=obj(_mesh(bm,l),(0,0,.125),g,(0,0,a))
    return g
def stool(p=None,loc=(0,0,0),c=TEAL):
    g=grp(loc,p);cyl((0,0,.26),.15,.05,mat(c,.45,coat=.3),g);w=mat('#8A5A34',.6)
    for a in range(4):
        t=a*math.pi/2+.785;tube([(.09*math.cos(t),.09*math.sin(t),.27),(.13*math.cos(t),.13*math.sin(t),0)],.014,w,g)
    return g
def coinm(r=.05,h=.014):return lathem([(0,0),(r*.96,0),(r,h*.2),(r,h*.8),(r*.96,h),(r*.86,h),(r*.84,h*.8),(r*.5,h*.8),(r*.48,h),(0,h)],mat('#E8B04A',.25,metal=1),36)
WOOD=lambda:mat('#B07A45',.55,kind='wood',c2='#7E4F28',scale=5,bump=.15)
