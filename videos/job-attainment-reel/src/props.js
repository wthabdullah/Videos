// Reusable paper things: cut-out lettering, planes, strips, pages.
import {M4,C,hex,lerp,cl,tw,prog,E,rnd,ring} from './m.js';
import {Sheet,rect} from './fold.js';
import {word,lineUr,lettersEn,wEn,wUr} from './type.js';
export const CD=1213,MM=650/1920;                                   // main camera distance; mm per screen pixel at z=0
export const LIN=Object.fromEntries(Object.entries(C).map(([k,v])=>[k,hex(v)]));
// screen pixel -> world, for something lying at depth z and seen by a camera at distance cd
export const at=(x,y,z=0,cd=CD)=>{const k=MM*(cd-z)/cd;return[(x-540)*k,(960-y)*k,z,k]};
export const LOG={on:false,w:[]};
const mat=g=>g.mat||(g.mat={type:'MASK',name:'word '+g.s,F:g.F,ov:[1.25/(g.x1-g.x0),-1.25/(g.y1-g.y0),-.34,0],rough:.16,trans:.06,tone:.1,fade:true,cast:true});
// one word. x,y = pen position in screen pixels. hinge: degrees the word is tipped up from the page about a line at height hy (px above the baseline)
export function setWord(B,g,x,y,{z=6,cd=CD,col=LIN.cream,hinge=0,hy=0,s=1,roll=0,a=1,M,dx=0,dy=0,grp}={}){if(a<=0||s<=0)return;const[X,Y,Z,k0]=at(x+dx,y+dy,z,cd),k=k0*s,th=hinge*Math.PI/180,c=Math.cos(th),sn=Math.sin(th),cr=Math.cos(roll*Math.PI/180),sr=Math.sin(roll*Math.PI/180);
 const P=(gx,gy)=>{const u=gx*k,v=(-gy-hy)*k,yy=v*c+hy*k,zz=v*sn;const p=[X+u*cr-yy*sr,Y+u*sr+yy*cr,Z+zz];return M?M4.pt(M,p):p};
 const Q=[P(g.x0,g.y1),P(g.x1,g.y1),P(g.x1,g.y0),P(g.x0,g.y0)];if(LOG.on)LOG.w.push({s:g.s,g,Q,hinge,a,tag:grp||'',z:Z,k});B.quad(mat(g),Q,undefined,[a,...col])}
// 0..1 landing with a couple of small bounces: a flap dropping onto a page
export const land=(T,t0,f=5.2,d=10)=>{const x=T-t0;return x<=0?1:Math.abs(Math.exp(-d*x)*Math.cos(2*Math.PI*f*x))};
export const pop=(T,t0,deg=96)=>T<t0-.001?null:deg*land(T,t0);
// After its first landing a word rocks a couple of times. Tails and lower dots hang below the hinge and would sink into the page
// for a few frames, so the word is lifted by exactly that much. clr = height of the hinge over the page (the page lies at z -75)
const rise=(w,h,x,z,clr=z+75)=>{const d=x>.048&&w.g.m?w.g.m.d*MM*(CD-z)/CD*Math.sin(h*Math.PI/180)-clr:0;return d>0?d+Math.min(.8,d):0};
// a set line: [{g,x,y,t}] where t is the moment the word is spoken
export function setLine(B,items,T,o={}){for(const w of items){const h=pop(T,w.t-(o.lead??.07));if(h===null)continue;const out=o.out!==undefined?tw(T,o.out+(w.o||0),o.out+(w.o||0)+.16,'in2'):0;if(out>=1)continue;const edge=o.cd?Math.atan2(o.cd-(o.z??6),(w.y-960)*MM)*57.2958:92;const z=o.z??6;setWord(B,w.g,w.x,w.y,{...o,...w.opt,z:o.cd?z:z+rise(w,h,T-w.t+(o.lead??.07),z,o.clr),hinge:h+out*edge,hy:o.hy??0})}}   // edge: folded until it is a line to the lens
// Urdu line, right edge at x, baseline y; times per word
export const urLine=(R,s,x,y,px,times,w)=>{const L=lineUr(R,s,px,w);return Object.assign(L.map((q,i)=>({g:q.g,x:x+q.x,y,t:Array.isArray(times)?times[Math.min(i,times.length-1)]:times})),{w:L.w})};
export const enLine=(R,s,x,y,px,t0,step=.02,o={})=>{const L=lettersEn(R,s,px,o),X=o.al=='center'?x-L.w/2:o.al=='right'?x-L.w:x;return Object.assign(L.map((q,i)=>({g:q.g,x:X+q.x,y,t:t0+i*step})),{w:L.w,x0:X})};
// paper planes. dir +1 folds towards the viewer, -1 away. bad: crooked lines; crumple: nose can crush like an accordion
export const NK=9;
export function dart({dir=1,bad=0,seed=1,crumple=false,cell=0}={}){const r=rnd(seed),j=m=>(r()-.5)*2*m*bad,s=new Sheet(rect(210,297),{cell}),h=x=>x;
 const n=[j(2.5),148.5];
 s.crease('cr',n,[105-n[0],-105+j(14)],[105,148],{h:h(.25)}).crease('cl',n,[-105-n[0],-105+j(14)],[-105,148],{h:h(.25)});
 s.crease('sr',[n[0]+j(2),148.5],[105,-253.5+j(20)],[105,0],{h:h(.6)}).crease('sl',[n[0]-j(2),148.5],[-105,-253.5+j(20)],[-105,0],{h:h(.6)});
 if(crumple)for(let i=0;i<NK;i++)s.crease('k'+i,[0,141-i*8.4+j(2)],[1,j(.09)],[0,300],{h:0,stage:2,flat:false});
 s.crease('wr',[2,148.5],[27+j(4),-297],[90,-148],{h:.05,stage:2,flat:false}).crease('wl',[-2,148.5],[-27+j(4),-297],[-90,-148],{h:.05,stage:2,flat:false});
 s.crease('br',[j(1.5),0],[j(.01),1],[20,0],{h:0,stage:2,flat:false}).crease('bl',[j(1.5),0],[j(.01),1],[-20,0],{h:0,stage:2,flat:false});
 s.dir=dir;s.kr=Array.from({length:NK},()=>.78+.44*r());return s.build()}
// angles for a dart: c corners 0..1, s second folds 0..1, body and wing in degrees, k = accordion angle in degrees
export function dartAng(S,{c=1,s=1,body=86,wing=80,k=0,c2=c,s2=s}={}){const d=S.dir,a={cr:d*178.5*c,cl:d*177.5*c2,sr:d*178.6*s,sl:d*177.4*s2,br:d*body,bl:d*body,wr:-d*wing,wl:-d*wing};
 for(let i=0;i<NK;i++){const j=NK-1-i;a['k'+i]=(j%2?-2:j?2:1)*d*k*S.kr[i]}return a}
export const crumpleLen=(k,S)=>{let L=7.5,z=0;return 7.5+(NK)*8.4*Math.cos(k*Math.PI/180)-8.4*Math.cos(k*Math.PI/180)};
