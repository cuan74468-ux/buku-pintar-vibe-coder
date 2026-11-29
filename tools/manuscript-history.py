import subprocess,zipfile,io,xml.etree.ElementTree as E,posixpath,collections,json
NS={'c':'urn:oasis:names:tc:opendocument:xmlns:container','o':'http://www.idpf.org/2007/opf'}
def read(ref,path):
    data=subprocess.check_output(['git','show',ref+':'+path])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        op=E.fromstring(z.read('META-INF/container.xml')).find('.//c:rootfile',NS).get('full-path'); root=E.fromstring(z.read(op))
        m={i.get('id'):i.get('href') for i in root.findall('.//o:manifest/o:item',NS)}
        rows=[]
        for x in root.findall('.//o:spine/o:itemref',NS):
            p=posixpath.normpath(posixpath.join(posixpath.dirname(op),m[x.get('idref')]))
            t=E.fromstring(z.read(p)); blocks=[' '.join(''.join(n.itertext()).split()) for n in t.iter() if n.tag.split('}')[-1] in ('h1','h2','h3','h4','p','li','blockquote') and ''.join(n.itertext()).strip()]
            body=next((n for n in t.iter() if n.tag.split('}')[-1]=='body'),t)
            # use joined nonempty text nodes to count table and code material too
            full=' '.join(s.strip() for s in body.itertext() if s.strip())
            rows.append({'path':p,'words':sum(len(s.split()) for s in blocks),'full_words':len(full.split()),'blocks':blocks,'heading':next((' '.join(''.join(n.itertext()).split()) for n in t.iter() if n.tag.split('}')[-1] in ('h1','h2')),p),'full':full})
        return rows
cases=[('modal-nekat','63485e967df7e269242ca9a6827133d3a8874af8','modal-nekat.epub','modal-nekat.epub'),('tekor','63485e967df7e269242ca9a6827133d3a8874af8','tekor.epub','tekor.epub'),('dapur','c8c4a7a9f092c6103f7b191c36a082e59c26e2bd','Buku_Pintar_Vibe_Coder_Edisi1.epub','Dapur_Vibe_Coder.epub')]
out={}
for name,ref,old,new in cases:
    a,b=read(ref,old),read('12b1bec6d4f379def5f19b07e3ddbd4dae5d194c',new)
    summary=lambda r:{'parts':len(r),'words':sum(x['words'] for x in r),'full_words':sum(x['full_words'] for x in r),'headings':[(x['heading'],x['full_words']) for x in r]}
    out[name]={'old_ref':ref,'old':summary(a),'current':summary(b),'old_content':a,'current_content':b}
    print(name,json.dumps({'old':summary(a),'current':summary(b)},ensure_ascii=False))
from pathlib import Path
Path('history-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
