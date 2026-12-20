"""Exercise every address and typed path with synthetic, deliberately non-deployable inputs."""
import csv
import json
import unittest
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from .rightsizing import capacity_cost, catalog, optimize, optimized_inputs, tariff_only
from .tariffs import compare, portfolio
from .workloads import GATES

ROOT = Path(__file__).parent


def example(name):
    return json.loads((ROOT / (name+'.json')).read_text())


def fixture(address, resource, target, kind):
    old, new = {'string': ('large', 'small'), 'number': (4, 2), 'bool': (False, True)}[kind]
    data = old
    slots = []
    for part in reversed(target.split('.')):
        if part == '[]':
            slots.insert(0, 0)
            data = [data]
        elif part == '{}':
            slots.insert(0, 'a/b~')
            data = {'a/b~':data}
        else:
            data = {part:data}

    def charge(rate):
        return dict(elapsed_seconds=10, allocations=[],
                    charges={'meter':dict(quantity=2,unit_usd=rate)})

    options = [dict(value=old, typical=charge(5), stress=charge(7)),
               dict(value=new, typical=charge(2), stress=charge(3))]
    policy = dict(budget_usd=20, switch_usd=1, recoverable=True, domain_verified=True,
                  billing_verified=True, service_levels_verified=True, terms_verified=True,
                  data_policy_verified=True, traffic_policy_verified=True)
    group = catalog()[address]['resources'][resource][target][1]
    if group.startswith('reviewed_'):
        policy[GATES[group[9:]]] = True
    return dict(address=address, version=catalog()[address]['version'], inputs=data,
                resource=resource, slots=slots, target=target, policy=policy,
                recipe=dict(model='metered',deadline_seconds=12,options=options))


def verify():
    with (ROOT/'references.csv').open() as f:
        versions = {r['address']:r['version'] for r in csv.DictReader(f)}
    if versions != {k:v['version'] for k,v in catalog().items()}:
        raise AssertionError('Address or version drift')
    for address, provider in catalog().items():
        offers = dict(example('offers'), address=address, version=provider['version'])
        if compare(**offers)['selected']['minimum_scenario_savings_usd'] != 50:
            raise AssertionError(address)
        offers['offers'][1]['upfront_usd'] = 100
        if compare(**offers)['selected'] is not None:
            raise AssertionError(address)
        changes = blocked = 0
        for resource, targets in provider['resources'].items():
            for path, (kind, group, _) in targets.items():
                job = fixture(address,resource,path,kind)
                if tariff_only(resource,path,group):
                    try:
                        optimize(**job)
                    except ValueError as exc:
                        if 'tariff comparison' not in str(exc):
                            raise
                        blocked += 1
                        continue
                    raise AssertionError((address,path))
                report = optimize(**job)
                if (report['selected']['minimum_scenario_savings_usd'] != 5
                        or report['patch'][1]['op'] != 'replace' or report['group'] != group):
                    raise AssertionError((address,path))
                if optimized_inputs(**job) == job['inputs']:
                    raise AssertionError('No change')
                job['policy']['billing_verified'] = False
                if optimize(**job)['patch']:
                    raise AssertionError('Unverified price accepted')
                changes += 1
        yield [address, provider['version'], 'pass', changes, blocked]


class Coverage(unittest.TestCase):
    def test_all(self):
        with (ROOT/'offline-coverage.csv').open() as f:
            expected = list(csv.reader(f))[1:]
        self.assertEqual([[str(v) for v in r] for r in verify()], expected)
        self.assertEqual(len(expected), 762)

    def test_worker_search(self):
        doc = example('workers')
        result = optimize(**doc)
        self.assertEqual(result['selected']['value'],1)
        self.assertEqual(result['selected']['stress_usd'],Decimal('12.2'))
        self.assertEqual(result['options'][0]['rejected'],['service_constraint'])
        self.assertEqual(optimized_inputs(**doc),{'workers_min':1,'workers_max':5})
        self.assertEqual(doc['inputs']['workers_min'],3)
        doc['policy']['budget_usd'] = 11
        self.assertFalse(optimize(**doc)['patch'])

    def test_lifetimes(self):
        cost, ok = capacity_cost(0,minimum=0,maximum=4,hourly=3600,seconds=10,
                                 minimum_bill=60,demand=[2,3,1,0,1], start_usd=1)
        self.assertEqual(cost,244)
        self.assertTrue(ok)

    def test_guardrails(self):
        job = example('workers')
        for change in [dict(version='old'),dict(target='not_a_field'),dict(inputs={}),
                       dict(address='other/other'),dict(slots=[0]),dict(inputs={'workers_min':True})]:
            with self.assertRaises(ValueError):
                optimize(**{**job,**change})
        for k in ('billing_verified','domain_verified','service_levels_verified'):
            cfg = deepcopy(job)
            cfg['policy'][k]='true'
            self.assertFalse(optimize(**cfg)['patch'])
        job['policy']['switch_usd'] = 8
        self.assertFalse(optimize(**job)['patch'])

    def test_idle(self):
        job = fixture('clickhouse/clickhouse','clickhouse_service','idle_timeout_minutes','number')
        job['inputs']['idle_timeout_minutes'] = 30
        trace = dict(hourly=1, intervals=[[0,60],[3600,3660]], max_resumes=2)
        job['recipe'] = dict(model='idle', seconds_per_unit=60, values=[5,15,30],
                             typical=trace, stress=trace)
        job['policy']['switch_usd'] = 0
        self.assertEqual(optimize(**job)['selected']['value'],5)

    def test_nested_retention(self):
        job = fixture('buddy/buddy','buddy_sandbox','snapshot_retention.keep_for_days','number')
        trace = dict(fixed_usd=1,usd_per_unit=2,min_required=2,max_allowed=4)
        job['recipe'] = dict(model='units', values=[1,2,3,4],typical=trace,stress=trace)
        self.assertEqual(optimized_inputs(**job)['snapshot_retention']['keep_for_days'],2)
        job['policy']['data_policy_verified'] = False
        self.assertFalse(optimize(**job)['patch'])

    def test_portfolio(self):
        jobs = {k:example('offers') for k in ('one','two','three')}
        # A single deal worth 75 uses all the budget. Two smaller ones save 100.
        jobs['one']['offers'][1].update(upfront_usd=40,fixed_usd=27.5)
        result = portfolio(contracts=jobs, upfront_budget_usd=40)
        self.assertEqual(result['switches'],{'two':'bundle','three':'bundle'})
        self.assertEqual(result['conservative_savings_usd'],100)
        self.assertEqual(result['incremental_upfront_usd'],40)
        self.assertEqual(portfolio(contracts=jobs,upfront_budget_usd=19)['switches'],{})

    def test_entire_portfolio(self):
        jobs = {a:dict(example('offers'),address=a,version=p['version'])
                for a,p in catalog().items()}
        result = portfolio(contracts=jobs, upfront_budget_usd=60)
        self.assertEqual(len(result['switches']),3)
        self.assertEqual(result['conservative_savings_usd'],150)

    def test_rates(self):
        doc = example('offers')
        for change in [dict(term_periods=3),dict(quote_verified=False),dict(equivalent_service=False),
                       dict(minimum_usd=100)]:
            variant = deepcopy(doc)
            variant['offers'][1].update(change)
            self.assertIsNone(compare(**variant)['selected'])
        doc['typical'][0]['missing_rate']=10
        with self.assertRaises(ValueError):
            compare(**doc)


if __name__ == '__main__':
    rows = list(verify())
    with (ROOT/'offline-coverage.csv').open('w',newline='') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['address','archive_version','synthetic_tariff_test','patch_paths_tested',
                         'excluded_paths_tested'])
        writer.writerows(rows)
    print(len(rows), 'tariff tests,', sum(bool(r[3]) for r in rows), 'addresses with patches,',
          sum(r[3] for r in rows), 'paths,',sum(r[4] for r in rows), 'excluded')
