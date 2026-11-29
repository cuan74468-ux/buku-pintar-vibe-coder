const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const manifest=JSON.parse(fs.readFileSync('edisi-pengembangan/manifest.json','utf8'));
const root=process.env.QA_ROOT||'http://127.0.0.1:8765/';
const hashes=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
(async()=>{const b=await chromium.launch();let passed=0;try{
for(const width of [360,1280]){
 const page=await b.newPage({viewport:{width,height:900},acceptDownloads:true});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(root,{waitUntil:'networkidle'});
 assert.equal(await page.locator('#edisi-pengembangan article').count(),3);
 assert.equal(await page.locator('#edisi-pengembangan a[download]').count(),6);
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 console.log('PASS homepage preview cards '+width);passed++;
 for(const book of manifest.books){
  const count={'modal-nekat':17,tekor:20,'dapur-vibe-coder':36}[book.slug];
  await page.goto(root+book.reader,{waitUntil:'networkidle'});
  await page.waitForFunction(n=>document.querySelector('#chapterSelect')?.options.length===n&&!document.querySelector('#chapterSelect').disabled,count,{timeout:25000});
  assert.match(await page.locator('.reader-heading').innerText(),/Pratinjau Publik/);
  assert.equal(await page.locator('#readerContent img').count(),1);
  for(let i=0;i<count;i++){
   await page.locator('#chapterSelect').selectOption(String(i));
   assert.match(await page.locator('#readerPosition').innerText(),new RegExp('Bagian '+(i+1)+' dari '+count));
   assert.ok((await page.locator('#readerContent').innerText()).trim().length||await page.locator('#readerContent img').count());
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),book.slug+' part '+(i+1)+' width '+width);
   passed++;
  }
  const query={'modal-nekat':'Kapan waktu untuk hidup selain jualan','tekor':'Menjelang Lebaran','dapur-vibe-coder':'Mengapa data real-time belum tentu benar'}[book.slug];
  await page.locator('#readerSearch').fill(query);
  assert.ok(await page.locator('#searchResults button').count()>0,query);
  await page.locator('#searchResults button').first().click();
  assert.ok((await page.locator('#readerContent').innerText()).toLowerCase().includes(query.toLowerCase()));
  await page.screenshot({path:'qa-public-'+book.slug+'-'+width+'.png',fullPage:true});
  for(const ext of ['pdf','epub']){
   const res=await page.request.get(root+book.downloads[ext]);assert.ok(res.ok(),book.downloads[ext]);
   assert.equal(hashes(await res.body()),book.sha256[ext]);
  }
  assert.ok(await page.locator('a[href="'+book.previousReader+'"]').count());
  console.log('PASS revision '+book.slug+' '+width+' '+count+' chapters, search, exact download bytes');passed++;
 }
 assert.deepEqual(errors,[]);await page.close();
}
console.log('PUBLIC_REVIEW_QA_PASS',passed,'checks; 146 chapter renders and 12 download hash comparisons');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
