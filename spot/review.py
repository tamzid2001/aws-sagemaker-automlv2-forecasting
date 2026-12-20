"""Find provider cost controls and render opt-in configuration fragments offline."""
import argparse
import csv
import json
from pathlib import Path

from .audit import fields

ROOT = Path(__file__).parent


def rows(name):
    with (ROOT/name).open(encoding='utf-8') as f:
        yield from csv.DictReader(f)


def lookup(key, group=None):
    platform = next((r for r in rows('platform-review.csv') if r['platform'] == key), None)
    address = platform['address'] if platform else key
    source = next((r for r in rows('references.csv') if r['address'] == address), None)
    if not platform and not source:
        raise ValueError('Unknown platform or address without archived matches')
    if group and (not source or group not in list(source)[3:-1]):
        raise ValueError('Unknown group or no archived fields for this address')
    controls = [r for r in fields() if r['address'] == address and
                (not group or r['review'] == group)] if source else []
    result = dict(platform=platform, archive=source, controls=controls)
    if source:
        from .pricing import table
        result['pricing'] = table('estimates.csv', 'address')[address].copy()
    if group is None:
        review = next((r for r in rows('reassessment.csv') if r['address'] == address), None)
        if review:
            result['reassessment'] = review
            if not review['resource']:
                from .alternatives import profile
                result['external_cost_controls'] = profile(address, review['version'])
    return result


# Only top-level fields. Other required settings stay with the caller.
POOLS = {
    'digitalocean': ('digitalocean_kubernetes_node_pool', 'auto_scale'),
    'ovhcloud': ('ovh_cloud_project_kube_nodepool', 'autoscale'),
    'vultr': ('vultr_kubernetes_node_pools', 'auto_scaler'),
}
SERVERLESS = {
    'runpod': ('runpod_serverless_endpoint', 'workers_min', 'workers_max'),
    'scaleway': ('scaleway_function', 'min_scale', 'max_scale'),
}


def fragment(platform, *, minimum=None, maximum=None, cold_start=False, recoverable=False):
    """Return a partial review proposal only. Never update an existing resource."""
    if platform in POOLS or platform in SERVERLESS:
        if (type(minimum) is not int or type(maximum) is not int or
                not 0 <= minimum < maximum or maximum > 2147483647):
            raise ValueError('Specify nonnegative floor and a larger integer ceiling')
        if minimum == 0 and cold_start is not True:
            raise ValueError('Zero floor needs cold-start acceptance')
    elif minimum is not None or maximum is not None:
        raise ValueError('Bounds are not supported for this platform')
    if platform in POOLS:
        if not minimum:
            raise ValueError('These examples retain at least one system node')
        resource, switch = POOLS[platform]
        values = {switch: True, 'min_nodes': minimum, 'max_nodes': maximum}
    elif platform in SERVERLESS:
        resource, low, high = SERVERLESS[platform]
        values = {low: minimum, high: maximum}
    elif platform == 'cherryservers' and recoverable is True:
        resource, values = 'cherryservers_server', {'spot_instance': True}
    elif platform == 'clickhouse' and cold_start is True:
        resource, values = 'clickhouse_service', {'idle_scaling': True, 'idle_timeout_minutes': 15}
    elif platform == 'neon' and cold_start is True:
        resource, values = 'neon_endpoint', {'suspend_timeout_seconds': 300}
    elif platform == 'fly' and cold_start is True:
        return dict(target='fly.toml', executed=False, settings={'http_service': {
            'auto_stop_machines': 'stop', 'auto_start_machines': True, 'min_machines_running': 0}})
    else:
        raise ValueError('Unsupported proposal or missing explicit cold-start/recovery acceptance')
    evidence = lookup(platform)
    known = {r['field'] for r in evidence['controls'] if r['resource'] == resource}
    if not values.keys() <= known:
        raise ValueError('Proposal no longer matches archived fields')
    source = evidence['archive']
    return dict(target='terraform', address=source['address'], version=source['version'],
                resource=resource, settings=values, executed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('provider')
    parser.add_argument('--group')
    parser.add_argument('--proposal', action='store_true')
    parser.add_argument('--minimum', type=int)
    parser.add_argument('--maximum', type=int)
    parser.add_argument('--cold-start', action='store_true')
    parser.add_argument('--recoverable', action='store_true')
    args = parser.parse_args()
    try:
        if args.proposal:
            if args.group:
                parser.error('Use --group for lookup only')
            result = fragment(args.provider, minimum=args.minimum, maximum=args.maximum,
                              cold_start=args.cold_start, recoverable=args.recoverable)
        else:
            result = lookup(args.provider, args.group)
        print(json.dumps(result, indent=2))
    except ValueError as exc:
        parser.error(str(exc))
