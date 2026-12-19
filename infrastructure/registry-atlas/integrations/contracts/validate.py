"""Run every archived resource/data template through the offline builder."""
import collections,json
import providers as p
def audit():
    counts=collections.Counter();failures=[];seen=set()
    versions={r['address']:set(r['registries'].get('opentofu',{}).get('versions',[])) for r in p.engine.frontier.iter_addresses()}
    versions['velodb/velodb']=set(p.EXTRA['additional_registry']['versions'])
    for address in p.FILES:
        row=p.record(address)
        assert row['address']==address and address not in seen
        seen.add(address)
        assert row['version'] in versions[address]
        for kind in p.KINDS:
            items=row['model'][kind]
            counts[kind]+=len(items)
            if kind not in ('data','resource'):continue
            for name in items:
                try:
                    draft=p.build(address,kind,name,**p.template(address,kind,name))
                    cfg=draft['configuration']
                    assert draft['executed'] is False
                    assert cfg['terraform']['required_providers']['target']=={'source':'registry.opentofu.org/'+address,'version':'= '+row['version']}
                    assert cfg[kind][name]['example']['provider']=='target'
                    json.dumps(cfg,allow_nan=False)
                    counts['built_'+kind]+=1
                except (ValueError,TypeError,KeyError) as e:
                    failures.append([address,kind,name,str(e)[:150]])
    counts['addresses']=len(seen)
    for k,v in p.INDEX['counts'].items():assert counts[k]==v
    result={'counts':dict(counts),'exceptions':failures}
    (p.ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(counts,len(failures),failures[:3])
    if failures:raise SystemExit(1)
if __name__=='__main__':audit()
