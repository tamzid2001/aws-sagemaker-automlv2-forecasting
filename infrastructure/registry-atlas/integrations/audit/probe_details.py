"""Extract exact object names and documented top-level fields, not provider schema claims."""
import argparse,concurrent.futures,hashlib,json,pathlib,re,subprocess,threading,time
D=pathlib.Path(__file__).parent;OUT=D/'doc_details';OUT.mkdir(exist_ok=True)
p=argparse.ArgumentParser();p.add_argument('--duration',type=int,default=220);p.add_argument('--rate',type=float,default=3);p.add_argument('--limit',type=int,default=1200);p.add_argument('--priority',action='store_true');a=p.parse_args()
lock=threading.Lock();last=0;stop=threading.Event();start=time.monotonic()
def one(job):
 global last
 provider,doc=job;id=doc.get('id')
 if not isinstance(id,str) or not id.isdigit():return
 out={'address':provider['address'],'version':provider['version'],'document':doc,'source':'https://registry.terraform.io/v2/provider-docs/'+id}
 path=OUT/(id+'.json')
 if path.exists():return
 try:
  with lock:
   if stop.is_set():return
   wait=1/a.rate-(time.monotonic()-last)
   if wait>0:time.sleep(wait)
   last=time.monotonic()
  raw=subprocess.check_output(['curl','-fsSL','--max-time','20','--max-filesize','1500000',out['source']],stderr=subprocess.PIPE)
  x=json.loads(raw)['data'];m=x['attributes']
  if x['id']!=id or m.get('path')!=doc['path'] or m.get('category')!=doc['category'] or m.get('language')!='hcl':raise ValueError('document identity mismatch')
  md=m['content'];kind='resource' if doc['category']=='resources' else 'data'
  # Confirm an exact full Terraform identifier from a heading and/or a matching declaration.
  wanted=(doc['slug'] or '').replace('-','_').lower()
  candidates=set()
  for match in re.finditer(r'^#\s+`?([A-Za-z_][A-Za-z0-9_]*)`?\s*(?:\((?:Resource|Data Source)\))?\s*$',md,re.M|re.I):
   name=match.group(1)
   if name==wanted or name.endswith('_'+wanted):candidates.add(name)
  for match in re.finditer(r'^\s*'+kind+r'\s+"([A-Za-z_][A-Za-z0-9_]*)"\s+"[^"]+"\s*\{',md,re.M):
   name=match.group(1)
   if name==wanted or name.endswith('_'+wanted):candidates.add(name)
  # No prefix construction from provider address.
  name=next(iter(candidates)) if len(candidates)==1 else None
  fields={};current=None;in_schema=False;sections=[];legacy=False
  for line in md.splitlines():
   if re.fullmatch(r'##\s+Schema\s*',line,re.I):in_schema=True;current=None;continue
   if in_schema and re.match(r'^##\s+',line):break
   if in_schema and re.match(r'^###\s+',line):
    label=line[4:].strip().lower()
    current={'required':'required','optional':'optional','read-only':'computed','read only':'computed'}.get(label)
    if current:sections.append(current)
    continue
   if in_schema and current:
    mm=re.match(r'^-\s+`([A-Za-z_][A-Za-z0-9_]*)`\s+\(([^)]+)\)',line)
    if mm:fields[mm[1]]={'status':current,'documented_type':mm[2][:100]}
  out.update(status='document parsed',sha256=hashlib.sha256(raw).hexdigest(),content_truncated=bool(m.get('truncated')),object_name=name,kind=kind,documented_fields=fields,recognized_sections=sections,scope='top-level documented fields only; nested semantics and runtime schema unverified')
 except subprocess.CalledProcessError as e:
  msg=e.stderr.decode(errors='replace')[:180];out.update(status='unavailable',error=msg)
  if '429' in msg:stop.set()
 except Exception as e:out.update(status='unavailable',error=str(e)[:180])
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(out,separators=(',',':')));tmp.replace(path);print(id,provider['address'],out['status'],out.get('object_name'),len(out.get('documented_fields',{})),flush=True)
total=0
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 while not stop.is_set() and total<a.limit and time.monotonic()-start<a.duration:
  jobs=[]
  rows=[]
  for f in (D/'terraform').glob('*.json'):
   try:x=json.loads(f.read_text())
   except (ValueError,OSError):continue
   if x['status']=='observed':rows.append(x)
  for x in sorted(rows,key=lambda x:x['address']):
   if a.priority and x['address'] not in {'hashicorp/random','hashicorp/local','hashicorp/null','hashicorp/time','hashicorp/kubernetes','hashicorp/helm','hashicorp/tls','integrations/github','kreuzwerker/docker','hashicorp/vault','hashicorp/consul','hashicorp/http','datadog/datadog','gitlabhq/gitlab','hashicorp/azuread','hashicorp/awscc','cyrilgdn/postgresql'}:continue
   for category in ('resources','data-sources'):
    docs=[d for d in x.get('docs',[]) if d.get('language')=='hcl' and d.get('category')==category and isinstance(d.get('id'),str) and d['id'].isdigit()]
    # One representative object per kind, preferring core/common rather than name guess.
    if docs:
     d=sorted(docs,key=lambda d:(len(d.get('slug') or ''),d.get('slug') or ''))[0]
     if not (OUT/(d['id']+'.json')).exists():jobs.append((x,d))
  batch=jobs[:min(60,a.limit-total)]
  if not batch:time.sleep(4);continue
  list(ex.map(one,batch));total+=len(batch)
