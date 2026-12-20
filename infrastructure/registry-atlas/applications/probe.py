"""Exercise frozen OpenTofu configurations. Run from applications with Python 3.12."""
import json
from collections import Counter
from build import providers, ROOT, save, encode


def check():
    folder = ROOT/'.cache'/'probes'
    folder.mkdir(parents=True, exist_ok=True)
    results = {}
    for i, ref in enumerate(providers.INDEX['files']):
        path = folder/(ref['sha256']+'.json')
        if not path.exists():
            batch = {}
            for address in ref['keys']:
                count = Counter()
                witness = None
                failures = []
                for kind in ('resource', 'data'):
                    for name in providers.record(address)['model'][kind]:
                        try:
                            sample = providers.template(address,kind,name)
                            draft = providers.build(address,kind,name,**sample)
                        except (ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError) as err:
                            failures.append([kind,name,type(err).__name__])
                            continue
                        if draft['address']!=address or draft['executed'] is not False:
                            raise RuntimeError(address)
                        count[kind]+=1
                        witness = witness or [kind,name]
                batch[address] = dict(passed=sum(count.values()), first=witness, failures=failures)
            save(path,encode(batch).encode())
        results.update(json.loads(path.read_text()))
    print(len(results), sum(x['passed'] for x in results.values()),sum(len(x['failures']) for x in results.values()))
    save(ROOT/'probes.json',encode(results).encode()+b'\n')


if __name__=='__main__':
    check()
