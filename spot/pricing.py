"""Offline prices for individual meters and archived registry export storage."""
import argparse
import csv
import gzip
import json
from decimal import Decimal, localcontext
from functools import lru_cache
from pathlib import Path

from .optimize import item, number
from .rightsizing import catalog

ROOT = Path(__file__).parent
# https://cloud.google.com/storage/pricing Standard Iowa, 2026-12-19
GIB_HOUR = Decimal('0.000027397')
WHOLE = {'gitlab', 'azuredevops', 'proxmox', 'r2', 'twilio', 'actions',
         'posthog', 'supabase', 'kclab', 'unifilab', 'aivenpg', 'upk', 'chr', 'flow',
         'larflex', 'aruba50', 'nork', 'redess', 'biz-p1', 'rare-g1', 'gcore-fra',
         'up-block', 'rack-ha', 'dev-pro', 'apt-iops', 'dok-hobby', 'light-lab', 'light-docker',
         'ld-connect', 'okta-start', 'teams-voice', 'exo-plan1', 'power-premium'}
INCLUDED = {'fastna': 100, 'tidbrow': 25, 'crdb': 30, 'boot-egress': 100,
            'apt-iops': 3000, 'bq-db': 1, 'or-trace': 1, 'ld-connect': 5}
HOST = {'gke', 'eksfee', 'gkehost', 'ec2host', 'gcehost', 'evs', 's3host',
        's3backend', 'gp3', 'osdisk', 'upk', 'nork'}
LAB = {'proxmox', 'kclab', 'unifilab', 'vaultlab', 'adlab'}
EXAMPLES = {'oss', 'obs', 'atlas', 'azureblob', 'lat', 'astrodev', 'mom', 'tcos',
            'cudoh', 'e2eh', 'ice', 'spotexample'}

LIMIT = {'posthog': 1000000, 'langfuse': 9, 'fastna': 10000,
         's3host': 50000, 's3backend': 50000, 'azureblob': 50000,
         's3-logs': 50000, 'or-trace': 10, 'power-premium': 1999}
MIN_SPEND = {'pine-std': 50, 'signoz-team': 49, 'okta-start': 125}
MIN_UNITS = {'wasabi': 1, 'up-block': 1}


@lru_cache(None)
def table(name, key):
    with (ROOT / name).open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    index = {r[key]: r for r in rows}
    if len(index) != len(rows):
        raise ValueError('Duplicate identifier')
    return index


def check(address, version):
    if address not in catalog() or catalog()[address]['version'] != version:
        raise ValueError('Unknown address or mismatched archive version')


def delta(before, after, overhead=0):
    net = after + number(overhead)
    return dict(before=before, after=net, savings=before-net,
                percent=None if not before else (before-net)*100/before)


def quote(address, version, *, unit, source, currency, before, after,
          baseline, proposed, overhead=0):
    """Two caller-sourced single-meter schedules in the same currency and period."""
    check(address, version)
    if any(not isinstance(v, str) or not v.strip() for v in (source, unit, currency)):
        raise ValueError('Identify quote, billing unit and currency')

    def cost(q, *, minimum=0, fixed=0, **schedule):
        return number(fixed) + max(number(minimum), item(quantity=q, **schedule))

    if currency != 'USD':
        raise ValueError('Custom schedules use USD')
    return dict(address=address, version=version, unit=unit, currency=currency,
                source=source, basis='caller_quote',
                **delta(cost(before, **baseline), cost(after, **proposed), overhead))


def line(rate, before, after, overhead=0):
    def charge(q):
        q = number(q)
        key = rate['id']
        if key in WHOLE and q != int(q):
            raise ValueError('Supply whole billed units')
        if key in LIMIT and q > LIMIT[key]:
            raise ValueError('Outside this price tier')
        if key in MIN_UNITS:
            q = max(Decimal(MIN_UNITS[key]), q)
        q = max(Decimal(0), q - INCLUDED.get(key, 0))
        cost = q * number(Decimal(rate['rate']), positive=True)
        if key in MIN_SPEND:
            return max(Decimal(MIN_SPEND[key]), cost)
        return min(cost, Decimal(6)) if key == 'larflex' else cost

    return delta(charge(before), charge(after), overhead)


def review_for(address):
    """Use a full address for the 416 reviewed cases, including declined matches."""
    review = table('meter-review.csv', 'address').get(address)
    if review:
        if review['resource'] not in catalog()[address]['resources']:
            raise ValueError('Review resource absent for ' + address)
        if bool(review['rate_id']) != (review['basis'] != 'quote_required'):
            raise ValueError('Inconsistent review for ' + address)
    return review


def scenario(address, version, *, before=None, after=None, overhead=0):
    check(address, version)
    row = table('estimates.csv', 'address')[address]
    if row['version'] != version:
        raise ValueError('Regenerate estimates')
    review = review_for(address)
    if review and (row['rate_id'] != review['rate_id'] or row['basis'] != review['basis']
                   or (row['rate_id'] and row['resource'] != review['resource'])):
        raise ValueError('Estimate does not match address review')
    export = dict(json_bytes=int(row['json_bytes']), stored_bytes=int(row['stored_bytes']),
                  gcs_standard_730h_gross_usd_saved=row['export_storage_usd_saved'])
    if not row['rate_id']:
        if before is not None or after is not None or overhead:
            raise ValueError('Supply a sourced quote for this address')
        return dict(address=address, version=version, basis='quote_required', savings=None, export=export)
    rate = table('rates.csv', 'id')[row['rate_id']]
    if (address.split('/')[-1] not in rate['families'].split()
            or row['resource'] not in rate['resources'].split()
            or row['currency'] != rate['currency']):
        raise ValueError('Mismatched rate')
    example = before is None and after is None
    if example:
        before, after = Decimal(rate['before']), Decimal(rate['after'])
    return dict(address=address, version=version, basis=row['basis'],
                currency=rate['currency'], unit=rate['unit'],
                example=example, export=export, resource=row['resource'], price={k:v for k,v in rate.items()
                if k not in ('families','resources','before','after')},
                quantity_before=before, quantity_after=after,
                **line(rate, before, after, overhead))


def storage(raw, packed, *, copies=1, hours=730, remaining_gib_hours=0, overhead=0):
    """One constant-size cohort. Deduct unused account allowance once."""
    if any(type(n) is not int or n < 0 for n in (raw, packed, copies)):
        raise ValueError('Invalid byte or copy count')
    with localcontext() as ctx:
        ctx.prec = 65
        def cost(size):
            usage = number(size)*number(copies)*number(hours)/(2**30)
            return max(Decimal(0), usage-number(remaining_gib_hours))*GIB_HOUR
        return delta(cost(raw), cost(packed), overhead)


def benchmark():
    from .fields import providers
    rates = table('rates.csv', 'id').values()
    for address in providers.FILES:
        if address not in catalog():
            continue
        record = providers.record(address)
        check(address, record['version'])
        raw = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
        packed = gzip.compress(raw, compresslevel=6, mtime=0)
        if gzip.decompress(packed) != raw:
            raise ValueError('Export round trip failed')
        sizes = len(raw), min(len(raw), len(packed))
        family = address.split('/')[-1]
        row = dict(address=address, version=record['version'], family=family,
                   basis='quote_required', resource='', rate_id='', currency='',
                   before='', after='', savings='', json_bytes=sizes[0],
                   stored_bytes=sizes[1], export_storage_usd_saved=storage(*sizes)['savings'])
        evidence = table('pricing-followup.csv', 'address').get(address)
        resources = record['model']['resource']
        if evidence and evidence['rate_id']:
            selected = evidence['resource_checked']
            if selected not in resources:
                raise ValueError('Missing archived resource for ' + address)
            resources = {selected}
        yield price_row(row, resources, rates)


def price_row(row, resources, rates):
    """Select one eligible meter, never infer a hosting vendor from usage."""
    family = row['address'].split('/')[-1]
    result = dict(row, family=family, basis='quote_required', rate_id='', resource='',
                  currency='', before='', after='', savings='')
    review = review_for(row['address'])
    if review:
        if not review['rate_id']:
            return result
        if review['resource'] not in resources:
            raise ValueError('Missing reviewed resource for ' + row['address'])
        resources = {review['resource']}
        rates = [r for r in rates if r['id'] == review['rate_id']]
        if len(rates) != 1 or family not in rates[0]['families'].split():
            raise ValueError('Unknown or mismatched meter for ' + row['address'])
    for rate in rates:
        if family not in rate['families'].split():
            continue
        resource = next((r for r in rate['resources'].split()
                         if r == '*' or r in resources), None)
        if not resource or result['rate_id']:
            raise ValueError('Missing or ambiguous resource for ' + row['address'])
        key = rate['id']
        basis = 'service_scenario'
        if review:
            basis = review['basis']
        elif key in EXAMPLES:
            basis = 'vendor_example'
        elif key in HOST or family in ('kops', 'eksctl', 'openstack', 'waldur'):
            basis = 'conditional_host'
        elif key in LAB:
            basis = 'lab_subscription'
        elif key == 'chr':
            basis = 'planned_purchase'
        values = line(rate, Decimal(rate['before']), Decimal(rate['after']))
        result.update(basis=basis, resource=resource, rate_id=key, currency=rate['currency'],
                      **{k: values[k] for k in ('before', 'after', 'savings')})
    return result


def refresh():
    """Reprice without recompressing archives. Keep prior full-schema resource evidence."""
    rates = table('rates.csv', 'id').values()
    for address, row in table('estimates.csv', 'address').items():
        check(address, row['version'])
        resources = set(catalog()[address]['resources'])
        if row['resource']:
            resources.add(row['resource'])
        yield price_row(row, resources, rates)


def bill(data):
    """Accept one meter or independent invoice lines. Never sum shared accounts."""
    if isinstance(data, list):
        if not data:
            raise ValueError('Empty invoice')
        return [bill(row) for row in data]
    if not isinstance(data, dict):
        raise ValueError('Expected an invoice line')
    return (quote if 'baseline' in data else scenario)(**data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('address', nargs='?')
    parser.add_argument('--input', type=Path, help='JSON with address, version and meter inputs')
    parser.add_argument('--generate', action='store_true')
    parser.add_argument('--refresh', action='store_true', help='Reprice existing export measurements')
    args = parser.parse_args()
    if sum(bool(x) for x in (args.address, args.input, args.generate, args.refresh)) != 1:
        parser.error('Choose one address, --input, --generate or --refresh')
    if args.generate or args.refresh:
        rows = sorted(benchmark() if args.generate else refresh(), key=lambda r:r['address'])
        if [r['address'] for r in rows] != sorted(catalog()):
            raise ValueError('Incomplete benchmark')
        with (ROOT/'estimates.csv').open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        return
    if args.input:
        data = json.loads(args.input.read_text(), parse_float=Decimal)
        result = bill(data)
    else:
        check(args.address, catalog().get(args.address, {}).get('version'))
        result = scenario(args.address, catalog()[args.address]['version'])
    print(json.dumps(result, default=str, indent=2))


if __name__ == '__main__':
    main()
