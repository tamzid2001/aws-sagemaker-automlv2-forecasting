#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data rediscloud_transit_gateway_invitations."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'rediscloud_transit_gateway_invitations', 'data-transit-000.json')
