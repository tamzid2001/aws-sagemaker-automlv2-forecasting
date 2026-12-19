"""Build a separate partial-evidence index. No inferred fields enter the exported schema ledger."""
from compile_schemas import ROOT,sha,pack,encode
from source_scan import markdown
from releases import status
import pathlib,collections,json,sys,re

def compile_all(d):
    addresses=json.loads((d/'holes.json').read_bytes())
    jobs=json.loads((d/'jobs.json').read_bytes())|json.loads((d/'more.json').read_bytes())
    results={}
    for name in ('download.log','more.log','large.log'):
        if not (d/name).exists():continue
        for line in (d/name).read_text().splitlines():
            key=line.split()[0]
            results[key]='retrieved' if line.endswith(' ok') else ('size_limit' if 'Exceeded the maximum' in line else ('http_404' if '404' in line else 'unavailable'))
    target=ROOT/'evidence';target.mkdir(exist_ok=True)
    files=[];batch={};lookup={};states={};counts=collections.Counter();size=0
    def flush():
        nonlocal size
        if not batch:return
        raw=pack(batch);parts=[]
        for offset in range(0,len(raw),380000):
            p=f'{len(files):03}.json.gz.'+str(offset//380000)
            (target/p).write_bytes(raw[offset:offset+380000]);parts.append(p)
        files.append(dict(parts=parts,sha256=sha(raw)))
        batch.clear();size=0
    for a in sorted(addresses):
        key=a.replace('/','@')+'.json'
        repo,tag=jobs[a]
        item={'address':a,'rows':[],'source_attempt':{'repository':repo,'tag':tag,'result':results.get(a,'not_retrieved')}}
        src=d/'parsed'/key
        if src.exists():
            r=json.loads(src.read_bytes());repo,tag=jobs[a]
            if a!=r['address'] or (r.get('origin')!='modules' and not re.fullmatch('[a-f0-9]{40}(?:[a-f0-9]{24})?',r['commit'])) or not re.fullmatch(r'https://github.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):raise ValueError('unexpected source')
            item.update(r,repository=repo,tag=tag)
            if r.get('origin')=='modules':
                item['module_url']='https://proxy.golang.org/'+re.sub('[A-Z]',lambda m:'!'+m[0].lower(),repo[8:])+'/@v/'+tag+'.zip'
                counts['go_modules']+=1
            else:counts['tagged_sources']+=1
        for doc_dir in ('md','md2'):
            md=d/doc_dir/key
            if md.exists():
                row=json.loads(md.read_bytes())
                if row['address']!=a or row['version']!=status(a).get('terraform_version'):raise ValueError('version mismatch')
                doc=markdown(row['content'].encode())
                if doc:
                    item['rows'].append(dict(**doc,registry_version=row['version'],registry_url=row['source'],path=row['path'],sha256=row['sha256']))
                    counts['registry_field_groups']+=1
        n=len(pack(item))
        single=d/'single'/key
        if single.exists() and not item['rows']:
            for row in json.loads(single.read_bytes()):
                if not row['raw_url'].startswith('https://raw.githubusercontent.com/') or row['source_tag']!=tag:raise ValueError('source identity')
                item['rows'].append(row)
            counts['individual_sources']+=1
        if item['rows']:counts['addresses_with_fields']+=1
        state='archived' if status(a)['archive_version'] else ('partial' if item['rows'] else 'unresolved')
        states[a]=state;counts[state]+=1;item['state']=state
        counts['addresses']+=1
        for row in item['rows']:
            counts['go_maps' if 'function' in row else 'markdown_sections']+=1
            counts['field_occurrences']+=len(row['fields'])
        if size+n>275000 or len(batch)>=110:flush()
        lookup[a]=len(files);batch[a]=item;size+=n
    flush()
    (ROOT/'evidence.json').write_bytes(encode(dict(addresses=lookup,files=files,states=states,counts=counts)))
    print(counts)
if __name__=='__main__':compile_all(pathlib.Path(sys.argv[1]))
