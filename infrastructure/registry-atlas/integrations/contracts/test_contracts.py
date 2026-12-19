import json,unittest,asyncio,sys,os
import providers,rpc,api,releases,documents
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
class Contracts(unittest.TestCase):
    def test_rpc_roundtrip(self):
        count=0
        for key in rpc.INDEX:
            pool,methods=rpc.service(key)
            for method,m in methods.items():
                self.assertEqual(rpc.inspect(key,method)['request'],m.input_type.full_name)
                self.assertEqual(rpc.encode(key,method,{})['byte_count'],0)
                self.assertIsInstance(rpc.decode(key,method,''),dict)
                count+=1
        self.assertEqual(count,3311)
    def test_rpc_fields(self):
        path='/temporal.api.workflowservice.v1.WorkflowService/DescribeNamespace'
        self.assertGreater(rpc.encode('temporal',path,{'namespace':'demo'})['byte_count'],0)
        with self.assertRaises(rpc.json_format.ParseError):rpc.encode('temporal',path,{'wrongField':1})
    def test_all_api_contracts(self):
        count=0
        for key in api.INDEX:
            defs,ops=api.package(key)
            def visit(node):
                if isinstance(node,list):
                    for x in node:visit(x)
                if isinstance(node,dict):
                    if isinstance(node.get('$ref'),str):
                        self.assertTrue(node['$ref'].startswith('#/definitions/'))
                        self.assertIn(node['$ref'].split('/')[-1],defs)
                    for x in node.values():visit(x)
            visit(defs)
            for (verb,path),op in ops.items():
                visit(op)
                self.assertEqual(api.operation(key,verb,path),op)
                count+=1
                if op.get('blocked'):
                    with self.assertRaises(ValueError):api.draft(key,verb,path)
        self.assertEqual(count,8942)
    def test_each_api(self):
        samples=json.loads((providers.ROOT/'examples.json').read_text())
        self.assertEqual(set(samples),set(api.INDEX))
        for key,kwargs in samples.items():
            with self.subTest(key=key):
                draft=api.draft(key,'GET',**kwargs)
                self.assertFalse(draft['executed'])
                self.assertNotIn('{',draft['relative_url'])
                self.assertEqual(draft['source_sha256'],api.INDEX[key]['source_sha256'])
    def test_api_payloads(self):
        self.assertEqual(api.draft('runpod','GET','/pods',{'query:computeType':'GPU'})['relative_url'],'/pods?computeType=GPU')
        self.assertTrue(api.check_response('runpod','GET','/pods',200,[])['shape_checked'])
        with self.assertRaises(ValueError):api.draft('runpod','GET','/pods',{'query:computeType':'INVALID'})
        with self.assertRaises(ValueError):api.draft('runpod','POST','/pods')
        with self.assertRaises(ValueError):api.draft('runpod','POST','/pods',body={'computeType':'INVALID'})
        with self.assertRaises(ValueError):api.check_response('runpod','GET','/pods',200,False)
    def test_provider(self):
        r=providers.build('hashicorp/random','resource','random_id',{'byte_length':8})
        self.assertIn('registry.opentofu.org/hashicorp/random',str(r['configuration']))
        for x in [{},{'byte_length':'8'},{'byte_length':4,'hex':'x'}]:
            with self.assertRaises(ValueError):providers.build('hashicorp/random','resource','random_id',x)
    def test_ledger(self):
        counts=json.loads((providers.ROOT/'releases.json').read_text())['counts']
        self.assertEqual(counts['addresses'],8775)
        self.assertEqual(counts['terraform_attempted'],7997)
        for a in providers.FILES:
            row=releases.status(a)
            if not row['pin']:self.assertIn('-',row['archive_version'])
            else:self.assertNotIn('-',row['pin']['version'].split('+')[0])
    def test_universe(self):
        draft=providers.build('operatorequals/universe','resource','universe',{'config':'{}'})
        self.assertIn('universe',draft['configuration']['resource'])
        self.assertEqual(draft['required_environment'],{'TERRAFORM_UNIVERSE_PROVIDERNAME':'universe'})
        self.assertEqual(draft['archived_name'],'universe_v0.1.2')
        with self.assertRaises(ValueError):providers.build('operatorequals/universe','resource','universe_v0.1.2',{})
    def test_documents_and_releases(self):
        counts=json.loads((providers.ROOT/'releases.json').read_text())['counts']
        total=0
        for i in range(64):
            bucket=f'{i:02x}'
            docs=documents.shard(bucket)
            for a,r in releases.shard(bucket).items():
                self.assertEqual(r['archive_version'] is not None,a in providers.FILES)
                if r['pin']:self.assertIn('terraform',releases.initialize(a))
                else:
                    with self.assertRaises(ValueError):releases.initialize(a)
                if r['terraform_observation']=='observed':
                    v,h,items=docs[a]
                    self.assertEqual((v,h,len(items)),(r['terraform_version'],r['response_sha256'],r['documents']))
                    total+=len(items)
        self.assertEqual(total,counts['documentation_rows'])
        self.assertEqual(releases.search(scope='no_schema')['total'],counts['without_schema'])
        self.assertGreater(documents.search('hashicorp/random',category='resources',query='id')['total'],0)
    def test_mcp(self):
        async def run():
            params=StdioServerParameters(command=sys.executable,args=[str(providers.ROOT/'server.py')],env=dict(os.environ))
            async with stdio_client(params) as (rd,wr),ClientSession(rd,wr) as s:
                await s.initialize()
                self.assertEqual(len((await s.list_tools()).tools),26)
                for tool,args in [('available_contracts',{}),('registry_candidate',{'address':'a0s/postgresql','registry':'registry.terraform.io','version':'1.14.0-jumphost-1'}),('evidence_fields',{'address':'0011blindmice/argocd','limit':1}),('evidence_inspect',{'address':'0011blindmice/argocd','group':0}),('evidence_check',{'address':'0011blindmice/argocd','group':0,'values':{'server_addr':'demo.invalid'}}),('evidence_search',{'scope':'partial','limit':1}),('registry_status',{'address':'hashicorp/random'}),('tofu_build',{'address':'hashicorp/random','kind':'resource','name':'random_id','inputs':{'byte_length':8}}),('rest_draft',{'key':'runpod','method':'GET','path':'/pods'}),('rpc_encode',{'key':'temporal','method':'/temporal.api.workflowservice.v1.WorkflowService/GetSystemInfo','values':{}})]:
                    r=await s.call_tool(tool,args)
                    self.assertFalse(r.isError,str(r.content)[:350])
        asyncio.run(run())
if __name__=='__main__':unittest.main()
