"""Retrieve public Terraform provider document indexes, no plugin or account calls."""
import argparse,concurrent.futures,hashlib,json,os,pathlib,re,subprocess,sys,threading,time
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'repo/infrastructure/registry-atlas/frontier'))
import catalog
p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=7997);p.add_argument('--rate',type=float,default=5);p.add_argument('--workers',type=int,default=10);a=p.parse_args()
OUT=pathlib.Path(__file__).parent/'terraform';OUT.mkdir(exist_ok=True)
lock=threading.Lock();stop=threading.Event();last=0
def request(url):
 global last
 with lock:
  if stop.is_set():raise InterruptedError()
  wait=1/a.rate-(time.monotonic()-last)
  if wait>0:time.sleep(wait)
  last=time.monotonic()
 raw=subprocess.check_output(['curl','-fsSL','--retry','0','--max-time','20','--max-filesize','5000000',url],stderr=subprocess.PIPE)
 return raw
def fetch(r):
 address=r['address'];path=OUT/(hashlib.sha256(address.encode()).hexdigest()[:24]+'.json')
 if path.exists():return
 tf=r['registries']['terraform'];pin=r.get('recommended_pin')
 # Use exact existing Terraform pin; otherwise observe independent public Terraform docs.
 suffix='/'+pin['version'] if pin and pin['registry']=='registry.terraform.io' else ''
 url='https://registry.terraform.io/v1/providers/'+address+suffix
 out={'address':address,'url':url,'source':'public Terraform provider documentation index'}
 try:
  raw=request(url);x=json.loads(raw);version=x.get('version')
  if x.get('namespace','').casefold()+'/'+x.get('name','').casefold()!=address:raise ValueError('address mismatch')
  if suffix and version!=suffix[1:]:raise ValueError('version mismatch')
  if not isinstance(version,str) or not re.fullmatch(r'\d+\.\d+\.\d+',version):raise ValueError('no exact stable version')
  docs=x.get('docs',[])
  if not isinstance(docs,list):raise ValueError('invalid docs')
  # Preserve metadata only; no copying provider documentation prose.
  rows=[{k:d.get(k) for k in ('id','title','path','slug','category','subcategory','language')} for d in docs if isinstance(d,dict)]
  out.update(status='observed',sha256=hashlib.sha256(raw).hexdigest(),version=version,tag=x.get('tag'),repository=x.get('source'),published_at=x.get('published_at'),docs=rows,version_count=len(x.get('versions',[])),tier=x.get('tier'))
 except InterruptedError:return
 except subprocess.CalledProcessError as e:
  msg=e.stderr.decode(errors='replace')[:180];out.update(status='unavailable',error=msg)
  if '429' in msg:stop.set()
 except Exception as e:out.update(status='unavailable',error=str(e)[:180])
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(out,separators=(',',':')));tmp.replace(path)
 print(address,out['status'],len(out.get('docs',[])),flush=True)
rows=[r for r in catalog.iter_addresses() if 'terraform' in r['registries']]
# First cover unpinned addresses while favoring widely-used providers; then release-pinned.
rows.sort(key=lambda r:(bool(r.get('recommended_pin')), -(r['registries']['terraform'].get('downloads') or 0),r['address']))
# Round-robin between unpinned and pinned, to collect mature integrations early.
groups=[[r for r in rows if not r.get('recommended_pin')],[r for r in rows if r.get('recommended_pin')]]
from itertools import zip_longest
rows=[r for pair in zip_longest(*groups) for r in pair if r is not None]
rows=[r for r in rows if not (OUT/(hashlib.sha256(r['address'].encode()).hexdigest()[:24]+'.json')).exists()][:a.limit]
with concurrent.futures.ThreadPoolExecutor(a.workers) as e:
 for _ in e.map(fetch,rows):pass
