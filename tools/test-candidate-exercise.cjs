const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const root='storytelling-preview';
const results=[];
async function check(label,fn){await fn();results.push(label);console.log('PASS',label);}
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  for(const width of [360,768,1280]){
   const page=await browser.newPage({viewport:{width,height:800}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto('http://127.0.0.1:8765/storytelling-preview/demo-katalog/index.html');
   const digits=async()=>Number((await page.locator('#total').innerText()).replace(/[^0-9]/g,''));
   await check(width+'px initial total',async()=>assert.equal(await digits(),0));
   await check(width+'px two menus',async()=>assert.equal(await page.locator('#menu article').count(),2));
   await check(width+'px clicks: 2A + B = 39000',async()=>{
    await page.getByRole('button',{name:'Tambah Menu A'}).click();
    await page.getByRole('button',{name:'Tambah Menu A'}).click();
    await page.getByRole('button',{name:'Tambah Menu B'}).click();
    assert.equal(await digits(),39000);
   });
   await check(width+'px keyboard',async()=>{await page.getByRole('button',{name:'Tambah Menu B'}).focus();await page.keyboard.press('Enter');assert.equal(await digits(),54000);});
   await check(width+'px no horizontal overflow',async()=>assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)));
   await check(width+'px reload resets temporary total',async()=>{await page.reload();assert.equal(await digits(),0);});
   await check(width+'px no runtime errors',async()=>assert.deepEqual(errors,[]));
   await page.screenshot({path:root+'/demo-'+width+'.png',fullPage:true});await page.close();
  }
 }finally{await browser.close();}
 const sandbox={};vm.createContext(sandbox);vm.runInContext(fs.readFileSync(root+'/demo-menu.gs','utf8'),sandbox);
 const valid=['A','Bakso',12000,true];
 await check('Apps Script extracted logic: valid row',async()=>assert.equal(JSON.stringify(sandbox.pilihMenuPublik([valid])),JSON.stringify([{id:'A',nama:'Bakso',harga:12000}])));
 await check('Apps Script extracted logic: invalid/inactive excluded',async()=>assert.equal(sandbox.pilihMenuPublik([['A','Bakso',-1,true],['B','Bakso','12000',true],['C','Bakso',12000,false],['','Bakso',12000,true]]).length,0));
 await check('Apps Script extracted logic: trimmed duplicate rejected',async()=>assert.throws(()=>sandbox.pilihMenuPublik([valid,[' A ','Bakso',12000,true]]),/Duplicate menu ID/));
 fs.writeFileSync(root+'/exercise-qa.json',JSON.stringify({pass:results.length,tests:results,scope:'local browser static HTML and isolated Apps Script menu selection, not actual GAS deployment or CORS'},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
