"""Compare same-service commercial offers over a common series of billing periods."""
from decimal import Decimal

from .optimize import item, number


def total(offer, periods):
    """Apply allowances per meter per period. A minimum covers usage only."""
    if not periods or not offer['rates']:
        raise ValueError('Missing usage history or rates')
    cost = number(offer['upfront_usd'])
    for period in periods:
        if period.keys() != offer['rates'].keys():
            raise ValueError('Every usage meter must have exactly one price')
        usage = sum(item(quantity=q, **offer['rates'][k]) for k,q in period.items())
        cost += number(offer['fixed_usd']) + max(number(offer.get('minimum_usd',0)), usage)
    return cost


def compare(*, address, version, current, offers, typical, stress, budget_usd,
            min_savings_usd=0):
    from .rightsizing import catalog
    if address not in catalog() or version != catalog()[address]['version']:
        raise ValueError('Unknown provider version')
    if len(typical) != len(stress) or not typical:
        raise ValueError('Provide matching billing periods')
    meters = typical[0].keys()
    for a,b in zip(typical,stress):
        if a.keys()!=meters or b.keys()!=meters or any(number(b[k]) < number(a[k]) for k in a):
            raise ValueError('Missing meter or smaller stress demand')
    rows = {}
    for offer in offers:
        name = offer['name']
        if not isinstance(name,str) or not name or name in rows:
            raise ValueError('Missing or duplicate offer name')
        term = offer['term_periods']
        if type(term) is not int or term < 1:
            raise ValueError('Invalid contract term')
        reasons = []
        if term > len(typical):
            reasons.append('incomplete_term')
        if offer.get('equivalent_service') is not True or offer.get('quote_verified') is not True:
            reasons.append('unverified')
        normal, high = total(offer, typical), total(offer, stress)
        if high > number(budget_usd):
            reasons.append('budget')
        rows[name] = dict(name=name, typical_usd=normal, stress_usd=high, rejected=reasons)
    base = rows[current]
    if set(base['rejected']) - {'budget'}:
        raise ValueError('Missing full-term verified baseline')
    for name,row in rows.items():
        if name == current:
            continue
        savings = min(base[k]-row[k] for k in ('typical_usd','stress_usd'))
        row['minimum_scenario_savings_usd'] = savings
        if savings <= 0 or savings < number(min_savings_usd):
            row['rejected'].append('insufficient_savings')
    valid = [r for k,r in rows.items() if k!=current and not r['rejected']]
    return dict(address=address, version=version, baseline=base, options=list(rows.values()),
                selected=min(valid,key=lambda r:(r['stress_usd'],r['typical_usd']),default=None),
                patch=[], executed=False)


def portfolio(*, contracts, upfront_budget_usd):
    """Exact multiple-choice knapsack over independent contracts and incremental cash."""
    limit = number(upfront_budget_usd)
    if not contracts:
        raise ValueError('Supply contracts keyed by unique local alias')
    # At each spend, keep the greatest sum of conservative scenario savings.
    states = {Decimal(0): (Decimal(0), ())}
    for alias, job in contracts.items():
        result = compare(**job)
        charges = {r['name']: number(r['upfront_usd']) for r in job['offers']}
        base = charges[job['current']]
        choices = []
        for row in result['options']:
            if row['name'] == job['current'] or row['rejected']:
                continue
            choices.append((max(Decimal(0), charges[row['name']]-base),
                            row['minimum_scenario_savings_usd'],row['name']))
        merged = states.copy()  # Keeping this contract consumes no additional cash.
        for spent,(gain,selected) in states.items():
            for extra,benefit,name in choices:
                cost = spent+extra
                if cost > limit:
                    continue
                proposal = gain+benefit
                if cost not in merged or proposal > merged[cost][0]:
                    merged[cost] = (proposal, selected+((alias,name),))
        states = {}
        best = -1
        for cost in sorted(merged):
            if merged[cost][0] > best:
                states[cost] = merged[cost]
                best = merged[cost][0]
        if len(states) > 100000:
            raise ValueError('Too many distinct cost combinations for exact search')
    spent = max(states)
    gain, selected = states[spent]
    return dict(incremental_upfront_usd=spent, conservative_savings_usd=gain,
                switches=dict(selected), executed=False)
