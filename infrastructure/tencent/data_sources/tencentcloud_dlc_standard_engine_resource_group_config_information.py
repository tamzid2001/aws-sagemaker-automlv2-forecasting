#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data tencentcloud_dlc_standard_engine_resource_group_config_information."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'tencentcloud_dlc_standard_engine_resource_group_config_information', 'data-dlc-000.json')
