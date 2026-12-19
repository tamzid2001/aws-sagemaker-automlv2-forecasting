import argparse, json, pathlib, re, collections, shutil, gzip, base64, hashlib
parser=argparse.ArgumentParser(); parser.add_argument("--schemas",type=pathlib.Path,required=True);parser.add_argument("--research",type=pathlib.Path,required=True);parser.add_argument("--output",type=pathlib.Path,required=True);args=parser.parse_args()
SRC=args.schemas; RESEARCH=args.research
OUT=args.output
if OUT.exists(): raise SystemExit('Output must be a new directory; do not overwrite the checked-in catalog')
(OUT/'expanded-tools').mkdir(parents=True)
shutil.copyfile(pathlib.Path(__file__).with_name('tf_catalog.py'),OUT/'expanded-tools'/'tf_catalog.py')
names={'alibaba':'Alibaba Cloud','tencent':'Tencent Cloud','huawei':'Huawei Cloud','ibm':'IBM Cloud','baidu':'Baidu AI Cloud','akamai':'Akamai Cloud Computing (Linode)','databricks':'Databricks','coreweave':'CoreWeave','cloudflare':'Cloudflare','digitalocean':'DigitalOcean','ovhcloud':'OVHcloud','hetzner':'Hetzner Cloud','vultr':'Vultr','scaleway':'Scaleway','naver':'NAVER Cloud Platform'}
kinds={'resource':'resource_schemas','data':'data_source_schemas','ephemeral':'ephemeral_resource_schemas','function':'functions'}
directories={'resource':'resources','data':'data_sources','ephemeral':'ephemeral','function':'functions'}
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def dump(p,d,compact=True):
 raw=(json.dumps(d,sort_keys=True,ensure_ascii=True,separators=(',',':') if compact else None,indent=None if compact else 2)+'\n').encode()
 if p.parent.name=='catalog' and len(raw)>5000: raw=(json.dumps({'encoding':'gzip+base64','sha256':hashlib.sha256(raw).hexdigest(),'data':base64.b64encode(gzip.compress(raw,mtime=0)).decode()},separators=(',',':'))+'\n').encode()
 write(p,raw.decode())
def attr(v):
 x={k:v[k] for k in ('type','required','optional','computed','sensitive','deprecated','write_only') if k in v}
 if 'nested_type' in v:x['nested']=nested(v['nested_type'])
 return x
def normalize(b):
 return {'attributes':{k:attr(v) for k,v in b.get('attributes',{}).items()},'blocks':{k:nested(v) for k,v in b.get('block_types',{}).items()},**({'deprecated':True} if b.get('deprecated') else {})}
def nested(v):
 res={'mode':v.get('nesting_mode','single')}
 if 'min_items' in v:res['min']=v['min_items']
 if 'max_items' in v:res['max']=v['max_items']
 if 'block' in v:res['block']=normalize(v['block'])
 else:res.update(normalize(v))
 return res
def fn(v):
 def par(p): return {k:p[k] for k in ('name','type','allow_null_value','allow_unknown_values') if k in p}
 return {'parameters':[par(p) for p in v.get('parameters',[])],'return':v.get('return',{}).get('type','dynamic'),**({'variadic_parameter':par(v['variadic_parameter'])} if 'variadic_parameter' in v else {})}
def wrapper(kind,name,shard):
 return f'''#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for {kind} {name}."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], {kind!r}, {name!r}, {shard!r})
'''
all_metadata=[]
for provider,name in names.items():
 d=OUT/provider; sd=SRC/provider; data=json.loads((sd/'schema.json').read_text()); meta=json.loads((sd/'metadata.json').read_text())
 research=json.loads((RESEARCH/(provider+'.json')).read_text())
 source,version=meta['source'],meta['version']; short=source.split('/')[-1]
 meta.update({'display_name':name,'registry':f'https://registry.terraform.io/providers/{source}/{version}/docs','source_repository':'https://github.com/'+research['repo'],'research_revision':research['revision'],'official_docs':research['official_docs'],'sdk_reference':research['sdk'],'upstream_documentation_paths':len(research['docs']),'upstream_example_paths':len(research['examples']),'source_tree_truncated':research['truncated'],'schema_sha256':__import__('hashlib').sha256((sd/'schema.json').read_bytes()).hexdigest(),'catalog_basis':'Terraform provider plugin schema; names are resource/data source/ephemeral/function types, not marketed applications'})
 meta['provider_required']=[k for k,v in data.get('provider',{}).get('block',{}).get('attributes',{}).items() if v.get('required')]
 dump(d/'metadata.json',meta,False);dump(d/'upstream-index.json',research,False)
 dump(d/'provider-schema.json',normalize(data.get('provider',{}).get('block',{})))
 indices={k:{} for k in kinds}; families=collections.defaultdict(lambda:collections.defaultdict(list))
 for kind,raw in kinds.items():
  chunks=collections.defaultdict(list)
  for n,s in sorted(data.get(raw,{}).items()):
   assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',n),n
   family=n.removeprefix(short+'_').split('_')[0] if kind!='function' else 'provider-functions'
   families[family][kind].append(n)
   spec=fn(s) if kind=='function' else normalize(s.get('block',{}))
   chunks[family].append((n,spec))
  for family,records in chunks.items():
   shard_num=0; chunk={}; size=0
   def flush():
    global shard_num,size,chunk
    if not chunk:return
    shard=f'{kind}-{family}-{shard_num:03}.json'; dump(d/'catalog'/shard,chunk)
    for n in chunk:
     indices[kind][n]=shard;write(d/directories[kind]/(n+'.py'),wrapper(kind,n,shard))
    shard_num+=1;size=0;chunk={}
   for n,spec in records:
    length=len(json.dumps(spec,separators=(',',':')))
    if chunk and size+length>85000:flush()
    chunk[n]=spec;size+=length
   flush()
 dump(d/'index.json',indices)
 dump(d/'families.json',families)
 write(d/'catalog.py','''#!/usr/bin/env python3
"""List and generate Terraform JSON for every object in this pinned provider."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run
if __name__ == "__main__":
    run(Path(__file__).resolve().parent)
''')
 for family in sorted(families):
  write(d/'services'/(family+'.py'),f'''#!/usr/bin/env python3
"""Explore and generate code for {name} naming family {family}."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run
if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], family={family!r})
''')
 write(d/'README.md',f'''# {name}
   
Pinned provider: [`{source} {version}`]({meta['registry']}). This snapshot was derived from its actual plugin schema (SHA-256: `{meta['schema_sha256']}`).

| Object type | Entries |
| --- | ---: |
| Managed resources | {meta["resources"]} |
| Data sources | {meta["data_sources"]} |
| Ephemeral resources | {meta["ephemeral_resources"]} |
| Provider functions | {meta["functions"]} |
| Naming families | {len(families)} |

* [Official developer documentation]({meta['official_docs']})
* [Upstream SDK/API]({meta['sdk_reference']})
* [Provider source and examples at indexed revision]({meta['source_repository']}/tree/{meta['research_revision']})
* machine-readable `upstream-index.json`: {meta['upstream_documentation_paths']} documentation paths and {meta['upstream_example_paths']} example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/{provider}/catalog.py --list
python infrastructure/{provider}/catalog.py --kind resource --name {next(iter(indices['resource']))} --schema
python infrastructure/{provider}/catalog.py --kind resource --name {next(iter(indices['resource']))} --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
''')
 meta['families']=len(families); all_metadata.append(meta)
 print(provider, sum(len(v) for v in indices.values()),len(families),flush=True)
dump(OUT/'expanded-tools'/'providers.json',all_metadata,False)
