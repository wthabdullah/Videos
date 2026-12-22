// The prop card, drawn in code. A fictional card: no issuing authority, emblem, or personal data.
export const W=1712,H=1080,K=2; // 85.6 x 54 mm at 20 units/mm
const G='#1F5A45',GD='#143B2E',P='#5D164D',M='#A7248D',O='#EE842A',C='#F6F1E9',INK='#1b1a3a';
export const canvas=()=>{const c=document.createElement('canvas');c.width=W*K;c.height=H*K;return c};
const rnd=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const cl=x=>Math.max(0,Math.min(1,x)),io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
function waves(g,w,h,col,a,step=11,ph=0){g.strokeStyle=col;g.globalAlpha=a;g.lineWidth=1;for(let i=-8;i<h/step+8;i++){g.beginPath();for(let x=0;x<=w;x+=6)g.lineTo(x,i*step+24*Math.sin(x/115+i*.09+ph)*Math.sin(x/410+i*.04)+7*Math.sin(x/36-i*.17));g.stroke()}g.globalAlpha=1}
export function rosette(g,cx,cy,R,col,a,n=12,lw=1){g.strokeStyle=col;g.globalAlpha=a;g.lineWidth=lw;for(let k=0;k<22;k++){g.beginPath();for(let t=0;t<=900;t++){const q=t/900*Math.PI*2,r=R*(.62+.27*Math.sin(n*q+k*.285)*Math.cos(k*.07)+.09*Math.sin(3*n*q));g.lineTo(cx+r*Math.cos(q),cy+r*Math.sin(q))}g.stroke()}g.globalAlpha=1}
function ur(g,s,x,y,px,col,al='right'){g.font=`700 ${px}px N`;g.direction='rtl';g.textAlign=al;g.textBaseline='alphabetic';g.fillStyle=col;g.fillText(s,x,y)}
function la(g,s,x,y,px,col,wt=700,al='left',sp=0,f='A'){g.font=`${wt} ${px}px ${f}`;g.direction='ltr';g.textAlign=al;g.letterSpacing=sp+'px';g.fillStyle=col;g.fillText(s,x,y);g.letterSpacing='0px'}
// writes right to left, nib-angled edge
export function write(g,s,x,y,px,col,p,al='right'){if(p<=0)return;g.save();if(p<1){g.font=`700 ${px}px N`;g.direction='rtl';const w=g.measureText(s).width+px*.7,r=(al=='center'?x+w/2:x+px*.3),e=r-w*p;g.beginPath();g.moveTo(r+60,y-px*2);g.lineTo(e+px*.35,y-px*2);g.lineTo(e-px*.2,y+px*1.4);g.lineTo(r+60,y+px*1.4);g.clip()}ur(g,s,x,y,px,col,al);g.restore()}
function paper(g,w,h,c1,c2,c3){const l=g.createLinearGradient(0,0,w,h);l.addColorStop(0,c1);l.addColorStop(.55,c2);l.addColorStop(1,c3);g.fillStyle=l;g.fillRect(0,0,w,h)}
function engraved(g,x,y,w,h){ // banknote-style portrait: line weight follows light on a simple bust. Nobody in particular.
 g.save();g.beginPath();g.roundRect(x,y,w,h,10);g.clip();const l=g.createLinearGradient(x,y,x,y+h);l.addColorStop(0,'#d5e2d3');l.addColorStop(1,'#eef0e2');g.fillStyle=l;g.fillRect(x,y,w,h);
 const ell=(u,v,cx,cy,rx,ry,rz)=>{const a=(u-cx)/rx,b=(v-cy)/ry,q=1-a*a-b*b;if(q<=0)return null;const z=Math.sqrt(q);let n=[a/rx,b/ry,z/rz],m=Math.hypot(...n);return[n[0]/m,n[1]/m,n[2]/m]};
 const L=[-.52,-.5,.69];g.fillStyle=G;
 for(let j=0;j<h/6.2;j++){const pts=[];for(let i=0;i<=w;i+=3){const u=i/w,yy=j*6.2,v=yy/h;let d=.13,off=0;
  const hair=ell(u,v,.5,.335,.232,.235,.2),face=ell(u,v,.5,.39,.178,.222,.2),neck=v>.5&&v<.74&&Math.abs(u-.5)<.088,body=ell(u,v,.5,1.1,.47,.43,.32);
  if(body){const t=body[0]*L[0]+body[1]*L[1]+body[2]*L[2];d=.86-.5*cl(t);off=-9*body[2]; const vv=Math.abs(u-.5)*1.5+.64; if(v<vv+.02&&v>vv-.012)d=.12}
  if(neck&&!(body&&v>.68+0*u)){d=.5+.32*cl((u-.44)*7);off=-3}
  if(hair){d=.9-.22*cl(hair[0]*L[0]+hair[1]*L[1]+hair[2]*L[2]);off=-7*hair[2]}
  if(face&&v>.30-.05*Math.cos((u-.47)*9)){const t=face[0]*L[0]+face[1]*L[1]+face[2]*L[2];d=.62-.5*cl(t);off=-12*face[2]}
  pts.push([x+i,y+yy+off+1.6*Math.sin(i/15+j*.5),d*5.2])}
  g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]-p[2]/2));pts.reverse().forEach(p=>g.lineTo(p[0],p[1]+p[2]/2));g.fill()}
 g.restore();g.strokeStyle=G;g.lineWidth=2;g.beginPath();g.roundRect(x,y,w,h,10);g.stroke()}
function chip(g,x,y){const w=196,h=158;g.save();const l=g.createLinearGradient(x,y,x+w,y+h);[[0,'#f0dba0'],[.35,'#cfa956'],[.6,'#ecd694'],[1,'#a98238']].forEach(a=>l.addColorStop(...a));g.fillStyle=l;g.beginPath();g.roundRect(x,y,w,h,24);g.fill();g.strokeStyle='#6f5420';g.lineWidth=2.6;g.stroke();
 g.beginPath();const a=x+62,b=x+134,m=y+h/2;g.roundRect(a,y+38,72,82,16);[y+53,y+105].forEach(q=>{g.moveTo(x,q);g.lineTo(a,q);g.moveTo(b,q);g.lineTo(x+w,q)});g.moveTo(x+98,y);g.lineTo(x+98,y+38);g.moveTo(x+98,y+120);g.lineTo(x+98,y+h);g.moveTo(x,m);g.lineTo(a,m);g.moveTo(b,m);g.lineTo(x+w,m);g.stroke();g.restore()}
const memo={};const base=(n,f)=>{if(!memo[n]){const c=canvas(),g=c.getContext('2d');g.scale(K,K);f(g);memo[n]=c}return memo[n]};
const start=(c,b)=>{const g=c.getContext('2d');g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.drawImage(b,0,0);g.scale(K,K);return g};
export function front(c,{name=1,active=0,cur=0}){const b=base('front',g=>{
  paper(g,W,H,'#cfe0cc','#ecefdd','#e4d6d6');waves(g,W,H,G,.3);waves(g,W,H,M,.12,17,2);rosette(g,1080,610,520,G,.17,14);
  const l=g.createLinearGradient(0,0,W,0);l.addColorStop(0,G);l.addColorStop(1,'#2c7358');g.fillStyle=l;g.fillRect(0,0,W,206);g.save();g.beginPath();g.rect(0,0,W,206);g.clip();rosette(g,820,100,330,'#cfe0cc',.25,16);g.restore();
  ur(g,'شناختی کارڈ',1622,122,82,'#f4f3e6');la(g,'IDENTITY CARD',90,126,50,'#f4f3e6',750,'left',3);
  engraved(g,90,290,400,500);chip(g,90,838);
  ur(g,'نام',1622,335,46,G);ur(g,'شخصیت',1622,668,46,G);
  g.strokeStyle=GD;g.lineWidth=2.5;[552,880].forEach(y=>{g.beginPath();g.moveTo(570,y);g.lineTo(1622,y);g.stroke()});
  la(g,'XXXXX-XXXXXXX-X',570,994,66,GD,400,'left',0,'Mo');});
 const g=start(c,b);write(g,'آپ کا نام',1520,480,142,INK,name);write(g,'فعال شہری',1440,812,142,M,active);if(cur){g.fillStyle=INK;g.fillRect(1420,742,7,118)}return c}
const portrait=g=>{g.translate(W,0);g.rotate(Math.PI/2)}; // art below is 1080 wide, 1712 tall
export function back(c,p){const b=base('back',g=>{portrait(g);paper(g,H,W,'#e9eedd','#f3f0e2','#d9e5d3');waves(g,H,W,G,.26);rosette(g,250,1240,620,G,.15,14);g.fillStyle='#26201f';g.fillRect(0,0,H,0);
  g.strokeStyle=GD;g.lineWidth=3;[640,1120,1600].forEach(y=>{g.beginPath();g.moveTo(90,y);g.lineTo(990,y);g.stroke()});});
 const g=start(c,b);portrait(g);
 write(g,'اصل شہری وہ ہے جو',990,150,64,G,p[6]);
 write(g,'حقوق',960,470,196,P,p[0]);write(g,'جانے',240,585,74,G,p[1]);
 write(g,'ذمہ داریاں',960,940,162,P,p[2]);write(g,'نبھائے',258,1068,74,G,p[3]);
 write(g,'کمیونٹی',935,1410,166,P,p[4]);write(g,'کے لیے آگے بڑھے',540,1554,60,G,p[5]);return c}
export function split(c){const b=base('split',g=>{portrait(g);const half=(bg,fg,big,small,hot,lines)=>{g.save();g.beginPath();g.rect(0,0,H,W/2);g.clip();g.fillStyle=bg;g.fillRect(0,0,H,W/2);waves(g,H,W/2,lines,.2,13);ur(g,big,965,395,240,hot);ur(g,small,980,715,86,fg);g.restore()};
  half(P,C,'ملک','آپ کے لیے کیا کرتا ہے',C,C);g.translate(H,W);g.rotate(Math.PI);half('#eef0e0',P,'آپ','ملک کے لیے کیا کر سکتے ہیں',M,G)});start(c,b);return c}
export function plum(c,{top=0,stamp=0}){const b=base('plum',g=>{portrait(g);g.fillStyle=P;g.fillRect(0,0,H,W);waves(g,H,W,C,.13,13);rosette(g,540,1010,640,C,.09,16)});
 const g=start(c,b);portrait(g);write(g,'وہ بھی بالکل',990,330,138,C,top);
 if(stamp){g.save();g.translate(540,1010);g.rotate(-.1);g.scale(stamp,stamp);g.globalAlpha=cl(1-(stamp-1)*.9);g.drawImage(stampArt(),-470,-430,940,860);g.restore()}return c}
function stampArt(){if(memo.st)return memo.st; // solid block, word cut out of it, centred on the word's real ink edges
 const c=document.createElement('canvas');c.width=1880;c.height=1720;const g=c.getContext('2d');g.scale(2,2);
 const bw=850,bh=600,x=45,y=130,px0=300;g.font=`700 ${px0}px N`;g.direction='rtl';g.textAlign='right';const m=g.measureText('مفت'),iw=m.actualBoundingBoxLeft+m.actualBoundingBoxRight,ih=m.actualBoundingBoxAscent+m.actualBoundingBoxDescent;
 const k=Math.min((bw-140)/iw,(bh-130)/ih),px=px0*k;g.fillStyle=O;g.beginPath();g.roundRect(x,y,bw,bh,16);g.fill();
 g.globalCompositeOperation='destination-out';g.lineWidth=7;g.strokeStyle='#000';g.beginPath();g.roundRect(x+24,y+24,bw-48,bh-48,6);g.stroke();
 ur(g,'مفت',x+bw/2+(m.actualBoundingBoxLeft-m.actualBoundingBoxRight)/2*k,y+bh/2+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2*k,px,'#000');
 const r=rnd(7);for(let i=0;i<900;i++){g.globalAlpha=.2+.6*r();g.beginPath();g.ellipse(r()*940,r()*860,.5+r()*r()*2.6,.5+r()*1.4,r()*3,0,7);g.fill()}return memo.st=c}
export function rough(){const c=document.createElement('canvas');c.width=2048;c.height=1292;const g=c.getContext('2d'),r=rnd(3);g.fillStyle='rgb(105,105,105)';g.fillRect(0,0,2048,1292);
 for(let i=0;i<26;i++){const x=r()*2048,y=r()*1292,R=90+r()*260,q=g.createRadialGradient(x,y,0,x,y,R),v=r()>.5?170:60;q.addColorStop(0,`rgba(${v},${v},${v},.3)`);q.addColorStop(1,`rgba(${v},${v},${v},0)`);g.fillStyle=q;g.fillRect(0,0,2048,1292)}
 for(let i=0;i<420;i++){const x=r()*2048,y=r()*1292,a=r()*6.3,l=20+r()*r()*420,b=(r()-.5)*40;g.strokeStyle=`rgba(230,230,230,${.12+r()*.5})`;g.lineWidth=.5+r();g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+Math.cos(a)*l/2+b,y+Math.sin(a)*l/2+b,x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}return c}
export function rainbow(){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),q=g.createConicGradient(0,256,256);['#f7b0d6','#ffe39a','#a9f0c0','#9bd3ff','#d3b2ff','#f7b0d6','#ffe39a','#a9f0c0','#9bd3ff','#d3b2ff','#f7b0d6'].forEach((k,i)=>q.addColorStop(i/10,k));g.fillStyle=q;g.fillRect(0,0,512,512);return c}
export function foil(){const c=document.createElement('canvas');c.width=c.height=700;const g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,700,700);rosette(g,350,350,330,'#fff',.85,12,1.8);return c}
