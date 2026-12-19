#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource koyeb_service_pool_claim."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'koyeb_service_pool_claim', 'resource-service-000.json')
