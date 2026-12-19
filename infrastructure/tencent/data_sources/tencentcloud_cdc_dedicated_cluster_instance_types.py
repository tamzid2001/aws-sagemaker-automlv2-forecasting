#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data tencentcloud_cdc_dedicated_cluster_instance_types."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'tencentcloud_cdc_dedicated_cluster_instance_types', 'data-cdc-000.json')
