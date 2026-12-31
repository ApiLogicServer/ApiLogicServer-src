import { createRequire } from "module"; const [,,A,out,U]=process.argv; const { chromium }=createRequire(A+"/package.json")("@playwright/test");
const b=await chromium.launch({channel:"chrome"}); const c=await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:2}); const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(e.message));
const want={0:"1-prompt",3:"2-read",6:"3-trust",7:"4-maintain",9:"5-organization",10:"6-evidence"};
await p.goto(U+"/tour?play=3"); 
for(const i of Object.keys(want).map(Number)){ await p.waitForFunction(i=>window.marks?.some(m=>m[1]==="ready"&&m[2]===i),i,{timeout:90000}); await p.waitForTimeout(1300); await p.screenshot({path:`${out}/${want[i]}.png`}); console.log(want[i], await p.evaluate(()=>tour.note||"ok")); }
console.log(errs.join()||"no page errors"); await b.close();
