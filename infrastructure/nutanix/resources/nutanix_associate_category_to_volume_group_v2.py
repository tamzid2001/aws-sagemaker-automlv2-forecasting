#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource nutanix_associate_category_to_volume_group_v2."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'nutanix_associate_category_to_volume_group_v2', 'resource-associate-000.json')
