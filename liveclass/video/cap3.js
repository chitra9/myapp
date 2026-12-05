const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2/3});
await p.goto('file://'+process.cwd()+'/hype.html');await p.waitForTimeout(500);
const FPS=30,N=Math.round(32*FPS);
if(process.argv[2]==='pv'){for(const t of [1.9,5.9,9.2,13.5,16.2,20.6,24.4,29.5]){await p.evaluate(t=>window.render(t),t);await p.screenshot({path:`/tmp/claude-0/s/395316664621/scratchpad/h${t}.png`})}await b.close();return}
fs.mkdirSync('frames3',{recursive:true});
for(let i=0;i<N;i++){await p.evaluate(t=>window.render(t),i/FPS);await p.screenshot({path:`frames3/f${String(i).padStart(5,'0')}.png`})}
await b.close()})()
