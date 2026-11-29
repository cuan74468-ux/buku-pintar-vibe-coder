import zipfile, pathlib, xml.etree.ElementTree as ET, posixpath, json, hashlib
out=pathlib.Path('audit-source');out.mkdir(exist_ok=True)
ns={'c':'urn:oasis:names:tc:opendocument:xmlns:container','o':'http://www.idpf.org/2007/opf'}
for name in ('modal-nekat','tekor','Dapur_Vibe_Coder'):
    p=pathlib.Path(name+'.epub')
    with zipfile.ZipFile(p) as z:
        root=ET.fromstring(z.read('META-INF/container.xml')).find('.//c:rootfile',ns).get('full-path')
        opf=ET.fromstring(z.read(root))
        manifest={x.get('id'):x.get('href') for x in opf.findall('.//o:manifest/o:item',ns)}
        parts=[]
        for i,x in enumerate(opf.findall('.//o:spine/o:itemref',ns),1):
            path=posixpath.normpath(posixpath.join(posixpath.dirname(root),manifest[x.get('idref')]))
            tree=ET.fromstring(z.read(path))
            blocks=[{'tag':n.tag.split('}')[-1],'text':' '.join(''.join(n.itertext()).split())} for n in tree.iter() if n.tag.split('}')[-1] in ('h1','h2','h3','h4','p','li','blockquote') and ''.join(n.itertext()).strip()]
            parts.append({'part':i,'path':path,'blocks':blocks})
        (out/(name+'.json')).write_text(json.dumps(parts,ensure_ascii=False,indent=2))
        (out/(name+'.txt')).write_text('\n\n'.join('=== BAGIAN '+str(a['part'])+' | '+a['path']+' ===\n'+'\n\n'.join(b['text'] for b in a['blocks']) for a in parts))
        print(name,len(parts),sum(len(a['blocks']) for a in parts),hashlib.sha256(p.read_bytes()).hexdigest())
