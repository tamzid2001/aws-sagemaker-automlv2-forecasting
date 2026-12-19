#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource huaweicloud_identitycenter_access_control_attribute_configuration."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'huaweicloud_identitycenter_access_control_attribute_configuration', 'resource-identitycenter-000.json')
