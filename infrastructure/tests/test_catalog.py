import contextlib
import importlib.util
import io
import json
import runpy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from cloud_catalog import require_exact_confirmation, run_service, summarize, default_operation
from tools.generate_wrappers import filename, render, PROVIDERS

class CatalogTests(unittest.TestCase):
    def test_all_services_have_runnable_offline_entrypoints(self):
        for provider in PROVIDERS:
            catalog=json.loads((ROOT/provider/"catalog.json").read_text())
            expected={filename(x["id"]):x for x in catalog["services"]}
            self.assertEqual(len(expected),len(catalog["services"]))
            self.assertEqual(set(expected),{p.name for p in (ROOT/provider/"services").glob("*.py")})
            for name,spec in expected.items():
                with self.subTest(provider=provider,service=spec["id"]):
                    p=ROOT/provider/"services"/name
                    self.assertEqual(p.read_text(),render(provider,spec))
                    compile(p.read_text(),str(p),"exec")
                    scope=runpy.run_path(str(p))
                    self.assertEqual(scope["SERVICE"],spec)
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        self.assertEqual(scope["main"]([]),0)
                    payload=json.loads(out.getvalue())
                    self.assertEqual(payload["id"],spec["id"])
                    self.assertEqual(payload["mode"],"catalog")

    def test_live_confirmation_requires_exact_scope(self):
        with self.assertRaises(ValueError):
            require_exact_confirmation("aws","s3","ListBuckets","aws:ec2:ListBuckets")
        require_exact_confirmation("aws","s3","ListBuckets","aws:s3:ListBuckets")

    def test_live_needs_operation(self):
        with self.assertRaises(SystemExit),contextlib.redirect_stderr(io.StringIO()):
            run_service("aws",{"id":"s3","inventory":"ListBuckets"},["--live"])

    def test_summary_hides_resource_contents(self):
        self.assertEqual(summarize({"Secret":"not printed","Buckets":[{"Name":"secret"}]}),
                         {"response_field_count":2,"array_lengths":{"Buckets":1}})

    def test_recipe_configuration(self):
        for provider in PROVIDERS:
            recipe=json.loads((ROOT/provider/"terraform"/"main.tf.json").read_text())
            self.assertIn("required_providers",recipe["terraform"])
            self.assertGreater(len(recipe["resource"]),0)
            self.assertNotIn("access_key",next(iter(recipe["provider"].values())))
            self.assertNotIn("secret_key",next(iter(recipe["provider"].values())))
        aws=json.loads((ROOT/"aws"/"terraform"/"main.tf.json").read_text())
        self.assertFalse(aws["resource"]["aws_s3_bucket"]["private"]["force_destroy"])
        self.assertTrue(all(x is True for k,x in aws["resource"]["aws_s3_bucket_public_access_block"]["private"].items() if k!="bucket"))

    def test_gcp_eval_default_is_offline(self):
        ns=runpy.run_path(str(ROOT/"gcp"/"agent_evaluation.py"))
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            self.assertEqual(ns["main"](["--project","demo","--model","example"]),0)
        self.assertEqual(json.loads(stdout.getvalue())["cloud_calls"],0)

    def test_no_default_network(self):
        # Any attempt to invoke a cloud adapter from default catalog path fails test.
        spec={"id":"s3","inventory":"ListBuckets"}
        with patch("cloud_catalog.RUNNERS",{"aws":lambda *_:self.fail("Unexpected adapter call")}):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run_service("aws",spec,[]),0)

if __name__=="__main__":
    unittest.main()
