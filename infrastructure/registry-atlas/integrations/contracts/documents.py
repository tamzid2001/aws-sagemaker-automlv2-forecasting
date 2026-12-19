"""Look up release-specific Terraform document metadata. Never infer identifiers from slugs."""
import collections,functools,gzip,hashlib,json,pathlib,sys
import releases
ROOT=releases.ROOT
def compile_index(folder):
    out=ROOT/'documents'
    out.mkdir(exist_ok=True)
    counts=collections.Counter()
    by_bucket=collections.defaultdict(dict)
    for path in sorted(folder.glob('*.json')):
        row=json.loads(path.read_bytes())
        if row['status']!='observed':continue
        address=row['address']
        for doc in row['docs']:
            if not str(doc['id']).isascii() or not str(doc['id']).isdigit():raise ValueError('invalid document ID')
            counts[doc['category']]+=1
        by_bucket[releases.engine.bucket(address)][address]=[row['version'],row['sha256'],row['docs']]
    refs={}
    for bucket,items in sorted(by_bucket.items()):
        raw=gzip.compress(json.dumps(items,separators=(',',':'),sort_keys=True).encode(),mtime=0)
        (out/(bucket+'.json.gz')).write_bytes(raw)
        refs[bucket]=hashlib.sha256(raw).hexdigest()
    (ROOT/'documents.json').write_text(json.dumps(dict(categories=counts,shards=refs),indent=2,sort_keys=True)+'\n')
    print(counts)
@functools.lru_cache(maxsize=2)
def shard(bucket):
    ref=json.loads((ROOT/'documents.json').read_bytes())['shards'][bucket]
    b=(ROOT/'documents'/(bucket+'.json.gz')).read_bytes()
    if hashlib.sha256(b).hexdigest()!=ref:raise ValueError('document digest mismatch')
    return json.loads(gzip.decompress(b))
def search(address,category='',query='',offset=0,limit=25):
    """Search a provider's Terraform document titles, slugs, categories, IDs and paths by substring."""
    info=releases.status(address)
    if info['terraform_observation']!='observed':raise ValueError('no observed Terraform documentation index')
    v,h,docs=shard(releases.engine.bucket(address))[address]
    if v!=info['terraform_version'] or h!=info['response_sha256']:raise ValueError('release mismatch')
    rows=({**d,'source':'https://registry.terraform.io/v2/provider-docs/'+str(d['id'])} for d in docs
          if (not category or category==d['category']) and any(query.casefold() in str(x).casefold() for x in d.values()))
    return {'address':address,'version':v,'index':info['source'],**releases.engine.page(rows,offset,limit)}
if __name__=='__main__':compile_index(pathlib.Path(sys.argv[1]))
