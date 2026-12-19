#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource nebius_billing_v1_pricing_policy."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'nebius_billing_v1_pricing_policy', 'resource-billing-000.json')
