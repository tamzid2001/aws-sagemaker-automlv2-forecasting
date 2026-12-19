import gzip,io,json,pathlib,subprocess,concurrent.futures,hashlib,urllib.parse,time,threading
D=pathlib.Path('research/frontier/pulumi');D.mkdir(exist_ok=True)
rows=json.load(gzip.open('repo/infrastructure/registry-atlas/data/pulumi.json.gz','rt'))
lock=threading.Lock();last=0;stop=threading.Event()
def one(row):
 global last
 key=':'.join(str(row[k]) for k in ('source','publisher','name','version'));path=D/(hashlib.sha256(key.encode()).hexdigest()[:24]+'.json')
 if path.exists() and json.loads(path.read_text()).get('status')=='retrieved schema metadata':return
 url=row.get('schemaURL');out={'key':key,'source':url,'package':row}
 try:
  u=urllib.parse.urlsplit(url or '')
  if u.scheme!='https' or u.hostname!='artifacts.pulumi.com' or u.username or u.password or u.query or u.fragment:raise ValueError('no allowlisted public schema URL')
  if stop.is_set():return
  with lock:
   if stop.is_set():return
   wait=.25-(time.monotonic()-last)
   if wait>0:time.sleep(wait)
   last=time.monotonic()
  raw=subprocess.check_output(['curl','-fsSL','--max-time','25','--max-filesize','8000000',url],stderr=subprocess.PIPE)
  if raw.startswith(b"\x1f\x8b"):
   with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f: payload=f.read(15_000_001)
   if len(payload)>15_000_000:raise ValueError('decompressed schema cap exceeded')
  else:payload=raw
  spec=json.loads(payload)
  if not isinstance(spec,dict) or not spec.get('name') or not any(x in spec for x in ('resources','functions','types')):raise ValueError('not Pulumi package schema')
  def keys(k):return sorted(spec.get(k,{})) if isinstance(spec.get(k,{}),dict) else []
  out.update(status='retrieved schema metadata',sha256=hashlib.sha256(raw).hexdigest(),decoded_sha256=hashlib.sha256(payload).hexdigest(),schema_name=spec['name'],schema_version=spec.get('version'),resources=keys('resources'),functions=keys('functions'),types=keys('types'),language_metadata=keys('language'))
 except subprocess.CalledProcessError as e:
  msg=e.stderr.decode(errors='replace')[:180];out.update(status='unavailable or size cap',error=msg)
  if '429' in msg:stop.set()
 except Exception as e:out.update(status='unavailable or invalid',error=str(e)[:180])
 path.write_text(json.dumps(out,separators=(',',':')));print(key,out['status'],len(out.get('resources',[])),len(out.get('functions',[])),flush=True)
with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(one,rows))
