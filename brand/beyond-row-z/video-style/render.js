const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const Z=__dirname+'/',[,,mode,a,b,o]=process.argv;const f=n=>fs.readFileSync(Z+'fonts/'+n+'.woff2').toString('base64');
(async()=>{const br=await chromium.launch(),pg=await br.newPage();pg.on('pageerror',e=>console.log(e.message));
await pg.setContent(`<style>@font-face{font-family:Bevan;src:url(data:font/woff2;base64,${f('bevan')})}@font-face{font-family:ArchivoB;src:url(data:font/woff2;base64,${f('archivo-bold')})}</style><canvas id=c width=1920 height=1080></canvas>`);
await pg.addScriptTag({path:Z+'scene.js'});await pg.evaluate(async()=>{await document.fonts.load('20px Bevan');await document.fonts.load('20px ArchivoB');g=document.getElementById('c').getContext('2d');mkBg()});
const fr=t=>pg.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.94).slice(23)},t);
if(mode=='s'){fs.mkdirSync(Z+'preview',{recursive:true});let i=0;for(const t of a.split(','))fs.writeFileSync(Z+`preview/${String(i++).padStart(2,'0')}.jpg`,Buffer.from(await fr(+t),'base64'))}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17',o],{stdio:['pipe','inherit','inherit']});
for(let i=+a;i<+b;i++)if(!ff.stdin.write(Buffer.from(await fr(i/30),'base64')))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close()})()
