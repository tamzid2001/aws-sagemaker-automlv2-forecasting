#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource mongodbatlas_custom_dns_configuration_cluster_aws."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'mongodbatlas_custom_dns_configuration_cluster_aws', 'resource-custom-000.json')
