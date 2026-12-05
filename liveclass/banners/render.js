const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const tpl=fs.readFileSync('banner.html','utf8');
const sizes=[['instagram-post-1080x1350',1350,'26px','Link in bio'],['whatsapp-story-1080x1920',1920,'120px','Registration link in the message']];
for(const [n,h,gap,hint] of sizes){
 const html=tpl.replace('HINT_TEXT',hint).replace('<style>',`<style>:root{--h:${h}px;--gap:${gap};--rib:none;--h1:${h==1350?96:128}px;--pw:${h==1350?320:400}px;--ph:${h==1350?427:533}px;--pad:${h==1350?50:130}px}`);
 fs.writeFileSync('_t.html',html);
 const p=await b.newPage({viewport:{width:1080,height:h},deviceScaleFactor:1});
 await p.goto('file://'+process.cwd()+'/_t.html');await p.waitForTimeout(400);
 await p.screenshot({path:n+'.png'});await p.close();}
await b.close();fs.unlinkSync('_t.html')})()
