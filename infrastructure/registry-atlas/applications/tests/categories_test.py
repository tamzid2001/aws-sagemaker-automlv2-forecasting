"""Check all category pages and stdio access to address-specific tools."""
import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from expand import bindings, documents
import build


def check():
    if not __debug__:
        raise RuntimeError('assertions required')
    keys=set()
    n=0
    addresses=0
    for i in range(64):
        for a,(_,_,docs) in documents.shard(f'{i:02x}').items():
            got=[]
            page=bindings.categories(a,limit=100)
            addresses+=bool(page['total'])
            while True:
                for item in page['items']:
                    uid=item['id']
                    assert uid not in keys
                    keys.add(uid)
                    for pos in range(0,item['count'],100):
                        data=bindings.documents_by_category(a,uid,pos,100)
                        assert data['total']==item['count']
                        got.extend(x['id'] for x in data['items'])
                if page['next_offset'] is None:
                    break
                page=bindings.categories(a,offset=page['next_offset'],limit=100)
            assert sorted(got)==sorted(x['id'] for x in docs if x.get('subcategory'))
            n+=len(got)
    print('Providers, categories and documents:',addresses,len(keys),n)
    try:
        bindings.documents_by_category('hashicorp/google',bindings.categories('hashicorp/aws')['items'][0]['id'])
    except ValueError:
        pass
    else:
        raise AssertionError('foreign category')


async def stdio():
    params=StdioServerParameters(command=sys.executable,args=[str(build.C/'server.py')],
                                 env={'PYTHONPATH':os.environ.get('PYTHONPATH','')})
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        address='2tvenom/keycloakwebhook'
        oid=next(x['id'] for x in bindings.entries(address).values() if 'draft' in x['tools'])
        cid=bindings.categories('hashicorp/aws')['items'][0]['id']
        tests=dict(search=dict(query='postgresql'),guide=dict(address=address),
                   operations=dict(address=address),inspect=dict(address=address,operation=oid),
                   draft=dict(address=address,operation=oid),categories=dict(address='hashicorp/aws'),
                   documents_by_category=dict(address='hashicorp/aws',category=cid))
        for name,params in tests.items():
            response=await client.call_tool('binding_'+name,params)
            assert not response.isError, (name,response)
        assert (await client.call_tool('binding_draft',dict(address='hashicorp/aws',operation=oid))).isError
        print('Seven stdio tools and foreign ID rejection passed')


if __name__=='__main__':
    check()
    asyncio.run(stdio())
