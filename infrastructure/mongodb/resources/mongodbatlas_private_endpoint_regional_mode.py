#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource mongodbatlas_private_endpoint_regional_mode."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'mongodbatlas_private_endpoint_regional_mode', 'resource-private-000.json')
