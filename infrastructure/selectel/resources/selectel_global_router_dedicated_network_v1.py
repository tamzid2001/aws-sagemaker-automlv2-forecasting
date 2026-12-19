#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource selectel_global_router_dedicated_network_v1."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'selectel_global_router_dedicated_network_v1', 'resource-global-000.json')
