#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data ibm_pi_volume_group_remote_copy_relationships."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'ibm_pi_volume_group_remote_copy_relationships', 'data-pi-000.json')
