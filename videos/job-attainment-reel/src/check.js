// Spacing check: projects every word of a frame to the screen and measures ink against ink.
// Letters of one Latin word share a group and are not compared with each other.
import {M4,norm,sub} from './m.js';import {LOG} from './props.js';import {PRINTS} from './type.js';import {Batch} from './gl.js';
const SW=540,SH=960;                                                 // measured at half size
export function spacing(scene,t,{gap=18}={}){LOG.on=true;LOG.w=[];const S=scene(t,new Batch());LOG.on=false;const c=S.cam,VP=M4.mul(M4.persp(c.fov,1080/1920,40,9000),M4.look(c.eye,c.at,[Math.sin((c.roll||0)*Math.PI/180),Math.cos((c.roll||0)*Math.PI/180),0]));
 const pr=p=>{const w=VP[3]*p[0]+VP[7]*p[1]+VP[11]*p[2]+VP[15],q=M4.pt(VP,p);return[(q[0]/w*.5+.5)*SW,(.5-q[1]/w*.5)*SH]};
 // words standing still must keep `gap` px apart; words still flipping up or away must not touch anything either
 const W=LOG.w.filter(w=>Math.abs(w.hinge)<80&&w.a>.3).map(w=>{const q=w.Q.map(pr),xs=q.map(p=>p[0]),ys=q.map(p=>p[1]);return{...w,q,box:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]}});
 const g=gap/2,draw=(w,box)=>{const[x,y,X,Y]=box,cw=Math.ceil(X-x),ch=Math.ceil(Y-y),cv=new OffscreenCanvas(cw,ch),k=cv.getContext('2d',{willReadFrequently:true});const[a,b,,d]=w.q,iw=w.g.cv.width,ih=w.g.cv.height;k.setTransform((b[0]-a[0])/iw,(b[1]-a[1])/iw,-(d[0]-a[0])/ih,-(d[1]-a[1])/ih,d[0]-x,d[1]-y);k.drawImage(w.g.cv,0,0);return{d:k.getImageData(0,0,cw,ch).data,cw,ch}};
 const out=[],ink=[];for(const w of W){const m=draw(w,w.box);let x0=1e9,y0=1e9,x1=-1,y1=-1;for(let i=0;i<m.ch;i++)for(let j=0;j<m.cw;j++)if(m.d[(i*m.cw+j)*4]>110){x0=Math.min(x0,j);x1=Math.max(x1,j);y0=Math.min(y0,i);y1=Math.max(y1,i)}if(Math.abs(w.hinge)<4)ink.push({s:w.s,tag:w.tag,box:[x0+w.box[0],y0+w.box[1],x1+w.box[0],y1+w.box[1]].map(v=>Math.round(v*2))})}
 for(let i=0;i<W.length;i++)for(let j=i+1;j<W.length;j++){const a=W[i],b=W[j];if(a.tag&&a.tag==b.tag)continue;const x=Math.floor(Math.max(a.box[0],b.box[0])-g-1),y=Math.floor(Math.max(a.box[1],b.box[1])-g-1),X=Math.ceil(Math.min(a.box[2],b.box[2])+g+1),Y=Math.ceil(Math.min(a.box[3],b.box[3])+g+1);if(X-x<2||Y-y<2)continue;
  const A=draw(a,[x,y,X,Y]),Z=draw(b,[x,y,X,Y]),pa=[],pb=[];for(let i=0;i<A.ch;i++)for(let j=0;j<A.cw;j++){const o=(i*A.cw+j)*4;if(A.d[o]>110)pa.push([j,i]);if(Z.d[o]>110)pb.push([j,i])}
  let best=1e9;const grid=new Set(pb.map(p=>p[0]*4096+p[1])),R=Math.ceil(g);for(const[px,py]of pa){for(let dx=-R;dx<=R;dx++)for(let dy=-R;dy<=R;dy++){const d=dx*dx+dy*dy;if(d<best&&d<=g*g&&grid.has((px+dx)*4096+py+dy))best=d}if(!best)break}
  const still=Math.abs(a.hinge)<4&&Math.abs(b.hinge)<4,px=Math.round(Math.sqrt(best)*2);if(best<1e8&&(still||px<4))out.push({a:a.s,b:b.s,px,still})}
 return{close:out,ink}}

// words printed on paper: every pair on the same sheet, and words against buttons and pictures
export function printed(){const out=[];for(const L of PRINTS.values())for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if(a.own==b.s||b.own==a.s||(a.own&&b.own))continue;const x=Math.min(a.box[2],b.box[2])-Math.max(a.box[0],b.box[0]),y=Math.min(a.box[3],b.box[3])-Math.max(a.box[1],b.box[1]);if(x>-.4*a.k&&y>-.4*a.k)out.push({a:a.s,b:b.s,mm:[x/a.k,y/a.k].map(v=>+v.toFixed(1))})}return{sheets:PRINTS.size,words:[...PRINTS.values()].reduce((n,l)=>n+l.length,0),out}}

// Entrances and exits: follows the visible area and centre of every object at 120 steps a second and lists the moments when
// something appears, vanishes or leaps in a single step while it is inside the frame. Paper has to come from somewhere.
const clip=(P,ax,lim,s)=>{const o=[];for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length],u=(a[ax]-lim)*s,v=(b[ax]-lim)*s;if(u>=0)o.push(a);if(u>=0!=v>=0){const k=u/(u-v);o.push([a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k])}}return o};
export function pops(scene,a,z,{step=1/120,min=700}={}){const B=new Batch(),ids=new Map(),ser=[],T=[];
 for(let t=a;t<=z+1e-9;t+=step){B.clear();const S=scene(t,B),c=S.cam,r=(c.roll||0)*Math.PI/180,VP=M4.mul(M4.persp(c.fov,1080/1920,c.near||60,9000),M4.look(c.eye,c.at,[Math.sin(r),Math.cos(r),0])),n=T.push(t)-1;
  for(const[m,l]of B.m){if(!l.n||m.type=='GROUND')continue;if(!ids.has(m)){ids.set(m,ser.length);ser.push({m,v:[]})}let A=0,X=0,Y=0;
   for(let i=0;i<l.n;i+=3){let P=[];for(let j=0;j<3;j++){const o=(i+j)*12,x=l.a[o],y=l.a[o+1],q=l.a[o+2],w=VP[3]*x+VP[7]*y+VP[11]*q+VP[15];if(w<40){P=null;break}P.push([((VP[0]*x+VP[4]*y+VP[8]*q+VP[12])/w*.5+.5)*1080,(.5-(VP[1]*x+VP[5]*y+VP[9]*q+VP[13])/w*.5)*1920])}
    if(!P)continue;P=clip(clip(clip(clip(P,0,0,1),0,1080,-1),1,0,1),1,1920,-1);if(P.length<3)continue;let s=0,sx=0,sy=0;for(let k=1;k<P.length-1;k++){const e=Math.abs((P[k][0]-P[0][0])*(P[k+1][1]-P[0][1])-(P[k][1]-P[0][1])*(P[k+1][0]-P[0][0]))/2;s+=e;sx+=e*(P[0][0]+P[k][0]+P[k+1][0])/3;sy+=e*(P[0][1]+P[k][1]+P[k+1][1])/3}A+=s;X+=sx;Y+=sy}
   ser[ids.get(m)].v[n]=A>1?[A,X/A,Y/A]:null}}
 const out=[];for(const{m,v}of ser){const g=i=>v[i]||[0,0,0],d=i=>Math.abs(g(i)[0]-g(i-1)[0]),name=m.name||m.type;
  for(let i=2;i<T.length-1;i++){const D=d(i),nb=Math.max(d(i-1),d(i+1),40);if(D>min&&D>3.2*nb)out.push({t:T[i],name,what:!v[i-1]?'appears':!v[i]?'vanishes':'changes size',px:Math.round(D),at:(v[i]||v[i-1]).slice(1).map(Math.round)});
   else if(v[i-2]&&v[i-1]&&v[i]&&v[i+1]){const L=(p,q)=>Math.hypot(v[p][1]-v[q][1],v[p][2]-v[q][2]),e=L(i,i-1);if(e>7&&e>3.2*Math.max(L(i-1,i-2),L(i+1,i),1))out.push({t:T[i],name,what:'leaps',px:Math.round(e),at:v[i].slice(1).map(Math.round)})}}}
 return out.sort((p,q)=>p.t-q.t)}
