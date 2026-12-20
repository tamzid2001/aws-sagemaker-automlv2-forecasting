"""Screen catalog services and pinned provider docs for cost review, without network calls."""
import csv
import gzip
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
INFRA=ROOT.parent/'infrastructure'
RULES={
    'interruptible': r'spot|preemptible|preemptable|interruptible|low_priority',
    'training': r'sagemaker|machinelearning|machine_learning|aiplatform|training|gpu|fine_tun|databricks|notebook',
    'scaling': r'autoscal|auto_scal|node_pool|node_group|capacity_provider|worker_pool|instance_group|serverless',
    'storage': r'bucket|disk|volum|storage|snapshot|backup|archive|object_store|blob|lifecycle',
    'network': r'egress|nat_gateway|natgateway|load_balanc|loadbalanc|transfer|peering|cdn|bandwidth',
    'data': r'warehouse|database|redis|postgres|mysql|bigquery|kafka|redshift|dynamodb|cosmosdb',
    'compute': r'compute|instance|virtual_machine|virtualmachine|droplet|bare_metal|baremetal|function|cluster',
    'telemetry': r'monitor|logging|logs|trace|metrics|observability',
    'billing': r'budget|billing|cost_management|price|pricing|reservation|saving_plan'
}


def records():
    for key in ('aws','gcp','azure','oci','snowflake'):
        cat=json.loads((INFRA/key/'catalog.json').read_text())
        for item in cat['services']:
            yield key,'sdk',item['id'],item.get('title',''),cat['snapshot_date'],item.get('docs','')
    paths=sorted(INFRA.glob('*/upstream-index.json'))
    if len(paths)!=90:
        raise ValueError('Reconcile expanded provider list')
    for path in paths:
        d=json.loads(path.read_text())
        for item in sorted(set(d['docs'])|{x['path'] for x in d.get('registry_docs',[]) if x.get('path')}):
            yield path.parent.name,'doc',item,'',d['revision'],d.get('official_docs','')


def build():
    counts={}
    rows=[]
    for key,kind,item,title,rev,source in records():
        text=(item+' '+title).lower().replace('-','_')
        hits=[k for k,v in RULES.items() if re.search(v,text)]
        counts.setdefault(key,Counter()).update(['entries',*hits])
        rows.append([key,kind,item,rev,','.join(hits) or 'unclassified',source])
    if len(counts)!=95 or len({tuple(x[:3]) for x in rows})!=len(rows):
        raise ValueError('Duplicate entry or missing platform')
    with (ROOT/'platforms.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['platform','entries',*RULES])
        for key,c in sorted(counts.items()):
            out.writerow([key,c['entries'],*[c[k] for k in RULES]])
    raw=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode()
    (ROOT/'inventory.jsonl.gz').write_bytes(gzip.compress(raw,mtime=0))
    print(len(rows),sum(r[4]!='unclassified' for r in rows),sum(counts.values(),Counter()))


if __name__=='__main__':
    build()
