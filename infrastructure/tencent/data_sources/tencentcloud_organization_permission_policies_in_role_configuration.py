#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data tencentcloud_organization_permission_policies_in_role_configuration."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'tencentcloud_organization_permission_policies_in_role_configuration', 'data-organization-000.json')
