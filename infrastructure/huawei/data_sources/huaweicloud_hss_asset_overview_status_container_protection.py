#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data huaweicloud_hss_asset_overview_status_container_protection."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'huaweicloud_hss_asset_overview_status_container_protection', 'data-hss-000.json')
