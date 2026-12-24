// 0.2 - 3.3 s: CVs folded into planes hit the inside of the viewer's screen, slide off, and nothing comes back.
import {M4,lerp,cl,tw,prog,E,rnd,hex,C,ring,keys} from './m.js';
import {dart,dartAng,setLine,setWord,LIN,at,MM} from './props.js';import {mixLine} from './type.js';
export const HC=624;                                                    // hook camera distance (wide lens)
const Lc=74.7,Yc=73.8,tip=k=>Lc*Math.cos(k*Math.PI/180);
// h: hit time, x,y: where the nose lands (px), roll, go: when it lets go of the glass
// every hit falls exactly between two frames, so no single exposure catches the shake half way
export const HITS=[{h:.325,x:455,y:930,roll:14,go:.78,sd:3},{h:.625,x:815,y:985,roll:-19,go:1.04,sd:5},{h:.825,x:215,y:1125,roll:22,go:1.22,sd:8},{h:.99167,x:610,y:925,roll:-6,go:1.44,sd:11},{h:1.15833,x:905,y:1175,roll:-27,go:1.62,sd:14},{h:1.375,x:390,y:1120,roll:9,go:1.84,sd:17}];
export const MISS=[{h:.5,x:-560,y:-150,sd:31},{h:.74,x:520,y:-330,sd:33},{h:1.12,x:-480,y:-420,sd:35},{h:1.36,x:600,y:-90,sd:37}];
export const LAST={h:3.12,x:556,y:711,roll:4,sd:21,soft:1};
export function makeHook(R){const D={};for(const p of[...HITS,...MISS,LAST])D[p.sd]=dart({dir:-1,bad:1,seed:p.sd,crumple:true});
 const X=1002,one=mixLine(R,[{e:'CV',px:150,st:125,t:0},{u:'بھیج بھیج کر',px:126,t:0}],X,440,{max:930}),two=mixLine(R,[{u:'تھک گئے ہو؟',px:150,t:0}],X,804,{max:930});
 const no1=mixLine(R,[{u:'جواب',px:170,t:2.1}],880,640),no2=mixLine(R,[{u:'کوئی نہیں؟',px:170,t:[2.42,2.58]}],880,978);
 return{D,one,two,no1,no2}}
export const shake=T=>{let x=0,y=0,r=0,z=0;for(const p of HITS){const u=T-p.h;if(u<=0||u>.5)continue;const e=Math.exp(-13*u),s=p.roll>0?1:-1;x+=s*7*e*Math.sin(u*86);y+=-9*e*Math.cos(u*74);r+=s*.42*e*Math.sin(u*70+.6);z+=.012*e*Math.cos(u*60)}return{x,y,r,z}};
// one plane at time T; returns false when it is gone
export function flyIn(B,mat,S,p,T,{sc=.88,cd=HC}={}){const u=T-p.h,r=rnd(p.sd),[tx,ty]=at(p.x,p.y,0,cd),v=p.soft?1500:p.i==0?1900:2300,arr=p.soft?.75:1.25;if(u<-arr)return false;                          // every plane starts behind the far wall and comes through it
 const a=p.soft?[60,-1250]:[tx*.5+(r()-.5)*900,-520+(r()-.5)*420],k=cl(1+u/arr),w1=r()*6,w2=r()*6;
 let N=[lerp(a[0],tx,k),lerp(a[1],ty,k)+Math.sin(k*Math.PI)*70,v*Math.min(u,0)],pitch=66+7*Math.sin(u*7+w1)*(1-k**4),roll=p.roll+(1-k)*42*(p.roll>0?-1:1)+4*Math.sin(u*9+w2)*(1-k),body=80,wing=72,kr=0;
 const st=p.soft?.55:1;
 if(u>0){const c=prog(u,0,.045);kr=lerp(0,68*st,E.out2(c))-(20*st)*tw(u,.06,.22,'out3');const s=prog(u,.022,.105+(p.soft?.09:0)),b=u-.105;pitch=lerp(66,0,E.in2(s))+(b>0?7*st*Math.exp(-16*b)*Math.abs(Math.sin(b*34)):0);
  body=lerp(80,3.5,E.in2(prog(u,.03,.105)))+(b>0?9*Math.exp(-15*b)*Math.abs(Math.sin(b*32)):0);wing=lerp(72,2.5,E.in2(prog(u,.03,.11)))+(b>0?12*Math.exp(-12*b)*Math.abs(Math.sin(b*28)):0)}
 let y=0,sl=0;if(p.go&&T>p.go){const g=T-p.go;y=-(38*tw(g,0,.12,'out3')+.5*2500*Math.max(0,g-.1)**2);sl=(p.roll>0?-1:1)*-1*(6*g+22*g*g);if(y<-760)return false}
 const M=M4.chain(M4.T(N[0],N[1]+y,N[2]-2-(p.i||0)*3.2),M4.rz(roll+sl),M4.rx(pitch),M4.S(sc),M4.T(0,-(Yc+tip(kr)),0));
 S.emit(B,mat,{ang:dartAng(S,{body,wing,k:kr}),M,aux:[1,0,0,0]});return{M,kr}}
function past(B,mat,S,p,T){const u=T-p.h;if(u<-1.2||u>.24)return;const r=rnd(p.sd),z=2300*u+560,k=1+(u-.0)/1.1,x=lerp(p.x*.35+(r()-.5)*500,p.x,k),y=lerp(-420,p.y,k);if(z>560)return;
 S.emit(B,mat,{ang:dartAng(S,{body:80,wing:72}),M:M4.chain(M4.T(x,y,z-624),M4.rz((p.x>0?-1:1)*(18+20*k)),M4.rx(74),M4.S(.88))})}
// torn corners. They stay below the two Urdu lines: a white scrap between the letters would read as an extra dot
const SCR=HITS.map((p,i)=>{const r=rnd(p.sd*31),lim=(p.y-862)*MM;return Array.from({length:9},()=>{const q={a:Math.PI*(.04+.92*r()),v:240+620*r(),z:-6-70*r(),s:3.2+6.5*r(),w:[r()*900-450,r()*900-450,r()*700-350],k:r()>.62,b:.55+.6*r(),f:1};
 const top=()=>{let m=0;for(let u=.01;u<.7;u+=.01)m=Math.max(m,Math.sin(q.a)*q.v*q.f*(1-Math.exp(-3.4*u))/3.4-750*u*u);return m+q.s};while(q.f>.04&&top()>lim)q.f-=.03;return q})});
function scraps(B,X,T){HITS.forEach((p,i)=>{const u=T-p.h;if(u<=0||u>1.15)return;const[x,y]=at(p.x,p.y,0,HC);for(const q of SCR[i]){const dr=(1-Math.exp(-3.4*u))/3.4,M=M4.chain(M4.T(x+Math.cos(q.a)*q.v*dr,y+Math.sin(q.a)*q.v*q.f*dr-.5*1500*u*u,q.z-30*u),M4.rz(q.w[2]*u),M4.rx(q.w[0]*u),M4.ry(q.w[1]*u)),s=q.s,P=[[-s,-s*q.b],[s*.8,-s*.7],[s*.2,s]].map(a=>M4.pt(M,[a[0],a[1],0]));B.tri(q.k?X.scrapM:X.scrapC,...P)}})}
export function hook(T,B,H,X){const sh=shake(T);
 B.quad(X.wall,[[-4200,-4200,-2700],[4200,-4200,-2700],[4200,4200,-2700],[-4200,4200,-2700]]);
 HITS.forEach((p,i)=>flyIn(B,X.paper,H.D[p.sd],{...p,i},T,{sc:i?.88:1}));
 MISS.forEach(p=>past(B,X.paper,H.D[p.sd],p,T));
 scraps(B,X,T);
 if(T>LAST.h-.8)flyIn(B,X.paper,H.D[LAST.sd],LAST,T,{sc:.92});
 const jolt=i=>{let r=0;for(const p of HITS){const u=T-p.h;if(u>0&&u<.4)r+=2.2*Math.exp(-12*u)*Math.sin(u*62+i*1.7)*(i%2?1:-1)}return r};
 // on screen from the very first frame; leaves before "jawab"
 [...H.one,...H.two].forEach((w,i)=>{const o=tw(T,1.66+i*.016,1.84+i*.016,'in2'),edge=Math.atan2(HC-3,(960-w.y+w.g.px*.9)*MM)*57.2958;if(o<1)setWord(B,w.g,w.x,w.y,{...w.opt,z:3,cd:HC,col:LIN.cream,hinge:-o*edge,hy:w.g.px*.9,roll:jolt(i)*.5,dy:jolt(i+3)})});
 for(const L of[H.no1,H.no2])setLine(B,L,T,{z:3,cd:HC,col:LIN.cream,hy:0,out:2.94});
 return{cam:{eye:[0,0,HC*(1-sh.z)],at:[0,0,0],fov:55,roll:sh.r,sx:sh.x/540,sy:sh.y/960,near:40,far:6000},light:{key:[-.34,-.1,.94],soft:.13,at:[0,-90,-260],ext:[520,640],spot:[-160,120,1750],dim:.42,kI:.6,sI:.27,fI:.2,fog:[.5,1500],fogC:hex('#5a1549')},grade:{vig:.26,exp:1.06,glass:[.016,sh.x*.0016+T*.004]}}}
