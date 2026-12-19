#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource packetfabric_cloud_provider_credential_google."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'packetfabric_cloud_provider_credential_google', 'resource-cloud-000.json')
