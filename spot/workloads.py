"""Cost models for workload-specific controls. All quantities describe one billing period."""
from decimal import Decimal

from .optimize import number, item

# Models allowed in addition to measured workload comparisons.
MODELS = {'batch': 'batches', 'cache': 'cache_trace', 'sms': 'sms_segments',
          'ephemeral': 'lifetime', 'cache_memory': 'cache_entries',
          'power': 'energy', 'bandwidth': 'burst'}

# Explicit attestations describe what has to hold across the entire candidate set.
GATES = {
    'batch': 'complete_sync_verified',
    'batching': 'log_durability_verified',
    'cache': 'freshness_verified',
    'cache_memory': 'memory_and_hits_verified',
    'pool': 'peak_connections_verified',
    'compute': 'replacement_and_capacity_verified',
    'compression': 'protocol_compatibility_verified',
    'media': 'media_quality_verified',
    'export': 'monitoring_coverage_verified',
    'backup': 'restore_and_retention_verified',
    'stream': 'replay_and_retention_verified',
    'ephemeral': 'disposable_and_cleanup_verified',
    'sms': 'message_equivalence_verified',
    'evaluator': 'evaluation_agreement_verified',
    'tunnel': 'reconnect_and_failover_verified',
    'build': 'history_and_retries_verified',
    'warehouse': 'account_and_access_verified',
    'power': 'wireless_coverage_verified',
    'bandwidth': 'delivery_and_latency_verified',
}


def integer(value, low=0):
    if type(value) is not int or value < low:
        raise ValueError('Invalid count')
    return value


def batches(value, *, runs, fixed_usd, per_batch_usd, per_record_usd,
            bytes_per_record, memory_limit_bytes, max_batch):
    """Page or transaction counts, rounding separately per complete run."""
    n = integer(value, 1)
    if not runs:
        raise ValueError('Empty run history')
    count = sum((integer(records)+n-1)//n for records in runs)
    cost = number(fixed_usd)+count*number(per_batch_usd)+sum(runs)*number(per_record_usd)
    return cost, (n <= integer(max_batch,1) and
                  n*integer(bytes_per_record,1) <= integer(memory_limit_bytes,1))


def cache_trace(value, *, traces, max_age_seconds, seconds_per_unit,
                miss_usd, hit_usd, fixed_usd):
    """Independent non-refreshing caches. Trace times in seconds, one list per key/resolver."""
    ttl = number(value)*number(seconds_per_unit, positive=True)
    misses = hits = 0
    for trace in traces:
        expiry = previous = Decimal(0)
        for time in trace:
            now = number(time)
            if now < previous:
                raise ValueError('Unordered trace')
            if now >= expiry:
                misses += 1
                expiry = now+ttl
            else:
                hits += 1
            previous = now
    if not hits+misses:
        raise ValueError('No requests')
    return (number(fixed_usd)+misses*number(miss_usd)+hits*number(hit_usd),
            ttl <= number(max_age_seconds))


def cache_entries(value, *, reuse_distances, bytes_per_entry, max_bytes, miss_usd,
                  usd_per_byte, fixed_usd):
    """LRU replay. Null is cold, otherwise count distinct intervening keys."""
    size = integer(value, 1)
    if not reuse_distances:
        raise ValueError('Missing access history')
    misses = sum(d is None or integer(d) >= size for d in reuse_distances)
    memory = size*integer(bytes_per_entry, 1)
    return number(fixed_usd)+memory*number(usd_per_byte)+misses*number(miss_usd), memory <= integer(max_bytes)


def sms_segments(value, *, routes, fixed_usd):
    """Use provider-previewed segment counts so message bodies never enter the model."""
    if type(value) is not bool or not routes:
        raise ValueError('Supply a boolean and measured routes')
    total = number(fixed_usd)
    for route in routes:
        before = integer(route['original_segments'], 1)
        after = integer(route['smart_segments'], 1)
        total += item(quantity=(after if value else before)*integer(route['messages'],1),
                      unit_usd=route['usd_per_segment'])
    return total, True


def lifetime(value, *, lifetimes, runs, hourly, fixed_usd):
    """Map provider literals to verified seconds. Each run ends manually or at expiry."""
    from .optimize import session
    matches = [r for r in lifetimes if r['value'] == value and type(r['value']) is type(value)]
    if len(matches)!=1 or not runs:
        raise ValueError('Expected one verified lifetime and nonempty history')
    ttl = integer(matches[0]['seconds'],1)
    cost = number(fixed_usd)
    feasible = True
    for run in runs:
        duration = integer(run['manual_end_seconds'],1)
        required = integer(run['required_seconds'],1)
        if required > duration:
            raise ValueError('Invalid run duration')
        feasible &= ttl >= required
        cost += session(hourly=hourly, seconds=min(ttl,duration),
                        minimum=run.get('minimum',0), quantum=run.get('quantum',1))
    return cost, feasible


def energy(value, *, profiles, devices, hours, usd_per_kwh, fixed_usd):
    """Measured average watts over the scheduled window, including the primary AP."""
    watts = number(profiles[value])
    kwh = watts*integer(devices,1)*number(hours,positive=True)/1000
    return number(fixed_usd)+kwh*number(usd_per_kwh), True


def burst(value, *, profiles, committed_mbps, usd_per_mbps, fixed_usd, required_mbit,
          interval_seconds, max_latency_ms):
    """Use actual equal-duration aggregate ingress samples, not the configured client cap."""
    from decimal import ROUND_CEILING
    profile = profiles[str(value)]
    rates = sorted(number(x) for x in profile['aggregate_mbps'])
    if len(rates) < 20:
        raise ValueError('A full trace of at least 20 samples is required')
    rank = int((Decimal('0.95')*len(rates)).to_integral_value(rounding=ROUND_CEILING))
    excess = max(Decimal(0), rates[rank-1]-number(committed_mbps))
    cost = number(fixed_usd)+excess*number(usd_per_mbps)
    delivered = sum(rates)*number(interval_seconds, positive=True)
    return cost, (delivered >= number(required_mbit, positive=True)
                  and number(profile['latency_ms']) <= number(max_latency_ms))


REPLAY = {f.__name__: f for f in (batches, cache_trace, cache_entries, sms_segments, lifetime,
                                  energy, burst)}
