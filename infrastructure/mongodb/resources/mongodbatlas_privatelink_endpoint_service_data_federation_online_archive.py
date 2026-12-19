#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource mongodbatlas_privatelink_endpoint_service_data_federation_online_archive."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'mongodbatlas_privatelink_endpoint_service_data_federation_online_archive', 'resource-privatelink-000.json')
