from static_parser import scan
import json,subprocess,pathlib,hashlib,zipfile,io,re,base64,tempfile,concurrent.futures,urllib.parse,collections
D=pathlib.Path('research/frontier');G=D/'go'; O=D/'sdk-go';O.mkdir(exist_ok=True)
P=json.load(open('repo/infrastructure/registry-atlas/data/providers.json'))
aliases={'kingsoft':{'kscsdk','ks3sdklib'},'equinix':{'packethost'},'tidb':{'c4pt0r'},'tailscale':{'tailscale.com'}}
def escaped(s):return ''.join('!'+c.lower() if c.isupper() else c for c in s)
def hashgo(z):
 h=hashlib.sha256()
 for f in sorted(i.filename for i in z.infolist() if not i.is_dir()):
  d=hashlib.sha256(z.read(f)).hexdigest();h.update((d+'  '+f+'\n').encode())
 return 'h1:'+base64.b64encode(h.digest()).decode()
def candidates():
 for k,v in P.items():
  mod=G/(k+'.go.mod');sm=G/(k+'.go.sum')
  if not mod.exists():continue
  owner=v['terraform']['source_repo'].split('/')[-2].casefold();allowed={owner}|aliases.get(k,set())
  sums={}
  if sm.exists():
   for line in sm.read_text().splitlines():
    parts=line.split()
    if len(parts)==3 and not parts[1].endswith('/go.mod'):sums[(parts[0],parts[1])]=parts[2]
  for line in mod.read_text().splitlines():
   m=re.match(r'\s*(?:require\s+)?(\S+)\s+(v[0-9][^\s]+)',line)
   if not m or 'indirect' in line or '=>' in line:continue
   module,version=m.groups(); bits=module.split('/'); org=bits[1].casefold() if module.startswith('github.com/') and len(bits)>=3 else bits[0].casefold()
   if org not in allowed or not re.search(r'(sdk|api|client|cloud|^tailscale\.com/client|cherrygo|megaportgo|packngo|eclcloud|ne-go|rest-go|gophercloud|go-ztcentral|go-ztidentity|saclient)',module,re.I):continue
   if 'terraform-provider-' in module or version=='v0.0.0':continue
   yield k,module,version,sums.get((module,version))
def one(item):
 provider,module,version,expected=item; ident=hashlib.sha256((provider+'|'+module+'@'+version).encode()).hexdigest()[:20]; target=O/(ident+'.json')
 if target.exists() and json.loads(target.read_text()).get('status')=='verified static module scan':return
 url='https://proxy.golang.org/'+escaped(module)+'/@v/'+escaped(version)+'.zip'
 row={'provider':provider,'module':module,'version':version,'source':url,'evidence':'direct dependency in pinned provider go.mod; candidate SDK or client/CLI dependency','expected_go_sum':expected}
 try:
  if not expected:raise ValueError('no matching go.sum content hash; archive not inspected')
  raw=subprocess.check_output(['curl','-fsSL','--max-time','35','--max-filesize','25000000',url],stderr=subprocess.PIPE);z=zipfile.ZipFile(io.BytesIO(raw))
  if sum(x.file_size for x in z.infolist())>150000000:raise ValueError('uncompressed archive exceeds limit')
  observed=hashgo(z)
  if observed!=expected:raise ValueError('go.sum content digest does not match')
  syms,langstats=scan(((f.filename,z.read(f)) for f in z.infolist() if not f.is_dir() and f.filename.endswith('.go') and f.file_size<=2_000_000),{'go'})
  result={'language_stats':langstats,'files':langstats.get('go',{}).get('files',0),'parse_failures':langstats.get('go',{}).get('syntax_error_files',0)}
  (O/(ident+'.symbols.json')).write_text(json.dumps(syms,separators=(',',':')))
  proto=[];api=[]
  for f in z.infolist():
   if f.file_size>2_000_000 or f.is_dir():continue
   if f.filename.endswith('.proto'):
    s=z.read(f).decode('utf-8',errors='replace');rpc=re.findall(r'\brpc\s+([A-Za-z_]\w*)\s*\(',s);services=re.findall(r'\bservice\s+([A-Za-z_]\w*)\s*\{',s)
    if rpc:proto.append({'path':f.filename,'service_candidates':services,'rpc_candidates':rpc})
   if f.filename.endswith('.json') and re.search(r'openapi|swagger',f.filename,re.I):
    try:
     spec=json.loads(z.read(f)); paths=spec.get('paths') if isinstance(spec,dict) else None
     if isinstance(paths,dict):
      for path,v in paths.items():
       for method,op in v.items():
        if method in {'get','post','put','patch','delete','head','options','trace'} and isinstance(op,dict):api.append({'spec_path':f.filename,'path':path,'method':method.upper(),'operation_id':op.get('operationId')})
    except (ValueError,AttributeError):pass
  row.update(status='verified static module scan',go_sum=observed,archive_sha256=hashlib.sha256(raw).hexdigest(),symbols=len(syms),symbol_file=ident+'.symbols.json',proto=proto,rest=api,**result)
 except Exception as e:row.update(status='unavailable or unverified',error=str(e)[:180])
 target.write_text(json.dumps(row,separators=(',',':')));print(provider,module,row['status'],row.get('symbols',0),flush=True)
items=list(candidates());print('candidate count',len(items),flush=True)
with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(one,items))
