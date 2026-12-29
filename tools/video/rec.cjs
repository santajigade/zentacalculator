// Render a video page to MP4 (1080x1350, 30 fps), or save stills to check layout.
// node rec.cjs page.html out.mp4          -> full render (DUR + 0.4 s thumbnail)
// node rec.cjs page.html x 0.1,3,8.5      -> stills st_<page>_<t>.jpg at those times (t includes the 0.4 s thumbnail)
// node rec.cjs page.html thumb out.png    -> full quality thumbnail PNG
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');const path=require('path');
(async()=>{const [,,html,out,arg]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+path.resolve(html));await p.waitForTimeout(800);
const base=path.basename(html,'.html');
if(out==='thumb'){await p.evaluate(()=>render(0.1));await p.screenshot({path:arg});await b.close();return;}
if(out==='x'){for(const s of arg.split(',')){await p.evaluate(t=>render(t),+s);await p.screenshot({path:`st_${base}_${s}.jpg`,type:'jpeg',quality:85});}await b.close();return;}
const dur=await p.evaluate(()=>window.DUR+window.OFF);const N=Math.round(dur*30);const tmp=out.replace(/\.mp4$/,'.part.mp4');
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','slow','-crf','14','-tune','animation','-pix_fmt','yuv420p','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']});
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/30);const buf=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();ff.on('close',c=>{if(c===0)fs.renameSync(tmp,out);console.log('ffmpeg',c,N);});await b.close();})();
