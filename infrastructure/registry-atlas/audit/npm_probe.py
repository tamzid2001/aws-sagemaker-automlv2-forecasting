import urllib.parse,subprocess,json,concurrent.futures,pathlib,hashlib,io,tarfile,re,base64
D=pathlib.Path('research/npm');D.mkdir(exist_ok=True)
items={
'vercel':['vercel','@vercel/sdk'],'netlify':['netlify-cli','netlify'],'supabase':['supabase','@supabase/supabase-js'],'neon':['neonctl','@neondatabase/serverless'],'openai':['openai'],'anthropic':['@anthropic-ai/sdk'],'pinecone':['@pinecone-database/pinecone'],'koyeb':['@koyeb/api-client'],'mongodb':['mongodb'],'redis':['redis'],'clickhouse':['@clickhouse/client'],'temporal':['@temporalio/client'],'runpod':['runpod-sdk'],'planetscale':['@planetscale/database'],'minio':['minio'],'fastly':['@fastly/cli'],'grafana':['@grafana/toolkit'],'heroku':['heroku'],'render':['@renderinc/cli'],'tailscale':['@tailscale/tailscale']}
def get(url,maxsize=15_000_000):return subprocess.check_output(['curl','-fsSL','--max-time','35','--max-filesize',str(maxsize),url],stderr=subprocess.PIPE)
def scan(pair):
 provider,pkg=pair;data={'provider':provider,'package':pkg,'metadata_url':'https://registry.npmjs.org/'+urllib.parse.quote(pkg,safe='')+'/latest','scope':'Public npm candidate; ownership not inferred from package name'}
 try:
  j=json.loads(get(data['metadata_url'],2_000_000)); dist=j['dist'];data.update(version=j['version'],repository=j.get('repository'),homepage=j.get('homepage'),bin=j.get('bin'),integrity=dist.get('integrity'),archive_url=dist['tarball'])
  b=get(dist['tarball']);sha=hashlib.sha256(b).hexdigest();data['sha256']=sha
  if dist.get('integrity','').startswith('sha512-'):
   if hashlib.sha512(b).digest()!=base64.b64decode(dist['integrity'].split('-',1)[1]):raise ValueError('integrity mismatch')
  elif dist.get('shasum')!=hashlib.sha1(b).hexdigest():raise ValueError('integrity not confirmed')
  t=tarfile.open(fileobj=io.BytesIO(b),mode='r:gz'); cmd=[]; exports=[]
  for f in t:
   if not f.isfile() or f.size>1_000_000 or '/node_modules/' in f.name:continue
   if not f.name.endswith(('.js','.mjs','.cjs','.ts')):continue
   text=t.extractfile(f).read().decode('utf-8','replace')
   for m in re.finditer(r'\.command\(\s*["\']([^"\'\n]{1,90})["\']',text):cmd.append([f.name,m.group(1)])
   for m in re.finditer(r'\bexport\s+(?:default\s+)?(?:declare\s+)?(?:async\s+)?(?:class|function|const|interface|type|enum)\s+([A-Za-z_$][\w$]*)',text):exports.append([f.name,m.group(1)])
  data.update(status='static npm archive scan',cli_candidates=cmd,export_candidates=len(exports))
  (D/(provider+'-'+pkg.replace('/','_').replace('@','')+'.exports.json')).write_text(json.dumps(exports,separators=(',',':')))
 except Exception as e:data.update(status='unavailable',error=type(e).__name__+': '+str(e)[:150])
 (D/(provider+'-'+pkg.replace('/','_').replace('@','')+'.json')).write_text(json.dumps(data,indent=2));print(provider,pkg,data['status'],data.get('export_candidates'),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(scan,[(p,x) for p,l in items.items() for x in l]))
