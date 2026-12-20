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
         'posthog', 'supabase'}
LIMIT = {'posthog': 1000000, 'langfuse': 9}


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
        if key == 'wasabi':
            q = max(1, q)
        return q * number(Decimal(rate['rate']), positive=True)

    return delta(charge(before), charge(after), overhead)


def scenario(address, version, *, before=None, after=None, overhead=0):
    check(address, version)
    row = table('estimates.csv', 'address')[address]
    if row['version'] != version:
        raise ValueError('Regenerate estimates')
    export = dict(json_bytes=int(row['json_bytes']), stored_bytes=int(row['stored_bytes']),
                  gcs_standard_730h_gross_usd_saved=row['export_storage_usd_saved'])
    if not row['rate_id']:
        if before is not None or after is not None or overhead:
            raise ValueError('Supply a sourced quote for this address')
        return dict(address=address, version=version, basis='quote_required', savings=None, export=export)
    rate = table('rates.csv', 'id')[row['rate_id']]
    if address.split('/')[-1] not in rate['families'].split():
        raise ValueError('Mismatched rate')
    example = before is None and after is None
    if example:
        before, after = Decimal(rate['before']), Decimal(rate['after'])
    return dict(address=address, version=version, basis=row['basis'],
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
        for rate in rates:
            if family not in rate['families'].split():
                continue
            resource = next((r for r in rate['resources'].split()
                             if r == '*' or r in record['model']['resource']), None)
            if not resource or row['rate_id']:
                raise ValueError('Missing or ambiguous resource for ' + address)
            key = rate['id']
            basis = 'service_scenario'
            if key in ('oss','obs'):
                basis = 'vendor_example'
            elif key == 'gke' or family in ('kops','eksctl'):
                basis = 'conditional_host'
            elif key == 'proxmox':
                basis = 'lab_subscription'
            values = line(rate, Decimal(rate['before']), Decimal(rate['after']))
            row.update(basis=basis, resource=resource, rate_id=key, currency=rate['currency'],
                       **{k:values[k] for k in ('before','after','savings')})
        yield row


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
    args = parser.parse_args()
    if sum(bool(x) for x in (args.address, args.input, args.generate)) != 1:
        parser.error('Choose one address, --input or --generate')
    if args.generate:
        rows = sorted(benchmark(), key=lambda r:r['address'])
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
