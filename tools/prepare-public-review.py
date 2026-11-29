"""Prepare a public review edition; never overwrite released books."""
import copy, hashlib, html, json, pathlib, posixpath, re, runpy, uuid, zipfile
from lxml import etree as E
import fitz
root=pathlib.Path.cwd()
out=root/'edisi-pengembangan'; out.mkdir(exist_ok=True)
base='https://cuan74468-ux.github.io/buku-pintar-vibe-coder/'
label='Edisi Pengembangan — Pratinjau Publik'
date='2026-11-29'
books=[
 ('modal-nekat','Modal Nekat?','modal-nekat','modal-nekat-cover.jpg','EPUB/media/modal-nekat-cover.jpg','modal-nekat.html','modal-nekat-baca.html','Rani, modal kerja, dan pengalaman memulai usaha.'),
 ('tekor','Tekor','tekor','tekor-cover.jpg','EPUB/media/tekor-cover.jpg','tekor.html','tekor-baca.html','Warung Sore, rekonsiliasi stok dan kas, serta sistem kerja.'),
 ('Dapur_Vibe_Coder','Dapur Vibe Coder','dapur-vibe-coder','assets/web/cover.webp','EPUB/media/cover.jpg','buku-pintar-vibe-coder-edisi-1.html','baca.html','Perjalanan pengusaha kuliner, latihan aplikasi dan integritas data.')
]
protected=['Dapur_Vibe_Coder.pdf','Dapur_Vibe_Coder.epub','Buku_Pintar_Vibe_Coder_Edisi1.pdf','Buku_Pintar_Vibe_Coder_Edisi1.epub','assets/web/reader-content.zip','modal-nekat.pdf','modal-nekat.epub','tekor.pdf','tekor.epub']
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
old={n:sha(root/n) for n in protected}
assert old['Dapur_Vibe_Coder.epub']=='69b2bf406bc77c9153a9ad10a514de83c363860a32d1771c27dad78ce4c2ca71'
assert old['Dapur_Vibe_Coder.pdf']=='fb3d9242bc6ab3e44e208d946e2c78d36741a787595b0d13df849b37a1b78c67'
build=runpy.run_path(str(root/'tools/build-storytelling-preview.py'))
proof=build['proof']
proof.__globals__['STYLE']=proof.__globals__['STYLE'].replace('NASKAH KERJA — BELUM TERBIT','EDISI PENGEMBANGAN — PRATINJAU PUBLIK')
NS={'c':'urn:oasis:names:tc:opendocument:xmlns:container','o':'http://www.idpf.org/2007/opf','dc':'http://purl.org/dc/elements/1.1/'}
X='http://www.w3.org/1999/xhtml'
def xml(t):return E.tostring(t,encoding='utf-8',xml_declaration=True)
def put(path,s):path.write_text(s,encoding='utf-8')
def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
def epub_version(src,dest,title,slug):
    with zipfile.ZipFile(src) as z:
        op=E.fromstring(z.read('META-INF/container.xml')).find('.//c:rootfile',NS).get('full-path')
        package=E.fromstring(z.read(op));m=package.find('o:metadata',NS)
        m.find('dc:title',NS).text=title+' — '+label
        uid=package.get('unique-identifier')
        node=next(n for n in m.findall('dc:identifier',NS) if n.get('id')==uid)
        node.text='urn:uuid:'+str(uuid.uuid5(uuid.NAMESPACE_URL,base+slug+'-review-'+date))
        modified=m.xpath('./o:meta[@property="dcterms:modified"]',namespaces=NS);assert len(modified)==1
        modified[0].text=date+'T00:00:00Z'
        d=m.find('dc:date',NS)
        if d is not None:d.text=date
        ids={i.get('id'):i.get('href') for i in package.findall('.//o:manifest/o:item',NS)}
        ref=package.findall('.//o:spine/o:itemref',NS)[1].get('idref')
        page=posixpath.normpath(posixpath.join(posixpath.dirname(op),ids[ref]))
        t=E.fromstring(z.read(page));body=t.xpath('//*[local-name()="body"]')[0]
        section=body.xpath('./*[local-name()="section"]')[0]
        note=E.SubElement(section,'{'+X+'}p');note.text=label+' · '+date+'. Naskah diperluas untuk dibaca dan dievaluasi; belum merupakan edisi final. Sampul terdahulu dipertahankan.'
        changes={op:xml(package),page:xml(t)}
        with zipfile.ZipFile(dest,'w') as w:
            for i in z.infolist():w.writestr(copy.copy(i),changes.get(i.filename,z.read(i.filename)))
        with zipfile.ZipFile(dest) as w:
            assert w.testzip() is None
            assert z.namelist()==w.namelist()
            assert all(w.read(k)==z.read(k) for k in z.namelist() if k not in changes)
            assert w.infolist()[0].filename=='mimetype' and w.infolist()[0].compress_type==zipfile.ZIP_STORED
    return [op,page]
template=(root/'modal-nekat-baca.html').read_text()
# All new readers use explicit whitelist entries, not query-param paths.
reader=root/'js/reader.js';s=reader.read_text()
anchor="const sources=Object.freeze({"
entries=[]; data=[]
for original,title,slug,cover,coverpath,detail,previous,summary in books:
    ep=out/(original+'.epub'); pdf=out/(original+'.pdf')
    changes=epub_version(root/'storytelling-preview'/(original+'-storytelling-candidate.epub'),ep,title,slug)
    proof(ep,pdf)
    with fitz.open(pdf) as doc:
        assert label.upper() in ' '.join(' '.join(p.get_text() for p in doc[1:3]).split()).upper()
        pages=len(doc);overflow=[i+1 for i,p in enumerate(doc) if any(v[6]==0 and (v[0]<-1 or v[2]>p.rect.width+1 or v[1]<-1 or v[3]>p.rect.height+1) for v in p.get_text('blocks'))]
        assert not overflow,(title,overflow)
    key=slug+'-revisi'; url=key+'-baca.html'
    files={'pdf':'edisi-pengembangan/'+pdf.name,'epub':'edisi-pengembangan/'+ep.name}
    entries.append(" "+json.dumps(key)+":"+json.dumps({'title':title,'epub':files['epub'],'pdf':files['pdf'],'cover':cover,'coverPath':coverpath},ensure_ascii=False)+",")
    t=template.replace('modal-nekat-baca.html',url).replace('modal-nekat-cover.jpg',cover).replace('Modal Nekat?',html.escape(title)).replace('Riset pembeli, modal, produk, harga, lokasi dan persiapan membuka warung.',html.escape(summary))
    t=t.replace('data-book="modal-nekat"','data-book="'+key+'"').replace('href="modal-nekat.html"','href="'+detail+'"').replace('href="modal-nekat.pdf"','href="'+files['pdf']+'"').replace('href="modal-nekat.epub"','href="'+files['epub']+'"')
    t=t.replace('js/reader.js?v=20261128-multibook','js/reader.js?v=20261129-review').replace('Pembaca online · isi EPUB asli',label+' · '+str(pages)+' halaman PDF').replace('Memuat isi EPUB asli.','Memuat naskah revisi.')
    t=once(t,'<span class="eyebrow">Noferi (Ferry)</span>','<span class="eyebrow">Noferi (Ferry) · Revisi 29 November 2026</span>')
    t=once(t,'<div class="reader-layout">','<p class="muted">Naskah diperluas dan tersedia untuk evaluasi pembaca. <a class="text-link" href="'+previous+'">Baca edisi sebelumnya</a> · <a href="'+files['epub']+'" download>Unduh EPUB revisi</a></p><div class="reader-layout">')
    put(root/url,t)
    data.append({'title':title,'slug':slug,'status':'public-review','reader':url,'previousReader':previous,'previousDetail':detail,'cover':cover,'summary':summary,'downloads':files,'pages':pages,'metadata_entries_changed':changes,'sha256':{'epub':sha(ep),'pdf':sha(pdf)}})
s=once(s,anchor,anchor+'\n'+'\n'.join(entries))
put(reader,s)
# A prominent, server-rendered section is visible even if catalog JSON fails.
home=root/'index.html';s=home.read_text()
cards=[]
for b in data:
    title=html.escape(b['title']); u=b['reader']; f=b['downloads']
    cards.append(f'<article class="library-book"><div class="library-book-content"><span class="book-category">Pratinjau publik</span><h3><a href="{u}">{title}</a></h3><p>{html.escape(b["summary"])}</p><p class="book-byline">{b["pages"]} halaman PDF · Revisi 29 November 2026</p><div class="book-links"><a class="button primary" href="{u}">Baca revisi</a><a class="button secondary" href="{f["pdf"]}" download>PDF revisi</a><a class="button secondary" href="{f["epub"]}" download>EPUB revisi</a></div></div></article>')
section='<section id="edisi-pengembangan" class="section" aria-labelledby="reviewTitle"><span class="eyebrow">BARU · 29 NOVEMBER 2026</span><h2 id="reviewTitle">Edisi pengembangan — pratinjau publik</h2><p>Ketiga buku diperluas dengan pengalaman penulis, studi kasus dan materi praktis. Baca hasil revisi sekarang. Naskah masih dalam penyempurnaan; koleksi edisi sebelumnya tetap tersedia di bawah.</p><div class="books-grid">'+''.join(cards)+'</div></section>'
s=once(s,'<section id="katalog" class="section">',section+'<section id="katalog" class="section">')
put(home,s)
for b in data:
    for name in (b['previousReader'],b['previousDetail']):
        file=root/name;t=file.read_text()
        t,n=re.subn(r'(<main\b[^>]*>)',lambda m:m.group(1)+'<p class="muted"><strong>Revisi baru tersedia.</strong> <a class="text-link" href="'+b['reader']+'">Baca edisi pengembangan</a> · <a href="'+b['downloads']['pdf']+'" download>PDF revisi</a> · <a href="'+b['downloads']['epub']+'" download>EPUB revisi</a>. Anda sedang membuka edisi sebelumnya.</p>',t,count=1)
        assert n==1
        put(file,t)
sitemap=root/'sitemap.xml';s=sitemap.read_text()
s=once(s,'</urlset>',''.join('<url><loc>'+base+b['reader']+'</loc><lastmod>'+date+'</lastmod></url>' for b in data)+'</urlset>')
put(sitemap,s)
# Update static test expectation to reflect the actual sitemap, not remove coverage.
test=root/'tests/site.test.cjs';s=test.read_text()
s=once(s,"assert.equal([...read('sitemap.xml').matchAll(/<loc>/g)].length,7);","assert.equal([...read('sitemap.xml').matchAll(/<loc>/g)].length,10);")
put(test,s)
assert {n:sha(root/n) for n in protected}==old
put(out/'manifest.json',json.dumps({'status':'public-review','date':date,'books':data,'protected_original_sha256':old},ensure_ascii=False,indent=2)+'\n')
print('PUBLIC_REVIEW_PREPARED',json.dumps(data,ensure_ascii=False))
