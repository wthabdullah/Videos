// WebGL2 paper renderer. Every frame is the average of K sub-samples; each one moves the pixel, the key light, the sky
// direction, the lens and the shutter, so soft shadows, contact shading, edges and motion blur all come out of the sum.
import {M4,norm,cross,sub,add,mul,cl} from './m.js';
const q=new URLSearchParams(location.search).get('s')||1;
export const W=Math.round(1080*q),H=Math.round(1920*q);
const FL=12;
class List{constructor(){this.a=new Float32Array(FL*3000);this.n=0}
 raw(v){if((this.n+1)*FL>this.a.length){const b=new Float32Array(this.a.length*2);b.set(this.a);this.a=b}this.a.set(v,this.n++*FL)}
 v(p,n,u,x){if((this.n+1)*FL>this.a.length){const b=new Float32Array(this.a.length*2);b.set(this.a);this.a=b}const a=this.a,o=this.n++*FL;a[o]=p[0];a[o+1]=p[1];a[o+2]=p[2];a[o+3]=n[0];a[o+4]=n[1];a[o+5]=n[2];a[o+6]=u[0];a[o+7]=u[1];a[o+8]=x[0];a[o+9]=x[1];a[o+10]=x[2];a[o+11]=x[3]}}
export class Batch{constructor(){this.m=new Map()}clear(){for(const l of this.m.values())l.n=0}
 list(k){let l=this.m.get(k);if(!l){l=new List();this.m.set(k,l)}return l}
 quad(k,P,uv=[0,0,1,1],aux=[1,0,0,0]){const n=norm(cross(sub(P[1],P[0]),sub(P[3],P[0]))),L=this.list(k),u=[[uv[0],uv[1]],[uv[2],uv[1]],[uv[2],uv[3]],[uv[0],uv[3]]];for(const i of[0,1,2,0,2,3])L.v(P[i],n,u[i],aux)}
 tri(k,a,b,c,ua=[0,0],ub=[0,0],uc=[0,0],aux=[1,0,0,0],n){const m=n||norm(cross(sub(b,a),sub(c,a))),L=this.list(k);L.v(a,m,ua,aux);L.v(b,m,ub,aux);L.v(c,m,uc,aux)}}
const VS=`#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in vec2 u;layout(location=3)in vec4 a;
uniform mat4 uVP;out vec3 vP;out vec3 vN;out vec2 vU;out vec4 vA;invariant gl_Position;void main(){vP=p;vN=n;vU=u;vA=a;gl_Position=uVP*vec4(p,1.);}`;
// depth only: alpha-tested masks and stochastic fades are resolved here, the shading pass then tests for equal depth
const FD=`#version 300 es
precision highp float;in vec2 vU;in vec4 vA;uniform sampler2D uF;uniform vec4 uJ;uniform vec4 uMk;
void main(){
#ifdef MASK
 float m=texture(uF,vU,-.6).r;if(m<.5)discard;
#endif
#ifdef WIPE
 if(texture(uF,vU).g>vA.y)discard;
#endif
 if(vA.x<(uJ.x+.5)/uJ.y)discard;}`;
const FO=`#version 300 es
precision lowp float;void main(){}`;
const FS=`#version 300 es
precision highp float;precision highp sampler2DShadow;in vec3 vP;in vec3 vN;in vec2 vU;in vec4 vA;out vec4 o;
uniform vec3 uE,uL,uS,uKey,uSky,uFill;uniform mat4 uLM,uSM;uniform sampler2DShadow uLS,uSS;uniform sampler2D uPap,uF,uB,uO;uniform vec4 uJ,uSpot,uPar,uOv,uOw;uniform vec3 uTF,uTB,uC1,uC2,uFogC;uniform vec2 uFog;
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float sh(sampler2DShadow m,vec3 q,vec2 d){if(q.x<0.||q.y<0.||q.x>1.||q.y>1.||q.z>1.)return 1.;vec2 e=vec2(-d.y,d.x)*.55;return .25*(texture(m,vec3(q.xy+d,q.z))+texture(m,vec3(q.xy-d,q.z))+texture(m,vec3(q.xy+e,q.z))+texture(m,vec3(q.xy-e,q.z)));}
void main(){
 bool fr=gl_FrontFacing;vec3 N=normalize(vN),V=normalize(uE-vP);if(dot(N,V)<0.)N=-N;
 vec3 alb;float spec=uPar.y,trans=uPar.x,hot=0.;
#if defined(SHEET)
 alb=fr?texture(uF,vU,-.7).rgb*uTF:texture(uB,vU,-.7).rgb*uTB;vec3 pt=texture(uPap,vU*uPar.zw).rgb;
 #ifdef OVER
 vec4 ov=texture(uO,vU,-.4);float cr=ov.r*uOv.x;alb=mix(alb,uC1,cr);hot=cr*uOv.y;
 float gd=ov.g*step(ov.b,uOv.z);alb=mix(alb,uC2,gd);
 float hl=ov.a*step(ov.b,uOv.w);alb*=mix(vec3(1.),uTB,hl);
 #endif
#elif defined(MASK)
 if(texture(uF,vU,-.6).r<.5)discard;                              // the empty part of a word may lie exactly in the ground: without this it adds a pale hairline there
 alb=vA.yzw;vec3 pt=texture(uPap,vP.xy*.0052).rgb;float e=texture(uF,vU+uOv.xy,-.6).r-texture(uF,vU-uOv.xy,-.6).r;alb*=1.-e*uOv.z;
#elif defined(PLAIN)
 alb=vA.yzw;vec3 pt=vec3(.5);
#elif defined(GROUND)
 alb=uTF;vec3 pt=texture(uPap,vP.xy*uPar.z).rgb;
#elif defined(CUSTOM)
 vec3 pt=texture(uPap,vU*uPar.zw).rgb;
 CUSTOM_BODY
#endif
 alb*=1.+(pt.b-.5)*uSpot.w;N=normalize(N+vec3(pt.xy-.5,0.)*uJ.w);
 float h=ign(gl_FragCoord.xy+5.588238*uJ.x)*6.2831853,nl=dot(N,uL),ns=dot(N,uS);vec2 d=vec2(cos(h),sin(h));
 float tk=sqrt(max(0.,1.-nl*nl))/max(abs(nl),.22),ts=sqrt(max(0.,1.-ns*ns))/max(abs(ns),.25);
 float vk=sh(uLS,(uLM*vec4(vP+uL*(.9+1.9*tk),1.)).xyz*.5+.5,d*.0021),vs=sh(uSS,(uSM*vec4(vP+uS*(1.6+2.7*ts),1.)).xyz*.5+.5,d*.0028);
 vec2 fd=vP.xy-uSpot.xy;float fall=mix(uOw.x,1.,exp(-dot(fd,fd)/(uSpot.z*uSpot.z)));
 vec3 key=uKey*fall*vk*(max(nl,0.)+trans*max(-nl,0.)*(alb*.6+.4)),sky=uSky*mix(uOw.x,1.,fall)*max(ns,0.)*mix(alb*.42,vec3(1.),vs)/max(uS.z,.3);
 vec3 c=alb*(key+sky+uFill);
 if(spec>0.){vec3 hv=normalize(uL+V);c+=uKey*vk*spec*pow(max(dot(N,hv),0.),uOw.y);}
 c+=uC1*hot;
 c=mix(c,uFogC,uFog.x*smoothstep(uFog.y,uFog.y+2400.,uE.z-vP.z));
 o=vec4(c*uJ.z,uJ.z);}`;
const FQ=`#version 300 es
precision highp float;uniform sampler2D uA;uniform vec4 uG;uniform vec2 uH;uniform vec3 uTint;out vec4 o;
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){ivec2 q=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(uA,q,0);vec3 c=a.rgb/max(a.a,1e-5)*uG.x;vec2 u=(gl_FragCoord.xy/vec2(${W}.,${H}.)-.5)*vec2(.62,1.);
 c*=1.-uG.y*smoothstep(.22,.72,length(u));c=mix(c,uTint,uG.z);
 if(uH.x>0.){float d=dot(gl_FragCoord.xy/vec2(${W}.,${H}.)-.5,vec2(.86,-.5))+uH.y,b=smoothstep(.012,0.,abs(d-.17)-.075)+.7*smoothstep(.008,0.,abs(d-.285)-.012);c+=uH.x*b*smoothstep(-.7,.55,gl_FragCoord.y/${H}.-.5);}
 vec3 k=max(c-.78,0.)/.22;c=min(c,vec3(.78))+.22*(1.-exp(-k));
 c=mix(12.92*c,1.055*pow(max(c,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,c));
 c=mix(c,c*c*(3.-2.*c),uG.w);o=vec4(c+(ign(gl_FragCoord.xy)-.5)/255.,1.);}`;
const FV=`#version 300 es
void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}`;
const van=(i,b)=>{let r=0,f=1/b;while(i){r+=f*(i%b);i=i/b|0;f/=b}return r};
export class Renderer{
 constructor(cv){const gl=this.gl=cv.getContext('webgl2',{antialias:false,alpha:false,depth:false,preserveDrawingBuffer:true});for(const e of['EXT_color_buffer_float','EXT_float_blend','EXT_texture_filter_anisotropic'])if(!gl.getExtension(e))throw Error('missing '+e);
  this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);this.vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.vb);[[0,3,0],[1,3,12],[2,2,24],[3,4,32]].forEach(([l,n,o])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,FL*4,o)});this.empty=gl.createVertexArray();
  this.p={};this.acc=this.tex2(gl.RGBA32F,W,H);this.fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.acc,0);const rb=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,W,H);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,rb);
  this.out=gl.createFramebuffer();this.ot=this.tex2(gl.RGBA8,W,H);gl.bindFramebuffer(gl.FRAMEBUFFER,this.out);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.ot,0);
  this.ks=this.shadow(2048);this.ss=this.shadow(768);this.batch=new Batch();this.white=this.solid('#FFFFFF');this.px=new Uint8Array(W*H*4)}
 tex2(f,w,h){const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,f,w,h);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);return t}
 shadow(n){const gl=this.gl,t=gl.createTexture(),f=gl.createFramebuffer();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,n,n);const S=(k,v)=>gl.texParameteri(gl.TEXTURE_2D,k,v);S(gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);S(gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);S(gl.TEXTURE_MIN_FILTER,gl.LINEAR);S(gl.TEXTURE_MAG_FILTER,gl.LINEAR);S(gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);S(gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0);gl.drawBuffers([gl.NONE]);return{t,f,n}}
 prog(vs,fs){const gl=this.gl,k=vs.length+fs;if(this.p[k])return this.p[k];const s=(t,x)=>{const o=gl.createShader(t);gl.shaderSource(o,x);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o)+'\n'+x.split('\n').map((l,i)=>i+1+' '+l).join('\n').slice(0,3000));return o},p=gl.createProgram();gl.attachShader(p,s(gl.VERTEX_SHADER,vs));gl.attachShader(p,s(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  const u={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i);u[a.name]=gl.getUniformLocation(p,a.name)}return this.p[k]={p,u}}
 // canvas -> texture. kind: 'color' (sRGB), 'mask' (red only), 'data' (linear RGBA)
 tex(src,kind='color',{wrap=false,aniso=4}={}){const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  const[i,f]=kind=='mask'?[gl.R8,gl.RED]:kind=='data'?[gl.RGBA8,gl.RGBA]:[gl.SRGB8_ALPHA8,gl.RGBA];if(src.data&&!(src instanceof ImageData)){gl.texImage2D(gl.TEXTURE_2D,0,i,src.width,src.height,0,f,gl.UNSIGNED_BYTE,src.data)}else gl.texImage2D(gl.TEXTURE_2D,0,i,f,gl.UNSIGNED_BYTE,src);
  gl.generateMipmap(gl.TEXTURE_2D);const S=(k,v)=>gl.texParameteri(gl.TEXTURE_2D,k,v);S(gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);S(gl.TEXTURE_MAG_FILTER,gl.LINEAR);const w=wrap?gl.REPEAT:gl.CLAMP_TO_EDGE;S(gl.TEXTURE_WRAP_S,w);S(gl.TEXTURE_WRAP_T,w);if(aniso>1)gl.texParameterf(gl.TEXTURE_2D,0x84FE,aniso);t.w=src.width;t.h=src.height;gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);return t}
 solid(h){const c=document.createElement('canvas');c.width=c.height=2;const g=c.getContext('2d');g.fillStyle=h;g.fillRect(0,0,2,2);return this.tex(c,'color',{aniso:1})}
 set(P,o){const gl=this.gl;for(const k in o){const l=P.u[k];if(!l)continue;const v=o[k];if(v.length==16)gl.uniformMatrix4fv(l,false,v);else if(v.length==4)gl.uniform4fv(l,v);else if(v.length==3)gl.uniform3fv(l,v);else if(v.length==2)gl.uniform2fv(l,v);else gl.uniform1i(l,v)}}
 bind(u,t){const gl=this.gl;gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,t)}
 // scene(t,batch) fills the batch and returns {cam:{eye,at,fov,roll}, light:{...}, grade:{...}}
 frame(t,scene,K=8,shutter=.5,fps=60){const gl=this.gl,B=this.batch;gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.colorMask(true,true,true,true);gl.clear(gl.COLOR_BUFFER_BIT);let S;
  for(let i=0;i<K;i++){const o=(i*5+2)%K,q=(i*3+1)%K,ts=t+((i+.5)/K-.5)*shutter/fps;B.clear();S=scene(ts,B);const L=S.light||{},cam=S.cam;
   // lights
   const kd=norm(L.key||[-.46,.62,.86]),t1=norm(cross(kd,[0,1,0])),t2=cross(kd,t1),r=(L.soft??.105)*Math.sqrt((o+.5)/K),a=o*2.399963,kj=norm(add(kd,add(mul(t1,r*Math.cos(a)),mul(t2,r*Math.sin(a)))));
   const e1=(q+.5)/K*.93,e2=van(q+1,2)*6.2831853+.7,sr=Math.sqrt(e1),sd=norm([sr*Math.cos(e2)-.06,sr*Math.sin(e2)+.12,Math.sqrt(1-e1)]);
   const f=L.at||[0,0,0],ex=L.ext||[430,560],up=[.02,1,.01],LM=M4.mul(M4.ortho(ex[0],ex[1],50,3600),M4.look(add(f,mul(kj,1700)),f,up)),SM=M4.mul(M4.ortho(ex[0]*1.15,ex[1]*1.15,50,3600),M4.look(add(f,mul(sd,1700)),f,up));
   // camera with sub-pixel and lens jitter
   const jx=(van(i+1,2)-.5)*1.06*2/W,jy=(van(i+1,3)-.5)*1.06*2/H,la=van(i+1,5)*6.2831853,lr=Math.sqrt((i+.5)/K)*(cam.lens||0),z=norm(sub(cam.eye,cam.at)),rl=(cam.roll||0)*Math.PI/180,upv=[Math.sin(rl),Math.cos(rl),0],x=norm(cross(upv,z)),y=cross(z,x),eye=add(cam.eye,add(mul(x,lr*Math.cos(la)),mul(y,lr*Math.sin(la))));
   const pr=M4.persp(cam.fov,W/H,cam.near||60,cam.far||5200);pr[8]+=jx+(cam.sx||0);pr[9]+=jy+(cam.sy||0);const VP=M4.mul(pr,M4.look(eye,cam.at,upv));
   // geometry upload
   const G=[...B.m.entries()].filter(([,l])=>l.n);let n=0;for(const[,l]of G)n+=l.n;const buf=this.buf&&this.buf.length>=n*FL?this.buf:(this.buf=new Float32Array(Math.ceil(n*1.5)*FL));let at=0;const R=G.map(([m,l])=>{buf.set(l.a.subarray(0,l.n*FL),at*FL);const s=at;at+=l.n;return{m,s,n:l.n}});
   gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.vb);gl.bufferData(gl.ARRAY_BUFFER,buf.subarray(0,n*FL),gl.STREAM_DRAW);gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);
   const depth=(vp,cast)=>{for(const d of R){if(cast&&d.m.cast===false)continue;const P=this.prog(VS,d.m.type=='MASK'||d.m.fade||d.m.wipe?FD.replace('\n','\n'+(d.m.type=='MASK'?'#define MASK\n':'')+(d.m.wipe?'#define WIPE\n':'')):FO);gl.useProgram(P.p);this.set(P,{uVP:vp,uJ:[i,K,1/K,0],uF:0});if(d.m.F)this.bind(0,d.m.F);gl.drawArrays(gl.TRIANGLES,d.s,d.n)}};
   for(const[m,vp]of[[this.ks,LM],[this.ss,SM]]){gl.bindFramebuffer(gl.FRAMEBUFFER,m.f);gl.viewport(0,0,m.n,m.n);gl.depthMask(true);gl.depthFunc(gl.LEQUAL);gl.clear(gl.DEPTH_BUFFER_BIT);depth(vp,true)}
   gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.viewport(0,0,W,H);gl.clear(gl.DEPTH_BUFFER_BIT);gl.colorMask(false,false,false,false);depth(VP,false);gl.colorMask(true,true,true,true);
   gl.depthFunc(gl.EQUAL);gl.depthMask(false);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
   const nz=kd[2],kI=L.kI??.66,sI=L.sI??.27,fI=L.fI??.07,kc=L.kc||[1.02,1,.965],sc=L.sc||[.97,.99,1.06];
   for(const d of R){const m=d.m,P=this.prog(VS,FS.replace('CUSTOM_BODY',m.body||'').replace('\n',`\n#define ${m.type}\n${m.O?'#define OVER\n':''}`));gl.useProgram(P.p);
    this.set(P,{uVP:VP,uE:eye,uL:kj,uS:sd,uKey:kc.map(v=>v*kI/nz),uSky:sc.map(v=>v*sI),uFill:[fI,fI,fI],uLM:LM,uSM:SM,uLS:4,uSS:5,uPap:3,uF:0,uB:1,uO:2,uJ:[i,K,1/K,m.rough??.2],uSpot:[...(L.spot||[-40,90,520]),m.tone??.13],uOw:[L.dim??.62,m.gloss||24,0,0],uPar:[m.trans??.2,m.spec??0,...(m.ps||[1.1,1.55])],uOv:m.ov||[0,0,0,0],uTF:m.tF||[1,1,1],uTB:m.tB||[1,1,1],uC1:m.c1||[0,0,0],uC2:m.c2||[0,0,0],uFogC:L.fogC||[0,0,0],uFog:L.fog||[0,1e4],...(m.u||{})});
    this.bind(0,m.F||this.white);this.bind(1,m.B||m.F||this.white);this.bind(2,m.O||this.white);this.bind(3,this.paper);this.bind(4,this.ks.t);this.bind(5,this.ss.t);gl.drawArrays(gl.TRIANGLES,d.s,d.n)}
   gl.depthMask(true)}
  const g=S.grade||{},P=this.prog(FV,FQ);gl.bindFramebuffer(gl.FRAMEBUFFER,this.out);gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(this.empty);gl.useProgram(P.p);this.bind(0,this.acc);this.set(P,{uA:0,uG:[g.exp??1,g.vig??.22,g.flash||0,g.con??.12],uTint:g.tint||[1,1,1],uH:g.glass||[0,0]});gl.drawArrays(gl.TRIANGLES,0,3);const e=gl.getError();if(e)throw Error('GL '+e);return S}
 read(){const gl=this.gl;gl.bindFramebuffer(gl.FRAMEBUFFER,this.out);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,this.px);return this.px}
}
