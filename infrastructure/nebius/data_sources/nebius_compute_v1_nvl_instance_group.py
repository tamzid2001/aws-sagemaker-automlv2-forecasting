#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data nebius_compute_v1_nvl_instance_group."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'nebius_compute_v1_nvl_instance_group', 'data-compute-000.json')
