import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from spot.job import plan, compare, TASKS
from spot.train import fit

EXAMPLE=json.loads(Path(__file__).with_name('example.json').read_text())
EXAMPLE.pop('cost')


def request(task):
    cfg=dict(EXAMPLE,task=task)
    if task=='llm':
        cfg.update(base='s3://example-bucket/base/',instance='ml.g5.xlarge')
    return plan(**cfg)


class SpotTests(unittest.TestCase):
    def test_requests(self):
        for task in TASKS:
            req=request(task)
            self.assertTrue(req['EnableManagedSpotTraining'])
            self.assertEqual(json.loads(req['Environment']['SCOUT_CONFIG'])['task'],task)
            self.assertEqual(len(req['InputDataConfig']),1+(task=='llm'))
            self.assertTrue(req['CheckpointConfig']['S3Uri'].endswith('/checkpoints/'))

    def test_limits(self):
        for changes in [dict(wait=100),dict(task='llm'),dict(task='noop'),dict(image='latest'),
                        dict(output=EXAMPLE['train']),dict(quantiles=[.5,.1]),dict(runtime=-1)]:
            with self.assertRaises(ValueError):
                plan(**{**EXAMPLE,**changes})

    def test_replay(self):
        self.assertLess(compare(1,.8,1,.5)['savings_usd'],0)
        self.assertAlmostEqual(compare(1,.4,.5,.1,.02)['savings_usd'],.24)
        with self.assertRaises(ValueError):
            compare(1,float('nan'),1)

    def exercise(self,task):
        cfg=json.loads(request(task)['Environment']['SCOUT_CONFIG'])
        cfg.update(epochs=3,horizon=3,window=7)
        with tempfile.TemporaryDirectory() as tmp:
            roots=[Path(tmp)/x for x in ('baseline','resumed')]
            for i,root in enumerate(roots):
                folder=root/'input/data/train'
                folder.mkdir(parents=True)
                if task=='image':
                    for c in ('red','green'):
                        (folder/c).mkdir()
                        Image.new('RGB',(20,20),c).save(folder/c/'1.png')
                elif task=='forecast':
                    (folder/'train.csv').write_text('Item_Id,Date,Price\n'+''.join(
                        f'{item},2026-01-{j:02},{j*2}\n' for item in ('a','b') for j in range(1,30)))
                elif task=='text':
                    (folder/'train.csv').write_text('text,target\nvery good,yes\nvery bad,no\n')
                else:
                    n={'binary':2,'multiclass':3,'regression':50}[task]
                    (folder/'train.csv').write_text('x,target\n'+''.join(f'{j},{j%n}\n' for j in range(50)))
                if i:
                    fit(cfg,root,stop=1)
                    with self.assertRaises(ValueError):
                        fit(dict(cfg,epochs=4),root)
                fit(cfg,root)
            with np.load(roots[0]/'model/weights.npz') as a,np.load(roots[1]/'model/weights.npz') as b:
                for k in ('weight','bias'):
                    np.testing.assert_array_equal(a[k],b[k])
                self.assertGreater(np.linalg.norm(a['weight']),0)
            if task=='forecast':
                with (roots[1]/'model/predictions.csv').open() as f:
                    rows=list(csv.reader(f))[1:]
                self.assertEqual(len(rows),6)
                for row in rows:
                    self.assertTrue(np.all(np.diff(np.array(row[2:],float))>=0))

    def test_binary(self): self.exercise('binary')
    def test_multiclass(self): self.exercise('multiclass')
    def test_regression(self): self.exercise('regression')
    def test_text(self): self.exercise('text')
    def test_image(self): self.exercise('image')
    def test_forecast(self): self.exercise('forecast')


class SavingsTests(unittest.TestCase):
    def test_controls(self):
        from spot.savings import capacity, checkpoint_minutes, realized, rank
        for cloud in ('vertex','azureml','databricks','snowflake'):
            self.assertFalse(capacity(cloud,'example',recoverable=True)['executed'])
        with self.assertRaises(ValueError):
            capacity('vertex','example',recoverable=False)
        self.assertAlmostEqual(checkpoint_minutes(30,1),7.74596669)
        self.assertEqual(realized(dict(EnableManagedSpotTraining=True,TrainingJobStatus='Completed',
                         TrainingTimeInSeconds=100,BillableTimeInSeconds=40))['compute_discount_percent'],60)
        self.assertFalse(rank([dict(quality_passed=False)]))

    def test_local_llm_if_installed(self):
        try:
            import torch, peft
            from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast
            from tokenizers import Tokenizer, models, pre_tokenizers
        except ImportError as exc:
            self.skipTest(str(exc))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            base=root/'input/data/base'
            folder=root/'input/data/train'
            folder.mkdir(parents=True)
            (folder/'train.csv').write_text('input,output\nhello,world\n')
            tok=Tokenizer(models.WordLevel({'[UNK]':0,'hello':1,'world':2},unk_token='[UNK]'))
            tok.pre_tokenizer=pre_tokenizers.Whitespace()
            PreTrainedTokenizerFast(tokenizer_object=tok,unk_token='[UNK]').save_pretrained(base)
            GPT2LMHeadModel(GPT2Config(vocab_size=3,n_layer=1,n_head=1,n_embd=16,n_positions=32)).save_pretrained(base)
            cfg=json.loads(request('llm')['Environment']['SCOUT_CONFIG'])
            fit(cfg,root)
            fit(cfg,root)
            self.assertTrue((root/'model/adapter_model.safetensors').exists())
