import { createRequire } from "module"; import fs from "fs"; const [,,A,out,U,speed]=process.argv; const { chromium }=createRequire(A+"/package.json")("@playwright/test");
const b=await chromium.launch({channel:"chrome",args:["--force-device-scale-factor=2","--window-size=1600,987","--hide-scrollbars"]}); const c=await b.newContext({viewport:null}); const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(e.message));
const cdp=await c.newCDPSession(p); const list=[]; let n=0;
cdp.on("Page.screencastFrame",f=>{ const name=String(n++).padStart(5,"0")+".jpg"; fs.writeFileSync(`${out}/${name}`,Buffer.from(f.data,"base64")); list.push([f.metadata.timestamp,name]); cdp.send("Page.screencastFrameAck",{sessionId:f.sessionId}).catch(()=>{}); });
await p.goto(U+"/tour?play="+speed); await p.waitForFunction(()=>!tour.busy&&document.querySelector("#bar .main"),null,{timeout:60000});
await cdp.send("Page.startScreencast",{format:"jpeg",quality:92,maxWidth:3200,maxHeight:1800});
const t0=Date.now(); let last=""; 
while(Date.now()-t0<400000){ const s=await p.evaluate(()=>[document.title,document.querySelector("#guide h1").textContent+" | "+document.querySelector("#bar .main")?.textContent+(tour.note?" | NOTE "+tour.note:"")]); if(s[1]!==last){ console.log(((Date.now()-t0)/1000).toFixed(1),s[1]); last=s[1] } if(s[0]==="played"||/NOTE/.test(s[1])) break; await p.waitForTimeout(200) }
const marks=await p.evaluate(()=>marks); await p.waitForTimeout(300); await cdp.send("Page.stopScreencast"); const end=Date.now()/1000; fs.writeFileSync(`${out}/list.json`,JSON.stringify({frames:list,end,marks}));
console.log("frames",n,"seconds",((Date.now()-t0)/1000).toFixed(0),errs.join()||"no page errors"); await b.close();
