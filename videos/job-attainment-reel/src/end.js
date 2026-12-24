// 25.5 - 35.8 s: the finished CV folds into a plane that flies, goes past the lens, and leaves the card people act on.
import {M4,lerp,cl,tw,prog,E,hex,C,ring} from './m.js';
import {dart,dartAng,enLine,setLine,setWord,LIN,MM,CD,at,land} from './props.js';
import {Sheet,rect} from './fold.js';import {cv,en,fitEn,wEn,mixLine,block} from './type.js';
import {slideGround,ground,mainCam,mainLight,GZ} from './stage.js';import {SHEET} from './people.js';
export function makeEnd(R,X,Tn,Pe,img){const q={};q.S=dart({dir:1});q.mat={...Pe.brandM,O:Tn.mat.O,ov:[0,0,0,0],c1:hex(C.ora),c2:hex(C.ora)};
 // SKILL stays put while the sentence around it changes
 const ps=fitEn('SKILL',800,{st:125}),y0=374,y1=y0+58+ps*.7;q.yS=y1;
 q.a=mixLine(R,[{e:'JOB',px:118,t:25.7},{u:'ڈھونڈنا بھی ایک',px:112,t:[25.98,26.3,26.44]}],985,y0);q.s=enLine(R,'SKILL',985,y1,ps,26.68,.04,{st:125,al:'right'}).map(o=>({...o,opt:{grp:'SKILL'}}));
 q.b=mixLine(R,[{u:'ہے',px:128,t:26.95}],985,y1+190);q.c=mixLine(R,[{u:'اور',px:118,t:27.44}],985,y0);q.d=mixLine(R,[{u:'سیکھی جاتی ہے',px:116,t:[28.16,28.45,28.73]}],985,y1+260);
 // the card
 q.e1=mixLine(R,[{u:'ابھی رجسٹر کریں',px:140,t:[29.46,29.63,30.0]}],985,446,{max:850});
 {const w=470,h=64,k=5,c=cv(w*k,h*k),g=c.getContext('2d');g.scale(k,k);g.fillStyle=C.ora;g.fillRect(0,0,w,h);const p=fitEn('pmyp.gov.pk',292,{st:100});en(g,'pmyp.gov.pk',w/2,h/2+p*.235,p,C.plum,900,100,'center');q.bandM={type:'SHEET',F:R.tex(c),B:R.solid('#C9661A'),trans:.1,rough:.2};q.band=new Sheet(rect(w,h));for(let i=4;i>=1;i--)q.band.crease('z'+i,[w/2-i*w/5,0],[0,1],[-w,0],{h:0,flat:false});q.band.build()}
 const L=115,W=850,o3={st:87},hub='PMYP DIGITAL YOUTH HUB'.split(' '),sp=.36,un=hub.reduce((a,w)=>a+wEn(w,100,900,87).w,0)/100+sp*3,pp=W/un;q.y3=846;q.e3=[];{let x=L;hub.forEach((w,j)=>{q.e3.push(...enLine(R,w,x,q.y3,pp,[30.34,30.95,31.33,31.55][j],.02,o3).map(o=>({...o,opt:{grp:'HUB'+j}})));x+=wEn(w,pp,900,87).w+sp*pp})}
 // the way there: site, section, platform, course
 const arrow=(()=>{const c=cv(120,80),g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,120,80);g.strokeStyle='#fff';g.lineWidth=13;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(16,40);g.lineTo(100,40);g.moveTo(72,14);g.lineTo(102,40);g.lineTo(72,66);g.stroke();return{F:R.tex(c,'mask'),cv:c,x0:0,x1:54,y0:-34,y1:2,s:'→',px:50}})();
 const pr=54,ry=954,seg=(s,x,t,grp)=>{const l=enLine(R,s,x,ry,pr,t,.012,{st:87,w:800});l.forEach(o=>o.opt={grp});return l},r1=seg('Education',L,31.8,'R1'),xe=L+wEn('Education',pr,800,87).w+30,r2=seg('VSO LMS',xe+54+30,31.96,'R2'),xf=xe+84+wEn('VSO LMS',pr,800,87).w+30;q.e4=[...r1,{g:arrow,x:xe,y:ry-1,t:31.9},...r2,{g:arrow,x:xf,y:ry-1,t:32.06}];
 const pj=fitEn('JOB ATTAINMENT',W,{st:75});q.e5=enLine(R,'JOB ATTAINMENT',L,ry+42+pj*.7,pj,32.1,.012,{st:75}).map((o,i)=>({...o,opt:{grp:i<3?'JOB':'ATT'}}));const yf=ry+42+pj*.7+34+44;q.e6=enLine(R,'FREE CERTIFICATE',L,yf,62,32.3,.01,{st:100}).map(o=>({...o,opt:{grp:'FREE'}}));q.yf=yf;
 // partners on white
 {const w=302,h=44,k=7,c=cv(w*k,h*k),g=c.getContext('2d');g.scale(k,k);g.fillStyle='#fff';g.fillRect(0,0,w,h);g.imageSmoothingQuality='high';const box={vso:[63,100,939,394],pmyp:[7,3,1193,745],ukid:[122,109,1455,466],bargad:[0,0,1546,779]},hh={vso:21,pmyp:31,ukid:22,bargad:25},ks=Object.keys(box),ws=ks.map(n=>hh[n]*(box[n][2]-box[n][0])/(box[n][3]-box[n][1])),gap=(w-24-ws.reduce((a,b)=>a+b))/3;let x=12;ks.forEach((n,i)=>{const b=box[n];g.drawImage(img[n],b[0],b[1],b[2]-b[0],b[3]-b[1],x,(h-hh[n])/2,ws[i],hh[n]);block(g,'['+n+']',x,(h-hh[n])/2,ws[i],hh[n]);x+=ws[i]+gap});q.logoGap=gap;q.cardM={type:'SHEET',F:R.tex(c),B:R.solid('#EFE8DC'),trans:.06,rough:.1,tone:.03};q.card=new Sheet(rect(w,h),{cell:22}).build()}
 // banner towed by the plane
 {const w=232,h=30,k=7,c=cv(w*k,h*k),g=c.getContext('2d');g.scale(k,k);g.fillStyle=C.mag;g.fillRect(0,0,w,h);const s='SECURE YOUR NEXT JOB',p=fitEn(s,w-22,{st:87});en(g,s,w/2,h/2+p*.35,p,'#FBF8F2',900,87,'center');q.banM={type:'SHEET',F:R.tex(c),B:R.solid('#8A1D74'),trans:.2,rough:.2};q.ban=new Sheet(rect(w,h,-w,-h/2),{cell:8}).build()}
 q.line={type:'PLAIN',spec:0,trans:0,rough:0,tone:0};return q}
// the closing plane: flat CV -> corners -> second folds -> body and wings -> flight -> past the lens
function plane(T,B,q){const f=(a,b)=>tw(T,a,b,'io3'),sn=t=>T>t?6*Math.exp(-13*(T-t))*Math.abs(Math.sin((T-t)*27)):0,A={cr:178.5*f(25.86,26.06)-sn(26.06),cl:177.5*f(26.0,26.2)-sn(26.2),sr:178.6*f(26.34,26.56)-sn(26.56),sl:177.4*f(26.48,26.7)-sn(26.7)},bd=f(27.14,27.5),wg=f(27.36,27.76),wb=ring(T,27.76,3,5);A.br=A.bl=84*bd;A.wr=A.wl=-(78*wg+6*wb);
 const lift=tw(T,27.16,27.88,'io3'),go=E.in3(prog(T,28.94,29.42)),u=T-27.68,fl=tw(T,27.68,28.18),bob=Math.sin(u*2.6)*fl,pull=tw(T,28.68,28.98,'io2')*(1-go);
 const x=lerp(0,-6+16*Math.sin(u*1.7)*fl,lift)+go*150,y=lerp(SHEET.y,(960-1236)*MM,lift)+5*bob-14*pull+go*390,z=lerp(26,92,lift)+6*bob+go*1010,rz=lerp(0,-17+7*Math.sin(u*1.7+.6)*fl,lift)+go*-6,rx=lerp(0,38+5*Math.cos(u*2.1)*fl,lift)-16*pull+go*34,ry=lerp(0,13*Math.cos(u*1.7+.6)*fl-6,lift);
 q.S.emit(B,q.mat,{ang:A,M:M4.chain(M4.T(x,y,z),M4.rz(rz),M4.ry(ry),M4.rx(rx),M4.S(lerp(SHEET.s,.8,lift)),M4.T(0,-8*lift,0))})}
export function ending(T,B,q,X){
 if(T<25.9)slideGround(B,X,T,25.5,25.86,'oat','plum',0,6);else if(T<29.06)ground(B,X,'plum');else slideGround(B,X,T,29.08,29.42,'plum','cream',90,5);
 if(T<29.44)plane(T,B,q);
 if(T<29.2){const w={z:GZ+9,col:LIN.cream};setLine(B,q.a,T,{...w,out:27.14});setLine(B,q.b,T,{...w,out:27.16});setLine(B,q.c,T,{...w,out:28.97});
  const k=T>27.88?1+.075*Math.exp(-9*(T-27.88))*Math.sin((T-27.88)*26):1;for(const o of q.s){const x=T-(o.t-.07);if(x<0)continue;const h=96*land(T,o.t-.07),out=tw(T,28.98,29.14,'in2');if(out>=1)continue;const cx=585;setWord(B,o.g,cx+(o.x-cx)*k,o.y,{...o.opt,...w,s:k,hinge:h+out*92})}
  setLine(B,q.d,T,{...w,out:28.99})}
 if(T>29.3){const w={z:GZ+8,col:LIN.plum};setLine(B,q.e1,T,{...w,z:GZ+10});
  // same orange strip that said "the method" now says where to go
  if(T>30.04){const ang={};for(let i=1;i<=4;i++){const t=30.08+i*.036,op=tw(T,t,t+.13,'out3'),b=T>t+.13?10*Math.exp(-13*(T-t-.13))*Math.sin((T-t-.13)*34):0;ang['z'+i]=(i%2?1:-1)*(176*(1-op)+b*.8)}const i=tw(T,30.03,30.14,'out3'),p=T>33.8?1.6*ring(T,33.8,2.4,4):0;q.band.emit(B,q.bandM,{ang,M:M4.chain(M4.T(140*(1-i),(960-640)*MM,-57+44*(1-i)),M4.rz(-2.6+p*.5))})}
  setLine(B,q.e3,T,w);setLine(B,q.e4,T,w);
  const j=T-33.27;for(const o of q.e5){const h=o.t-.07>T?null:96*land(T,o.t-.07);if(h===null)continue;const up=o.opt.grp=='JOB'&&j>0?-20*Math.abs(Math.sin(j*11))*Math.exp(-4.2*j):0;setWord(B,o.g,o.x,o.y+up,{...o.opt,z:GZ+9-up*.4,col:LIN.mag,hinge:h})}
  setLine(B,q.e6,T,w);
  if(T>31.2){const i=tw(T,31.2,31.6,'out3');q.card.emit(B,q.cardM,{M:M4.chain(M4.T(0,(960-1288)*MM-275*(1-i),GZ+9),M4.rz(.8*(1-i))),d2:p=>[p[0],p[1],p[2]+.00016*p[0]*p[0]]})}
  if(T>32.0){const i=tw(T,32.05,33.05,'out3'),b=Math.sin(T*3.1),X0=lerp(-330,97,i)+2.4*Math.sin(T*1.9),Y=(960-1450)*MM+3.4*b,Z=-12;const wave=(x,y)=>[X0-22+x*.985,Y-2*Math.sin(x*.03+T*3)+y,Z+7*Math.sin(x*.052+T*6.4)*(.35+.65*Math.min(1,-x/120))+2];
   q.ban.emit(B,q.banM,{d2:p=>wave(p[0],p[1])});for(const s of[1,-1]){const a=[X0+8,Y+1.2*s,Z+4],c=wave(0,s*14.4);const n=.42;B.quad(q.line,[[a[0],a[1]-n,a[2]],[a[0],a[1]+n,a[2]],[c[0],c[1]+n,c[2]],[c[0],c[1]-n,c[2]]],undefined,[1,...LIN.plum])}
   q.S.emit(B,q.mat,{ang:dartAng(q.S,{body:84,wing:76+3*b}),M:M4.chain(M4.T(X0+30,Y+1,Z+6),M4.rz(-90+3*Math.cos(T*3.1)),M4.ry(-24+7*b),M4.S(.29),M4.T(0,-8,0))})}}
 return{cam:mainCam({d:CD*(1-.02*tw(T,25.9,28.8,'sm')*(1-tw(T,28.9,29.3)))}),light:mainLight(),grade:{vig:lerp(.18,.08,tw(T,29.0,29.36)),exp:1.08}}}
