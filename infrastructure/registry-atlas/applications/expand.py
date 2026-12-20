"""Reconcile all provider contracts and separate product attribution from binding coverage."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

from build import ROOT, providers, queue, documents
import evidence

sys.path.insert(0,str(ROOT/'mcp'))
import bindings


def table(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def gather():
    rows = {x['address']:x for x in queue()}
    for i,ref in enumerate(providers.INDEX['files']):
        for a,x in providers.read(i).items():
            if x['address']!=a:
                raise ValueError(a)
            rows[a].update(exports=list(x['model']['resource'])+list(x['model']['data']),
                objects=sum(len(x['model'][k]) for k in providers.KINDS),schema_version=x['version'])
    for i,ref in enumerate(evidence.index()['files']):
        for a,x in evidence.load(i).items():
            if x['address']!=a:
                raise ValueError(a)
            rows[a].update(groups=len(x['rows']),paths=sorted({y['path'] for y in x['rows']}))
    return rows


def inventory(rows):
    import build,discovery
    discovery.extend(build.APPS)
    apps = {a:dict(app=k,name=n) for k,(_,n,a) in build.APPS.items()}
    probes = json.loads((ROOT/'probes.json').read_text())
    if probes.keys()!=providers.FILES.keys():
        raise ValueError('stale probe set')
    from targets import resolve
    targets = resolve(rows)
    output=[]
    for a,r in rows.items():
        p = probes.get(a,{})
        if p.get('passed',0)!=len(r.get('exports',[])) or p.get('failures'):
            raise ValueError('probe mismatch '+a)
        level = ('schema' if 'exports' in r else 'declarations' if r.get('groups')
                 else 'documents' if r['docs'] else 'registry')
        app = apps.get(a,{})
        target = targets.get(a,{})
        output.append(dict(address=a,level=level,product=app.get('name') or target.get('name',''),
            target='interface' if app else target.get('basis','unresolved'),
            app=app.get('app',''),schema_version=r.get('schema_version',''),
            objects=r.get('objects',0),declarations=r.get('groups',0),documents=r['docs'] or 0,
            drafts=p.get('passed',0),reference=target.get('reference',''),match=target.get('match','')))
    table('bindings.csv',output)
    print(Counter(x['level'] for x in output),Counter(x['target'] for x in output))
    print('drafts',sum(x['drafts'] for x in output),'schema objects',sum(x['objects'] for x in output),
          'declarations',sum(x['declarations'] for x in output))


if __name__=='__main__':
    inventory(gather())
