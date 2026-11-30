const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.join(__dirname,'..');
const read=file=>fs.readFileSync(path.join(root,file),'utf8');
const home=read('index.html'),detail=read('buku-pintar-vibe-coder-edisi-1.html');
const css=read('css/site.css'),siteJS=read('js/site.js'),libraryJS=read('js/library.js');
const catalog=JSON.parse(read('data/books.json')),rss=read('feed.xml');

test('real first book, PDF EPUB and cover are intact',()=>{
  for(const name of ['Dapur_Vibe_Coder_Mockup.jpg','Dapur_Vibe_Coder.pdf','Dapur_Vibe_Coder.epub','css/site.css','js/site.js','js/library.js','data/books.json','feed.xml']){
    assert(fs.existsSync(path.join(root,name)),name+' should exist');
  }
  for(const name of ['Dapur_Vibe_Coder.pdf','Dapur_Vibe_Coder.epub']){
    assert(detail.split('href="edisi-pengembangan/'+name+'" download').length-1>=2);
    assert(home.includes(name),'The homepage must offer real downloads even without JS');
  }
  assert(home.includes('assets/web/mockup.webp')&&detail.includes('assets/web/mockup.webp'));
  assert(home.includes('buku-pintar-vibe-coder-edisi-1.html'));
});

test('Dapur Vibe Coder editorial content is aligned on detail page',()=>{
  for(const phrase of [
    'Dapur Vibe Coder','Meracik Ide Menjadi Produk Digital Bersama AI','Menyiapkan Dapur','Meracik Resep','Mulai Memasak','Menguji Sebelum Menyajikan','Menyajikan Produk Nyata','Dipakai di lapangan','Contoh ilustrasi','Belum diuji',
    'Harga, kuota, dan ketentuan layanan'
  ])assert(detail.includes(phrase),'Original content must be in detail page: '+phrase);
  assert(detail.includes('href="./"')&&detail.includes('Pustaka eBook'));
});

test('catalog represents verified titles only and paths resolve',()=>{
  assert.equal(catalog.schemaVersion,1);
  assert.match(catalog.lastUpdated,/^\d{4}-\d{2}-\d{2}$/);
  for(const id of ['buku-pintar-vibe-coder-edisi-1','modal-nekat','tekor'])assert(catalog.books.some(b=>b.id===id));
  const ids=new Set();
  for(const book of catalog.books){
    assert(!ids.has(book.id),'Book IDs must be unique');
    ids.add(book.id);
    assert(['draft','scheduled','published'].includes(book.status));
    assert.match(book.publishedAt,/^\d{4}-\d{2}-\d{2}$/);
    if(book.status==='published'){
      for(const p of [book.cover,book.detailUrl,...Object.values(book.downloads)]){
        if(p)assert(fs.existsSync(path.join(root,p)),p+' must be present before publication');
      }
      assert(book.downloads.pdf||book.downloads.epub);
    }
  }
  assert.equal(catalog.books[0].publishedAt,'2026-11-29');
  assert.equal(catalog.books[0].status,'published');
  assert(rss.includes('Dapur Vibe Coder')&&rss.includes('Dapur_Vibe_Coder.pdf'));
});

test('home uses unique landmarks, readable week status, and no fake subscribe form',()=>{
  for(const document of [home,detail]){
    assert(document.includes('<html lang="id">'));
    for(const name of ['main','nav','footer','h1'])assert(new RegExp('<'+name+'(?:\\s|>)').test(document),'Missing '+name);
    assert(/class="skip-link"/.test(document));
    assert(/id="themeToggle"/.test(document));
    const ids=[...document.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
    assert.equal(new Set(ids).size,ids.length);
    const anchors=[...document.matchAll(/href="#([a-z][a-z-]*)"/g)].map(x=>x[1]);
    for(const id of anchors)assert(ids.includes(id),'Broken anchor: '+id);
  }
  for(const id of ['weekLabel','weekStatus','weekHint','booksGrid','catalogCount','shareLibrary'])
    assert(home.includes('id="'+id+'"'));
  assert(home.includes('Tidak ada jadwal terbit rutin yang dijanjikan'));
  assert(!home.includes('type="email"')&&!home.includes('Daftar untuk notifikasi'));
  assert(home.includes('feed.xml')&&home.includes('data/books.json')===false);
  assert(home.includes('id="chapter-1"') && home.includes('id="bookSearch"'));

});

test('weekly date boundaries follow Monday to Sunday, Jakarta local dates',()=>{
  const nodes=new Map([['#booksGrid',{replaceChildren(){}}]]);
  const sandbox={
    window:{location:{origin:'https://cuan74468-ux.github.io',pathname:'/buku-pintar-vibe-coder/'}},
    document:{querySelector:key=>nodes.get(key)||null},
    fetch:async()=>{throw Error('offline test');},
    console,Intl
  };
  vm.runInNewContext(libraryJS,sandbox,{filename:'js/library.js'});
  const api=sandbox.window.LINGGAU_LIBRARY;
  assert.deepEqual([...api.weeklyBounds('2026-11-12')],['2026-11-09','2026-11-15']);
  assert.deepEqual([...api.weeklyBounds('2027-01-01')],['2026-12-28','2027-01-03']);
  const weeklyNodes=['#weekLabel','#weekStatus','#weekHint'].map(key=>[key,{textContent:''}]);
  for(const [key,value] of weeklyNodes)nodes.set(key,value);
  const book=catalog.books[0];
  api.weeklyAnnouncement([book],catalog.lastUpdated,'2026-11-12');
  assert.match(nodes.get('#weekLabel').textContent,/November 2026/);
  assert.match(nodes.get('#weekStatus').textContent,/Belum ada eBook baru/);
  const thisWeek={...book,id:'edisi-mendatang',publishedAt:'2026-11-12',status:'published'};
  api.weeklyAnnouncement([book,thisWeek],catalog.lastUpdated,'2026-11-12');
  assert.match(nodes.get('#weekStatus').textContent,/Ya! 1 eBook/);
  const drafted={...thisWeek,id:'draft-buku',status:'draft'};
  api.weeklyAnnouncement([book,drafted],catalog.lastUpdated,'2026-11-12');
  assert.match(nodes.get('#weekStatus').textContent,/Belum ada eBook baru/);
  const scheduled={...thisWeek,id:'scheduled-buku',publishedAt:'2026-11-14',status:'scheduled'};
  api.weeklyAnnouncement([book,scheduled],catalog.lastUpdated,'2026-11-12');
  assert.match(nodes.get('#weekStatus').textContent,/dijadwalkan terbit pekan ini/);
  const valid=api.validate(catalog);
  assert.equal(valid.books.length,catalog.books.length);
  assert.throws(()=>api.validate({...catalog,books:[book,{...book}]}),/duplikat/);
});

test('design remains browser-only, accessible, mobile-ready and safe from injection',()=>{
  for(const token of ['--paper:#F7F7F5','--ink:#20211F','--accent:#a44913','.reader-layout','.books-grid','.education-grid','@media(max-width:520px)','prefers-reduced-motion:reduce'])assert(css.includes(token),token);
  assert(siteJS.includes('IntersectionObserver')&&siteJS.includes('localStorage.setItem'));
  for(const source of [siteJS,libraryJS])new vm.Script(source);
  assert(libraryJS.includes("document.createElement(tag)")&&!libraryJS.includes('innerHTML'));
  assert(libraryJS.includes("fetch('data/books.json'"));
  assert(libraryJS.includes("timeZone:'Asia/Jakarta'"));
  for(const document of [home,detail]){
    assert(!document.includes('node_modules/'));
    assert(!document.includes('cdn.tailwindcss.com'));
    assert(!document.includes('<script src="https://'));
    assert(!document.includes('onclick='));
  }
  const braces=[];
  for(const c of css){if(c==='{')braces.push('{');if(c==='}')assert(braces.pop(),'Unexpected CSS closing brace');}
  assert.equal(braces.length,0,'CSS braces must match');
});

test('free Chapter 1 and reader contracts',()=>{const reader=read('baca.html'),js=read('js/reader.js');new vm.Script(js);for(const s of [home,detail]){assert(s.includes('Gratis Rp0'));assert(!s.includes('ozzbygx3'));assert(!s.includes('classroom.google.com'));assert(s.includes('1FAIpQLSfzESJyEBbfKCbc8-xBmmF4muhKqjSzf9E40__3sTAUe01NOA'));assert(!s.includes('PLcs3Kh8r8dmw'));assert(s.includes('Tautan akses Google Classroom akan muncul setelah seluruh data diisi'));assert(s.includes('baca.html'));}assert(libraryJS.includes('toolbar.hidden=published.length===0'));for(const id of ['readerSearch','readerToc','chapterSelect','readerContent','prevChapter','nextChapter','fontMinus','fontPlus'])assert(reader.includes('id="'+id+'"'));assert(js.includes("DecompressionStream('deflate-raw')")&&js.includes('createTextNode')&&!js.includes('innerHTML'));assert(read('sitemap.xml').includes('baca.html'));});

 test('approved book identity and public version policy',()=>{const book=catalog.books[0];assert.equal(book.title,'Dapur Vibe Coder');assert.equal(book.cover,'Dapur_Vibe_Coder_Mockup.jpg');for(const doc of [home,detail,read('baca.html')]){assert(!/Versi 4\.0|Buku Pintar Vibe Coder/.test(doc));}for(const name of ['Dapur_Vibe_Coder_Sampul.jpg','Dapur_Vibe_Coder_Mockup.jpg','Dapur_Vibe_Coder.pdf','Dapur_Vibe_Coder.epub'])assert(fs.existsSync(path.join(root,name)),name);for(const ext of ['pdf','epub'])assert.deepEqual(fs.readFileSync(path.join(root,'Dapur_Vibe_Coder.'+ext)),fs.readFileSync(path.join(root,'Buku_Pintar_Vibe_Coder_Edisi1.'+ext)));assert(rss.includes('length="'+fs.statSync(path.join(root,'edisi-pengembangan/Dapur_Vibe_Coder.pdf')).size+'"'));});

test('only current editions are promoted; original assets remain immutable',()=>{const crypto=require('node:crypto');const manifest=JSON.parse(read('edisi-pengembangan/manifest.json'));assert.equal(manifest.status,'published');for(const [file,sha] of Object.entries(manifest.protected_original_sha256)){assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,file))).digest('hex'),sha);}for(const b of catalog.books){for(const file of Object.values(b.downloads)){assert(file.startsWith('edisi-pengembangan/'));if(catalog.books.indexOf(b)<12)assert(home.includes('href="'+file+'"'));assert(read(b.detailUrl).includes('href="'+file+'"'));}assert(!read(b.readerUrl).includes('Anda sedang membuka edisi sebelumnya'));}assert(!home.includes('id="edisi-pengembangan"'));assert(!home.includes('Pratinjau publik'));assert(!home.includes('/releases/download/dapur-vibe-coder/'));});

test('GA4 consent pilot: no load before consent, canonical params, path gate, chapter dedupe',()=>{
 const src=read('js/analytics.js');
 const boot=(pathname='/buku-pintar-vibe-coder/baca.html',choice=null,referrer='https://example.com/',search='?private=secret',hash='#bagian-1')=>{
  const handlers={},scripts=[],nodes={};for(const id of ['analyticsPreferences','analyticsStatus','analyticsAccept','analyticsReject'])nodes[id]={addEventListener:(n,f)=>handlers[id]=f};
  const win={},doc={referrer,cookie:'',getElementById:id=>nodes[id],createElement:()=>({}),head:{append:s=>scripts.push(s)},addEventListener:(n,f)=>handlers[n]=f};
  let stored=choice;const location={protocol:'https:',hostname:'cuan74468-ux.github.io',origin:'https://cuan74468-ux.github.io',pathname,search,hash,reload(){}};const history={state:null,replaceState:(s,t,v)=>{const u=new URL(v,location.origin);location.search=u.search;location.hash=u.hash}};const context={window:win,document:doc,location,history,localStorage:{getItem:()=>stored,setItem:(k,v)=>{stored=v}},URL,Date};
  vm.runInNewContext(src,context);return {win,handlers,scripts,nodes,location};
 };
 const t=boot();assert.equal(t.scripts.length,0);t.win.DVCAnalytics.chapter(1);t.handlers.analyticsAccept();assert.equal(t.scripts.length,1);assert.equal(t.location.search,'');assert.equal(t.location.hash,'#bagian-1');
 t.win.DVCAnalytics.chapter(1);t.win.DVCAnalytics.chapter(2);const events=t.win.dataLayer.filter(a=>a[0]==='event');assert.deepEqual(Array.from(events,a=>a[1]),['page_view','reader_open','chapter_view','chapter_view']);assert.equal(events[0][2].page_referrer,'https://example.com/');assert(!JSON.stringify(events).includes('secret'));
 t.handlers.analyticsReject();t.win.DVCAnalytics.chapter(3);assert.equal(t.win.dataLayer.filter(a=>a[0]==='event').length,4);assert.equal(boot('/other/','yes').scripts.length,0);assert.equal(boot('/buku-pintar-vibe-coder/baca.html','yes','https://example.com/private?secret=abc').scripts.length,0);assert.equal(boot('/buku-pintar-vibe-coder/baca.html','yes','https://example.com/private').scripts.length,0);
 for(const p of ['index.html','baca.html','buku-pintar-vibe-coder-edisi-1.html']){const s=read(p);assert.equal((s.match(/js\/analytics\.js/g)||[]).length,1);assert(s.includes('analyticsReject'));}
});

test('SEO canonical metadata, public FAQ, Book schema and sitemap are consistent',()=>{
 const base='https://cuan74468-ux.github.io/buku-pintar-vibe-coder/';
 const pages=['index.html','buku-pintar-vibe-coder-edisi-1.html','baca.html'];
 const titles=new Set();
 for(const p of pages){const s=read(p),url=p==='index.html'?base:base+p;
  const title=s.match(/<title>([^<]+)<\/title>/)[1];assert(title.length<=60);assert(!titles.has(title));titles.add(title);
  assert.equal((s.match(/<h1(?:\s|>)/g)||[]).length,1);
  assert.equal((s.match(/rel="canonical"/g)||[]).length,1);assert(s.includes('rel="canonical" href="'+url+'"'));assert(s.includes('property="og:url" content="'+url+'"'));
  for(const key of ['og:locale','og:site_name','og:image:alt','twitter:card','twitter:title','twitter:description','twitter:image'])assert(s.includes(key),key);
  assert(!/name="robots" content="[^"]*noindex/.test(s));assert(read('sitemap.xml').includes('<loc>'+url+'</loc>'));
 }
 const schemas=JSON.parse(detail.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1])['@graph'];
 const book=schemas.find(x=>x['@type']==='Book'),faq=schemas.find(x=>x['@type']==='FAQPage');
 assert.equal(book.name,catalog.books[0].title);assert.equal(book.datePublished,catalog.books[0].publishedAt);assert.equal(book.isAccessibleForFree,true);
 assert.equal(faq.mainEntity.length,5);for(const q of faq.mainEntity){assert(detail.includes('<summary>'+q.name+'</summary>'));assert(detail.includes(q.acceptedAnswer.text));}
 assert(read('robots.txt').includes('Sitemap: '+base+'sitemap.xml'));
 assert([...read('sitemap.xml').matchAll(/<loc>/g)].length>=10);
 assert(detail.includes('https://cuan74468-ux.github.io/bakso-len-1-menu/'));
});

test('local relevance is visible and truthful; national book access preserved',()=>{assert(home.includes('Pustaka Digital Linggau AI Studio | Koleksi Digital'));assert(home.includes('Linggau AI Studio di Lubuklinggau'));assert(detail.includes('Lubuklinggau, Sumatera Selatan'));assert(detail.includes('maupun seluruh Indonesia'));assert(detail.includes('Gratis Rp0'));const schema=JSON.parse(detail.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);assert(!schema['@graph'].some(x=>x['@type']==='LocalBusiness'||x['@type']==='Restaurant'));});

test('web derivatives are present, hash verified and originals preserved',()=>{const crypto=require('node:crypto');const manifest=JSON.parse(read('assets/web/manifest.json'));for(const [name,info] of Object.entries(manifest)){const bytes=fs.readFileSync(path.join(root,'assets/web',name));assert.equal(bytes.length,info.bytes);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),info.sha256);}assert(home.includes('assets/web/mockup.webp'));assert(detail.includes('assets/web/mockup.webp'));assert(read('baca.html').includes('edisi-pengembangan/Dapur_Vibe_Coder.epub'));assert(read('js/reader.js').includes('dataset.reader'));});


test('public library does not link to unreleased membership',()=>{for(const p of ['index.html','baca.html','buku-pintar-vibe-coder-edisi-1.html'])assert(!read(p).includes('ngulik-digital-member/'));});


test('Studio brand replaces the generic book icon on all pages',()=>{for(const p of ['index.html','baca.html','buku-pintar-vibe-coder-edisi-1.html']){const html=read(p);assert.match(html,/<span class="logo-icon"><img src="assets\/web\/linggau-ai-logo\.webp"/);assert.match(html,/<link rel="icon" href="assets\/web\/linggau-ai-logo\.webp"/);assert(!html.includes('<span class="logo-icon"><svg'));}});

test('first twelve published titles have static fallback; all books have RSS',()=>{for(const b of catalog.books.slice(0,12)){assert(home.includes('data-book-id="'+b.id+'"'));for(const f of Object.values(b.downloads))assert(home.includes('href="'+f+'"'));}for(const b of catalog.books)assert(rss.includes(b.id));});

test('catalog parity and canonical authors for all books',()=>{for(const b of catalog.books){assert.equal(typeof b.author,'string');assert(b.author.trim());assert(b.detailUrl&&b.readerUrl);if(catalog.books.indexOf(b)<12){assert(home.includes('href="'+b.detailUrl+'"'));assert(home.includes('href="'+b.readerUrl+'"'));}for(const p of [b.detailUrl,b.readerUrl]){const s=read(p);assert(s.includes(b.title));assert(s.includes('css/site.css'));assert(read('sitemap.xml').includes(p));}if(b.id!=='buku-pintar-vibe-coder-edisi-1'){assert(read(b.readerUrl).includes('data-book="'+b.id+'"'));assert(read(b.detailUrl).includes(b.author));assert(read(b.detailUrl).includes('href="'+b.readerUrl+'"'));}}assert(libraryJS.includes('safeFile(book.readerUrl)'));});

test('registration is the only public entry point for Chapter 1',()=>{const data=JSON.parse(read('data/resources.json'));assert.equal(data.resources.find(x=>x.id==='chapter-1-registration').url,"https://docs.google.com/forms/d/e/1FAIpQLSfzESJyEBbfKCbc8-xBmmF4muhKqjSzf9E40__3sTAUe01NOA/viewform");for(const s of [home,detail]){const section=s.match(/<section id="chapter-1"[\s\S]*?<\/section>/)[0];assert.equal((section.match(/<a /g)||[]).length,1);assert(section.includes(data.resources.find(x=>x.id==='chapter-1-registration').url));}});

test('SEO coverage: canonical, crawlable guides and accurate structured data',()=>{const base='https://cuan74468-ux.github.io/buku-pintar-vibe-coder/',paths=["index.html","buku-pintar-vibe-coder-edisi-1.html","modal-nekat.html","tekor.html","baca.html","modal-nekat-baca.html","tekor-baca.html","panduan-belajar-ai-membuat-aplikasi.html","panduan-memulai-usaha-kuliner.html","panduan-rekonsiliasi-stok-kas-umkm.html"];const titles=new Set();for(const p of paths){const s=read(p),url=p==='index.html'?base:base+p;assert.equal((s.match(/rel="canonical"/g)||[]).length,1,p);assert(s.includes('rel="canonical" href="'+url+'"'));assert.equal((s.match(/<h1(?:\s|>)/g)||[]).length,1,p);const t=s.match(/<title>([^<]+)<\/title>/)[1];assert(!titles.has(t),p);titles.add(t);assert(read('sitemap.xml').includes('<loc>'+url+'</loc>'));for(const m of s.matchAll(/<script type="application\/ld\+json">([^<]+)<\/script>/g))JSON.parse(m[1]);}for(const p of ["panduan-belajar-ai-membuat-aplikasi.html","panduan-memulai-usaha-kuliner.html","panduan-rekonsiliasi-stok-kas-umkm.html"]){const s=read(p);assert(home.includes('href="'+p+'"'));assert(s.includes('Noferi (Ferry)'));assert(s.includes('Lubuklinggau'));assert(!s.includes('classroom.google.com'));}for(const b of catalog.books.filter(b=>!b.generated)){const s=read(b.detailUrl);assert(s.includes('https://cuan74468-ux.github.io/#ferry'));assert(s.includes('https://cuan74468-ux.github.io/#studio'));for(const d of Object.values(b.downloads))assert(s.includes(base+d));}const g=JSON.parse(home.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1])['@graph'];assert.equal(g.find(x=>x['@type']==='ItemList').itemListElement.length,Math.min(12,catalog.books.filter(b=>b.status==='published').length));});

test('published edition manifest matches catalog and actual PDF/EPUB bytes',()=>{
  const crypto=require('node:crypto');
  const manifest=JSON.parse(read('edisi-pengembangan/manifest.json'));
  const published=catalog.books.filter(b=>b.status==='published');
  assert.equal(manifest.books.length,published.length);
  assert.equal(new Set(manifest.books.map(b=>b.slug)).size,manifest.books.length);
  for(const book of published){
    const entries=manifest.books.filter(b=>b.title===book.title);
    assert.equal(entries.length,1,book.title+' must have exactly one active manifest entry');
    const entry=entries[0];
    assert.equal(entry.status,'published',book.title);
    assert.equal(entry.reader,book.readerUrl,book.title);
    assert.equal(entry.pages,book.pages,book.title);
    assert.deepEqual(entry.downloads,book.downloads,book.title);
    for(const ext of ['pdf','epub']){
      const file=entry.downloads[ext];
      assert.match(file,/^edisi-pengembangan\/[A-Za-z0-9_-]+\.(pdf|epub)$/);
      const bytes=fs.readFileSync(path.join(root,file));
      assert.match(entry.sha256[ext],/^[a-f0-9]{64}$/);
      assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),entry.sha256[ext],file);
      assert.equal(bytes.subarray(0,ext==='pdf'?5:4).toString('hex'),ext==='pdf'?'255044462d':'504b0304',file+' format signature');
    }
  }
});

test('all production JavaScript parses and every public resource resolves locally where applicable',()=>{
  for(const name of fs.readdirSync(path.join(root,'js')).filter(n=>n.endsWith('.js'))){
    new vm.Script(read('js/'+name),{filename:'js/'+name});
  }
  for(const book of catalog.books.filter(b=>b.status==='published')){
    for(const file of [book.readerUrl,book.detailUrl,book.cover,...Object.values(book.downloads)]){
      assert.equal(typeof file,'string');
      assert(!path.isAbsolute(file)&&!file.split('/').includes('..'),file);
      assert(fs.statSync(path.join(root,file)).isFile(),file);
    }
  }
});

 test('catalog handles 100, 500 and 1000 books with bounded pages and filters',()=>{
 const sandbox={window:{},document:{querySelector:k=>k==='#booksGrid'?{}:null},fetch:async()=>{throw Error('offline')},Intl};vm.runInNewContext(libraryJS,sandbox);const api=sandbox.window.LINGGAU_LIBRARY;
 for(const size of [100,500,1000]){const all=Array.from({length:size},(_,i)=>({...catalog.books[0],id:'sample-'+i,title:'Judul '+String(i).padStart(4,'0'),category:i%2?'AI':'Bisnis'}));const valid=api.validate({...catalog,books:all}).books;let p=api.selectPage(valid,'','AI','title',99999);assert.equal(p.total,size/2);assert(p.items.length<=12);assert.equal(p.current,Math.ceil(size/2/12));p=api.selectPage(valid,'Judul 0001','','title',1);assert.equal(p.total,1);assert.equal(p.items[0].id,'sample-1');assert.equal(api.selectPage(valid,'not-found').total,0);}
});

test('publication output is deterministic and catalog covers all registries',()=>{const {execFileSync}=require('node:child_process');execFileSync(process.execPath,['tools/publish-library.cjs','--check'],{cwd:root});const all=JSON.parse(read('data/catalog.json'));assert.equal(all.items.length,catalog.books.length+JSON.parse(read('data/resources.json')).resources.length+JSON.parse(read('data/guides.json')).guides.length);assert.equal(new Set(all.items.map(x=>x.id)).size,all.items.length);assert(read('koleksi.html').includes('id="allResults"'));});

test('reader uses metadata-driven optimized archive path and bounded safe raster images',()=>{const r=read('js/reader.js');assert(r.includes('MAX_ARCHIVE')&&r.includes('MAX_TOTAL'));assert(r.includes('rasterMime')&&r.includes('URL.revokeObjectURL'));for(const b of catalog.books.filter(x=>!x.generated))assert(read(b.readerUrl).includes('assets/readers/'+b.id+'.zip'));});

test('unified catalog filters bound 1000 mixed items and reject unsafe links',()=>{const apiSandbox={window:{},document:{getElementById:id=>['allResults','allError'].includes(id)?{}:null},fetch:async()=>{throw Error('offline')},URL,Intl};vm.runInNewContext(read('js/catalog.js'),apiSandbox);const api=apiSandbox.window.LINGGAU_CATALOG;const data=Array.from({length:1000},(_,i)=>({id:'test-'+i,type:i%2?'class':'app',title:'Materi '+i,description:'Latihan',category:'AI',url:'https://cuan74468-ux.github.io/test/'}));const items=api.validate({schemaVersion:1,items:data});const page=api.select(items,'','app','AI',1000);assert.equal(page.count,500);assert.equal(page.current,42);assert(page.items.length<=12);assert.throws(()=>api.validate({schemaVersion:1,items:[{...data[0],url:'javascript:alert(1)'}]}));});

test('CMS export preserves published IDs and protects private/draft data',()=>{
 const {exportSnapshot}=require('../tools/export-cms.cjs');
 const previous={books:catalog,resources:JSON.parse(read('data/resources.json')),guides:JSON.parse(read('data/guides.json')),manifest:JSON.parse(read('edisi-pengembangan/manifest.json'))};
 const snapshot={koleksi:[['ID','Jenis','Judul','Subjudul','Ringkasan','Penulis / pengelola','Kategori','Tanggal terbit','Tanggal diperbarui','Status','Hak publikasi','Privasi','URL tujuan','Perlu akun','Lisensi','Versi','Petunjuk']],aset:[['ID aset','ID koleksi','Peran','Lokasi publik','SHA-256','Byte','Status']],edisi:[['ID edisi','ID koleksi','Versi','Halaman','URL detail','URL baca','Tanggal diperbarui','Halaman otomatis','Status']]};
 for(const b of catalog.books){const m=previous.manifest.books.find(x=>x.reader===b.readerUrl);snapshot.koleksi.push([b.id,'ebook',b.title,b.subtitle,b.summary,b.author,b.category,b.publishedAt,b.updatedAt,'PUBLISHED','APPROVED','APPROVED',b.detailUrl,'Tidak','','','']);snapshot.edisi.push([b.id+'-aktif',b.id,'Aktif',b.pages,b.detailUrl,b.readerUrl,b.updatedAt,b.generated?'Ya':'Tidak','PUBLISHED']);for(const [role,p,sha] of [['cover',b.cover,''],['card_cover',b.cardCover,''],['reader_cover',b.readerCover,''],['epub_cover_path',b.coverPath,''],['pdf',b.downloads.pdf,m.sha256.pdf],['epub',b.downloads.epub,m.sha256.epub]])snapshot.aset.push([b.id+'-'+role,b.id,role,p,sha,'','PUBLISHED']);}
 for(const x of previous.resources.resources)snapshot.koleksi.push([x.id,x.type,x.title,'',x.description,'Linggau AI Studio',x.category,x.publishedAt,x.publishedAt,'PUBLISHED','APPROVED','APPROVED',x.url,x.requiresAccount?'Ya':'Tidak','','','']);
 for(const g of previous.guides.guides)snapshot.koleksi.push([g.id,'article',g.title,'',g.description,'Linggau AI Studio',g.category,g.publishedAt,g.publishedAt,'PUBLISHED','APPROVED','APPROVED',g.url,'Tidak','','','']);
 snapshot.koleksi.push(['unpublished-test','template','DO NOT EXPORT PRIVATE CANARY','','PRIVATE CANARY','Owner','AI','2026-11-30','2026-11-30','DRAFT','PENDING','PENDING','https://private.example/secret','Tidak','','','']);
 const result=exportSnapshot(snapshot,previous,'2026-11-30');assert.deepEqual(result.books.books.map(x=>x.id),catalog.books.map(x=>x.id));assert.equal(result.manifest.books.length,catalog.books.length);assert(!JSON.stringify(result).includes('PRIVATE CANARY'));assert.deepEqual(result.manifest.protected_original_sha256,previous.manifest.protected_original_sha256);const bad=structuredClone(snapshot);bad.koleksi[1][9]='DRAFT';assert.throws(()=>exportSnapshot(bad,previous,'2026-11-30'),/tidak boleh hilang/);
});

test('Portal UMKM Juara uses the exact owner-approved external URL',()=>{const d=JSON.parse(read('data/catalog.json'));const item=d.items.find(x=>x.id==='portal-umkm-juara');assert.equal(item.type,'app');assert.equal(item.url,"https://website-portal-umkm-juara-git-main-potal-umkm-juara.vercel.app/dashboard");assert(read('koleksi.html').includes(item.url));assert(!home.includes('href="'+item.url+'"'));});

test('platform home identity and invitation are not restricted to one book or topic',()=>{assert(home.includes('<h1>Ruang Belajar dan Berbagi untuk Semua</h1>'));assert(home.includes('Saya Ferry (Noferi), pendiri Linggau AI Studio'));assert(home.includes('saya mengajak siapa saja untuk terus belajar'));assert(!home.includes('Dapur Vibe Coder mengajak'));assert(!home.includes('Pustaka Digital Gratis untuk AI dan UMKM'));});

test('public copy matches catalog, edition manifest, detail metadata, guide titles and static fallback',()=>{const items=JSON.parse(read('data/catalog.json')).items,manifest=JSON.parse(read('edisi-pengembangan/manifest.json'));const forbidden=/\bWarung Sore\b|\bRani, modal kerja\b/i;for(const item of items){assert(!forbidden.test(item.description),item.id);assert(read('koleksi.html').includes(item.description.replace(/&/g,'&amp;')));if(item.type==='ebook'){const book=catalog.books.find(b=>b.id===item.id);assert.equal(item.description,book.summary);assert.equal(manifest.books.find(b=>b.reader===book.readerUrl).summary,book.summary);assert(home.includes(book.summary));assert(rss.includes(book.summary));assert(read(book.detailUrl).includes('<meta name="description" content="'+book.summary+'"'));}if(item.type==='article'){const page=read(item.url);assert(page.includes(item.title));assert(page.includes('<meta name="description" content="'+item.description+'"'));assert(home.includes(item.description));assert(rss.includes(item.description));}}});
