const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2/3});
await p.goto('file://'+process.cwd()+'/fomo.html');await p.waitForTimeout(500);
fs.mkdirSync('frames2',{recursive:true});
const FPS=24,N=32*FPS;const only=process.argv[2];
for(let i=0;i<N;i++){ if(only&&i%(+only)!==0)continue;
 await p.evaluate(t=>window.render(t),i/FPS);
 await p.screenshot({path:`frames2/f${String(i).padStart(5,'0')}.png`});}
await b.close()})()
