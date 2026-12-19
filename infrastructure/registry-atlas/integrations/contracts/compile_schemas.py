"""Reduce archived schemas to versioned machine shapes. No plugin installation."""
import collections,gzip,hashlib,json,pathlib,sys,re,io
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import engine
REV='8d27a8e7bf3bbea3e866d821f35200ef4f7cdf87'
BASE='https://raw.githubusercontent.com/iwahbe/terraform-provider-schema-archive/'+REV+'/'
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(x):return json.dumps(x,separators=(',',':'),sort_keys=True).encode()
def pack(x):return gzip.compress(encode(x),compresslevel=6,mtime=0)
def select(raw):
    found={}
    known={r['address']:set(r['registries'].get('opentofu',{}).get('versions',[])) for r in engine.frontier.iter_addresses()}
    for row in raw['status']:
        key=(row['org']+'/'+row['name']).lower()
        if row['registry']!='registry.opentofu.org':continue
        valid=[v['version'] for v in row['versions'] if v['status']=='done' and re.fullmatch(r'v\d+\.\d+\.\d+',v['version']) and v['version'][1:] in known.get(key,set())]
        if valid:found[key]=row['org'][:2]+'/'+row['org']+'/'+row['name']+'/'+max(valid,key=lambda x:tuple(map(int,x[1:].split('.'))))
    return found
def compile_schema(file):
    b=file.read_bytes()
    with gzip.GzipFile(fileobj=io.BytesIO(b)) as stream:raw=stream.read(220000001)
    if len(raw)>220000000:raise ValueError('size cap')
    d=json.loads(raw)
    def shape(s):return engine.normalize(s['block'])
    model={'provider':shape(d['provider'])}
    for k,field in [('resource','resource_schemas'),('data','data_source_schemas'),('ephemeral','ephemeral_resource_schemas')]:
        model[k]={n:shape(s) for n,s in d.get(field,{}).items()}
    model['function']={n:{'parameters':[{k:v for k,v in p.items() if k not in ('description','description_kind')} for p in fn.get('parameters',[])],
        'return':fn.get('return'),'variadic_parameter':{k:v for k,v in (fn.get('variadic_parameter') or {}).items() if k not in ('description','description_kind')}} for n,fn in d.get('functions',{}).items()}
    return model,sha(b)
def main(folder):
    raw=(folder/'frozen.json').read_bytes()
    if sha(raw)!='562a5c5a081e0ed09bfff15059a6e958d5ce40b18b6eb6a3cb8db61f821b1d7a':raise ValueError('archive index drift')
    hits=select(json.loads(raw));target=ROOT/'schemas';target.mkdir(exist_ok=True)
    counts=collections.Counter();batch={};size=0;files=[];missing={};rows={}
    def flush():
        nonlocal size
        if not batch:return
        b=pack(batch);name=f'{len(files):03}.json.gz'
        ref={'file':name,'sha256':sha(b),'keys':list(batch)}
        if len(b)>550000:
            ref['parts']=[]
            for start in range(0,len(b),500000):
                part=name+'.'+str(start//500000)
                (target/part).write_bytes(b[start:start+500000])
                ref['parts'].append(part)
        else:(target/name).write_bytes(b)
        files.append(ref)
        batch.clear();size=0
    large={'metio/k8s','public-cloud-wl/aws'}
    for key,label in sorted(hits.items(),key=lambda pair:(pair[0] in large,pair[0])):
        if key in large:flush()
        path=folder/'cached'/(key.replace('/','@')+'.gz')
        if not path.exists():missing[key]='unavailable';continue
        try:model,digest=compile_schema(path)
        except Exception as exc:missing[key]=type(exc).__name__;continue
        row={'address':key,'version':label.split('/')[-1][1:],'archive_path':'schema-archive/registry.opentofu.org/'+label+'/schema.json.gz','source_sha256':digest,
            'counts':{k:len(model[k]) for k in ('resource','data','ephemeral','function')}}
        counts.update(row['counts']);counts['addresses']+=1
        row['model']=model
        n=len(pack(row))
        if size+n>220000 or len(batch)>=100:flush()
        batch[key]=row;size+=n
    flush()
    index={'base':BASE,'index_sha256':sha(raw),'counts':dict(counts),'candidates':len(hits),'missing':missing,'files':files}
    (ROOT/'schemas.json').write_bytes(encode(index))
    print(counts,len(files),len(missing),flush=True)
if __name__=='__main__':main(pathlib.Path(sys.argv[1]))
