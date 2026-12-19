#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data alicloud_hbr_protected_resource_snapshots."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'alicloud_hbr_protected_resource_snapshots', 'data-hbr-000.json')
