"""Verify archived schemas beyond the original stable set against exact release membership."""
import collections,json,pathlib,sys,re,hashlib
from compile_schemas import ROOT,BASE,sha,pack,compile_schema,engine

def rebuild(d):
    root=ROOT/'extra'
    root.mkdir(exist_ok=True)
    version_bytes=(d/'velodb.json').read_bytes()
    known={r['address']:r['registries'].get('opentofu',{}).get('versions',[]) for r in engine.frontier.iter_addresses()}
    known['velodb/velodb']=[v['version'] for v in json.loads(version_bytes)['versions']]
    files=[];batch={};counts=collections.Counter();size=0
    index_bytes=(d.parent/'deep/frozen.json').read_bytes()
    if sha(index_bytes)!=json.loads((ROOT/'schemas.json').read_bytes())['index_sha256']:raise ValueError('index drift')
    eligible=set()
    for row in json.loads(index_bytes)['status']:
        if row['registry']!='registry.opentofu.org':continue
        for v in row['versions']:
            if v['status']=='done':
                eligible.add('/'.join([row['org'][:2],row['org'],row['name'],v['version']]))
    def flush():
        nonlocal size
        if not batch:return
        b=pack(batch);name=f'{len(files):03}.json.gz';parts=[]
        for i in range(0,len(b),400000):
            file=name if len(b)<=400000 else name+'.'+str(i//400000)
            (root/file).write_bytes(b[i:i+400000]);parts.append(file)
        files.append(dict(file=name,parts=parts,keys=list(batch),sha256=sha(b)))
        batch.clear();size=0
    for a,label in sorted(json.loads((d/'hits.json').read_bytes()).items()):
        version=label.split('/')[-1][1:]
        if label not in eligible or '/'.join(label.split('/')[1:3]).lower()!=a or version not in known[a]:raise ValueError(a)
        model,digest=compile_schema(d/'cached'/(a.replace('/','@')+'.gz'))
        c={key:len(model[key]) for key in ('resource','data','ephemeral','function')}
        counts.update(c);counts['addresses']+=1
        item=dict(address=a,version=version,model=model,source_sha256=digest,counts=c,archive_path='schema-archive/registry.opentofu.org/'+label+'/schema.json.gz')
        n=len(pack(item))
        if size+n>230000:flush()
        batch[a]=item;size+=n
    flush()
    manifest=dict(files=files,counts=counts,additional_registry={'source':'https://registry.opentofu.org/v1/providers/velodb/velodb/versions','sha256':sha(version_bytes),'versions':known['velodb/velodb']})
    (ROOT/'extra.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(counts)
if __name__=='__main__':rebuild(pathlib.Path(sys.argv[1]))
