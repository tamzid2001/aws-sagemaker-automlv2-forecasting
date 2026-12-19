#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data volcengine_apig_gateway_services."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'volcengine_apig_gateway_services', 'data-apig-000.json')
