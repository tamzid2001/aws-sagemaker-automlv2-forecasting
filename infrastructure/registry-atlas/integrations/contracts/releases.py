"""Join release observations and archived schema versions without crossing registry identities."""
import functools,collections,gzip,hashlib,json,pathlib,sys
import providers
ROOT=providers.ROOT
engine=providers.engine
def rebuild(folder,versions=None):
    checks={}
    if versions:
        for path in versions.glob('*.json'):
            item=json.loads(path.read_bytes())
            checks[item['address']]=item
    tf={}
    for path in folder.glob('*.json'):
        x=json.loads(path.read_bytes())
        tf[x['address']]=x
    counts=collections.Counter()
    index={}
    schemas={a:providers.provenance(a) for a in providers.FILES}
    for r in engine.all_records():
        a=r['address'];obs=tf.get(a);pin=r['pin']
        schema=schemas.get(a)
        item={'address':a,'previous_state':r['state'],'previous_pin':pin,'terraform_observation':'absent','archive_version':schema['version'] if schema else None}
        if obs:
            counts['terraform_attempted']+=1
            item['terraform_observation']=obs['status']
            if obs['status']=='observed':
                counts['terraform_observed']+=1
                counts['documentation_rows']+=len(obs['docs'])
                item.update(terraform_version=obs['version'],source=obs['url'],response_sha256=obs['sha256'],documents=len(obs['docs']))
                if not pin:pin={'registry':engine.TF_REG,'version':obs['version'],'basis':'Terraform registry release response'}
        if not pin and schema:pin={'registry':engine.TOFU_REG,'version':schema['version'],'basis':'OpenTofu archive plus registry version match'}
        if a in checks:
            check=checks[a]
            item['version_check']=check
            counts['version_checks']+=1
            if check['status']=='observed':
                counts['version_lists']+=1
                if not pin and check.get('version'):
                    if not engine.frontier.VERSION.fullmatch(check['version']):raise ValueError('invalid fallback version')
                    pin={'registry':engine.TF_REG,'version':check['version'],'basis':'stable release in Terraform version list'}
                    counts['pins_from_list']+=1
        item['pin']=pin
        item['prior_schema']=bool(r.get('existing_schema'))
        item['schema_available']=bool(schema or item['prior_schema'])
        counts['with_schema']+=item['schema_available']
        counts['new_schema_addresses']+=bool(schema and not item['prior_schema'])
        counts['without_schema']+=not item['schema_available']
        counts['with_pin']+=bool(pin)
        counts['without_pin']+=not pin
        counts['addresses']+=1
        index.setdefault(engine.bucket(a),{})[a]=item
    refs={}
    for b,items in index.items():
        raw=gzip.compress(json.dumps(items,separators=(',',':'),sort_keys=True).encode(),mtime=0)
        file='release-'+b+'.json.gz';(ROOT/'data'/file).write_bytes(raw)
        refs[b]={'file':file,'sha256':hashlib.sha256(raw).hexdigest(),'count':len(items)}
    (ROOT/'releases.json').write_text(json.dumps({'counts':counts,'shards':refs},indent=2,sort_keys=True)+'\n')
    print(counts)
@functools.lru_cache(maxsize=64)
def shard(bucket):
    ref=json.loads((ROOT/'releases.json').read_text())['shards'][bucket]
    b=(ROOT/'data'/ref['file']).read_bytes()
    if hashlib.sha256(b).hexdigest()!=ref['sha256']:raise ValueError('release digest mismatch')
    return json.loads(gzip.decompress(b))
def status(address):
    """Return the prior pin, Terraform release observations and archived OpenTofu version separately."""
    if not engine.frontier.ADDRESS.fullmatch(address):raise ValueError('invalid address')
    return shard(engine.bucket(address))[address]
def search(query='',scope='all',offset=0,limit=25):
    """Filter addresses by all, no_schema, archive, prior_only, no_pin or no_docs."""
    filters={'all':lambda r:True,'no_schema':lambda r:not r['schema_available'],
             'archive':lambda r:bool(r['archive_version']),'prior_only':lambda r:r['prior_schema'] and not r['archive_version'],
             'no_pin':lambda r:not r['pin'],'no_docs':lambda r:not r.get('documents')}
    if scope not in filters:raise ValueError('unsupported filter')
    return engine.page(sorted(a for i in range(64) for a,r in shard(f'{i:02x}').items()
                              if query.casefold() in a and filters[scope](r)),offset,limit)
def initialize(address):
    """Draft a provider requirement using the observed pin. Does not install a plugin."""
    return engine.provider_config(status(address))
if __name__=='__main__':rebuild(*map(pathlib.Path,sys.argv[1:]))
