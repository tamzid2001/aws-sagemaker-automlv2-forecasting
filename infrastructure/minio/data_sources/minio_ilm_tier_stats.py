#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data minio_ilm_tier_stats."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'minio_ilm_tier_stats', 'data-ilm-000.json')
