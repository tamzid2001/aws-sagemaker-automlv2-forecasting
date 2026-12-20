"""Offline, provider-specific policy fragments and a comparative cost screen."""
from math import sqrt, isfinite

from .job import compare


def capacity(provider, size, *, recoverable, idle_minutes=15, fallback=False):
    """Return review fragments only. Existing identity, networking and storage stay external."""
    if not size or type(idle_minutes)!=int or not 1<=idle_minutes<=60:
        raise ValueError('Supply a machine size and 1 to 60 idle minutes')
    if provider != 'snowflake' and recoverable is not True:
        raise ValueError('Require restartable workloads before selecting interruptible workers')
    if type(fallback) is not bool or (fallback and provider!='databricks'):
        raise ValueError('Fallback only applies to Databricks workers')
    fragments={
        'ec2':{'InstanceMarketOptions':{'MarketType':'spot','SpotOptions':{'SpotInstanceType':'one-time'}}},
        'aws-batch':{'computeResources':{'type':'SPOT','minvCpus':0,
                                         'allocationStrategy':'SPOT_PRICE_CAPACITY_OPTIMIZED'}},
        'gce':{'scheduling':{'provisioningModel':'SPOT','automaticRestart':False,
                             'onHostMaintenance':'TERMINATE','instanceTerminationAction':'STOP'}},
        'gcp-batch':{'allocationPolicy':{'instances':[{'policy':{'machineType':size,
                                                                  'provisioningModel':'SPOT'}}]}},
        'azure-vm':{'properties':{'priority':'Spot','evictionPolicy':'Deallocate',
                                  'billingProfile':{'maxPrice':-1}}},
        'azure-batch':{'targetDedicatedNodes':0,'targetLowPriorityNodes':1,'enableAutoScale':False},
        'oci':{'preemptibleInstanceConfig':{'preemptionAction':{'type':'TERMINATE',
                                                                  'preserveBootVolume':True}}},
        'nebius':{'preemptible':{'on_preemption':'STOP'},'follows_spot_price':{}},
        'huawei':{'chargingMode':'postPaid','marketType':'spot'},
        'ibm':{'availability':{'class':'spot'},'availability_policy':{'preemption':'stop'}},
        'alibaba':{'InstanceChargeType':'PostPaid','SpotStrategy':'SpotAsPriceGo'},
        'tencent':{'instance_charge_type':'SPOTPAID','spot_instance_type':'ONE-TIME'},
        'volcengine':{'spot_strategy':'SpotAsPriceGo'},
        'yandex':{'schedulingPolicy':{'preemptible':True}},
        'vertex':{'jobSpec':{'scheduling':{'strategy':'SPOT'}}},
        'azureml':{'type':'amlcompute','size':size,'tier':'low_priority','min_instances':0,
                   'max_instances':1,'idle_time_before_scale_down':idle_minutes*60},
        'databricks':{'node_type_id':size,'aws_attributes':{'first_on_demand':1,
                      'availability':'SPOT_WITH_FALLBACK' if fallback else 'SPOT'},'autotermination_minutes':max(10,idle_minutes)},
        'snowflake':{'AUTO_SUSPEND':idle_minutes*60,'AUTO_RESUME':True}
    }
    if provider not in fragments:
        raise ValueError('Unknown capacity provider')
    return dict(provider=provider,fragment=fragments[provider],executed=False)


def checkpoint_minutes(write_seconds, mean_hours_between_interruptions):
    """First-order tradeoff between checkpoint time and expected replay time."""
    if not all(isfinite(x) and x>0 for x in (write_seconds,mean_hours_between_interruptions)):
        raise ValueError('Positive measurements required')
    return sqrt(2*write_seconds*3600*mean_hours_between_interruptions)/60


def rank(candidates):
    """Input rates and measured runtime must refer to the same completed workload."""
    results=[]
    for row in candidates:
        if row['quality_passed'] is not True or row['deadline_passed'] is not True:
            continue
        estimate=compare(**row['cost'])
        results.append(dict(name=row['name'],**estimate))
    return sorted(results,key=lambda r:r['spot_usd'])


def realized(description):
    """Read a saved DescribeTrainingJob response. Never issue an AWS request."""
    if not description.get('EnableManagedSpotTraining') or description.get('TrainingJobStatus')!='Completed':
        raise ValueError('Need a completed managed Spot job')
    seconds=description['TrainingTimeInSeconds']
    billed=description['BillableTimeInSeconds']
    if seconds<=0 or billed<0:
        raise ValueError('Invalid service timers')
    return dict(training_seconds=seconds,billable_seconds=billed,
                compute_discount_percent=100*(1-billed/seconds))
