#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data alicloud_cs_auto_repair_policies."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'alicloud_cs_auto_repair_policies', 'data-cs-000.json')
