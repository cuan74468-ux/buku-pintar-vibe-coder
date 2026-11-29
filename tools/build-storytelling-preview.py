import zipfile, pathlib, posixpath, json, hashlib, copy, tempfile, re
from lxml import etree as E
from weasyprint import HTML, CSS, default_url_fetcher
ROOT=pathlib.Path.cwd()
OUT=ROOT/'storytelling-preview'; OUT.mkdir(exist_ok=True)
BASE='12b1bec6d4f379def5f19b07e3ddbd4dae5d194c'
PLAN=json.loads((ROOT/'docs/editorial/storytelling-patches-20261129.json').read_text())
for extra_file in ('developmental-culinary-20261129.json','developmental-dapur-20261129.json'):
    extra=json.loads((ROOT/'docs/editorial'/extra_file).read_text())
    for book,parts in extra.items():
        for part,content in parts.items():
            prior=PLAN.setdefault(book,{}).get(part,{})
            # Put substantive paragraphs before the storytelling closing bridge.
            PLAN[book][part]={**{k:v for k,v in prior.items() if k!='end'},**{'enrichment_'+str(i):p for i,p in enumerate(content.split('\n\n')) if p.strip()},**({'end':prior['end']} if 'end' in prior else {})}
cases=json.loads((ROOT/'docs/editorial/continuous-cases-20261129.json').read_text())
for book,parts in cases.items():
    for part,content in parts.items():
        prior=PLAN[book][part]
        PLAN[book][part]={**{k:v for k,v in prior.items() if k!='end'},'case':content,**({'end':prior['end']} if 'end' in prior else {})}
# Validate the worked arithmetic; do not mistake checks for external validation.
assert 12000000-4000000-2000000-1000000==5000000
assert 5000000/1250000==4 and 3000000/1250000==2.4
assert 4000000/8000==500 and 500/25==20
assert 12*25*8000-4000000==-1600000 and 24*25*8000-4000000==800000
assert 2000000/8000==250 and 30*8000-300000==-60000
assert 500*(20000-12000)-3800000==200000
assert 30*8000-175000==65000 and 1400000-900000-700000-300000==-500000
assert (6+14-5-14.5)*70000==35000
assert 500*7000-3800000==-300000 and 17*6000>=50*2000>16*6000
assert 2*12000+15000==39000
author_more=json.loads((ROOT/'docs/editorial/author-integrated-20261129.json').read_text())
for book,parts in author_more.items():
    for part,content in parts.items():
        prior=PLAN[book][part]
        PLAN[book][part]={**{k:v for k,v in prior.items() if k not in ('case','end')},**{'author_'+str(i):p for i,p in enumerate(content.split('\n\n')) if p.strip()},**{k:v for k,v in prior.items() if k in ('case','end')}}
# Two exact chronology corrections, confirmed in the author's interview.
CORRECTIONS={
 'modal-nekat':{'6':('Catatan yang sama menyebut saya mulai ikut mengembangkan usaha sekitar tahun 2008.','Saya ikut membantu usaha keluarga sebelum membuka usaha sendiri.')},
 'tekor':{'6':('Dalam catatan sejarah keluarga, saya mulai ikut mengembangkan usaha sekitar tahun 2008.','Pada tahun 2008 saya membuka usaha mandiri dengan brand dan produk yang sama; keterlibatan saya membantu orang tua sudah dimulai sebelumnya.')},
 'Dapur_Vibe_Coder':{'15':('ganti baris PASS dengan hasil spesifik dan bukti.','perbarui STATUS TES dengan hasil spesifik dan bukti.')}
}
assert 2400000/8000==300
assert 100+50==135+8+5+2
assert 120*18000+15*16000==1500000+800000+100000==2400000
assert 600000+12*150000==2400000 and 1200000+12*60000==1920000
X='http://www.w3.org/1999/xhtml'
NS={'c':'urn:oasis:names:tc:opendocument:xmlns:container','o':'http://www.idpf.org/2007/opf'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(e): return ' '.join(''.join(e.itertext()).split())
def spine(z):
    op=E.fromstring(z.read('META-INF/container.xml')).find('.//c:rootfile',NS).get('full-path')
    root=E.fromstring(z.read(op)); m={i.get('id'):i.get('href') for i in root.findall('.//o:manifest/o:item',NS)}
    return [posixpath.normpath(posixpath.join(posixpath.dirname(op),m[x.get('idref')])) for x in root.findall('.//o:spine/o:itemref',NS)]
def c14(x): return E.tostring(x,method='c14n')
def para(text,anchor):
    p=E.Element('{'+X+'}p'); p.text=text
    return p
def body_of(t):
    return t.xpath('//*[local-name()="body"]')[0]
def prose(t):
    return [n for n in body_of(t).xpath('.//*[local-name()="p"]') if norm(n) and not n.xpath('ancestor::*[local-name()="table" or local-name()="li" or local-name()="blockquote" or local-name()="figure"]')]
def offline_fetch(url):
    if url.startswith(('file:','data:')): return default_url_fetcher(url)
    raise ValueError('External resource blocked in proof PDF')
STYLE="""
@page { size: A5; margin: 18mm 15mm 17mm; @top-center { content: 'NASKAH KERJA — BELUM TERBIT'; font-family: 'DejaVu Sans'; font-size: 7pt; color: #666 } @bottom-center { content: counter(page); font-size: 8pt; color: #555 } }
@page cover { margin: 0; @top-center { content: none } @bottom-center { content: none } }
html { font-family: 'DejaVu Serif', serif; font-size: 10pt; line-height: 1.55; color: #242424; }
body { margin: 0; } section.part { margin-top: 16pt; } section.part.fresh { break-before: page; margin-top: 0; } section.part:first-child { break-before: auto; margin-top: 0; } section.part:not(.fresh) > h1 { border-top: 0.6pt solid #999; padding-top: 12pt; }
section.cover { page: cover; margin: 0; } section.cover img, section.cover svg { display: block; width: 148mm; max-height: 210mm; object-fit: contain; }
h1,h2,h3,h4 { font-family: 'DejaVu Sans', sans-serif; line-height: 1.25; break-after: avoid; }
h1 { font-size: 19pt; margin: 0 0 11pt; } h2 { font-size: 13pt; margin-top: 14pt; } h2.case-heading { font-size: 12pt; border-left: 2pt solid #777; padding-left: 7pt; margin-top: 16pt; }
h3 { font-size: 11pt; } p { margin: 0 0 7pt; orphans: 3; widows: 3; }
img,svg { max-width: 100%; height: auto; } figure { margin: 8pt 0; break-inside: avoid; }
figcaption { font-size: 8pt; color: #555; }
table { width: 100%; border-collapse: collapse; font-size: 8pt; table-layout: auto; }
td,th { padding: 4pt; border: .5pt solid #aaa; overflow-wrap: anywhere; }
pre { font-family: 'DejaVu Sans Mono', monospace; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 7.5pt; background: #eee; padding: 5pt; }
code { font-family: 'DejaVu Sans Mono', monospace; overflow-wrap: anywhere; font-size: .85em; }
a { color: #333; overflow-wrap: anywhere; } li { margin: 0 0 4pt; } blockquote { margin-left: 10pt; border-left: 1pt solid #aaa; padding-left: 8pt; }
"""
def proof(epub, pdf):
    with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(epub) as z:
        td=pathlib.Path(td); z.extractall(td); chunks=[]
        paths=spine(z); anchor_map={p:'part-'+str(i) for i,p in enumerate(paths,1)}
        for i,path in enumerate(paths,1):
            tree=E.fromstring(z.read(path)); body=copy.deepcopy(body_of(tree))
            # Preserve code, tables, images, link text and captions. Proof styling intentionally reflows.
            for el in body.iter():
                if not isinstance(el.tag,str): continue
                if el.tag.startswith('{'+X+'}'): el.tag=E.QName(el).localname
                if el.get('id'): el.set('id',anchor_map[path]+'-'+el.get('id'))
                for attr in ['src','href','{http://www.w3.org/1999/xlink}href']:
                    v=el.get(attr)
                    if attr=='href' and v and not re.match(r'^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)',v):
                        f,sep,fragment=v.partition('#')
                        dest=posixpath.normpath(posixpath.join(posixpath.dirname(path),f)) if f else path
                        if dest in anchor_map:
                            el.set(attr,'#'+anchor_map[dest]+('-'+fragment if fragment else ''))
                            continue
                    if v and not re.match(r'^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|#|//)',v):
                        f,sep,fragment=v.partition('#')
                        resolved=(td/path).parent/f
                        if resolved.exists(): el.set(attr,resolved.resolve().as_uri()+('#'+fragment if sep else ''))
            E.cleanup_namespaces(body)
            inner=(body.text or '')+''.join(E.tostring(n,encoding='unicode',method='html') for n in body)
            # Start front matter, major parts and appendices on new pages; flow short chapters.
            fresh = i<=5 or (epub.name.startswith('Dapur_') and i in (6,11,16,22,27,31,33)) or (epub.name.startswith('modal-') and i in (6,15,17)) or (epub.name.startswith('tekor') and i in (6,17,18,20))
            chunks.append('<section id="'+anchor_map[path]+'" class="part'+(' fresh' if fresh else '')+(' cover' if i==1 else '')+'">'+inner+'</section>')
        HTML(string='<!doctype html><html lang="id"><meta charset="utf-8"><body>'+''.join(chunks)+'</body></html>',base_url=str(td),url_fetcher=offline_fetch).write_pdf(pdf,stylesheets=[CSS(string=STYLE)])
report={'baseline':BASE,'scope':'candidate only; no live or released assets changed','books':{}}
for name,patches in PLAN.items():
    src=ROOT/(name+'.epub'); target=OUT/(name+'-storytelling-candidate.epub')
    rows=[]; changed={}; corrections=[]
    with zipfile.ZipFile(src) as z:
        paths=spine(z)
        for part,patch in sorted(patches.items(),key=lambda q:int(q[0])):
            path=paths[int(part)-1]; tree=E.fromstring(z.read(path)); old=c14(tree); ps=prose(tree)
            correction=CORRECTIONS.get(name,{}).get(part)
            changed_node=None; old_text=None
            if correction:
                before,after=correction
                matches=[n for n in ps if n.text and before in n.text]
                assert len(matches)==1,(name,part,'chronology anchor mismatch')
                changed_node=matches[0]; old_text=changed_node.text
                changed_node.text=old_text.replace(before,after,1)
                corrections.append({'part':int(part),'before':before,'after':after})
            assert ps, (name,part,path)
            # Carefully scoped changes to original teaching examples, with reversible verification.
            code_changes=[]
            if name=='Dapur_Vibe_Coder' and part in ('15','20'):
                pre=tree.xpath('//*[local-name()="pre"]')[0]
                code=pre.xpath('./*[local-name()="code"]')[0]
                original=''.join(code.itertext())
                if part=='15':
                    assert original.count('PASS: belum ada tes yang dijalankan')==1
                    revised=original.replace('PASS: belum ada tes yang dijalankan','STATUS TES: belum dijalankan')
                else:
                    start=original.index('  return rows.filter(')
                    stop=original.index('\n}',start)
                    revised=original[:start]+"""  const valid = rows.filter(([id, nama, harga, aktif]) =>
    typeof id === 'string' && id.trim() !== '' &&
    typeof nama === 'string' && nama.trim() !== '' &&
    Number.isSafeInteger(harga) && harga > 0 &&
    aktif === true
  ).map(([id, nama, harga]) => ({ id: id.trim(), nama: nama.trim(), harga }));
  const ids = new Set();
  for (const item of valid) {
    if (ids.has(item.id)) throw new Error('Duplicate menu ID');
    ids.add(item.id);
  }
  return valid;"""+original[stop:]
                new_code=E.Element(code.tag,attrib=dict(code.attrib))
                new_code.text=revised; new_code.tail=code.tail
                pre.replace(code,new_code)
                code_changes.append((pre,code,new_code))
            additions=[]
            flow_after_original = (name,part) in {('modal-nekat','8'),('tekor','9'),('tekor','10'),('tekor','11')}
            tail_anchor=ps[-1]
            for mode,text in patch.items():
                assert text.strip() and text not in norm(tree), (name,part,mode)
                if mode=='start': anchor=ps[0]; side=0
                elif mode=='end': anchor=tail_anchor if flow_after_original else ps[-1]; side=1
                elif mode.startswith(('enrichment_','author_')) or mode=='case': anchor=tail_anchor if flow_after_original else ps[-1]; side=1 if flow_after_original else 0
                elif mode=='before_last':
                    # Existing owner-approved forewords and signature remain untouched.
                    anchor=next((p for p in ps if norm(p).startswith('Noferi (Ferry)')),ps[-1])
                    side=0
                else: raise ValueError(mode)
                p=para(text,anchor); parent=anchor.getparent()
                if text in ('Menghitung modal yang tidak tercantum dalam rekening','Uji apakah warung dapat berjalan tanpa instruksi terus-menerus','Mengikuti perjalanan bakso sampai menjadi penerimaan','Dari cerewet menjadi pengelola proses','Mengapa data real-time belum tentu benar','Biaya yang menentukan apakah aplikasi terus dipakai','Biaya dan kepemilikan setelah rilis','Serah terima kepada klien — rancangan, bukan klaim pengalaman','Register bukti dan keterbatasan pengalaman'): p.tag='{'+X+'}h2'
                if mode=='case':
                    h=E.Element('{'+X+'}h2',attrib={'class':'case-heading'}); h.text={'modal-nekat':'Catatan Rani','tekor':'Warung Sore','Dapur_Vibe_Coder':'Jejak proyek katalog'}[name]
                    parent.insert(parent.index(anchor)+side,h); additions.append(h)
                    if flow_after_original: anchor=h; side=1
                parent.insert(parent.index(anchor)+side,p); additions.append(p)
                if flow_after_original and mode!='start': tail_anchor=p
            data=E.tostring(tree,encoding='utf-8',xml_declaration=True)
            check=E.fromstring(data)
            for p in additions: p.getparent().remove(p)
            for parent,before_code,after_code in code_changes: parent.replace(after_code,before_code)
            if changed_node is not None: changed_node.text=old_text
            assert c14(tree)==old, (name,part,'original XML changed')
            assert all(norm(p) in norm(check) for p in additions), (name,part,'addition missing')
            changed[path]=data
            heading=check.xpath('//*[local-name()="h1" or local-name()="h2"]')
            rows.append({'code_example_revised':bool(code_changes),'part':int(part),'title':norm(heading[0]) if heading else path,'added_passages':len(additions),'words_added':sum(len(t.split()) for t in patch.values()),'case_words':sum(len(t.split()) for k,t in patch.items() if k=='case'),'developmental_words':sum(len(t.split()) for k,t in patch.items() if k.startswith('enrichment_')),'original_content_preserved_except_confirmed_correction':True})
        with zipfile.ZipFile(target,'w') as w:
            for info in z.infolist(): w.writestr(copy.copy(info),changed.get(info.filename,z.read(info.filename)))
        with zipfile.ZipFile(target) as w:
            assert w.testzip() is None
            assert spine(w)==paths
            assert all(z.read(p)==w.read(p) for p in z.namelist() if p not in changed)
            assert w.infolist()[0].filename=='mimetype' and w.infolist()[0].compress_type==zipfile.ZIP_STORED
    pdf=OUT/(name+'-storytelling-proof.pdf'); proof(target,pdf)
    import fitz
    with fitz.open(pdf) as d:
        text=' '.join(' '.join(b[4].split()) for p in d for b in p.get_text('blocks') if b[6]==0 and b[1]>35 and b[3]<p.rect.height-28)
        # Check every added passage with whitespace normalization and PDF line-break tolerance.
        compact=lambda s: re.sub(r'\s+','',s).replace('\u00ad','')
        missing=[(k,mode) for k,patch in patches.items() for mode,t in patch.items() if compact(t) not in compact(text)]
        # Per-page running footer can interrupt long passages; report rather than claim exact PDF parity.
        pages=len(d)
        links=sum(len([link for link in p.get_links() if link.get('kind') in (fitz.LINK_GOTO,fitz.LINK_NAMED) and 0<=link.get('page',-1)<len(d)]) for p in d)
        assert links>0, (name,'no internal PDF navigation')
        overflow=[i+1 for i,p in enumerate(d) if any(b[6]==0 and (b[0]<-1 or b[2]>p.rect.width+1 or b[1]<-1 or b[3]>p.rect.height+1) for b in p.get_text('blocks'))]
    report['books'][name]={'source_sha256':sha(src),'candidate_sha256':sha(target),'spine_parts':len(paths),'edited_parts':len(rows),'added_passages':sum(x['added_passages'] for x in rows),'words_added':sum(x['words_added'] for x in rows),'case_words':sum(x['case_words'] for x in rows),'developmental_words':sum(x['developmental_words'] for x in rows),'proof_pdf_pages':pages,'internal_pdf_links':links,'pdf_text_outside_page':overflow,'proof_pdf_passages_needing_manual_check':missing,'parts':rows,'chronology_corrections':corrections}
    print(name,len(paths),len(rows),pages,'proof missing',missing)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('STORYTELLING_CANDIDATE_EPUB_INTEGRITY_PASS')
