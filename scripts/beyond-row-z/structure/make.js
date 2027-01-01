// Makes the structure PDF, and the map as a PNG and a one-page PDF
const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();let p=await b.newPage();const d=__dirname;
await p.goto('file://'+d+'/structure.html');await p.pdf({path:d+'/beyond-row-z-script-structure.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
p=await b.newPage({viewport:{width:1080,height:1400},deviceScaleFactor:2});await p.goto('file://'+d+'/map.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:d+'/beyond-row-z-script-map.png',fullPage:true});const h=await p.evaluate(()=>document.documentElement.scrollHeight);console.log('height',h,await p.evaluate(()=>document.fonts.check('40px Bev')),'overflow',await p.evaluate(()=>document.documentElement.scrollWidth));
await p.pdf({path:d+'/beyond-row-z-script-map.pdf',width:'1080px',height:(h+2)+'px',printBackground:true});await b.close()})()
