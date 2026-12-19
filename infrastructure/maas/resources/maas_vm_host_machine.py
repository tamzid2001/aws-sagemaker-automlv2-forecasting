#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource maas_vm_host_machine."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'maas_vm_host_machine', 'resource-vm-000.json')
