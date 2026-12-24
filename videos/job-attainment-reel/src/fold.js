// Rigid paper folding. A Sheet starts as one flat polygon (mm); every crease() splits it along a line given in the
// already-folded plane and lets one side swing about that line. Order of crease() calls = order of folding.
import {M4,cross,norm,sub,cl} from './m.js';
const area=P=>{let s=0;for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];s+=a[0]*b[1]-b[0]*a[1]}return Math.abs(s)/2};
const cut=(P,q,s)=>{const o=[];for(let i=0;i<P.length;i++){const j=(i+1)%P.length,a=q[i]*s,b=q[j]*s;if(a>=-1e-6)o.push(P[i]);if((a>1e-6&&b<-1e-6)||(a<-1e-6&&b>1e-6)){const k=a/(a-b);o.push([P[i][0]+(P[j][0]-P[i][0])*k,P[i][1]+(P[j][1]-P[i][1])*k])}}return o};
export const rect=(w,h,x=-w/2,y=-h/2)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h]];
export class Sheet{
 constructor(poly,{cell=0,uv}={}){const xs=poly.map(p=>p[0]),ys=poly.map(p=>p[1]);this.box=uv||[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];this.cell=cell;this.f=[{poly,rest:[1,0,0,1,0,0],ops:[],tags:{}}];this.ops=[]}
 crease(name,p,d,to,{h=.3,stage=1,only,flat=true}={}){
  const l=Math.hypot(...d);let m=[-d[1]/l,d[0]/l];if((to[0]-p[0])*m[0]+(to[1]-p[1])*m[1]<0)m=[-m[0],-m[1]];
  const k=this.ops.push({name,p,m,a:[m[1],-m[0],0],h,stage})-1,out=[],c=2*(p[0]*m[0]+p[1]*m[1]);
  const n=[1-2*m[0]*m[0],-2*m[0]*m[1],-2*m[0]*m[1],1-2*m[1]*m[1]];
  for(const f of this.f){if(only&&!only(f)){out.push(f);continue}
   const R=f.rest,q=f.poly.map(([x,y])=>(R[0]*x+R[2]*y+R[4]-p[0])*m[0]+(R[1]*x+R[3]*y+R[5]-p[1])*m[1]),A=cut(f.poly,q,1),B=cut(f.poly,q,-1);
   if(B.length>2&&area(B)>.4)out.push({...f,poly:B});
   if(A.length>2&&area(A)>.4)out.push({poly:A,ops:[...f.ops,k],tags:{...f.tags,[name]:1},rest:flat?[n[0]*R[0]+n[2]*R[1],n[1]*R[0]+n[3]*R[1],n[0]*R[2]+n[2]*R[3],n[1]*R[2]+n[3]*R[3],n[0]*R[4]+n[2]*R[5]+c*m[0],n[1]*R[4]+n[3]*R[5]+c*m[1]]:R})}
  this.f=out;this.ready=0;return this}
 // a flap glued to an edge: poly in the opened-flat position, hinged on the line p,d
 flap(name,poly,p,d,{h=.3,from=[],stage=1}={}){const c=poly.reduce((a,q)=>[a[0]+q[0]/poly.length,a[1]+q[1]/poly.length],[0,0]),l=Math.hypot(...d);let m=[-d[1]/l,d[0]/l];if((c[0]-p[0])*m[0]+(c[1]-p[1])*m[1]<0)m=[-m[0],-m[1]];let s=0;for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];s+=a[0]*b[1]-b[0]*a[1]}if(s<0)poly=[...poly].reverse();const k=this.ops.push({name,p,m,a:[m[1],-m[0],0],h,stage})-1;this.f.push({poly,rest:[1,0,0,1,0,0],ops:[k,...from.map(n=>this.ops.findIndex(o=>o.name==n))],tags:{[name]:1}});this.ready=0;return this}
 build(){const g=this.cell;for(const f of this.f){const cells=[];
   if(!g)cells.push(f.poly);else{const xs=f.poly.map(p=>p[0]),ys=f.poly.map(p=>p[1]);
    for(let i=Math.floor(Math.min(...xs)/g);i*g<Math.max(...xs);i++){const A=cut(f.poly,f.poly.map(p=>p[0]-i*g),1);if(A.length<3)continue;const B=cut(A,A.map(p=>(i+1)*g-p[0]),1);if(B.length<3)continue;
     for(let j=Math.floor(Math.min(...ys)/g);j*g<Math.max(...ys);j++){const C=cut(B,B.map(p=>p[1]-j*g),1);if(C.length<3)continue;const D=cut(C,C.map(p=>(j+1)*g-p[1]),1);if(D.length>2&&area(D)>1e-3)cells.push(D)}}}
   const id=new Map(),v=[],t=[];const V=p=>{const k=Math.round(p[0]*50)+'_'+Math.round(p[1]*50);let i=id.get(k);if(i===undefined){i=v.length;v.push(p);id.set(k,i)}return i};
   for(const c of cells){const ids=c.map(V);for(let i=1;i<ids.length-1;i++)if(ids[0]!=ids[i]&&ids[i]!=ids[i+1]&&ids[0]!=ids[i+1])t.push(ids[0],ids[i],ids[i+1])}
   f.v=v;f.t=t}
  this.hinge=[];const F=this.f;for(let i=0;i<F.length;i++)for(let j=i+1;j<F.length;j++)for(let a=0;a<F[i].poly.length;a++)for(let b=0;b<F[j].poly.length;b++){
    const P=F[i].poly,Q=F[j].poly,p=P[a],q=P[(a+1)%P.length],r=Q[b],s=Q[(b+1)%Q.length],L=Math.hypot(q[0]-p[0],q[1]-p[1]);if(L<.5)continue;const u=[(q[0]-p[0])/L,(q[1]-p[1])/L];
    const D=z=>Math.abs((z[0]-p[0])*u[1]-(z[1]-p[1])*u[0]),T=z=>(z[0]-p[0])*u[0]+(z[1]-p[1])*u[1];if(D(r)>.02||D(s)>.02)continue;
    const lo=Math.max(0,Math.min(T(r),T(s))),hi=Math.min(L,Math.max(T(r),T(s)));if(hi-lo<.4)continue;const n=Math.max(1,g?Math.ceil((hi-lo)/g):1),pts=[];for(let k=0;k<=n;k++){const w=lo+(hi-lo)*k/n;pts.push([p[0]+u[0]*w,p[1]+u[1]*w])}this.hinge.push({i,j,pts})}
  this.ready=1;return this}
 // st: {ang:{crease:degrees}, M:world matrix, d0,d1,d2: deformers (sheet, flat-folded, folded space), flat: hard facet shading, aux}
 emit(B,mat,st){if(!this.ready)this.build();const ang=st.ang||{},cache={},op=k=>{const o=this.ops[k],a=ang[o.name]||0;return cache[k]||(cache[k]=a?M4.about([o.p[0],o.p[1],o.h*Math.sign(a)],o.a,a):null)};
  const [x0,y0,x1,y1]=this.box,W=st.M||M4.id(),aux=st.aux||[1,0,0,0],simple=!st.d0&&!st.d1&&!st.d2,L=B.list(mat);
  const X=this.f.map(f=>{let A=M4.id(),Z=M4.id();for(const k of f.ops){const m=op(k);if(m){if(this.ops[k].stage==1)A=M4.mul(m,A);else Z=M4.mul(m,Z)}}
   if(simple){const Q=M4.chain(W,Z,A);return p=>M4.pt(Q,[p[0],p[1],0])}
   return p=>{let q=st.d0?st.d0(p[0],p[1],f):[p[0],p[1],0];q=M4.pt(A,q);if(st.d1)q=st.d1(q,f);q=M4.pt(Z,q);if(st.d2)q=st.d2(q,f);return M4.pt(W,q)}});
  this.X=X;const U=p=>[(p[0]-x0)/(x1-x0),(p[1]-y0)/(y1-y0)];
  this.f.forEach((f,i)=>{const P=f.v.map(X[i]),t=f.t;if(!t.length)return;if(!f.u)f.u=f.v.map(U);
   if(simple||st.flat){const n0=simple?norm(cross(sub(P[t[1]],P[t[0]]),sub(P[t[2]],P[t[0]]))):0;for(let k=0;k<t.length;k+=3){const a=P[t[k]],b=P[t[k+1]],c=P[t[k+2]],n=n0||norm(cross(sub(b,a),sub(c,a)));L.v(a,n,f.u[t[k]],aux);L.v(b,n,f.u[t[k+1]],aux);L.v(c,n,f.u[t[k+2]],aux)}}
   else{const N=P.map(()=>[0,0,0]);for(let k=0;k<t.length;k+=3){const a=P[t[k]],b=P[t[k+1]],c=P[t[k+2]],n=cross(sub(b,a),sub(c,a));for(let e=0;e<3;e++){const q=N[t[k+e]];q[0]+=n[0];q[1]+=n[1];q[2]+=n[2]}}
    for(let i=0;i<N.length;i++)N[i]=norm(N[i]);for(let k=0;k<t.length;k++)L.v(P[t[k]],N[t[k]],f.u[t[k]],aux)}});
  for(const h of this.hinge){const a=h.pts.map(X[h.i]),b=h.pts.map(X[h.j]);for(let k=0;k<a.length-1;k++){const p=a[k],q=a[k+1],r=b[k+1],s=b[k];if(Math.hypot(...sub(p,s))+Math.hypot(...sub(q,r))<.02)continue;
    const n=norm(cross(sub(p,q),sub(s,q))),u=U(h.pts[k]),w=U(h.pts[k+1]);L.v(q,n,w,aux);L.v(p,n,u,aux);L.v(s,n,u,aux);L.v(q,n,w,aux);L.v(s,n,u,aux);L.v(r,n,w,aux)}}
  return this}
 at(x,y){const F=this.f;let i=F.findIndex(f=>{const P=f.poly;for(let k=0;k<P.length;k++){const a=P[k],b=P[(k+1)%P.length];if((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])<-1e-6)return false}return true});return this.X[i<0?0:i]}
 // quad lying on the facet that contains (x,y), lifted by z mm
 patch(x,y,w,h,z=.8,rot=0){const f=this.at(x,y),c=Math.cos(rot),s=Math.sin(rot),P=[[-w,-h],[w,-h],[w,h],[-w,h]].map(([a,b])=>f([x+a*c-b*s,y+a*s+b*c])),n=norm(cross(sub(P[1],P[0]),sub(P[3],P[0])));return P.map(p=>[p[0]+n[0]*z,p[1]+n[1]*z,p[2]+n[2]*z])}
}
// Accordion crush of everything beyond y0 (nose first into the glass): amt = mm of length lost
export const crush=(y0,L,amt,wave=15,seed=1)=>{const c=cl(1-amt/L,.12,1),s=Math.sqrt(1-c*c);return q=>{if(q[1]<=y0||amt<=0)return q;const d=q[1]-y0,e=d+q[0]*.16*Math.sin(seed*7)+3*Math.sin(q[0]*.11+seed*5),ph=(((e/wave)%1)+1)%1,tri=ph<.5?ph*2:2-2*ph;return[q[0]*(1+.1*amt/L*(d/L)),y0+d*c,q[2]+(tri-.0)*wave*.5*s*(1+.35*Math.sin(e*.9+seed*3))]}};
