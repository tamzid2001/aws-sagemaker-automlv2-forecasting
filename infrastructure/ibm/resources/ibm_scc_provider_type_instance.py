#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource ibm_scc_provider_type_instance."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'ibm_scc_provider_type_instance', 'resource-scc-000.json')
