"""Exercise every advertised address binding, including negative scoping cases."""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from expand import bindings, evidence, providers, ROOT
from build import documents
import json


def run():
    if not __debug__:
        raise ValueError('assertions required')
    stats = Counter()
    checked = set()
    grouped = list(providers.FILES)+list(evidence.index()['addresses'])
    docs = [a for i in range(64) for a in documents.shard(f'{i:02x}')]
    for address in grouped+docs+list(bindings.records()):
        if address in checked:
            continue
        checked.add(address)
        bucket=bindings.entries(address)
        count=0
        for uid,row in bucket.items():
            shape = bindings.inspect(address,uid)
            assert shape['address']==address
            stats[row['kind']]+=1
            if 'draft' in row['tools']:
                draft = bindings.draft(address,uid)
                assert draft['executed'] is False and draft['address']==address
                assert row['name'] in draft['configuration'][row['kind']]
                count+=1
            else:
                try:
                    bindings.draft(address,uid)
                except ValueError:
                    pass
                else:
                    raise AssertionError(address)
        if bucket:
            other='2tvenom/keycloakwebhook' if address!='2tvenom/keycloakwebhook' else 'hashicorp/aws'
            assert uid not in bindings.entries(other)
            assert bindings.operations(address,offset=len(bucket))['items']==[]
        assert count==int(bindings.records()[address]['drafts'])
    assert len(checked)==len(bindings.records())==8775
    assert sum(len(bindings.search(offset=i,limit=100)['items']) for i in range(0,8775,100))==8775
    print('Verified addresses',len(checked),'and bindings',dict(stats))


if __name__=='__main__':
    run()
