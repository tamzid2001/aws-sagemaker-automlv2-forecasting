"""Reproduce the offline measurements without any private input or network access."""
import csv
import gzip
import json
import random
from tempfile import TemporaryDirectory
from pathlib import Path

from .alternatives import ROOT, cache_plan, profiles
from .export_cost import plan
from .fields import providers, walk


def benchmark():
    for address,row in profiles().items():
        archive = providers.record(address)
        fields = walk(archive['model']['resource'][row['protected_resource']])
        if (row['version'] != archive['version'] or
                row['protected_field'] not in {path for path,_ in fields}):
            raise ValueError('Review changed schema')
        with TemporaryDirectory() as scratch:
            temp = Path(scratch)
            source = temp/'exports'
            source.mkdir()
            common = dict(address=address,version=row['version'])
            cache = dict(json.loads((ROOT/'cache-example.json').read_text()), **common)
            lock = temp/'synthetic.lock'
            lock.write_text('provider "registry.terraform.io/'+address+'" {\n  version = "'+
                            row['version']+'"\n  hashes = [\n    "h1:'+'A'*43+'=",\n  ]\n}\n')
            projection = cache_plan(**cache,lock=lock)
            if projection['rejected']:
                raise ValueError('Check local cache safeguards')
            job = dict(json.loads((ROOT/'archive-example.json').read_text()), **common)
            rng = random.Random(73)
            for part in range(4):
                content = bytearray()
                for n in range(2000):
                    content.extend(json.dumps(dict(sequence=part*2000+n, event=rng.choice(
                        ['create','update','review']), trace=rng.randbytes(16).hex())).encode()+b'\n')
                (source/f'part-{part}.jsonl').write_bytes(content)
            output = temp/'sample.zip'
            report = plan(**job,source=source,destination=output)
            if not report['archive_written']:
                raise ValueError('Unexpected synthetic archive rejection')
            control = temp/'compressed'
            control.mkdir()
            (control/'data.gz').write_bytes(gzip.compress(rng.randbytes(100000),mtime=0))
            negative = plan(**job,source=control)
            if negative['selected']:
                raise ValueError('Unexpected already-compressed recommendation')
            yield [address,row['version'],report['original_bytes'],output.stat().st_size,
                   report['selected']['level'],'pass','unchanged',projection['typical']['savings_usd'],
                   projection['stress']['savings_usd']]


if __name__ == '__main__':
    results = list(benchmark())
    with (ROOT/'alternative-results.csv').open('w',newline='') as output:
        writer = csv.writer(output,lineterminator='\n')
        writer.writerow(['address','version','synthetic_bytes','zip_bytes','deflate_level',
                         'restore_check','already_compressed','modeled_cache_usd_saved',
                         'modeled_stress_usd_saved'])
        writer.writerows(results)
