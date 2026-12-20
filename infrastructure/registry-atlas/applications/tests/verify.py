"""Run from applications with python tests/verify.py, without -O."""
import asyncio
import csv
import gzip
import json
import os
from pathlib import Path
import sys
from collections import Counter

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import build
sys.path.insert(0,str(ROOT/'mcp'))
import scout_apps as tools


def rejects(fn, *args):
    try:
        fn(*args)
    except (KeyError, ValueError):
        return
    raise AssertionError('expected rejection')


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    with (ROOT/'coverage.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [x['address'] for x in rows] == [x['address'] for x in build.queue()]
    assert all(all(row[k] for k in ('product','sdk','cli','api','mcp','gap','checkpoint')) for row in rows)
    evidence = {r['id']:r for r in map(json.loads,(ROOT/'evidence.jsonl').read_text().splitlines())}
    assert all(len(x['sha256'])==64 and x['url'].startswith('https://') for x in evidence.values())
    with gzip.open(ROOT/'fixtures.jsonl.gz') as f:
        fixtures = {x['id']:x for x in map(json.loads,f)}
    apps, ops = tools.catalog()
    assert len(apps)==52 and tools.search()['total']==52
    rejects(tools.search,'','',-1)
    rejects(tools.search,'','',0,101)
    rejects(tools.provider,'missing/unknown')
    total = 0
    for row in sorted(rows,key=lambda x:x['checkpoint']):
        address = row['address']
        page = tools.provider(address,limit=100)['documents']
        if page is None:
            assert row['index_status']!='observed'
            continue
        assert page['address']==address and page['total']==int(row['docs'])
        seen_docs = 0
        while True:
            assert page['offset']==seen_docs
            seen_docs += len(page['items'])
            if page['next_offset'] is None:
                break
            page = tools.provider(address,offset=page['next_offset'],limit=100)['documents']
        assert seen_docs==page['total']
        total += seen_docs
    assert total==354834
    print('Verified provider lookups',len(rows),'document rows',total)
    counts = Counter()
    for app, bucket in ops.items():
        other = next(x for x in apps if x!=app)
        seen = []
        for offset in range(0,len(bucket),100):
            page = tools.search('',app,offset,100)
            assert page['total']==len(bucket)
            seen.extend(x['id'] for x in page['items'])
        assert seen==list(bucket) and not tools.search('',app,len(bucket))['items']
        assert Counter(x['kind'] for x in bucket.values())==apps[app]['counts']
        for oid,row in bucket.items():
            assert oid.startswith(app+'-') and row['evidence'] in evidence
            assert tools.inspect(app,oid)['shape']
            rejects(tools.inspect,other,oid)
            rejects(tools.draft,other,oid,{})
            rejects(tools.response,other,oid,{})
            if 'symbols' in row['tools']:
                total=row['shape']['declarations']
                n=0
                for off in range(0,total,100):
                    data=tools.symbols(app,oid,offset=off,limit=100)
                    assert data['total']==total and all(x['path'] for x in data['items'])
                    n+=len(data['items'])
                assert n==total
                rejects(tools.symbols,other,oid)
            else:
                rejects(tools.symbols,app,oid)
            sample = fixtures.pop(oid,{})
            if 'draft' in row['tools']:
                assert tools.check(app,oid,**sample['draft'])['valid']
                assert tools.draft(app,oid,**sample['draft'])['executed'] is False
                if row['kind']=='grpc':
                    rejects(tools.draft,app,oid,{}, {})
                else:
                    rejects(tools.draft,app,oid,{'unknown:test':0})
            else:
                rejects(tools.draft,app,oid,{})
            if 'response' in row['tools']:
                result = tools.response(app,oid,sample['response'])
                assert result.get('shape_checked') or 'decoded' in result
            rejects(tools.response,app,oid,{'unexpected':1})
            counts.update(row['tools'])
    assert not fixtures
    print('Verified mappings',dict(counts))


async def stdio():
    params = StdioServerParameters(command=sys.executable,args=[str(build.C/'server.py')],
                                   env={'PYTHONPATH':os.environ.get('PYTHONPATH','')})
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await session.initialize()
        names = {t.name for t in (await session.list_tools()).tools}
        assert {'app_'+x for x in 'search inspect draft response check provider symbols'.split()} <= names
        assert not (await session.call_tool('app_provider',dict(address='openai/openai'))).isError
        for app,bucket in tools.catalog()[1].items():
            oid = next(iter(bucket))
            for name,args in [('app_search',dict(app=app,limit=1)),('app_inspect',dict(app=app,operation=oid))]:
                assert not (await session.call_tool(name,args)).isError
        module=next(iter(tools.catalog()[1]['cherryservers']))
        assert not (await session.call_tool('app_symbols',dict(app='cherryservers',operation=module))).isError
        oid = next(iter(tools.catalog()[1]['temporal']))
        for name in ['app_check','app_draft','app_response']:
            extra = dict(fixture=dict(wire_base64='')) if name=='app_response' else dict(parameters={})
            assert not (await session.call_tool(name,dict(app='temporal',operation=oid,**extra))).isError
        assert (await session.call_tool('app_inspect',dict(app='github',operation=oid))).isError
        print('Verified stdio discovery, all apps, fixture tools and isolation')


if __name__=='__main__':
    verify()
    asyncio.run(stdio())
