import {Renderer,W,H} from './gl.js';import {loadFonts} from './type.js';import {C,hex,keys} from './m.js';
import * as art from './art.js';import {spacing,printed,pops} from './check.js';import {makeHook,hook,LAST} from './hook.js';import {makeStage,unroll,SETTLE} from './stage.js';import {makeTurn,turn,vso} from './turn.js';import {makeFind,title,strengths} from './find.js';import {makeWork,portals,cvs,star} from './work.js';import {makePeople,people} from './people.js';import {makeEnd,ending} from './end.js';
export const DUR=35.6,OFF=.2;                                    // the film starts 0.2 s into the voice recording
export async function boot(c){await loadFonts();c.width=W;c.height=H;const R=new Renderer(c),im=new Image();im.src='assets/tex/paper.png';await im.decode();R.paper=R.tex(im,'data',{wrap:true,aniso:1});
 const X={R};X.paper={type:'SHEET',F:R.tex(art.cvSheet()),B:R.tex(art.backSheet()),trans:.22,rough:.24};
 X.wall={type:'GROUND',tF:hex(C.plum),ps:[.0009,0],rough:.12,tone:.12,trans:0};
 X.scrapC={type:'SHEET',F:R.solid('#FBF8F2'),B:R.solid(C.mag),trans:.2,rough:.2};X.scrapM={type:'SHEET',F:R.solid(C.mag),B:R.solid('#FBF8F2'),trans:.2,rough:.2};
 const img={};for(const[k,f]of[['vso','vso-standard'],['pmyp','pmyp'],['ukid','ukid'],['bargad','bargad']]){const i=new Image();i.src=`assets/logos/${f}.png`;await i.decode();img[k]=i}
 makeStage(R,X);const Hk=makeHook(R),Tn=makeTurn(R,X,Hk,img),Fd=makeFind(R,X),Wk=makeWork(R,X),Pe=makePeople(R,X),En=makeEnd(R,X,Tn,Pe,img);
 // scenes in order, each with the moment it ends; "roll" is the sheet that rolls out over it and brings the next scene in
 const tick=Tn.tick.mat||(Tn.tick.mat={type:'MASK',F:Tn.tick.F,ov:[.01,-.01,-.2,0],rough:.1,fade:true});
 const SC=[[3.36,(T,B)=>hook(T,B,Hk,X)],[8.26,(T,B)=>turn(T,B,Tn,X)],
  [10.32,(T,B)=>vso(T,B,Tn,X),{t0:10.32,t1:10.7,ang:0,to:'mag',back:'white'}],[12.0,(T,B)=>title(T,B,Fd,X),{t0:12.0,t1:12.32,ang:180,to:'cream',back:'mag'}],
  [13.82,(T,B)=>strengths(T,B,Fd,X),{t0:13.82,t1:14.22,ang:-90,to:'plum',back:'mag'}],[15.94,(T,B)=>portals(T,B,Wk,X,tick),{t0:15.94,t1:16.3,ang:90,to:'oat',back:'mag'}],
  [19.0,(T,B)=>cvs(T,B,Wk,X)],[21.34,(T,B)=>star(T,B,Wk,X)],[25.6,(T,B)=>people(T,B,Pe,X)],[99,(T,B)=>ending(T,B,En,X)]];
 const scene=(t,B)=>{const T=t+OFF;let i=0;while(T>=SC[i][0])i++;const o=i&&SC[i-1][2];return o&&T<o.t1+SETTLE?unroll(T,B,X,o,SC[i-1][1],SC[i][1]):SC[i][1](T,B)};
 // exposure and vignette run through the whole film as one track, so no scene change can flash
 const EXP=[[3.3,1.06],[3.8,1.05],[5.98,1.05],[6.36,1.1],[8.24,1.1],[8.62,1.05],[12,1.05],[12.32,1.12],[13.88,1.12],[14.24,1.06],[15.94,1.06],[16.3,1.1],[21.1,1.1],[21.44,1.07],[25.5,1.07],[25.86,1.08]],
  VIG=[[3.3,.26],[3.8,.24],[5.98,.24],[6.36,.13],[8.24,.13],[8.62,.2],[12,.2],[12.32,.1],[13.88,.1],[14.24,.2],[15.94,.2],[16.3,.13],[18.62,.13],[18.94,.2],[21.1,.2],[21.44,.18],[23.62,.18],[23.98,.12],[25.5,.12],[25.86,.18],[29.08,.18],[29.42,.08]],
  film=(t,B)=>{const S=scene(t,B),T=t+OFF;S.grade={...S.grade,exp:keys(T,EXP),vig:keys(T,VIG)};return S};
 // samples per frame: more where things move fast, so motion blur and sweeping shadows stay smooth
 const FAST=[[.2,2],[2.6,3.9],[5.03,5.4],[5.88,6.8],[7.58,8.02],[8.2,8.72],[9.1,9.62],[10.3,10.92],[11.98,13.5],[13.8,14.96],[15.9,17.1],[17.55,18.98],[19.7,20.45],[20.95,21.66],[22.18,22.7],[23.48,24.16],[24.38,25.15],[25.45,26.72],[27.12,27.95],[28.9,29.46],[31.18,31.6],[32.02,33.1]],
  plan=t=>t+OFF>9.1&&t+OFF<9.45?44:FAST.some(([a,b])=>t+OFF>=a&&t+OFF<=b)?22:14;
 const shoot=async(t,K)=>{R.frame(t,film,K||plan(t));await fetch('/frame',{method:'POST',body:R.read()})};
 // cover picture: one frozen moment, no motion blur, moved down by dy pixels so the words sit inside the 3:4 crop of the profile grid
 const still=async(t,dy=0,K=48)=>{R.frame(t,(t,B)=>{const S=film(t,B);S.cam.sy=(S.cam.sy||0)+dy/960;return S},K,0);await fetch('/frame',{method:'POST',body:R.read()})};
 // names for the checker's report
 const name=(o,p,d=0)=>{if(!o||typeof o!='object'||d>3||o instanceof HTMLElement||o===R)return;if(o.type&&!o.name)o.name=p;if(o.g?.F||o.cv)return;for(const k in o)if(typeof o[k]=='object')name(o[k],p?p+'.'+k:k,d+1)};
 name(X,'');[['hook',Hk],['turn',Tn],['find',Fd],['work',Wk],['people',Pe],['end',En]].forEach(([k,o])=>name(o,k));
 return{shoot,still,DUR,R,printed,check:t=>spacing(film,t),pops:(a,z)=>pops(film,a,z)}}
