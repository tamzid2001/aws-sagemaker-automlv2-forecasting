"""Index additional cost-related fields and emit provenance for each matching address."""
import csv
import re
import gzip
import io
from collections import Counter
from pathlib import Path

from .fields import ROOT, RULES, providers, walk

ADDITIONAL = {
    'suspension': r'auto_?(pause|stop|suspend|shutdown|termination)(_enabled|_delay|_minutes|_seconds)?|suspend_timeout_seconds|idle_scaling|idle_timeout_minutes|scale_down_delay|scale_to_zero_enabled',
    'base_capacity': r'(min|minimum)_(scale|size_in_gb|replica_count|units|node_pool_size|pods|tasks|num_instances|num_nodes|count)|workers_min|autoscaling_limit_min_cu|desired_capacity',
    'ceiling': r'(max|maximum)_(scale|replicas|instances|workers|nodes|node_count|capacity|replica_count|units|pods|tasks|num_instances|num_nodes)|workers_max|autoscaling_limit_max_cu',
    'autoscaling': r'auto_?scal(e|ing|er)(_enabled)?|enable_auto_scal(ing|er)|scale_down_enabled',
    'storage_class': r'storage_class|storage_tier|access_tier|default_storage_class|transition_to_ia|transition_to_archive|disk_tier|volume_type|storage_type',
    'expiration': r'(snapshot|backup|log|data|message|metrics|trace|audit_log)_retention(_period|_days|_in_days|_hours|_ms)?|expiration_days|noncurrent_days|days_to_expiration|retention_in_hours|retention_hours',
    'telemetry': r'(trace_|traces_|log_|logs_)?sampl(e|ing)_(rate|percentage|ratio)|sample_rate_percent|sampling_probability|ingestion_rate_limit|daily_quota_gb',
    'spend_limit': r'(daily_|monthly_)?(cost_limit|spending_limit|spend_limit|budget_amount|budget_limit|spend_cap|credit_quota|bytes_billed_limit|maximum_bytes_billed)',
    'billing': r'(instance_)?(billing_mode|charge_type|payment_type|pricing_model|purchase_option|billing_type|billing_model)|provisioning_model|market_type',
    'sizing': r'instance_type|machine_type|instance_class|instance_size|vm_size|node_type|node_type_id|disk_size_gb|volume_size_gb|allocated_storage|provisioned_iops',
    'traffic': r'bandwidth_limit|egress_bandwidth|outbound_bandwidth|cdn_enabled|enable_cdn|cache_ttl_seconds|default_ttl|compression_enabled',
}
PATTERNS = {k: re.compile(v) for k, v in ADDITIONAL.items()}
ORIGINAL = [re.compile(v) for v in RULES.values()]


def candidates(address):
    record = providers.record(address)
    for name, block in record['model']['resource'].items():
        for path, leaf in walk(block):
            for group, pattern in PATTERNS.items():
                if pattern.fullmatch(leaf) and not any(old.search(leaf) for old in ORIGINAL):
                    yield dict(address=address, archive_version=record['version'],
                               resource=name, field=path, review=group)
                    break


def build(root=ROOT):
    counts = {}
    with (root/'controls.csv').open() as source:
        for row in csv.DictReader(source):
            counts.setdefault(row['address'], Counter())[row['review']] += 1
    with (root/'additional.csv.gz').open('wb') as raw, \
            gzip.GzipFile(fileobj=raw, filename='', mode='wb', mtime=0) as stream, \
            io.TextIOWrapper(stream, encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, ['address','archive_version','resource','field','review'],
                                lineterminator='\n')
        writer.writeheader()
        for address in providers.FILES:
            for row in candidates(address):
                counts.setdefault(address, Counter())[row['review']] += 1
                writer.writerow(row)
    with (root/'references.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['address','version','matches',*RULES,*ADDITIONAL,'schema_source'])
        for address in sorted(counts):
            record = providers.provenance(address)
            c = counts[address]
            writer.writerow([address,record['version'],c.total(),*[c[k] for k in (*RULES,*ADDITIONAL)],
                             record['source']])
    print(len(providers.FILES), 'addresses scanned,', len(counts), 'with matches,',
          sum(c.total() for c in counts.values()), 'field candidates')


if __name__ == '__main__':
    build()
