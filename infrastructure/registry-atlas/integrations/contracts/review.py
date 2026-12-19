"""Export a flat, independently countable report of the original schema gap cohort."""
import csv,collections
import evidence,releases
def export():
    counts=collections.Counter()
    with (releases.ROOT/'review.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['address','schema_evidence','archive_version','registry_pin','version','review_result','attempted_tag','source_result','field_groups','field_occurrences'])
        for a in evidence.index()['addresses']:
            r=releases.status(a);item=evidence.record(a);pin=r['pin'] or {}
            reason='previous_pin'
            if 'recheck' in r:reason='build_metadata' if pin else ','.join(r['recheck']['kinds'])
            counts[reason]+=1
            values=[a,item['state'],r['archive_version'],pin.get('registry'),pin.get('version'),reason,item['source_attempt']['tag'],item['source_attempt']['result'],len(item['rows']),sum(len(b['fields']) for b in item['rows'])]
            w.writerow(["'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v for v in values])
    print(counts)
if __name__=='__main__':export()
