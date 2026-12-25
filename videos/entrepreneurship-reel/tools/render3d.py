"""3D frames. render3d.py [pct samples outdir] frames...   frames: 'A' (a shot), '120-180', or single film frames. Skips frames that exist."""
import sys,os,time;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
import scenes;from scenes import *;from cams import *
pct,spp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];os.makedirs(out,exist_ok=True);scenes.SHUTTER_TEX=R+'/assets/shutter.png';F=set()
span=lambda a,b:range(max(0,math.ceil(round((a-T0)*FPS,4))),min(NF,math.ceil(round((b-T0)*FPS,4))))
for a in sys.argv[4:]:
    if a in[x[0] for x in SHOTS]:F|=set(span(*[x[1:] for x in SHOTS if x[0]==a][0]))
    elif '-' in a:u,v=a.split('-');F|=set(range(int(u),int(v)))
    else:F.add(int(a))
F=sorted(f for f in F if not os.path.exists(f'{out}/{f:04d}.png'))
def record(sc,s,fr):
    """Pose every frame (with neighbours, for motion blur) and keyframe only what really moves."""
    A=sorted({g for f in fr for g in(f-1,f,f+1)});obs=[o for o in s.objects if o.type!='CAMERA'];log=[];cam=[]
    for f in A:
        T=T0+f/FPS;sc.pose(T);log.append([(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)) for o in obs]+[tuple(v) if hasattr(v:=getattr(o,p),'__len__') else v for o,p in sc.vals])
    n=len(obs)
    for i,o in enumerate(obs):
        for c,p in enumerate(('location','rotation_euler','scale')):
            if any(log[k][i][c]!=log[0][i][c] for k in range(1,len(A))):
                for k,f in enumerate(A):setattr(o,p,log[k][i][c]);o.keyframe_insert(p,frame=f)
            else:setattr(o,p,log[0][i][c])
    for j,(o,p) in enumerate(sc.vals):
        if any(log[k][n+j]!=log[0][n+j] for k in range(1,len(A))):
            for k,f in enumerate(A):setattr(o,p,log[k][n+j]);o.keyframe_insert(p,frame=f)
        else:setattr(o,p,log[0][n+j])
    c=s.camera;nm=shot(T0+fr[0]/FPS+1e-6)
    for f in A:
        P,r,u,w,D,h=basis(T0+f/FPS,nm);c.matrix_world=Matrix(((r[0],u[0],-w[0],P[0]),(r[1],u[1],-w[1],P[1]),(r[2],u[2],-w[2],P[2]),(0,0,0,1)));c.data.angle=2*math.atan(h/2/D);c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f);c.data.keyframe_insert('lens',frame=f)
while F:
    nm=shot(T0+F[0]/FPS+1e-6);fr=[F[0]];
    for f in F[1:]:
        if shot(T0+f/FPS+1e-6)==nm and len(fr)<70:fr.append(f)
        else:break
    F=F[len(fr):];t=time.time();s=reset(spp,pct,FPS);bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR';y=s.cycles;y.denoising_quality='FAST';y.denoising_prefilter='FAST';y.max_bounces=4;y.transparent_max_bounces=6;y.use_light_tree=nm in 'BEG';sc=getattr(scenes,nm)();record(sc,s,fr);s.render.use_motion_blur=True;s.render.motion_blur_shutter=.42
    print('set',nm,len(fr),round(time.time()-t,1),flush=True)
    for f in fr:
        t=time.time();s.frame_set(f);s.render.filepath=f'{out}/.{f:04d}.png';bpy.ops.render.render(write_still=True);os.replace(f'{out}/.{f:04d}.png',f'{out}/{f:04d}.png');print('frame',nm,f,round(time.time()-t,1),flush=True)
