"""Match managed Terraform planned values against archived cost controls locally."""
import argparse
import csv
import json
import gzip
from collections import defaultdict
from pathlib import Path


def modules(root):
    yield root
    for child in root.get('child_modules', []):
        yield from modules(child)


def present(value, parts):
    if value is None:
        return False
    if not parts:
        return True
    if isinstance(value, list):
        return any(present(v, parts) for v in value)
    return isinstance(value, dict) and present(value.get(parts[0]), parts[1:])


def fields(extended=True):
    with Path(__file__).with_name('controls.csv').open() as source:
        yield from csv.DictReader(source)
    if extended:
        with gzip.open(Path(__file__).with_name('additional.csv.gz'), 'rt', encoding='utf-8') as source:
            yield from csv.DictReader(source)


def audit(plan, versions, *, extended=False):
    index = defaultdict(list)
    for row in fields(extended):
        index[row['address'], row['resource']].append(row)
    summary = defaultdict(int)
    matches = defaultdict(int)
    for module in modules(plan['planned_values']['root_module']):
        for resource in module.get('resources', []):
            if resource['mode'] != 'managed':
                continue
            provider = resource['provider_name'].removeprefix('registry.terraform.io/')
            kind = resource['type']
            controls = index.get((provider, kind))
            if not controls:
                summary['unmapped'] += 1
                continue
            if versions.get(provider) != controls[0]['archive_version']:
                summary['version_unverified'] += 1
                continue
            summary['matched_resources'] += 1
            for row in controls:
                state = 'present' if present(resource.get('values'), row['field'].split('.')) else 'absent_or_unknown'
                matches[provider, kind, row['field'], row['review'], state] += 1
    # Emit catalog keys and counts only. Plans can contain secrets even in resource keys.
    keys = ('provider', 'resource', 'field', 'review', 'state')
    return dict(summary=dict(summary), controls=[dict(zip(keys, k), count=v)
                for k, v in sorted(matches.items())])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('versions', type=Path)
    parser.add_argument('--extended', action='store_true', help='Include all additional controls')
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.plan.read_text()),
                           json.loads(args.versions.read_text()), extended=args.extended), indent=2))
