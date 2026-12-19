#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource huaweicloud_antiddos_default_protection_policy."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'huaweicloud_antiddos_default_protection_policy', 'resource-antiddos-000.json')
