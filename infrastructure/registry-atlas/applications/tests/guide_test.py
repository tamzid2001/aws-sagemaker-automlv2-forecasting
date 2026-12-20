"""Reconcile every generated guide with its individual evidence and example."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from expand import bindings,providers,evidence

if not __debug__:
    raise ValueError('assertions required')

ordered=sorted(bindings.records(),key=lambda a:(
    (0,providers.FILES[a]) if a in providers.FILES else
    (1,evidence.index()['addresses'][a]) if a in evidence.index()['addresses'] else
    (2,providers.engine.bucket(a))))
stats=Counter()
for a in ordered:
    guide=bindings.guide(a)
    row=guide['coverage']
    assert row['address']==a and guide['executed'] is False
    if row['target'] in ('readme','related'):
        ref=guide['readme']
        assert ref['address']==row['reference'] and ref['name']==row['product']
        assert ref['line']>0 and len(ref['blob'])==40 and len(ref['excerpt_sha256'])==64
        if row['target']=='readme':
            assert ref['address']==a
        else:
            assert ref['address']!=a and 'warning' in guide
    if row['target']=='utility':
        assert guide['description']
    if row['level']!='registry':
        assert bindings.inspect(a,guide['example']['id'])['address']==a
    else:
        assert guide['example'] is None
    stats[row['target']]+=1
print('Verified guides',len(ordered),dict(stats))
