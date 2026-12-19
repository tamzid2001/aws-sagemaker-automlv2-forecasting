#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data ctyun_vpce_service_transit_ips."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'ctyun_vpce_service_transit_ips', 'data-vpce-000.json')
