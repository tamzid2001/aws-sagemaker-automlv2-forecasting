"""Offline integration runtime: never installs, executes or calls providers."""
from __future__ import annotations
import argparse, functools, gzip, hashlib, json, math, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INFRA=ROOT.parents[1]
sys.path.insert(0,str(ROOT.parent/'frontier'))
import catalog as frontier
sys.path.insert(0,str(INFRA/'next-tools'))
import tf_catalog
DATA=ROOT/'data'
IDENT=re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
OBJECT=re.compile(r'^[A-Za-z_][A-Za-z0-9_-]*$')
SECRET=re.compile(r'password|passwd|secret|token|private.?key|access.?key|api.?key|credential|authorization',re.I)
RESERVED={'provider','count','for_each','depends_on','lifecycle','provisioner','connection'}
TF_REG='registry.terraform.io';TOFU_REG='registry.opentofu.org'

@functools.lru_cache(maxsize=1)
def manifest():
    return json.loads((DATA/'manifest.json').read_text())

@functools.lru_cache(maxsize=10)
def _load(file,digest):
    p=(DATA/file).resolve()
    if DATA.resolve() not in p.parents:raise ValueError('invalid shard path')
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('integrity mismatch')
    return json.loads(gzip.decompress(raw))

def load_shard(ref):
    x=_load(ref['file'],ref['sha256'])
    if len(x)!=ref['count']:raise ValueError('record count mismatch')
    return x

def bucket(address):
    return f"{int(hashlib.sha256(address.encode()).hexdigest()[:2],16)%64:02x}"

def get(address):
    if not isinstance(address,str) or not frontier.ADDRESS.fullmatch(address):raise ValueError('exact namespace/provider required')
    for r in load_shard(manifest()['providers'][bucket(address)]):
        if r['address']==address:return r
    raise KeyError('address absent from discovery snapshot')

def all_records():
    for ref in manifest()['providers'].values():yield from load_shard(ref)

def page(rows,offset,limit):
    return frontier._page(rows,offset,limit)

def summary():
    return {**manifest()['counts'],'scope':'offline integration workspaces, not live deployments'}

def search(query='',state='',offset=0,limit=25):
    q=query.casefold()
    return page(({'address':r['address'],'state':r['state'],'pin':r['pin'],'schema_catalog':r.get('existing_schema'),'document_count':len(r.get('documents',[])),'detailed_count':len(r.get('details',[]))}
                 for r in all_records() if q in r['address'] and (not state or state==r['state'])),offset,limit)

def provider_config(r):
    pin=r.get('pin')
    if not pin:raise ValueError('no observed stable release metadata')
    if pin['registry'] not in {TF_REG,TOFU_REG} or not frontier.VERSION.fullmatch(pin['version']):raise ValueError('invalid pin')
    return {'terraform':{'required_providers':{'target':{'source':pin['registry']+'/'+r['address'],'version':'= '+pin['version']}}}}

def existing(address):
    r=get(address);e=r.get('existing_schema')
    if not e:return None
    path=(INFRA/e['directory']).resolve()
    if INFRA.resolve() not in path.parents:raise ValueError('catalog path escape')
    md=tf_catalog.read_json(path/'metadata.json')
    if md['source']!=address or md['version']!=e['version'] or md.get('schema_sha256')!=e['schema_sha256']:raise ValueError('existing catalog identity mismatch')
    return path,md,tf_catalog.read_json(path/'index.json')

def list_objects(address,kind='',query='',offset=0,limit=25):
    r=get(address);base=existing(address);q=query.casefold()
    if kind and kind not in ('resource','data','ephemeral','function','overview'):raise ValueError('invalid kind')
    rows=[]
    if base:
        for k,items in base[2].items():
            rows += [{'kind':k,'name':n,'evidence':'previous exported schema','version':base[1]['version']} for n in items]
    for d in r.get('details',[]):
        if d.get('object_name'):
            rows.append({'kind':d['kind'],'name':d['object_name'],'evidence':'document-derived exact identifier','document_id':d['document']['id'],'version':d['version']})
    cmap={'resources':'resource','data-sources':'data','ephemeral-resources':'ephemeral','functions':'function','overview':'overview'}
    for d in r.get('documents',[]):
        if d.get('language')=='hcl' and d.get('category') in cmap:
            rows.append({'kind':cmap[d['category']],'name':None,'slug':d.get('slug'),'evidence':'registry documentation index only','document_id':d.get('id'),'version':r['documentation_version']})
    return page((x for x in rows if (not kind or x['kind']==kind) and q in (x.get('name') or x.get('slug') or '').casefold()),offset,limit)

def inspect_object(address,kind,name):
    r=get(address);base=existing(address)
    if base and name in base[2].get(kind,{}):
        path,md,index=base
        file=(path/'catalog'/index[kind][name]).resolve()
        if (path/'catalog').resolve() not in file.parents:raise ValueError('catalog file escape')
        return {'evidence':'previous exported schema','address':address,'version':md['version'],'kind':kind,'name':name,'schema':tf_catalog.read_json(file)[name]}
    for d in r.get('details',[]):
        if d.get('object_name')==name and d['kind']==kind:return {'evidence':'documentation derived, not machine schema',**d}
    raise KeyError('no exact object identifier with evidence')

def variable(v,variables,path):
    if isinstance(v,dict) and set(v)=={'$variable'}:
        name=v['$variable']
        if not isinstance(name,str) or not IDENT.fullmatch(name):raise ValueError(f'{path}: invalid variable identifier')
        variables[name]={'type':'any','sensitive':True,'nullable':False}
        return '$'+'{var.'+name+'}'
    return None

def literal(v,path='value',depth=0):
    if depth>40:raise ValueError('input nesting cap')
    if v is None:raise ValueError(f'{path}: omit null')
    if type(v) in (bool,int):return v
    if type(v) is float:
        if not math.isfinite(v):raise ValueError('non-finite number')
        return v
    if isinstance(v,str):return tf_catalog.literal(v)
    if isinstance(v,list):return [literal(x,path,depth+1) for x in v]
    if isinstance(v,dict):
        if any(not isinstance(k,str) or SECRET.search(k) for k in v):raise ValueError(f'{path}: sensitive/invalid nested key; defer variable')
        return {tf_catalog.literal(k):literal(x,path,depth+1) for k,x in v.items()}
    raise ValueError('unsupported value')

def strict_type(v,t,path):
    if v is None:raise ValueError(f'{path}: null unsupported')
    if t=='dynamic':return
    if t=='string' and isinstance(v,str):return
    if t=='bool' and type(v) is bool:return
    if t=='number' and type(v) in (int,float) and (type(v) is int or math.isfinite(v)):return
    if isinstance(t,list) and len(t)==2:
        mode,inner=t
        if mode in ('list','set') and isinstance(v,list):
            for item in v:strict_type(item,inner,path)
            return
        if mode=='map' and isinstance(v,dict):
            for item in v.values():strict_type(item,inner,path)
            return
        if mode=='tuple' and isinstance(v,list) and len(v)==len(inner):
            for x,typ in zip(v,inner):strict_type(x,typ,path)
            return
        if mode=='object' and isinstance(v,dict) and set(v)==set(inner):
            for k,typ in inner.items():strict_type(v[k],typ,path+'.'+k)
            return
    raise ValueError(f'{path}: incompatible or unsupported schema type')

def nest(v,n,variables,path,depth):
    mode=n.get('mode','single');shape=n.get('block',n)
    if mode in ('single','group'):return block(v,shape,variables,path,depth+1)
    if mode in ('list','set','map') and isinstance(v,dict if mode=='map' else list):
        if len(v)<n.get('min',0) or (n.get('max',0)>0 and len(v)>n['max']):raise ValueError(f'{path}: invalid cardinality')
        if mode=='map':return {tf_catalog.literal(k):block(x,shape,variables,path,depth+1) for k,x in v.items()}
        return [block(x,shape,variables,path,depth+1) for x in v]
    raise ValueError(f'{path}: unsupported nesting shape')

def block(values,schema,variables,path='input',depth=0):
    if depth>40 or not isinstance(values,dict):raise ValueError(f'{path}: expected bounded object')
    attrs=schema.get('attributes',{});blocks=schema.get('blocks',{})
    if set(values)-set(attrs)-set(blocks):raise ValueError(f'{path}: unknown fields')
    if depth==0 and RESERVED.intersection(values):raise ValueError(f'{path}: reserved meta-argument')
    missing=[k for k,v in attrs.items() if v.get('required') and k not in values]+[k for k,v in blocks.items() if v.get('min',0)>0 and k not in values]
    if missing:raise ValueError(f'{path}: missing required fields {missing}')
    out={}
    for k,v in values.items():
        p=path+'.'+k
        if k in blocks:out[k]=nest(v,blocks[k],variables,p,depth);continue
        s=attrs[k]
        if not (s.get('required') or s.get('optional')):raise ValueError(f'{p}: read-only field')
        ref=variable(v,variables,p)
        if ref is not None:out[k]=ref;continue
        if SECRET.search(k) or s.get('sensitive') or s.get('write_only'):raise ValueError(f'{p}: use deferred variable')
        if 'nested' in s:out[k]=nest(v,s['nested'],variables,p,depth);continue
        strict_type(v,s.get('type'),p);out[k]=literal(v,p)
    return out

def normalize(raw):
    out={'attributes':{},'blocks':{}}
    for k,a in raw.get('attributes',{}).items():
        s={f:a[f] for f in ('required','optional','computed','sensitive','write_only','type') if f in a}
        if 'nested_type' in a:
            n=a['nested_type'];s['nested']={**normalize({'attributes':n.get('attributes',{})}),'mode':n['nesting_mode']}
        out['attributes'][k]=s
    for k,b in raw.get('block_types',{}).items():
        out['blocks'][k]={'mode':b['nesting_mode'],'min':b.get('min_items',0),'max':b.get('max_items',0),'block':normalize(b['block'])}
    return out

def raw_shape(r,raw,kind,name):
    source=r['pin']['registry']+'/'+r['address']
    if not isinstance(raw,dict) or str(raw.get('format_version','')).split('.')[0]!='1':raise ValueError('unsupported schema format')
    schemas=raw.get('provider_schemas',{})
    if source not in schemas:raise ValueError('schema source differs from pinned source')
    s=schemas[source];group={'resource':'resource_schemas','data':'data_source_schemas','ephemeral':'ephemeral_resource_schemas'}[kind]
    if name not in s.get(group,{}):raise KeyError('object absent from imported schema')
    return normalize(s[group][name]['block']),normalize(s.get('provider',{}).get('block',{}))

def doc_block(values,doc,variables):
    if not isinstance(values,dict):raise ValueError('expected object')
    if doc.get('content_truncated') or not doc.get('recognized_sections'):raise ValueError('incomplete document sections; import actual schema')
    fields=doc.get('documented_fields',{})
    if set(values)-set(fields) or RESERVED.intersection(values):raise ValueError('unknown or reserved field')
    if any(k not in values for k,v in fields.items() if v['status']=='required'):raise ValueError('missing documented required input')
    out={}
    for k,v in values.items():
        f=fields[k];typ=f['documented_type'].casefold()
        if f['status']=='computed':raise ValueError('read-only documented field')
        ref=variable(v,variables,k)
        if ref is not None:out[k]=ref;continue
        if 'sensitive' in typ or SECRET.search(k):raise ValueError('sensitive input requires variable')
        simple={'string':'string','number':'number','boolean':'bool','bool':'bool'}
        t=typ.split(',')[0].strip()
        if t not in simple:raise ValueError('complex documentation type requires actual schema or variable')
        strict_type(v,simple[t],k);out[k]=literal(v,k)
    return out

def build_terraform(address,kind,name,inputs,provider_inputs=None,local_name='example',allow_document_draft=False,raw_schema=None):
    if kind not in ('resource','data','ephemeral') or not OBJECT.fullmatch(name) or not IDENT.fullmatch(local_name):raise ValueError('invalid kind or name')
    r=get(address);cfg=provider_config(r);vars={};provider_inputs={} if provider_inputs is None else provider_inputs;base=existing(address)
    if raw_schema is not None:
        shape,ps=raw_shape(r,raw_schema,kind,name);evidence='caller-supplied schema; release provenance not independently verified';compiled=block(inputs,shape,vars)
    elif base and name in base[2].get(kind,{}):
        shape=inspect_object(address,kind,name)['schema'];ps=tf_catalog.read_json(base[0]/'provider-schema.json')
        if base[1]['version']!=r['pin']['version'] or r['pin']['registry']!=TF_REG:raise ValueError('existing schema pin mismatch')
        evidence='previous exported machine schema';compiled=block(inputs,shape,vars)
    elif allow_document_draft:
        matches=[d for d in r.get('details',[]) if d.get('object_name')==name and d['kind']==kind and d['version']==r['pin']['version'] and r['pin']['registry']==TF_REG]
        if len(matches)!=1:raise ValueError('no exact documentation evidence for selected pin')
        if provider_inputs:raise ValueError('provider configuration requires machine schema')
        ps=None;evidence='document-derived draft, not machine schema';compiled=doc_block(inputs,matches[0],vars)
    else:raise ValueError('machine schema missing; use reviewed schema import or explicit doc draft')
    if ps is not None:
        if not isinstance(provider_inputs,dict) or any(not (isinstance(v,dict) and set(v)=={'$variable'}) for v in provider_inputs.values()):raise ValueError('provider configuration requires deferred variables')
        provider_inputs={**{k:{'$variable':'provider_'+k} for k,v in ps.get('attributes',{}).items() if v.get('required')},**provider_inputs}
        pbody=block(provider_inputs,ps,vars,'provider')
        if pbody:cfg['provider']={'target':pbody}
    compiled['provider']='target';cfg[kind]={name:{local_name:compiled}}
    if vars:cfg['variable']=vars
    return {'address':address,'pin':r['pin'],'evidence':evidence,'configuration':cfg,'executed':False,'approval_required':True}

def pulumi_ref(key):
    for ref in manifest()['pulumi']:
        if key in ref['keys']:return next(r for r in load_shard(ref) if r['key']==key)
    raise KeyError('unknown Pulumi package')

def pulumi_search(query='',offset=0,limit=25):
    return page(({'key':r['key'],'status':r['status'],'schema_name':r.get('schema_name'),'resources':len(r.get('resources',{})),'functions':len(r.get('functions',{}))}
                 for ref in manifest()['pulumi'] for r in load_shard(ref) if query.casefold() in r['key'].casefold()),offset,limit)

def pulumi_objects(key,kind='resources',query='',offset=0,limit=25):
    if kind not in ('resources','functions','types'):raise ValueError('invalid kind')
    p=pulumi_ref(key)
    return page(({'token':x,'kind':kind} for x in p.get(kind,{}) if query.casefold() in x.casefold()),offset,limit)

def pulumi_inspect(key,kind,token):
    if kind not in ('resources','functions','types'):raise ValueError('invalid kind')
    r=pulumi_ref(key)
    return {'key':key,'source':r.get('source'),'sha256':r.get('sha256'),'schema':r.get(kind,{})[token]}

def pulumi_value(v,s,types,path,depth=0):
    if depth>40:raise ValueError('type recursion cap')
    if s.get('secret') or SECRET.search(path.split('.')[-1]):raise ValueError('secret must use separately reviewed Pulumi config')
    ref=s.get('$ref')
    if ref:
        if ref.startswith('#/types/') and ref[8:] in types:return pulumi_value(v,types[ref[8:]],types,path,depth+1)
        raise ValueError('external or special reference requires independent validation')
    if s.get('const_present'):raise ValueError('constant omitted from shape index')
    if s.get('enum_values') and v not in s['enum_values']:raise ValueError('enum mismatch')
    if s.get('oneOf'):
        for branch in s['oneOf']:
            try:return pulumi_value(v,branch,types,path,depth+1)
            except ValueError:pass
        raise ValueError('union mismatch')
    t=s.get('type')
    if t=='array' and isinstance(v,list):return [pulumi_value(x,s.get('items',{}),types,path,depth+1) for x in v]
    if (t=='object' or 'properties' in s) and isinstance(v,dict):
        props=s.get('properties',{});req=set(s.get('required',[]))
        if req-set(v) or (set(v)-set(props) and 'additionalProperties' not in s):raise ValueError('missing or unknown properties')
        return {k:pulumi_value(x,props.get(k,s.get('additionalProperties',{})),types,path+'.'+k,depth+1) for k,x in v.items()}
    simple={'string':'string','boolean':'bool','number':'number','integer':'number'}
    if t=='integer' and type(v) is not int:raise ValueError('expected integer')
    if t not in simple:raise ValueError('unsupported Pulumi type')
    strict_type(v,simple[t],path)
    if isinstance(v,str) and ('$'+'{') in v:raise ValueError('Pulumi interpolation forbidden in literal')
    return v

def build_pulumi(key,token,inputs,logical_name='example'):
    if not IDENT.fullmatch(logical_name) or not isinstance(inputs,dict):raise ValueError('invalid declaration')
    p=pulumi_ref(key);r=p['resources'][token];props=r['inputs']
    if set(inputs)-set(props) or set(r['required_inputs'])-set(inputs):raise ValueError('missing or unknown Pulumi inputs')
    compiled={k:pulumi_value(v,props[k],p['types'],k) for k,v in inputs.items()}
    return {'package_key':key,'schema_sha256':p['sha256'],'project_fragment':{'resources':{logical_name:{'type':token,'properties':compiled}}},
            'installation_required':True,'executed':False,'warning':'Merge into reviewed Pulumi YAML project with separately installed exact package; no bridge version inferred.'}

def build_pulumi_invoke(key,token,inputs,logical_name='result'):
    if not IDENT.fullmatch(logical_name) or not isinstance(inputs,dict):raise ValueError('invalid invoke declaration')
    p=pulumi_ref(key);f=p['functions'][token];shape=f.get('inputs',{})
    if not shape:
        if inputs:raise ValueError('function has no observed input shape')
        cooked={}
    else:
        cooked=pulumi_value(inputs,shape,p['types'],'inputs')
    return {'package_key':key,'schema_sha256':p['sha256'],'project_fragment':{'variables':{logical_name:{'fn::invoke':{'function':token,'arguments':cooked}}}},
            'installation_required':True,'executed':False,'warning':'Invoke fragment only. Do not assume read-only semantics or execute without approval.'}

def markdown(address):
    r=get(address);pin=r['pin'];base=r.get('existing_schema')
    lines=[f"# {address}","",f"Integration state: **{r['state']}**.",f"Category: {r['category']} ({r['classification_basis']}).",
           "",f"Registry documentation: {r.get('registry_url') or 'No observed URL'}",f"Repository evidence: {r.get('repository') or 'Unresolved'}",""]
    if pin:lines += [f"Release pin: `{pin['registry']}/{address}@{pin['version']}` — {pin['basis']}.","",'```json',json.dumps(provider_config(r),indent=2),'```','']
    else:lines += ["No exact stable release observed; configuration generation is blocked.",""]
    e=r.get('release_evidence',{})
    if e.get('terraform_registry_id'):lines += [f"Terraform registry record ID: {e['terraform_registry_id']}; version source: {e.get('terraform_versions_url')}."]
    if e.get('opentofu_git_blob_sha'):
        lines += [f"OpenTofu registry metadata: {e.get('opentofu_metadata_path')} — Git blob {e['opentofu_git_blob_sha']} at {e.get('opentofu_registry_tree_sha')}."]
        latest=e.get('opentofu_latest_observed_stable') or {}
        if latest:
            lines += [f"Observed stable OpenTofu release: {latest.get('version')}; targets: {', '.join(latest.get('platforms',[]))}."]
            linux=latest.get('linux_amd64')
            if linux:lines += [f"Linux/amd64 archive metadata SHA-256: {linux.get('shasum')}; size: {linux.get('size')} bytes. Archive not downloaded or verified in this phase."]
    if base:lines += [f"Previously extracted schema: `{base['directory']}` ({base['version']}; {base['schema_sha256']})."]
    if r.get('documentation_version'):lines += [f"Terraform documentation version: {r['documentation_version']}; {len(r['documents'])} entries. Source digest: {r['documentation_sha256']}."]
    if r.get('pulumi_exact_matches'):
        lines+=['','## Exact Pulumi registry publisher/name matches','']+[f"- {v['source']}:{v['publisher']}:{v['package']}:{v['version']} (schema shape coverage is separate)." for v in r['pulumi_exact_matches']]
    for d in r.get('details',[]):
        if d.get('object_name'):
            lines += ['',f"### {d['kind']}: {d['object_name']}","",f"Source: {d['source']} (version {d['version']}; document-derived).","", "| Field | Access | Documented type |","|---|---|---|"]
            lines += [f"| {k} | {v['status']} | {v['documented_type'].replace('|','/')} |" for k,v in d['documented_fields'].items()]
    docs=[d for d in r.get('documents',[]) if d.get('language')=='hcl']
    if docs:lines+=['','## Registry documentation index','']+[f"- {d.get('category')}: {d.get('slug')} — document ID {d.get('id')}" for d in docs]
    lines+=['','## Offline usage','',f"`python infrastructure/registry-atlas/integrations/engine.py describe {address}`",f"`python infrastructure/registry-atlas/integrations/engine.py objects {address}`",
             '',"Build using exact known resource or data-source identifiers. For new schemas, supply independently reviewed Terraform schema JSON via CLI. Document-only configurations require explicit draft mode.",
             '',"Never install unreviewed providers. Credentialed testing and provisioning require separate approval. No live deployment performed."]
    return '\n'.join(lines)+'\n'

def cli():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['summary','describe','search','objects','inspect','init','build','documentation','pulumi','pulumi-objects','pulumi-inspect','pulumi-build','pulumi-invoke'])
    p.add_argument('subject',nargs='?',default='');p.add_argument('--kind',default='');p.add_argument('--name',default='');p.add_argument('--query',default='');p.add_argument('--offset',type=int,default=0);p.add_argument('--limit',type=int,default=25);p.add_argument('--inputs',type=Path);p.add_argument('--provider-inputs',type=Path);p.add_argument('--schema',type=Path);p.add_argument('--allow-document-draft',action='store_true');a=p.parse_args()
    def j(x):return json.loads(x.read_text()) if x else {}
    actions={'summary':lambda:summary(),'describe':lambda:get(a.subject),'search':lambda:search(a.subject,offset=a.offset,limit=a.limit),'objects':lambda:list_objects(a.subject,a.kind,a.query,a.offset,a.limit),'inspect':lambda:inspect_object(a.subject,a.kind,a.name),'init':lambda:provider_config(get(a.subject)),
             'build':lambda:build_terraform(a.subject,a.kind,a.name,j(a.inputs),j(a.provider_inputs),allow_document_draft=a.allow_document_draft,raw_schema=j(a.schema) if a.schema else None),'documentation':lambda:markdown(a.subject),'pulumi':lambda:pulumi_search(a.subject,a.offset,a.limit),'pulumi-objects':lambda:pulumi_objects(a.subject,a.kind or 'resources',a.query,a.offset,a.limit),'pulumi-inspect':lambda:pulumi_inspect(a.subject,a.kind,a.name),'pulumi-build':lambda:build_pulumi(a.subject,a.name,j(a.inputs)),'pulumi-invoke':lambda:build_pulumi_invoke(a.subject,a.name,j(a.inputs))}
    out=actions[a.command]();print(out if isinstance(out,str) else json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':cli()
