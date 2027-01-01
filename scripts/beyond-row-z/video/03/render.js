// node render.js WORKDIR s 1,2,3   (stills)   |   node render.js WORKDIR v FROM TO out.mp4
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const B=__dirname+'/../../../../brand/beyond-row-z/video-style/',[,,WD,mode,a,b,o]=process.argv,f=n=>fs.readFileSync(B+'fonts/'+n+'.woff2').toString('base64');
const d=x=>`data:image/${x.endsWith('png')?'png':'jpeg'};base64,`+fs.readFileSync(WD+'/'+x).toString('base64');
(async()=>{const br=await chromium.launch(),pg=await br.newPage();pg.on('pageerror',e=>console.log(e.message));
await pg.setContent(`<style>@font-face{font-family:Bevan;src:url(data:font/woff2;base64,${f('bevan')})}@font-face{font-family:ArchivoB;src:url(data:font/woff2;base64,${f('archivo-bold')})}</style><canvas id=c width=1920 height=1080></canvas>`);
await pg.addScriptTag({path:B+'scene.js'});await pg.addScriptTag({content:`const FANS=1;`});await pg.addScriptTag({path:__dirname+'/../opening.js'});await pg.addScriptTag({path:__dirname+'/../02/lib.js'});await pg.addScriptTag({content:`const NUM=${JSON.stringify(Object.fromEntries(fs.readdirSync(WD,{withFileTypes:true}).filter(e=>e.isDirectory()&&fs.existsSync(WD+'/'+e.name+'/001.jpg')).map(e=>[e.name,fs.readdirSync(WD+'/'+e.name).length])))};`});await pg.addScriptTag({path:__dirname+'/geo.js'});await pg.addScriptTag({path:__dirname+'/kit.js'});await pg.addScriptTag({path:__dirname+'/film.js'});
await pg.evaluate(async()=>{await document.fonts.load('20px Bevan');await document.fonts.load('20px ArchivoB');g=document.getElementById('c').getContext('2d');mkBg();window.ld=async s=>{const i=new Image();i.src=s;await i.decode();return i}});
for(const n of fs.readdirSync(WD+'/img'))await pg.evaluate(async([k,s])=>{I[k]=await ld(s)},[n.split('.')[0],d('img/'+n)]);
const last={};const fr=async t=>{for(const[c,n]of await pg.evaluate(t=>need(t),t))if(last[c]!=n){last[c]=n;await pg.evaluate(async([c,s])=>{CLIP[c]=await ld(s)},[c,d(`${c}/${String(n).padStart(3,'0')}.jpg`)])}
 return pg.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.94).slice(23)},t)};
if(mode=='list')console.log((await pg.evaluate(()=>SC.map(s=>s[0]))).join(' '));else if(mode=='s'){fs.mkdirSync(WD+'/pv',{recursive:true});for(const t of a.split(','))fs.writeFileSync(WD+`/pv/${(+t).toFixed(2).padStart(6,'0')}.jpg`,Buffer.from(await fr(+t),'base64'))}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17',o],{stdio:['pipe','inherit','inherit']});
for(let i=+a;i<+b;i++)if(!ff.stdin.write(Buffer.from(await fr(i/30),'base64')))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close()})()
