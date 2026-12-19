import pathlib,sys,json,unittest,subprocess
BASE=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from rest_catalog import records, INVENTORY
class TestREST(unittest.TestCase):
    def test_records_and_reviewed_operations(self):
        for provider,(_,_,_,path) in INVENTORY.items():
            rows=records(provider);meta=json.loads((BASE/"rest"/provider/"metadata.json").read_text())
            self.assertEqual(len(rows),meta["operations"])
            self.assertEqual(len(rows),len({(x["method"],x["path"]) for x in rows}))
            self.assertTrue(any(x["method"]=="GET" and x["path"]==path for x in rows))
            self.assertTrue(all(x["path"].startswith("/") and not x["path"].startswith("//") for x in rows))
    def test_no_live_without_confirmation(self):
        r=subprocess.run([sys.executable,str(BASE/"rest_catalog.py"),"cloudflare","--live-inventory"],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)
        self.assertIn("exact --confirm required",r.stderr)
if __name__=="__main__":unittest.main()
