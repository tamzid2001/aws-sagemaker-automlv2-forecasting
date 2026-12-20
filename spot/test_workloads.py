"""Regression coverage for the original 102 price-only addresses."""
import csv
import unittest
from decimal import Decimal

from .rightsizing import catalog, optimize, optimized_inputs, tariff_only, workload_model
from .test_rightsizing import ROOT, example, fixture
from .workloads import GATES, burst, cache_entries, cache_trace, energy, lifetime


class Reassessment(unittest.TestCase):
    def test_all_versions_and_evidence_gates(self):
        with (ROOT/'reassessment.csv').open() as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(set(r['address'] for r in rows)),102)
        self.assertEqual(len(rows),102)
        enabled = 0
        for row in rows:
            address = row['address']
            with self.subTest(address=address):
                entry = catalog()[address]
                self.assertEqual(entry['version'],row['version'])
                valid = [(r,t,spec) for r, targets in entry['resources'].items()
                         for t,spec in targets.items() if not tariff_only(r,t,spec[1])]
                if not row['resource']:
                    self.assertFalse(valid)
                    continue
                enabled += 1
                self.assertEqual(len(valid), 1)
                r,t,spec = valid[0]
                kind, group, field = spec
                self.assertEqual((r,field,group),(row['resource'],row['field'],'reviewed_'+row['model']))
                self.assertEqual(row['optimizer'],workload_model(r,spec) or 'metered')
                self.assertEqual(row['required_check'],GATES[group[9:]])
                self.assertTrue(row['context_url'].startswith('https://'))
                job = fixture(address,r,t,kind)
                job['inputs']['irrelevant'] = 'private-placeholder'
                self.assertNotIn('private-placeholder', str(optimize(**job)))
                self.assertEqual(optimized_inputs(**job)['irrelevant'], 'private-placeholder')
                check = GATES[row['model']]
                job['policy'].pop(check)
                self.assertFalse(optimize(**job)['patch'])
                job['policy'][check] = 'true'
                self.assertFalse(optimize(**job)['patch'])
                job['policy'][check] = True
                job['policy']['switch_usd'] = 100
                self.assertFalse(optimize(**job)['patch'])
                job['version'] += '.wrong'
                with self.assertRaises(ValueError):
                    optimize(**job)
        self.assertEqual(enabled,89)

    def test_batch(self):
        job = example('sync')
        result = optimize(**job)
        self.assertEqual(result['selected']['value'],500)
        self.assertEqual(result['selected']['minimum_scenario_savings_usd'], Decimal('0.27'))
        self.assertIn('service_constraint',result['options'][-1]['rejected'])
        job['recipe']['values'][0]=0
        with self.assertRaises(ValueError):
            optimize(**job)

    def test_sms(self):
        job = example('sms')
        self.assertEqual(optimize(**job)['selected']['minimum_scenario_savings_usd'],9)
        for case in ('typical','stress'):
            job['recipe'][case]['routes'][0]['smart_segments']=2
        self.assertFalse(optimize(**job)['patch'])
        job['recipe']['model']='batches'
        with self.assertRaises(ValueError):
            optimize(**job)

    def test_resolver_expiry_and_units(self):
        trace = dict(traces=[[0,59,60,70],[25]],max_age_seconds=90,seconds_per_unit=60,
                     miss_usd=1,hit_usd=0,fixed_usd=0)
        self.assertEqual(cache_trace(1,**trace),(3,True))
        self.assertEqual(cache_trace(2,**trace),(2,False))
        job = fixture('datadrivers/nexus','nexus_repository_maven_proxy','negative_cache.[].ttl','number')
        job['inputs']['negative_cache'][0]['ttl']=0
        job['recipe']=dict(model='cache_trace',values=[0,1,2],typical=trace,stress=trace)
        self.assertEqual(optimize(**job)['selected']['value'],1)
        trace['traces']=[[2,1]]
        with self.assertRaises(ValueError):
            optimize(**job)

    def test_cache_memory(self):
        row = dict(reuse_distances=[None,0,1,2],bytes_per_entry=50,max_bytes=100,
                   miss_usd=1,usd_per_byte=.01,fixed_usd=0)
        self.assertEqual(cache_entries(2,**row),(3,True))
        self.assertFalse(cache_entries(3,**row)[1])
        spec = catalog()['vmware/nsxt']['resources']['nsxt_policy_gateway_dns_forwarder']['cache_size']
        self.assertIsNone(workload_model('nsxt_policy_gateway_dns_forwarder',spec))

    def test_environment_expiry(self):
        trace = dict(lifetimes=[dict(value='1-h',seconds=3600),dict(value='2-h',seconds=7200)],
                     runs=[dict(manual_end_seconds=5400,required_seconds=4000)],hourly=2,fixed_usd=1)
        self.assertEqual(lifetime('1-h',**trace),(3,False))
        self.assertEqual(lifetime('2-h',**trace),(4,True))

    def test_power(self):
        case = dict(profiles={'normal':20,'efficient':15},devices=100,hours=10,
                    usd_per_kwh=.2,fixed_usd=0)
        self.assertEqual(energy('efficient',**case),(3,True))
        job = fixture('ciscodevnet/catalystcenter','catalystcenter_ap_profile',
                      'calendar_power_profiles.[].power_profile_name','string')
        job['inputs']['calendar_power_profiles'][0]['power_profile_name']='normal'
        job['recipe']=dict(model='energy',values=['normal','efficient'],typical=case,stress=case)
        job['policy']['switch_usd']=0
        self.assertEqual(optimize(**job)['selected']['value'],'efficient')

    def test_peak(self):
        trace = dict(profiles={'100':dict(aggregate_mbps=[10]*18+[20,30],latency_ms=10)},
                     interval_seconds=60,required_mbit=13800,max_latency_ms=20,committed_mbps=10,
                     usd_per_mbps=5,fixed_usd=100)
        self.assertEqual(burst(100,**trace),(150,True))
        trace['required_mbit']+=1
        self.assertFalse(burst(100,**trace)[1])
