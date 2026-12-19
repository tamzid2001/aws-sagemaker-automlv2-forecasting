#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data serverscom_rbs_flavor_order_option."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'serverscom_rbs_flavor_order_option', 'data-rbs-000.json')
