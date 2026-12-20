"""Plan a single custom SageMaker Spot training job. Submission is explicit."""
import argparse
from decimal import Decimal, InvalidOperation
import json
import math
import re
from pathlib import Path

TASKS = ('forecast','binary','multiclass','regression','text','image','llm')


def compare(demand_hourly, spot_hourly, hours, replay_hours=0, extra_usd=0):
    values = (demand_hourly,spot_hourly,hours,replay_hours,extra_usd)
    if not all(type(x) in (int,float) and math.isfinite(x) and x>=0 for x in values) or min(values[:3])<=0:
        raise ValueError('Expected positive rates and useful hours, nonnegative overhead')
    base = demand_hourly*hours
    spot = spot_hourly*(hours+replay_hours)+extra_usd
    return dict(on_demand_usd=base,spot_usd=spot,savings_usd=base-spot,
                savings_percent=100*(base-spot)/base,
                break_even_replay_hours=(base-extra_usd)/spot_hourly-hours)


def training_config(task, epochs=5, horizon=7, window=28, quantiles=(.1,.5,.9), checkpoint_steps=None):
    if task not in TASKS or any(type(v) is not int for v in (epochs,horizon,window)):
        raise ValueError('Invalid training task or integer parameter')
    if not (1<=epochs<=100 and 1<=horizon<=365 and 2<=window<=1024):
        raise ValueError('Invalid training limits')
    if not isinstance(quantiles,(list,tuple)) or any(type(q) not in (int,float) for q in quantiles):
        raise ValueError('Expected numeric quantiles')
    if not quantiles or list(quantiles)!=sorted(set(quantiles)) or not all(0<q<1 for q in quantiles):
        raise ValueError('Quantiles must increase strictly inside (0,1)')
    config=dict(task=task,epochs=epochs,horizon=horizon,window=window,quantiles=quantiles)
    if checkpoint_steps is not None:
        if type(checkpoint_steps) is not int or not 1<=checkpoint_steps<=1000000:
            raise ValueError('Invalid checkpoint step interval')
        config['checkpoint_steps']=checkpoint_steps
    return config


def plan(task, name, region, role, image, train, output, instance, runtime, wait,
         epochs=5, horizon=7, window=28, quantiles=(.1,.5,.9), base=None, volume=50, checkpoint_steps=None):
    if task not in TASKS or not re.fullmatch('[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*',name) or len(name)>63:
        raise ValueError('Invalid task or job name')
    if not re.fullmatch(r'arn:aws:iam::[0-9]{12}:role/[\w+=,.@/-]+',role):
        raise ValueError('Expected execution role ARN')
    if not re.fullmatch(r'[a-z]{2}-[a-z]+-\d+',region) or not re.fullmatch(
            r'\d{12}\.dkr\.ecr\.'+re.escape(region)+r'\.amazonaws\.com/[a-z0-9._/-]+@sha256:[a-f0-9]{64}',image):
        raise ValueError('Use a regional private ECR digest')
    if not re.fullmatch(r'ml\.[a-z0-9]+\.[a-z0-9]+',instance):
        raise ValueError('Expected ml.family.size')
    if not all(type(i) is int for i in (runtime,wait,volume)) or not (
            60<=runtime<wait<=604800 and 1<=volume<=1024):
        raise ValueError('Invalid run, wait, storage or training limits')
    config=training_config(task,epochs,horizon,window,quantiles,checkpoint_steps)
    if (task=='llm') != bool(base):
        raise ValueError('Only llm requires a local model source on S3')
    sources={'train':train}
    if base:
        sources['base']=base
    urls=[x.rstrip('/')+'/' for x in [*sources.values(),output]]
    for i,url in enumerate(urls):
        if not re.fullmatch(r's3://[a-z0-9.-]{3,63}/[\w./-]+/',url) or '..' in url or any(
                url.startswith(u) or u.startswith(url) for u in urls[:i]):
            raise ValueError('Use separate, nonoverlapping S3 directory prefixes')
    root=output.rstrip('/')+'/'+name
    return dict(TrainingJobName=name,RoleArn=role,EnableManagedSpotTraining=True,
        EnableNetworkIsolation=True,Environment={'SCOUT_CONFIG':json.dumps(config,separators=(',',':'))},
        AlgorithmSpecification=dict(TrainingImage=image,TrainingInputMode='File'),
        InputDataConfig=[dict(ChannelName=k,DataSource=dict(S3DataSource=dict(
            S3Uri=v.rstrip('/')+'/',S3DataType='S3Prefix',S3DataDistributionType='FullyReplicated')))
            for k,v in sources.items()],
        OutputDataConfig=dict(S3OutputPath=root+'/results/'),
        CheckpointConfig=dict(LocalPath='/opt/ml/checkpoints',S3Uri=root+'/checkpoints/'),
        ResourceConfig=dict(InstanceType=instance,InstanceCount=1,VolumeSizeInGB=volume),
        StoppingCondition=dict(MaxRuntimeInSeconds=runtime,MaxWaitTimeInSeconds=wait))


def budget_value(value):
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError('Expected a USD amount') from exc


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('config',type=Path)
    parser.add_argument('--allow-paid',action='store_true')
    parser.add_argument('--budget-usd',type=budget_value,help='Reject plans over this modeled runtime cost')
    parser.add_argument('--confirm')
    args=parser.parse_args()
    cfg=json.loads(args.config.read_text())
    cost=cfg.pop('cost')
    estimate=compare(**cost)
    req=plan(**cfg)
    runtime_usd=Decimal(str(cost['spot_hourly']))*cfg['runtime']/3600+Decimal(str(cost.get('extra_usd',0)))
    estimate['runtime_limit_estimate_usd']=float(runtime_usd)
    print(json.dumps(dict(request=req,estimate=estimate),indent=2,allow_nan=False))
    if args.budget_usd is not None and (not args.budget_usd.is_finite() or args.budget_usd<=0
            or runtime_usd>args.budget_usd):
        parser.error('Invalid budget or runtime limit estimate exceeds budget')
    if not args.allow_paid:
        return
    if estimate['savings_usd']<=0 or 3600*(cost['hours']+cost.get('replay_hours',0))>cfg['runtime']:
        parser.error('Estimated savings or runtime check failed')
    import boto3
    from botocore.config import Config
    session=boto3.Session(region_name=cfg['region'])
    account=session.client('sts').get_caller_identity()['Account']
    if account!=cfg['role'].split(':')[4] or args.confirm!=':'.join([account,cfg['region'],cfg['name']]):
        parser.error('Confirm exact account:region:job and matching role')
    sm=session.client('sagemaker',config=Config(retries={'total_max_attempts':1}))
    print(sm.create_training_job(**req)['TrainingJobArn'])


if __name__=='__main__':
    main()
