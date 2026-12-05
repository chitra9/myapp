const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/hype.html');await p.waitForTimeout(400);
const BEAT=60/128;
const items=await p.evaluate(()=>[...document.querySelectorAll('.scene')].flatMap((sc,si)=>[...sc.querySelectorAll('.w')].map((w,wi)=>({si,wi,s:+sc.dataset.s,b:+w.dataset.b,u:w.dataset.u?+w.dataset.u:null,txt:w.textContent.trim().slice(0,28)}))));
for(const it of items){const t=it.s+it.b*BEAT+(it.u?0.5:0.9);
 await p.evaluate(t=>window.render(t),t);
 const r=await p.evaluate(([si,wi])=>{const w=document.querySelectorAll('.scene')[si].querySelectorAll('.w')[wi];const rg=document.createRange();rg.selectNodeContents(w);const r=rg.getBoundingClientRect();return [r.left,r.right,r.top,r.bottom]},[it.si,it.wi]);
 const flag=(r[0]<70||r[1]>1010||r[2]<230||r[3]>1600)?'  <<<':'';
 console.log(it.si,it.wi,it.txt.padEnd(30),r.map(x=>Math.round(x)).join(','),flag)}
await b.close()})()
