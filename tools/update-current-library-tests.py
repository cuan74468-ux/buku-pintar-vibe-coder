from pathlib import Path as P
import json
p=P('tests/site.test.cjs');s=p.read_text()
s=s.replace('assert(detail.split(\'href="https://github.com/cuan74468-ux/buku-pintar-vibe-coder/releases/download/dapur-vibe-coder/\'+name+\'" download\').length-1>=2);','assert(detail.split(\'href="edisi-pengembangan/\'+name+\'" download\').length-1>=2);')
s=s.replace("assert.equal(catalog.books[0].publishedAt,'2026-11-04');","assert.equal(catalog.books[0].publishedAt,'2026-11-29');")
s=s.replace("assert(home.includes('Dapur_Vibe_Coder_Mockup.jpg')&&detail.includes('Dapur_Vibe_Coder_Mockup.jpg'));","assert(home.includes('assets/web/mockup.webp')&&detail.includes('assets/web/mockup.webp'));")
s=s.replace("assert(rss.includes('length=\"'+fs.statSync(path.join(root,'Dapur_Vibe_Coder.pdf')).size+'\"'));","assert(rss.includes('length=\"'+fs.statSync(path.join(root,'edisi-pengembangan/Dapur_Vibe_Coder.pdf')).size+'\"'));")
a=s.index("test('all visible ebook downloads");b=s.index("\ntest(",a+1)
s=s[:a]+"""test('only current editions are promoted; original assets remain immutable',()=>{const crypto=require('node:crypto');const manifest=JSON.parse(read('edisi-pengembangan/manifest.json'));assert.equal(manifest.status,'published');for(const [file,sha] of Object.entries(manifest.protected_original_sha256)){assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,file))).digest('hex'),sha);}for(const b of catalog.books){for(const file of Object.values(b.downloads)){assert(file.startsWith('edisi-pengembangan/'));assert(home.includes('href="'+file+'"'));assert(read(b.detailUrl).includes('href="'+file+'"'));}assert(!read(b.readerUrl).includes('Anda sedang membuka edisi sebelumnya'));}assert(!home.includes('id="edisi-pengembangan"'));assert(!home.includes('Pratinjau publik'));assert(!home.includes('/releases/download/dapur-vibe-coder/'));});
"""+s[b:]
s=s.replace("assert.equal([...read('sitemap.xml').matchAll(/<loc>/g)].length,10);","assert.equal([...read('sitemap.xml').matchAll(/<loc>/g)].length,7);")
s=s.replace("assert(home.includes('eBook AI Gratis dari Lubuklinggau'));","assert(home.includes('Pustaka Digital | Linggau AI Studio'));")
s=s.replace("assert(read('js/reader.js').includes('assets/web/reader-content.zip'));","assert(read('js/reader.js').includes('edisi-pengembangan/Dapur_Vibe_Coder.epub'));")
s=s.replace("for(const b of catalog.books.slice(1)){assert(!b.edition);","for(const b of catalog.books){assert(!b.edition);")
p.write_text(s)
p=P('tests/library-browser.cjs');s=p.read_text()
s=s.replace("'+id+'.'+ext+'","edisi-pengembangan/'+id+'.'+ext+'").replace("fs.readFileSync(id+'.'+ext)","fs.readFileSync('edisi-pengembangan/'+id+'.'+ext)")
s=s.replace('https://github.com/cuan74468-ux/buku-pintar-vibe-coder/releases/download/dapur-vibe-coder/','edisi-pengembangan/').replace('fs.readFileSync(name)','fs.readFileSync(\'edisi-pengembangan/\'+name)')
s=s.replace("assert.equal(await p.locator('#chapter-1 a.resource').count(),3);","assert.equal(await p.locator('#chapter-1 a.resource').count(),3);assert.equal(await p.locator('#booksGrid .library-book .library-cover img').count(),3);assert.equal(await p.locator('#edisi-pengembangan').count(),0);assert.ok(await p.locator('#booksGrid .library-cover img').evaluateAll(imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)));")
p.write_text(s)
