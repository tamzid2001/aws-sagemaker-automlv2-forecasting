"""Render a single-worker Kubernetes Job for an existing interruptible pool."""
import argparse
import json
import re
from pathlib import Path

from .job import training_config

POOLS = {
    'eks': ('eks.amazonaws.com/capacityType', 'SPOT'),
    'karpenter': ('karpenter.sh/capacity-type', 'spot'),
    'aks': ('kubernetes.azure.com/scalesetpriority', 'spot'),
    'gke': ('cloud.google.com/gke-spot', 'true'),
    'oke': ('oci.oraclecloud.com/oke-is-preemptible', 'true'),
    # Operator must apply this label only to verified interruptible nodes.
    'custom': ('scout.quantura.studio/interruptible', 'true'),
}


def render(*, pool, name, image, input_claim, output_claim, training, deadline_seconds,
           cpu_milli, memory_mib, retries=1, gpus=0, ttl_seconds=86400):
    for value in (name, input_claim, output_claim):
        if not re.fullmatch('[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?', value):
            raise ValueError('Expected a DNS label')
    if input_claim == output_claim or pool not in POOLS:
        raise ValueError('Need distinct claims and a known pool')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.-]*(?::[0-9]+)?/(?:[a-z0-9][a-z0-9_.-]*/)*[a-z0-9][a-z0-9_.-]*@sha256:[a-f0-9]{64}', image):
        raise ValueError('Pin a registry image by digest')
    for v, lo, hi in [(deadline_seconds, 60, 604800), (retries, 0, 5), (gpus, 0, 1),
                      (cpu_milli, 1, 256000), (memory_mib, 64, 2097152), (ttl_seconds, 60, 604800)]:
        if type(v) is not int or not lo <= v <= hi:
            raise ValueError('Invalid deadline, retry count, resource or retention limit')
    cfg = training_config(**training)
    if gpus and cfg['task'] != 'llm':
        raise ValueError('Baseline tasks do not use GPUs')
    key, value = POOLS[pool]
    resources = {'cpu': f'{cpu_milli}m', 'memory': f'{memory_mib}Mi'}
    if gpus:
        resources['nvidia.com/gpu'] = '1'
    container = dict(name='train', image=image,
                     env=[dict(name='SCOUT_CONFIG', value=json.dumps(cfg))],
                     resources=dict(requests=resources, limits=resources.copy()),
                     volumeMounts=[dict(name='output', mountPath='/opt/ml'),
                                   dict(name='input', mountPath='/opt/ml/input/data', readOnly=True)])
    pod = dict(restartPolicy='Never', automountServiceAccountToken=False,
               nodeSelector={key: value},
               tolerations=[dict(key=key, operator='Equal', value=value, effect='NoSchedule')],
               containers=[container], volumes=[
                   dict(name='output', persistentVolumeClaim=dict(claimName=output_claim)),
                   dict(name='input', persistentVolumeClaim=dict(claimName=input_claim, readOnly=True))])
    spec = dict(parallelism=1, completions=1, backoffLimit=retries, podReplacementPolicy='Failed',
                activeDeadlineSeconds=deadline_seconds, ttlSecondsAfterFinished=ttl_seconds,
                template=dict(spec=pod))
    return dict(apiVersion='batch/v1', kind='Job', metadata=dict(name=name), spec=spec)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    print(json.dumps(render(**json.loads(parser.parse_args().config.read_text())), indent=2))
