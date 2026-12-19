#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data huaweicloud_sdrs_protected_instances_by_tags."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'huaweicloud_sdrs_protected_instances_by_tags', 'data-sdrs-000.json')
