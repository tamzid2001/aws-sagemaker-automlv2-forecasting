"""Offline comparison of equivalent workloads at supplied USD rates."""
import argparse
import csv
import json
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

with Path(__file__).with_name('platforms.csv').open() as source:
    PLATFORMS = frozenset(row['platform'] for row in csv.DictReader(source))


def number(value, *, positive=False):
    if type(value) not in (float, int, Decimal):
        raise ValueError('Expected a number')
    n = Decimal(str(value))
    if not n.is_finite() or n < 0 or n > 10**15 or (positive and not n):
        raise ValueError('Invalid cost, rate or quantity')
    return n


def session(*, hourly, seconds, units=1, minimum=0, quantum=1):
    """One independently billed allocation. Count concurrent identical units once."""
    if type(units) is not int or units < 1:
        raise ValueError('Invalid unit count')
    duration = number(seconds, positive=True)
    step = number(quantum, positive=True)
    billed = max(number(minimum), (duration / step).to_integral_value(rounding=ROUND_CEILING) * step)
    return billed * number(units) * number(hourly) / 3600


def item(*, quantity, unit_usd=None, included=0, block=None, tiers=None):
    """Charge net consumption per unit or per started block using marginal tiers."""
    usage = max(Decimal(0), number(quantity) - number(included))
    if (unit_usd is None) == (tiers is None):
        raise ValueError('Choose exactly one of flat or tiered pricing')
    if block is not None:
        usage = (usage / number(block, positive=True)).to_integral_value(rounding=ROUND_CEILING)
    if tiers is None:
        return usage * number(unit_usd)
    if not tiers or tiers[-1]['through'] is not None:
        raise ValueError('Final tier must be open-ended')
    lower = total = Decimal(0)
    for i, tier in enumerate(tiers):
        rate = number(tier['unit_usd'])
        if i == len(tiers)-1:
            return total + max(Decimal(0), usage-lower)*rate
        upper = number(tier['through'])
        if upper <= lower:
            raise ValueError('Tier thresholds must increase')
        total += max(Decimal(0), min(usage, upper)-lower)*rate
        lower = upper


def storage(*, gb, days, minimum_days, usd_per_gb_day, retrieved_gb, retrieval_usd_per_gb):
    """One cohort of identical object lifetimes. Account for requests separately."""
    return (number(gb)*max(number(days), number(minimum_days))*number(usd_per_gb_day)
            + number(retrieved_gb)*number(retrieval_usd_per_gb))


def scenario(*, elapsed_seconds, allocations, charges):
    if not allocations and not charges:
        raise ValueError('Missing charges')
    elapsed = number(elapsed_seconds, positive=True)
    if any(number(a['seconds']) > elapsed for a in allocations):
        raise ValueError('Allocation exceeds elapsed time')
    total = sum(session(**a) for a in allocations) + sum((storage if "gb" in v else item)(**v) for v in charges.values())
    return total, elapsed


def evaluate(*, baseline, budget_usd, deadline_seconds, options):
    budget = number(budget_usd, positive=True)
    deadline = number(deadline_seconds, positive=True)
    rows = {}
    for option in options:
        name, provider = option['name'], option['provider']
        if not isinstance(name, str) or not name or name in rows or provider not in PLATFORMS:
            raise ValueError('Invalid name, duplicate or unknown provider')
        typical, elapsed = scenario(**option['typical'])
        stress, delayed = scenario(**option['stress'])
        if stress < typical or delayed < elapsed:
            raise ValueError('Stress case must cover typical cost and time')
        reasons = []
        for check in ('quality_passed', 'region_allowed', 'available'):
            if option.get(check) is not True:
                reasons.append(check)
        if type(option['interruptible']) is not bool:
            raise ValueError('Expected boolean interruptible')
        if option['interruptible'] and option.get('recoverable') is not True:
            reasons.append('recoverable')
        if stress > budget:
            reasons.append('budget')
        if delayed > deadline:
            reasons.append('deadline')
        rows[name] = dict(name=name, provider=provider, typical_usd=typical,
                          stress_usd=stress, stress_seconds=delayed, rejected=reasons)
    ref = rows[baseline]
    if ref['typical_usd'] <= 0:
        raise ValueError('Need a positive baseline')
    for row in rows.values():
        row['savings_usd'] = ref['typical_usd'] - row['typical_usd']
        row['stress_savings_vs_typical_usd'] = ref['typical_usd'] - row['stress_usd']
    ranking = sorted(rows.values(), key=lambda r: (bool(r['rejected']), r['stress_usd'],
                                                   r['typical_usd'], r['name']))
    pick = next((r['name'] for r in ranking if not r['rejected']
                 and r['stress_savings_vs_typical_usd'] > 0), None)
    return dict(switch_to=pick, ranking=ranking, executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    doc = json.loads(parser.parse_args().file.read_text(), parse_float=Decimal)
    print(json.dumps(evaluate(**doc), default=str, indent=2))



def idle_policy(intervals, thresholds, *, hourly, minimum=60, quantum=1,
                resume_usd=0, max_resumes=None):
    """Replay busy [start,end) seconds on one worker, including final idle tail."""
    busy = []
    for start, end in sorted(intervals):
        start, end = number(start), number(end)
        if end <= start:
            raise ValueError('Invalid interval')
        if busy and start <= busy[-1][1]:
            busy[-1][1] = max(busy[-1][1], end)
        else:
            busy.append([start, end])
    if not busy:
        raise ValueError('Missing history')
    results = []
    for timeout in thresholds:
        delay = number(timeout, positive=True)
        first, last = busy[0]
        durations = []
        for start, end in busy[1:]:
            if start >= last + delay:
                durations.append(last + delay - first)
                first = start
            last = end
        durations.append(last + delay - first)
        if max_resumes is not None and len(durations) - 1 > number(max_resumes):
            continue
        total = sum(session(hourly=hourly, seconds=d, minimum=minimum, quantum=quantum)
                    for d in durations) + number(resume_usd) * (len(durations) - 1)
        results.append(dict(timeout_seconds=delay, resumes=len(durations)-1, usd=total))
    return sorted(results, key=lambda r: (r['usd'], r['resumes']))


if __name__ == '__main__':
    main()
