import pathlib,sys,unittest,json,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from rest_catalog import load,BASE
class TestREST(unittest.TestCase):
 def test_all_specs(self):
  total=0
  for p in BASE.iterdir():
   if not p.is_dir():continue
   meta,rows=load(p.name);self.assertEqual(meta['operations'],len(rows))
   self.assertEqual(len(rows),len({(x["method"],x["path"]) for x in rows}))
   self.assertTrue(all(x["path"].startswith("/") and not x["path"].startswith("//") for x in rows))
   self.assertEqual(meta["unresolved_references"],len(json.loads((p/"unresolved.json").read_text())))
   total+=len(rows)
  self.assertGreater(total,0)
  print("\nverified",total,"REST method-path records")
 def test_offline_only(self):
  p=ROOT/"rest_catalog.py"
  r=subprocess.run([sys.executable,str(p),"vercel","--live"],capture_output=True,text=True)
  self.assertNotEqual(r.returncode,0)
  self.assertIn("unrecognized arguments",r.stderr)
if __name__=="__main__":unittest.main()
