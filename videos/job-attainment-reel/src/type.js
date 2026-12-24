// Lettering. Words become coverage masks (white on black) and are set on the scene as cut paper.
import {hex,C} from './m.js';
export const ST={62:'extra-condensed',75:'condensed',87:'semi-condensed',100:'normal',112:'semi-expanded',125:'expanded'};
export async function loadFonts(){const F=[new FontFace('A','url(assets/fonts/archivo-var.woff2)',{weight:'100 900',stretch:'62% 125%'}),new FontFace('N','url(assets/fonts/nastaliq-700.woff2)',{weight:'700'}),new FontFace('N','url(assets/fonts/nastaliq-400.woff2)',{weight:'400'})];
 for(const f of F){await f.load();document.fonts.add(f)}}
export const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c};
export const setEn=(g,px,w=900,st=100,ls=0)=>{g.direction='ltr';g.fontStretch=ST[st];g.font=`${w} ${px}px A`;g.fontStretch=ST[st];g.letterSpacing=ls+'px';g.wordSpacing=(w>=800?.1:.03)*px+'px'};  // heavy Archivo has a very thin space
export const setUr=(g,px,w=700)=>{g.letterSpacing=g.wordSpacing='0px';g.fontStretch='normal';g.font=`${w} ${px}px N`;g.direction='rtl'};
export const PRINTS=new Map();                                         // canvas -> printed words and solid blocks, with their ink boxes
const note=(g,s,box,own)=>{const t=g.getTransform(),X=[box[0]*t.a+t.e,box[2]*t.a+t.e],Y=[box[1]*t.d+t.f,box[3]*t.d+t.f];if(!PRINTS.has(g.canvas))PRINTS.set(g.canvas,[]);PRINTS.get(g.canvas).push({s,own,k:Math.abs(t.a),box:[Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)]})};
const inkBox=(g,s,x,y)=>{const m=g.measureText(s);return[x-m.actualBoundingBoxLeft,y-m.actualBoundingBoxAscent,x+m.actualBoundingBoxRight,y+m.actualBoundingBoxDescent]};
export const block=(g,s,x,y,w,h,own)=>note(g,s,[x,y,x+w,y+h],own);      // a button or picture that words must keep clear of
export const en=(g,s,x,y,px,c='#000',w=900,st=100,al='left',ls=0)=>{setEn(g,px,w,st,ls);g.textAlign=al;g.fillStyle=c;g.fillText(s,x,y);if(s.trim())note(g,s,inkBox(g,s,x,y))};
export const ur=(g,s,x,y,px,c='#000',w=700,al='right')=>{setUr(g,px,w);g.textAlign=al;g.fillStyle=c;g.fillText(s,x,y);note(g,s,inkBox(g,s,x,y))};
const mc=cv(8,8).getContext('2d');
export const wEn=(s,px,w=900,st=100,ls=0)=>{setEn(mc,px,w,st,ls);mc.textAlign='left';const m=mc.measureText(s);return{w:m.width,l:m.actualBoundingBoxLeft,r:m.actualBoundingBoxRight,a:m.actualBoundingBoxAscent,d:m.actualBoundingBoxDescent}};
export const wUr=(s,px,w=700)=>{setUr(mc,px,w);mc.textAlign='right';const m=mc.measureText(s);return{w:m.width,l:m.actualBoundingBoxLeft,r:m.actualBoundingBoxRight,a:m.actualBoundingBoxAscent,d:m.actualBoundingBoxDescent}};
const SS=1.6,memo=new Map();                                  // mask pixels per screen pixel
// one word (or one run) as a mask. Coordinates are screen pixels relative to the pen origin (left for English, right for Urdu)
export function word(R,s,kind,px,{w,st=100,ls=0}={}){const k=[s,kind,px,w,st,ls].join('|');if(memo.has(k))return memo.get(k);w??=kind=='u'?700:900;
 const u=kind=='u',m=u?wUr(s,px,w):wEn(s,px,w,st,ls),pad=u?px*.42:px*.06+4,x0=u?-Math.max(m.w,m.l)-pad:-m.l-pad,x1=u?Math.max(m.r,0)+pad:m.r+pad,y0=-(u?Math.max(m.a,px*1.86):m.a)-pad,y1=(u?Math.max(m.d,px*.62):m.d)+pad;
 const c=cv((x1-x0)*SS,(y1-y0)*SS),g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,c.width,c.height);g.scale(SS,SS);g.translate(-x0,-y0);if(u)ur(g,s,0,0,px,'#fff',w);else en(g,s,0,0,px,'#fff',w,st,'left',ls);
 PRINTS.delete(c);let F;const o={get F(){return F||(F=R.tex(c,'mask',{aniso:4}))},cv:c,x0,x1,y0,y1,adv:m.w,s,kind,px,m};memo.set(k,o);return o}
// splits an Urdu line into words with the pen position of each word (px, from the right edge, going left)
export function lineUr(R,s,px,w=700){const ws=s.split(' '),o=[];let pre='';for(const q of ws){const x=pre?wUr(pre,px,w).w:0;o.push({g:word(R,q,'u',px,{w}),x:-x});pre+=q+' '}o.w=wUr(s,px,w).w;return o}
export function lettersEn(R,s,px,{w=900,st=100,ls=0}={}){const o=[];for(let i=0;i<s.length;i++){if(s[i]==' ')continue;const x=wEn(s.slice(0,i+1),px,w,st,ls).w-wEn(s[i],px,w,st,ls).w;o.push({g:word(R,s[i],'e',px,{w,st,ls}),x})}o.w=wEn(s,px,w,st,ls).w-ls;return o}
export const fitEn=(s,width,{w=900,st=100,ls=0}={})=>{const m=wEn(s,100,w,st,ls*100);return 100*width/(m.r+m.l)};
// ink profile of a word: for every 4 px band of height, where its ink starts and ends
const BAND=4;
function prof(o){if(o.pf)return o.pf;const w=o.cv.width,h=o.cv.height,d=o.cv.getContext('2d').getImageData(0,0,w,h).data,P=new Map();let L=1e9,R=-1e9;for(let y=0;y<h;y++){let a=-1,b=0;for(let x=0;x<w;x++)if(d[(y*w+x)*4]>90){if(a<0)a=x;b=x}if(a<0)continue;const k=Math.round((y/SS+o.y0)/BAND),l=a/SS+o.x0,r=(b+1)/SS+o.x0,q=P.get(k);if(q){q[0]=Math.min(q[0],l);q[1]=Math.max(q[1],r)}else P.set(k,[l,r]);L=Math.min(L,l);R=Math.max(R,r)}return o.pf={P,L,R}}
const joinP=(A,B,x)=>{for(const[k,[l,r]]of B.P){const q=A.P.get(k);if(q){q[0]=Math.min(q[0],l+x);q[1]=Math.max(q[1],r+x)}else A.P.set(k,[l+x,r+x])}A.L=Math.min(A.L,B.L+x);A.R=Math.max(A.R,B.R+x);return A};
// A right-to-left line that mixes Urdu and English. Each word is pushed up to the one before it until the closest ink is exactly
// one word space away, so spacing is even and nothing can touch. '|' inside an Urdu word marks a joint that only needs a hair of space.
// If the line is wider than `max` the whole line is made smaller. parts: [{u|e:text, px, st, t:time or [times], w, dy, gap}]
export function mixLine(R,parts,xr,y,{max=890,gap=.36,step=.022,over=.02}={}){let k=1,out;for(let pass=0;pass<5;pass++){out=[];let run=null;const put=(items,pf,px,G,ov)=>{let x;if(!run){x=xr-pf.R;run={P:new Map(),L:1e9,R:-1e9}}else{const V=px*.42;x=run.L-pf.R+ov*px;for(const[r,a]of run.P)for(const[s,b]of pf.P){const dy=(r-s)*BAND;if(Math.abs(dy)<V)x=Math.min(x,a[0]-b[1]-G*px*Math.sqrt(1-(dy/V)**2))}}joinP(run,pf,x);for(const q of items)out.push({...q,x:x+q.x})};
  for(const p of parts){const px=p.px*k,T=Array.isArray(p.t)?p.t:[p.t],dy=(p.dy||0)*k,G=p.gap??gap;
   if(p.u)p.u.split(' ').forEach((wd,i)=>wd.split('|').forEach((s,j)=>{const o=word(R,s,'u',px,{w:p.w});put([{g:o,x:0,y:y+dy,t:T[Math.min(i,T.length-1)],opt:{grp:wd.includes('|')?wd+y:undefined}}],prof(o),px,j?.07:G,j?.8:over)}));
   else{const o={w:p.w??900,st:p.st??112,ls:p.ls??0},L=lettersEn(R,p.e,px,o),pf={P:new Map(),L:1e9,R:-1e9};for(const q of L)joinP(pf,prof(q.g),q.x);put(L.map((q,i)=>({g:q.g,x:q.x,y:y+dy,t:T[0]+i*(p.step??step),opt:{grp:p.e+y}})),pf,px,G,over)}}
  const w=xr-run.L;out.w=w;out.k=k;if(w<=max+.5)break;k*=max/w*.999}return out}
