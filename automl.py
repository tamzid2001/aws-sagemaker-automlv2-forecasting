"""AutoML V2 supervised-learning workflows. No cloud mutations on import."""
import csv, io, json, os, re, time, uuid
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

def connect(region=None):
    kw = {'region_name': region or secret('AWS_REGION') or 'us-east-1'}
    key, value, token = [secret(x) for x in ('AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_SESSION_TOKEN')]
    if bool(key) != bool(value): raise ValueError('Both AWS key fields are required')
    if key: kw.update(aws_access_key_id=key,aws_secret_access_key=value,aws_session_token=token)
    s = boto3.Session(**kw)
    return s, s.client('sts').get_caller_identity()['Account']

def role_for(s):
    if secret('SAGEMAKER_ROLE_ARN'): return secret('SAGEMAKER_ROLE_ARN')
    roles=[]
    for p in s.client('iam').get_paginator('list_roles').paginate():
        for r in p['Roles']:
            for st in r['AssumeRolePolicyDocument'].get('Statement',[]):
                principal=st.get('Principal',{})
                svc=principal.get('Service',[]) if isinstance(principal,dict) else []
                if st.get('Effect')=='Allow' and 'sagemaker.amazonaws.com' in ([svc] if isinstance(svc,str) else svc):
                    roles.append(r['Arn']); break
    if len(set(roles))!=1: raise ValueError('Set SAGEMAKER_ROLE_ARN to an approved existing role; discovery ambiguous')
    return roles[0]

def bucket_for(s,account): return secret('SAGEMAKER_BUCKET') or f'sagemaker-{s.region_name}-{account}'

def ensure_bucket(s, account, bucket):
    c=s.client('s3')
    try: c.head_bucket(Bucket=bucket,ExpectedBucketOwner=account)
    except ClientError as e:
        if e.response['Error']['Code'] not in ('404','NotFound','NoSuchBucket'): raise
        kw={'Bucket':bucket}
        if s.region_name!='us-east-1': kw['CreateBucketConfiguration']={'LocationConstraint':s.region_name}
        c.create_bucket(**kw)
        c.put_public_access_block(Bucket=bucket,PublicAccessBlockConfiguration=dict(BlockPublicAcls=True,IgnorePublicAcls=True,BlockPublicPolicy=True,RestrictPublicBuckets=True))
    reg=c.get_bucket_location(Bucket=bucket,ExpectedBucketOwner=account)['LocationConstraint'] or 'us-east-1'
    if ('eu-west-1' if reg=='EU' else reg)!=s.region_name: raise ValueError('Bucket must be in selected region')
    pab=c.get_public_access_block(Bucket=bucket,ExpectedBucketOwner=account)['PublicAccessBlockConfiguration']
    if not all(pab.values()): raise ValueError('Use a private bucket with all public access blocks enabled')

def inspect(s):
    sm=s.client('sagemaker'); result={}
    for method in ('list_auto_ml_jobs','list_training_jobs','list_endpoints','list_transform_jobs'):
        try: result[method]=getattr(sm,method)(MaxResults=20)
        except ClientError as e: result[method]={'error':e.response['Error']['Code']}
    try: result['quotas']=[{k:q[k] for k in ('QuotaName','QuotaCode','Value','Adjustable')} for p in s.client('service-quotas').get_paginator('list_service_quotas').paginate(ServiceCode='sagemaker') for q in p['Quotas']]
    except ClientError as e: result['quotas']={'error':e.response['Error']['Code']}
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
        v=fn(); st=v[key]; print(st,v.get('AutoMLJobSecondaryStatus',''),flush=True)
        if st in success: return v
        if st in fail: raise RuntimeError(f'{st}: {v.get("FailureReason","")}')
        time.sleep(30)
    raise TimeoutError('Operation not confirmed complete')

def missing(e):
    err=e.response['Error']; msg=err.get('Message','').lower()
    return err['Code'] in ('ResourceNotFound','ResourceNotFoundException','404') or (err['Code']=='ValidationException' and any(x in msg for x in ('could not find','does not exist','not found')))

def attempt(fn,**kw):
    try: return fn(**kw)
    except ClientError as e:
        if not missing(e): raise
        return None

def path_for(name):
    if not re.fullmatch(r'qt-ml-[a-f0-9]{20}',name): raise ValueError('Invalid run ID')
    p=BASE/name; p.mkdir(parents=True,exist_ok=True); return p

def save(s,state,filename,value,raw=False):
    p=path_for(state['name'])/filename
    if raw: p.write_bytes(value)
    else: p.write_text(json.dumps(value,default=str,indent=2))
    s.client('s3').upload_file(str(p),state['bucket'],state['archive']+filename)
    return p

def journal(s,state): save(s,state,'state.json',state)

def load(s,account,bucket,name):
    path_for(name); a=f'{ROOT}/archive/{name}/'
    state=json.loads(s.client('s3').get_object(Bucket=bucket,Key=a+'state.json',ExpectedBucketOwner=account)['Body'].read())
    if (state['name'],state['account'],state['region'],state['bucket'],state['archive'])!=(name,account,s.region_name,bucket,a): raise ValueError('Recovery mismatch')
    return state

def cleanup(s,account,state,confirm,stop=False):
    name=state['name']; path_for(name)
    if confirm!=name or account!=state['account'] or s.region_name!=state['region'] or state['archive']!=f'{ROOT}/archive/{name}/': raise ValueError('Recovery mismatch')
    sm=s.client('sagemaker'); errors=[]
    for flag,desc,stopfn,arg,key in [('training',sm.describe_auto_ml_job_v2,sm.stop_auto_ml_job,'AutoMLJobName','AutoMLJobStatus'),('batch',sm.describe_transform_job,sm.stop_transform_job,'TransformJobName','TransformJobStatus')]:
        if not state.get(flag): continue
        try:
            j=attempt(desc,**{arg:name})
            if j and j[key] not in TERMINAL:
                if not stop: raise RuntimeError('Active job; explicit stop required')
                if j[key]!='Stopping': attempt(stopfn,**{arg:name})
                wait(lambda:desc(**{arg:name}),key,TERMINAL,set(),3600)
        except Exception as e: errors.append(f'{flag}: {e}')
    if state.get('endpoint'):
        try:
            e=attempt(sm.describe_endpoint,EndpointName=name)
            if e:
                if e['EndpointStatus']!='Deleting': attempt(sm.delete_endpoint,EndpointName=name)
                sm.get_waiter('endpoint_deleted').wait(EndpointName=name,WaiterConfig={'Delay':30,'MaxAttempts':120})
        except Exception as e: errors.append(f'endpoint: {e}')
    if not errors:
        for flag,fn,arg in [('config',sm.delete_endpoint_config,'EndpointConfigName'),('model',sm.delete_model,'ModelName')]:
            if state.get(flag):
                try: attempt(fn,**{arg:name})
                except Exception as e: errors.append(f'{flag}: {e}'); break
    state.update(cleanup_confirmed=not errors,cleanup_errors=errors); journal(s,state)
    return errors

def fetch(s,state):
    p=path_for(state['name']); s3=s.client('s3')
    for page in s3.get_paginator('list_objects_v2').paginate(Bucket=state['bucket'],Prefix=state['archive']):
        for obj in page.get('Contents',[]):
            rel=obj['Key'][len(state['archive']):]
            if rel and rel not in ('.','..') and '/' not in rel and '\\' not in rel: s3.download_file(state['bucket'],obj['Key'],str(p/rel))
    return p

def purge(s,account,state,confirm):
    if not state.get('archive_complete') or cleanup(s,account,state,confirm,stop=False): raise RuntimeError('Archive or cleanup unconfirmed')
    s3=s.client('s3'); b=state['bucket']; prefix=f'{ROOT}/work/{state["name"]}/'
    if s3.get_bucket_versioning(Bucket=b).get('Status'): raise RuntimeError('Versioned bucket requires manual version review')
    for p in s3.get_paginator('list_objects_v2').paginate(Bucket=b,Prefix=prefix):
        objects=[{'Key':x['Key']} for x in p.get('Contents',[])]
        if objects and s3.delete_objects(Bucket=b,Delete={'Objects':objects}).get('Errors'): raise RuntimeError('Partial S3 deletion')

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
    bucket=bucket_for(s,account); role=role_for(s); ensure_bucket(s,account,bucket)
    name='qt-ml-'+uuid.uuid4().hex[:20]; work=f'{ROOT}/work/{name}/'; archive=f'{ROOT}/archive/{name}/'; state=dict(name=name,account=account,region=s.region_name,bucket=bucket,archive=archive,task=task,mode=mode,archive_complete=False)
    sm=s.client('sagemaker'); s3=s.client('s3'); print('Recovery:',name,bucket,s.region_name,flush=True); journal(s,state)
    def mark(flag): state[flag]=True; journal(s,state)
    def stage(p,channel):
        prefix=work+channel+'/'
        if task=='image': return upload_images(s3,bucket,prefix,p)
        key=prefix+'data.csv'; s3.upload_file(str(p),bucket,key); return f's3://{bucket}/{key}'
    ok=False
    try:
        uri=stage(train,'train'); vu=stage(validation,'validation') if validation else None
        req=build_request(task,name,uri,f's3://{bucket}/{work}artifacts/',role,target,content,training_mode,vu,max_seconds=max_seconds,max_candidates=max_candidates,base_model=base_model,accept_eula=accept_eula)
        validate_request(sm,req); save(s,state,'request.json',req); mark('training'); sm.create_auto_ml_job_v2(**req)
        job=wait(lambda:sm.describe_auto_ml_job_v2(AutoMLJobName=name),'AutoMLJobStatus',{'Completed'},{'Failed','Stopped'},max_seconds+7200)
        save(s,state,'job.json',job); best=job['BestCandidate']; candidates={best['CandidateName']:best}
        try:
            for p in sm.get_paginator('list_candidates_for_auto_ml_job').paginate(AutoMLJobName=name):
                for c in p.get('Candidates',[]): candidates.setdefault(c['CandidateName'],c)
        except ClientError as e: state['candidate_list_error']=e.response['Error']['Code']
        save(s,state,'candidates.json',list(candidates.values())); rows=metric_rows(candidates.values(),best['CandidateName']); save(s,state,'ml_metrics.json',rows)
        cols=['candidate','is_best','source','metric','standard_metric','value','dataset']; metrics=pd.DataFrame(rows,columns=cols)
        save(s,state,'ml_metrics.csv',metrics.to_csv(index=False).encode(),True); save(s,state,'best_candidate_metrics.csv',metrics[metrics.is_best==True].to_csv(index=False).encode(),True)
        # Preserve actual report references. Copy exact objects only when accessible; never invent reports.
        refs=(best.get('CandidateProperties') or {}).get('CandidateArtifactLocations') or {}; save(s,state,'report_references.json',refs)
        for label,uri in refs.items():
            try:
                b,k=s3split(uri); obj=s3.get_object(Bucket=b,Key=k); save(s,state,'report_'+label+'.bin',obj['Body'].read(),True)
            except Exception as e: state.setdefault('report_copy_errors',{})[label]=type(e).__name__
        if mode!='train_only':
            containers=select_containers(best,instance,task); mark('model'); sm.create_model(ModelName=name,ExecutionRoleArn=role,Containers=containers)
            if mode=='endpoint':
                variant=dict(VariantName='AllTraffic',ModelName=name,InitialInstanceCount=1,InstanceType=instance)
                if task=='llm': variant.update(ModelDataDownloadTimeoutInSeconds=3600,ContainerStartupHealthCheckTimeoutInSeconds=3600)
                mark('config'); sm.create_endpoint_config(EndpointConfigName=name,ProductionVariants=[variant]); mark('endpoint'); sm.create_endpoint(EndpointName=name,EndpointConfigName=name)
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
                for i,(body,ct,accept) in enumerate(payloads):
                    if len(body)>5_500_000: raise ValueError('Payload too large for real-time endpoint')
                    res=runtime.invoke_endpoint(EndpointName=name,Body=body,ContentType=ct,Accept=accept); raw=res['Body'].read(); response_type=res.get('ContentType',''); save(s,state,f'inference_{i:06d}.bin',raw,True)
                    outputs.append(dict(row=i,response_content_type=response_type,response=raw.decode('utf-8',errors='replace')))
                save(s,state,'predictions.csv',pd.DataFrame(outputs).to_csv(index=False).encode(),True)
            else:
                df=validate_csv(test,task,target,content,False,features); key=work+'batch_input/test.csv'; s3.put_object(Bucket=bucket,Key=key,Body=df.to_csv(index=False,header=False).encode()); mark('batch')
                sm.create_transform_job(TransformJobName=name,ModelName=name,TransformInput={'DataSource':{'S3DataSource':{'S3DataType':'S3Prefix','S3Uri':f's3://{bucket}/{key}'}},'ContentType':'text/csv','SplitType':'Line'},TransformOutput={'S3OutputPath':f's3://{bucket}/{work}batch_out/','Accept':'text/csv','AssembleWith':'Line'},TransformResources={'InstanceType':instance,'InstanceCount':1})
                b=wait(lambda:sm.describe_transform_job(TransformJobName=name),'TransformJobStatus',{'Completed'},{'Failed','Stopped'},14400); save(s,state,'batch_job.json',b); raw=s3.get_object(Bucket=bucket,Key=work+'batch_out/test.csv.out')['Body'].read(); save(s,state,'predictions.csv',raw,True)
        state['archive_complete']=True; journal(s,state); ok=True
    finally:
        try:
            errors=cleanup(s,account,state,name,stop=not ok)
            if errors: print('Cleanup not confirmed:',errors,flush=True)
        except Exception as e: print('Cleanup not confirmed:',type(e).__name__,flush=True)
    return state
