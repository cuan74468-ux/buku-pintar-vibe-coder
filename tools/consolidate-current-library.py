"""One current edition per title; original release assets stay immutable."""
from pathlib import Path
import re,json,html,hashlib,zipfile,copy,runpy
from lxml import etree as E
import fitz
P=Path
date='2026-11-29';base='https://cuan74468-ux.github.io/buku-pintar-vibe-coder/'
def read(p):return P(p).read_text()
def write(p,s):P(p).write_text(s,encoding='utf-8')
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
def remove_banner(s):
    return re.sub(r'<p class="muted"><strong>Revisi baru tersedia\.</strong>.*?</p>','',s,flags=re.S)
def nav(s):
    return s.replace('href="./#chapter-1">Chapter 1','href="./#chapter-1">Belajar').replace('href="#chapter-1">Chapter 1','href="#chapter-1">Belajar')
m=json.loads(read('edisi-pengembangan/manifest.json'))
protected=m['protected_original_sha256']
assert all(sha(p)==h for p,h in protected.items())
# Load renderer from the already verified build script without executing its top-level generation.
src=read('tools/build-storytelling-preview.py'); prefix=src[:src.index("report={'baseline':BASE")]
ctx={'__name__':'__main__'};exec(compile(prefix,'renderer','exec'),ctx)
ctx['STYLE']=ctx['STYLE'].replace("NASKAH KERJA — BELUM TERBIT","Noferi (Ferry) · Linggau AI Studio")
catalog=json.loads(read('data/books.json'));catalog['lastUpdated']=date
by_slug={b['slug']:b for b in m['books']}
for item in catalog['books']:
    slug='dapur-vibe-coder' if item['id']=='buku-pintar-vibe-coder-edisi-1' else item['id']
    book=by_slug[slug]; pdf=book['downloads']['pdf'];epub=book['downloads']['epub']
    with zipfile.ZipFile(epub) as z:
        op='EPUB/content.opf'; tp='EPUB/text/title_page.xhtml';package=E.fromstring(z.read(op)); t=E.fromstring(z.read(tp))
        title=package.xpath('//*[local-name()="title"]')[0];title.text=book['title']
        section=t.xpath('//*[local-name()="section"]')[0]
        note=[n for n in section if (n.text or '').startswith('Edisi Pengembangan — Pratinjau Publik')]
        assert len(note)==1
        note[0].text='Diperbarui 29 November 2026 · Linggau AI Studio'
        for n in section.xpath('./*[local-name()="p"][@class="date"]'):n.text=date
        for n in section.xpath('./*[local-name()="p"][@class="author"]'):n.text='Noferi (Ferry)'
        for n in package.xpath('//*[local-name()="creator"]'):n.text='Noferi (Ferry)'
        changes={op:E.tostring(package,encoding='utf-8',xml_declaration=True),tp:E.tostring(t,encoding='utf-8',xml_declaration=True)}
        tmp=P(epub+'.tmp')
        with zipfile.ZipFile(tmp,'w') as w:
            for info in z.infolist():w.writestr(copy.copy(info),changes.get(info.filename,z.read(info.filename)))
        with zipfile.ZipFile(tmp) as w:
            assert w.testzip() is None
            assert all(w.read(k)==z.read(k) for k in z.namelist() if k not in changes)
    tmp.replace(epub)
    ctx['proof'](P(epub),P(pdf))
    with fitz.open(pdf) as doc:
        pages=len(doc)
        assert all(not (v[6]==0 and (v[0]<-1 or v[2]>p.rect.width+1 or v[1]<-1 or v[3]>p.rect.height+1)) for p in doc for v in p.get_text('blocks'))
        assert all('PRATINJAU PUBLIK' not in p.get_text().upper() for p in doc)
    item['downloads']=book['downloads'];item['publishedAt']=date;item.pop('edition',None)
    item['pages']=pages;item['type']='ebook';item['summary']=book['summary'];item['updatedAt']=date
    # Canonical reader and detail URLs now always open the current edition.
    current=book['previousReader']; detail=book['previousDetail']; alias=book['reader']
    s=nav(remove_banner(read(current)))
    s=s.replace('js/reader.js?v=20261128-multibook','js/reader.js?v=20261129-current')
    s=s.replace('Pembaca online · isi EPUB asli','Pembaca online · '+str(pages)+' halaman PDF')
    s=s.replace('<span class="eyebrow">Edisi 1</span>','<span class="eyebrow">Noferi (Ferry)</span>')
    s=s.replace('Sampul Dapur Vibe Coder Edisi 1','Sampul Dapur Vibe Coder').replace('Edisi 1','Diperbarui 29 November 2026')
    for ext,new in book['downloads'].items():
        old=P(new).name
        s=s.replace('https://github.com/cuan74468-ux/buku-pintar-vibe-coder/releases/download/dapur-vibe-coder/'+old,new).replace('href="'+old+'"','href="'+new+'"')
    s=s.replace('Memuat isi EPUB asli.','Memuat isi buku.')
    write(current,s)
    # Preserve old preview URLs as canonical aliases, including the chapter fragment.
    write(alias,'<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="'+base+current+'"><meta http-equiv="refresh" content="0;url='+current+'"><title>'+html.escape(book['title'])+'</title></head><body><p><a href="'+current+'">Buka buku</a></p><script>location.replace('+json.dumps(current)+'+location.hash)</script></body></html>')
    s=nav(remove_banner(read(detail)))
    s=s.replace('Sampul Dapur Vibe Coder Edisi 1','Sampul Dapur Vibe Coder').replace('Dapur Vibe Coder Edisi 1','Dapur Vibe Coder')
    s=s.replace('Noferi (Ferry) · Edisi 1 · 4 November 2026 · 63 halaman PDF','Noferi (Ferry) · Diperbarui 29 November 2026 · '+str(pages)+' halaman PDF')
    s=re.sub(r'Noferi \(Ferry\) · 28 November 2026 · \d+ halaman PDF','Noferi (Ferry) · Diperbarui 29 November 2026 · '+str(pages)+' halaman PDF',s)
    for ext,new in book['downloads'].items():
        old=P(new).name
        s=s.replace('https://github.com/cuan74468-ux/buku-pintar-vibe-coder/releases/download/dapur-vibe-coder/'+old,base+new).replace('href="'+base+new+'"','href="'+new+'"').replace('href="'+old+'"','href="'+new+'"')
    s=re.sub(r'"numberOfPages":\d+',f'"numberOfPages":{pages}',s).replace('"datePublished":"2026-11-04"','"datePublished":"'+date+'"').replace('"datePublished":"2026-11-28"','"datePublished":"'+date+'"').replace('"bookEdition":"1",','')
    s=s.replace('Buku edisi pertama dapat dibaca','Buku ini dapat dibaca')
    write(detail,s)
    book.update(status='published',reader=current,pages=pages,sha256={'pdf':sha(pdf),'epub':sha(epub)})
    book.pop('previousReader',None);book.pop('previousDetail',None)
m['status']='published';write('edisi-pengembangan/manifest.json',json.dumps(m,ensure_ascii=False,indent=2)+'\n')
write('data/books.json',json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
# Use current EPUB in all canonical readers. Keep legacy optimized archive untouched.
s=read('js/reader.js')
for slug in ('modal-nekat','tekor'):
    s=s.replace("epub:'"+slug+".epub',pdf:'"+slug+".pdf'","epub:'edisi-pengembangan/"+slug+".epub',pdf:'edisi-pengembangan/"+slug+".pdf'")
s=s.replace("epub:'Dapur_Vibe_Coder.epub',pdf:'Dapur_Vibe_Coder.pdf'","epub:'edisi-pengembangan/Dapur_Vibe_Coder.epub',pdf:'edisi-pengembangan/Dapur_Vibe_Coder.pdf'").replace(",optimized:'assets/web/reader-content.zip'","")
write('js/reader.js',s)
# One catalog, with existing real cover art and semantic categories.
s=nav(read('index.html'));s=re.sub(r'<section id="edisi-pengembangan".*?</section>','',s,flags=re.S)
s=s.replace('Buku gratis, pengalaman nyata','Belajar, berkarya, dan bertumbuh').replace('Bacaan gratis dari Linggau AI Studio di Lubuklinggau, tentang memulai usaha kuliner, mengelola warung, dan membangun produk digital bersama AI.','Pustaka terbuka Linggau AI Studio di Lubuklinggau. Temukan buku, materi belajar, dan sumber daya digital gratis untuk usaha serta pengembangan keterampilan.').replace('Koleksi buku','Koleksi digital').replace('Baca online atau simpan untuk dibaca nanti.','Pilih materi sesuai kebutuhanmu. Buku yang tersedia dapat dibaca online atau diunduh.').replace('Cari judul eBook','Cari koleksi').replace('Cari buku atau topik...','Cari judul atau topik...').replace('Sampul Dapur Vibe Coder Edisi 1','Sampul Dapur Vibe Coder').replace('Vibe Coding / Edisi 1','Vibe Coding')
s=s.replace('js/library.js?v=20261128-parity3','js/library.js?v=20261129-unified').replace('css/site.css?v=20261128-studio-logo','css/site.css?v=20261129-unified')
s=s.replace('Dapur Vibe Coder | eBook AI Gratis dari Lubuklinggau','Pustaka Digital | Linggau AI Studio')
s=s.replace('Dapur Vibe Coder, eBook gratis dari Linggau AI Studio di Lubuklinggau. Belajar membuat aplikasi UMKM bersama AI, baca online atau unduh PDF dan EPUB.','Koleksi buku dan sumber daya belajar gratis dari Linggau AI Studio di Lubuklinggau.')
cards=[]
for item in catalog['books']:
    cover='assets/web/mockup.webp' if item['cover']=='Dapur_Vibe_Coder_Mockup.jpg' else item['cover'];title=html.escape(item['title']);detail=item['detailUrl'];reader=item['readerUrl'];f=item['downloads']
    cards.append(f'<article class="library-book" data-book-id="{item["id"]}"><a class="library-cover" href="{detail}"><img src="{cover}" alt="Sampul {title}" loading="lazy"><span class="book-cover-tag">Gratis</span></a><div class="library-book-content"><span class="book-category">eBook · {html.escape(item["category"])}</span><h3><a href="{detail}">{title}</a></h3><p>{html.escape(item["subtitle"])}</p><p>{html.escape(item["summary"])}</p><div class="book-byline">Noferi (Ferry) · {item["pages"]} halaman</div><div class="book-links"><a class="button primary" href="{reader}">Baca online</a><a class="button secondary" href="{f["pdf"]}" download>PDF</a><a class="button secondary" href="{f["epub"]}" download>EPUB</a><a class="text-link" href="{detail}">Detail buku</a></div></div></article>')
s,n=re.subn(r'(<div class="books-grid" id="booksGrid" aria-live="polite">).*?(</div><p id="catalogError")',lambda m:m[1]+''.join(cards)+m[2],s,count=1,flags=re.S);assert n==1
s=once(s,'<div class="catalog-toolbar"','<nav class="collection-nav" aria-label="Jenis koleksi"><a href="#katalog" aria-current="page">eBook</a><a href="#chapter-1">Kelas &amp; video</a></nav><div class="catalog-toolbar"')
s=s.replace('Belajar · Chapter 1','Ruang belajar').replace('Ikuti materi dasar bersama komunitas. Gratis Rp0, tanpa wajib menjadi member berbayar.','Mulai dari materi dasar Ngulik Digital Chapter 1. Pilih video pembelajaran atau bergabung ke kelas Google Classroom; akses kelas memerlukan akun Google.').replace('Daftar Chapter 1','Daftar kelas').replace('Playlist pembelajaran','Video pembelajaran')
s=once(s,'<div class="education-grid">','<div class="education-grid" id="resourcesGrid">')
s=once(s,'</head>','<script defer src="js/resources.js?v=20261129"></script></head>')
write('index.html',s)
s=read('js/library.js').replace("body.append(node('span','book-category',book.category));","body.append(node('span','book-category','eBook · '+book.category));").replace("body.append(h3,node('p','',book.subtitle));","body.append(h3,node('p','',book.subtitle)); if(book.summary)body.append(node('p','',book.summary));").replace("'Oleh '+book.author+' · '+niceDate(book.publishedAt)","book.author+' · '+(book.pages?book.pages+' halaman':niceDate(book.publishedAt))")
write('js/library.js',s)
s=read('css/site.css')+"""
/* Unified catalog: every book has an actual cover and a full-width content column. */
.collection-nav{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 16px}.collection-nav a{padding:10px 14px;border:1px solid var(--line);border-radius:7px;min-height:44px;font-size:13px;font-weight:650}.collection-nav a[aria-current]{background:var(--ink);color:var(--paper)}
#booksGrid{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
#booksGrid .library-book{display:flex;flex-direction:column;align-items:stretch;padding:14px;gap:14px;min-width:0}
#booksGrid .library-cover{display:flex;align-items:center;justify-content:center;background:var(--paper);border-radius:7px;overflow:hidden}
#booksGrid .library-cover img{display:block;width:100%;height:250px;object-fit:contain;aspect-ratio:auto}
#booksGrid .library-book-content{display:flex;flex-direction:column;flex:1;gap:8px}
#booksGrid .library-book-content h3{font-size:22px}
#booksGrid .book-links{display:grid;grid-template-columns:1fr 1fr;margin-top:auto;gap:8px}
#booksGrid .book-links .primary,#booksGrid .book-links .text-link{grid-column:1/-1}
@media(max-width:800px){#booksGrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:480px){#booksGrid{gap:10px}#booksGrid .library-book{padding:10px;gap:9px}#booksGrid .library-cover img{height:170px}#booksGrid .library-book-content h3{font-size:17px}#booksGrid .book-category{font-size:10px}#booksGrid .book-links>a{padding:7px 5px;font-size:12px}#booksGrid .book-byline{font-size:11px}#booksGrid .library-book-content p{font-size:12px}.main-nav{gap:15px}}
"""
write('css/site.css',s)
# Update feeds to advertise only current assets.
items=[]
for b in catalog['books']:
    f=b['downloads']['pdf'];url=base+b['detailUrl']
    items.append('<item><title>'+html.escape(b['title'])+'</title><link>'+url+'</link><guid isPermaLink="false">'+b['id']+'-20261129</guid><description>'+html.escape(b['summary'])+'</description><pubDate>Sun, 29 Nov 2026 08:41:00 GMT</pubDate><enclosure url="'+base+f+'" length="'+str(P(f).stat().st_size)+'" type="application/pdf"/></item>')
write('feed.xml','<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Pustaka Digital Linggau AI Studio</title><link>'+base+'</link><description>Koleksi digital gratis.</description><language>id-ID</language>'+''.join(items)+'</channel></rss>')
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+p+'</loc><lastmod>'+date+'</lastmod></url>' for p in ['',*[x for b in catalog['books'] for x in (b['detailUrl'],b['readerUrl'])]])+'</urlset>')
assert all(sha(p)==h for p,h in protected.items())
# Structured inventory for the next wave of public assets; no private Drive URL is exposed.
from lxml import html as LH
page=LH.fromstring(read('index.html'))
resources=[]
for i,a in enumerate(page.xpath('//*[@id="chapter-1"]//a[contains(@class,"resource")]')):
    resources.append({'id':['chapter-1-registration','chapter-1-classroom','chapter-1-video'][i],'type':['class-registration','course','video'][i],'title':a.xpath('.//h3')[0].text_content(),'description':a.xpath('.//p')[0].text_content(),'url':a.get('href'),'status':'published','access':'free','requiresAccount':i!=2})
assert len(resources)==3
write('data/resources.json',json.dumps({'schemaVersion':1,'lastUpdated':date,'resources':resources},ensure_ascii=False,indent=2)+'\n')
print('CURRENT_EDITION_READY',[(b['title'],b['pages']) for b in catalog['books']])
