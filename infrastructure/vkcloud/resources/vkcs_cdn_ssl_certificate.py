#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource vkcs_cdn_ssl_certificate."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'vkcs_cdn_ssl_certificate', 'resource-cdn-000.json')
