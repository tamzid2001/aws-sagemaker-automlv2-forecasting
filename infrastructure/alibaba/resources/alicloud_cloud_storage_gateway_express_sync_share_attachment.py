#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource alicloud_cloud_storage_gateway_express_sync_share_attachment."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'alicloud_cloud_storage_gateway_express_sync_share_attachment', 'resource-cloud-000.json')
