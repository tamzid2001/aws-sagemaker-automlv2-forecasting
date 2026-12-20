"""Offline tests. Fixtures are invented inputs, not vendor-produced files or lock hashes."""
import csv
import hashlib
import json
import os
import tempfile
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from .alternatives import ROOT, cache_plan, profiles
from .export_cost import cost, plan, snapshot, verify
from .review import lookup


def example(name):
    return json.loads((ROOT/(name+'-example.json')).read_text())


def fake_lock(address,version):
    return ('provider "registry.terraform.io/'+address+'" {\n  version = "'+version+
            '"\n  hashes = [\n    "h1:'+'A'*43+'=",\n  ]\n}\n')


class AlternativeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root/'closed'
        self.source.mkdir()
        self.lock = self.root/'synthetic.lock'
        self.lock.write_text(fake_lock('hashicorp/ad','0.5.0'))
        self.output = self.root/'new.zip'
        self.data = (b'{"event":"test","index":1}\r\n'*10000)+bytes(range(256))
        (self.source/'sample.bin').write_bytes(self.data)
        (self.source/'locale').mkdir()
        (self.source/'locale/metadata').write_bytes(b'opaque\x00fixture')
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {'TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE':'false'}).start()

    def test_each_excluded_version(self):
        with (ROOT/'offline-coverage.csv').open() as f:
            versions = {r['address']:r['archive_version'] for r in csv.DictReader(f)
                        if int(r['patch_paths_tested'])==0}
        self.assertEqual(len(versions),13)
        self.assertEqual(set(versions),set(profiles()))
        original = snapshot(self.source)
        for i,(address,version) in enumerate(versions.items()):
            with self.subTest(address=address):
                row = lookup(address)['external_cost_controls']
                self.assertEqual(row['version'],version)
                self.lock.write_text(fake_lock(address,version))
                cfg = dict(example('cache'),address=address,version=version)
                result = cache_plan(**cfg,lock=self.lock,directory=self.root)
                self.assertEqual(result['stress']['savings_usd'],Decimal('0.257'))
                self.assertEqual(result['typical']['avoided_download_bytes'],3800000000)
                folder = Path(result['environment']['TF_PLUGIN_CACHE_DIR'])
                self.assertEqual(folder.stat().st_mode & 0o777,0o700)
                cfg['policy']['exclusive_worker'] = False
                self.assertFalse(cache_plan(**cfg,lock=self.lock,directory=self.root)['environment'])
                job = dict(example('archive'),address=address,version=version)
                dest = self.root/(str(i)+'.zip')
                result = plan(**job,source=self.source,destination=dest)
                self.assertEqual(result['sha256'],hashlib.sha256(dest.read_bytes()).hexdigest())
                with zipfile.ZipFile(dest) as z:
                    self.assertEqual(z.read('sample.bin'),self.data)
                    self.assertEqual(z.read('locale/metadata'),b'opaque\x00fixture')
                self.assertEqual(snapshot(self.source),original)
                self.assertLess(dest.stat().st_size, len(self.data))
                self.assertNotIn('sample.bin',str(result))
                job['policy']['same_access_and_retention']=False
                self.assertIsNone(plan(**job,source=self.source)['selected'])
                with self.assertRaises(ValueError):
                    plan(**dict(job,version='unknown'),source=self.source)

    def test_lock_and_isolation(self):
        cfg = example('cache')
        first = cache_plan(**cfg,lock=self.lock)
        self.assertFalse(first['environment'])
        for field, value in [('platform','windows_amd64'),('worker','02'),('tool','tofu')]:
            other = cache_plan(**{**cfg,field:value},lock=self.lock)
            self.assertNotEqual(first['cache_key'],other['cache_key'])
        os.environ['TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE']='true'
        self.assertIn('unsafe_cache_override',cache_plan(**cfg,lock=self.lock)['rejected'])
        for data in ['none',fake_lock('hashicorp/ad','0.6.0'),self.lock.read_text()*2,
                     self.lock.read_text().replace('h1:', 'zh:')]:
            self.lock.write_text(data)
            with self.assertRaises(ValueError):
                cache_plan(**cfg,lock=self.lock)

    def test_no_cache_when_unprofitable_or_shared(self):
        cfg = example('cache')
        cfg['stress']['warm_seconds']=61
        self.assertIn('no_robust_savings',cache_plan(**cfg,lock=self.lock)['rejected'])
        self.root.chmod(0o755)
        with self.assertRaises(ValueError):
            cache_plan(**example('cache'),lock=self.lock,directory=self.root)

    def test_storage_floors_and_read_cost(self):
        tier = example('archive')['tiers']['infrequent']
        self.assertEqual(cost([1,2],tier,1,0,0),Decimal('0.000023145728'))
        cfg = example('archive')
        cfg['stress_reads']=100000
        cfg['tiers']['standard']['equivalent_protection']=False
        self.assertIsNone(plan(**cfg,source=self.source)['selected'])

    def test_deadlines_and_gates(self):
        for key in ('max_bundle_bytes','max_restore_seconds','restore_tested','full_cohort_reads'):
            cfg = example('archive')
            cfg['policy'][key]=1 if key.startswith('max_') else 'true'
            result = plan(**cfg,source=self.source,destination=self.output)
            self.assertIsNone(result['selected'])
            self.assertFalse(self.output.exists())
        with self.assertRaises(ValueError):
            plan(**example('archive'),source=self.source,destination=self.source/'out.zip')

    def test_unsafe_or_corrupt(self):
        self.output.write_bytes(b'preserve')
        with self.assertRaises(FileExistsError):
            plan(**example('archive'),source=self.source,destination=self.output)
        self.assertEqual(self.output.read_bytes(), b'preserve')
        with self.output.open('rb') as f, self.assertRaises(zipfile.BadZipFile):
            verify(f,snapshot(self.source))
        (self.source/'link').symlink_to(self.lock)
        with self.assertRaises(ValueError):
            plan(**example('archive'),source=self.source)

    def test_incompressible_does_not_switch(self):
        (self.source/'sample.bin').unlink()
        self.assertIsNone(plan(**example('archive'),source=self.source)['selected'])
