import boto3
import pytest
import pandas as pd
import automl as a

@pytest.fixture
def sm():
    return boto3.client('sagemaker',region_name='us-east-1',aws_access_key_id='test',aws_secret_access_key='test')

@pytest.mark.parametrize('task', ['regression','binary','multiclass','image','text','llm'])
def test_request(sm, task):
    r=a.build_request(task,'qt-ml-test','s3://example/input','s3://example/output','arn:aws:iam::123456789012:role/Test')
    a.validate_request(sm,r)
    assert len(r['AutoMLProblemTypeConfig'])==1
    if task in a.TABULAR:
        assert r['AutoMLProblemTypeConfig']['TabularJobConfig']['CandidateGenerationConfig']['AlgorithmsConfig'][0]['AutoMLAlgorithms']==a.ENSEMBLE
    if task=='llm': assert 'AutoMLJobObjective' not in r

@pytest.mark.parametrize('mode',['AUTO','ENSEMBLING','HYPERPARAMETER_TUNING'])
def test_tabular_modes(sm, mode):
    r=a.build_request('binary','test','s3://bucket/train','s3://bucket/output','arn:aws:iam::123456789012:role/Test',mode=mode)
    a.validate_request(sm,r)
    cfg=r['AutoMLProblemTypeConfig']['TabularJobConfig']
    assert ('CandidateGenerationConfig' in cfg)==(mode!='AUTO')

def test_metrics():
    cs=[{'CandidateName':'best','CandidateProperties':{'CandidateMetrics':[{'MetricName':'Accuracy','Value':0.8,'Set':'Validation'}]},'FinalAutoMLJobObjectiveMetric':{'MetricName':'Accuracy','Value':0.8}}, {'CandidateName':'other'}]
    rows=a.metric_rows(cs,'best'); assert len(rows)==2 and all(r['is_best'] for r in rows) and rows[0]['dataset']=='Validation'

def test_csv(tmp_path):
    p=tmp_path/'data.csv'; p.write_text('feature,target\n1,yes\n2,no\n')
    assert len(a.validate_csv(p,'binary'))==2
    with pytest.raises(ValueError): a.validate_csv(p,'multiclass')
    with pytest.raises(ValueError): a.validate_csv(p,'binary',training=False,features=['feature'])

def test_llm_csv(tmp_path):
    p=tmp_path/'data.csv'; p.write_text('input,output\nquestion,answer\n')
    assert len(a.validate_csv(p,'llm'))==1
    p.write_text('prompt,completion\nquestion,answer\n')
    with pytest.raises(ValueError): a.validate_csv(p,'llm')

def test_paid_guard():
    with pytest.raises(RuntimeError): a.run(None,None,'regression','unused')

def test_containers():
    c={'Image':'test','ModelDataUrl':'s3://bucket/model.tar.gz'}
    assert a.select_containers({'InferenceContainerDefinitions':{'ml.g5.12xlarge':[c]}},'ml.g5.12xlarge','llm')==[c]
    with pytest.raises(ValueError): a.select_containers({'InferenceContainerDefinitions':{'ml.g5.12xlarge':[c]}},'ml.m5.large','llm')

from unittest.mock import Mock
import json, hashlib, zipfile

def fake_session(account='123456789012',region='us-east-1'):
    s=Mock(); s.region_name=region
    s.client.return_value.get_caller_identity.return_value={'Account':account,'Arn':f'arn:aws:iam::{account}:user/test'}
    return s

def test_run_identity_and_unique_names(tmp_path,monkeypatch):
    monkeypatch.setattr(a,'BASE',tmp_path)
    s=fake_session()
    state=a.generate_run_state(s,'123456789012','regression','train_only')
    a.assert_run_context(s,state)
    assert state['name']!=a.generate_run_state(s,'123456789012','binary','train_only')['name']
    assert state['bucket'].startswith('qt-automlv2-123456789012-')
    with pytest.raises(RuntimeError): a.assert_run_context(fake_session('000000000000'),state)
    with pytest.raises(ValueError): a.assert_run_context(s,{**state,'bucket':'existing-other-bucket'})
    with pytest.raises(RuntimeError): a.provision_run(s,state,allow_paid=False)

def test_tag_guard(tmp_path,monkeypatch):
    monkeypatch.setattr(a,'BASE',tmp_path)
    s=fake_session()
    state=a.generate_run_state(s,'123456789012','regression','endpoint')
    c=Mock()
    c.get_bucket_tagging.return_value={'TagSet':[{'Key':a.RUN_TAG_KEY,'Value':'different-run'}]}
    with pytest.raises(RuntimeError): a.check_bucket_owned(c,state)
    c.get_bucket_tagging.return_value={'TagSet':a.run_tags(state)}
    assert a.check_bucket_owned(c,state)

def test_untagged_serving_refused(tmp_path,monkeypatch):
    monkeypatch.setattr(a,'BASE',tmp_path)
    s=fake_session()
    state=a.generate_run_state(s,'123456789012','regression','endpoint')
    sm=Mock()
    sm.describe_endpoint.return_value={'EndpointArn':'arn:aws:sagemaker:us-east-1:123456789012:endpoint/example'}
    sm.list_tags.return_value={'Tags':[]}
    with pytest.raises(RuntimeError): a.owned_description(sm,state,sm.describe_endpoint,'EndpointName','EndpointArn')

def test_export_and_confirmation(tmp_path,monkeypatch):
    monkeypatch.setattr(a,'BASE',tmp_path)
    s=fake_session()
    state=a.generate_run_state(s,'123456789012','regression','train_only')
    state['archive_complete']=True
    for f in ('job.json','candidates.json','ml_metrics.csv','best_candidate_metrics.csv','ml_metrics.json','request.json'):
        (a.path_for(state['name'])/f).write_text('test')
    bundle=a.export_run_bundle(s,state)
    with zipfile.ZipFile(bundle) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('bundle_manifest.json'))
        assert manifest['complete']
        assert all(hashlib.sha256(z.read(f)).hexdigest()==h for f,h in manifest['files'].items())
    with pytest.raises(ValueError): a.teardown_run(s,state,'DELETE wrong',downloaded=True)
    with pytest.raises(ValueError): a.teardown_run(s,state,'DELETE '+state['name'],downloaded=False)
    bundle.write_bytes(b'corrupt')
    with pytest.raises(RuntimeError): a.teardown_run(s,state,'DELETE '+state['name'],downloaded=True)
