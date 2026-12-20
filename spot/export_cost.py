"""Measure lossless archives of closed secondary exports. Never edit originals."""
import hashlib
import os
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

from .alternatives import profile
from .optimize import number

GB = number(10**9)


def snapshot(root):
    """Only regular files in a trusted, quiescent local tree."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Expected an export directory')
    files = {}
    def walk(folder):
        for path in sorted(folder.iterdir()):
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                walk(path)
                continue
            if not stat.S_ISREG(info.st_mode):
                raise ValueError('No links or special files')
            name = path.relative_to(root).as_posix()
            if any(c in name for c in ('\\',':','\n','\r')):
                raise ValueError('Unsupported member name')
            with path.open('rb') as f:
                files[name] = (info.st_size,hashlib.file_digest(f,'sha256').hexdigest())
    walk(root)
    if not files:
        raise ValueError('Empty export')
    return files


def verify(stream, files):
    stream.seek(0)
    with zipfile.ZipFile(stream) as archive:
        if archive.namelist()!=list(files):
            raise ValueError('Missing, extra or reordered member')
        for member in archive.infolist():
            with archive.open(member) as f:
                digest = hashlib.file_digest(f,'sha256').hexdigest()
            if (member.file_size,digest)!=files[member.filename]:
                raise ValueError('Member differs from source')


def pack(stream, root, files, level):
    codec = zipfile.ZIP_DEFLATED if level else zipfile.ZIP_STORED
    with zipfile.ZipFile(stream,'w',compression=codec,compresslevel=level,strict_timestamps=False) as archive:
        for name in files:
            archive.write(root/name,arcname=name)
    verify(stream,files)
    stream.seek(0,2)
    return stream.tell()


def cost(sizes, tier, days, reads, processing):
    """Costs per copy. A read represents a complete restore of the same cohort."""
    billed = sum(max(size,number(tier['minimum_bytes'])) for size in sizes)
    storage = billed/GB*max(number(days,positive=True),number(tier['minimum_days']))*number(tier['gb_day_usd'])
    upload = len(sizes)*number(tier['write_usd'])
    retrieve = number(reads)*(sum(sizes)*number(tier['read_gb_usd'])/GB+
                              len(sizes)*number(tier['read_usd']))
    return storage+upload+retrieve+number(processing)


def save_new(stream, destination, root, files):
    dst = Path(destination)
    if dst.resolve().is_relative_to(root.resolve()):
        raise ValueError('Destination must be outside the source')
    # Write, fsync and verify privately before publishing with a no-overwrite link.
    with tempfile.NamedTemporaryFile(dir=dst.parent, mode='w+b') as tmp:
        stream.seek(0)
        shutil.copyfileobj(stream,tmp)
        tmp.flush()
        os.fsync(tmp.fileno())
        verify(tmp,files)
        tmp.seek(0)
        digest = hashlib.file_digest(tmp,'sha256').hexdigest()
        os.link(tmp.name,dst)
    return digest


def plan(*, address,version,source,tiers,current,days,typical_reads,stress_reads,
         processing_usd,policy,destination=None):
    spec = profile(address,version)
    if number(stress_reads)<number(typical_reads):
        raise ValueError('Invalid restore scenarios')
    if policy.get('secure_staging') is not True or policy.get('closed_secondary_copy') is not True:
        raise ValueError('Require trusted staging and closed inputs even for measurement')
    root = Path(source)
    files = snapshot(root)
    sizes = [v[0] for v in files.values()]
    reads = [typical_reads,stress_reads]
    base = [cost(sizes,tiers[current],days,n,0) for n in reads]
    gates = ('closed_secondary_copy','same_access_and_retention','originals_preserved',
             'secure_staging','restore_tested','full_cohort_reads','rates_verified')
    missing = [key for key in gates if policy.get(key) is not True]
    rows = []
    for level in (0,1,6,9):
        with tempfile.TemporaryFile() as tmp:
            size = pack(tmp,root,files,level)
        for name,tier in tiers.items():
            reasons = missing.copy()
            if tier.get('equivalent_protection') is not True:
                reasons.append('protection')
            if size>number(policy['max_bundle_bytes'],positive=True):
                reasons.append('bundle_limit')
            # Throughput is end-to-end restored original bytes/sec, including decompression.
            delay = number(tier['access_seconds'])+sum(sizes)/number(
                tier['restore_bytes_per_second'],positive=True)
            if delay>number(policy['max_restore_seconds'],positive=True):
                reasons.append('restore_deadline')
            costs = [cost([size],tier,days,n,processing_usd[str(level)]) for n in reads]
            gain = min(b-c for b,c in zip(base,costs))
            if gain<=0 or gain<number(policy['min_savings_usd']):
                reasons.append('insufficient_savings')
            rows.append(dict(level=level,tier=name,bytes=size,typical_usd=costs[0],
                             stress_usd=costs[1],minimum_scenario_savings_usd=gain,
                             restore_seconds=delay,rejected=reasons))
    best = min((x for x in rows if not x['rejected']),
               key=lambda x:(x['stress_usd'],x['typical_usd'],x['level']),default=None)
    if snapshot(root)!=files:
        raise ValueError('Unstable export')
    report = dict(address=address,version=version,export=spec['export'],file_count=len(files),
                  original_bytes=sum(sizes),baseline_typical_usd=base[0],baseline_stress_usd=base[1],
                  options=rows,selected=best,archive_written=False,cloud_changes=False)
    if destination is not None and best:
        with tempfile.TemporaryFile() as tmp:
            if pack(tmp,root,files,best['level'])!=best['bytes'] or snapshot(root)!=files:
                raise ValueError('Export changed during packing')
            report['sha256'] = save_new(tmp,destination,root,files)
            report['archive_written'] = True
    return report
