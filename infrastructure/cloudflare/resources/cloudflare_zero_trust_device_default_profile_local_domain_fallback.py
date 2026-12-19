#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource cloudflare_zero_trust_device_default_profile_local_domain_fallback."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'cloudflare_zero_trust_device_default_profile_local_domain_fallback', 'resource-zero-000.json')
