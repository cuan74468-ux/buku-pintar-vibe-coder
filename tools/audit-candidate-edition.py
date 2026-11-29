"""Read-only structural audit of the generated draft EPUBs and PDFs."""
import json, pathlib, zipfile, posixpath, collections, re
from urllib.parse import unquote, urlsplit
from lxml import etree as E
import fitz

out=pathlib.Path('storytelling-preview')
ns={'c':'urn:oasis:names:tc:opendocument:xmlns:container','o':'http://www.idpf.org/2007/opf'}
def inspect(p):
    with zipfile.ZipFile(p) as z:
        op=E.fromstring(z.read('META-INF/container.xml')).find('.//c:rootfile',ns).get('full-path')
        root=E.fromstring(z.read(op))
        manifest={i.get('id'):posixpath.normpath(posixpath.join(posixpath.dirname(op),unquote(i.get('href')))) for i in root.findall('.//o:manifest/o:item',ns)}
        spine=[manifest[x.get('idref')] for x in root.findall('.//o:spine/o:itemref',ns)]
        files=set(z.namelist())
        assert all(x in files for x in manifest.values()),p
        trees={k:E.fromstring(z.read(k)) for k in files if k.endswith(('.xhtml','.html'))}
        ids={k:set(t.xpath('//@id')) for k,t in trees.items()}
        broken=[]
        count=0
        for k,t in trees.items():
            for el in t.xpath('//*[@href or @src]'):
                for attr in ('href','src'):
                    v=el.get(attr)
                    if not v: continue
                    u=urlsplit(v)
                    if u.scheme or u.netloc: continue
                    target=posixpath.normpath(posixpath.join(posixpath.dirname(k),unquote(u.path))) if u.path else k
                    count+=1
                    if target not in files or (u.fragment and target in ids and unquote(u.fragment) not in ids[target]):broken.append([k,v])
        assert not broken,(p.name,broken[:20])
        rows=[]
        for i,k in enumerate(spine,1):
            t=trees[k];body=t.xpath('//*[local-name()="body"]')[0]
            texts=[' '.join(''.join(n.itertext()).split()) for n in body.xpath('.//*[local-name()="p"]')]
            h=body.xpath('.//*[local-name()="h1" or local-name()="h2"]')
            rows.append({'part':i,'heading':' '.join(''.join(h[0].itertext()).split()) if h else 'Cover','words':sum(len(s.split()) for s in body.itertext() if s.strip()),'paragraphs':len(texts),'repeated_prose_in_part':sorted([s for s,c in collections.Counter(texts).items() if c>1 and len(s.split())>=12])})
            if p.name.startswith('Dapur_') and i==18:
                codes=[''.join(n.itertext()) for n in t.xpath('//*[local-name()="pre"]')]
                assert len(codes)==3
                demo=out/'demo-katalog';demo.mkdir(exist_ok=True)
                for fn,code in zip(('index.html','style.css','app.js'),codes): (demo/fn).write_text(code,encoding='utf8')
            if p.name.startswith('Dapur_') and i==20:
                codes=[''.join(n.itertext()) for n in t.xpath('//*[local-name()="pre"]')]
                assert len(codes)==1
                (out/'demo-menu.gs').write_text(codes[0],encoding='utf8')
    return {'parts':rows,'words':sum(x['words'] for x in rows),'internal_epub_references':count,'broken_epub_references':broken}
report=json.loads((out/'report.json').read_text())
audit={}
for p in sorted(out.glob('*.epub')):
    name=p.name.removesuffix('-storytelling-candidate.epub')
    a=inspect(p)
    with fitz.open(out/(name+'-storytelling-proof.pdf')) as d:
        sparse=[]
        for i,page in enumerate(d,1):
            body=[b for b in page.get_text('blocks') if b[6]==0 and b[1]>35 and b[3]<page.rect.height-28]
            words=sum(len(b[4].split()) for b in body)
            if words<60:sparse.append({'page':i,'words':words,'images':len(page.get_images())})
        a.update({'pages':len(d),'sparse_pages':sparse})
    a['pdf_text_check']=report['books'][name]['proof_pdf_passages_needing_manual_check']
    a['overflow']=report['books'][name]['pdf_text_outside_page']
    audit[name]=a
(out/'chapter-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
for name,a in audit.items():
    print(name,'words',a['words'],'pages',a['pages'],'refs',a['internal_epub_references'],'sparse',a['sparse_pages'],'missing PDF',a['pdf_text_check'],'overflow',a['overflow'])
    assert not a['overflow']
