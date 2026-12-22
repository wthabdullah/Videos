// node render.js 3.6 7.5   stills to renders/still-<t>.png
// SHARD=0/4 node render.js one quarter of the frames (run four at once; resumes if stopped). Without SHARD: every frame to $OUT (default /tmp/reel-frames), ten sub-frames where the card moves fast
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const FPS=30,DUR=27.7,[SH,NW]=(process.env.SHARD||'0/1').split('/').map(Number),times=process.argv.slice(2).map(Number),OUT=process.env.OUT||'/tmp/reel-frames';
const FAST=[[0,.5],[4.4,4.85],[8.25,8.8],[13.95,14.6],[16.55,17.02],[18.25,18.95],[20,20.38],[21,21.25],[22.15,22.6],[23.65,24.12]];
const mime={'.js':'text/javascript','.html':'text/html','.png':'image/png','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})});
srv.listen(0,'127.0.0.1',async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.waitForFunction('window.ready',null,{timeout:25000});return p};
fs.mkdirSync(OUT,{recursive:true});fs.mkdirSync(__dirname+'/renders',{recursive:true});
if(times.length){const p=await open();for(const t of times){const s=Date.now();await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${__dirname}/renders/still-${t}.png`});console.log(t,Date.now()-s,'ms')}}
else{const J=[];for(let i=0;i<Math.round(FPS*DUR);i++){const t=i/FPS;if(FAST.some(([a,z])=>t>=a&&t<=z))for(let k=0;k<10;k++)J.push([`${String(i).padStart(4,'0')}_${k}`,t+(k-4.5)/10*.55/FPS]);else J.push([String(i).padStart(4,'0')+'_0',t])}
const todo=J.filter((_,i)=>i%NW==SH).filter(([n])=>!fs.existsSync(`${OUT}/${n}.jpg`));
const p=await open();for(const[f,t]of todo){await p.evaluate(t=>seek(t),Math.max(0,t));fs.writeFileSync(`${OUT}/${f}.tmp`,await p.screenshot({type:'jpeg',quality:96}));fs.renameSync(`${OUT}/${f}.tmp`,`${OUT}/${f}.jpg`)}
console.log('frames',J.length)}
await b.close();srv.close()});
