"""Offline application tools for the existing contract server."""
import functools
import gzip
import json
from pathlib import Path

import api
import rpc

ROOT = Path(__file__).resolve().parents[1]


@functools.lru_cache(maxsize=1)
def catalog():
    apps = {x['app']: x for x in map(json.loads, (ROOT/'applications.jsonl').read_text().splitlines())}
    ops = {key: {} for key in apps}
    with gzip.open(ROOT/'operations.jsonl.gz') as rows:
        for line in rows:
            row = json.loads(line)
            bucket = ops[row['app']]
            if row['id'] in bucket:
                raise ValueError('duplicate operation')
            bucket[row['id']] = row
    return apps, ops


def search(query: str = '', app: str = '', offset: int = 0, limit: int = 25) -> dict:
    """Browse apps, or specify one app to list its operations. Offsets start at zero."""
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError('invalid page')
    apps, operations = catalog()
    rows = operations[app] if app else apps
    items = [x for x in rows.values() if query.casefold() in
             (x['symbol'] if app else json.dumps(x)).casefold()]
    return dict(total=len(items), items=items[offset:offset+limit])


def inspect(app: str, operation: str) -> dict:
    """Get exact source and retained shapes for an app-scoped operation ID."""
    row = catalog()[1][app][operation]
    if row['kind'] == 'rest':
        shape = api.operation(app, *row['symbol'].split(' ',1))
    elif row['kind'] == 'grpc':
        shape = rpc.inspect(app, row['symbol'])
    else:
        shape = row['shape']
    return dict(record=row, shape=shape)


def require(app, operation, capability):
    row = catalog()[1][app][operation]
    if capability not in row['tools']:
        raise ValueError('capability unavailable for this operation')
    return row


def draft(app: str, operation: str, parameters: dict, body: dict | None = None) -> dict:
    """Create an offline relative request or encode an RPC. Use synthetic values only."""
    row = require(app, operation, 'draft')
    if row['kind'] == 'grpc':
        if body is not None:
            raise ValueError('supply RPC fields in parameters')
        return rpc.encode(app, row['symbol'], parameters)
    return api.draft(app, *row['symbol'].split(' ',1), parameters=parameters, body=body)


def check(app: str, operation: str, parameters: dict, body: dict | None = None) -> dict:
    """Check draft inputs using retained schemas, without execution."""
    draft(app, operation, parameters, body)
    return dict(valid=True, executed=False)


def response(app: str, operation: str, fixture: dict) -> dict:
    """Check a REST fixture (status, payload) or decode an RPC fixture (wire_base64)."""
    row = require(app, operation, 'response')
    if row['kind'] == 'grpc':
        if set(fixture) != {'wire_base64'}:
            raise ValueError('expected wire_base64')
        return dict(decoded=rpc.decode(app, row['symbol'], fixture['wire_base64']), executed=False)
    if set(fixture) != {'status','payload'}:
        raise ValueError('expected status and payload')
    return api.check_response(app, *row['symbol'].split(' ',1), fixture['status'], fixture['payload'])


@functools.lru_cache(maxsize=1)
def addresses():
    import csv
    with (ROOT/'coverage.csv').open() as f:
        return {x['address']: x for x in csv.DictReader(f)}


def provider(address: str, query: str = '', offset: int = 0, limit: int = 25) -> dict:
    """Get an exact address outcome and search only its pinned Terraform document metadata."""
    import documents
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError('invalid page')
    row = addresses()[address]
    result = dict(coverage=row, documents=None)
    if row['index_status']=='observed':
        result['documents']=documents.search(address, query=query, offset=offset, limit=limit)
    return result


@functools.lru_cache(maxsize=2)
def module_rows(app):
    import providers
    frontier=providers.engine.frontier
    out={}
    for ref in frontier.manifest('evidence')['providers'][app]['symbol_shards']:
        for source,path,lang,kind,name,line,visibility in frontier.read_shard(ref):
            out.setdefault(source,[]).append(dict(path=path,language=lang,kind=kind,
                                                   name=name,line=line,visibility=visibility))
    return out


def symbols(app: str, operation: str, query: str = '', offset: int = 0, limit: int = 25) -> dict:
    """Search one module's static declarations by symbol, without loading any SDK."""
    row=require(app,operation,'symbols')
    rows=module_rows(app)[row['evidence']]
    if len(rows)!=row['shape']['declarations']:
        raise ValueError('module index mismatch')
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError('invalid page')
    if query:
        rows=[r for r in rows if query.casefold() in r['name'].casefold()]
    return dict(total=len(rows),items=rows[offset:offset+limit],executed=False)
