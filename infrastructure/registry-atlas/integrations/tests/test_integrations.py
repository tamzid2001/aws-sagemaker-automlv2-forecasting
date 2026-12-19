import asyncio, collections, hashlib, json, os, pathlib, sys, tempfile, unittest, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import engine,materialize

class IntegrationTests(unittest.TestCase):
    def test_every_address_workspace(self):
        m=engine.manifest();seen=set();counts=collections.Counter()
        expected={r['address'] for r in engine.frontier.iter_addresses() if engine.frontier.ADDRESS.fullmatch(r['address'])}
        for b,ref in m['bundles'].items():
            path=engine.DATA/ref['file'];self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),ref['sha256'])
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                names=set(z.namelist())
                for r in engine.load_shard(m['providers'][b]):
                    address=r['address'];self.assertNotIn(address,seen);seen.add(address)
                    self.assertEqual(engine.get(address),r)
                    src=z.read(address+'/adapter.py').decode()
                    ns={'__name__':'generated_adapter'}
                    exec(compile(src,address+'/adapter.py','exec'),ns)
                    self.assertEqual(ns['describe']()['address'],address)
                    self.assertIn('# '+address,z.read(address+'/README.md').decode())
                    self.assertEqual(json.loads(z.read(address+'/integration.json'))['address'],address)
                    if r['pin']:
                        cfg=ns['initialize_configuration']()
                        self.assertEqual(cfg,json.loads(z.read(address+'/main.tf.json')))
                        self.assertEqual(set(cfg),{'terraform'})
                        self.assertEqual(cfg['terraform']['required_providers']['target']['source'],r['pin']['registry']+'/'+address)
                        counts['addresses_pinned']+=1
                    else:
                        with self.assertRaises(ValueError):ns['initialize_configuration']()
                        self.assertNotIn(address+'/main.tf.json',names)
                    counts[r['state']]+=1
                    for f in names:
                        if f.startswith(address+'/examples/'):
                            cfg=json.loads(z.read(f))
                            self.assertIn('terraform',cfg);self.assertFalse('provider' in cfg and not r.get('existing_schema'))
                            self.assertEqual(cfg['terraform']['required_providers']['target']['source'],r['pin']['registry']+'/'+address)
                            counts['generated_object_configuration_examples']+=1
        self.assertEqual(seen,expected);self.assertEqual(len(seen),8775)
        for k,v in counts.items():self.assertEqual(v,m['counts'][k],k)
    def test_schema_existing_runpod(self):
        result=engine.build_terraform('runpod/runpod','data','runpod_data_centers',{})
        self.assertIn('runpod_data_centers',result['configuration']['data'])
        self.assertEqual(result['evidence'],'previous exported machine schema')
        self.assertFalse(result['executed'])
        for bad in ({'fake_field':True},{'data_centers':[]},{'provider':'other'}):
            with self.assertRaises(ValueError):engine.build_terraform('runpod/runpod','data','runpod_data_centers',bad)
    def test_new_document_random(self):
        r=engine.get('hashicorp/random');self.assertEqual(r['documentation_version'],r['pin']['version'])
        with self.assertRaises(ValueError):engine.build_terraform('hashicorp/random','resource','random_id',{'byte_length':8})
        out=engine.build_terraform('hashicorp/random','resource','random_id',{'byte_length':8},allow_document_draft=True)
        self.assertEqual(out['configuration']['resource']['random_id']['example']['byte_length'],8)
        self.assertIn('draft',out['evidence'])
        for bad in ({},{'byte_length':'8'},{'byte_length':8,'hex':'x'},{'byte_length':8,'provisioner':{}}):
            with self.assertRaises(ValueError):engine.build_terraform('hashicorp/random','resource','random_id',bad,allow_document_draft=True)
    def test_imported_schema(self):
        # Synthetic schema fixture tests importer only; not provider runtime evidence.
        r=engine.get('hashicorp/random');source=r['pin']['registry']+'/'+r['address']
        schema={'format_version':'1.0','provider_schemas':{source:{'provider':{'block':{}},'resource_schemas':{'random_id':{'block':{'attributes':{'byte_length':{'required':True,'type':'number'},'token':{'optional':True,'sensitive':True,'type':'string'},'computed':{'computed':True,'type':'string'}}}}}}}}
        out=engine.build_terraform('hashicorp/random','resource','random_id',{'byte_length':4,'token':{'$variable':'safe'}},raw_schema=schema)
        self.assertIn('caller-supplied',out['evidence'])
        self.assertTrue(out['configuration']['variable']['safe']['sensitive'])
        with self.assertRaises(ValueError):engine.build_terraform('hashicorp/random','resource','random_id',{'byte_length':4,'token':'unsafe'},raw_schema=schema)
        with self.assertRaises(ValueError):engine.build_terraform('hashicorp/random','resource','random_id',{'byte_length':4},raw_schema={'format_version':'1.0','provider_schemas':{}})
    def test_pulumi_shape_all_packages(self):
        m=engine.manifest();counts=collections.Counter();keys=set()
        for ref in m['pulumi']:
            for r in engine.load_shard(ref):
                self.assertNotIn(r['key'],keys);keys.add(r['key'])
                counts['pulumi_shapes_retrieved']+=r['status']=='schema shapes retrieved'
                for field in ('resources','functions','types'):counts['pulumi_'+field]+=len(r.get(field,{}))
        self.assertEqual(len(keys),371)
        for k,v in counts.items():self.assertEqual(v,m['counts'][k],k)
        for ref in m['pulumi_bundles']:
            path=engine.DATA/ref['file'];self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),ref['sha256'])
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                for key in ref['keys']:
                    slug=hashlib.sha256(key.encode()).hexdigest()[:24]
                    ns={'__name__':'generated_pulumi_adapter'}
                    exec(compile(z.read(slug+'/adapter.py'),slug+'/adapter.py','exec'),ns)
                    self.assertEqual(ns['describe']()['key'],key)
                    self.assertIn(key,z.read(slug+'/README.md').decode())
    def test_pulumi_resource(self):
        key='pulumi:pulumi:random:4.21.6';token='random:index/randomBytes:RandomBytes'
        out=engine.build_pulumi(key,token,{'length':8})
        self.assertEqual(out['project_fragment']['resources']['example']['properties'],{'length':8})
        self.assertFalse(out['executed'])
        for bad in ({},{'length':True},{'length':1.5},{'length':8,'unknown':1}):
            with self.assertRaises(ValueError):engine.build_pulumi(key,token,bad)
    def test_materialize(self):
        with tempfile.TemporaryDirectory() as d:
            path=pathlib.Path(d)/'new';out=materialize.materialize('hashicorp/random',path)
            self.assertTrue((path/'README.md').exists());self.assertTrue((path/'adapter.py').exists());self.assertGreaterEqual(out['files'],4)
            with self.assertRaises(FileExistsError):materialize.materialize('hashicorp/random',path)
    def test_digest_invalid_address_pagination(self):
        ref=next(iter(engine.manifest()['providers'].values()))
        with self.assertRaises(ValueError):engine.load_shard({**ref,'sha256':'0'*64})
        with self.assertRaises(ValueError):engine.get('../bad')
        with self.assertRaises(ValueError):engine.search(limit=101)
        self.assertEqual(engine.search(limit=1)['total'],8775)
try:
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:ClientSession=None
@unittest.skipUnless(ClientSession,'install pinned MCP SDK')
class MCPTest(unittest.TestCase):
    def test_stdio(self):
        async def go():
            params=StdioServerParameters(command=sys.executable,args=[str(ROOT/'mcp_server.py')],env=dict(os.environ))
            async with stdio_client(params) as (read,write),ClientSession(read,write) as s:
                await s.initialize();self.assertEqual(len((await s.list_tools()).tools),12)
                for tool,args in [('integration_summary',{}),('inspect_integration',{'address':'hashicorp/random'}),('draft_terraform',{'address':'hashicorp/random','kind':'resource','name':'random_id','inputs':{'byte_length':8},'allow_document_draft':True}),('draft_pulumi_resource',{'key':'pulumi:pulumi:random:4.21.6','token':'random:index/randomBytes:RandomBytes','inputs':{'length':8}})]:
                    r=await s.call_tool(tool,args);self.assertFalse(r.isError,str(r.content)[:500])
        asyncio.run(go())
