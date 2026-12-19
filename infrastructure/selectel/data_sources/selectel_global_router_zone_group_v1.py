#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data selectel_global_router_zone_group_v1."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'selectel_global_router_zone_group_v1', 'data-global-000.json')
