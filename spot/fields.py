"""Enumerate writable resource fields in the repository's archived schema shards."""
import csv
import re
import sys
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'infrastructure/registry-atlas/integrations/contracts'))
import providers

RULES={
    'interruptible':r'(^|_)(spot|preemptible|preemptable|preemption|interruptible|low_priority)(_|$)',
    'idle':r'auto_suspend|auto_terminate|autotermination|idle_timeout|idle_minutes|scale_to_zero|auto_shutdown',
    'floor':r'^min(imum)?_(instances|nodes|workers|replicas|capacity|size|node_count)$',
    'retention':r'^(log_|backup_)?retention_(days|period|in_days)$|^expire_after_days$',
    'commitment':r'capacity_reservation|reserved_instance|savings_plan',
}


def walk(block,prefix=''):
    for key,a in block.get('attributes',{}).items():
        if a.get('optional') or a.get('required'):
            yield prefix+key,key
        if a.get('nested'):
            yield from walk(a['nested'],prefix+key+'.')
    for key,b in block.get('blocks',{}).items():
        yield from walk(b['block'],prefix+key+'.')


def scan():
    count=0
    hits=Counter()
    addresses=set()
    with (ROOT/'controls.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['address','archive_version','resource','field','review'])
        for address in providers.FILES:
            data=providers.record(address)
            for name,block in data['model']['resource'].items():
                count+=1
                for path,k in walk(block):
                    for action,pattern in RULES.items():
                        if re.search(pattern,k):
                            w.writerow([address,data['version'],name,path,action])
                            hits[action]+=1
                            addresses.add(address)
    print(len(providers.FILES),count,len(addresses),hits)


if __name__=='__main__':
    scan()
