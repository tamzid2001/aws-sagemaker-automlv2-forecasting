"""Offline integrity, execution, and configuration-generation tests."""
import contextlib
import io
import json
import pathlib
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/"next-tools"))
from tf_catalog import build_config, read_json, required_example, check_block, check_type

PROVIDERS=read_json(BASE/"next-tools/providers.json")
PROVIDER_DIRS={json.loads(p.read_text())["source"]:p.parent for p in BASE.glob("*/metadata.json")}
DIRECTORIES={"resource":"resources","data":"data_sources","ephemeral":"ephemeral","function":"functions"}

class TestCatalog(unittest.TestCase):
    def test_all_records_wrappers_and_build(self):
        seen=0
        for meta in PROVIDERS:
            p=PROVIDER_DIRS[meta["source"]]
            index=read_json(p/"index.json")
            families=read_json(p/"families.json")
            self.assertEqual(set(index),set(DIRECTORIES))
            for kind,items in index.items():
                reported=meta[{"resource":"resources","data":"data_sources","ephemeral":"ephemeral_resources","function":"functions"}[kind]]
                self.assertEqual(len(items),reported)
                self.assertEqual(set(items),{f.stem for f in (p/DIRECTORIES[kind]).glob("*.py")})
                self.assertEqual(sorted(items),sorted(n for f in families.values() for n in f.get(kind,[])))
                cached={}
                for name,shard in items.items():
                    if shard not in cached: cached[shard]=read_json(p/"catalog"/shard)
                    schema=cached[shard][name]
                    file=p/DIRECTORIES[kind]/(name+".py")
                    code=file.read_text()
                    self.assertIn(repr(shard),code)
                    self.assertIn(repr(name),code)
                    self.assertIn(repr(kind),code)
                    # Every generated launcher is syntactically valid.
                    compile(code,str(file),"exec")
                    example={"args":[{"$variable":f"arg_{i}"} for i,_ in enumerate(schema.get("parameters",[]))]} if kind=="function" else required_example(schema)
                    config=build_config(meta,kind,name,schema,example)
                    self.assertIn(meta["source"],json.dumps(config))
                    self.assertIn("output" if kind=="function" else kind,config)
                    seen+=1
            self.assertEqual(set(families),{f.stem for f in (p/"services").glob("*.py")})
            for f in (p/"services").glob("*.py"):compile(f.read_text(),str(f),"exec")
        self.assertEqual(seen,sum(m["resources"]+m["data_sources"]+m["ephemeral_resources"]+m["functions"] for m in PROVIDERS))
        print(f"\nchecked {seen} object schemas, wrappers and required-input configurations")

    def test_every_provider_cli(self):
        for m in PROVIDERS:
            p=PROVIDER_DIRS[m["source"]]; index=read_json(p/"index.json")
            for kind,items in index.items():
                if not items:continue
                name=next(iter(items))
                script=p/DIRECTORIES[kind]/(name+".py")
                out=io.StringIO()
                with patch.object(sys,"argv",[str(script)]),contextlib.redirect_stdout(out):
                    runpy.run_path(str(script),run_name="__main__")
                self.assertEqual(json.loads(out.getvalue())["name"],name)

    def test_literal_escaping_and_variables(self):
        schema={"attributes":{"name":{"required":True,"type":"string"},"token":{"optional":True,"sensitive":True,"type":"string"}}}
        v={}; result=check_block({"name":"${var.danger} %{ bad","token":{"$variable":"credential"}},schema,v)
        self.assertEqual(result["name"],"$${var.danger} %%{ bad")
        self.assertEqual(result["token"],"${var.credential}")
        self.assertTrue(v["credential"]["sensitive"])

    def test_bad_input(self):
        s={"attributes":{"name":{"type":"string","required":True},"secret":{"type":"string","optional":True,"sensitive":True},"computed":{"computed":True}}}
        for value in ({},{"name":42},{"name":"x","computed":"y"},{"name":"x","secret":"no"},{"name":"x","unknown":"y"},{"name":{"$variable":"x;danger"}}):
            with self.assertRaises(ValueError):check_block(value,s,{})

    def test_nested(self):
        s={"attributes":{},"blocks":{"child":{"mode":"list","min":1,"max":2,"block":{"attributes":{"id":{"required":True,"type":"number"}}}}}}
        with self.assertRaises(ValueError):check_block({"child":[]},s,{})
        self.assertEqual(check_block({"child":[{"id":1}]},s,{}),{"child":[{"id":1}]})

    def test_emit_fresh_dir(self):
        p=PROVIDER_DIRS["exoscale/exoscale"]; script=p/"resources/exoscale_vpc.py"
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);params=root/"params.json"; idx=read_json(p/"index.json"); spec=read_json(p/"catalog"/idx["resource"]["exoscale_vpc"])["exoscale_vpc"]; params.write_text(json.dumps(required_example(spec)))
            new=root/"new";args=[str(script),"--params-file",str(params),"--emit",str(new)]
            with patch.object(sys,"argv",args), contextlib.redirect_stdout(io.StringIO()):runpy.run_path(str(script),run_name="__main__")
            self.assertIn("example",read_json(new/"main.tf.json")["resource"]["exoscale_vpc"])
            with patch.object(sys,"argv",args),contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                runpy.run_path(str(script),run_name="__main__")

if __name__=="__main__":unittest.main()
