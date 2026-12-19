#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource clickhouse_clickpipes_reverse_private_endpoint_custom_private_dns."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'clickhouse_clickpipes_reverse_private_endpoint_custom_private_dns', 'resource-clickpipes-000.json')
