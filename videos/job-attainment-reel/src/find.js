// 10.4 - 14.1 s: the course name, then the word that was in the paper all along.
import {M4,lerp,cl,tw,prog,E,hex,C,rnd,keys} from './m.js';
import {urLine,enLine,setLine,LIN,at,MM,CD} from './props.js';
import {Sheet,rect} from './fold.js';import {cv,en,fitEn,wEn,mixLine} from './type.js';
import {ground,mainCam,mainLight,GZ} from './stage.js';
const tri=(x,p)=>{const u=((x/p)%2+2)%2;return Math.abs(u-1)};
// a page that was folded into a grid and opened again
export const poster=(B,X,k,o={})=>X.page.emit(B,X['pg_'+k],{flat:true,M:M4.chain(M4.T(o.x||0,o.y||0,GZ),M4.rz(o.rot||0)),d2:p=>[p[0],p[1],p[2]+(o.amp??5.5)*(tri(p[0]+46,92)+tri(p[1]+46,92)*.8)]});
// turned shape: profile = [[along,radius,[r,g,b]],...]
export function lathe(B,mat,M,prof,n=18){for(let i=0;i<prof.length-1;i++){const[a,r,c]=prof[i],[b,s,c2]=prof[i+1];if(a==b&&r==s)continue;const nz=(r-s),nl=Math.hypot(b-a,nz)||1;for(let j=0;j<n;j++){const u=j/n*6.28319,v=(j+1)/n*6.28319,P=(z,q,w)=>M4.pt(M,[q*Math.cos(w),q*Math.sin(w),z]),N=w=>M4.dir(M,[Math.cos(w)*(b-a)/nl,Math.sin(w)*(b-a)/nl,nz/nl]),L=B.list(mat),A=P(a,r,u),D=P(b,s,u),F=P(b,s,v),G=P(a,r,v),x=[1,...c];L.v(A,N(u),[0,0],x);L.v(G,N(v),[0,0],x);L.v(F,N(v),[0,0],x);L.v(A,N(u),[0,0],x);L.v(F,N(v),[0,0],x);L.v(D,N(u),[0,0],x)}}}
const RW=330,RH=112,PASS=11,SL=.34;                                   // rubbing area in mm, number of strokes, slant
export function makeFind(R,X){const q={};
 const pj=fitEn('JOB',850,{st:125}),pa=fitEn('ATTAINMENT',850,{st:62});q.capJ=pj*.7;
 q.t0=mixLine(R,[{u:'ہمارے',px:118,t:10.86}],985,520);
 q.j=enLine(R,'JOB',540,560+pj*.7+40,pj,11.16,.05,{st:125,al:'center'}).map(w=>({...w,opt:{grp:'JOB'}}));const yb=600+pj*.7+44+pa*.7;
 q.a=enLine(R,'ATTAINMENT',540,yb,pa,11.37,.032,{st:62,al:'center'}).map(w=>({...w,opt:{grp:'ATT'}}));
 q.t1=mixLine(R,[{u:'کے کورس میں',px:118,t:[11.73,11.84,12.02]}],985,yb+246);
 // the rubbing: R letters, G softened height, B wax grain, A moment each point is reached
 const k=4.2,w=Math.round(RW*k),h=Math.round(RH*k),c=cv(w,h),g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,w,h);const px=fitEn('STRENGTHS',(RW-40)*k,{st:62}),m=wEn('STRENGTHS',px,900,62);en(g,'STRENGTHS',w/2,h/2+m.a/2,px,'#fff',900,62,'center');q.cap=m.a/k;
 const c2=cv(w,h),g2=c2.getContext('2d');g2.filter='blur(5px)';g2.drawImage(c,0,0);const A=g.getImageData(0,0,w,h).data,Bl=g2.getImageData(0,0,w,h).data,o=new Uint8Array(w*h*4),r=rnd(5);
 const n1=new Float32Array(w*h);for(let i=0;i<w*h;i++)n1[i]=r();const sm=(x,y)=>n1[((y+h*4)%h)*w+((x+w*4)%w)];
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,u=x/k,v=1-y/h,X0=u-SL*(v-.5)*RH,f=(X0-8+3.5*Math.sin(v*9+u*.05))/((RW-16)/PASS),p=Math.floor(f),along=p%2?1-v:v;let gr=0;for(let j=-3;j<=3;j++)gr+=sm(x+Math.round(j*SL),y+j);gr=gr/7*.55+sm(x,y)*.22+(sm(x>>1,y>>1)+sm((x>>2)+31,(y>>2)+17))*.115;
  const cx=f-p,st1=Math.sin((u-SL*(v-.5)*RH)*2.3+Math.sin(u*.7)*2)*.5+Math.sin((u-SL*(v-.5)*RH)*5.1+1)*.35,ed=Math.min(v*RH+4*Math.sin(p*2.1),(1-v)*RH+4*Math.sin(p*1.3+1)),edge=ed<11?(11-ed)/11*.7:0;gr+=(.13*Math.sin(Math.PI*cl(cx))-.05)+st1*.055;o[i]=A[i];o[i+1]=Bl[i];o[i+2]=cl((gr-.5)*2.3+.5-edge)*255;o[i+3]=p<0||p>=PASS?255:Math.round(cl((p+along)/PASS,0,.985)*250)}
 q.rub={type:'CUSTOM',cast:false,F:R.tex({data:o,width:w,height:h},'data'),tF:hex('#F7F0E3'),c1:hex(C.mag),rough:.26,tone:.09,ps:[RW*.0026,RH*.0026],trans:0,ov:[0,0,0,0],body:`vec4 r=texture(uF,vU,-.6);float on=smoothstep(.0,.012,uOv.x-r.a),l=smoothstep(.3,.7,r.r),dn=mix(.47,1.,l),ink=on*smoothstep(1.-dn-.1,1.-dn+.17,r.b)*smoothstep(0.,.1,r.b);
 alb=mix(uTF,mix(uC1,uC1*.8,l*.5*r.b),ink*mix(.62,1.,l));vec2 e=vec2(1./${w}.,1./${h}.)*2.2;N=normalize(N+vec3(texture(uF,vU-vec2(e.x,0.)).g-texture(uF,vU+vec2(e.x,0.)).g,texture(uF,vU-vec2(0.,e.y)).g-texture(uF,vU+vec2(0.,e.y)).g,0.)*uOv.y);spec=ink*.05;`};
 q.wax={type:'PLAIN',spec:.16,gloss:30,trans:0,rough:0,tone:0};
 q.s1=mixLine(R,[{u:'آپ پہلے اپنی',px:132,t:[12.38,12.52,12.76]}],985,620);q.s2=mixLine(R,[{u:'پہچا|نتے ہیں',px:132,t:[13.38,13.8]}],985,1372);return q}
const RY=(960-930)*MM;                                                 // centre of the rubbing on the page
export function title(T,B,q,X){poster(B,X,'mag');const w={z:GZ+13,col:LIN.cream};setLine(B,q.t0,T,{...w,z:GZ+10,clr:.1});setLine(B,q.j,T,{...w,lead:.05});setLine(B,q.a,T,{...w,lead:.05});setLine(B,q.t1,T,{...w,z:GZ+10,clr:.1});
 return{cam:mainCam({d:CD*(1.03-.05*tw(T,10.7,12.3,'out2'))}),light:mainLight(),grade:{vig:.2,exp:1.05}}}
export function strengths(T,B,q,X){ground(B,X,'cream');const p=tw(T,12.78,13.4,'sm'),z=GZ+.4;
 q.rub.ov=[p*.985,2.1,0,0];B.quad(q.rub,[[-RW/2,RY-RH/2,z],[RW/2,RY-RH/2,z],[RW/2,RY+RH/2,z],[-RW/2,RY+RH/2,z]]);
 // wax crayon on its side, following the strokes
 if(T>12.44&&T<13.8){const f=cl(p*PASS,0,PASS-.001),n=Math.floor(f),a=f-n,v=n%2?1-a:a,x=(n+.5)*((RW-16)/PASS)+8+SL*(v-.5)*RH-RW/2,y=(v-.5)*RH+RY,i=tw(T,12.44,12.78,'out3'),o=tw(T,13.42,13.76,'in2');
  const M=M4.chain(M4.T(x+225*(1-i)+230*o,y-330*(1-i)-160*o,z+9.2+70*(1-i)+60*o),M4.rz(-22+8*Math.sin(f*Math.PI)),M4.ry(90),M4.T(0,0,-6)),m=LIN.mag,pl=LIN.plum,cr=hex('#F6F1E9');
  lathe(B,q.wax,M,[[-34,0,m],[-34,2.6,m],[-15,7.6,m],[-15,9,pl],[-10,9,pl],[-10,9,cr],[-7,9,cr],[-7,9,pl],[58,9,pl],[58,9,cr],[61,9,cr],[61,9,pl],[66,9,pl],[66,7.6,m],[82,7.6,m],[82,0,m]],20)}
 setLine(B,q.s1,T,{z:GZ+8,col:LIN.plum});setLine(B,q.s2,T,{z:GZ+8,col:LIN.plum});
 const sh=T>12.78&&T<13.4?1:0;return{cam:mainCam({d:CD*(1-.035*tw(T,12.5,13.9,'sm')),x:sh*.25*Math.sin(p*PASS*Math.PI)}),light:mainLight({key:[-.62,.5,.62]}),grade:{vig:.1,exp:1.12}}}
