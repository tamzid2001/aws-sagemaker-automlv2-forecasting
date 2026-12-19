#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource proxmox_virtual_environment_sdn_fabric_node_openfabric."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'proxmox_virtual_environment_sdn_fabric_node_openfabric', 'resource-virtual-000.json')
