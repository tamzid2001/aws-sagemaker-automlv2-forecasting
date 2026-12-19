"""Collect read-only Pulumi schema shapes from the exact public snapshot package URLs."""
import gzip,io,json,pathlib,subprocess,concurrent.futures,hashlib,urllib.parse,time,threading
D=pathlib.Path(__file__).parent/'pulumi';D.mkdir(exist_ok=True)
ROOT=pathlib.Path(__file__).resolve().parents[2]
rows=json.load(gzip.open(ROOT/'repo/infrastructure/registry-atlas/data/pulumi.json.gz','rt'))
lock=threading.Lock();last=0;stop=threading.Event()
# Retain key structure, required fields, flags and refs. Drop prose, defaults and examples.
def prop(x):
 if not isinstance(x,dict):return {}
 out={k:x[k] for k in ('type','$ref','plain','secret','const') if k in x and k!='const'}
 if 'const' in x:out['const_present']=True
 for k in ('items','additionalProperties'):
  if k in x:out[k]=prop(x[k])
 if 'oneOf' in x:out['oneOf']=[prop(v) for v in x['oneOf']]
 if 'enum' in x:out['enum_values']=[v['value'] for v in x['enum'] if isinstance(v,dict) and 'value' in v and isinstance(v['value'],(str,int,float,bool))]
 if 'properties' in x:out['properties']={k:prop(v) for k,v in x['properties'].items()}
 if 'required' in x:out['required']=x['required']
 return out
def one(row):
 global last
 key=':'.join(str(row[k]) for k in ('source','publisher','name','version'));path=D/(hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz')
 if path.exists():return
 url=row.get('schemaURL');out={'key':key,'source':url,'package':row}
 try:
  u=urllib.parse.urlsplit(url or '')
  if u.scheme!='https' or u.hostname!='artifacts.pulumi.com' or u.username or u.password or u.query or u.fragment:raise ValueError('no allowlisted public schema URL')
  if stop.is_set():return
  with lock:
   if stop.is_set():return
   wait=.20-(time.monotonic()-last)
   if wait>0:time.sleep(wait)
   last=time.monotonic()
  raw=subprocess.check_output(['curl','-fsSL','--max-time','25','--max-filesize','8000000',url],stderr=subprocess.PIPE)
  if raw.startswith(b"\x1f\x8b"):
   with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:payload=f.read(15_000_001)
   if len(payload)>15_000_000:raise ValueError('decompressed schema cap exceeded')
  else:payload=raw
  s=json.loads(payload)
  if not isinstance(s,dict) or not s.get('name') or not any(x in s for x in ('resources','functions','types')):raise ValueError('not Pulumi package schema')
  def obj(x):
   return {'inputs':{k:prop(v) for k,v in x.get('inputProperties',{}).items()},'required_inputs':x.get('requiredInputs',[]),'outputs':{k:prop(v) for k,v in x.get('properties',{}).items()},'required_outputs':x.get('required',[]),'component':bool(x.get('isComponent'))}
  out.update(status='schema shapes retrieved',sha256=hashlib.sha256(raw).hexdigest(),decoded_sha256=hashlib.sha256(payload).hexdigest(),schema_name=s['name'],schema_version=s.get('version'),resources={k:obj(v) for k,v in s.get('resources',{}).items()},functions={k:{'inputs':prop(v.get('inputs',{})),'outputs':prop(v.get('outputs',{})),'returnType':prop(v.get('returnType',{}))} for k,v in s.get('functions',{}).items()},types={k:prop(v) for k,v in s.get('types',{}).items()},provider=obj(s.get('provider',{})))
 except subprocess.CalledProcessError as e:
  msg=e.stderr.decode(errors='replace')[:180];out.update(status='unavailable or size cap',error=msg)
  if '429' in msg:stop.set()
 except Exception as e:out.update(status='unavailable or invalid',error=str(e)[:180])
 tmp=path.with_suffix('.tmp');tmp.write_bytes(gzip.compress(json.dumps(out,separators=(',',':'),sort_keys=True).encode(),mtime=0));tmp.replace(path);print(key,out['status'],len(out.get('resources',{})),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(one,rows))
