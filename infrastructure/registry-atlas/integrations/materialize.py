"""Extract one address workspace from a checksummed bundle; no provider execution."""
import argparse,hashlib,zipfile
from pathlib import Path,PurePosixPath
import engine
def materialize(address,destination):
    engine.get(address)
    dest=Path(destination).resolve()
    if dest.exists():raise FileExistsError('destination already exists; choose new directory')
    ref=engine.manifest()['bundles'][engine.bucket(address)]
    bundle=engine.DATA/ref['file']
    if hashlib.sha256(bundle.read_bytes()).hexdigest()!=ref['sha256']:raise ValueError('bundle digest mismatch')
    prefix=address+'/'
    with zipfile.ZipFile(bundle) as z:
        entries=[n for n in z.namelist() if n.startswith(prefix)]
        if not entries:raise KeyError('workspace missing from bundle')
        checked=[]
        for name in entries:
            p=PurePosixPath(name[len(prefix):])
            if p.is_absolute() or '..' in p.parts or not p.parts or '\\' in str(p):raise ValueError('invalid archive member')
            checked.append((p,z.read(name)))
        dest.mkdir(parents=True,exist_ok=False)
        for p,b in checked:
            out=dest.joinpath(*p.parts);out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(b)
    return {'address':address,'files':len(checked),'destination':str(dest),'executed':False}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('address');p.add_argument('destination');a=p.parse_args();print(materialize(a.address,a.destination))
