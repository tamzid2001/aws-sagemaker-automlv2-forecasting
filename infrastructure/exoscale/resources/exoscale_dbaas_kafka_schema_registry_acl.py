#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource exoscale_dbaas_kafka_schema_registry_acl."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'exoscale_dbaas_kafka_schema_registry_acl', 'resource-dbaas-000.json')
