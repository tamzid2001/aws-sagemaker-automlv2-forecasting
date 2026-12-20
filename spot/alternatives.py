"""Cost controls outside provider resources. Offline only, no provider invocation."""
import argparse
import csv
import hashlib
import json
import os
import re
import stat
from decimal import Decimal
from pathlib import Path

from .optimize import number, session
from .rightsizing import catalog

ROOT = Path(__file__).parent


def profiles():
    with (ROOT/'alternatives.csv').open(encoding='utf-8') as f:
        return {r['address']:r for r in csv.DictReader(f)}


def profile(address, version):
    row = profiles().get(address)
    if not row or row['version'] != version or catalog()[address]['version'] != version:
        raise ValueError('Address or version mismatch')
    return row


def cache_cost(*, runs, cold_runs, cold_seconds, warm_seconds, hourly,
               download_bytes, transfer_usd_per_gb, cache_gb_days, usd_per_gb_day,
               overhead_usd, minimum_seconds=0, quantum_seconds=1):
    """Compare complete CI jobs, rounding each separately. Inputs cover all workers."""
    if type(runs) is not int or type(cold_runs) is not int or not 1 <= cold_runs <= runs:
        raise ValueError('Include initial and repeated cache misses')
    def job(seconds):
        return session(hourly=hourly, seconds=seconds, minimum=minimum_seconds, quantum=quantum_seconds)
    transfer = number(download_bytes)*number(transfer_usd_per_gb)/10**9
    cold = job(cold_seconds)+transfer
    warm = job(warm_seconds)
    expense = number(cache_gb_days)*number(usd_per_gb_day)+number(overhead_usd)
    before = cold*runs
    after = cold*cold_runs+warm*(runs-cold_runs)+expense
    return dict(baseline_usd=before, cached_usd=after, savings_usd=before-after,
                avoided_download_bytes=(runs-cold_runs)*number(download_bytes))


def cache_plan(*, address, version, tool, platform, worker, lock, typical, stress,
               policy, directory=None):
    profile(address,version)
    if tool not in ('terraform','tofu') or not all(
            re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', x) for x in (worker,platform)):
        raise ValueError('Invalid tool, platform or isolated worker ID')
    if typical['runs'] != stress['runs'] or stress['cold_runs'] < typical['cold_runs']:
        raise ValueError('Compare equal job counts with at least as many stress misses')
    outcomes = [cache_cost(**case) for case in (typical,stress)]
    reasons = [k for k in ('trusted_runner','exclusive_worker','lock_reviewed',
                            'checksums_enforced','platform_verified') if policy.get(k) is not True]
    if any(case['savings_usd'] <= 0 for case in outcomes):
        reasons.append('no_robust_savings')
    raw = Path(lock).read_bytes()
    # Conservative preflight on canonical lockfiles only. CLI verification remains authoritative.
    pattern = r'(?ms)^provider "(registry\.(?:terraform\.io|opentofu\.org))/'+re.escape(address)+r'" \{\s*$(.*?)^\}[ \t]*\r?$'
    blocks = re.findall(pattern,raw.decode())
    if len(blocks) != 1:
        raise ValueError('Require one canonical dependency entry')
    host, body = blocks[0]
    if re.findall(r'(?m)^\s*version\s*=\s*"([^"]+)"\s*$',body) != [version]:
        raise ValueError('Locked version mismatch')
    hashes = re.findall(r'(?ms)^\s*hashes\s*=\s*\[(.*?)\]',body)
    if len(hashes)!=1 or not re.search(r'(?m)^\s*"h1:[A-Za-z0-9+/]{43}=",?\s*$', hashes[0]):
        raise ValueError('Need locked package hashes for the target platform')
    if os.environ.get('TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE','').lower() not in ('','0','false'):
        reasons.append('unsafe_cache_override')
    key = '-'.join((tool,platform,worker,hashlib.sha256(raw).hexdigest()))
    result = dict(address=address, registry=host, cache_key=key, typical=outcomes[0],
                  stress=outcomes[1], rejected=reasons, environment={}, executed=False)
    if directory is not None and not reasons:
        root = Path(directory)
        mode = root.lstat()
        if (not root.is_absolute() or root.resolve()!=root or not stat.S_ISDIR(mode.st_mode)
                or mode.st_uid!=os.getuid() or mode.st_mode & 0o077):
            raise ValueError('Use an existing private absolute cache root with no symlinks')
        path = root/key
        path.mkdir(mode=0o700, exist_ok=True)
        info = path.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode & 0o077:
            raise ValueError('Unsafe cache directory')
        result['environment'] = {'TF_PLUGIN_CACHE_DIR':str(path)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',type=Path)
    sub = parser.add_subparsers(dest='action',required=True)
    cache = sub.add_parser('cache')
    cache.add_argument('lock',type=Path)
    cache.add_argument('--prepare',type=Path)
    archive = sub.add_parser('archive')
    archive.add_argument('source',type=Path)
    archive.add_argument('--write',type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.config.read_text(),parse_float=Decimal)
        if args.action=='cache':
            result = cache_plan(**data,lock=args.lock,directory=args.prepare)
        else:
            from .export_cost import plan
            result = plan(**data,source=args.source,destination=args.write)
        print(json.dumps(result,default=str,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,ArithmeticError,OSError) as exc:
        parser.error(f'Invalid inputs or unsafe local path ({type(exc).__name__})')


if __name__=='__main__':
    main()
