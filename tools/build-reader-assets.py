"""Build safe lightweight reader archives from exact published EPUB files.
The download files are immutable. Only the externalized cover is omitted."""
from pathlib import Path, PurePosixPath
import json, zipfile, hashlib, sys
root=Path(__file__).resolve().parents[1]
target=root/'assets'/'readers'
books=json.loads((root/'data/books.json').read_text())['books']
MAX_ENTRY=8*1024*1024
MAX_TOTAL=32*1024*1024
MAX_ARCHIVE=12*1024*1024
check='--check' in sys.argv
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def valid_name(n):
    p=PurePosixPath(n)
    return not p.is_absolute() and '..' not in p.parts and '\\' not in n
def entries(z):
    names=z.namelist()
    assert len(names)<=1000 and len(names)==len(set(names))
    assert all(valid_name(i.filename) and not i.flag_bits&1 and i.file_size<=MAX_ENTRY for i in z.infolist())
    assert sum(i.file_size for i in z.infolist())<=MAX_TOTAL
    return names
if not check: target.mkdir(parents=True,exist_ok=True)
manifest={}
for b in books:
    if b['status']!='published': continue
    id=b['id']
    assert id and all(c in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in id)
    epub=(root/b['downloads']['epub']).resolve()
    assert epub.is_relative_to(root) and epub.stat().st_size<=MAX_ARCHIVE
    cover=b['coverPath']
    dest=target/(id+'.zip')
    with zipfile.ZipFile(epub) as z:
        names=entries(z)
        assert cover in names, f'Cover missing: {id}'
        keep=[n for n in names if n!=cover]
        if not check:
            with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as output:
                for n in keep:
                    info=zipfile.ZipInfo(n,date_time=(2026,11,30,0,0,0))
                    info.compress_type=zipfile.ZIP_DEFLATED
                    output.writestr(info,z.read(n),compresslevel=9)
        assert dest.is_file() and dest.stat().st_size<=MAX_ARCHIVE
        with zipfile.ZipFile(dest) as built:
            assert set(entries(built))==set(keep)
            for n in keep: assert built.read(n)==z.read(n), (id,n)
    manifest[id]={'source':b['downloads']['epub'],'sourceSha256':digest(epub),'archive':'assets/readers/'+dest.name,'sha256':digest(dest),'bytes':dest.stat().st_size}
    print('PASS reader archive',id,epub.stat().st_size,'=>',dest.stat().st_size)
manifest_path=target/'manifest.json'
if check:
    assert json.loads(manifest_path.read_text())==manifest
else:
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
assert set(p.name for p in target.iterdir())=={'manifest.json'}|{id+'.zip' for id in manifest}
