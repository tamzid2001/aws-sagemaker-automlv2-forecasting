"""Read version-specific archived OpenTofu shapes separately from the earlier Terraform pins."""
import functools,gzip,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import engine
INDEX=json.loads((ROOT/'schemas.json').read_text())
EXTRA=json.loads((ROOT/'extra.json').read_text())
for group in EXTRA['files']:INDEX['files'].append({**group,'directory':'extra'})
for kind,count in EXTRA['counts'].items():INDEX['counts'][kind]+=count
FILES={key:i for i,ref in enumerate(INDEX['files']) for key in ref['keys']}
KINDS=('resource','data','ephemeral','function')
@functools.lru_cache(maxsize=2)
def read(i):
    ref=INDEX['files'][i];raw=b''.join((ROOT/ref.get('directory','schemas')/part).read_bytes() for part in ref.get('parts',[ref['file']]))
    if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise ValueError('archive shard digest mismatch')
    rows=json.loads(gzip.decompress(raw))
    if sorted(rows)!=sorted(ref['keys']):raise ValueError('shard membership mismatch')
    return rows

UNIVERSE='operatorequals/universe'
RAW_NAME='universe_v0.1.2'
def record(address):
    row=read(FILES[address])[address]
    if address==UNIVERSE and row['version']=='0.1.2':
        # The plugin uses its filename unless TERRAFORM_UNIVERSE_PROVIDERNAME is set.
        resources=row['model']['resource']
        if set(resources)!={RAW_NAME}:raise ValueError('unexpected Universe schema')
        row={**row,'model':{**row['model'],'resource':{'universe':resources[RAW_NAME]}}}
    return row
def provenance(address):
    r=record(address)
    extra={}
    if address==UNIVERSE and r['version']=='0.1.2':
        extra={'archived_name':RAW_NAME,'required_environment':{'TERRAFORM_UNIVERSE_PROVIDERNAME':'universe'},
               'name_source':'https://github.com/operatorequals/terraform-provider-universe/blob/5b21fd0a10afa927603cc0fe7b346f88d075ecb1/universe/provider.go'}
    return {**extra,'prerelease':'-' in r['version'],'address':address,'version':r['version'],'registry':'registry.opentofu.org','source':INDEX['base']+r['archive_path'],
            'source_sha256':r['source_sha256'],'counts':r['counts'],'evidence':'third-party archived schema, no local plugin validation'}
def search(query='',offset=0,limit=25):
    return engine.page((a for a in FILES if query.casefold() in a),offset,limit)
def objects(address,kind='resource',query='',offset=0,limit=25):
    if kind not in KINDS:raise ValueError('unsupported kind')
    return engine.page((x for x in record(address)['model'][kind] if query.casefold() in x),offset,limit)
def inspect(address,kind='provider',name=''):
    model=record(address)['model']
    if kind not in KINDS and kind!='provider':raise ValueError('unknown kind')
    return {**provenance(address),'kind':kind,'name':name,'schema':model[kind] if kind=='provider' else model[kind][name]}
def template(address,kind,name):
    if kind not in ('resource','data'):raise ValueError('only resources and data sources support templates')
    model=record(address)['model']
    spec=model[kind][name]
    return {'inputs':engine.tf_catalog.required_example(spec),'provider_inputs':engine.tf_catalog.required_example(model['provider'],'provider')}
def build(address,kind,name,inputs,provider_inputs=None):
    if kind not in ('resource','data') or not engine.OBJECT.fullmatch(name):raise ValueError('unsupported object')
    r=record(address);model=r['model'];spec=model[kind][name];variables={}
    body=engine.block(inputs,spec,variables)
    if provider_inputs is None:provider_inputs=engine.tf_catalog.required_example(model['provider'],'provider')
    def deferred(value):
        if isinstance(value,list):return all(map(deferred,value))
        if isinstance(value,dict):return set(value)=={'$variable'} or all(map(deferred,value.values()))
        return False
    if not deferred(provider_inputs):raise ValueError('use deferred provider variables')
    provider=engine.block(provider_inputs,model['provider'],variables,'provider')
    if '-' in r['version']:
        # Exact prerelease selected by the archived contract, never a default stable pin.
        cfg={'terraform':{'required_providers':{'target':{'source':engine.TOFU_REG+'/'+address,'version':'= '+r['version']}}}}
    else:cfg=engine.provider_config({'address':address,'pin':{'registry':engine.TOFU_REG,'version':r['version']}})
    if provider:cfg['provider']={'target':provider}
    cfg[kind]={name:{'example':{**body,'provider':'target'}}}
    if variables:cfg['variable']=variables
    return {**provenance(address),'configuration':cfg,'executed':False}

def documentation(address,kind,name):
    item=inspect(address,kind,name);s=item['schema']
    lines=[f"# {address} / {name or kind}",'',f"OpenTofu {kind} at version {item['version']}.",
           '',f"Source [archived schema]({item['source']}). The provider was not executed locally.",'']
    if item['prerelease']:lines+=['Prerelease contract. No stable version is implied.','']
    if 'required_environment' in item:
        lines+=['Set `TERRAFORM_UNIVERSE_PROVIDERNAME=universe` before starting the plugin. The archive captured the executable suffix. See [name resolution]('+item['name_source']+').','']
    if kind=='function':lines.extend(['~~~json',json.dumps(s,indent=2),'~~~'])
    else:
        lines+=['| Input or output | Access | Type or nesting |','|---|---|---|']
        def walk(block,prefix):
            for k,a in block.get('attributes',{}).items():
                flags=', '.join(x for x in ('required','optional','computed','sensitive','write_only') if a.get(x))
                nested=a.get('nested');t=nested['mode'] if nested else json.dumps(a.get('type','unknown'))
                lines.append(f"| {prefix}{k} | {flags} | {t} |")
                if nested:walk(nested,prefix+k+'.')
            for k,b in block.get('blocks',{}).items():
                lines.append(f"| {prefix}{k} | min {b['min']}, max {b['max'] or 'unspecified'} | {b['mode']} block |")
                walk(b['block'],prefix+k+'.')
        walk(s,'')
        if kind!='provider':lines+=['','## Required inputs','','~~~json',json.dumps(template(address,kind,name),indent=2),'~~~'] if kind in ('data','resource') else []
    return '\n'.join(lines)+'\n'
