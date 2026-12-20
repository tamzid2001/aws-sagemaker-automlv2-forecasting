"""Address-scoped access to archived contracts and partial source evidence."""
import csv
import functools
import hashlib
import json
from pathlib import Path

import documents
import evidence
import providers

ROOT = Path(__file__).resolve().parents[1]


@functools.lru_cache(maxsize=1)
def records():
    with (ROOT/'bindings.csv').open() as f:
        return {r['address']:r for r in csv.DictReader(f)}


def search(query: str = '', level: str = '', offset: int = 0, limit: int = 25) -> dict:
    """Search product, provider or evidence tier. Keep the full returned address for each call."""
    query = query.casefold()
    return providers.engine.page((r for r in records().values()
        if (not level or r['level']==level) and
        query in ' '.join(r[k] for k in ('address','product','target','level')).casefold()),offset,limit)


def ident(address, kind, name):
    return hashlib.sha256(json.dumps([address,kind,name]).encode()).hexdigest()[:24]


@functools.lru_cache(maxsize=8)
def entries(address):
    rows = {}

    def add(kind, name, label):
        uid = ident(address,kind,name)
        if uid in rows:
            raise ValueError('identifier collision')
        tools = ['inspect']
        if kind in ('resource','data'):
            tools.append('draft')
        rows[uid]=dict(id=uid,kind=kind,name=name,label=label,tools=tools)

    if address in providers.FILES:
        model = providers.record(address)['model']
        add('provider','','Provider configuration')
        for kind in providers.KINDS:
            for name in model[kind]:
                add(kind,name,name)
    if address in evidence.index()['addresses']:
        for i,r in enumerate(evidence.record(address)['rows']):
            add('declaration',i,r['path']+' '+str(r.get('function','')))
    if not rows:
        if address not in records():
            raise KeyError(address)
        if records()[address]['level']=='documents':
            for i,doc in enumerate(document_rows(address)):
                add('document',i,doc['category']+' '+doc['title'])
    return rows


def document_rows(address):
    return documents.shard(providers.engine.bucket(address))[address][2]


def operations(address: str, query: str = '', offset: int = 0, limit: int = 25) -> dict:
    """List exact objects, source groups or fallback document metadata. No service calls."""
    return providers.engine.page((r for r in entries(address).values()
        if query.casefold() in r['label'].casefold()),offset,limit)


def inspect(address: str, operation: str) -> dict:
    """Resolve a scoped ID. Declarations are partial evidence, never registered exports."""
    item = entries(address)[operation]
    kind, name = item['kind'], item['name']
    if kind=='declaration':
        return evidence.inspect(address,name)
    if kind=='document':
        doc = document_rows(address)[name]
        return dict(address=address, document=doc, executed=False,
                    source='https://registry.terraform.io/v2/provider-docs/'+str(doc['id']))
    return providers.inspect(address,kind,name)


def draft(address: str, operation: str) -> dict:
    """Draft a synthetic Terraform JSON configuration using only deferred sample inputs."""
    item = entries(address)[operation]
    if 'draft' not in item['tools']:
        raise ValueError('inspection only')
    key = (address,item['kind'],item['name'])
    return providers.build(*key,**providers.template(*key))


@functools.lru_cache(maxsize=1)
def references():
    return {x['address']:x for x in map(json.loads,(ROOT/'readmes.jsonl').read_text().splitlines())}


def guide(address: str) -> dict:
    """Read a provider-specific guide with source evidence and a reproducible offline example."""
    row=records()[address]
    source=references().get(row['reference']) or references().get(address)
    example=next(iter(entries(address).values()),None)
    detail=dict(coverage=row, executed=False, search=dict(address=address), example=example,
                registry=providers.engine.get(address)['registry_url'])
    if row['target']=='utility':
        detail['description']=providers.engine.frontier.inspect_address(address)['registries']['terraform']['description']
    if row['app']:
        detail['interface']={'app':row['app']}
    if source:
        detail['readme']=dict(source, url='https://api.github.com/repos/'+
                             source['repository'].removeprefix('https://github.com/')+
                             '/git/blobs/'+source['blob'])
    if row['target']=='related':
        detail['warning']='Shared identifiers only. Product attribution requires independent review.'
    if row['level']=='declarations':
        detail['scope']='Partial source declarations. Export and execution unverified.'
    if row['level']=='schema':
        detail['scope']='Archived schemas and deferred configuration drafts. No provider binary used.'
    return detail


@functools.lru_cache(maxsize=4)
def groups(address):
    if not int(records()[address]['documents']):
        return {}
    grouped={}
    for doc in document_rows(address):
        name=doc.get('subcategory')
        if name:
            grouped.setdefault(name,[]).append(doc)
    return grouped


def categories(address: str, query: str = '', offset: int = 0, limit: int = 25) -> dict:
    """Search a provider's published documentation categories. Labels can overlap products."""
    return providers.engine.page((dict(id=ident(address,'category',key),name=key,count=len(items))
        for key,items in groups(address).items() if query.casefold() in key.casefold()),offset,limit)


def documents_by_category(address: str, category: str, offset: int = 0, limit: int = 25) -> dict:
    """Page through documents within an address-scoped category ID."""
    docs=next((v for k,v in groups(address).items() if ident(address,'category',k)==category),None)
    if docs is None:
        raise ValueError('unknown category for address')
    return providers.engine.page((dict(x,url='https://registry.terraform.io/v2/provider-docs/'+str(x['id']))
                                  for x in docs),offset,limit)
