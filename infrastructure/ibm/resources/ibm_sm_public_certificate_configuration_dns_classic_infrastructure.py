#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource ibm_sm_public_certificate_configuration_dns_classic_infrastructure."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'ibm_sm_public_certificate_configuration_dns_classic_infrastructure', 'resource-sm-000.json')
