#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data alicloud_rds_db_instance_security_group_rules."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'alicloud_rds_db_instance_security_group_rules', 'data-rds-000.json')
