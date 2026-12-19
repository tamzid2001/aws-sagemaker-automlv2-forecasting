#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data ecl_vna_appliance_config_v1."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'ecl_vna_appliance_config_v1', 'data-vna-000.json')
