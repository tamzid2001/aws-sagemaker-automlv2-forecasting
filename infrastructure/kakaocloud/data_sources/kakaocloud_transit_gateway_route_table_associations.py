#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data kakaocloud_transit_gateway_route_table_associations."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'kakaocloud_transit_gateway_route_table_associations', 'data-transit-000.json')
