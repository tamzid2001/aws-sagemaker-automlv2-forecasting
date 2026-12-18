"""AutoML V2 supervised-learning workflows. No cloud mutations on import."""
import csv, io, json, os, re, time, uuid, hashlib, zipfile, pathlib
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from botocore.validate import validate_parameters
import pandas as pd
import numpy as np

TABULAR = {'regression': ('Regression','MSE'), 'binary': ('BinaryClassification','F1'), 'multiclass': ('MulticlassClassification','Accuracy')}
ENSEMBLE = ['catboost','extra-trees','fastai','lightgbm','linear-learner','nn-torch','randomforest','xgboost']
HPO = ['linear-learner','mlp','xgboost']
TERMINAL = {'Completed','Failed','Stopped'}
ROOT = 'quantura-automlv2-supervised'
BASE = Path(os.environ.get('AUTOML_RUNS','automlv2_runs'))

def secret(name):
    if os.environ.get(name): return os.environ[name]
    try:
        from google.colab import userdata
        return userdata.get(name)
    except Exception: return None

REGION = 'us-east-1'
LAST_RUN_STATE = None

def log(message, level='INFO'):
    print(f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] [{level}] {message}", flush=True)

def connect(region=REGION, use_temporary=False):
    # Region is configuration, not a secret. Explicitly supplied keys or SDK default chain.
    kw = {'region_name': region}
    key, value = (secret(x) for x in ('AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY'))
    if bool(key) != bool(value): raise ValueError('Both AWS key fields are required')
    if key:
        kw.update(aws_access_key_id=key,aws_secret_access_key=value)
        if use_temporary:
            token=secret('AWS_SESSION_TOKEN')
            if not token: raise ValueError('Temporary credentials require AWS_SESSION_TOKEN')
            kw['aws_session_token']=token
    elif use_temporary: raise ValueError('Explicit temporary keys are required')
    s = boto3.Session(**kw)
    identity=s.client('sts').get_caller_identity()
    log(f"STS identity verified | region={s.region_name} | account={identity['Account']}")
    return s, identity['Account']

def inspect(s):
    log('Read-only SageMaker inventory and applied quota inspection'); sm=s.client('sagemaker'); result={}
    for method in ('list_auto_ml_jobs','list_training_jobs','list_endpoints','list_transform_jobs'):
        try: result[method]=getattr(sm,method)(MaxResults=20)
        except ClientError as e: result[method]={'error':e.response['Error']['Code']}
    try: result['quotas']=[{k:q[k] for k in ('QuotaName','QuotaCode','Value','Adjustable')} for p in s.client('service-quotas').get_paginator('list_service_quotas').paginate(ServiceCode='sagemaker') for q in p['Quotas']]
    except ClientError as e: result['quotas']={'error':e.response['Error']['Code']}
    log(f'Quota rows: {len(result.get("quotas",[]))}; inspect exact instance and operation before paid execution')
    return result

def validate_csv(path,task,target='target',content='text',training=True,features=None):
    with open(path,encoding='utf-8-sig',newline='') as f: header=next(csv.reader(f))
    if len(header)!=len(set(header)) or any(not c.strip() for c in header): raise ValueError('Duplicate or blank columns')
    df=pd.read_csv(path,keep_default_na=False,dtype=str)
    if df.empty: raise ValueError('Empty dataset')
    if task in TABULAR:
        if training:
            if target not in df or len(df.columns)<2: raise ValueError('Target and features required')
            if (df[target].str.strip()=='').any(): raise ValueError('Missing target')
            if task=='regression':
                if not np.isfinite(pd.to_numeric(df[target],errors='raise')).all(): raise ValueError('Nonfinite target')
            else:
                n=df[target].nunique()
                if (task=='binary' and n!=2) or (task=='multiclass' and n<3): raise ValueError('Wrong number of target classes')
        elif list(df.columns)!=features: raise ValueError('Inference columns must match training feature order exactly, without target')
    elif task=='text':
        required={content,target} if training else {content}
        if set(df.columns)!=required or any((df[c].str.strip()=='').any() for c in required): raise ValueError('Text CSV requires exact nonempty content/label columns (content only for inference)')
        if training and df[target].nunique()<2: raise ValueError('At least two labels required')
    elif task=='llm':
        if list(df.columns)!=['input','output'] or (df.apply(lambda c:c.str.strip()=='')).any().any(): raise ValueError('LLM CSV must have exactly input,output strings')
    return df

def build_request(task,name,train_uri,out_uri,role,target='target',content='text',mode='ENSEMBLING',validation_uri=None,validation_fraction=.2,max_seconds=86400,max_candidates=10,base_model='Falcon7BInstruct',accept_eula=False):
    if not re.fullmatch(r'[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,30}[a-zA-Z0-9])?',name): raise ValueError('Invalid AutoML job name')
    if not 0<validation_fraction<1: raise ValueError('Validation fraction must be between 0 and 1')
    if max_seconds<=0: raise ValueError('Positive time budget required')
    ct='image/*' if task=='image' else 'text/csv;header=present'
    def channel(typ,uri):
        if not uri.startswith('s3://'): raise ValueError('S3 URI required')
        return dict(ChannelType=typ,ContentType=ct,DataSource={'S3DataSource':{'S3DataType':'AugmentedManifestFile' if task=='image' else 'S3Prefix','S3Uri':uri}})
    channels=[channel('training',train_uri)]
    if validation_uri:
        if validation_uri==train_uri: raise ValueError('Training and validation must be distinct')
        channels.append(channel('validation',validation_uri))
    crit={'MaxAutoMLJobRuntimeInSeconds':max_seconds}
    req=dict(AutoMLJobName=name,AutoMLJobInputDataConfig=channels,OutputDataConfig={'S3OutputPath':out_uri},RoleArn=role,Tags=[{'Key':'Project','Value':'QuanturaAutoMLV2'}])
    if not validation_uri: req['DataSplitConfig']={'ValidationFraction':validation_fraction}
    if task in TABULAR:
        typ,obj=TABULAR[task]; cfg={'TargetAttributeName':target,'ProblemType':typ,'Mode':mode,'CompletionCriteria':crit}
        if mode in ('ENSEMBLING','HYPERPARAMETER_TUNING'):
            cfg['CandidateGenerationConfig']={'AlgorithmsConfig':[{'AutoMLAlgorithms':ENSEMBLE.copy() if mode=='ENSEMBLING' else HPO.copy()}]}
        elif mode!='AUTO': raise ValueError('Unsupported tabular mode')
        if not 1<=max_candidates<=750: raise ValueError('Invalid candidate count')
        # Candidate limit applies to HPO; omit in ensembling/AUTO.
        if mode=='HYPERPARAMETER_TUNING': crit['MaxCandidates']=max_candidates
        req['AutoMLJobObjective']={'MetricName':obj}; family='TabularJobConfig'
    elif task=='text':
        family='TextClassificationJobConfig'; cfg={'ContentColumn':content,'TargetLabelColumn':target,'CompletionCriteria':{**crit,'MaxCandidates':1}}; req['AutoMLJobObjective']={'MetricName':'Accuracy'}
    elif task=='image':
        family='ImageClassificationJobConfig'; cfg={'CompletionCriteria':{**crit,'MaxCandidates':1}}; req['AutoMLJobObjective']={'MetricName':'Accuracy'}
    elif task=='llm':
        family='TextGenerationJobConfig'; cfg={'BaseModelName':base_model,'CompletionCriteria':{**crit,'MaxCandidates':1}}
        if accept_eula: cfg['ModelAccessConfig']={'AcceptEula':True}
    else: raise ValueError('Unknown task')
    req['AutoMLProblemTypeConfig']={family:cfg}
    return req

def validate_request(sm,req): validate_parameters(req,sm.meta.service_model.operation_model('CreateAutoMLJobV2').input_shape)

def metric_rows(candidates,best):
    rows=[]
    for c in candidates:
        name=c.get('CandidateName',''); p=c.get('CandidateProperties') or {}
        for m in p.get('CandidateMetrics') or []:
            rows.append(dict(candidate=name,is_best=name==best,source='candidate_metric',metric=m.get('MetricName'),standard_metric=m.get('StandardMetricName'),value=m.get('Value'),dataset=m.get('Set')))
        m=c.get('FinalAutoMLJobObjectiveMetric')
        if m: rows.append(dict(candidate=name,is_best=name==best,source='objective',metric=m.get('MetricName'),standard_metric=m.get('StandardMetricName'),value=m.get('Value'),dataset=None))
    return rows

def s3split(uri):
    if not uri.startswith('s3://') or '/' not in uri[5:]: raise ValueError('Invalid S3 URI')
    return tuple(uri[5:].split('/',1))

def upload_images(s3,bucket,prefix,folder):
    from PIL import Image
    root=Path(folder); classes=sorted(p for p in root.iterdir() if p.is_dir()); records=[]
    if len(classes)<2: raise ValueError('Need class folders')
    for i,cl in enumerate(classes):
        count=0
        for p in sorted(cl.iterdir()):
            if not p.is_file() or p.suffix.lower() not in ('.jpg','.jpeg','.png'): continue
            with Image.open(p) as im: im.verify()
            key=f'{prefix}images/{i}/{uuid.uuid4().hex}{p.suffix.lower()}'
            s3.upload_file(str(p),bucket,key)
            records.append({'source-ref':f's3://{bucket}/{key}','label':i,'label-metadata':{'class-name':cl.name,'type':'groundtruth/image-classification','human-annotated':'yes','confidence':1}}); count+=1
        if not count: raise ValueError('Empty image class folder')
    key=prefix+'dataset.manifest'; s3.put_object(Bucket=bucket,Key=key,Body=('\n'.join(json.dumps(r) for r in records)+'\n').encode())
    return f's3://{bucket}/{key}'

def wait(fn,key,success,fail,seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        v=fn(); st=v[key]; log(f'{key}: {st} | {v.get("AutoMLJobSecondaryStatus","")}')
        if st in success: return v
        if st in fail: raise RuntimeError(f'{st}: {v.get("FailureReason","")}')
        time.sleep(30)
    raise TimeoutError('Operation not confirmed complete')

def path_for(name):
    if not re.fullmatch(r'qt-ml-[a-f0-9]{20}',name): raise ValueError('Invalid run ID')
    p=BASE/name; p.mkdir(parents=True,exist_ok=True); return p

def persist_state(state):
    p=path_for(state['name'])/'state.json'
    temp=p.with_suffix('.tmp')
    temp.write_text(json.dumps(state,default=str,indent=2))
    temp.replace(p)

def journal(s,state):
    persist_state(state)
    if state.get('bucket_tagged') and not state.get('bucket_deleted'):
        check_bucket_owned(s.client('s3'),state)
        s.client('s3').upload_file(str(path_for(state['name'])/'state.json'),state['bucket'],state['archive']+'state.json')

def save(s,state,filename,value,raw=False):
    if Path(filename).name!=filename or filename in ('.','..'): raise ValueError('Invalid output name')
    p=path_for(state['name'])/filename
    if raw: p.write_bytes(value)
    else: p.write_text(json.dumps(value,default=str,indent=2))
    check_bucket_owned(s.client('s3'),state)
    s.client('s3').upload_file(str(p),state['bucket'],state['archive']+filename)
    log(f'Saved {filename} ({p.stat().st_size:,} bytes)')
    return p

def load(s,account,bucket,name):
    # Use a retained local state first, or the exact tagged dedicated S3 journal.
    p=path_for(name)/'state.json'
    if p.is_file(): state=json.loads(p.read_text())
    else:
        expected=f"qt-automlv2-{account}-{name[6:]}"
        if bucket!=expected: raise ValueError('Unexpected dedicated bucket')
        provisional={'name':name,'account':account,'bucket':bucket}
        check_bucket_owned(s.client('s3'),provisional)
        uri=f'{ROOT}/archive/{name}/state.json'
        state=json.loads(s.client('s3').get_object(Bucket=bucket,Key=uri,ExpectedBucketOwner=account)['Body'].read())
    if (state['name'],state['account'],state['region'],state['bucket'],state['archive'])!=(name,account,s.region_name,bucket,f'{ROOT}/archive/{name}/'):
        raise ValueError('Recovery mismatch')
    assert_run_context(s,state)
    persist_state(state)
    return state

def fetch(s,state):
    assert_run_context(s,state)
    p=path_for(state['name']); s3=s.client('s3')
    check_bucket_owned(s3,state)
    for page in s3.get_paginator('list_objects_v2').paginate(Bucket=state['bucket'],Prefix=state['archive'],ExpectedBucketOwner=state['account']):
        for obj in page.get('Contents',[]):
            rel=obj['Key'][len(state['archive']):]
            # Keep newer local state; do not replace it with an older journal.
            if rel and rel not in ('.','..','state.json') and '/' not in rel and chr(92) not in rel:
                s3.download_file(state['bucket'],obj['Key'],str(p/rel),ExtraArgs={'ExpectedBucketOwner':state['account']})
    persist_state(state)
    log(f'Archive retrieved: {p}')
    return p

# Run-scoped, fail-closed infrastructure. Never adopt an existing bucket or role.
RUN_TAG_KEY = 'QuanturaAutoMLRun'
PROJECT_TAG='QuanturaAutoMLV2'

def run_tags(state):
    return [{'Key':'Project','Value':PROJECT_TAG},{'Key':RUN_TAG_KEY,'Value':state['name']}]

def assert_run_context(session,state):
    who=session.client('sts').get_caller_identity()
    if who['Account']!=state['account'] or session.region_name!=state['region']:
        raise RuntimeError('Refusing operation: AWS account or region differs from recorded run')
    name=state['name']
    if not re.fullmatch(r'qt-ml-[0-9a-f]{20}',name):
        raise ValueError('Invalid generated run name')
    if state['bucket']!=f"qt-automlv2-{state['account']}-{name[6:]}" or state['role_name']!=name+'-exec':
        raise ValueError('Unexpected resource name; refusing operation')
    if state.get('ownership_schema')!=1:
        raise ValueError('Not a dedicated-resource run; refusing automatic teardown')
    return who

def generate_run_state(s,account,task,mode):
    who=s.client('sts').get_caller_identity()
    if who['Account']!=account: raise RuntimeError('Authenticated account mismatch')
    token=uuid.uuid4().hex[:20]; name='qt-ml-'+token
    state={'name':name,'bucket':f"qt-automlv2-{account}-{token}",'role_name':name+'-exec',
           'account':account,'region':s.region_name,'partition':who['Arn'].split(':')[1],
           'ownership_schema':1,'archive':f'{ROOT}/archive/{name}/','task':task,'mode':mode,
           'archive_complete':False,'phase':'planned'}
    persist_state(state)
    log(f"Recovery: run={name} | bucket={state['bucket']} | role={state['role_name']} | region={s.region_name}")
    return state

def error_code(exc):
    return str(exc.response.get('Error',{}).get('Code','')) if isinstance(exc,ClientError) else type(exc).__name__

def missing_resource(exc):
    code=error_code(exc); msg=str(exc.response.get('Error',{}).get('Message','')).lower() if isinstance(exc,ClientError) else ''
    return code in ('404','NoSuchBucket','NoSuchEntity','ResourceNotFound','ResourceNotFoundException','NotFound') or (code=='ValidationException' and any(x in msg for x in ('could not find','does not exist','not found')))

def tag_matches(tags,state):
    return {t['Key']:t['Value'] for t in tags}.get(RUN_TAG_KEY)==state['name']

def check_bucket_owned(s3,state):
    b=state['bucket']; owner=state['account']
    s3.head_bucket(Bucket=b,ExpectedBucketOwner=owner)
    tags=s3.get_bucket_tagging(Bucket=b,ExpectedBucketOwner=owner)['TagSet']
    if not tag_matches(tags,state):
        raise RuntimeError('Refusing bucket operation: run ownership tag missing or incorrect')
    return True

def provision_run(session,state,allow_paid=False):
    if not allow_paid: raise RuntimeError('Paid resource creation disabled')
    assert_run_context(session,state)
    s3=session.client('s3'); iam=session.client('iam'); b=state['bucket']; role_name=state['role_name']
    owner=state['account']; tags=run_tags(state)
    # us-east-1 CreateBucket is not safe to use as an existence test.
    try: s3.head_bucket(Bucket=b,ExpectedBucketOwner=owner)
    except ClientError as e:
        if not missing_resource(e): raise
    else: raise RuntimeError('Generated bucket already exists; refusing to adopt it')
    try: iam.get_role(RoleName=role_name)
    except ClientError as e:
        if error_code(e)!='NoSuchEntity': raise
    else: raise RuntimeError('Generated IAM role already exists; refusing to adopt it')
    log(f'Creating dedicated private S3 bucket {b}')
    args={'Bucket':b,'ObjectOwnership':'BucketOwnerEnforced'}
    if state['region']!='us-east-1': args['CreateBucketConfiguration']={'LocationConstraint':state['region']}
    s3.create_bucket(**args)
    state['bucket_created']=True; persist_state(state)
    s3.put_bucket_tagging(Bucket=b,ExpectedBucketOwner=owner,Tagging={'TagSet':tags})
    s3.put_public_access_block(Bucket=b,ExpectedBucketOwner=owner,PublicAccessBlockConfiguration=
        dict(BlockPublicAcls=True,IgnorePublicAcls=True,BlockPublicPolicy=True,RestrictPublicBuckets=True))
    s3.put_bucket_encryption(Bucket=b,ExpectedBucketOwner=owner,ServerSideEncryptionConfiguration=
        {'Rules':[{'ApplyServerSideEncryptionByDefault':{'SSEAlgorithm':'AES256'}}]})
    check_bucket_owned(s3,state)
    state['bucket_tagged']=True; persist_state(state)
    log('S3 bucket ownership, public-access blocking and SSE-S3 encryption configured')
    # AWS-documented SageMaker execution policy, not AdministratorAccess.
    trust={'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':'sagemaker.amazonaws.com'},
           'Action':'sts:AssumeRole','Condition':{'StringEquals':{'aws:SourceAccount':owner},
            'ArnLike':{'aws:SourceArn':f"arn:{state['partition']}:sagemaker:{state['region']}:{owner}:*"}}}]}
    log(f'Creating dedicated SageMaker service role {role_name}')
    role=iam.create_role(RoleName=role_name,AssumeRolePolicyDocument=json.dumps(trust),
        Description='Temporary dedicated Quantura AutoML V2 execution role',Tags=tags)['Role']
    state['role_arn']=role['Arn']; state['role_created']=True; journal(session,state)
    managed=f"arn:{state['partition']}:iam::aws:policy/AmazonSageMakerFullAccess"
    state['managed_policy_arn']=managed; persist_state(state)
    iam.attach_role_policy(RoleName=role_name,PolicyArn=managed)
    bucket_arn=f"arn:{state['partition']}:s3:::{b}"
    scoped={'Version':'2012-10-17','Statement':[
        {'Effect':'Allow','Action':['s3:GetBucketLocation','s3:ListBucket','s3:GetBucketAcl','s3:ListBucketMultipartUploads'],'Resource':bucket_arn},
        {'Effect':'Allow','Action':['s3:GetObject','s3:PutObject','s3:DeleteObject','s3:AbortMultipartUpload','s3:ListMultipartUploadParts'],'Resource':bucket_arn+'/*'}]}
    iam.put_role_policy(RoleName=role_name,PolicyName='QuanturaRunBucket',PolicyDocument=json.dumps(scoped))
    iam.get_waiter('role_exists').wait(RoleName=role_name,WaiterConfig={'Delay':5,'MaxAttempts':24})
    state['phase']='provisioned'; journal(session,state)
    log(f"Generated SageMaker role ARN: {state['role_arn']} | IAM propagation may require additional time")
    return state['role_arn']

def submit_automl(session,state,req):
    sm=session.client('sagemaker', config=Config(retries={'total_max_attempts':1}))
    # Retry only a definitive IAM propagation rejection, not a network/ambiguous failure.
    for attempt in range(1,7):
        try:
            result=sm.create_auto_ml_job_v2(**req)
            state['automl_arn']=result['AutoMLJobArn']; persist_state(state)
            return result
        except ClientError as e:
            msg=e.response.get('Error',{}).get('Message','').lower()
            if error_code(e)!='ValidationException' or 'role' not in msg or not any(x in msg for x in ('assume','trust','propagat')) or attempt==6:
                raise
            delay=min(60,10*attempt)
            log(f'Execution role not yet assumable; retry {attempt}/6 after {delay}s','WARN')
            time.sleep(delay)

def owned_description(sm,state,describe,arg,arnkey):
    try: desc=describe(**{arg:state['name']})
    except ClientError as e:
        if missing_resource(e): return None
        raise
    arn=desc[arnkey]; tags=[]; token=None
    while True:
        kw={'ResourceArn':arn}
        if token: kw['NextToken']=token
        page=sm.list_tags(**kw); tags.extend(page.get('Tags',[])); token=page.get('NextToken')
        if not token: break
    if not tag_matches(tags,state):
        raise RuntimeError(f'Refusing {arg} operation: resource is not tagged to this run')
    return desc

def cleanup_serving(session,state):
    assert_run_context(session,state)
    sm=session.client('sagemaker'); name=state['name']; failures=[]
    log(f'Checking exact run-owned serving resources: {name}')
    for describe,delete,arg,arnkey,waiter in [
        (sm.describe_endpoint,sm.delete_endpoint,'EndpointName','EndpointArn','endpoint_deleted'),
        (sm.describe_endpoint_config,sm.delete_endpoint_config,'EndpointConfigName','EndpointConfigArn',None),
        (sm.describe_model,sm.delete_model,'ModelName','ModelArn',None)]:
        try:
            desc=owned_description(sm,state,describe,arg,arnkey)
            if desc is None: continue
            if not (arg=='EndpointName' and desc.get('EndpointStatus')=='Deleting'):
                log(f'Deleting verified run-owned {arg}: {name}'); delete(**{arg:name})
            if waiter: sm.get_waiter(waiter).wait(**{arg:name},WaiterConfig={'Delay':30,'MaxAttempts':120})
            # Confirm all resources absent rather than treating request acceptance as deletion.
            if owned_description(sm,state,describe,arg,arnkey) is not None:
                raise RuntimeError('Deletion not confirmed; retry cleanup later')
            log(f'Deletion verified: {arg}')
        except Exception as e:
            failures.append(f'{arg}: {type(e).__name__}/{error_code(e)}')
            break  # preserve dependent resources if deletion unconfirmed
    state['cleanup_errors']=failures; persist_state(state)
    log(f'Serving cleanup: {failures or "verified absent"}','WARN' if failures else 'INFO')
    return not failures

def stop_active(session,state,wait_for_terminal=False):
    assert_run_context(session,state)
    sm=session.client('sagemaker'); name=state['name']
    for describe,stop,arg,key,arnkey in [
      (sm.describe_auto_ml_job_v2,sm.stop_auto_ml_job,'AutoMLJobName','AutoMLJobStatus','AutoMLJobArn'),
      (sm.describe_transform_job,sm.stop_transform_job,'TransformJobName','TransformJobStatus','TransformJobArn')]:
        d=owned_description(sm,state,describe,arg,arnkey)
        if d is None: continue
        status=d[key]; log(f'{arg}={name} | status={status}')
        if status in ('Starting','InProgress'):
            stop(**{arg:name}); log(f'Stop requested for owned {arg}', 'WARN')
        if wait_for_terminal and status not in ('Completed','Failed','Stopped'):
            wait(lambda: owned_description(sm,state,describe,arg,arnkey),key,TERMINAL,set(),3600)

def delete_run_bucket(session,state):
    s3=session.client('s3'); b=state['bucket']; owner=state['account']
    try: check_bucket_owned(s3,state)
    except ClientError as e:
        if missing_resource(e): log('Dedicated bucket already absent'); return
        raise
    log(f'Emptying verified owned bucket: {b}', 'WARN')
    # Re-list from the head after each deletion batch; does not skip keys during pagination.
    for _ in range(100000):
        v=s3.list_object_versions(Bucket=b,ExpectedBucketOwner=owner,MaxKeys=1000)
        objects=[{'Key':o['Key'],'VersionId':o['VersionId']} for o in v.get('Versions',[])+v.get('DeleteMarkers',[])]
        if not objects: break
        r=s3.delete_objects(Bucket=b,ExpectedBucketOwner=owner,Delete={'Objects':objects,'Quiet':True})
        if r.get('Errors'): raise RuntimeError('Some object versions could not be deleted; inspect S3')
        log(f'Deleted {len(objects)} object version(s)/marker(s)')
    else: raise RuntimeError('Bucket version cleanup exceeded bounded iteration count')
    for _ in range(100000):
        page=s3.list_objects_v2(Bucket=b,ExpectedBucketOwner=owner,MaxKeys=1000)
        objects=[{'Key':o['Key']} for o in page.get('Contents',[])]
        if not objects: break
        r=s3.delete_objects(Bucket=b,ExpectedBucketOwner=owner,Delete={'Objects':objects,'Quiet':True})
        if r.get('Errors'): raise RuntimeError('Some objects could not be deleted')
    else: raise RuntimeError('Bucket object cleanup exceeded bounded iteration count')
    for _ in range(10000):
        page=s3.list_multipart_uploads(Bucket=b,ExpectedBucketOwner=owner,MaxUploads=1000)
        uploads=page.get('Uploads',[])
        if not uploads: break
        for u in uploads: s3.abort_multipart_upload(Bucket=b,ExpectedBucketOwner=owner,Key=u['Key'],UploadId=u['UploadId'])
    else: raise RuntimeError('Multipart cleanup exceeded bounded iteration count')
    check_bucket_owned(s3,state)
    s3.delete_bucket(Bucket=b,ExpectedBucketOwner=owner)
    try: s3.head_bucket(Bucket=b,ExpectedBucketOwner=owner)
    except ClientError as e:
        if not missing_resource(e): raise
    else: raise RuntimeError('Bucket deletion not yet verified')
    log('Dedicated bucket deletion verified')

def delete_run_role(session,state):
    iam=session.client('iam'); name=state['role_name']
    try: role=iam.get_role(RoleName=name)['Role']
    except ClientError as e:
        if error_code(e)=='NoSuchEntity': log('Dedicated execution role already absent'); return
        raise
    if not tag_matches(role.get('Tags',[]),state) or role['Arn']!=state.get('role_arn'):
        raise RuntimeError('Refusing IAM deletion: role ARN or ownership tag does not match')
    # Fail closed if someone else modified the role after provisioning.
    allowed_managed={f"arn:{state['partition']}:iam::aws:policy/AmazonSageMakerFullAccess"}
    attached=[p['PolicyArn'] for page in iam.get_paginator('list_attached_role_policies').paginate(RoleName=name) for p in page['AttachedPolicies']]
    inline=[p for page in iam.get_paginator('list_role_policies').paginate(RoleName=name) for p in page['PolicyNames']]
    instances=[p for page in iam.get_paginator('list_instance_profiles_for_role').paginate(RoleName=name) for p in page['InstanceProfiles']]
    if set(attached)-allowed_managed or set(inline)-{'QuanturaRunBucket'} or instances:
        raise RuntimeError('Role has unexpected policies or instance profiles; refusing automatic deletion')
    for p in inline: iam.delete_role_policy(RoleName=name,PolicyName=p)
    for p in attached: iam.detach_role_policy(RoleName=name,PolicyArn=p)
    iam.delete_role(RoleName=name)
    try: iam.get_role(RoleName=name)
    except ClientError as e:
        if error_code(e)!='NoSuchEntity': raise
    else: raise RuntimeError('IAM role deletion not yet verified')
    log('Dedicated role deletion verified')

def select_containers(best,instance,task):
    defs=best.get('InferenceContainerDefinitions') or {}
    if task=='llm' and defs:
        if instance not in defs: raise ValueError(f'Instance not in returned container definitions: {list(defs)}')
        return defs[instance]
    c=best.get('InferenceContainers') or defs.get(instance)
    if not c: raise ValueError(f'No compatible containers; definitions: {list(defs)}')
    return c

def run(s,account,task,train,*,test=None,validation=None,target='target',content='text',mode='endpoint',training_mode='ENSEMBLING',instance=None,base_model='Falcon7BInstruct',accept_eula=False,max_seconds=86400,max_candidates=10,allow_paid=False,raw_payloads=None):
    if not allow_paid: raise RuntimeError('Paid run disabled')
    if task not in {*TABULAR, 'image','text','llm'}: raise ValueError('Unknown task')
    if mode not in ('endpoint','batch','train_only'): raise ValueError('Invalid mode')
    if mode=='batch' and task not in TABULAR: raise ValueError('Batch adapter limited to tabular tasks')
    if mode!='train_only' and not instance: raise ValueError('Choose a supported inference instance after quota and price review')
    if mode!='train_only' and not test and not raw_payloads: raise ValueError('Provide inference data or explicit payloads')
    if mode=='batch' and not test: raise ValueError('Batch requires local feature CSV')
    if mode=='endpoint' and task=='llm' and not raw_payloads: raise ValueError('Provide model-specific raw_payloads before training')
    if validation and str(train)==str(validation): raise ValueError('Train and validation sources must differ')
    if task=='image' and validation:
        if sorted(p.name for p in Path(train).iterdir() if p.is_dir()) != sorted(p.name for p in Path(validation).iterdir() if p.is_dir()): raise ValueError('Image training and validation must share class folders')
    features=None; train_df=None
    if task!='image':
        train_df=validate_csv(train,task,target,content)
        if task in TABULAR: features=[c for c in train_df if c!=target]
        if validation:
            val=validate_csv(validation,task,target,content)
            if list(val.columns)!=list(train_df.columns): raise ValueError('Validation schema differs')
        if test and task in TABULAR: validate_csv(test,task,target,content,False,features)
        if test and task=='text': validate_csv(test,task,target,content,False)
    preflight=build_request(task,'qt-ml-preflight','s3://preflight-bucket/input','s3://preflight-bucket/output','arn:aws:iam::123456789012:role/Preflight',target,content,training_mode,'s3://preflight-bucket/validation' if validation else None,max_seconds=max_seconds,max_candidates=max_candidates,base_model=base_model,accept_eula=accept_eula)
    validate_request(s.client('sagemaker'),preflight)
    if task=='image':
        if not Path(train).is_dir(): raise ValueError('Image training directory missing')
        if len([p for p in Path(train).iterdir() if p.is_dir()])<2: raise ValueError('At least two image class folders required')
        if test and not raw_payloads and mode=='endpoint':
            from PIL import Image
            with Image.open(test) as im:
                if im.format not in ('JPEG','PNG'): raise ValueError('JPEG or PNG required')
                im.verify()
    global LAST_RUN_STATE
    log(f'Validated task={task} | mode={mode} | training_mode={training_mode} | instance={instance} | max_runtime={max_seconds}s')
    state=generate_run_state(s,account,task,mode); LAST_RUN_STATE=state
    name=state['name']; bucket=state['bucket']; work=f'{ROOT}/work/{name}/'
    sm=s.client('sagemaker'); s3=s.client('s3')
    def mark(flag): state[flag]=True; journal(s,state)
    def stage(p,channel):
        prefix=work+channel+'/'
        if task=='image': return upload_images(s3,bucket,prefix,p)
        key=prefix+'data.csv'; s3.upload_file(str(p),bucket,key); return f's3://{bucket}/{key}'
    ok=False
    try:
        role=provision_run(s,state,allow_paid=allow_paid)
        log('Staging validated training and validation data in dedicated bucket')
        uri=stage(train,'train'); vu=stage(validation,'validation') if validation else None
        req=build_request(task,name,uri,f's3://{bucket}/{work}artifacts/',role,target,content,training_mode,vu,max_seconds=max_seconds,max_candidates=max_candidates,base_model=base_model,accept_eula=accept_eula)
        req['Tags']=run_tags(state)
        validate_request(sm,req); save(s,state,'request.json',req); mark('training')
        log(f'Submitting exactly one AutoML V2 job: {name}')
        submit_automl(s,state,req); journal(s,state)
        job=wait(lambda:sm.describe_auto_ml_job_v2(AutoMLJobName=name),'AutoMLJobStatus',{'Completed'},{'Failed','Stopped'},max_seconds+7200)
        save(s,state,'job.json',job); best=job['BestCandidate']; candidates={best['CandidateName']:best}; log(f'Best candidate: {best["CandidateName"]}')
        try:
            for p in sm.get_paginator('list_candidates_for_auto_ml_job').paginate(AutoMLJobName=name):
                for c in p.get('Candidates',[]): candidates.setdefault(c['CandidateName'],c)
        except ClientError as e: state['candidate_list_error']=e.response['Error']['Code']
        log(f'Collected {len(candidates)} candidate(s); preserving actual AWS-reported metrics')
        save(s,state,'candidates.json',list(candidates.values())); rows=metric_rows(candidates.values(),best['CandidateName']); save(s,state,'ml_metrics.json',rows)
        if not rows: log('AWS returned no candidate-level metrics; preserving raw descriptions and empty metric table','WARN')
        cols=['candidate','is_best','source','metric','standard_metric','value','dataset']; metrics=pd.DataFrame(rows,columns=cols)
        save(s,state,'ml_metrics.csv',metrics.to_csv(index=False).encode(),True); save(s,state,'best_candidate_metrics.csv',metrics[metrics.is_best==True].to_csv(index=False).encode(),True)
        # Preserve actual report references. Copy exact objects only when accessible; never invent reports.
        refs=(best.get('CandidateProperties') or {}).get('CandidateArtifactLocations') or {}; save(s,state,'report_references.json',refs)
        for label,uri in refs.items():
            try:
                b,k=s3split(uri); obj=s3.get_object(Bucket=b,Key=k); save(s,state,'report_'+re.sub(r'[^A-Za-z0-9_-]','_',label)+'.bin',obj['Body'].read(),True)
            except Exception as e: state.setdefault('report_copy_errors',{})[label]=type(e).__name__
        if mode!='train_only':
            containers=select_containers(best,instance,task); mark('model'); sm.create_model(ModelName=name,ExecutionRoleArn=role,Containers=containers,Tags=run_tags(state)); log(f'Created tagged model: {name}')
            if mode=='endpoint':
                variant=dict(VariantName='AllTraffic',ModelName=name,InitialInstanceCount=1,InstanceType=instance)
                if task=='llm': variant.update(ModelDataDownloadTimeoutInSeconds=3600,ContainerStartupHealthCheckTimeoutInSeconds=3600)
                mark('config'); sm.create_endpoint_config(EndpointConfigName=name,ProductionVariants=[variant],Tags=run_tags(state)); mark('endpoint'); sm.create_endpoint(EndpointName=name,EndpointConfigName=name,Tags=run_tags(state)); log(f'Endpoint requested: {name}')
                wait(lambda:sm.describe_endpoint(EndpointName=name),'EndpointStatus',{'InService'},{'Failed','OutOfService'},10800)
                runtime=s.client('sagemaker-runtime',config=Config(read_timeout=75,retries={'total_max_attempts':1})); outputs=[]
                if raw_payloads: payloads=raw_payloads
                elif task in TABULAR:
                    df=validate_csv(test,task,target,content,False,features); payloads=[(df.iloc[[i]].to_csv(index=False,header=False).encode(),'text/csv','text/csv') for i in range(len(df))]
                elif task=='text':
                    df=validate_csv(test,task,target,content,False); payloads=[(df[[content]].iloc[[i]].to_csv(index=False,header=False).encode(),'text/csv','application/json') for i in range(len(df))]
                elif task=='image':
                    from PIL import Image
                    p=Path(test)
                    with Image.open(p) as im: fmt=im.format; im.verify()
                    if fmt not in ('JPEG','PNG'): raise ValueError('JPEG or PNG required')
                    payloads=[(p.read_bytes(),'image/jpeg' if fmt=='JPEG' else 'image/png','application/json')]
                else: raise ValueError('LLM requires explicit model-specific raw_payloads')
                log(f'Invoking temporary endpoint for {len(payloads)} payload(s)')
                for i,(body,ct,accept) in enumerate(payloads):
                    if len(body)>5_500_000: raise ValueError('Payload too large for real-time endpoint')
                    res=runtime.invoke_endpoint(EndpointName=name,Body=body,ContentType=ct,Accept=accept); raw=res['Body'].read(); response_type=res.get('ContentType',''); save(s,state,f'inference_{i:06d}.bin',raw,True)
                    outputs.append(dict(row=i,response_content_type=response_type,response=raw.decode('utf-8',errors='replace')))
                save(s,state,'predictions.csv',pd.DataFrame(outputs).to_csv(index=False).encode(),True)
            else:
                df=validate_csv(test,task,target,content,False,features); key=work+'batch_input/test.csv'; s3.put_object(Bucket=bucket,Key=key,Body=df.to_csv(index=False,header=False).encode()); mark('batch')
                sm.create_transform_job(TransformJobName=name,ModelName=name,TransformInput={'DataSource':{'S3DataSource':{'S3DataType':'S3Prefix','S3Uri':f's3://{bucket}/{key}'}},'ContentType':'text/csv','SplitType':'Line'},TransformOutput={'S3OutputPath':f's3://{bucket}/{work}batch_out/','Accept':'text/csv','AssembleWith':'Line'},TransformResources={'InstanceType':instance,'InstanceCount':1},Tags=run_tags(state)); log(f'Batch Transform requested: {name}')
                b=wait(lambda:sm.describe_transform_job(TransformJobName=name),'TransformJobStatus',{'Completed'},{'Failed','Stopped'},14400); save(s,state,'batch_job.json',b); raw=s3.get_object(Bucket=bucket,Key=work+'batch_out/test.csv.out')['Body'].read(); save(s,state,'predictions.csv',raw,True)
        state['archive_complete']=True; state['phase']='completed'; journal(s,state); ok=True
        log('Result and metrics archive complete. Export the ZIP before full teardown.')
    finally:
        try:
            if not ok and state.get('training'):
                stop_active(s,state,wait_for_terminal=True)
            if state.get('role_created'):
                if not cleanup_serving(s,state): log('Serving deletion incomplete; retry teardown','WARN')
            if state.get('bucket_tagged'): journal(s,state)
        except Exception as e:
            state['cleanup_error']=type(e).__name__+'/'+error_code(e); persist_state(state)
            log(f"Cleanup not confirmed: {state['cleanup_error']}. Use recovery/teardown cell.",'ERROR')
        log(f"Run state: {path_for(state['name'])/'state.json'}; retain recovery identifiers outside Colab")

    return state

import zipfile

def export_run_bundle(session,state,allow_incomplete=False):
    assert_run_context(session,state)
    path=path_for(state['name'])
    if state.get('bucket_tagged'):
        check_bucket_owned(session.client('s3'),state)
        fetch(session,state)
    required={'job.json','candidates.json','ml_metrics.csv','best_candidate_metrics.csv','ml_metrics.json','request.json'}
    if state['mode']!='train_only': required.add('predictions.csv')
    missing=sorted(f for f in required if not (path/f).is_file())
    if not state.get('archive_complete'): missing.append('completed-run marker')
    if missing and not allow_incomplete:
        raise RuntimeError(f'Refusing final export: missing {missing}. For failed runs, explicitly use allow_incomplete=True.')
    files_to_pack=sorted(p for p in path.iterdir() if p.is_file() and p.name!='state.tmp')
    manifest={'run':state['name'],'complete':not missing,'missing_required':missing,
              'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files_to_pack}}
    dest=BASE/(state['name']+'-results.zip'); temp=dest.with_suffix('.zip.tmp')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in files_to_pack: z.write(p,p.name)
        z.writestr('bundle_manifest.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(temp) as z:
        if z.testzip() is not None: raise RuntimeError('Export ZIP failed integrity test')
        if any(hashlib.sha256(z.read(k)).hexdigest()!=v for k,v in manifest['files'].items()):
            raise RuntimeError('Export ZIP failed SHA-256 verification')
    temp.replace(dest)
    state['bundle_path']=str(dest); state['bundle_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest(); persist_state(state)
    log(f'Local results ZIP validated: {dest} | SHA256={state["bundle_sha256"]}')
    log('Download and retain the ZIP outside Colab before authorizing deletion of its S3 source. Model weights are not exported by this metrics bundle.')
    return dest

def verify_child_jobs_terminal(session,state):
    sm=session.client('sagemaker'); run=state['name']
    for op,key,statuskey,namekey in [
        ('list_training_jobs','TrainingJobSummaries','TrainingJobStatus','TrainingJobName'),
        ('list_processing_jobs','ProcessingJobSummaries','ProcessingJobStatus','ProcessingJobName')]:
        for page in sm.get_paginator(op).paginate(NameContains=run):
            for row in page.get(key,[]):
                if row[namekey].startswith(run) and row[statuskey] not in ('Completed','Failed','Stopped'):
                    raise RuntimeError(f'Run-dependent child job is still active: {row[namekey]} ({row[statuskey]}); retry later')

def teardown_run(session,state,confirm,downloaded=False,allow_incomplete=False):
    # The user confirms retaining the result bundle, not merely a local runtime ZIP.
    if confirm!='DELETE '+state['name'] or downloaded is not True:
        raise ValueError('Requires exact DELETE <run-name> and downloaded=True after retaining the ZIP outside Colab')
    assert_run_context(session,state)
    bundle=pathlib.Path(state.get('bundle_path',''))
    if not bundle.is_file() or hashlib.sha256(bundle.read_bytes()).hexdigest()!=state.get('bundle_sha256'):
        raise RuntimeError('Results ZIP missing or checksum changed; export again before deleting S3')
    with zipfile.ZipFile(bundle) as z:
        m=json.loads(z.read('bundle_manifest.json'))
        if m['run']!=state['name'] or (not m['complete'] and not allow_incomplete) or z.testzip() is not None:
            raise RuntimeError('Incorrect, corrupt, or incomplete ZIP; refuse teardown')
        if any(hashlib.sha256(z.read(k)).hexdigest()!=v for k,v in m['files'].items()):
            raise RuntimeError('Archive member checksum mismatch; refuse teardown')
    log(f'Explicit destructive teardown authorized for {state["name"]}; other jobs/resources will not be touched','WARN')
    state['phase']='teardown_in_progress'; persist_state(state)
    try:
        stop_active(session,state,wait_for_terminal=True)
        verify_child_jobs_terminal(session,state)
        if not cleanup_serving(session,state): raise RuntimeError('Serving cleanup incomplete; preserve role and bucket')
        # Delete storage only after local export and all known run compute confirmed terminal/absent.
        delete_run_bucket(session,state)
        state['bucket_deleted']=True; persist_state(state)
        delete_run_role(session,state)
        state['role_deleted']=True; state['phase']='teardown_complete'; persist_state(state)
        log('Teardown complete: dedicated serving resources, S3 bucket and IAM role verified absent')
        log('AWS retains historical job records and shared CloudWatch logs; unrelated resources remain untouched')
    except Exception as exc:
        state['phase']='teardown_incomplete'; state['teardown_error']=type(exc).__name__+'/'+error_code(exc); persist_state(state)
        log(f'Teardown incomplete: {state["teardown_error"]}; inspect state and retry only this run','ERROR')
        raise

def load_run_state(run_name):
    if not re.fullmatch(r'qt-ml-[0-9a-f]{20}',run_name): raise ValueError('Invalid run identifier')
    return json.loads((BASE/run_name/'state.json').read_text())



