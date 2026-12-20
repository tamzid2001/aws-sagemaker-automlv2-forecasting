"""Compile typed optimization targets from verified archive shards, offline."""
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

from .audit import fields
from .fields import providers

OUTPUT = Path(__file__).with_name('targets.json.gz')
EXTRA = {
    'nomad': ('nomad_quota_specification', 'limits.region_limit.cpu', 'ceiling'),
    'doit': ('doit_asset', 'quantity', 'sizing'),
}


SUPPLEMENT = {
    'aptible/aptible': ('aptible_database','disk_size','sizing'),
    'ciscodevnet/meraki': ('meraki_camera_quality_retention_profile','max_retention_days','retention'),
    'files-com/files': ('files_site','as2_message_retention_days','retention'),
    'nicolasmassipfp/fhost': ('smc_elasticsearch_cluster','es_retention_period','retention'),
    'velodb-dev/velodb': ('velodb_cluster','node_count','sizing'),
    'velodb/velodb': ('velodb_cluster','node_count','sizing'),
}


def leaves(block, path, group, prefix=(), requested=()):
    """Resolve only writable leaves. Mark collection boundaries for checked traversal."""
    for key, spec in block.get('attributes', {}).items():
        if path and key != path[0]:
            continue
        if spec.get('sensitive') or not (spec.get('required') or spec.get('optional')):
            continue
        parts = (*prefix, key)
        if 'nested' in spec:
            nested = spec['nested']
            yield from leaves(nested, path[1:], group, parts + mode(nested), requested)
        elif len(path) <= 1:
            kind = spec.get('type')
            if isinstance(kind, list):
                outer, kind = kind
                parts += mode({'mode': outer})
            if kind in ('string', 'number', 'bool'):
                yield ('.'.join(parts), kind, group, '.'.join(requested))
    for key, spec in block.get('blocks', {}).items():
        if path and key != path[0]:
            continue
        yield from leaves(spec['block'], path[1:], group, (*prefix, key) + mode(spec), requested)


def mode(spec):
    return {'single': (), 'group': (), 'list': ('[]',), 'set': ('[]',),
            'map': ('{}',)}[spec.get('mode', 'single')]


def compile_targets():
    with OUTPUT.with_name('reassessment.csv').open(encoding='utf-8') as source:
        reviewed = {r['address']:r for r in csv.DictReader(source) if r['resource']}
    by_provider = defaultdict(list)
    for row in fields():
        by_provider[row['address']].append(row)
    catalog = {}
    for address in providers.FILES:
        if address not in by_provider:
            continue
        record = providers.record(address)
        version = record['version']
        resources = record['model']['resource']
        selections = {}
        for row in by_provider[address]:
            if version != row['archive_version']:
                raise ValueError('Stale index for '+address)
            selections[row['resource'], row['field']] = row['review']
        # Scheduler eviction policies and approval notifications don't specify paid capacity.
        if address.endswith('/nomad') or address == 'doitintl/doit':
            resource, field, group = EXTRA[address.split('/')[1]]
            selections = {(resource, field): group}
        if address in SUPPLEMENT:
            resource, field, group = SUPPLEMENT[address]
            selections[resource, field] = group
        targets = defaultdict(dict)
        for (resource, field), group in sorted(selections.items(), key=lambda x: -len(x[0][1])):
            parts = field.split('.')
            for path, kind, review, origin in leaves(resources[resource], parts, group, requested=parts):
                targets[resource].setdefault(path, [kind, review, origin])
        if address in reviewed:
            rule = reviewed[address]
            if version != rule['version'] or providers.provenance(address)['source'] != rule['schema_source']:
                raise ValueError('Reassess changed archive for '+address)
            name, field = rule['resource'], rule['field']
            new = list(leaves(resources[name], field.split('.'), 'reviewed_'+rule['model'],
                              requested=field.split('.')))
            if len(new) != 1:
                raise ValueError(f'{address}: expected one scalar field, found {new}')
            path, kind, group, origin = new[0]
            targets[name][path] = [kind,group,origin]
        if not targets:
            raise ValueError('No writable target for '+address)
        catalog[address] = {'version': version, 'resources': dict(targets)}
    if set(catalog) != set(by_provider):
        raise ValueError('Missing archived address')
    return catalog


if __name__ == '__main__':
    data = compile_targets()
    with OUTPUT.open('wb') as raw, gzip.GzipFile(fileobj=raw, filename='', mode='wb', mtime=0) as f:
        f.write(json.dumps(data, sort_keys=True, separators=(',', ':')).encode())
    print(len(data), 'addresses,', sum(len(v) for r in data.values()
          for v in r['resources'].values()), 'typed paths')
