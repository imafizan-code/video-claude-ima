const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/proj50/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const r=await p.evaluate(()=>{const o={};document.querySelectorAll('.g').forEach(g=>{const f=g.querySelector('.fit');g.style.display='flex';const w=f.offsetWidth+30,h=f.offsetHeight+26;o[g.id]=[+Math.min(1040/w,f.dataset.h/h).toFixed(3),w,h,+f.dataset.h]});return o});
fs.writeFileSync('work/scale50.json',JSON.stringify(Object.fromEntries(Object.entries(r).map(([k,v])=>[k,v[0]]))));console.log(JSON.stringify(r));await b.close()})()
