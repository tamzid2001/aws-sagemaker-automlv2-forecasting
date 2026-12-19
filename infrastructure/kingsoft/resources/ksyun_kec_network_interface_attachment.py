#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource ksyun_kec_network_interface_attachment."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'ksyun_kec_network_interface_attachment', 'resource-kec-000.json')
