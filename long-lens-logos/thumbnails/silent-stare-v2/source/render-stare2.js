const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const S='/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad';const O='/home/user/Davies-/long-lens-logos/thumbnails/silent-stare-v2';fs.mkdirSync(O,{recursive:true});
const only=process.argv.slice(2);const files=fs.readdirSync(S+'/out-stare2').filter(f=>f.endsWith('.html')&&(!only.length||only.some(o=>f.startsWith(o)))).sort();
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});
for(const f of files){await p.goto('file://'+S+'/out-stare2/'+f);await p.waitForTimeout(500);await p.screenshot({path:O+'/'+f.replace('.html','.png')});}
const all=fs.readdirSync(O).filter(f=>/^\d\d-.*\.png$/.test(f)).sort();
await p.setViewportSize({width:1500,height:100});
await p.setContent(`<body style="margin:0;background:#0f0f0f;padding:24px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px;font:13px Inter;color:#aaa">${all.map(f=>`<div><img style="width:100%;border-radius:10px;display:block" src="data:image/png;base64,${fs.readFileSync(O+'/'+f).toString('base64')}"><div style="margin-top:5px">${f}</div></div>`).join('')}</body>`);
await p.screenshot({path:O+'/contact-sheet.png',fullPage:true});await b.close();console.log(files.length,'rendered');})();
