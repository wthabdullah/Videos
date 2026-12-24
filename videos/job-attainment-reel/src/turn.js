// 3.1 - 10.4 s: the last CV opens; the skills are fine, the folding is not; clean fold lines; the sheet becomes a tag that says VSO.
import {M4,lerp,cl,tw,prog,E,hex,C,ring,keys,spring} from './m.js';
import {dartAng,urLine,enLine,setLine,setWord,LIN,at,MM,CD,pop,land,dart} from './props.js';
import {Sheet,rect} from './fold.js';import {HC,LAST,flyIn} from './hook.js';import {cv,en,ur,fitEn,wUr,setUr,block} from './type.js';
import {ground,slideGround,mainCam,mainLight,GZ} from './stage.js';
import {mixLine} from './type.js';
const K=6,FOG=hex('#5a1549');
// fold lines printed into a data texture: R worn creases of the bad plane, G clean dashed guides, B drawing order, A unused
function overlay(R,S){const w=210*4,h=297*4,mk=()=>{const c=cv(w,h),g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,w,h);g.scale(4,4);g.translate(105,148.5);g.scale(1,-1);g.lineCap='round';g.strokeStyle='#fff';return[c,g]};
 const[a,ga]=mk();for(const q of S.hinge){const i=S.f[q.i].ops,j=S.f[q.j].ops,p=q.pts;const nose=(p[0][1]+p[p.length-1][1])/2>76&&Math.hypot(p[0][0]-p[p.length-1][0],p[0][1]-p[p.length-1][1])<60;ga.globalAlpha=nose?.75:1;ga.lineWidth=nose?.7:1.25;ga.beginPath();ga.moveTo(...p[0]);ga.lineTo(...p[p.length-1]);ga.stroke()}
 const[b,gb]=mk(),[c,gc]=mk();const lines=[[[0,148.5],[105,43.5],0,.3],[[0,148.5],[-105,43.5],0,.3],[[0,148.5],[105,-105],.25,.62],[[0,148.5],[-105,-105],.25,.62],[[0,148.5],[0,-148.5],.5,.95]];
 gb.lineCap='butt';gb.lineWidth=1.7;for(const[p,q]of lines){const L=Math.hypot(q[0]-p[0],q[1]-p[1]);gb.setLineDash([7,4.2]);gb.lineDashOffset=0;gb.beginPath();gb.moveTo(...p);gb.lineTo(...q);gb.stroke()}
 gc.lineWidth=6;gc.lineCap='butt';for(const[p,q,o0,o1]of lines){for(let i=0;i<60;i++){const u=i/60,v=(i+1.4)/60,o=Math.round(255*(o0+(o1-o0)*u));gc.strokeStyle=`rgb(${o},${o},${o})`;gc.beginPath();gc.moveTo(lerp(p[0],q[0],u),lerp(p[1],q[1],u));gc.lineTo(lerp(p[0],q[0],v),lerp(p[1],q[1],v));gc.stroke()}}
 const A=a.getContext('2d').getImageData(0,0,w,h).data,Bd=b.getContext('2d').getImageData(0,0,w,h).data,Cd=c.getContext('2d').getImageData(0,0,w,h).data,o=new Uint8Array(w*h*4);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const s=(y*w+x)*4,d=s;o[d]=A[s];o[d+1]=Bd[s];o[d+2]=Cd[s];o[d+3]=0}return R.tex({data:o,width:w,height:h},'data')}
// luggage-tag side of the sheet, seen from behind
function tagArt(){const c=cv(210*K,297*K),g=c.getContext('2d');g.scale(K,K);g.fillStyle=C.mag;g.fillRect(0,0,210,297);g.strokeStyle='#F6F1E9';g.lineWidth=2.2;g.beginPath();g.arc(105,30,8.4,0,7);g.stroke();g.fillStyle=C.plum;g.beginPath();g.arc(105,30,6.2,0,7);g.fill();return c}
export function makeTurn(R,X,H,img){const S=H.D[LAST.sd],q={S};
 q.mat={type:'SHEET',F:X.paper.F,B:X.paper.B,O:overlay(R,S),trans:.22,rough:.24,ov:[0,0,0,0],c1:hex(C.ora),c2:hex(C.ora)};
 q.a1=mixLine(R,[{u:'شاید مسئلہ آپ کی',px:100,t:[3.44,3.78,3.97,4.13]}],985,392);
 q.a2=mixLine(R,[{e:'SKILLS',px:fitEn('SKILLS',500,{st:112}),t:4.22,step:.03},{u:'کا نہیں',px:104,t:[4.52,4.62]}],985,624);
 // orange band with the answer printed on it
 const bw=470,bh=122;{const c=cv(bw*5,bh*5),g=c.getContext('2d');g.scale(5,5);g.fillStyle=C.ora;g.fillRect(0,0,bw,bh);const p=57,L=mixLine(R,[{u:'طر|یقے کا ہے',px:p*5}],0,0,{max:1e9,gap:.27});setUr(g,p);g.textAlign='right';g.fillStyle=C.plum;for(const i of L)g.fillText(i.g.s,bw/2+(L.w/2+i.x)/5,81);block(g,'طریقے کا ہے',bw/2-L.w/10,22,L.w/5,90);q.bandM={type:'SHEET',F:R.tex(c),B:R.solid('#C9661A'),trans:.1,rough:.2}}
 q.band=new Sheet(rect(bw,bh));for(let i=4;i>=1;i--)q.band.crease('z'+i,[bw/2-i*bw/5,0],[0,1],[-bw,0],{h:.0,flat:false});q.band.build();
 // ticks for the four skill boxes
 const tk=cv(120,120),tg=tk.getContext('2d');tg.fillStyle='#000';tg.fillRect(0,0,120,120);tg.strokeStyle='#fff';tg.lineCap='round';tg.lineJoin='round';tg.lineWidth=17;tg.beginPath();tg.moveTo(18,64);tg.quadraticCurveTo(34,78,46,98);tg.quadraticCurveTo(66,48,106,14);tg.stroke();
 q.tick={F:R.tex(tk,'mask'),x0:-60,x1:60,y0:-60,y1:60,s:'tick',px:60,cv:tk};
 // scene C
 q.b1=mixLine(R,[{u:'آپ کو چا|ہیے',px:98,t:[6.33,6.5,6.64]}],985,376);
 const W=850,p1=fitEn('PROPER',W,{st:125}),p2=fitEn('GUIDANCE',W,{st:112});q.b2=[...enLine(R,'PROPER',540,572,p1,7.27,.035,{st:125,al:'center'}).map(w=>({...w,opt:{grp:'PR'}})),...enLine(R,'GUIDANCE',540,572+30+p2*.7,p2,7.58,.03,{st:112,al:'center'}).map(w=>({...w,opt:{grp:'GU'}}))];
 q.good=dart({dir:1});q.tagM={type:'SHEET',F:X.paper.F,B:R.tex((()=>{const c=tagArt(),d=cv(c.width,c.height),g=d.getContext('2d');g.translate(d.width,0);g.scale(-1,1);g.drawImage(c,0,0);return d})()),O:q.mat.O,trans:.16,rough:.24,ov:[0,0,0,0],c1:hex(C.ora),c2:hex(C.ora)};
 // VSO card
 {const w=232,h=132,c=cv(w*8,h*8),g=c.getContext('2d');g.scale(8,8);g.fillStyle='#fff';g.fillRect(0,0,w,h);const k=196/img.vso.width;g.drawImage(img.vso,(w-196)/2,(h-img.vso.height*k)/2,196,img.vso.height*k);q.cardM={type:'SHEET',F:R.tex(c),B:R.solid('#EFE8DC'),trans:.08,rough:.12,tone:.05};q.card=new Sheet(rect(w,h),{cell:16}).build()}
 q.c1=mixLine(R,[{u:'جس کا حل',px:140,t:[8.46,8.63,8.78]}],900,446);q.c2=mixLine(R,[{u:'کے پاس ہے',px:126,t:[9.83,9.95,10.16]}],880,1476);
 return q}
// a ground sheet rides 8.8 mm high while it slides in: words that stand up on it ride with it
const ride=(T,a,b)=>{const k=tw(T,a,b,'io3');return k>0&&k<1?8.8*cl((1-k)*8):0};
// the four skills are ticked once and stay ticked: only the folding was wrong
const ticks=(B,q,sheet,T)=>[[15,241],[15,254],[112,241],[112,254]].forEach(([x,y],i)=>{const t=4.28+i*.085;if(T<t)return;const s=5.4*(1+.9*Math.exp(-22*(T-t))*Math.cos((T-t)*30));B.quad(q.tick.mat||(q.tick.mat={type:'MASK',F:q.tick.F,ov:[.01,-.01,-.2,0],rough:.1,fade:true}),sheet.patch(x+3.6-105,148.5-(y-3.4),s,s,1.6),undefined,[1,...LIN.mag])});
// the opened CV with its bad creases. returns world matrix so things can ride on it
export function turn(T,B,q,X){const S=q.S,rb=T-LAST.h-.105,rest=tw(T,3.36,3.86,'io3'),o1=tw(T,3.36,3.62,'io3'),o2=tw(T,3.5,3.8,'io3'),lens=tw(T,3.36,3.84,'io3'),d=lerp(HC,CD,lens),fov=2*Math.atan(325/d)*180/Math.PI;
 // ground: the far wall closes in behind the sheet
 const wz=lerp(-2700,GZ,E.out3(lens)),ps=3/(d-wz);
 const hit=T-5.24,slam=hit>0?Math.exp(-7*hit):0;
 if(T<6.36){X.wall.ps=[ps,0];if(T<5.99||1)B.quad(X.wall,[[-4200,-4200,wz],[4200,-4200,wz],[4200,4200,wz],[-4200,4200,wz]])}
 if(T>=5.98)slideGround(B,X,T,5.98,6.36,T<6.36?'none':'oat','oat',200,7); // light ground: the back of the CV is magenta, and the first clean fold has to stand out
 // sheet pose
 const iron=tw(T,6.2,6.78,'io3'),tag=tw(T,6.1,6.6,'io3');
 const lean=tw(T,4.1,4.45,'io3')*(1-tw(T,5.1,5.24,'in2')),bad=1+.9*tw(T,5.22,5.32,'out3')*(1-iron),fl=1-iron,wob=ring(T,5.24,6,6);
 const A=dartAng(S,{c:1-o2*(1-.052*bad*fl),c2:1-o2*(1-.04*bad*fl),s:1-o1*(1-.062*bad*fl),s2:1-o1*(1-.05*bad*fl),body:lerp(3.5,7*bad*fl,o1)+9*Math.exp(-15*rb)*Math.abs(Math.sin(rb*32)),wing:lerp(2.5,-6*bad*fl,o1)+12*Math.exp(-12*rb)*Math.abs(Math.sin(rb*28)),k:26.4*(1-tw(T,3.36,3.58,'io3'))});
 const amp=(2.1+1.1*(bad-1))*fl*tw(T,3.36,3.6),h2=(x,y)=>{const v=Math.sin(Math.round(x*4)*12.9898+Math.round(y*4)*78.233)*43758.5453;return v-Math.floor(v)-.5},d0=amp>.01?(x,y,f)=>{const yf=f.rest[1]*x+f.rest[3]*y+f.rest[5],w=cl((yf-70)/16);return[x,y,w?amp*2*h2(x,y)*w:0]}:null;
 const sc=lerp(.92,.88,tag),y=lerp(lerp(22.89,22.7,rest),73.8*.88-59,tag),M=M4.chain(M4.T(9.71*(1-rest),y+lean*2-3*wob,lean*52+4*wob-2*(1-rest)),M4.rz(LAST.roll*(1-tw(T,3.4,3.85))+1.6*wob),M4.rx(-10*lean+2.5*wob+3.85*Math.exp(-16*rb)*Math.abs(Math.sin(rb*34))),M4.S(sc),M4.T(0,-73.8,0));
 const cr=tw(T,5.2,5.36,'out3')*(1-iron);q.mat.ov=[cr*.95,.0,tw(T,6.84,7.56,'lin')*1.02,0];
 if(T<6.82)S.emit(B,q.mat,{ang:A,M,d0,flat:!!d0});else{const f1=tw(T,7.6,7.82,'io3'),f2=tw(T,7.76,7.98,'io3'),sp=t=>T>t?7*Math.exp(-12*(T-t))*Math.abs(Math.sin((T-t)*26)):0;q.good.emit(B,q.mat,{ang:{cr:177*f1-sp(7.82),cl:176*f2-sp(7.98)},M})}
 ticks(B,q,T<6.82?S:q.good,T);
 // words
 const wl={z:GZ+8,col:LIN.cream};if(T<6.3){setLine(B,q.a1,T,{...wl,out:5.0});setLine(B,q.a2,T,{...wl,out:5.04})}
 // the orange band opens right to left, like a strip that was folded up
 if(T>5.05&&T<6.2){const N=5,ang={};for(let i=1;i<=4;i++){const t=5.1+i*.036,op=tw(T,t,t+.13,'out3'),b=T>t+.13?10*Math.exp(-13*(T-t-.13))*Math.sin((T-t-.13)*34):0,cls=tw(T,5.9+(4-i)*.03,6.02+(4-i)*.03,'in2');ang['z'+i]=(i%2?1:-1)*(176*(1-op)+b*.8+176*cls)}
  const inx=tw(T,5.05,5.16,'out3'),outx=tw(T,6.0,6.16,'in2');q.band.emit(B,q.bandM,{ang,M:M4.chain(M4.T(140*(1-inx)+300*outx,-14+60*outx,46+30*(1-inx)),M4.rz(-5.2))})}
 if(T>6.2){const wd={...wl,col:LIN.plum};setLine(B,q.b1,T,{...wd,z:wl.z+ride(T,5.98,6.36),clr:8,out:8.19});setLine(B,q.b2,T,{...wd,out:8.2})}
 const L=lens;return{cam:{...mainCam(),eye:[0,0,d*(1-.012*tw(T,3.9,5.2,'sm'))],fov,sx:slam*.009*Math.sin(hit*70),sy:-slam*.012*Math.cos(hit*62)},
  light:mainLight({key:[lerp(-.34,-.46,L),lerp(-.1,.62,L),lerp(.94,.86,L)],soft:lerp(.13,.105,L),at:[0,lerp(-90,-20,L),lerp(-260,-20,L)],ext:[lerp(520,430,L),lerp(640,560,L)],kI:lerp(.6,.7,L),sI:lerp(.27,.29,L),fI:lerp(.2,.08,L),dim:lerp(.42,.76,L),spot:[lerp(-160,-40,L),lerp(120,110,L),lerp(1750,560,L)],fog:[.5*(1-L),1500],fogC:FOG}),grade:{vig:.24,exp:1.05,glass:[.016*(1-L),T*.004]}}}

// 8.2 - 10.7 s: the sheet turns over and is a tag; the answer is slapped on it
export function vso(T,B,q,X){slideGround(B,X,T,8.24,8.62,'oat','plum',-90,-6); // from the top, so the first word stands up on plum
 const fl=tw(T,8.26,8.66,'io3'),ov=T>8.66?9*Math.exp(-7*(T-8.66))*Math.sin((T-8.66)*22):0,hit=T-9.40833,bump=hit>0?Math.exp(-9*hit)*Math.cos(hit*30):0,sway=Math.sin((T-8.3)*2.1)*1.6*tw(T,8.7,9.3),sc=lerp(.88,.84,fl);
 const M0=M4.chain(M4.T(0,lerp(73.8*.88-59-73.8*.88,24,fl),lerp(0,8,fl)-22*Math.max(0,bump)+70*Math.sin(Math.PI*fl)),M4.rz(sway*.6),M4.ry(180*fl+ov),M4.rx(bump*-5));
 q.tagM.ov[2]=1.02;q.good.emit(B,q.tagM,{ang:{cr:177,cl:176},M:M4.mul(M0,M4.S(sc))});if(T<8.6)ticks(B,q,q.good,T);
 // the card swings in from the lower right, hangs over the tag for a moment and is slapped down
 if(hit>-.3){const k=prog(T,9.11,9.40833),a=1-E.out2(k);const M=M4.chain(M4.T(345*a,14-300*a,lerp(250,20,E.in3(k))-20*Math.max(0,bump)*(hit>0)),M4.rz(-3.4-26*a+sway*.4),M4.rx(14*(1-k**3)),M4.ry(-10*a));q.card.emit(B,q.cardM,{M,d2:p=>[p[0],p[1],p[2]+.0011*p[0]*p[0]*(.25+(hit>0?.8*Math.exp(-9*hit)*Math.cos(hit*34):.6))]})}
 if(T<8.4){setLine(B,q.b1,T,{z:GZ+8,col:LIN.plum,out:8.19});setLine(B,q.b2,T,{z:GZ+8,col:LIN.plum,out:8.2})}
 setLine(B,q.c1,T,{z:GZ+8+ride(T,8.24,8.62),clr:8,col:LIN.cream});setLine(B,q.c2,T,{z:GZ+8,col:LIN.cream});
 const sl=hit>0?Math.exp(-11*hit):0;return{cam:{...mainCam({d:CD*(.988-.014*tw(T,9.2,10.4,'sm'))}),sx:sl*.006*Math.sin(hit*60),sy:-sl*.009*Math.cos(hit*55)},light:mainLight(),grade:{vig:.13,exp:1.1}}}
