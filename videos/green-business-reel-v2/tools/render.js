// node tools/render.js            full render, 30 fps, 4 browsers in parallel -> renders/green-business-reel-v2.mp4
// node tools/render.js 1.5 3.4    stills at those times -> $STILLS or /tmp/gbc-stills
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const R=path.dirname(__dirname),url='file://'+R+'/index.html',FPS=30,DUR=36,N=4,args=process.argv.slice(2);
async function page(b){const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto(url);await p.evaluate(()=>window.ready);return p}
(async()=>{
 const stills=args.map(Number),dir=stills.length?(process.env.STILLS||'/tmp/gbc-stills'):fs.mkdtempSync('/tmp/gbc-frames-');fs.mkdirSync(dir,{recursive:true});
 const jobs=stills.length?stills.map(t=>[t,`${dir}/${t.toFixed(2).padStart(5,'0')}.jpg`]):Array.from({length:DUR*FPS},(_,i)=>[i/FPS,`${dir}/${String(i).padStart(5,'0')}.jpg`]);
 let next=0;
 await Promise.all(Array.from({length:Math.min(N,jobs.length)},async()=>{const b=await chromium.launch(),p=await page(b);while(next<jobs.length){const[t,f]=jobs[next++];await p.evaluate(t=>window.seek(t),t);await p.screenshot({path:f,type:'jpeg',quality:stills.length?85:97})}await b.close()}));
 if(stills.length)return console.log(dir);
 const out=R+'/renders/green-business-reel-v2.mp4';
 execFileSync('ffmpeg',['-v','error','-y','-framerate',''+FPS,'-i',dir+'/%05d.jpg','-i',R+'/assets/audio/mix.wav','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',''+DUR,'-movflags','+faststart',out]);
 fs.rmSync(dir,{recursive:true});console.log(out)})();
