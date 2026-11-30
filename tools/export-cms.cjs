'use strict';
/* Explicit allowlist export. Input is private; never commit the input snapshot. */
const fs=require('node:fs'),path=require('node:path');
function exportSnapshot(snapshot, previous, today){
 const ok=(x,msg)=>{if(!x)throw Error(msg)};
 const date=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x+'T00:00:00Z').toISOString().slice(0,10)===x;
 const id=x=>typeof x==='string'&&/^[a-z0-9][a-z0-9-]{2,89}$/.test(x);
 const local=x=>typeof x==='string'&&/^[A-Za-z0-9._/-]+$/.test(x)&&!x.startsWith('/')&&!x.split('/').some(s=>!s||s==='.'||s==='..');
 const safe=x=>local(x)||typeof x==='string'&&/^https:\/\/(?:docs\.google\.com|drive\.google\.com|(?:www\.)?youtube\.com|youtu\.be|cuan74468-ux\.github\.io|github\.com|website-portal-umkm-juara-git-main-potal-umkm-juara\.vercel\.app)\/[^\s<>"'\\]*$/.test(x)&&!/[?&](?:token|key|access_token|password)=/i.test(x);
 const nonempty=x=>typeof x==='string'&&x.trim()&&x.length<=5000;
 const headers={koleksi:["ID","Jenis","Judul","Subjudul","Ringkasan","Penulis / pengelola","Kategori","Tanggal terbit","Tanggal diperbarui","Status","Hak publikasi","Privasi","URL tujuan","Perlu akun","Lisensi","Versi","Petunjuk"],aset:["ID aset","ID koleksi","Peran","Lokasi publik","SHA-256","Byte","Status"],edisi:["ID edisi","ID koleksi","Versi","Halaman","URL detail","URL baca","Tanggal diperbarui","Halaman otomatis","Status"]};
 function read(name){const rows=snapshot[name];ok(Array.isArray(rows)&&JSON.stringify(rows[0])===JSON.stringify(headers[name]),'Header CMS berubah: '+name);return rows.slice(1).filter(row=>row.some(v=>String(v??'').trim())).map(row=>Object.fromEntries(headers[name].map((key,i)=>[key,String(row[i]??'').trim()])));}
 ok(date(today),'Tanggal ekspor tidak valid');
 const collection=read('koleksi'),assets=read('aset'),editions=read('edisi');
 const allIds=new Set();for(const x of collection){ok(id(x.ID)&&!allIds.has(x.ID),'ID koleksi invalid/duplikat: '+x.ID);allIds.add(x.ID);}
 const approved=collection.filter(x=>x.Status==='PUBLISHED'&&x['Hak publikasi']==='APPROVED'&&x.Privasi==='APPROVED');
 const approvedIds=new Set(approved.map(x=>x.ID));
 for(const x of [...previous.books.books,...previous.resources.resources,...previous.guides.guides])ok(approvedIds.has(x.id),'Materi publik tidak boleh hilang tanpa alur penarikan: '+x.id);
 const books=[],resources=[],guides=[],manifest=[];
 const priorBooks=new Map(previous.books.books.map(b=>[b.id,b])),priorRes=new Map(previous.resources.resources.map(x=>[x.id,x])),priorManifest=new Map(previous.manifest.books.map(x=>[x.id||x.slug,x]));
 for(const x of approved){
  ok(nonempty(x.Judul)&&nonempty(x.Ringkasan)&&nonempty(x.Kategori)&&date(x['Tanggal terbit'])&&date(x['Tanggal diperbarui'])&&x['Tanggal terbit']<=today,'Metadata belum lengkap '+x.ID);
  const b={id:x.ID,title:x.Judul,category:x.Kategori,publishedAt:x['Tanggal terbit'],status:'published'};
  if(x.Jenis==='ebook'){
   const ed=editions.filter(e=>e['ID koleksi']===x.ID&&e.Status==='PUBLISHED');ok(ed.length===1,'Harus tepat satu edisi aktif '+x.ID);
   const e=ed[0],pages=Number(e.Halaman);ok(Number.isInteger(pages)&&pages>0&&date(e['Tanggal diperbarui']),'Edisi invalid '+x.ID);
   const role=(kind)=>{const matches=assets.filter(a=>a['ID koleksi']===x.ID&&a.Peran===kind&&a.Status==='PUBLISHED');ok(matches.length===1&&local(matches[0]['Lokasi publik']),'Aset invalid '+x.ID+' '+kind);return matches[0];};
   const pdf=role('pdf'),epub=role('epub'),cover=role('cover'),card=role('card_cover'),readerCover=role('reader_cover'),coverPath=role('epub_cover_path');
   ok(/^[a-f0-9]{64}$/.test(pdf['SHA-256'])&&/^[a-f0-9]{64}$/.test(epub['SHA-256'])&&pdf['Lokasi publik'].endsWith('.pdf')&&epub['Lokasi publik'].endsWith('.epub'),'Checksum atau tipe file tidak valid '+x.ID);
   ok(nonempty(x.Subjudul)&&nonempty(x['Penulis / pengelola'])&&local(e['URL detail'])&&local(e['URL baca']),'Metadata buku tidak lengkap '+x.ID);
   const old=priorBooks.get(x.ID),generated=e['Halaman otomatis']==='Ya';
   if(old)ok(e['URL detail']===old.detailUrl&&e['URL baca']===old.readerUrl,'URL lama harus dipertahankan '+x.ID);
   else ok(generated&&e['URL detail']==='buku-'+x.ID+'.html'&&e['URL baca']==='baca-'+x.ID+'.html','URL buku baru tidak sesuai '+x.ID);
   const book={...old,...b,subtitle:x.Subjudul,summary:x.Ringkasan,author:x['Penulis / pengelola'],cover:cover['Lokasi publik'],cardCover:card['Lokasi publik'],readerCover:readerCover['Lokasi publik'],coverPath:coverPath['Lokasi publik'],detailUrl:e['URL detail'],readerUrl:e['URL baca'],downloads:{pdf:pdf['Lokasi publik'],epub:epub['Lokasi publik']},pages,type:'ebook',updatedAt:e['Tanggal diperbarui']};
   if(generated)book.generated=true;else delete book.generated;
   books.push(book);
   const oldEntry=previous.manifest.books.find(m=>m.reader===book.readerUrl);
   manifest.push({...oldEntry,title:book.title,slug:oldEntry?.slug||book.id,status:'published',reader:book.readerUrl,cover:book.readerCover,summary:book.summary,downloads:book.downloads,pages,sha256:{pdf:pdf['SHA-256'],epub:epub['SHA-256']}});
  }else if(x.Jenis==='article'){
   ok(local(x['URL tujuan'])&&x['URL tujuan'].endsWith('.html'),'Panduan harus berupa halaman publik '+x.ID);
   guides.push({...b,description:x.Ringkasan,url:x['URL tujuan']});
  }else{
   ok(['class-registration','course','video','template','application','document','audio','product'].includes(x.Jenis)&&safe(x['URL tujuan']),'Jenis/URL publik tidak valid '+x.ID);
   const prior=priorRes.get(x.ID);
   if(prior?.type==='class-registration')ok(prior.url===x['URL tujuan'],'Tautan pendaftaran yang sudah aktif memerlukan audit terpisah');
   resources.push({...b,type:x.Jenis,description:x.Ringkasan,url:x['URL tujuan'],access:'free',requiresAccount:x['Perlu akun']==='Ya'});
  }
 }
 return {books:{schemaVersion:1,lastUpdated:today,books},resources:{schemaVersion:1,lastUpdated:today,resources},guides:{schemaVersion:1,guides},manifest:{...previous.manifest,status:'published',date:today,books:manifest}};
}
if(require.main===module){const [input,output,date]=process.argv.slice(2);if(!input||!output||!date)throw Error('Usage: node tools/export-cms.cjs PRIVATE_SNAPSHOT.json OUTPUT_DIRECTORY YYYY-MM-DD');const root=path.resolve(__dirname,'..');const load=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));const prev={books:load('data/books.json'),resources:load('data/resources.json'),guides:load('data/guides.json'),manifest:load('edisi-pengembangan/manifest.json')};const result=exportSnapshot(JSON.parse(fs.readFileSync(input,'utf8')),prev,date);fs.mkdirSync(output,{recursive:true});for(const [name,value] of Object.entries(result))fs.writeFileSync(path.join(output,name+'.json'),JSON.stringify(value,null,2)+'\n');console.log('PASS exported approved public metadata to review directory; no repository mutation');}
module.exports={exportSnapshot};
