// 13.9 - 21.9 s: the right portal and its listings, a CV for each of those jobs, the letter, the envelope that opens into STAR.
import {M4,lerp,cl,tw,prog,E,hex,C,rnd,ring} from './m.js';
import {urLine,enLine,setLine,LIN,at,MM,CD,land} from './props.js';
import {Sheet,rect} from './fold.js';import {cv,en,ur,fitEn,wEn,mixLine,block} from './type.js';import {lum} from './art.js';
import {ground,slideGround,mainCam,mainLight,GZ} from './stage.js';import {lathe} from './find.js';
// Job portals drawn as paper browser windows. Plain descriptions instead of brand names, so nobody goes looking for a site that does not exist.
const PW=168,PH=250,CH=53;
function chrome(g,name,col,ink){g.fillStyle='#FBF8F2';g.fillRect(0,0,PW,PH);g.fillStyle=col;g.fillRect(0,0,PW,46);for(let i=0;i<3;i++){const x=13+i*8.5;g.fillStyle='#2b0a24';g.beginPath();g.arc(x,9.5,2.7,0,7);g.fill();g.fillStyle='rgba(255,255,255,.28)';g.beginPath();g.arc(x+.35,10,2.7,.2,2.6);g.arc(x,9.5,2.7,2.6,.2,true);g.fill()}
 en(g,name,11,37.5,Math.min(25,fitEn(name,118,{st:100})),ink,900,100,'left',-.5);
 g.fillStyle='#EFE6D6';g.fillRect(9,54,PW-18,19);g.fillStyle=col;g.fillRect(PW-28,54,19,19);g.strokeStyle=ink;g.lineWidth=1.7;g.beginPath();g.arc(PW-19.4,62.6,4.1,0,7);g.moveTo(PW-16.4,65.7);g.lineTo(PW-12.9,69.3);g.stroke()}
function card(g,x,y,w,h,job,where,col,strong){g.fillStyle=strong?'#FFFFFF':'#F1E9DB';g.fillRect(x,y,w,h);g.fillStyle=col;g.fillRect(x,y,2.6,h);const jp=Math.min(17.6,fitEn(job,w-41-10-9,{st:87}));en(g,job,x+10,y+23,jp,strong?C.plum:'#8d7a86',900,87,'left');en(g,where,x+10.4,y+37.5,fitEn(where,1000)>0?Math.min(9,fitEn(where,w-41-10-9,{w:500})):9,strong?'#6c5a68':'#a99aa4',500,100,'left',-.05);
 g.fillStyle=col;g.fillRect(x+w-41,y+h/2-9.5,33,19);block(g,'[Apply button]',x+w-41,y+h/2-9.5,33,19,'Apply');en(g,'Apply',x+w-24.5,y+h/2+3.6,10.4,'#FBF8F2',800,100,'center',-.05)}
function portalArt(name,col,ink,list){const k=6,c=cv(PW*k,PH*k),g=c.getContext('2d');g.scale(k,k);chrome(g,name,col,ink);en(g,'Search jobs',14,67.2,10,'#8d7a86',500,100,'left',-.05);list.forEach(([j,w],i)=>card(g,9,81+i*55,PW-18,50,j,w,col,false));return c}
const LIST=[['Teacher','School, Multan'],['Designer','Print studio, Lahore'],['Accountant','Textile mill, Faisalabad']],CWD=PW-18,CHT=50;
function listArt([j,p]){const k=7,c=cv(CWD*k,CHT*k),g=c.getContext('2d');g.scale(k,k);card(g,0,0,CWD,CHT,j,p,C.mag,true);return c}
function waiting(c){const g=c.getContext('2d');for(let i=0;i<3;i++){const y=81+i*55;g.fillStyle='#F3ECDF';g.fillRect(9,y,CWD,CHT);g.fillStyle='#E4D9C6';for(const[x,yy,w,h]of[[19,y+10,74-i*8,13],[19,y+30,50+i*9,7],[118,y+15.5,33,19]]){g.beginPath();g.roundRect(x,yy,w,h,1.5);g.fill()}}return c}
// one person, one life; each job pulls different lines to the top
const DONE={teach:'Taught evening classes',club:'Ran a school science club',post:'Designed event posters',vid:'Edited videos for a page',acc:'Kept the shop accounts',stock:'Managed stock in Excel'};
export const JOBS=[['TEACHER',['teach','club']],['DESIGNER',['post','vid']],['ACCOUNTANT',['acc','stock']]];
const K=6;let face;
function portrait(g,x,y,w,h){if(!face){face=cv(230,280);const q=face.getContext('2d'),d=q.createImageData(230,280),a=[93,22,77],b=[240,221,236];for(let j=0;j<280;j++)for(let i=0;i<230;i++){const L=cl(lum(i/230,j/280)*1.06),o=(j*230+i)*4;for(let e=0;e<3;e++)d.data[o+e]=lerp(a[e],b[e],L);d.data[o+3]=255}q.putImageData(d,0,0)}g.imageSmoothingQuality='high';g.drawImage(face,x,y,w,h)}
export function jobSheet([job,top]){const c=cv(210*K,297*K),g=c.getContext('2d');g.scale(K,K);g.fillStyle='#FBF8F2';g.fillRect(0,0,210,297);portrait(g,15,15,42,51);en(g,'YOUR',65,37,23,C.plum,900,112,'left',-.6);en(g,'NAME',65,58.5,23,C.plum,900,112,'left',-.6);
 g.fillStyle=C.mag;g.fillRect(0,80,210,47);const st=job.length>8?75:job.length>7?100:112,px=Math.min(fitEn(job,180,{st}),44);en(g,job,15,103.5+px*.345,px,'#FBF8F2',900,st,'left');
 en(g,'EXPERIENCE',15,146,8.6,C.plum,900,112,'left',.1);const rest=Object.keys(DONE).filter(k=>!top.includes(k));let y=166;for(const k of top){g.fillStyle='#EBC3E3';g.fillRect(12,y-10.6,186,15.4);en(g,DONE[k],16,y,11.4,C.plum,800,100,'left',-.12);y+=19.5}y+=1;for(const k of rest){en(g,DONE[k],16,y,8.6,'#9c8b98',500,100,'left',-.05);y+=13.6}
 g.fillStyle=C.plum;g.fillRect(15,262,180,.8);en(g,'EDUCATION',15,275,6.6,C.plum,800,112,'left',.1);en(g,'Degree, university',74,275,6.8,'#6c5a68',500);en(g,'Year',195,275,6.8,'#6c5a68',500,100,'right');return c}
function letterArt(){const c=cv(210*K,297*K),g=c.getContext('2d');g.scale(K,K);g.fillStyle='#FBF8F2';g.fillRect(0,0,210,297);g.fillStyle=C.plum;g.fillRect(0,0,210,74);const p1=fitEn('COVER',180,{st:112}),p2=fitEn('LETTER',180,{st:112});en(g,'COVER',14,36,Math.min(p1,40),'#FBF8F2',900,112,'left',-.6);en(g,'LETTER',14,66,Math.min(p1,40)*.9,'#E7B9DE',900,112,'left',-.6);
 const L=['Dear Hiring Manager,','','I am applying for the post of Accountant.','For two years I kept the accounts of a','family shop and moved its stock records','into Excel.','','I would like to do the same careful work','for your team. My CV is attached.','','Thank you for your time,'];L.forEach((s,i)=>en(g,s,15,96+i*12.6,9.1,i?C.ink:C.plum,i?500:800,100,'left',-.1));
 g.strokeStyle=C.mag;g.lineWidth=1.7;g.lineCap='round';g.beginPath();g.moveTo(16,254);g.bezierCurveTo(28,226,42,232,34,252);g.bezierCurveTo(30,266,52,250,58,240);g.bezierCurveTo(60,256,72,252,76,242);g.bezierCurveTo(80,258,96,246,104,240);g.stroke();en(g,'Your Name',15,273,8.6,C.ink,600);return c}
const flipV=c=>{const d=cv(c.width,c.height),g=d.getContext('2d');g.translate(0,d.height);g.scale(1,-1);g.drawImage(c,0,0);return d};
export const EV=118,FH=85;                                             // envelope side and flap height, mm
function envArt(letters){const N=EV+2*FH,k=6,c=cv(N*k,N*k),g=c.getContext('2d');g.scale(k,k);g.fillStyle='#FBF8F2';g.fillRect(0,0,N,N);if(!letters){g.strokeStyle='#E2B2DA';g.lineWidth=1.5;for(let i=-N;i<N;i+=7){g.beginPath();g.moveTo(i,0);g.lineTo(i+N,N);g.stroke()}return c}
 const m=N/2,L=(s,w,x,y,p,q)=>{en(g,s,x,y,p,C.mag,900,112,'center');en(g,w,x,y+q*1.28,q,C.plum,800,100,'center',.15)};
 L('S','Situation',m,FH-20.5,43,11.4);L('T','Task',N-FH+24.5,m+8.5,43,11.4);L('A','Action',m,N-FH+34.5,43,11.4);L('R','Result',FH-24.5,m+8.5,43,11.4);
 const a=fitEn('STAR',96,{st:125}),b=fitEn('METHOD',96,{st:112});g.fillStyle=C.plum;g.fillRect(FH,FH,EV,EV);en(g,'STAR',m,m+2,a,'#FBF8F2',900,125,'center');en(g,'METHOD',m,m+2+b*.7+7,b,'#E7B9DE',900,112,'center');return c}
export const envNet=()=>{const h=EV/2,N=h+FH,s=new Sheet(rect(EV,EV),{uv:[-N,-N,N,N]});s.flap('L',[[-h,-h],[-h,h],[-N,0]],[-h,0],[0,1],{h:1.3}).flap('R',[[h,-h],[h,h],[N,0]],[h,0],[0,1],{h:1.7}).flap('D',[[-h,-h],[h,-h],[0,-N]],[0,-h],[1,0],{h:2.1}).flap('U',[[-h,h],[h,h],[0,N]],[0,h],[1,0],{h:2.5});return s.build()};
export function makeWork(R,X){const q={};
 const pm0=(F,back)=>({type:'SHEET',F:R.tex(F),B:R.solid(back),trans:.18,rough:.22}),mv='#8A5E86',gy='#A98AA6';
 q.pages=[pm0(portalArt('Urgent Jobs',mv,'#F6F1E9',[['Office work','City not given'],['Any job','No details'],['Helper','Call for details']]),mv),pm0(portalArt('Jobs Group',gy,'#F6F1E9',[['Staff wanted','No details'],['Urgent job','City not given'],['Work today','Call for details']]),gy),pm0(waiting(portalArt('Job Portal',C.mag,'#FBF8F2',[])),C.mag),null];q.pages[3]=q.pages[1];
 q.page=new Sheet(rect(PW,PH),{cell:21}).build();q.listM=LIST.map(l=>({type:'SHEET',F:R.tex(listArt(l)),B:R.solid('#C77DB8'),trans:.16,rough:.2}));q.card=new Sheet(rect(CWD,CHT,-CWD/2,-CHT),{cell:25}).build();
 q.g1=mixLine(R,[{u:'پھر صحیح جگہ',px:116,t:[14.34,14.49,14.68]}],985,440);q.g2=mixLine(R,[{e:'JOB',px:124,t:14.95},{u:'ڈھونڈنا سیکھتے ہیں',px:104,t:[15.16,15.47,15.82]}],985,664);
 q.half=[new Sheet(rect(210,148.5,-105,0),{uv:[-105,-148.5,105,148.5]}).build(),new Sheet(rect(210,148.5,-105,-148.5),{uv:[-105,-148.5,105,148.5]}).build()];q.fl=new Sheet(rect(210,148.5,-105,0),{uv:[-105,-148.5,105,148.5]}).build();
 const cs=JOBS.map(jobSheet),pm=(F,B)=>({type:'SHEET',F,B,trans:.2,rough:.22});const tf=cs.map(c=>R.tex(c)),tv=cs.map(c=>R.tex(flipV(c)));q.cvM=tf.map(F=>pm(F,X.paper.B));q.flM=[0,1].map(i=>pm(tf[i],tv[i+1]));
 q.letM=pm(R.tex(letterArt()),X.paper.B);q.a4=new Sheet(rect(210,297)).crease('h',[0,0],[1,0],[0,90],{h:.5}).build();
 q.h1=mixLine(R,[{u:'ہر',px:116,t:16.36},{e:'JOB',px:124,t:16.5},{u:'کے حساب سے',px:116,t:[16.71,16.8,17.09]}],985,404);
 q.h2=mixLine(R,[{e:'CV',px:112,t:17.26},{u:'اور',px:92,t:17.57},{e:'COVER LETTER',px:104,st:87,t:17.71,step:.028}],985,598);
 q.env=envNet();q.envA={type:'SHEET',F:R.tex(envArt(0)),B:X.paper.B,trans:.12,rough:.24};q.envB={type:'SHEET',F:R.tex(envArt(1)),B:X.paper.B,trans:.12,rough:.24};
 const pi=fitEn('INTERVIEW',850,{st:112});q.i1=enLine(R,'INTERVIEW',540,242+pi*.7,pi,18.95,.03,{st:112,al:'center'}).map(w=>({...w,opt:{grp:'IN'}}));q.i2=mixLine(R,[{u:'کی تیاری',px:120,t:[19.31,19.45]}],1000,556);return q}
const LAND=[14.99,15.2,15.5];
export function portals(T,B,q,X,tick){ground(B,X,'plum');const go=prog(T,14.17,14.68),up=tw(T,14.06,14.32,'io3'),hit=T-14.68,over=hit>0?.05*Math.exp(-9*hit)*Math.sin(hit*30):0,s=2*(E.io2(go)*.7+E.out2(go)*.3)+over,sel=tw(T,14.68,14.92,'io3'),b=hit>0?Math.exp(-11*hit)*Math.sin(hit*44):0,CY=(960-1149)*MM;
 q.pages.forEach((m,i)=>{const d=i-s;if(Math.abs(d)>1.6)return;const me=i==2,x=d*lerp(212,me?212:236,sel),turn=cl(d,-1,1)*-24*up,z=lerp(GZ+3,-26*Math.min(1,Math.abs(d))-(me?0:34*sel)+(me?26*sel:0),up),sc=1.135*(me?1+.03*sel:1),M=M4.chain(M4.T(x,CY-(me?2.5*b:0)-(me?0:6*sel),z),M4.ry(turn),M4.rz(me?-.9*sel:0),M4.S(sc));
  q.page.emit(B,m,{M,d2:p=>[p[0],p[1],p[2]+up*(.0009*p[0]*p[0]*(1-.5*sel)-.0002*p[1]*p[1])]});
  if(me){const lift=(p)=>.0009*p*p*(1-.5*sel);
   if(T>14.66){const h=T-14.66,k=1+.42*Math.exp(-17*h)*Math.cos(h*30),S=15.5*k,P=[[-S,-S],[S,-S],[S,S],[-S,S]].map(([a,c])=>M4.pt(M,[63+a,PH/2-23+c,lift(63+a)+2.4]));B.quad(tick,P,undefined,[1,...LIN.cream])}
   // the listings land one by one with the spoken words, each hinged on its own top edge like the lettering
   LAND.forEach((t,i)=>{if(T<t)return;const a=104*land(T,t,4.2,8.5)*Math.PI/180,c=Math.cos(a),n=Math.sin(a),y=PH/2-81-i*55;q.card.emit(B,q.listM[i],{M,d2:p=>[p[0],y+p[1]*c,2.4+lift(p[0])-p[1]*n]})})}});
 const w={z:GZ+9,col:LIN.cream};setLine(B,q.g1,T,w);setLine(B,q.g2,T,w);
 return{cam:mainCam({d:CD*(1-.03*tw(T,14.7,16,'sm'))}),light:mainLight(),grade:{vig:.2,exp:1.06}}}
export function cvs(T,B,q,X){if(T<18.62)ground(B,X,'oat');else slideGround(B,X,T,18.62,18.94,'oat','plum',-90,5);
 const F=[16.525,16.825],y0=-62,out=tw(T,17.58,17.88,'io3'),back=tw(T,18.06,18.3,'io3'),inn=tw(T,16.16,16.44,'io3'),sc0=.86;
 const f=(t)=>{const u=T-t;if(u<=0)return 0;const k=E.in2(cl(u/.15));return u<.15?180*k:180-11*Math.exp(-14*(u-.15))*Math.abs(Math.sin((u-.15)*34))};
 const jolt=F.reduce((s,t)=>s+(T>t+.15?Math.exp(-16*(T-t-.15))*Math.cos((T-t-.15)*40):0),0);
 const s=lerp(sc0,.68,out),s2=lerp(s,.5,back),Mcv=M4.chain(M4.T(lerp(lerp(0,-77,out),0,back),lerp(lerp(y0,-54,out),-21,back)-3*jolt,lerp(lerp(lerp(GZ+2.5,6,inn),30,out),18.5,back)-4*jolt),M4.rz(lerp(lerp(-1.2,3.6,out),0,back)),M4.S(s2));
 if(out<=0){const n=T>=F[1]+.15?2:T>=F[0]+.15?1:0,run=T>=F[1]&&T<F[1]+.6?1:T>=F[0]&&T<F[0]+.6?0:-1;const topI=T>=F[1]?2:T>=F[0]?1:0,botI=n;
  q.half[0].emit(B,q.cvM[topI],{M:Mcv});q.half[1].emit(B,q.cvM[run>=0?run+(f(F[run])>=180?1:0):botI],{M:Mcv});
  if(run>=0){const a=f(F[run]);q.fl.emit(B,q.flM[run],{M:M4.chain(Mcv,M4.T(0,0,.5),M4.rx(a),M4.T(0,0,.5))})}}
 else if(T<18.75){const h=-178*tw(T,18.13,18.31,'io3');q.a4.emit(B,q.cvM[2],{ang:{h},M:Mcv});
  const L=tw(T,17.66,17.96,'out3');if(L>0){const M=M4.chain(M4.T(lerp(lerp(10,74,L),0,back),lerp(lerp(-54,-74,L),-21,back),lerp(lerp(-14,42,tw(T,17.68,17.88)),19.6,back)),M4.rz(lerp(lerp(3,-3.8,L),0,back)),M4.S(lerp(.68,s2,back)));q.a4.emit(B,q.letM,{ang:{h},M})}}
 // envelope comes up under the folded pages and closes
 if(T>18.12)envelope(T,B,q,18.12);
 const w={z:GZ+8,col:LIN.plum};if(T<18.75)for(const l of[q.h1,q.h2])setLine(B,l,T,{...w,out:18.4});
 if(T>18.8){setLine(B,q.i1,T,{z:GZ+9,col:LIN.cream});setLine(B,q.i2,T,{z:GZ+9,col:LIN.cream})}
 return{cam:mainCam({d:CD*(1-.02*tw(T,16.4,18.6,'sm'))}),light:mainLight(),grade:{vig:lerp(.13,.2,tw(T,18.62,18.94)),exp:1.1}}}
const OPEN={U:19.74,R:19.88,D:20.02,L:20.16},SHUT=21.0;
export function envelope(T,B,q,t0){const up=tw(T,t0,t0+.24,'out3'),st=T<18.95?0:1,A={},cl0={L:18.4,R:18.45,D:18.5,U:18.56},lift=tw(T,18.62,19.0,'io3');let kick=0;
 for(const k in OPEN){const c=tw(T,cl0[k],cl0[k]+.15,'io3'),o=T-OPEN[k],op=o<=0?0:1-Math.exp(-11*o)*Math.cos(o*21);kick+=o>0?Math.exp(-10*o)*Math.sin(o*38):0;const pre=o<0&&o>-.16?6*Math.sin((o+.16)/.16*Math.PI):0;A[k]=(st?1:c)*(178-(k=='U'?2:0))*(1-op)-pre;if(st&&op>0)A[k]=lerp(178,3,op)-0;if(T>SHUT){const o={L:0,D:.03,R:.06,U:.09}[k];A[k]=lerp(A[k],178,tw(T,SHUT+o,SHUT+.16+o,'io3'))}}
 const y=lerp(-58,-37,lift),M=M4.chain(M4.T(0,y-300*(1-up),lerp(18,36,lift)+7*kick),M4.rz(lerp(0,1,lift)*(1.6*Math.sin((T-18.9)*2.4))+1.2*kick),M4.rx(-3*kick),M4.ry(-90*tw(T,21.2,21.34,'in2')));
 q.env.emit(B,st?q.envB:q.envA,{ang:A,M});return M}
export function star(T,B,q,X){if(T<21.1)ground(B,X,'plum');else slideGround(B,X,T,21.1,21.44,'plum','mag',180,6);envelope(T,B,q,18.12);for(const l of[q.i1,q.i2])setLine(B,l,T,{z:GZ+9,col:LIN.cream,out:20.94});
 return{cam:mainCam({d:CD*(.98-.015*tw(T,19.7,21.2,'sm'))}),light:mainLight(),grade:{vig:.2,exp:1.1}}}
