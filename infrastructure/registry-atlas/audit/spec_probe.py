import subprocess,json,pathlib,concurrent.futures,hashlib
D=pathlib.Path('research/specs');D.mkdir(exist_ok=True)
sources={
'runpod':['https://rest.runpod.io/v1/openapi.json','https://raw.githubusercontent.com/runpod/docs/main/api-reference/openapi.json'],
'exoscale':['https://openapi-v2.exoscale.com/openapi.json','https://openapi-v2.exoscale.com/openapi-v2.json'],
'neon':['https://console.neon.tech/api/v2/openapi.json','https://api-docs.neon.tech/openapi.json'],
'ionos':['https://api.ionos.com/cloudapi/v6/swagger.json','https://api.ionos.com/cloudapi/v6/openapi.json'],
'cockroach':['https://cockroachlabs.cloud/api/v1/openapi.json'],
'koyeb':['https://app.koyeb.com/v1/openapi.json','https://api.koyeb.com/v1/openapi.json'],
'clickhouse':['https://api.clickhouse.cloud/v1/openapi.json'],
'planetscale':['https://api.planetscale.com/v1/openapi.json'],
'zerotier':['https://my.zerotier.com/api/openapi.json'],
'backblaze':['https://www.backblaze.com/apidocs/openapi.json'],
'megaport':['https://api.megaport.com/openapi.json'],
'packetfabric':['https://api.packetfabric.com/openapi.json'],
'fastly':['https://raw.githubusercontent.com/fastly/fastly-openapi-schema/main/openapi.json'],
'pinecone':['https://api.pinecone.io/openapi.json'],
'redis':['https://api.redislabs.com/v1/swagger.json'],
'crusoe':['https://api.crusoecloud.com/openapi.json'],
'starburst':['https://api.starburst.io/openapi.json'],
'tidb':['https://api.tidbcloud.com/openapi.json'],
'tailscale':['https://api.tailscale.com/api/v2/openapi.json'],
'cudocompute':['https://api.cudocompute.com/openapi.json'],
'upcloud':['https://developers.upcloud.com/openapi.json'],
'volcengine':['https://www.volcengine.com/openapi.json'],
}
def one(item):
 p,ls=item; attempts=[]
 for u in ls:
  try:
   raw=subprocess.check_output(['curl','-fsSL','--max-time','15','--max-filesize','25000000',u],stderr=subprocess.PIPE); j=json.loads(raw)
   if not j.get('paths') or not (j.get('openapi') or j.get('swagger')):raise ValueError('not OpenAPI')
   (D/(p+'.spec.json')).write_bytes(raw);result={'provider':p,'source':u,'sha256':hashlib.sha256(raw).hexdigest(),'title':j.get('info',{}).get('title'),'version':j.get('info',{}).get('version'),'status':'machine spec retrieved'}
   (D/(p+'.json')).write_text(json.dumps(result,indent=2));print(p,'ok',len(j['paths']),flush=True);return
  except Exception as e:attempts.append({'url':u,'error':type(e).__name__})
 (D/(p+'.json')).write_text(json.dumps({'provider':p,'status':'no validated spec at attempted public URL','attempts':attempts},indent=2));print(p,'unavailable',flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(one,sources.items()))
