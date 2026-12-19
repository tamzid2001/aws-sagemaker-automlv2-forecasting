"""Join release observations and archived schema versions without crossing registry identities."""
import functools,collections,gzip,hashlib,json,pathlib,sys
import providers,re
BUILD=re.compile(r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*')
def version_kind(version):
    if BUILD.fullmatch(version):return 'build_metadata'
    if '-' in version.split('+')[0]:return 'prerelease'
    if re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',version):return 'stable'
    return 'noncanonical'
def recheck(folder):
    records={}
    for path in sorted((folder/'versions').glob('*.json')):
        item=json.loads(path.read_bytes())
        a=item['address']
        host=item['source'].split('/')[2]
        if host not in ('registry.terraform.io','registry.opentofu.org') or item['source']!=f'https://{host}/v1/providers/{a}/versions':raise ValueError('invalid registry URL')
        records.setdefault(a,{'registries':{},'packages':[]})['registries'][host]=item
    for line in (folder/'artifacts.jsonl').read_text().splitlines():
        row=json.loads(line);a=row['address'];v=row['version'];host=row['source'].split('/')[2]
        if (not BUILD.fullmatch(v) or v not in records[a]['registries'][host]['versions']
                or row['source']!=f'https://{host}/v1/providers/{a}/{v}/download/linux/amd64'
                or not re.fullmatch('[a-f0-9]{64}',row['shasum'])):raise ValueError('unverified package')
        records[a]['packages'].append(row)
    for item in records.values():
        item['packages'].sort(key=lambda x:(tuple(map(int,x['version'].split('+')[0].split('.'))),x['source']),reverse=True)
        item['kinds']=sorted({version_kind(v) for r in item['registries'].values() for v in r['versions']})
    return records
ROOT=providers.ROOT
engine=providers.engine
def rebuild(folder,versions=None,review=None):
    reviewed=recheck(review) if review else {}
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
        if not pin and schema and '-' not in schema['version']:pin={'registry':engine.TOFU_REG,'version':schema['version'],'basis':'OpenTofu archive plus registry version match'}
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
        if a in reviewed:
            details=reviewed[a]
            item['recheck']=details
            counts['reviewed']+=1
            if not pin and details['packages']:
                row=details['packages'][0]
                pin={'registry':row['source'].split('/')[2],'version':row['version'],'basis':'registry version and Linux amd64 package metadata','shasum':row['shasum']}
                counts['build_metadata_pins']+=1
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
    item=status(address)
    pin=item['pin']
    if pin and BUILD.fullmatch(pin['version']):
        if not any(x['shasum']==pin['shasum'] and x['version']==pin['version'] and x['source'].split('/')[2]==pin['registry'] for x in item['recheck']['packages']):
            raise ValueError('build checksum mismatch')
        return {'terraform':{'required_providers':{'target':{'source':pin['registry']+'/'+address,'version':'= '+pin['version']}}}}
    return engine.provider_config(item)
def candidate(address,registry,version):
    """Look up a specific observed version for the 417 rechecked addresses. No automatic selection or installation."""
    row=status(address)
    record=row.get('recheck',{}).get('registries',{}).get(registry)
    if not record or version not in record['versions']:raise ValueError('version absent from this registry snapshot')
    result={'address':address,'registry':registry,'version':version,'kind':version_kind(version),
            'source':record['source'],'sha256':record['sha256'],'executed':False}
    if result['kind']=='prerelease' and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*',version):
        result['requirement']={'source':registry+'/'+address,'version':'= '+version}
    return result

if __name__=='__main__':rebuild(*map(pathlib.Path,sys.argv[1:]))
