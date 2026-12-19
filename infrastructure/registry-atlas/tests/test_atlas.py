import gzip
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import atlas

class AtlasTests(unittest.TestCase):
    def test_registry_totals_and_duplicate_accounting(self):
        summary = atlas.snapshot()["registry"]
        tf = atlas.read(atlas.DATA / "terraform.json.gz")
        tofu = atlas.read(atlas.DATA / "opentofu.json.gz")
        self.assertEqual(len(tf), summary["terraform"]["distinct_ids"])
        self.assertEqual(len({v["id"] for v in tf}), len(tf))
        self.assertEqual(len(tf)+summary["terraform"]["duplicate_rows"], summary["terraform"]["rows"])
        self.assertEqual(len(tofu), summary["opentofu"]["provider_metadata_files"])
        a={x["address"].casefold() for x in tf}
        b={x["address"].casefold() for x in tofu}
        self.assertEqual(len(a|b), summary["terraform_opentofu"]["distinct_casefold_addresses_union"])
        self.assertEqual(len(a&b), summary["terraform_opentofu"]["overlap"])
        self.assertEqual(len(atlas.read(atlas.DATA/"opentofu-modules.json.gz")), summary["opentofu"]["module_metadata_files"])
        self.assertEqual(len(atlas.read(atlas.DATA/"pulumi.json.gz")), summary["pulumi"]["unique_packages"])
        self.assertEqual(len(atlas.read(atlas.DATA/"apis-guru.json.gz")), summary["apis_guru"]["catalog_entries"])
    def test_all_provider_inventory(self):
        platforms = atlas.list_platforms()
        self.assertEqual(len(platforms),75)
        for p in platforms:
            key=p["key"]
            with self.subTest(provider=key):
                d=atlas.get_platform(key)
                self.assertTrue((ROOT/"providers"/(key+".md")).is_file())
                idx=atlas.read(atlas.INFRA/key/"index.json")
                for kind,field in [("resource","resources"),("data","data_sources"),("ephemeral","ephemeral"),("function","functions")]:
                    self.assertEqual(len(idx.get(kind,{})),d["terraform"][field])
                    for name in idx.get(kind,{}):
                        self.assertIn("schema",atlas.terraform_schema(key,kind,name))
                for name in atlas.location_inventory(key)["candidate_terraform_data_sources"]:
                    self.assertIn(name,idx["data"])
                self.assertFalse(atlas.validation_status(key)["live_test"]!="not_run_offline_only")
                for package in d["sdk_packages"]:
                    if path:=package.get("symbol_index"):
                        self.assertIsInstance(atlas.read(atlas.DATA/path),list)
                    if path:=package.get("command_index"):
                        self.assertIsInstance(atlas.read(atlas.DATA/path),list)
                for source in d["api_indexes"]:
                    if source["type"]=="existing-official":
                        base=atlas.INFRA/"next-tools"/"rest"/source["key"]
                        rows=[r for f in atlas.read(base/"manifest.json") for r in atlas.read(base/f)]
                    else:
                        rows=atlas.read(atlas.DATA/source["file"])
                    self.assertEqual(len(rows),source["operations"])
                self.assertIn("results",atlas.sdk_search(key,"list"))
                self.assertIn("results",atlas.cli_catalog(key))
                self.assertIn("results",atlas.api_operations(key))
    def test_facilities(self):
        d=atlas.read(atlas.DATA/"facility-aggregates.json")
        self.assertEqual(sum(d["by_country"].values()),d["active_facility_records"])
        self.assertEqual(len(d["by_country"]),d["countries_territories"])
        self.assertEqual(atlas.facilities("us")["country_count"],d["by_country"]["US"])
        self.assertLessEqual(len(atlas.facilities(limit=3)["country_distribution"]),3)
    def test_query_limits_and_bad_inputs(self):
        self.assertLessEqual(len(atlas.registry_search("cloud",limit=3)["results"]),3)
        self.assertIn("matches", atlas.registry_search("cloud", "opentofu-modules"))
        for bad in ["../","__unknown__"]:
            with self.assertRaises(ValueError): atlas.get_platform(bad)
        for bad in [0,101,True]:
            with self.assertRaises(ValueError): atlas.facilities(limit=bad)
        with self.assertRaises(ValueError): atlas.registry_search("a","../")
        with self.assertRaises(ValueError): atlas.terraform_schema("runpod","data","../")
        with self.assertRaises(ValueError): atlas.facilities("USA")
    def test_plan_only_and_scope_data(self):
        x=atlas.deployment_recipe("runpod","data","runpod_data_centers")
        self.assertFalse(x["execution"])
        self.assertIn("independent cleanup approval",x["required_approval"])
        for cloud in ["aws","gcp"]:
            r=atlas.location_scopes(cloud)
            self.assertEqual(len(r["scope_labels"]),r["count_including_global_or_special_labels"])
    def test_api_runpod_and_config(self):
        self.assertGreater(atlas.api_operations("runpod","GET")["matches"],0)
        cfg=atlas.read(ROOT/"mcp-provider-config.example.json")["mcpServers"]
        self.assertEqual(len(cfg),75)
        self.assertEqual({x["env"]["QUANTURA_PROVIDER"] for x in cfg.values()},{x["key"] for x in atlas.list_platforms()})

if __name__=="__main__":
    unittest.main()
