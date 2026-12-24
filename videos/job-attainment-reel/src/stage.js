// The paper world around the objects: grounds that slide in, pages that turn over the whole frame, camera and light.
import {M4,C,hex,lerp,cl,tw,prog,E,norm,cross,sub} from './m.js';
import {Sheet,rect} from './fold.js';
import {CD} from './props.js';import {Batch} from './gl.js';
export const GZ=-75;
export function makeStage(R,X){const G={};for(const k of['plum','mag','cream','oat','ora','white']){const h=k=='cream'?'#F7F0E3':C[k];G[k]={type:'GROUND',tF:hex(h),ps:[.0026,0],rough:.26,tone:k=='cream'||k=='oat'?.09:.17,trans:0};X['pg_'+k]={type:'SHEET',F:R.solid(h),B:R.solid(h),trans:.5,rough:.26,tone:.12,ps:[4,6]}}
 for(const[k,h]of[['white','#FBF8F2'],['mag',C.mag]])X['roll_'+k]={type:'SHEET',F:R.solid(h),B:R.solid(h),trans:.04,rough:.26,tone:.12,ps:[4,4]};
 X.G=G;
 // poster page: a sheet that has been folded in a grid and opened again
 X.page=new Sheet(rect(828,1104),{cell:46}).build();X.sheetBig=new Sheet(rect(900,1300),{cell:0}).build();return G}
// flat ground, optionally sliding: off = [x,y] mm, rot in degrees
export const ground=(B,X,k,{off=[0,0],rot=0,z=GZ,w=1500,h=2000}={})=>{const a=rot*Math.PI/180,c=Math.cos(a),s=Math.sin(a);B.quad(X.G[k],[[-w,-h],[w,-h],[w,h],[-w,h]].map(([x,y])=>[x*c-y*s+off[0],x*s+y*c+off[1],z]))};
// a new ground sheet pushed in under the object, leading edge slightly off square. ang = direction it travels, degrees (0 = towards +x)
export function slideGround(B,X,T,t0,t1,from,to,ang=180,tilt=5){const k=tw(T,t0,t1,'io3');if(k<1&&X.G[from])ground(B,X,from);if(k>0){if(k>=1)return ground(B,X,to);const a=ang*Math.PI/180,L=Math.abs(Math.cos(a))*(196+350*Math.tan(Math.abs(tilt)*Math.PI/180))+Math.abs(Math.sin(a))*(348+230*Math.tan(Math.abs(tilt)*Math.PI/180)),w=1500,h=1500,d=-(2*L)*(1-k)+L-w;// leading edge position
  const c=Math.cos(a),s=Math.sin(a),t=(1-k)*tilt*Math.PI/180,ct=Math.cos(t),st=Math.sin(t),P=[[-w,-h],[w,-h],[w,h],[-w,h]].map(([x,y])=>{const px=(x-w)*ct-y*st+w+d,py=(x-w)*st+y*ct;return[px*c-py*s,px*s+py*c,GZ+.2+8.8*cl((1-k)*8)]});B.quad(X.G[to],P)}}
// A new sheet rolls out over the old scene, and the new scene is already lying on it.
// Everything new is drawn through a scaling about the camera eye: that lifts it above whatever still stands in the old scene
// without moving it on screen. Past the contact line it is cut off, because that part is still inside the roll.
const N=12;
function through(src,dst,eye,k,d,c){for(const[m,l]of src.m){if(!l.n||m.type=='GROUND')continue;const L=dst.list(m);for(let i=0;i<l.n;i+=3){const P=[];let inn=0;
  for(let j=0;j<3;j++){const v=l.a.slice((i+j)*N,(i+j+1)*N);for(let e=0;e<3;e++)v[e]=eye[e]+(v[e]-eye[e])*k;const s=v[0]*d[0]+v[1]*d[1]-c;if(s<=0)inn++;P.push([v,s])}
  if(!inn)continue;if(inn==3){for(const q of P)L.raw(q[0]);continue}
  const Q=[];for(let j=0;j<3;j++){const[v,s]=P[j],[w,t]=P[(j+1)%3];if(s<=0)Q.push(v);if(s<=0!=t<=0){const u=s/(s-t);Q.push(v.map((q,e)=>q+(w[e]-q)*u))}}
  for(let j=1;j<Q.length-1;j++){L.raw(Q[0]);L.raw(Q[j]);L.raw(Q[j+1])}}}}
const mixA=(a,b,k)=>Array.isArray(a)?a.map((v,i)=>lerp(v,b[i],k)):lerp(a,b,k);
const mixS=(p,q,k)=>{const o={cam:{...q.cam},light:{...q.light},grade:q.grade};for(const g of['cam','light'])for(const e in q[g])if(p[g][e]!==undefined)o[g][e]=mixA(p[g][e],q[g][e],k);return o};
export const SETTLE=.18,LIFT=48;                                       // seconds the new scene takes to come down to its own height; height of the sheet over the old one
// o: t0,t1 roll across the frame; ang = direction it travels in degrees; to = ground colour; back = colour of the roll
export function unroll(T,B,X,o,old,neu){const p=prog(T,o.t0,o.t1),a=o.ang*Math.PI/180,d=[Math.round(Math.cos(a)),Math.round(Math.sin(a))],e=[-d[1],d[0]],tmp=o.tmp||(o.tmp=new Batch());
 tmp.clear();const S1=neu(T,tmp),S=p<1?mixS(old(T,B),S1,E.sm(p)):S1,eye=S.cam.eye,k0=(eye[2]-LIFT)/(eye[2]-GZ),k=p<1?k0:lerp(k0,1,tw(T,o.t1,o.t1+SETTLE,'io3')),z=eye[2]+(GZ-eye[2])*k;
 const hh=.268*(eye[2]-z),r=lerp(34,25,p),far=Math.abs(d[0])*hh*.5625+Math.abs(d[1])*hh+r+8,sd=d[0]*.535-d[1]*.72,// its shadow falls to the lower right: start or end further out so the shadow comes and goes with it
  c=p<1?lerp(-far-(sd>0?sd*190+14:0),far+(sd<0?-sd*54+10:0),p*.5+E.sm(p)*.5):900,at=(s,t,h)=>[eye[0]+d[0]*s+e[0]*t,eye[1]+d[1]*s+e[1]*t,h];
 through(tmp,B,eye,k,d,c+eye[0]*d[0]+eye[1]*d[1]);B.quad(X.G[o.to],[at(-900,-1200,z),at(c,-1200,z),at(c,1200,z),at(-900,1200,z)]);
 if(p<1){const L=B.list(X['roll_'+o.back]),n=56,v=(w,t)=>[at(c+r*Math.cos(w),t,z+r+r*Math.sin(w)),[d[0]*Math.cos(w),d[1]*Math.cos(w),Math.sin(w)],[(w*r+c)/300,t/300],[1,0,0,0]];
  for(let i=0;i<n;i++){const w0=i/n*6.283185,w1=(i+1)/n*6.283185,A=v(w0,-800),C=v(w1,-800),D=v(w1,800),F=v(w0,800);for(const q of[A,C,D,A,D,F])L.v(...q)}}
 return S}
export const mainCam=(o={})=>({eye:[o.x||0,o.y||0,(o.d||CD)],at:[o.ax??o.x??0,o.ay??o.y??0,0],fov:30,roll:o.roll||0,sx:o.sx||0,sy:o.sy||0,near:60,far:5200});
export const mainLight=(o={})=>({key:[-.46,.62,.86],soft:.105,at:[0,-20,-20],ext:[430,560],spot:[-40,110,560],dim:.76,kI:.7,sI:.29,fI:.08,...o});
