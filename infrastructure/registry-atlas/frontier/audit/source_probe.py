import json,subprocess,pathlib,hashlib,zipfile,io,re,concurrent.futures,urllib.parse,collections
import yaml
from static_parser import scan
D=pathlib.Path('research/frontier/source');D.mkdir(exist_ok=True)
P=json.load(open('repo/infrastructure/registry-atlas/data/providers.json'));pins={x['key']:x for x in json.load(open('repo/infrastructure/next-tools/providers.json'))}
missing=[k for k,v in P.items() if not any(x.get('symbol_index') for x in v['sdk_packages'])]
# Exact source repo candidates; verify public commit and parse at returned SHA.
extra=[
('cudocompute','cudoventures/cudo-compute-python-client','vendor Python SDK candidate'),
('hivelocity','hivelocity/hivelocity-client-go','vendor Go API client candidate'),
('kingsoft','KscSDK/ksc-sdk-go','vendor Go SDK candidate'),
('packetfabric','PacketFabric/packetfabric-api-examples','vendor REST examples, not standalone SDK'),
('rancher','rancher/go-rancher','archived vendor Go API bindings; not current Rancher management coverage'),
('yugabyte','yugabyte/ybm-cli','vendor managed cloud CLI candidate'),
('bunny','BunnyWay/cli','vendor CLI and SDK candidate'),('bunny','BunnyWay/documentation','vendor documentation/spec candidate'),
('cloudamqp','cloudamqp/amqp-client.rb','AMQP data-plane client'),('cloudamqp','cloudamqp/amqp-client.go','AMQP data-plane client'),
('cloudamqp','84codes/go-api','historical management client candidate'),
('fly','superfly/fly-go','vendor SDK candidate'),('fly','superfly/flyctl','vendor CLI candidate'),
('cudocompute','CudoVentures/cudo-compute','vendor SDK candidate'),('packetfabric','PacketFabric/packetfabric-go','vendor SDK candidate'),
('render','render-oss/sdk','vendor early-access SDK'),('render','render-oss/cli','vendor CLI'),
('timescale','timescale/tiger-cli','vendor CLI candidate'),('timescale','timescale/timescale','database engine source, not hosted management SDK'),
('twingate','Twingate-Labs/Twingate-CLI','labs CLI candidate'),
('openai','openai/openai-java','Java SDK candidate'),('openai','openai/openai-dotnet','C# SDK candidate'),('openai','openai/openai-ruby','Ruby SDK candidate'),
('anthropic','anthropics/anthropic-sdk-java','Java SDK candidate'),('anthropic','anthropics/anthropic-sdk-ruby','Ruby SDK candidate'),
('mongodb','mongodb/mongo-java-driver','data-plane driver'),('mongodb','mongodb/mongo-csharp-driver','data-plane driver'),('mongodb','mongodb/mongo-rust-driver','data-plane driver'),('mongodb','mongodb/mongo-ruby-driver','data-plane driver'),
('datadog','DataDog/datadog-api-client-java','Java API SDK candidate'),('datadog','DataDog/datadog-api-client-ruby','Ruby API SDK candidate'),
('confluent','confluentinc/confluent-kafka-dotnet','C# data-plane driver'),('confluent','confluentinc/confluent-kafka-go','Go data-plane driver'),
('redis','redis-rs/redis-rs','Rust data-plane client candidate'),('redis','redis/jedis','Java data-plane client candidate'),
('pulsar','apache/pulsar-client-go','Go data-plane client'),('pulsar','apache/pulsar-client-rust','Rust data-plane client candidate'),('pulsar','apache/pulsar-client-dotnet','C# data-plane client candidate'),
('nebius','nebius/api','public protobuf candidate'),('temporal','temporalio/api','public protobuf API'),('temporal','temporalio/sdk-java','Java SDK candidate'),('temporal','temporalio/sdk-dotnet','C# SDK candidate'),('temporal','temporalio/sdk-ruby','Ruby SDK candidate'),('temporal','temporalio/sdk-core','Rust SDK candidate'),
('yandex','yandex-cloud/cloudapi','official cloud API protobuf candidate'),('nutanix','nutanix/ntnx-api-golang-clients','Go SDK candidate'),
('pinecone','pinecone-io/pinecone-java-client','Java SDK candidate'),('pinecone','pinecone-io/pinecone-rust-client','Rust SDK candidate'),
('clickhouse','ClickHouse/clickhouse-java','Java data-plane client'),('clickhouse','ClickHouse/clickhouse-rs','Rust data-plane client'),
('neon','neondatabase/neon','database engine source, not hosted management SDK'),
('twingate','Twingate-Labs/twingate-python','labs SDK candidate'),('hivelocity','hivelocity/hivelocity-sdk-go','vendor SDK candidate'),
('tianyi','ctyun-it/ctyun-sdk-go','vendor SDK candidate'),('zerotier','zerotier/zerotier-one','network engine source, not management SDK')
]
def get(url,cap=30000000,seconds=40):return subprocess.check_output(['curl','-fsSL','--max-time',str(seconds),'--max-filesize',str(cap),url],stderr=subprocess.PIPE)
def one(x):
 k,repo,scope,revision=x;ident=hashlib.sha256((k+'|'+repo+'|'+scope).encode()).hexdigest()[:20];out={'provider':k,'repo':'https://github.com/'+repo,'scope':scope,'revision':revision};p=D/(ident+'.json')
 if p.exists() and json.loads(p.read_text()).get('status')=='static source inspection':return
 try:
  if not revision:
   u='https://api.github.com/repos/'+repo+'/commits/HEAD';meta=json.loads(get(u,3000000,20));revision=meta.get('sha')
   if not re.fullmatch(r'[0-9a-f]{40}',revision or ''):raise ValueError('unresolved immutable HEAD')
   out.update(revision=revision,commit_source=u)
  u='https://codeload.github.com/'+repo+'/zip/'+urllib.parse.quote(revision,safe='')
  raw=get(u);z=zipfile.ZipFile(io.BytesIO(raw));out.update(archive_url=u,archive_sha256=hashlib.sha256(raw).hexdigest())
  if sum(f.file_size for f in z.infolist())>250_000_000:raise ValueError('uncompressed archive exceeds cap')
  files=[f for f in z.infolist() if not f.is_dir() and f.file_size<=2_000_000]
  symbols,stats=scan(((f.filename,z.read(f)) for f in files if f.filename.endswith(('.go','.rs','.java','.cs','.rb','.py','.ts'))))
  (D/(ident+'.symbols.json')).write_text(json.dumps(symbols,separators=(',',':')))
  # Parse public machine-readable specs from public SDK/provider source, not live API endpoints.
  apis=[];protos=[];cli=[]
  for f in files:
   path=f.filename
   if path.endswith('.proto'):
    s=z.read(f).decode(errors='replace');s=re.sub(r'/\*.*?\*/|//[^\n]*','',s,flags=re.S)
    pkg=re.search(r'\bpackage\s+([\w.]+)\s*;',s)
    for service,block in re.findall(r'\bservice\s+(\w+)\s*\{(.*?)(?=\n\s*service\b|\Z)',s,re.S):
     for name,request,response in re.findall(r'\brpc\s+(\w+)\s*\(\s*(?:stream\s+)?([\w.]+)\s*\)\s*returns\s*\(\s*(?:stream\s+)?([\w.]+)\s*\)',block):protos.append({'source':path,'package':pkg.group(1) if pkg else '', 'service_candidate':service,'rpc':name,'request':request,'response':response})
   elif path.endswith(('.json','.yaml','.yml')) and re.search(r'(openapi|swagger)',path,re.I):
    try:
     b=z.read(f);spec=json.loads(b) if path.endswith('.json') else yaml.safe_load(b)
     if not isinstance(spec,dict) or not isinstance(spec.get('paths'),dict) or not (spec.get('openapi') or spec.get('swagger')):continue
     for route,ops in spec['paths'].items():
      if not isinstance(route,str) or not isinstance(ops,dict):continue
      for method,op in ops.items():
       if method in {'get','post','put','patch','delete','head','options','trace'} and isinstance(op,dict):apis.append({'source':path,'method':method.upper(),'path':route,'operation_id':op.get('operationId')})
    except (ValueError,TypeError,yaml.YAMLError):pass
   elif path.endswith('.go') and re.search(r'/(cmd|cli)/',path):
    b=z.read(f).decode(errors='replace')
    for m in re.findall(r'\bUse:\s*"([^"\n]{1,160})"',b):cli.append([path,m])
  out.update(status='static source inspection',symbols=len(symbols),language_stats=stats,symbol_file=ident+'.symbols.json',api=apis,grpc_candidates=protos,cli_candidates=cli)
 except Exception as e:out.update(status='unavailable or bounded out',error=str(e)[:180])
 p.write_text(json.dumps(out,separators=(',',':')));print(k,repo,out['status'],out.get('symbols',0),flush=True)
jobs=[(k,pins[k]['repo'].removeprefix('https://github.com/'),'pinned Terraform provider implementation; not standalone SDK',pins[k]['source_index'].get('revision')) for k in missing]
jobs += [(k,r,s,None) for k,r,s in extra]
jobs=[(k,r,s,None) for k,r,s in extra[:6]] if __import__('sys').argv[1:]==['--six'] else jobs
print('jobs',len(jobs),flush=True)
with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(one,jobs))
