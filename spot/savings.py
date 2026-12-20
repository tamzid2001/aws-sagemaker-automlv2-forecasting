"""Offline, provider-specific policy fragments and a comparative cost screen."""
from math import sqrt, isfinite

from .job import compare


def capacity(provider, size, *, recoverable, idle_minutes=15):
    """Return review fragments only. Existing identity, networking and storage stay external."""
    if not size or type(idle_minutes)!=int or not 1<=idle_minutes<=60:
        raise ValueError('Supply a machine size and 1 to 60 idle minutes')
    if provider in ('vertex','azureml','databricks') and recoverable is not True:
        raise ValueError('Require restartable workloads before selecting interruptible workers')
    fragments={
        'vertex':{'jobSpec':{'scheduling':{'strategy':'SPOT'}}},
        'azureml':{'type':'amlcompute','size':size,'tier':'low_priority','min_instances':0,
                   'max_instances':1,'idle_time_before_scale_down':idle_minutes*60},
        'databricks':{'node_type_id':size,'aws_attributes':{'first_on_demand':1,
                      'availability':'SPOT_WITH_FALLBACK'},'autotermination_minutes':max(10,idle_minutes)},
        'snowflake':{'AUTO_SUSPEND':idle_minutes*60,'AUTO_RESUME':True}
    }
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
        if not row['quality_passed'] or not row['deadline_passed']:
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
