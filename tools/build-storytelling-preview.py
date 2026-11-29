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
@page { size: A5; margin: 16mm 15mm 17mm; @bottom-center { content: counter(page); font-size: 8pt; color: #555 } }
@page cover { margin: 0; @bottom-center { content: none } }
html { font-family: 'DejaVu Serif', serif; font-size: 10pt; line-height: 1.55; color: #242424; }
body { margin: 0; } section.part { break-before: page; } section.part:first-child { break-before: auto; }
section.cover { page: cover; margin: 0; } section.cover img, section.cover svg { display: block; width: 148mm; max-height: 210mm; object-fit: contain; }
h1,h2,h3,h4 { font-family: 'DejaVu Sans', sans-serif; line-height: 1.25; break-after: avoid; }
h1 { font-size: 19pt; margin: 0 0 11pt; } h2 { font-size: 13pt; margin-top: 14pt; }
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
        for i,path in enumerate(spine(z),1):
            tree=E.fromstring(z.read(path)); body=copy.deepcopy(body_of(tree))
            # Preserve code, tables, images, link text and captions. Proof styling intentionally reflows.
            for el in body.iter():
                if not isinstance(el.tag,str): continue
                if el.tag.startswith('{'+X+'}'): el.tag=E.QName(el).localname
                for attr in ['src','href','{http://www.w3.org/1999/xlink}href']:
                    v=el.get(attr)
                    if v and not re.match(r'^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|#|//)',v):
                        f,sep,fragment=v.partition('#')
                        resolved=(td/path).parent/f
                        if resolved.exists(): el.set(attr,resolved.resolve().as_uri()+('#'+fragment if sep else ''))
            E.cleanup_namespaces(body)
            inner=(body.text or '')+''.join(E.tostring(n,encoding='unicode',method='html') for n in body)
            chunks.append('<section class="part'+(' cover' if i==1 else '')+'">'+inner+'</section>')
        HTML(string='<!doctype html><html lang="id"><meta charset="utf-8"><body>'+''.join(chunks)+'</body></html>',base_url=str(td),url_fetcher=offline_fetch).write_pdf(pdf,stylesheets=[CSS(string=STYLE)])
report={'baseline':BASE,'scope':'candidate only; no live or released assets changed','books':{}}
for name,patches in PLAN.items():
    src=ROOT/(name+'.epub'); target=OUT/(name+'-storytelling-candidate.epub')
    rows=[]; changed={}
    with zipfile.ZipFile(src) as z:
        paths=spine(z)
        for part,patch in sorted(patches.items(),key=lambda q:int(q[0])):
            path=paths[int(part)-1]; tree=E.fromstring(z.read(path)); old=c14(tree); ps=prose(tree)
            assert ps, (name,part,path)
            additions=[]
            for mode,text in patch.items():
                assert text.strip() and text not in norm(tree), (name,part,mode)
                if mode=='start': anchor=ps[0]; side=0
                elif mode=='end': anchor=ps[-1]; side=1
                elif mode.startswith('enrichment_'): anchor=ps[-1]; side=0
                elif mode=='before_last':
                    # Existing owner-approved forewords and signature remain untouched.
                    anchor=next((p for p in ps if norm(p).startswith('Noferi (Ferry)')),ps[-1])
                    side=0
                else: raise ValueError(mode)
                p=para(text,anchor); parent=anchor.getparent()
                if text in ('Biaya dan kepemilikan setelah rilis','Serah terima kepada klien — rancangan, bukan klaim pengalaman','Register bukti dan keterbatasan pengalaman'): p.tag='{'+X+'}h2'
                parent.insert(parent.index(anchor)+side,p); additions.append(p)
            data=E.tostring(tree,encoding='utf-8',xml_declaration=True)
            check=E.fromstring(data)
            for p in additions: p.getparent().remove(p)
            assert c14(tree)==old, (name,part,'original XML changed')
            assert all(norm(p) in norm(check) for p in additions), (name,part,'addition missing')
            changed[path]=data
            heading=check.xpath('//*[local-name()="h1" or local-name()="h2"]')
            rows.append({'part':int(part),'title':norm(heading[0]) if heading else path,'added_passages':len(additions),'words_added':sum(len(t.split()) for t in patch.values()),'developmental_words':sum(len(t.split()) for k,t in patch.items() if k.startswith('enrichment_')),'original_content_preserved':True})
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
        text=' '.join(' '.join(p.get_text().split()) for p in d)
        # Check every added passage with whitespace normalization and PDF line-break tolerance.
        compact=lambda s: re.sub(r'\s+','',s).replace('\u00ad','')
        missing=[(k,mode) for k,patch in patches.items() for mode,t in patch.items() if compact(t) not in compact(text)]
        # Per-page running footer can interrupt long passages; report rather than claim exact PDF parity.
        pages=len(d)
    report['books'][name]={'source_sha256':sha(src),'candidate_sha256':sha(target),'spine_parts':len(paths),'edited_parts':len(rows),'added_passages':sum(x['added_passages'] for x in rows),'words_added':sum(x['words_added'] for x in rows),'developmental_words':sum(x['developmental_words'] for x in rows),'proof_pdf_pages':pages,'proof_pdf_passages_needing_manual_check':missing,'parts':rows}
    print(name,len(paths),len(rows),pages,'proof missing',missing)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('STORYTELLING_CANDIDATE_EPUB_INTEGRITY_PASS')
