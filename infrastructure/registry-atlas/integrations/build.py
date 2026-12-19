"""Pack address-specific integrations, docs and public schema evidence; never run provider code."""
from __future__ import annotations
import argparse,collections,gzip,hashlib,json,pathlib,sys,zipfile
import engine
ROOT=pathlib.Path(__file__).resolve().parent
DATA=ROOT/'data'
def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def write(rel,obj):
    p=DATA/rel;p.parent.mkdir(parents=True,exist_ok=True)
    b=gzip.compress(json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode(),compresslevel=9,mtime=0)
    p.write_bytes(b)
    return {'file':str(rel),'count':len(obj),'sha256':hashlib.sha256(b).hexdigest()}
def adapter(address):
    return f'''"""Offline adapter for {address}. Requires shared Scout integration engine on PYTHONPATH."""
import sys
import engine
ADDRESS = {address!r}

def describe():
    return engine.get(ADDRESS)

def documentation():
    return engine.markdown(ADDRESS)

def initialize_configuration():
    return engine.provider_config(describe())

def list_objects(kind="", query="", offset=0, limit=25):
    return engine.list_objects(ADDRESS, kind, query, offset, limit)

def inspect_object(kind, name):
    return engine.inspect_object(ADDRESS, kind, name)

def build_configuration(kind, name, inputs, provider_inputs=None, local_name="example",
                        allow_document_draft=False, raw_schema=None):
    return engine.build_terraform(ADDRESS, kind, name, inputs, provider_inputs,
                                  local_name, allow_document_draft, raw_schema)

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("describe","objects","inspect","init","build","documentation"):
        raise SystemExit("usage: adapter.py describe|objects|inspect|init|build|documentation [options]")
    sys.argv.insert(2, ADDRESS)
    engine.cli()
'''
def add(z,name,body):
    zi=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16
    z.writestr(zi,body,compresslevel=9)
def main():
    p=argparse.ArgumentParser();p.add_argument('--research',type=pathlib.Path,required=True);a=p.parse_args();research=a.research
    # Snapshot research files at build time; later observations must go through a refresh.
    observed={}
    for path in sorted((research/'terraform').glob('*.json')):
        x=read(path);observed[x['address']]=x
    details=collections.defaultdict(list)
    for path in sorted((research/'doc_details').glob('*.json')):
        x=read(path);details[x['address']].append(x)
    known={}
    for path in sorted(engine.INFRA.glob('*/metadata.json')):
        d=path.parent
        if not (d/'index.json').exists() or not (d/'provider-schema.json').exists():continue
        m=read(path)
        if m.get('schema_sha256') and m.get('source') and m.get('version'):
            known[m['source']]={'directory':d.name,'version':m['version'],'schema_sha256':m['schema_sha256']}
    records=collections.defaultdict(list);counts=collections.Counter();quarantine=[]
    for r in engine.frontier.iter_addresses():
        address=r['address'];counts['discovery_records']+=1
        if not engine.frontier.ADDRESS.fullmatch(address):
            quarantine.append({'address':address,'status':'quarantined malformed discovery path','provenance':r['registries']});continue
        pin=r.get('recommended_pin');tf=r.get('registries',{}).get('terraform',{});tofu=r.get('registries',{}).get('opentofu',{})
        md=observed.get(address);e=known.get(address)
        out={'address':address,'category':r['classification']['category'],'classification_basis':r['classification']['basis'],
             'repository':r.get('repository_group'),'registry_url':tf.get('registry_page') or tofu.get('registry_page'),'pin':pin,
             'existing_schema':e,'document_probe_status':md['status'] if md else 'not attempted',
             'document_probe_source':md['url'] if md else None,'documents':[],'details':[],
             'pulumi_exact_matches':r.get('pulumi_exact_matches',[]),'live_tested':False,
             'release_evidence':{'terraform_registry_id':tf.get('id'),'terraform_versions_url':tf.get('versions_url'),
                                 'opentofu_git_blob_sha':tofu.get('git_blob_sha'),'opentofu_metadata_path':tofu.get('metadata_path'),
                                 'opentofu_registry_tree_sha':tofu.get('registry_tree_sha'),
                                 'opentofu_latest_observed_stable':tofu.get('latest_observed_stable')}}
        if md:
            counts['terraform_doc_index_attempts']+=1
            if md['status']=='observed':
                out.update(documentation_version=md['version'],documentation_sha256=md['sha256'],documentation_repository=md.get('repository'),documents=md['docs'])
                counts['terraform_doc_indexes_observed']+=1;counts['registry_document_entries']+=len(md['docs'])
                counts['registry_hcl_document_entries']+=sum(x.get('language')=='hcl' for x in md['docs'])
                if not e:out['pin']={'registry':engine.TF_REG,'version':md['version'],'basis':'observed exact public Terraform documentation release response'}
                observed_ids={x['id'] for x in md['docs'] if x.get('id')}
                out['details']=[d for d in details[address] if d['version']==md['version'] and d['document']['id'] in observed_ids]
                counts['detail_attempts']+=len(out['details']);counts['detail_documents_parsed']+=sum(d['status']=='document parsed' for d in out['details'])
                counts['exact_document_object_names']+=sum(bool(d.get('object_name')) for d in out['details'])
                counts['documented_field_records']+=sum(len(d.get('documented_fields',{})) for d in out['details'])
        if e:
            out['pin']={'registry':engine.TF_REG,'version':e['version'],'basis':'previously exported machine schema'}
            counts['existing_schema_addresses']+=1
        if out['pin']:counts['addresses_pinned']+=1
        if not pin and out['pin']:counts['newly_pinned_from_document_release']+=1
        exact=any(d.get('object_name') and d.get('recognized_sections') and not d.get('content_truncated') for d in out['details'])
        state='prior-machine-schema' if e else 'document-draft-capable' if exact else 'document-indexed' if out['documents'] and out['pin'] else 'release-pinned' if out['pin'] else 'release-unresolved'
        out['state']=state;counts[state]+=1;counts['integration_workspaces']+=1
        records[engine.bucket(address)].append(out)
    manifest={'providers':{},'pulumi':[],'bundles':{},'counts':{},'quarantine':write('quarantine.json.gz',quarantine),'scope':'Frozen record-level integration adapters; no cloud execution.'}
    for k,rows in sorted(records.items()):
        rows.sort(key=lambda x:x['address'])
        manifest['providers'][k]=write(f'providers/{k}.json.gz',rows)
    pulumi=[]
    for row in read(engine.ROOT.parent/'data/pulumi.json.gz'):
        key=':'.join(str(row[k]) for k in ('source','publisher','name','version'))
        path=research/'pulumi'/(hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz')
        r=read(path) if path.exists() else {'key':key,'package':row,'status':'not attempted'}
        pulumi.append(r);counts['pulumi_package_records']+=1
        counts['pulumi_shapes_retrieved']+=r['status']=='schema shapes retrieved'
        for field in ('resources','functions','types'):counts['pulumi_'+field]+=len(r.get(field,{}))
    # Individual package shapes grouped by bounded compressed size; keep source identity.
    batch=[]
    def flush():
        if not batch:return
        ref=write(f'pulumi/{len(manifest["pulumi"]):03}.json.gz',batch)
        ref['keys']=[r['key'] for r in batch];manifest['pulumi'].append(ref);batch.clear()
    for r in pulumi:
        batch.append(r)
        raw=json.dumps(batch,separators=(',',':')).encode()
        if len(batch)>=8 or len(raw)>2_000_000:flush()
    flush()
    # Package-specific executable offline adapters and docs including actual token/required-input maps.
    package_bundle=DATA/'pulumi-bundles';package_bundle.mkdir(exist_ok=True)
    manifest['pulumi_bundles']=[]
    for i in range(0,len(pulumi),12):
        part=pulumi[i:i+12];path=package_bundle/f'{i//12:03}.zip'
        with zipfile.ZipFile(path,'w') as z:
            for r in part:
                key=r['key'];slug=hashlib.sha256(key.encode()).hexdigest()[:24]
                code=f'''"""Offline Pulumi adapter for {key}."""
import engine
PACKAGE_KEY={key!r}
def describe():
    return engine.pulumi_ref(PACKAGE_KEY)
def objects(kind="resources",query="",offset=0,limit=25):
    return engine.pulumi_objects(PACKAGE_KEY,kind,query,offset,limit)
def inspect(kind,token):
    return engine.pulumi_inspect(PACKAGE_KEY,kind,token)
def resource(token,inputs,logical_name="example"):
    return engine.build_pulumi(PACKAGE_KEY,token,inputs,logical_name)
def invoke(token,inputs,logical_name="result"):
    return engine.build_pulumi_invoke(PACKAGE_KEY,token,inputs,logical_name)
'''
                compile(code,slug+'/adapter.py','exec')
                add(z,slug+'/adapter.py',code)
                lines=[f"# {key}","",f"Status: {r['status']}","",f"Schema URL: {r.get('source')}","",f"SHA-256: {r.get('sha256')}","",
                       "Use the adapter in the repository with the integration engine on PYTHONPATH. Resource and function fragments require an independently installed, reviewed exact Pulumi package. No code was executed against a cloud.","","## Resource tokens and required inputs",""]
                lines += [f"- {t}: {', '.join(v.get('required_inputs',[])) or '(no required input recorded)'}" for t,v in r.get('resources',{}).items()]
                lines+=['','## Function tokens','']+[f"- {t}" for t in r.get('functions',{})]
                add(z,slug+'/README.md','\n'.join(lines)+'\n')
                add(z,slug+'/package.json',json.dumps({'key':key,'package':r['package'],'status':r['status'],'sha256':r.get('sha256')},indent=2))
        manifest['pulumi_bundles'].append({'file':str(path.relative_to(DATA)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'count':len(part),'keys':[r['key'] for r in part]})
    counts['quarantined']=len(quarantine)
    manifest['counts']=dict(counts)
    (DATA/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
    engine.manifest.cache_clear();engine._load.cache_clear()
    # Each address has its own Python adapter, Markdown documentation, metadata and pinned Terraform file when supported.
    for k,rows in sorted(records.items()):
        path=DATA/'bundles'/f'{k}.zip';path.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(path,'w') as z:
            for r in rows:
                address=r['address'];source=adapter(address);compile(source,address+'/adapter.py','exec')
                add(z,address+'/adapter.py',source);add(z,address+'/README.md',engine.markdown(address))
                add(z,address+'/integration.json',json.dumps({k:v for k,v in r.items() if k!='documents'},sort_keys=True,indent=2))
                if r['pin']:add(z,address+'/main.tf.json',json.dumps(engine.provider_config(r),indent=2,sort_keys=True)+'\n')
                for d in r['details']:
                    if not d.get('object_name') or not d.get('recognized_sections') or not r['pin'] or d.get('content_truncated'):continue
                    values={k:{'$variable':'input_'+k} for k,v in d['documented_fields'].items() if v['status']=='required'}
                    try:
                        built=engine.build_terraform(address,d['kind'],d['object_name'],values,allow_document_draft=True)
                    except (ValueError,KeyError):continue
                    name='examples/'+d['kind']+'-'+d['object_name']+'.draft.tf.json'
                    add(z,address+'/'+name,json.dumps(built['configuration'],sort_keys=True,indent=2)+'\n')
                    counts['generated_object_configuration_examples']+=1
        manifest['bundles'][k]={'file':str(path.relative_to(DATA)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'count':len(rows)}
    manifest['counts']=dict(counts)
    (DATA/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(counts,indent=2))
if __name__=='__main__':main()
