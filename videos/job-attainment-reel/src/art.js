// Everything that is printed on the paper.
import {C,rnd,cl} from './m.js';
import {cv,en,ur,wEn,fitEn} from './type.js';
const G2=(x,y,sx,sy)=>Math.exp(-(x*x)/(2*sx*sx)-(y*y)/(2*sy*sy)),S=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
// invented face, drawn from formulas; nobody real
export function lum(u,v){let L=.93-.12*S(.2,1,v)-.05*Math.abs(u-.5);const sh=.7+.95*Math.pow(Math.abs(u-.5),1.75)+.03*S(.1,.02,Math.abs(u-.5)),body=S(sh-.006,sh+.006,v),nw=.092+.05*S(.63,.72,v),neck=S(nw+.006,nw-.006,Math.abs(u-.5))*S(.5,.53,v);
 L=L*(1-neck)+neck*(.56-.2*S(.42,.6,u)-.26*G2(u-.5,v-.615,.12,.035));L=L*(1-body)+body*(.3+.13*S(.75,.2,u)-.1*G2(u-.5,v-.73,.12,.04));
 const col=Math.abs(Math.abs(u-.5)-(.095-.5*(v-.67)));if(v>.67&&v<.86)L-=.18*S(.014,.003,col)*body;if(v>.74&&Math.abs(u-.5)<.012)L+=.12*body;
 if(Math.max(G2(u-.322,v-.425,.014,.032),G2(u-.678,v-.425,.014,.032))>.4)L=.5;
 const jaw=.17-.03*S(.44,.6,v),fy=(v-.4)/(v<.4?.2:.228),inF=S(1.03,.985,Math.pow(Math.pow(Math.abs(u-.5)/jaw,2.25)+Math.pow(Math.abs(fy),2.25),1/2.25));
 let F=.76-.34*S(.5,.67,u)-.1*S(.42,.33,u)+.07*G2(u-.46,v-.29,.07,.04);F-=.27*(G2(u-.432,v-.383,.028,.0075)+G2(u-.568,v-.383,.028,.0075));F-=.17*(G2(u-.432,v-.413,.036,.017)+G2(u-.568,v-.413,.036,.017));F-=.3*(G2(u-.432,v-.418,.019,.0065)+G2(u-.568,v-.418,.019,.0065));
 F+=.1*G2(u-.488,v-.46,.01,.045);F-=.12*G2(u-.522,v-.46,.012,.045);F-=.2*G2(u-.5,v-.502,.026,.008);F-=.24*G2(u-.5,v-.549,.036,.0055);F-=.09*G2(u-.5,v-.562,.03,.01);F-=.08*G2(u-.5,v-.587,.03,.008);F-=.1*(G2(u-.35,v-.52,.03,.06)+G2(u-.65,v-.52,.03,.06));F+=.06*(G2(u-.43,v-.475,.03,.025)+G2(u-.56,v-.475,.03,.025));
 L=L*(1-inF)+inF*F;const hy=.262+.05*Math.pow(Math.abs(u-.47)/.17,2.4),hair=S(1.02,.98,Math.hypot((u-.5)/.19,(v-.335)/.178))*Math.max(S(hy+.008,hy-.008,v),S(.146,.158,Math.abs(u-.5))*S(.43,.4,v));
 return cl(L*(1-hair)+hair*(.15+.2*G2(u-.42,v-.2,.06,.025)+.05*Math.sin(u*150+v*40)))}
function halftone(g,x,y,w,h,ink,bg,st=5.2){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=bg;g.fillRect(x,y,w,h);g.fillStyle=ink;const a=.42,ca=Math.cos(a),sa=Math.sin(a),R=Math.hypot(w,h);
 for(let j=-R/st;j<R/st;j++)for(let i=-R/st;i<R/st;i++){const X=w/2+(i*ca-j*sa)*st,Y=h/2+(i*sa+j*ca)*st;if(X<-st||Y<-st||X>w+st||Y>h+st)continue;const d=1-lum(cl(X/w),cl(Y/h)),r=st*.74*Math.sqrt(d);g.beginPath();g.arc(x+X,y+Y,r,0,7);g.fill()}g.restore()}
export const K=6;                                                // canvas pixels per mm on an A4 sheet
const A4=()=>{const c=cv(210*K,297*K),g=c.getContext('2d');g.scale(K,K);return[c,g]};
// the CV. Placeholders only: this is the viewer's own page
export function cvSheet({job='Teacher',hi=0}={}){const[c,g]=A4(),P=C.plum,M=C.mag;g.fillStyle='#FBF8F2';g.fillRect(0,0,210,297);
 halftone(g,148,16,46,56,P,'#EAD3E4',1.15);
 en(g,'YOUR',15,34,24.5,P,900,112,'left',-.7);en(g,'NAME',15,56.5,24.5,P,900,112,'left',-.7);en(g,job,15.6,68.5,8.4,M,700,100,'left',-.05);
 const rule=(y,a=15,b=195,w=.55)=>{g.fillStyle=P;g.fillRect(a,y,b-a,w)};
 rule(79,15,195,.9);
 const sec=(t,y)=>en(g,t,15.2,y,5,P,800,112,'left',.2),row=(a,b,y)=>{en(g,a,66,y,5.6,C.ink,650,100);en(g,b,195,y,5.2,'#6c5a68',450,100,'right')};
 sec('Education',88.4);row('Degree, university','Year',88.4);row('Intermediate, college','Year',96.6);rule(101.6,15,195,.35);
 sec('Experience',110.6);row('Job title, organisation','Dates',110.6);row('Internship, organisation','Dates',118.8);rule(124,15,195,.35);
 // big lettering that still reads when the page is folded into a plane
 const px=fitEn('CV',124,{st:125});en(g,'CV',105,200,px,M,900,125,'center');
 rule(210,15,195,.9);en(g,'SKILLS',14.6,226.5,17,P,900,112,'left',-.3);
 [['Communication',15,241],['Teamwork',15,254],['Problem solving',112,241],['Digital skills',112,254]].forEach(([s,x,y])=>en(g,s,x+9.5,y,8.2,C.ink,600,100,'left',-.05));
 g.strokeStyle=P;g.lineWidth=.6;[[15,241],[15,254],[112,241],[112,254]].forEach(([x,y])=>g.strokeRect(x+.3,y-5.6,5.6,5.6));
 en(g,'Languages  Urdu, English',15.2,271,5.6,'#6c5a68',500);en(g,'Phone  Email  City',195,271,5.6,'#6c5a68',500,100,'right');rule(277,15,195,.35);
 return c}
// reverse of the sheet, seen from behind: solid magenta with a slightly paler edge where the ink stops
export function backSheet(){const[c,g]=A4();g.fillStyle=C.mag;g.fillRect(0,0,210,297);return c}
