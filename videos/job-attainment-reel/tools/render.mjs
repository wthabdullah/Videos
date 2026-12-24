// node tools/render.mjs still 0.2 1.4 ...          stills to $OUT (default out/stills)
// node tools/render.mjs run [fromSec toSec]         renders the film in chunks; run several at once, they share the queue
// node tools/render.mjs cover t dy file.png          the cover: frame t, sharp, moved down by dy pixels
// env: K=samples per frame, PAGE=index.html, W=workers
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn,execFileSync} from 'child_process';import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const ROOT=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),[mode,...rest]=process.argv.slice(2),FPS=60;
const mime={'.js':'text/javascript','.html':'text/html','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.json':'application/json'};
let sink=()=>{};
const srv=http.createServer((q,r)=>{if(q.method=='POST'){const b=[];q.on('data',d=>b.push(d));q.on('end',async()=>{await sink(Buffer.concat(b));r.end('ok')});return}
 const f=path.join(ROOT,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})});
await new Promise(k=>srv.listen(0,'127.0.0.1',k));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>['error','warning'].includes(m.type())&&console.log(m.text().slice(0,1500)));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?s=${process.env.S||1}`);await p.waitForFunction('window.ready||window.fail',null,{timeout:90000});
if(await p.evaluate(()=>window.fail)){await b.close();srv.close();process.exit(1)}
const K=process.env.K?+process.env.K:0,SW=Math.round(1080*(process.env.S||1)),SH=Math.round(1920*(process.env.S||1)),SZ=SW+'x'+SH;
if(mode=='still'){const out=process.env.OUT||ROOT+'/out/stills';fs.mkdirSync(out,{recursive:true});
 for(const t of rest.map(Number)){let raw;sink=async d=>{raw=d};const s=Date.now();await p.evaluate(([t,K])=>shoot(t,K),[t,K]);const ms=Date.now()-s;execFileSync('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',SZ,'-i','-','-vf','vflip','-frames:v','1',`${out}/s${t.toFixed(3).padStart(6,'0')}.png`],{input:raw,maxBuffer:1e9});console.log(t,ms+'ms')}}
else if(mode=='cover'){let raw;sink=async d=>{raw=d};await p.evaluate(([t,d])=>still(t,d),[+rest[0],+rest[1]]);execFileSync('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',SZ,'-i','-','-vf','vflip','-frames:v','1','-q:v','1',rest[2]],{input:raw,maxBuffer:1e9})}
else{const dur=await p.evaluate(()=>DUR),A=Math.round((+rest[0]||0)*FPS),Z=Math.min(Math.round((+rest[1]||dur)*FPS),Math.round(dur*FPS)),N=30,out=process.env.OUT||ROOT+'/out/chunks';fs.mkdirSync(out,{recursive:true});let did=0;
 for(let c=Math.floor(A/N);c*N<Z;c++){const f=`${out}/c${String(c).padStart(4,'0')}`;if(fs.existsSync(f+'.mkv'))continue;try{fs.writeFileSync(f+'.lock',String(process.pid),{flag:'wx'})}catch{continue}
  const s=Date.now(),ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',SZ,'-r','60','-i','-','-vf','vflip','-c:v','libx264rgb','-preset','ultrafast','-qp','0','-f','matroska',f+'.tmp'],{stdio:['pipe','inherit','inherit']});sink=d=>new Promise(k=>ff.stdin.write(d,k));
  const end=Math.min((c+1)*N,Math.round(dur*FPS));for(let i=c*N;i<end;i++)await p.evaluate(([t,K])=>shoot(t,K),[i/FPS,K]);
  ff.stdin.end();await new Promise(k=>ff.on('close',k));fs.renameSync(f+'.tmp',f+'.mkv');fs.unlinkSync(f+'.lock');console.log('chunk',c,((Date.now()-s)/1000).toFixed(1)+'s');
  if(++did%5==0){await p.reload();await p.waitForFunction('window.ready||window.fail',null,{timeout:90000})}}}   // a fresh page now and then: the browser's memory creeps up otherwise
await b.close();srv.close();
