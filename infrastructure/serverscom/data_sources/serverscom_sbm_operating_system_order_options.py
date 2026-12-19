#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data serverscom_sbm_operating_system_order_options."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'serverscom_sbm_operating_system_order_options', 'data-sbm-000.json')
