// small maths kit: easing, vectors, 4x4 matrices (column major), hashes
export const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k, D2R=Math.PI/180;
export const prog=(t,a,b)=>cl((t-a)/(b-a));                       // 0..1 between two times
export const E={lin:k=>k,in2:k=>k*k,in3:k=>k*k*k,out2:k=>1-(1-k)**2,out3:k=>1-(1-k)**3,out5:k=>1-(1-k)**5,
 io2:k=>k<.5?2*k*k:1-2*(1-k)**2, io3:k=>k<.5?4*k*k*k:1-4*(1-k)**3, io5:k=>k<.5?16*k**5:1-16*(1-k)**5,
 sm:k=>k*k*(3-2*k), back:(k,s=1.6)=>1+(s+1)*(k-1)**3+s*(k-1)**2, expo:k=>k>=1?1:1-2**(-10*k), inx:k=>k<=0?0:2**(10*(k-1))};
export const tw=(t,a,b,e='io3')=>E[e](prog(t,a,b));
// settles on 1 after going past it: a stiff spring for flaps and cards
export const spring=(t,t0,f=3.2,d=7)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
export const ring=(t,t0,f=9,d=9)=>{const x=t-t0;return x<=0?0:Math.exp(-d*x)*Math.sin(2*Math.PI*f*x)};
// value through keyframes [[t,v,ease],...] ; v may be a number or an array
export const keys=(t,ks)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<=ks[i][0]){const[a,x]=ks[i-1],[b,y,e='io3']=ks[i],k=E[e](prog(t,a,b));return Array.isArray(x)?x.map((q,j)=>lerp(q,y[j],k)):lerp(x,y,k)}return ks[ks.length-1][1]};
export const rnd=s=>{let a=s*2654435769>>>0||1;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
export const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],
 dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],
 norm=a=>{const l=Math.hypot(...a)||1;return[a[0]/l,a[1]/l,a[2]/l]},mix3=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
export const M4={
 id:()=>[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],
 mul:(a,b)=>{const o=new Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o},
 chain:(...m)=>m.reduce((a,b)=>M4.mul(a,b)),
 T:(x,y,z=0)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1],S:(x,y=x,z=x)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1],
 rot:(ax,deg)=>{const a=deg*D2R,c=Math.cos(a),s=Math.sin(a),[x,y,z]=norm(ax),k=1-c;return[c+x*x*k,y*x*k+z*s,z*x*k-y*s,0,x*y*k-z*s,c+y*y*k,z*y*k+x*s,0,x*z*k+y*s,y*z*k-x*s,c+z*z*k,0,0,0,0,1]},
 rx:d=>M4.rot([1,0,0],d),ry:d=>M4.rot([0,1,0],d),rz:d=>M4.rot([0,0,1],d),
 about:(p,ax,deg)=>M4.chain(M4.T(p[0],p[1],p[2]||0),M4.rot(ax,deg),M4.T(-p[0],-p[1],-(p[2]||0))),
 pt:(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]],
 dir:(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2],m[1]*p[0]+m[5]*p[1]+m[9]*p[2],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]],
 look:(e,t,u=[0,1,0])=>{const z=norm(sub(e,t)),x=norm(cross(u,z)),y=cross(z,x);return[x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1]},
 persp:(fov,asp,n,f)=>{const g=1/Math.tan(fov*D2R/2);return[g/asp,0,0,0,0,g,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]},
 ortho:(x,y,n,f)=>[1/x,0,0,0,0,1/y,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1]};
export const hex=h=>[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}); // sRGB hex -> linear
export const C={mag:'#A7248D',ora:'#EE842A',plum:'#5D164D',cream:'#F6F1E9',oat:'#E7DFCF',ink:'#1A1418',white:'#FFFFFF'};
