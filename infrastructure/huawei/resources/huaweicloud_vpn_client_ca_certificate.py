#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource huaweicloud_vpn_client_ca_certificate."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'huaweicloud_vpn_client_ca_certificate', 'resource-vpn-000.json')
