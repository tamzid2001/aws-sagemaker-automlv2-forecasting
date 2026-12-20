"""Reconcile the frozen inputs. Cache address batches by content; replace completed outputs."""
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
C = ROOT.parent/'integrations/contracts'
F = ROOT.parent/'frontier/data'
sys.path.insert(0, str(C))
import api, documents, providers, releases, rpc
from fixtures import witnesses
import discovery

BASE = 'https://github.com/tamzid2001/aws-sagemaker-automlv2-forecasting/blob/6c790080a140f7e2001a6833bfce30163be5feae/infrastructure/registry-atlas/'
APPS = {
    'aiven': ('Aiven','Aiven','aiven/aiven'),
    'akamai': ('Akamai','Linode API','linode/linode'),
    'cloudflare': ('Cloudflare','Cloudflare','cloudflare/cloudflare'),
    'digitalocean': ('DigitalOcean','DigitalOcean','digitalocean/digitalocean'),
    'equinix-fabric': ('Equinix','Equinix Fabric','equinix/equinix'),
    'mongodb': ('MongoDB','MongoDB Atlas','mongodb/mongodbatlas'),
    'netlify': ('Netlify','Netlify','netlify/netlify'),
    'render': ('Render','Render','render-oss/render'),
    'runpod': ('Runpod','Runpod','runpod/runpod'),
    'supabase': ('Supabase','Supabase Management API','supabase/supabase'),
    'vercel': ('Vercel','Vercel','vercel/vercel'),
    'vultr': ('Vultr','Vultr','vultr/vultr'),
    'temporal': ('Temporal','Temporal API','temporalio/temporalcloud'),
    'nebius': ('Nebius','Nebius','nebius/nebius'),
    'yandex': ('Yandex','Yandex Cloud','yandex-cloud/yandex'),
    'openai': ('OpenAI','OpenAI API','openai/openai'),
    'anthropic': ('Anthropic','Anthropic API','anthropics/anthropic'),
    'github': ('GitHub','GitHub GraphQL API','integrations/github'),
}
REPOS = {'temporal':'temporalio/api','nebius':'nebius/api','yandex':'yandex-cloud/cloudapi'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',',':'))


def save(path, raw):
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_bytes(raw)
    tmp.replace(path)


def write(name, rows):
    raw = ''.join(encode(row)+'\n' for row in rows).encode()
    save(ROOT/name, gzip.compress(raw,mtime=0) if name.endswith('.gz') else raw)


def queue():
    engine = providers.engine
    records = sorted(engine.all_records(), key=lambda r:r['address'])
    addresses = [r['address'] for r in records]
    manifest = json.loads((C/'releases.json').read_text())
    ledger = {}
    for bucket, ref in sorted(manifest['shards'].items()):
        shard = releases.shard(bucket)
        if len(shard)!=ref['count'] or ledger.keys() & shard.keys():
            raise ValueError('ledger collision or missing record')
        ledger.update(shard)
    if len(records)!=8775 or addresses!=sorted(ledger):
        raise ValueError('snapshot mismatch')
    indexes = {}
    for key in manifest['shards']:
        for address,(version,sha,docs) in documents.shard(key).items():
            obs = ledger[address]
            if address in indexes or key!=engine.bucket(address) or (version,sha,len(docs))!=(
                    obs['terraform_version'],obs['response_sha256'],obs['documents']):
                raise ValueError('document index mismatch')
            indexes[address]=Counter(doc['category'] for doc in docs)
    if set(indexes)!={a for a,v in ledger.items() if v['terraform_observation']=='observed'}:
        raise ValueError('missing documentation shard')
    for r in records:
        a = r['address']
        key = engine.bucket(a)
        obs = ledger[a]
        yield dict(address=a, repository=r['repository'], registry_url=r['registry_url'],
                   pin=obs['pin'], previous_pin=obs['previous_pin'], archive_version=obs.get('archive_version'),
                   terraform_version=obs.get('terraform_version'), docs=obs.get('documents'),
                   index_status=obs['terraform_observation'], categories=indexes.get(a),
                   index_url=obs.get('source'), index_sha256=obs.get('response_sha256'),
                   provider_source='provider-'+key, release_source='release-'+key)


def frontier(records):
    by_repo = defaultdict(list)
    for r in records:
        if r['repository']:
            by_repo[r['repository'].casefold()].append(r['address'])
    index = json.loads((F/'evidence-manifest.json').read_text())
    for key, meta in sorted(index['providers'].items()):
        def read(ref):
            raw = (F/ref['file']).read_bytes()
            if digest(raw)!=ref['sha256']:
                raise ValueError(ref)
            return json.loads(gzip.decompress(raw))
        data = read(meta['metadata'])
        matches = by_repo[data['provider_go_manifest']['source'].casefold()]
        symbols = Counter()
        kinds = Counter()
        for ref in meta['symbol_shards']:
            for row in read(ref):
                symbols[row[2]] += 1
        for ref in meta['api_shards']:
            for row in read(ref):
                kinds[row['kind']] += 1
        if sum(symbols.values())!=meta['declarations'] or sum(kinds.values())!=meta['api_records']:
            raise ValueError(key)
        yield dict(key=key, addresses=matches, symbols=symbols, candidates=kinds,
                   product=meta['product_status'], metadata=meta['metadata'], source=BASE+'frontier/data/'+meta['metadata']['file'])


def operations():
    yield from discovery.collect()[1]
    for app, meta in sorted(api.INDEX.items()):
        for (method,path), op in sorted(api.package(app)[1].items()):
            yield app,'rest',method+' '+path,app,None,witnesses(app,op)
    for app in sorted(rpc.INDEX):
        for path in sorted(rpc.service(app)[1]):
            yield app,'grpc',path,app,None,dict(draft=dict(parameters={}),response=dict(wire_base64=''))
    for source in sources:
        for decl in source['declarations']:
            yield source['app'],source['kind'],decl['symbol'],source['sha256'],decl,{}


def build():
    records = list(queue())
    leads = list(frontier(records))
    write('candidates.jsonl',leads)
    discovery.extend(APPS)
    evidence = discovery.collect()[0]
    for kind, root, entries in [('provider','integrations/data/',providers.engine.manifest()['providers']),
                                ('release','integrations/contracts/data/',json.loads((C/'releases.json').read_text())['shards'])]:
        for bucket, ref in entries.items():
            evidence[kind+'-'+bucket] = dict(kind=kind, revision='6c790080a140f7e2001a6833bfce30163be5feae',url=BASE+root+ref['file'],sha256=ref['sha256'])
    for app,m in api.INDEX.items():
        evidence[app] = dict(kind='openapi',url=m['source'],revision=m['source_sha256'],sha256=m['source_sha256'])
    for app,m in rpc.INDEX.items():
        evidence[app] = dict(kind='protobuf',url='https://github.com/'+REPOS[app]+'/tree/'+m['revision'],
                             revision=m['revision'],sha256=m['archive_sha256'])
    for source in sources:
        evidence[source['sha256']] = {k:v for k,v in source.items() if k!='declarations'}
    for x in leads:
        evidence['frontier-'+x['key']] = dict(kind='candidate metadata',url=x['source'],revision='6c790080a140f7e2001a6833bfce30163be5feae',sha256=x['metadata']['sha256'])
    write('evidence.jsonl',[dict(id=k, retrieved='2026-12-19',**v) for k,v in sorted(evidence.items())])
    counts = defaultdict(Counter)
    refs = defaultdict(set)
    ops, fixtures = {}, {}
    for app,kind,symbol,ref,shape,examples in operations():
        name = encode([app,kind,symbol,ref,shape and shape.get('line')])
        oid = app+'-'+digest(name.encode())[:20]
        if oid in ops:
            raise ValueError(name)
        tools = ['inspect',*examples]
        if kind=='module':
            tools.append('symbols')
        if 'draft' in examples:
            tools.append('check')
        if examples:
            fixtures[oid] = examples
        row = dict(app=app,id=oid,kind=kind,symbol=symbol,evidence=ref,tools=tools)
        if shape:
            row['shape']=shape
        ops[oid]=row
        counts[app][kind]+=1
        refs[app].add(ref)
    write('operations.jsonl.gz',ops.values())
    write('fixtures.jsonl.gz',[dict(id=k,**v) for k,v in fixtures.items()])
    apps = []
    for app,(vendor,name,address) in sorted(APPS.items()):
        apps.append(dict(app=app,vendor=vendor,name=name,aliases=[],lifecycle='unresolved',
                         address=address,relationship='related product; provider operation support unverified',
                         counts=counts[app],evidence=sorted(refs[app])))
    write('applications.jsonl',apps)
    coverage(records, apps, leads)
    guides(apps, ops, evidence)
    print(len(records),len(apps),Counter(r['kind'] for r in ops.values()),Counter(t for r in ops.values() for t in r['tools']))


sources = json.loads((ROOT/'sources.json').read_text())+[json.loads((ROOT/'graphql.json').read_text())]+json.loads((ROOT/'languages.json').read_text())


def coverage(records, apps, leads):
    lookup = {a['address']:a for a in apps}
    if not lookup.keys() <= {r['address'] for r in records} or len(lookup)!=len(apps):
        raise ValueError('unresolved or duplicate app relationship')
    candidates = {a:l for l in leads for a in l['addresses']}
    cache = ROOT/'.cache/batches'
    cache.mkdir(exist_ok=True,parents=True)
    rows = []
    for i in range(64):
        key = f'{i:02x}'
        batch = [r for r in records if r['release_source']=='release-'+key]
        fingerprint = digest(encode([batch,apps,leads,digest(Path(__file__).read_bytes())]).encode())
        path = cache/(key+'-'+fingerprint+'.json')
        if not path.exists():
            result = []
            for record in batch:
                address = record['address']
                item = lookup.get(address,{})
                lead = candidates.get(address,{})
                n = Counter(item.get('counts',{}))
                api_count = n['rest']+n['grpc']+n['graphql']+n['route']
                sdk_count = sum(n.values()) - n['cli'] - api_count - n['module']
                result.append(dict(address=address,app=item.get('app',''),product='partial' if item else 'unresolved',
                    sdk_modules=n['module'],sdk='partial' if sdk_count or n['module'] else 'unresolved',cli='partial' if n['cli'] else 'unresolved',
                    api='partial' if api_count else 'unresolved',mcp='partial' if item else 'unresolved',
                    products=int(bool(item)),sdk_declarations=sdk_count,cli_nodes=n['cli'],api_entries=api_count,
                    mcp_inspect=sum(n.values()),candidate=lead.get('key',''),docs=record['docs'],
                    index_status=record['index_status'], gap='bounded-sources' if item else 'candidate-only' if lead else 'registry-only',checkpoint=key))
            save(path,encode(result).encode())
        rows.extend(json.loads(path.read_text()))
    rows.sort(key=lambda r:r['address'])
    if [r['address'] for r in rows]!=[r['address'] for r in records]:
        raise ValueError('invalid checkpoint')
    write('addresses.jsonl.gz',records)
    # Keep service-level measurements separate from Terraform binding tests.
    with (ROOT/'bindings.csv').open() as f:
        indexed={item['address']:item for item in csv.DictReader(f)}
    if set(indexed)!={row['address'] for row in rows}:
        raise ValueError('rebuild bindings before generating coverage')
    for row in rows:
        item=indexed[row['address']]
        row.update(target_basis=item['target'], product_label=item['product'],
                   provider_level=item['level'], configuration_drafts=item['drafts'])
        row['initial_cohort']=row.pop('gap')
        if item['target']=='readme':
            row['product']='partial'
        elif item['target']=='utility':
            row['product']='not applicable'
        row['gap']={'interface':'bounded-sources','readme':'interface-unverified',
                    'related':'attribution-review','unresolved':'product-unresolved',
                    'utility':'utility-only'}[item['target']]
    with (ROOT/'coverage.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def guides(apps, ops, evidence):
    directory = ROOT/'guides'
    directory.mkdir(exist_ok=True)
    index = ['# Application guides','']
    for a in apps:
        app = a['app']
        index.append(f"- [{a['name']}]({app}.md)")
        rows = [r for r in ops.values() if r['app']==app]
        tools = Counter(t for r in rows for t in r['tools'])
        lines = ['# '+a['name'],'',f"Related address `{a['address']}`. This link does not establish provider support for individual operations.",'',
                 f"Call `app_search` with `{encode(dict(app=app))}`. Use the returned ID in `app_inspect`.",'',
                 '## Snapshot counts','',*[f'- {k} — {v}' for k,v in a['counts'].items()],'',
                 '## Offline examples','']
        for tool,num in tools.items():
            row = next(r for r in rows if tool in r['tools'])
            args = dict(app=app,operation=row['id'])
            if tool not in ('inspect','symbols'):
                with gzip.open(ROOT/'fixtures.jsonl.gz') as f:
                    example = next(x for x in map(json.loads,f) if x['id']==row['id'])
                args.update(dict(fixture=example['response']) if tool=='response' else example['draft'])
            lines.append(f"- `app_{tool}` ({num} mappings) for `{row['symbol']}` with `{encode(args)}`")
        lines += ['','## Sources','',*[f"- [{k[:12]}]({evidence[k]['url']})" for k in a['evidence']],'',
                  'See [limitations](../GAPS.md) before using these results.']
        (directory/(app+'.md')).write_text('\n'.join(lines)+'\n')
    (directory/'README.md').write_text('\n'.join(index)+'\n')


if __name__=='__main__':
    build()
