"""Offline constrained search over typed provider resource input values."""
import argparse
import gzip
import json
import math
import re
from copy import deepcopy
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from .optimize import idle_policy, number, scenario, session
from .workloads import MODELS, GATES, REPLAY


@lru_cache(maxsize=1)
def catalog():
    with gzip.open(Path(__file__).with_name('targets.json.gz'), 'rt') as source:
        return json.load(source)


def validate(value, kind):
    if kind == 'number':
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Expected a finite number')
    elif kind == 'bool':
        if type(value) is not bool:
            raise ValueError('Expected a boolean')
    elif kind == 'string':
        if not isinstance(value, str) or not value or any(s in value for s in ('${', '%{')):
            raise ValueError('Expected a nonempty literal')
    else:
        raise ValueError('Unsupported type')


def locate(values, target, slots):
    """Resolve existing inputs only. Never traverse a missing collection implicitly."""
    if not isinstance(slots, list):
        raise ValueError('Slots must be a list')
    keys = []
    node = values
    used = 0
    for part in target.split('.'):
        key = part
        if part in ('[]', '{}'):
            if used >= len(slots):
                raise ValueError('Missing index or map key')
            key = slots[used]
            used += 1
            if part == '[]':
                if not isinstance(node, list) or type(key) is not int or not 0 <= key < len(node):
                    raise ValueError('Invalid collection index')
            elif not isinstance(node, dict) or not isinstance(key, str):
                raise ValueError('Expected map key')
        elif not isinstance(node, dict):
            raise ValueError('Expected object')
        if isinstance(node, dict) and key not in node:
            raise ValueError('Missing input field')
        node = node[key]
        keys.append(key)
    if used != len(slots):
        raise ValueError('Unused indices')
    pointer = '/' + '/'.join(str(k).replace('~','~0').replace('/','~1') for k in keys)
    return node, keys, pointer


def capacity_cost(value, *, minimum, maximum, hourly, seconds, demand, start_usd=0,
                  max_starts=None, minimum_bill=0, quantum=1):
    """Replay equally spaced worker demand. Bill each contiguous worker lifetime."""
    if not demand or type(value) is not int or not minimum <= value <= maximum:
        raise ValueError('Invalid worker floor or demand trace')
    if any(type(n) is not int or n < 0 for n in [minimum, maximum, *demand]):
        raise ValueError('Expected nonnegative integer worker counts')
    if max(demand) > maximum:
        raise ValueError('Demand exceeds configured ceiling')
    step = number(seconds, positive=True)
    starts = 0
    total = Decimal(0)
    active = 0
    cohorts = []
    for i, needed in enumerate([max(value, n) for n in demand] + [0]):
        if needed > active:
            starts += needed - active
            cohorts.append((i, needed-active))
            active = needed
        while active > needed:
            begin, count = cohorts.pop()
            stop = min(count, active-needed)
            total += session(hourly=hourly, seconds=(i-begin)*step, units=stop,
                             minimum=minimum_bill, quantum=quantum)
            if count > stop:
                cohorts.append((begin, count-stop))
            active -= stop
    return total + number(start_usd)*starts, max_starts is None or starts <= number(max_starts)


def price(value, recipe, row):
    """Return period cost and feasibility for one scenario."""
    model = recipe['model']
    if model in REPLAY:
        return REPLAY[model](value, **row)
    if model == 'metered':
        cost, elapsed = scenario(**row)
        return cost, elapsed <= number(recipe['deadline_seconds'], positive=True)
    if model == 'workers':
        return capacity_cost(value, **row)
    if model == 'idle':
        delay = number(value, positive=True)*number(recipe['seconds_per_unit'], positive=True)
        results = idle_policy(thresholds=[delay], **row)
        return (results[0]['usd'], True) if results else (None, False)
    if model == 'units':
        # E.g. retained days times observed daily bytes times price per byte-period.
        qty = number(value)
        return (number(row['fixed_usd']) + qty*number(row['usd_per_unit']),
                number(row['min_required']) <= qty <= number(row['max_allowed']))
    raise ValueError('Unknown cost model')


def variants(recipe):
    if recipe['model'] == 'metered':
        return recipe['options']
    if 'range' in recipe:
        start, stop, step = recipe['range']
        if any(type(n) is not int for n in (start, stop, step)) or step <= 0 or stop < start:
            raise ValueError('Invalid inclusive range')
        if (stop-start)//step >= 10000:
            raise ValueError('Too many search values')
        domain = range(start, stop+1, step)
    else:
        domain = recipe['values']
    return [dict(value=v, typical=recipe['typical'], stress=recipe['stress']) for v in domain]


PROTECTED = re.compile(
    r'password|credential|secret|token|oauth|authenticat|login|session|portal|dot1x|'
    r'acknowledge|vrrp|preemption_mode|guardrail|radius|security|challenge|'
    r'key_lifecycle|firewall|aaa_|sponsor|group_policy|console_idle|'
    r'(^|[_.])(?:ttl|default_ttl|preemption|idle_timeout)(?:[_.]|$)', re.I)


def tariff_only(resource, target, group=''):
    if group.startswith('reviewed_') and group[9:] in GATES:
        return False
    if resource in ('fastly_service_vcl','fastly_service_compute') and target == 'default_ttl':
        return False
    if resource.startswith('velodb_') and target.endswith('auto_pause.[].idle_timeout_minutes'):
        return False
    if resource == 'equinix_fabric_service_token' and target == 'service_token_connection.[].bandwidth_limit':
        return False
    if (resource, target) in {('runpod_serverless_endpoint','idle_timeout'),
                              ('clickhouse_service','idle_timeout_minutes')}:
        return False
    return bool(PROTECTED.search(resource+'.'+target))


def workload_model(resource, spec):
    kind, group, origin = spec
    if not group.startswith('reviewed_'):
        return None
    model = MODELS.get(group[9:])
    if model == 'cache_entries' and resource not in (
            'opnsense_dnsmasq_settings', 'technitium_settings_cache'):
        return None
    if model == 'cache_trace' and kind != 'number':
        return None
    return model


def optimize(*, address, version, resource, inputs, target, recipe, policy, slots=None):
    entry = catalog().get(address)
    if not entry or version != entry['version']:
        raise ValueError('Unknown provider or mismatched archive version')
    spec = entry['resources'].get(resource, {}).get(target)
    if not spec:
        raise ValueError('Unknown resource or field for this provider')
    kind, group, origin = spec
    if tariff_only(resource, target, group):
        raise ValueError('Use tariff comparison for non-compute or protected settings')
    current, _, pointer = locate(inputs, target, [] if slots is None else slots)
    validate(current, kind)
    checks = ['domain_verified','service_levels_verified','billing_verified']
    model = recipe['model']
    if group.startswith('reviewed_'):
        family = group[9:]
        checks.append(GATES[family])
        if model != 'metered' and (model not in REPLAY or model != workload_model(resource, spec)):
            raise ValueError('Recipe does not match reviewed control')
        if model == 'burst':
            for trace in (recipe['typical'], recipe['stress']):
                if len({len(p['aggregate_mbps']) for p in trace['profiles'].values()}) != 1:
                    raise ValueError('All profiles must cover the same billing interval')
        if model == 'cache_trace' and recipe['typical']['seconds_per_unit'] != recipe['stress']['seconds_per_unit']:
            raise ValueError('Inconsistent cache units')
        if model == 'lifetime' and recipe['typical']['lifetimes'] != recipe['stress']['lifetimes']:
            raise ValueError('Inconsistent lifetime mapping')
    elif model in REPLAY or (model != 'metered' and kind != 'number'):
        raise ValueError('Incompatible model for original target')
    if group == 'traffic':
        checks.append('traffic_policy_verified')
    if group == 'interruptible':
        checks.append('recoverable')
    if group in ('retention','expiration','telemetry','storage_class'):
        checks.append('data_policy_verified')
    if group in ('commitment','billing'):
        checks.append('terms_verified')
    missing = [k for k in checks if policy.get(k) is not True]
    budget = number(policy['budget_usd'])
    threshold = number(policy.get('min_savings_usd', 0))
    switch = number(policy['switch_usd'])
    options = variants(recipe)
    if not 2 <= len(options) <= 10000:
        raise ValueError('Supply 2 to 10000 alternatives including the baseline')
    seen = set()
    baseline = None
    rows = []
    for choice in options:
        v = choice['value']
        validate(v, kind)
        if group.startswith('reviewed_') and kind == 'number' and v < 0 and not (group == 'reviewed_bandwidth' and current == v == -1):
            raise ValueError('Negative control values require manual review')
        if v in seen:
            raise ValueError('Duplicate alternative')
        seen.add(v)
        typical, ok = price(v, recipe, choice['typical'])
        stress, stress_ok = price(v, recipe, choice['stress'])
        if typical is not None and stress is not None and stress < typical:
            raise ValueError('Stress cost must cover typical cost')
        overhead = 0 if v == current else switch
        reasons = []
        if not ok or not stress_ok:
            reasons.append('service_constraint')
        if stress is not None and stress+overhead > budget:
            reasons.append('budget')
        row = dict(value=v, typical_usd=None if typical is None else typical+overhead,
                   stress_usd=None if stress is None else stress+overhead, rejected=reasons)
        if v == current:
            baseline = row
        rows.append(row)
    if baseline is None or baseline['typical_usd'] is None or baseline['stress_usd'] is None:
        raise ValueError('Include a priced current configuration')
    for row in rows:
        if row == baseline:
            continue
        if row['typical_usd'] is not None and row['stress_usd'] is not None:
            saving = min(baseline[k]-row[k] for k in ('typical_usd','stress_usd'))
            row['minimum_scenario_savings_usd'] = saving
            if saving <= 0 or saving < threshold:
                row['rejected'].append('insufficient_savings')
        row['rejected'].extend(missing)
    eligible = [r for r in rows if r is not baseline and not r['rejected']]
    best = min(eligible, key=lambda r: (r['stress_usd'], r['typical_usd']), default=None)
    patch = []
    if best:
        patch = [dict(op='test', path=pointer, value=current),
                 dict(op='replace', path=pointer, value=best['value'])]
    return dict(address=address, version=version, resource=resource, target=target,
                group=group, source_field=origin, baseline=baseline, selected=best,
                options=rows, patch=patch, executed=False)


def optimized_inputs(**job):
    """Apply the selected change to an isolated copy of the supplied literal inputs."""
    result = optimize(**job)
    data = deepcopy(job['inputs'])
    if result['patch']:
        old, keys, _ = locate(data, job['target'], job.get('slots', []))
        if old != result['baseline']['value']:
            raise ValueError('Stale baseline')
        parent = data
        for k in keys[:-1]:
            parent = parent[k]
        parent[keys[-1]] = result['selected']['value']
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--targets', metavar='ADDRESS')
    mode.add_argument('--job', type=Path)
    mode.add_argument('--tariffs', type=Path)
    mode.add_argument('--portfolio', type=Path)
    args = parser.parse_args()
    try:
        if args.targets:
            entry = catalog()[args.targets]
            result = dict(version=entry['version'], resources={
                r: {t: dict(kind=s[0], group=s[1], source=s[2], tariff_only=tariff_only(r,t,s[1]),
                        required_check=GATES.get(s[1][9:]), replay_model=workload_model(r,s))
                    for t,s in targets.items()} for r,targets in entry['resources'].items()})
        elif args.portfolio:
            from .tariffs import portfolio
            result = portfolio(**json.loads(args.portfolio.read_text(), parse_float=Decimal))
        elif args.tariffs:
            from .tariffs import compare
            result = compare(**json.loads(args.tariffs.read_text(), parse_float=Decimal))
        else:
            result = optimize(**json.loads(args.job.read_text()))
        print(json.dumps(result, indent=2, default=str, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError, IndexError) as exc:
        parser.error(f'Invalid input ({type(exc).__name__}). Check the target and recipe.')


if __name__ == '__main__':
    main()
