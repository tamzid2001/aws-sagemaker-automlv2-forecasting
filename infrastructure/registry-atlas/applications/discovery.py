"""Link versioned public module indexes and published REST paths to reviewed Frontier keys."""
import json
from pathlib import Path
import providers

FRONTIER=providers.engine.frontier
NAMES={
    'bunny':('BunnyWay','bunny.net'), 'cockroach':('Cockroach Labs','CockroachDB Cloud'),
    'crusoe':('Crusoe','Crusoe Cloud'), 'cudocompute':('Cudo Ventures','Cudo Compute'),
    'hivelocity':('Hivelocity','Hivelocity'), 'koyeb':('Koyeb','Koyeb'),
    'neon':('Neon','Neon SDK and server components'), 'sakura':('SAKURA internet','Sakura Cloud'),
    'tidb':('PingCAP','TiDB Cloud'), 'timescale':('Timescale','Tiger CLI API'),
    'cherryservers':('Cherry Servers','Cherry Servers'), 'cleura':('Cleura','Cleura'),
    'cloudsigma':('CloudSigma','CloudSigma'), 'confluent':('Confluent','Confluent Cloud'),
    'elastic':('Elastic','Elastic Cloud'),
    'grafana':('Grafana Labs','Grafana client modules'), 'ionos':('IONOS','IONOS Cloud'),
    'kakaocloud':('Kakao Enterprise','KakaoCloud'), 'leaseweb':('Leaseweb','Leaseweb'),
    'maas':('Canonical','MAAS'), 'megaport':('Megaport','Megaport'), 'nhn':('NHN','NHN Cloud'),
    'ntt':('NTT','Enterprise Cloud'), 'nutanix':('Nutanix','Nutanix API clients'),
    'opentelekom':('Open Telekom Cloud','Open Telekom Cloud'), 'phoenixnap':('phoenixNAP','Bare Metal Cloud'),
    'redis':('Redis','Redis Cloud'), 'selectel':('Selectel','Selectel'), 'serverscom':('Servers.com','Servers.com'),
    'tailscale':('Tailscale','Tailscale'), 'ucloud':('UCloud','UCloud'), 'upcloud':('UpCloud','UpCloud'),
    'vmware':('VMware','Cloud Director'), 'zerotier':('ZeroTier','ZeroTier')
}


def extend(apps):
    for x in map(json.loads,Path(__file__).with_name('candidates.jsonl').read_text().splitlines()):
        k=x['key']
        if k in NAMES:
            a,=x['addresses']
            apps[k]=(*NAMES[k],a)
    if NAMES.keys()-apps.keys():
        raise ValueError('missing Frontier address')


def collect():
    sources={}
    rows=[]
    seen=set()
    for k in sorted(NAMES):
        meta=FRONTIER.manifest('evidence')['providers'][k]
        by_id={x['id']:x for x in FRONTIER.provider_evidence(k)['sources']}
        def register(s):
            url=s.get('archive_url') or s['source']
            digest=s['archive_sha256']
            if not url.startswith('https://') or len(digest)!=64:
                raise ValueError(s['id'])
            sources[s['id']]=dict(kind=s['kind'],url=url,revision=s.get('version') or url.split('/')[-1],
                                  sha256=digest)
        for s in by_id.values():
            if not s.get('module') or not s.get('symbols') or s.get('status')!='verified static module scan':
                continue
            if s['module'].startswith(('github.com/c4pt0r/','github.com/packethost/','github.com/grafana/grafana/pkg/')):
                continue
            register(s)
            rows.append((k,'module',s['module']+'@'+s['version'],s['id'],
                         dict(module=s['module'],version=s['version'],declarations=s['symbols'],
                              scope='Static declaration index. Call app_symbols with this ID.'),{}))
        if k=='grafana':
            continue  # example endpoints in generator tests
        for ref in meta['api_shards']:
            for row in FRONTIER.read_shard(ref):
                if row['kind']!='rest':
                    continue
                op=row['record']
                loc=op.get('spec_path') or op['source']
                if k=='cockroach' and not loc.endswith('/internal/spec/openapi.json'):
                    continue
                if k=='hivelocity' and not loc.endswith('/swagger.yaml'):
                    continue
                if k=='crusoe' and '/v1/' not in loc:
                    continue
                key=(k,op['method'],op['path'])
                if key in seen:
                    continue
                seen.add(key)
                src=by_id[row['source_id']]
                register(src)
                rows.append((k,'route',op['method']+' '+op['path'],src['id'],
                             dict(op,scope='Published path only. Request and response shapes unverified.'),{}))
    if set(x[0] for x in rows)!=NAMES.keys():
        raise ValueError('missing evidence for '+str(NAMES.keys()-set(x[0] for x in rows)))
    return sources,rows
