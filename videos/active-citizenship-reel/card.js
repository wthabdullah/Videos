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
// A security-print portrait of nobody: an invented face modelled as light on a height field, printed as fine green lines.
function lum(u,v){const G2=(x,y,sx,sy)=>Math.exp(-((u-x)**2)/(2*sx*sx)-((v-y)**2)/(2*sy*sy)),S=(e0,e1,x)=>{x=cl((x-e0)/(e1-e0));return x*x*(3-2*x)};
 const bg=.93-.12*S(.2,1,v)-.05*Math.abs(u-.5);let L=bg;
 const sh=.7+.95*Math.pow(Math.abs(u-.5),1.75)+.03*S(.1,.02,Math.abs(u-.5)),body=S(sh-.006,sh+.006,v);
 const neckw=.092+.05*S(.63,.72,v),neck=S(neckw+.006,neckw-.006,Math.abs(u-.5))*S(.5,.53,v);
 L=L*(1-neck)+neck*(.56-.2*S(.42,.6,u)-.26*G2(.5,.615,.12,.035));
 L=L*(1-body)+body*(.3+.13*S(.75,.2,u)-.1*G2(.5,.73,.12,.04)); 
 const col=Math.abs(Math.abs(u-.5)-(.095-.5*(v-.67)));if(v>.67&&v<.86)L-=.18*S(.014,.003,col)*body;if(v>.74&&Math.abs(u-.5)<.012+.0*v)L+=.12*body;
 const ear=Math.max(G2(.322,.425,.014,.032),G2(.678,.425,.014,.032));if(ear>.4)L=.5;
 const jaw=.17-.03*S(.44,.6,v),fy=(v-.4)/(v<.4?.2:.228),inF=S(1.03,.985,Math.pow(Math.pow(Math.abs(u-.5)/jaw,2.25)+Math.pow(Math.abs(fy),2.25),1/2.25));
 let F=.76-.34*S(.5,.67,u)-.1*S(.42,.33,u)+.07*G2(.46,.29,.07,.04);
 F-=.27*(G2(.432,.383,.028,.0075)+G2(.568,.383,.028,.0075));            // brows
 F-=.17*(G2(.432,.413,.036,.017)+G2(.568,.413,.036,.017));F-=.3*(G2(.432,.418,.019,.0065)+G2(.568,.418,.019,.0065)); // eyes
 F+=.1*G2(.488,.46,.01,.045);F-=.12*G2(.522,.46,.012,.045);F-=.2*G2(.5,.502,.026,.008);  // nose
 F-=.24*G2(.5,.549,.036,.0055);F-=.09*G2(.5,.562,.03,.01);F-=.08*G2(.5,.587,.03,.008);   // mouth, chin
 F-=.1*(G2(.35,.52,.03,.06)+G2(.65,.52,.03,.06));F+=.06*(G2(.43,.475,.03,.025)+G2(.56,.475,.03,.025));
 L=L*(1-inF)+inF*F;
 const hy=.262+.05*Math.pow(Math.abs(u-.47)/.17,2.4),hair=S(1.02,.98,Math.hypot((u-.5)/.19,(v-.335)/.178))*Math.max(S(hy+.008,hy-.008,v),S(.146,.158,Math.abs(u-.5))*S(.43,.4,v));
 L=L*(1-hair)+hair*(.15+.2*G2(.42,.2,.06,.025)+.05*Math.sin(u*150+v*40));return cl(L)}
function engraved(g,x,y,w,h){g.save();g.beginPath();g.roundRect(x,y,w,h,8);g.clip();const l=g.createLinearGradient(x,y,x,y+h);l.addColorStop(0,'#dbe7e6');l.addColorStop(1,'#eef0e6');g.fillStyle=l;g.fillRect(x,y,w,h);
 // soft photographic tone under the line work
 const c=document.createElement('canvas');c.width=200;c.height=250;const q=c.getContext('2d'),d=q.createImageData(200,250);for(let j=0;j<250;j++)for(let i=0;i<200;i++){const L=lum(i/200,j/250),k=(j*200+i)*4;d.data[k]=34;d.data[k+1]=62;d.data[k+2]=56;d.data[k+3]=255*cl(1.02-L)*.72}q.putImageData(d,0,0);g.imageSmoothingQuality='high';g.drawImage(c,x,y,w,h);
 g.fillStyle='#173f33';const st=3.7;for(let j=0;j<h/st+2;j++){const top=[],bot=[];for(let i=0;i<=w;i+=2){const Y=j*st+1.2*Math.sin(i/24+j*.22),D=Math.pow(1-lum(i/w,cl(Y/h)),1.15)*st*.92;top.push([x+i,y+Y-D/2]);bot.push([x+i,y+Y+D/2])}g.beginPath();top.forEach(p=>g.lineTo(...p));bot.reverse().forEach(p=>g.lineTo(...p));g.fill()}
 g.restore();g.strokeStyle='rgba(23,63,51,.55)';g.lineWidth=1.6;g.beginPath();g.roundRect(x,y,w,h,8);g.stroke()}
function chip(g,x,y){const w=196,h=158;g.save();const l=g.createLinearGradient(x,y,x+w,y+h);[[0,'#f0dba0'],[.35,'#cfa956'],[.6,'#ecd694'],[1,'#a98238']].forEach(a=>l.addColorStop(...a));g.fillStyle=l;g.beginPath();g.roundRect(x,y,w,h,24);g.fill();g.strokeStyle='#6f5420';g.lineWidth=2.6;g.stroke();
 g.beginPath();const a=x+62,b=x+134,m=y+h/2;g.roundRect(a,y+38,72,82,16);[y+53,y+105].forEach(q=>{g.moveTo(x,q);g.lineTo(a,q);g.moveTo(b,q);g.lineTo(x+w,q)});g.moveTo(x+98,y);g.lineTo(x+98,y+38);g.moveTo(x+98,y+120);g.lineTo(x+98,y+h);g.moveTo(x,m);g.lineTo(a,m);g.moveTo(b,m);g.lineTo(x+w,m);g.stroke();g.restore()}
const memo={};const base=(n,f)=>{if(!memo[n]){const c=canvas(),g=c.getContext('2d');g.scale(K,K);f(g);memo[n]=c}return memo[n]};
const start=(c,b)=>{const g=c.getContext('2d');g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.drawImage(b,0,0);g.scale(K,K);return g};
// English front. Values that matter are typed on; every other value is X'd out.
export const NAME='Your Name',ACT='Active Citizen';
export function front(c,{name=0,active=0,cur=0}){const b=base('front',g=>{
  paper(g,W,H,'#cbdfd0','#eaeede','#e6d3d6');waves(g,W,H,G,.34,9);waves(g,W,H,M,.15,14,2);waves(g,W,H,'#2b6f8a',.12,21,4);rosette(g,1150,600,470,G,.2,18);rosette(g,1150,600,250,M,.16,10);
  const l=g.createLinearGradient(0,0,0,235);l.addColorStop(0,'rgba(24,82,62,.62)');l.addColorStop(.75,'rgba(24,82,62,.2)');l.addColorStop(1,'rgba(24,82,62,0)');g.fillStyle=l;g.fillRect(0,0,W,235);
  la(g,'IDENTITY CARD',84,132,82,GD,800,'left',3);g.fillStyle=GD;g.fillRect(84,168,W-168,3.5);
  engraved(g,84,214,384,480);chip(g,84,752);
  // small second portrait, printed faint, as on most issued cards
  g.save();g.globalAlpha=.34;const c2=document.createElement('canvas');c2.width=W;c2.height=H;engraved(c2.getContext('2d'),0,0,384,480);g.beginPath();g.ellipse(1520,350,92,118,0,0,7);g.clip();g.drawImage(c2,0,0,384,480,1420,226,200,250);g.restore();
  const F=(s,x,y)=>la(g,s,x,y,30,'#2c6a53',600,'left',.4),V=(s,x,y,p=44)=>la(g,s,x,y,p,'#23272b',600,'left',.5);
  F('Name',540,250);F('Identity',540,452);g.strokeStyle='rgba(20,59,46,.55)';g.lineWidth=2;[388,590].forEach(y=>{g.beginPath();g.moveTo(540,y);g.lineTo(y==388?1380:1628,y);g.stroke()});
  F('Identity Number',540,672);V('XXXXX-XXXXXXX-X',540,728,50);F('Date of Birth',1190,672);V('XX.XX.XXXX',1190,728,50);
  F('Date of Issue',540,812);V('XX.XX.XXXX',540,868,50);F('Date of Expiry',1190,812);V('XX.XX.XXXX',1190,868,50);
  g.strokeStyle='#232a55';g.lineCap='round';g.lineJoin='round';g.lineWidth=5;g.beginPath();g.moveTo(1190,985);g.bezierCurveTo(1225,900,1262,905,1236,975);g.bezierCurveTo(1222,1015,1262,985,1283,952);g.bezierCurveTo(1290,1000,1312,985,1326,955);g.bezierCurveTo(1330,1002,1360,975,1372,950);g.bezierCurveTo(1395,1000,1420,930,1500,938);g.stroke();g.lineWidth=3;g.beginPath();g.moveTo(1205,1006);g.quadraticCurveTo(1340,985,1470,992);g.stroke();
  F("Holder's Signature",1190,1040);
 });
 const g=start(c,b),n=NAME.slice(0,name),k=ACT.slice(0,active);la(g,n,540,366,112,'#1c2024',700,'left',0);la(g,k,540,568,112,M,800,'left',-1);
 if(cur){g.fillStyle='#1c2024';g.fillRect(544,474,8,100)}return c}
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
