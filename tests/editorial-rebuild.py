"""Fail-closed editorial build: preserve EPUB structure and PDF page geometry.
Run from repository root. Requires PyMuPDF; no network calls.
"""
import collections, hashlib, itertools, json, os, re, shutil, sys, tempfile, unicodedata, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import fitz

ROOT=Path(__file__).resolve().parents[1]
PLAN=json.loads((ROOT/'tests/editorial-revisions-20261129.json').read_text())
BOOKS=['modal-nekat','tekor','Dapur_Vibe_Coder']
BASE=Path(os.environ.get('EDITORIAL_BASELINE_DIR',str(ROOT)))
def source(book,ext): return (BASE if book in PLAN else ROOT)/(book+'.'+ext)
PROTECTED={'Dapur_Vibe_Coder.pdf':'e3662eaba94dc5314d0dcae0e32d5bb3ae421af8','Dapur_Vibe_Coder.epub':'d487f77c551922e548848bafadee23929819557e','assets/web/reader-content.zip':'be24927c6ea589c85f232412bf51b9ada5b79f2d'}
REPORT=Path(os.environ.get('EDITORIAL_REPORT_DIR',str(ROOT/'editorial-qa-output')))
REPORT.mkdir(parents=True,exist_ok=True)
def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',s).replace('\u00ad','').split())
def git_blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def protected():
    for p,h in {'Dapur_Vibe_Coder.epub':'69b2bf406bc77c9153a9ad10a514de83c363860a32d1771c27dad78ce4c2ca71','Dapur_Vibe_Coder.pdf':'fb3d9242bc6ab3e44e208d946e2c78d36741a787595b0d13df849b37a1b78c67'}.items():
        assert sha(ROOT/p)==h, f'Release SHA256 mismatch: {p}'
    for p,h in PROTECTED.items():
        assert git_blob((ROOT/p).read_bytes())==h, f'Protected Dapur asset changed: {p}'
def local(n): return n.tag.rsplit('}',1)[-1]
def scan_epub(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        container=ET.fromstring(z.read('META-INF/container.xml'))
        opf=next(n.attrib['full-path'] for n in container.iter() if local(n)=='rootfile')
        pkg=ET.fromstring(z.read(opf))
        manifest={n.attrib['id']:n.attrib['href'] for n in pkg.iter() if local(n)=='item'}
        parts=[]; blocks=[]
        for i,ref in enumerate((n for n in pkg.iter() if local(n)=='itemref'),1):
            name=str(Path(opf).parent/manifest[ref.attrib['idref']])
            x=ET.fromstring(z.read(name))
            body=next(n for n in x.iter() if local(n)=='body')
            rows=[]
            for n in body.iter():
                tag=local(n)
                if tag not in {'h1','h2','h3','h4','h5','h6','p','li','blockquote','td','th','pre','dt','dd','figcaption','caption'}: continue
                t=norm(''.join(n.itertext()))
                if t:
                    rows.append(t); blocks.append({'part':i,'tag':tag,'text':t,'path':name})
            parts.append({'part':i,'path':name,'text':norm(''.join(body.itertext())),'blocks':rows})
        return {'parts':parts,'blocks':blocks}
META={'Noferi (Ferry)','Ferry','Linggau AI Studio','Lubuklinggau, Sumatera Selatan','2026-11-28','Title Page','Cover','Table of Contents'}
def audit(corpora):
    data=[]
    for a,b in itertools.combinations(corpora,2):
        aa=collections.defaultdict(list); bb=collections.defaultdict(list)
        for item in corpora[a]['blocks']: aa[item['text']].append(item)
        for item in corpora[b]['blocks']: bb[item['text']].append(item)
        same=[]
        for text in sorted(aa.keys()&bb.keys()):
            # Metadata and navigation labels are deliberately preserved. All other identical blocks fail.
            same.append({'text':text,'a':aa[text],'b':bb[text],'exempt':text in META})
        whole=[{'a':x['part'],'b':y['part'],'text':x['text']} for x in corpora[a]['parts'] for y in corpora[b]['parts'] if x['part']>3 and y['part']>3 and x['text'] and x['text']==y['text']]
        data.append({'pair':[a,b],'blocks':[len(corpora[a]['blocks']),len(corpora[b]['blocks'])],'matching_pairs':sum(len(x['a'])*len(x['b']) for x in same),'matches':same,'identical_sections':whole})
    return data
def patch_epub(src,dst,pairs):
    import html
    hits={old:0 for old,new in pairs}
    with zipfile.ZipFile(src) as zi,zipfile.ZipFile(dst,'w') as zo:
        for item in zi.infolist():
            data=zi.read(item.filename)
            if item.filename.endswith(('.xhtml','.html','.ncx','.opf')):
                s=data.decode('utf-8')
                for old,new in pairs:
                    # All headings (including TOC labels) and exact paragraph anchors.
                    old=html.escape(old,quote=False)
                    new=html.escape(new,quote=False)
                    n=s.count(old)
                    if n:
                        hits[html.unescape(old)]+=n
                        if not new:
                            assert s.count('<p>'+old+'</p>')==n
                            s=s.replace('<p>'+old+'</p>','')
                        else: s=s.replace(old,new)
                data=s.encode('utf-8')
                ET.fromstring(data)
            # EPUB requires mimetype first and uncompressed.
            if item.filename=='mimetype': item.compress_type=zipfile.ZIP_STORED
            zo.writestr(item,data)
    assert all(hits.values()),f'Missing EPUB anchors {hits}'
    return hits
def tokens(text): return norm(text).split()
def locations(doc,pairs):
    hits={a:[] for a,b in pairs}
    for page in doc:
        words=page.get_text('words',sort=True)
        # PyMuPDF's tokenization retains punctuation, which is expected for the ReportLab source.
        flat=[]; ids=[]
        for j,w in enumerate(words):
            for t in tokens(w[4]): flat.append(t); ids.append(j)
        for old,new in pairs:
            needle=tokens(old); k=len(needle)
            for i in range(len(flat)-k+1):
                if flat[i:i+k]!=needle: continue
                selected=words[ids[i]:ids[i+k-1]+1]
                lines=collections.defaultdict(list)
                for w in selected: lines[(w[5],w[6])].append(fitz.Rect(w[:4]))
                rects=[]
                for rr in lines.values():
                    box=fitz.Rect(rr[0])
                    for r in rr[1:]: box|=r
                    rects.append(box)
                box=fitz.Rect(rects[0])
                for rect in rects[1:]: box|=rect
                spans=[s for bl in page.get_text('dict')['blocks'] if 'lines' in bl for ln in bl['lines'] for s in ln['spans'] if fitz.Rect(s['bbox']).intersects(rects[0])]
                span=max(spans,key=lambda s:(fitz.Rect(s['bbox'])&rects[0]).get_area()) if spans else None
                hits[old].append({'page':page.number,'rects':rects,'box':box,'size':span['size'] if span else 11,'font':span['font'] if span else 'Helvetica','color':span['color'] if span else 0,'new':new})
    return hits
def pdf_text(doc):
    return norm(' '.join(p.get_text(sort=True) for p in doc))
def raster(page):
    pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False)
    return hashlib.sha256(pix.samples).hexdigest(),pix
def patch_pdf(src,dst,pairs,slug):
    with fitz.open(src) as doc:
        hits=locations(doc,pairs)
        assert all(hits.values()),f'PDF anchors missing in {slug}: {[k for k,v in hits.items() if not v]}'
        bypage=collections.defaultdict(list)
        for old,records in hits.items():
            for item in records: bypage[item['page']].append(item)
        # Reflow the complete opening, preserving the signature and page count.
        intro=[x for old,new in pairs[3:8] for x in hits[old]]
        assert len(intro)==5 and len({x['page'] for x in intro})==1, 'Unexpected opening structure'
        ip=intro[0]['page']
        signature=locations(doc,[(t,t) for t in ['Noferi (Ferry)','Lubuklinggau, Sumatera Selatan']])
        sign=[x for t in ['Noferi (Ferry)','Lubuklinggau, Sumatera Selatan'] for x in signature[t] if x['page']==ip]
        assert len(sign)==2, 'Unexpected opening signature'
        grouped=intro+sign
        bounds=fitz.Rect(grouped[0]['box'])
        for item in grouped[1:]: bounds|=item['box']
        merged=dict(intro[0],box=bounds,rects=[r for x in grouped for r in x['rects']],new='\n\n'.join(x['new'] for x in intro if x['new'])+'\n\nNoferi (Ferry)\nLubuklinggau, Sumatera Selatan',reflow=True)
        bypage[ip]=[x for x in bypage[ip] if not any(x is old for old in intro)]+[merged]
        old_render={i:raster(p)[0] for i,p in enumerate(doc)}
        original_count=len(doc)
        original_meta=doc.metadata
        original_outline=doc.get_toc()
        for idx,records in bypage.items():
            p=doc[idx]
            raster(p)[1].save(str(REPORT/f'{slug}-p{idx+1:03}-before.png'))
            # Each region is restricted to the exact original text bounds.
            for item in records:
                for rect in item['rects']:
                    # Shrink vertically to avoid redacting adjacent lines in tightly spaced text.
                    cut=fitz.Rect(rect.x0,rect.y0+0.5,rect.x1,rect.y1-0.5)
                    p.add_redact_annot(cut,fill=False,cross_out=False)
            p.apply_redactions(images=0,graphics=0,text=0)
            for item in records:
                if not item['new']: continue
                box=fitz.Rect(item['box'])
                # Preserve a small margin at baseline and avoid overlap with any remaining original words.
                box.y1+=2
                # Allow the replacement to use unused horizontal space, not neighbouring text.
                limit=p.rect.width-max(24, item['box'].x0)
                limit=max(box.x1,limit)
                occupied=[fitz.Rect(w[:4]) for w in p.get_text('words')]
                occupied += [other['box'] for other in records if other is not item]
                for wr in occupied:
                    if wr.x0>=box.x1-0.1 and wr.y0<box.y1 and wr.y1>box.y0: limit=min(limit,wr.x0-2)
                box.x1=max(box.x1,limit)
                for w in p.get_text('words'):
                    wr=fitz.Rect(w[:4])
                    if wr.intersects(box) and (wr&box).get_area()>0.5:
                        raise AssertionError(f'{slug} page {idx+1}: overlapping text region {item["new"][:40]}')
                font=item['font'].lower()
                bold='bold' in font
                italic='italic' in font or 'oblique' in font
                serif=('times' in font or 'serif' in font) and 'sans' not in font
                # Ubuntu font has complete Latin punctuation, unlike some embedded subsets.
                family='DejaVuSerif' if serif else 'DejaVuSans'
                variant='-BoldItalic' if serif and bold and italic else '-BoldOblique' if bold and italic else '-Bold' if bold else '-Italic' if serif and italic else '-Oblique' if italic else ''
                fontfile=Path('/usr/share/fonts/truetype/dejavu')/(family+variant+'.ttf')
                if not fontfile.exists(): fontfile=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
                fontname='Editorial'+str(idx)+str(records.index(item))
                color=tuple(((item['color']>>shift)&255)/255 for shift in (16,8,0))
                size=item['size']
                # Single-line headings retain their original baseline; use spare line width.
                if len(item['rects'])==1:
                    f=fitz.Font(fontfile=str(fontfile))
                    floor=min(size,max(9,size*.75))
                    while size>=floor-0.001 and f.text_length(item['new'],fontsize=size)>box.width:
                        size-=.25
                    if size<floor-0.001: raise AssertionError(f'{slug} page {idx+1}: heading does not fit: {item["new"][:60]}')
                    origin=fitz.Point(box.x0,item['box'].y0+item['size']*.85)
                    p.insert_text(origin,item['new'],fontname=fontname,fontfile=str(fontfile),fontsize=size,color=color)
                    continue
                # Avoid shrinking body below 9 pt or losing more than 25% of original type size.
                floor=min(size,max(9,size*.75))
                while size>=floor-0.001:
                    result=p.insert_textbox(box,item['new'],fontname=fontname,fontfile=str(fontfile),fontsize=size,color=color,align=fitz.TEXT_ALIGN_LEFT,**({'lineheight':1.32} if item.get('reflow') else {}))
                    if result>=0: break
                    size-=.25
                else: raise AssertionError(f'{slug} page {idx+1}: replacement does not fit: {item["new"][:60]}')
            raster(p)[1].save(str(REPORT/f'{slug}-p{idx+1:03}-after.png'))
        if original_outline:
            for row in original_outline:
                for old,new in pairs:
                    if row[1]==old: row[1]=new
            doc.set_toc(original_outline)
        doc.save(dst,garbage=4,deflate=True)
    with fitz.open(dst) as out, fitz.open(src) as orig:
        assert len(out)==original_count
        assert out.metadata.get('title')==original_meta.get('title')
        for i,p in enumerate(out):
            if i not in bypage: assert raster(p)[0]==old_render[i],f'Unchanged page changed {slug} {i+1}'
        after=locations(out,[(new,old) for old,new in pairs if new])
        assert all(after.values()),f'Missing revised PDF anchors {[k for k,v in after.items() if not v]}'
        assert not any(locations(out,pairs).values()),'Old text remains in PDF'
        # Ensure no unrelated text was removed, including headers and footers, independent of reading order.
        for i in bypage:
            expect=collections.Counter(tokens(orig[i].get_text()))
            for old,records in hits.items():
                for rec in records:
                    if rec['page']==i:
                        expect.subtract(tokens(old)); expect.update(tokens(rec['new']))
            assert +expect==collections.Counter(tokens(out[i].get_text())),f'Unrelated PDF text or token changed at {slug} page {i+1}'
    return {'pages':original_count,'edited_pages':[i+1 for i in sorted(bypage)],'anchors':{a:len(v) for a,v in hits.items()}}
def scan_pdf(path):
    with fitz.open(path) as d:
        blocks=[]
        for p in d:
            for bl in p.get_text('blocks',sort=True):
                if bl[6]!=0: continue
                t=norm(bl[4])
                if t: blocks.append({'page':p.number+1,'text':t})
        return {'pages':len(d),'blocks':blocks}
def pdf_audit(corpora):
    rows=[]
    for a,b in itertools.combinations(corpora,2):
        aa=collections.defaultdict(list); bb=collections.defaultdict(list)
        for item in corpora[a]['blocks']: aa[item['text']].append(item['page'])
        for item in corpora[b]['blocks']: bb[item['text']].append(item['page'])
        same=[]
        for t in sorted(aa.keys()&bb.keys()):
            same.append({'text':t,'a_pages':aa[t],'b_pages':bb[t],'metadata_or_page_number':t in META or t=='Noferi (Ferry) Lubuklinggau, Sumatera Selatan' or bool(re.fullmatch(r'\d+|Halaman \d+|Daftar Isi|Daftar isi|Noferi(?: \(Ferry\))? · Linggau AI Studio(?: \d+)?|(?:\.\s*)+\d+',t))})
        rows.append({'pair':[a,b],'blocks':[len(corpora[a]['blocks']),len(corpora[b]['blocks'])],'matches':same,'matching_pairs':sum(len(x['a_pages'])*len(x['b_pages']) for x in same)})
    return rows
def main():
    protected()
    before={b:scan_epub(source(b,'epub')) for b in BOOKS}
    optimized=scan_epub(ROOT/'assets/web/reader-content.zip')
    assert optimized['parts']==before['Dapur_Vibe_Coder']['parts'],'Dapur reader and EPUB diverge'
    report={'baseline':audit(before),'pdf_before':pdf_audit({b:scan_pdf(source(b,'pdf')) for b in BOOKS}),'part_counts':{b:len(before[b]['parts']) for b in BOOKS},'protected':PROTECTED,'pdf':{}}
    (REPORT/'comparison-before.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        for b in PLAN:
            patch_epub(source(b,'epub'),temp/(b+'.epub'),PLAN[b])
            report['pdf'][b]=patch_pdf(source(b,'pdf'),temp/(b+'.pdf'),PLAN[b],b)
        after={b:scan_epub(temp/(b+'.epub') if b in PLAN else ROOT/(b+'.epub')) for b in BOOKS}
        report['after']=audit(after)
        report['pdf_after']=pdf_audit({b:scan_pdf(temp/(b+'.pdf') if b in PLAN else ROOT/(b+'.pdf')) for b in BOOKS})
        print('PDF_COMPARISON',json.dumps(report['pdf_after'],ensure_ascii=False))
        print('INFORMAL_LANGUAGE',json.dumps({b:[{'part':p['part'],'blocks':[t for t in p['blocks'] if 'wkwkwk' in t.lower()]} for p in after[b]['parts'] if 'wkwkwk' in p['text'].lower()] for b in PLAN},ensure_ascii=False))
        for comparison in report['pdf_after']:
            assert not [m for m in comparison['matches'] if not m['metadata_or_page_number']],comparison
        for comparison in report['after']:
            assert not comparison['identical_sections'],comparison
            assert not [m for m in comparison['matches'] if not m['exempt']],comparison
        assert all(len(after[b]['parts'])==len(before[b]['parts']) for b in BOOKS)
        for b in PLAN:
            assert not any('wkwkwk' in p['text'].lower() for p in after[b]['parts']),b
            report.setdefault('informal_language_outside_intro',{})[b]=[{'part':p['part'],'blocks':[t for t in p['blocks'] if 'wkwkwk' in t.lower()]} for p in after[b]['parts'] if 'wkwkwk' in p['text'].lower()]
            for i,(old,new) in enumerate(PLAN[b]):
                if new: assert any(norm(new) in p['text'] for p in after[b]['parts']),new
                assert not any(norm(old) in p['text'] for p in after[b]['parts']),old
            report['pdf'][b]['sha256_before']=sha(source(b,'pdf'))
            report['pdf'][b]['sha256_after']=sha(temp/(b+'.pdf'))
            report['pdf'][b]['epub_sha256_before']=sha(source(b,'epub'))
            report['pdf'][b]['epub_sha256_after']=sha(temp/(b+'.epub'))
        report['status']='PASS'
        (REPORT/'comparison-after.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
        # Atomic-ish promotion only after all checks pass. No production or release API calls.
        for b in PLAN:
            for ext in ('pdf','epub'): shutil.copyfile(temp/(b+'.'+ext),ROOT/(b+'.'+ext))
    protected()
    print(json.dumps({'status':'PASS','parts':report['part_counts'],'pairs':[{'pair':c['pair'],'matches':c['matching_pairs'],'non_exempt':sum(not m['exempt'] for m in c['matches'])} for c in report['after']]},ensure_ascii=False))
if __name__=='__main__': main()
