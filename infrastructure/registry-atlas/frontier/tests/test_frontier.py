import asyncio, collections, hashlib, json, os, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import catalog

class AllAddresses(unittest.TestCase):
    def test_every_address(self):
        counts=collections.Counter(); categories=collections.Counter(); seen=set()
        for r in catalog.iter_addresses():
            address=r["address"]
            self.assertNotIn(address,seen);seen.add(address)
            self.assertEqual(catalog.inspect_address(address),r)
            categories[r["classification"]["category"]]+=1
            plan=catalog.provider_plan(address)
            self.assertFalse(plan["executes"]);self.assertFalse(r["live_deployment_tested"])
            self.assertFalse(r["working_integration_verified"])
            counts["addresses_processed"]+=1
            if not catalog.ADDRESS.fullmatch(address):
                self.assertEqual(r["status"],"quarantined_invalid_address")
                self.assertEqual(plan["status"],"blocked")
                counts["quarantined_invalid_address"]+=1
            else:
                counts["valid_address_syntax"]+=1
                if r["recommended_pin"]:
                    counts["address_with_pin"]+=1
                    self.assertEqual(plan["configuration"],{"terraform":{"required_providers":{"target":{
                        "source":r["recommended_pin"]["registry"]+"/"+address,"version":"= "+r["recommended_pin"]["version"]}}}})
                else:self.assertEqual(plan["status"],"blocked")
            counts["terraform_metadata_reconciled"]+="terraform" in r["registries"]
            counts["tofu_blob_verified"]+="opentofu" in r["registries"]
        m=catalog.manifest("address")
        for key,value in counts.items():self.assertEqual(m["counts"][key],value,key)
        self.assertEqual(dict(categories),m["categories"])
        self.assertEqual(len(seen),8778)
    def test_unique_snapshot_set(self):
        import gzip
        base=ROOT.parent/"data"
        tf=json.load(gzip.open(base/"terraform.json.gz","rt"));tofu=json.load(gzip.open(base/"opentofu.json.gz","rt"))
        expected={x["address"].casefold() for x in tf+tofu}
        self.assertEqual(expected,{x["address"] for x in catalog.iter_addresses()})
    def test_repository_groups(self):
        m=catalog.manifest("address")
        groups=catalog.read_shard(m["repository_groups_file"])
        expected={r["address"]:r.get("repository_group") for r in catalog.iter_addresses() if r.get("repository_group")}
        actual={address:g["repository"] for g in groups for address in g["addresses"]}
        self.assertEqual(expected,actual)
        self.assertEqual(len(groups),m["counts"]["repository_groups"])
        self.assertEqual(sum(g["count"]>1 for g in groups),m["counts"]["multi_address_repository_groups"])

    def test_pagination(self):
        a=catalog.search_addresses(limit=2);b=catalog.search_addresses(limit=2,offset=2)
        self.assertEqual(a["total"],8778);self.assertEqual(a["next_offset"],2);self.assertNotEqual(a["items"],b["items"])
        for kwargs in [{"limit":101},{"offset":-1},{"limit":0}]:
            with self.assertRaises(ValueError):catalog.search_addresses(**kwargs)
        with self.assertRaises(KeyError):catalog.inspect_address("../../etc/passwd")
    def test_source_evidence(self):
        m=catalog.manifest("evidence");counts=collections.Counter();languages=collections.Counter()
        for k,v in m["providers"].items():
            meta=catalog.provider_evidence(k)
            ids={r["id"] for r in meta["sources"]}
            self.assertEqual(len(ids),v["sources"])
            n=0
            for ref in v["symbol_shards"]:
                for sid,path,lang,kind,name,line,vis in catalog.read_shard(ref):
                    self.assertIn(sid,ids);self.assertTrue(path and name and kind and vis)
                    self.assertGreaterEqual(line,1);languages[lang]+=1;n+=1
            self.assertEqual(n,v["declarations"])
            n=0
            for ref in v["api_shards"]:
                for row in catalog.read_shard(ref):
                    self.assertIn(row["source_id"],ids);kind=row["kind"];r=row["record"]
                    counts[kind+"_records"]+=1;n+=1
                    if kind=="rest":
                        self.assertIn(r["method"],{"GET","POST","PUT","PATCH","DELETE","OPTIONS","HEAD","TRACE"})
                        self.assertTrue(r["path"].startswith("/"))
                    if kind=="grpc":self.assertTrue(r["rpc"] and r["service_candidate"])
            self.assertEqual(n,v["api_records"])
        self.assertEqual(dict(languages),m["languages"])
        for k,v in counts.items():self.assertEqual(v,m["counts"][k])
        self.assertEqual(sum(languages.values()),m["counts"]["sdk-go_declarations"]+m["counts"]["source_declarations"])
    def test_pulumi_all_packages(self):
        m=catalog.manifest("evidence");keys=set();counts=collections.Counter()
        for ref in m["pulumi"]:
            for r in catalog.read_shard(ref):
                self.assertNotIn(r["key"],keys);keys.add(r["key"])
                for field in ("resources","functions","types"):counts["pulumi_"+field]+=len(r.get(field,[]))
                counts["pulumi_schemas_retrieved"]+=r["status"]=="retrieved schema metadata"
        self.assertEqual(len(keys),371)
        for k,v in counts.items():self.assertEqual(v,m["counts"][k])
    def test_digest_fail_closed(self):
        ref=next(iter(catalog.manifest("address")["manifest"].values()))
        with self.assertRaises(ValueError):catalog.read_shard({**ref,"sha256":"0"*64})

try:
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:ClientSession=None
@unittest.skipUnless(ClientSession,"install pinned MCP SDK")
class MCPTests(unittest.TestCase):
    def test_protocol(self):
        async def go():
            params=StdioServerParameters(command=sys.executable,args=[str(ROOT/"mcp_server.py")],env=dict(os.environ))
            async with stdio_client(params) as (read,write),ClientSession(read,write) as s:
                await s.initialize()
                self.assertEqual(len((await s.list_tools()).tools),11)
                for tool,args in [("summary",{}),("inspect_address",{"address":"hashicorp/aws"}),("provider_plan",{"address":"hashicorp/aws"}),("search_symbols",{"provider":"mongodb","query":"Client","limit":2}),("search_apis",{"provider":"temporal","kind":"grpc","limit":2}),("search_pulumi",{"query":"aws","limit":2})]:
                    result=await s.call_tool(tool,args)
                    self.assertFalse(result.isError,str(result.content)[:500])
        asyncio.run(go())
