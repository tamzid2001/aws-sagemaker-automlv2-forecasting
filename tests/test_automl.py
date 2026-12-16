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
