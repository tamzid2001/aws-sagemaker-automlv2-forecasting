#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data nutanix_vm_startup_policy_start_condition_conflict_dependent_vms_v2."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'nutanix_vm_startup_policy_start_condition_conflict_dependent_vms_v2', 'data-vm-000.json')
