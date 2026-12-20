import unittest
from collections import Counter
from decimal import Decimal

from .audit import audit, fields
from .optimize import PLATFORMS, item, storage, scenario
from .review import fragment, lookup, rows


class ReviewTests(unittest.TestCase):
    def test_sources(self):
        platforms = list(rows('platform-review.csv'))
        self.assertEqual(len(platforms), len(PLATFORMS))
        self.assertEqual({r['platform'] for r in platforms}, PLATFORMS)
        for r in platforms:
            self.assertTrue(r['review'] and r['reference'].startswith('https://'))
        self.assertTrue(lookup('castai/castai','interruptible')['controls'])
        self.assertEqual(lookup('backblaze')['controls'], [])
        with self.assertRaises(ValueError):
            lookup('unknown/xyz')

    def test_all_fields(self):
        counts = Counter()
        versions, resources = {}, {}
        for r in fields():
            address, kind = r['address'], r['resource']
            counts[address, r['review']] += 1
            self.assertEqual(versions.setdefault(address, r['archive_version']), r['archive_version'])
            resources[address,kind] = dict(mode='managed', type=kind,
                provider_name='registry.terraform.io/'+address, values={})
        refs = list(rows('references.csv'))
        self.assertEqual(len(refs), len(versions))
        for r in refs:
            a = r['address']
            self.assertEqual(versions[a], r['version'])
            self.assertTrue(r['schema_source'].startswith('https://'))
            groups = list(r)[3:-1]
            self.assertEqual(sum(int(r[g]) for g in groups), int(r['matches']))
            for g in groups:
                self.assertEqual(int(r[g]), counts[a,g])
        plan = dict(planned_values=dict(root_module=dict(resources=list(resources.values()))))
        self.assertEqual(len(audit(plan, versions, extended=True)['controls']),counts.total())
        self.assertFalse(audit(plan, {}, extended=True)['controls'])

    def test_proposals(self):
        for platform, switch in [('digitalocean','auto_scale'),('vultr','auto_scaler'),
                                 ('ovhcloud','autoscale')]:
            values = fragment(platform, minimum=1, maximum=4)['settings']
            self.assertEqual(values,{switch:True,'min_nodes':1,'max_nodes':4})
            with self.assertRaises(ValueError):
                fragment(platform, minimum=0, maximum=4, cold_start=True)
        for platform in ('runpod','scaleway'):
            with self.assertRaises(ValueError):
                fragment(platform, minimum=0, maximum=2)
            self.assertIn(0, fragment(platform, minimum=0, maximum=2, cold_start=True)['settings'].values())
        for platform in ('neon','clickhouse','fly','cherryservers'):
            with self.assertRaises(ValueError):
                fragment(platform)
            self.assertFalse(fragment(platform, cold_start=True, recoverable=True)['executed'])
        with self.assertRaises(ValueError):
            fragment('runpod', minimum=True, maximum=2)

    def test_charges(self):
        tiers = [dict(through=2,unit_usd=1),dict(through=None,unit_usd=.2)]
        self.assertEqual(item(quantity=301,included=100,block=100,tiers=tiers),Decimal('2.2'))
        self.assertEqual(item(quantity=2,included=3,unit_usd=1),0)
        self.assertEqual(item(quantity=.5,unit_usd=.1),Decimal('.05'))
        with self.assertRaises(ValueError):
            item(quantity=2,tiers=tiers[:1])
        with self.assertRaises(ValueError):
            item(quantity=2,unit_usd=1,block=0)
        cohort = dict(gb=10,days=4,minimum_days=30,usd_per_gb_day=.001,
                      retrieved_gb=5,retrieval_usd_per_gb=.01)
        self.assertEqual(storage(**cohort),Decimal('.35'))
        self.assertEqual(scenario(elapsed_seconds=10, allocations=[],charges={'tier':cohort})[0],
                         Decimal('.35'))
