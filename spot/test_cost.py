import csv
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import numpy as np

from . import train
from .audit import audit
from .job import TASKS, plan
from .kube import POOLS, render
from .optimize import PLATFORMS, evaluate, idle_policy, session
from .savings import capacity

ROOT = Path(__file__).parent


def example(name):
    return json.loads((ROOT / (name+'.json')).read_text())


class CostTests(unittest.TestCase):
    def test_budget_before_submission(self):
        from .job import main
        with patch('sys.argv', ['job', str(ROOT/'example.json'), '--budget-usd', '.41', '--allow-paid']), \
                patch('sys.stdout'), patch('sys.stderr'), self.assertRaises(SystemExit) as caught:
            main()
        self.assertEqual(caught.exception.code, 2)
        with patch('sys.argv', ['job', str(ROOT/'example.json'), '--budget-usd', '.42']), patch('sys.stdout'):
            main()

    def test_catalog(self):
        self.assertEqual(len(PLATFORMS), 95)
        for provider in PLATFORMS:
            doc = example('prices')
            doc['options'][1]['provider'] = provider
            result = evaluate(**doc)
            self.assertEqual(result['switch_to'], 'spot-a')
            self.assertEqual(result['ranking'][0]['stress_usd'], Decimal('.54'))
            self.assertEqual(result['ranking'][-1]['rejected'], ['deadline'])

    def test_gates(self):
        for field, value in [('quality_passed','false'), ('recoverable',False),
                             ('available',0), ('region_allowed',None)]:
            doc = example('prices')
            doc['options'][1][field] = value
            self.assertIsNone(evaluate(**doc)['switch_to'])
        doc = example('prices')
        doc['budget_usd'] = .53
        self.assertIsNone(evaluate(**doc)['switch_to'])
        doc['options'][1]['stress']['elapsed_seconds'] = 1
        with self.assertRaises(ValueError):
            evaluate(**doc)

    def test_billing(self):
        self.assertEqual(session(hourly=3600, seconds=2, minimum=60), 60)
        self.assertEqual(session(hourly=3600, seconds=61, quantum=60, units=2), 240)
        for bad in [-1, True, float('nan'), float('inf')]:
            with self.assertRaises(ValueError):
                session(hourly=bad, seconds=1)

    def test_idle(self):
        ranges = [(0,10),(5,15),(35,45)]
        self.assertEqual(idle_policy(ranges, [10,30], hourly=3600)[0]['usd'], 75)
        self.assertEqual(idle_policy(ranges, [10,30], hourly=3600, minimum=0)[0]['usd'], 45)
        self.assertFalse(idle_policy(ranges, [10], hourly=1, max_resumes=0))

    def test_audit_entire_archive(self):
        versions, resources = {}, {}
        with (ROOT/'controls.csv').open() as f:
            controls = list(csv.DictReader(f))
        for row in controls:
            addr, kind = row['address'], row['resource']
            versions[addr] = row['archive_version']
            resources[addr,kind] = dict(mode='managed', type=kind,
                provider_name='registry.terraform.io/'+addr, values={})
        self.assertEqual(len(versions),480)
        doc = dict(planned_values=dict(root_module=dict(child_modules=[
            dict(resources=list(resources.values()))])))
        self.assertEqual(len(audit(doc, versions)['controls']),len(controls))
        self.assertFalse(audit(doc, {})['controls'])

    def test_private_plan(self):
        resource = dict(mode='managed',type='aws_autoscaling_group',
                        provider_name='registry.terraform.io/hashicorp/aws',
                        values={'mixed_instances_policy':[{'instances_distribution':[
                            {'spot_max_price':'private-value'}]}]})
        result = audit(dict(planned_values=dict(root_module=dict(resources=[resource]))),
                       {'hashicorp/aws':'6.75.0'})
        self.assertNotIn('private-value',json.dumps(result))
        self.assertIn('present',[r['state'] for r in result['controls']])

    def test_fragments(self):
        for provider in ('ec2 aws-batch gce gcp-batch azure-vm azure-batch oci ibm '
                         'nebius huawei alibaba tencent volcengine yandex vertex azureml databricks').split():
            with self.assertRaises(ValueError):
                capacity(provider, 'size', recoverable=False)
            self.assertFalse(capacity(provider, 'size', recoverable=True)['executed'])
        for flag, expected in [(True,'SPOT_WITH_FALLBACK'), (False,'SPOT')]:
            frag = capacity('databricks', 'size', recoverable=True, fallback=flag)['fragment']
            self.assertEqual(frag['aws_attributes']['availability'],expected)

    def test_jobs(self):
        for pool, (key,value) in POOLS.items():
            for task in TASKS:
                cfg = example('kube')
                cfg.update(pool=pool,training=dict(task=task, checkpoint_steps=2),gpus=int(task=='llm'))
                spec = render(**cfg)['spec']
                pod = spec['template']['spec']
                self.assertEqual(pod['nodeSelector'],{key:value})
                self.assertEqual(spec['backoffLimit'],1)
                self.assertTrue(pod['volumes'][1]['persistentVolumeClaim']['readOnly'])
                env = json.loads(pod['containers'][0]['env'][0]['value'])
                self.assertEqual(env['task'],task)
                self.assertEqual(env['checkpoint_steps'],2)

    def test_invalid_jobs(self):
        for changes in [dict(pool='unknown'),dict(image='latest'),dict(retries=True),
                        dict(gpus=1),dict(output_claim='scout-input'),dict(deadline_seconds=0),
                        dict(training=dict(task='forecast',checkpoint_steps=0))]:
            with self.assertRaises(ValueError):
                render(**{**example('kube'),**changes})

    def test_mid_epoch_restart(self):
        request = example('example')
        request.pop('cost')
        request.update(task='regression',checkpoint_steps=1,epochs=2)
        cfg = json.loads(plan(**request)['Environment']['SCOUT_CONFIG'])
        with tempfile.TemporaryDirectory() as d:
            a,b = Path(d)/'clean',Path(d)/'resumed'
            for root in (a,b):
                folder = root/'input/data/train'
                folder.mkdir(parents=True)
                (folder/'train.csv').write_text('x,target\n'+''.join(f'{i},{2*i}\n' for i in range(97)))
            train.fit(cfg,a)
            save = train.atomic
            def interrupt(path, writer):
                save(path,writer)
                raise InterruptedError
            with patch.object(train,'atomic',side_effect=interrupt), self.assertRaises(InterruptedError):
                train.fit(cfg,b)
            with np.load(b/'checkpoints/state.npz') as state:
                self.assertEqual(state['offset'],32)
            train.fit(cfg,b)
            with np.load(a/'model/weights.npz') as clean, np.load(b/'model/weights.npz') as resumed:
                for key in clean.files:
                    np.testing.assert_array_equal(clean[key],resumed[key])
